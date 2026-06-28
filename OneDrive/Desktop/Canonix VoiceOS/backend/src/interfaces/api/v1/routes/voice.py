from fastapi import APIRouter, Request, HTTPException
from src.infrastructure.voice_providers.vapi_adapter import VapiAdapter
from src.domain.voice.events import CanonixEventType
from src.application.voice.runtime_context import RuntimeContextBuilder
from src.application.tools.executor import ToolExecutor

router = APIRouter()
vapi_adapter = VapiAdapter(secret_key="secret") # from settings

@router.post("/webhooks/vapi")
async def vapi_webhook(request: Request):
    # Verify Signature (skipped for brevity)
    payload = await request.json()
    
    event_type, session_id, message = vapi_adapter.parse_webhook_event(payload)
    
    if event_type == CanonixEventType.INCOMING_CALL:
        # Build configuration for Vapi
        db = None # session dependency
        context = RuntimeContextBuilder(db).build_context(payload.get("message", {}).get("call", {}).get("customer", {}).get("number"))
        vapi_config = vapi_adapter.generate_dynamic_config(context)
        return vapi_config
        
    elif event_type == CanonixEventType.TOOL_REQUEST:
        # Execute tool via executor
        db = None
        executor = ToolExecutor(db)
        tool_calls = message.get("toolCalls", [])
        
        results = []
        for call in tool_calls:
            call_id = call.get("id")
            func = call.get("function", {})
            name = func.get("name")
            args = func.get("arguments", {})
            
            # Execute natively
            result = executor.execute_tool(org_id="org_123", session_id=session_id, tool_name=name, payload=args)
            
            results.append({
                "toolCallId": call_id,
                "result": result.get("output_payload", "Success") if result.get("success") else result.get("error")
            })
            
        return vapi_adapter.format_tool_response(results)
        
    elif event_type == CanonixEventType.CALL_ENDED:
        # Save transcript, summary, etc.
        return {"status": "recorded"}
        
    return {"status": "ok"}

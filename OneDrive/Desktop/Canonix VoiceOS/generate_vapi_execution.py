import os

base_dir = "backend/src"

files = {
    "infrastructure/voice_providers/vapi_adapter.py": """from src.domain.voice.interfaces import VoiceProvider
from src.domain.voice.events import CanonixEvent, CanonixEventType
from typing import Dict, Any, Tuple
import hmac
import hashlib

class VapiAdapter(VoiceProvider):
    def __init__(self, secret_key: str = None):
        self.secret_key = secret_key
        
    def verify_webhook(self, signature: str, payload: str) -> bool:
        if not self.secret_key:
            return True
        expected = hmac.new(self.secret_key.encode(), payload.encode(), hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature)

    def create_assistant(self, config: Dict[str, Any]) -> str:
        return "vapi_dummy_assistant_id"
        
    def start_call(self, to_number: str, from_number: str, config: Dict[str, Any]) -> Dict[str, Any]:
        return {"id": "vapi_call_123", "status": "queued"}
        
    def parse_webhook_event(self, request_body: dict) -> Tuple[CanonixEventType, str, Dict[str, Any]]:
        # Vapi wraps messages in a 'message' object
        message = request_body.get("message", {})
        msg_type = message.get("type")
        call_id = message.get("call", {}).get("id", "unknown_session")
        
        event_map = {
            "assistant-request": CanonixEventType.INCOMING_CALL,
            "status-update": CanonixEventType.CALL_STARTED if message.get("status") == "in-progress" else CanonixEventType.CALL_ENDED,
            "end-of-call-report": CanonixEventType.CALL_ENDED,
            "tool-calls": CanonixEventType.TOOL_REQUEST,
            "transcript": CanonixEventType.TRANSCRIPT_RECEIVED,
            "error": CanonixEventType.PROVIDER_ERROR
        }
        
        canonix_type = event_map.get(msg_type, CanonixEventType.PROVIDER_ERROR)
        return canonix_type, call_id, message
        
    def generate_dynamic_config(self, canonix_context: Dict[str, Any]) -> Dict[str, Any]:
        vapi_tools = []
        for tool in canonix_context.get("tools", []):
            vapi_tools.append({
                "type": "function",
                "function": tool
            })
            
        system_prompt = canonix_context.get("system_prompt", "You are an AI assistant.")
        
        vapi_payload = {
            "assistant": {
                "firstMessage": canonix_context.get("greeting_message", "Hello!"),
                "model": {
                    "provider": "openai",
                    "model": "gpt-4o-mini",
                    "messages": [
                        {"role": "system", "content": system_prompt}
                    ],
                    "tools": vapi_tools
                },
                "voice": {
                    "provider": canonix_context.get("voice_provider", "11labs"),
                    "voiceId": canonix_context.get("voice_id", "rachel")
                }
            }
        }
        return vapi_payload
        
    def format_tool_response(self, results: list) -> Dict[str, Any]:
        return {
            "results": results
        }
""",
    "application/voice/runtime_context.py": """from sqlalchemy.orm import Session
from typing import Dict, Any

class RuntimeContextBuilder:
    def __init__(self, db: Session):
        self.db = db

    def build_context(self, phone_number: str) -> Dict[str, Any]:
        # Pseudo-logic: Load from database
        # phone = self.db.query(PhoneNumber).filter_by(number=phone_number).first()
        # agent = phone.agent
        # org = agent.organization
        # tools = agent.tools
        
        # Returning mock context for the MVP adapter integration
        return {
            "organization_id": "org_123",
            "agent_id": "agent_123",
            "system_prompt": "You are Canonix AI. Help the customer book an appointment.",
            "greeting_message": "Hello, thank you for calling Canonix Dental. How can I help you?",
            "voice_provider": "11labs",
            "voice_id": "rachel",
            "tools": [
                {
                    "name": "book_appointment",
                    "description": "Book a new appointment.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "date": {"type": "string"}
                        }
                    }
                }
            ]
        }
""",
    "interfaces/api/v1/routes/voice.py": """from fastapi import APIRouter, Request, HTTPException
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
"""
}

for name, content in files.items():
    dir_path = os.path.dirname(os.path.join(base_dir, name))
    os.makedirs(dir_path, exist_ok=True)
    with open(os.path.join(base_dir, name), "w") as f:
        f.write(content)

print("Phase 7 Backend architecture updated.")

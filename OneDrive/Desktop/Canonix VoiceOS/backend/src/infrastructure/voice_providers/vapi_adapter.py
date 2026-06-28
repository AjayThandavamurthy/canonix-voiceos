from src.domain.voice.interfaces import VoiceProvider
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

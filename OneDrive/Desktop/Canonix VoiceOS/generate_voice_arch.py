import os

base_dir = "backend/src"

files = {
    "domain/voice/__init__.py": "",
    "domain/voice/models.py": """from sqlalchemy import Column, String, ForeignKey, Integer, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid
from src.domain.models.base import Base
from datetime import datetime

class VoiceSession(Base):
    __tablename__ = "voice_sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    
    phone_number = Column(String, nullable=False)
    call_direction = Column(String, nullable=False) # inbound, outbound
    status = Column(String, default="initiated") # initiated, ringing, in-progress, completed, failed
    
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Integer, default=0)
    
    provider = Column(String, nullable=False) # vapi, twilio, retell
    provider_session_id = Column(String, nullable=False, index=True)
    
    metadata_json = Column(JSONB, nullable=True)
""",
    "domain/voice/interfaces.py": """from abc import ABC, abstractmethod
from typing import Dict, Any

class VoiceProvider(ABC):
    @abstractmethod
    def create_assistant(self, config: Dict[str, Any]) -> str:
        pass
        
    @abstractmethod
    def start_call(self, to_number: str, from_number: str, config: Dict[str, Any]) -> Dict[str, Any]:
        pass

    @abstractmethod
    def parse_webhook_event(self, request_body: dict) -> Dict[str, Any]:
        pass
        
    @abstractmethod
    def generate_dynamic_config(self, canonix_context: Dict[str, Any]) -> Dict[str, Any]:
        pass
""",
    "domain/voice/events.py": """from enum import Enum

class CanonixEventType(str, Enum):
    INCOMING_CALL = "call.incoming"
    CALL_STARTED = "call.started"
    CALL_ENDED = "call.ended"
    TRANSCRIPT_RECEIVED = "call.transcript"
    TOOL_REQUEST = "tool.request"
    TOOL_RESULT = "tool.result"
    PROVIDER_ERROR = "provider.error"

class CanonixEvent:
    def __init__(self, event_type: CanonixEventType, session_id: str, payload: dict):
        self.event_type = event_type
        self.session_id = session_id
        self.payload = payload
""",
    "application/voice/runtime_context.py": """class RuntimeContextBuilder:
    def __init__(self, db_session):
        self.db = db_session

    def build_context(self, phone_number: str) -> dict:
        # Pseudo-logic:
        # 1. Resolve Organization & Agent by phone_number
        # 2. Load Agent Config (Greeting, System Prompt, Voices)
        # 3. Load AgentTools
        # 4. Return Canonix Canonical Context Object
        return {
            "organization_id": "resolved-org-id",
            "agent_id": "resolved-agent-id",
            "system_prompt": "You are a helpful assistant...",
            "voice": {"provider": "elevenlabs", "voice_id": "rachel"},
            "tools": [{"name": "book_appointment", "description": "..."}]
        }
""",
    "infrastructure/voice_providers/vapi_adapter.py": """from src.domain.voice.interfaces import VoiceProvider
from typing import Dict, Any

class VapiAdapter(VoiceProvider):
    def create_assistant(self, config: Dict[str, Any]) -> str:
        # Map Canonix config to Vapi JSON
        pass
        
    def start_call(self, to_number: str, from_number: str, config: Dict[str, Any]) -> Dict[str, Any]:
        # Call Vapi REST API
        pass
        
    def parse_webhook_event(self, request_body: dict) -> Dict[str, Any]:
        # Translate Vapi Webhook payload into Canonix Event format
        vapi_event = request_body.get("message", {}).get("type")
        # mapping logic...
        return {"canonical_event": "mapped_event", "data": {}}
        
    def generate_dynamic_config(self, canonix_context: Dict[str, Any]) -> Dict[str, Any]:
        # THIS IS THE MOST CRITICAL PART
        # Vapi expects a specific Server URL response to override the assistant.
        # We translate our canonical context into Vapi's specific schema.
        vapi_payload = {
            "assistant": {
                "firstMessage": canonix_context.get("greeting_message", "Hello!"),
                "model": {
                    "provider": "openai",
                    "model": "gpt-4o",
                    "messages": [{"role": "system", "content": canonix_context.get("system_prompt")}]
                },
                "voice": {
                    "provider": "elevenlabs",
                    "voiceId": canonix_context.get("voice", {}).get("voice_id")
                }
            }
        }
        return vapi_payload
""",
    "interfaces/api/v1/routes/voice.py": """from fastapi import APIRouter, Request
from src.infrastructure.voice_providers.vapi_adapter import VapiAdapter
# from src.application.voice.runtime_context import RuntimeContextBuilder

router = APIRouter()

@router.post("/webhooks/{provider}")
async def handle_provider_webhook(provider: str, request: Request):
    payload = await request.json()
    if provider == "vapi":
        adapter = VapiAdapter()
        # 1. Parse Event
        canonical_event = adapter.parse_webhook_event(payload)
        
        # 2. If it's an inbound call asking for config (Server URL)
        # context = RuntimeContextBuilder(db).build_context(payload.number)
        # vapi_response = adapter.generate_dynamic_config(context)
        # return vapi_response
        
        return {"status": "event_received"}
    return {"error": "Unknown provider"}
"""
}

for name, content in files.items():
    dir_path = os.path.dirname(os.path.join(base_dir, name))
    os.makedirs(dir_path, exist_ok=True)
    with open(os.path.join(base_dir, name), "w") as f:
        f.write(content)

print("Phase 5 Backend architecture created.")

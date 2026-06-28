from sqlalchemy import Column, String, ForeignKey, Integer, DateTime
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

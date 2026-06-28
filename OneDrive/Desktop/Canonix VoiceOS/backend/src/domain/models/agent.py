from sqlalchemy import Column, String, ForeignKey, Float, Integer, Boolean, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid
from .base import Base

class Agent(Base):
    __tablename__ = "agents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    
    voice_provider = Column(String, nullable=True)
    voice = Column(String, nullable=True) # maps to voice_id
    language = Column(String, nullable=True)
    system_prompt = Column(String, nullable=True)
    
    greeting_message = Column(String, nullable=True)
    personality = Column(String, nullable=True)
    temperature = Column(Float, default=0.7)
    conversation_style = Column(String, nullable=True)
    fallback_message = Column(String, nullable=True)
    
    max_conversation_duration = Column(Integer, default=600)
    silence_timeout = Column(Integer, default=10)
    
    transfer_behaviour = Column(String, nullable=True)
    business_hours_behaviour = Column(String, nullable=True)
    status = Column(String, default="active")
    
    # Vapi Deployment columns
    vapi_assistant_id = Column(String, nullable=True)
    phone_number_id = Column(String, nullable=True)
    is_deployed = Column(Boolean, default=False)
    deployment_status = Column(String, nullable=True)
    last_deployed_at = Column(DateTime(timezone=True), nullable=True)
    
    organization = relationship("Organization", back_populates="agents")
    documents = relationship("KnowledgeDocument", back_populates="agent", cascade="all, delete-orphan")

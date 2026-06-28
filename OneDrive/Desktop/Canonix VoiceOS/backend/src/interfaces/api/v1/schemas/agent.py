import uuid
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field

class AgentBase(BaseModel):
    name: str = Field(..., min_length=1)
    description: Optional[str] = None
    system_prompt: Optional[str] = None
    voice_provider: Optional[str] = None
    voice: Optional[str] = None # Maps to Voice ID
    language: Optional[str] = None
    status: Optional[str] = "active"

    # Other optional agent settings
    greeting_message: Optional[str] = None
    personality: Optional[str] = None
    temperature: Optional[float] = 0.7
    conversation_style: Optional[str] = None
    fallback_message: Optional[str] = None
    max_conversation_duration: Optional[int] = 600
    silence_timeout: Optional[int] = 10
    transfer_behaviour: Optional[str] = None
    business_hours_behaviour: Optional[str] = None

class AgentCreate(AgentBase):
    pass

class AgentUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    system_prompt: Optional[str] = None
    voice_provider: Optional[str] = None
    voice: Optional[str] = None
    language: Optional[str] = None
    status: Optional[str] = None

    greeting_message: Optional[str] = None
    personality: Optional[str] = None
    temperature: Optional[float] = None
    conversation_style: Optional[str] = None
    fallback_message: Optional[str] = None
    max_conversation_duration: Optional[int] = None
    silence_timeout: Optional[int] = None
    transfer_behaviour: Optional[str] = None
    business_hours_behaviour: Optional[str] = None

class AgentResponse(AgentBase):
    id: uuid.UUID
    organization_id: uuid.UUID
    
    # Deployment fields
    vapi_assistant_id: Optional[str] = None
    phone_number_id: Optional[str] = None
    is_deployed: Optional[bool] = False
    deployment_status: Optional[str] = None
    last_deployed_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class AgentDeploymentResponse(BaseModel):
    id: uuid.UUID
    vapi_assistant_id: Optional[str] = None
    phone_number_id: Optional[str] = None
    is_deployed: Optional[bool] = False
    deployment_status: Optional[str] = None
    last_deployed_at: Optional[datetime] = None

    class Config:
        from_attributes = True

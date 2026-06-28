import uuid
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field

class KnowledgeDocumentBase(BaseModel):
    name: Optional[str] = None
    original_filename: str = Field(..., min_length=1)
    stored_filename: str = Field(..., min_length=1)
    content_type: str = Field(..., min_length=1)
    file_size: int = Field(..., gt=0)
    file_path: str = Field(..., min_length=1)
    status: Optional[str] = "active"

class KnowledgeDocumentCreate(KnowledgeDocumentBase):
    pass

class KnowledgeDocumentUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[str] = None

class KnowledgeDocumentResponse(KnowledgeDocumentBase):
    id: uuid.UUID
    organization_id: uuid.UUID
    agent_id: uuid.UUID
    created_at: datetime

    class Config:
        from_attributes = True

from sqlalchemy import Column, String, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid
from .base import Base

class Task(Base):
    __tablename__ = "tasks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    call_log_id = Column(UUID(as_uuid=True), nullable=True) # Linked to future CallLog
    
    task_type = Column(String, nullable=False) # appointment, lead, order
    status = Column(String, default="pending") # pending, completed, failed
    payload = Column(JSONB, nullable=True) # Stores the actual entity data (e.g. lead details)

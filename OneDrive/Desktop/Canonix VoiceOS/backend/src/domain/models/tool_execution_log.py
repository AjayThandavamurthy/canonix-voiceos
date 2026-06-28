from sqlalchemy import Column, String, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid
from .base import Base

class ToolExecutionLog(Base):
    __tablename__ = "tool_execution_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    session_id = Column(String, nullable=True)
    tool_name = Column(String, nullable=False)
    
    input_payload = Column(JSONB, nullable=True)
    output_payload = Column(JSONB, nullable=True)
    success = Column(Boolean, default=False)
    error_message = Column(String, nullable=True)

import os

base_dir = "backend/src/domain/models"

files = {
    "organization.py": """from sqlalchemy import Column, String, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid
from .base import Base

class Organization(Base):
    __tablename__ = "organizations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    logo_url = Column(String, nullable=True)
    description = Column(String, nullable=True)
    industry = Column(String, nullable=True)
    website = Column(String, nullable=True)
    address = Column(String, nullable=True)
    business_type = Column(String, nullable=True)
    business_email = Column(String, nullable=True)
    business_phone = Column(String, nullable=True)
    country = Column(String, nullable=True)
    timezone = Column(String, nullable=True)
    currency = Column(String, nullable=True)
    languages_supported = Column(JSONB, nullable=True)
    emergency_contact = Column(String, nullable=True)
    status = Column(String, default="open") # open, closed, holiday
    working_hours = Column(JSONB, nullable=True) # Weekly schedule schema
""",
    "agent.py": """from sqlalchemy import Column, String, ForeignKey, Float, Integer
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
    voice = Column(String, nullable=True)
    language = Column(String, nullable=True)
    
    greeting_message = Column(String, nullable=True)
    personality = Column(String, nullable=True)
    temperature = Column(Float, default=0.7)
    system_prompt = Column(String, nullable=True)
    conversation_style = Column(String, nullable=True)
    fallback_message = Column(String, nullable=True)
    
    max_conversation_duration = Column(Integer, default=600)
    silence_timeout = Column(Integer, default=10)
    
    transfer_behaviour = Column(String, nullable=True)
    business_hours_behaviour = Column(String, nullable=True)
""",
    "agent_tool.py": """from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid
from .base import Base

class AgentTool(Base):
    __tablename__ = "agent_tools"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    parameters = Column(JSONB, nullable=True)
""",
    "knowledge_document.py": """from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
import uuid
from .base import Base

class KnowledgeDocument(Base):
    __tablename__ = "knowledge_documents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False) # pdf, docx, txt, url, manual
    source = Column(String, nullable=True) # file_url or website_url
    status = Column(String, default="pending") # pending, processed, failed
"""
}

for name, content in files.items():
    with open(os.path.join(base_dir, name), "w") as f:
        f.write(content)

print("Phase 4 Models updated.")

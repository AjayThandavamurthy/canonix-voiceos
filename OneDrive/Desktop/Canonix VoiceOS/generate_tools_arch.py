import os

base_dir = "backend/src"

files = {
    "domain/models/task.py": """from sqlalchemy import Column, String, ForeignKey, JSON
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
""",
    "domain/models/tool_execution_log.py": """from sqlalchemy import Column, String, ForeignKey, Boolean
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
""",
    "domain/tools/base.py": """from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseTool(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass
        
    @property
    @abstractmethod
    def description(self) -> str:
        pass

    @abstractmethod
    def validate(self, org_id: str, payload: Dict[str, Any]) -> bool:
        pass
        
    @abstractmethod
    def execute(self, org_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        pass
        
    def rollback(self, org_id: str, payload: Dict[str, Any]) -> bool:
        return True # Optional implementation
        
    @abstractmethod
    def get_definition(self) -> Dict[str, Any]:
        # JSON Schema for LLM
        pass
""",
    "application/tools/registry.py": """from typing import Dict
from src.domain.tools.base import BaseTool

class ToolRegistry:
    _tools: Dict[str, BaseTool] = {}

    @classmethod
    def register(cls, tool: BaseTool):
        cls._tools[tool.name] = tool

    @classmethod
    def get_tool(cls, name: str) -> BaseTool:
        return cls._tools.get(name)
        
    @classmethod
    def get_all_definitions(cls) -> list:
        return [t.get_definition() for t in cls._tools.values()]
""",
    "application/tools/implementations/lead_tool.py": """from src.domain.tools.base import BaseTool
from src.application.tools.registry import ToolRegistry
from typing import Dict, Any

class CreateLeadTool(BaseTool):
    name = "create_lead"
    description = "Creates a new lead for the organization."
    
    def validate(self, org_id: str, payload: Dict[str, Any]) -> bool:
        return "name" in payload and "phone" in payload
        
    def execute(self, org_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        # Emitting internal TaskCreated event / DB insert logic goes here
        return {"status": "success", "lead_id": "mock-123", "message": "Lead created successfully"}
        
    def get_definition(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "phone": {"type": "string"},
                },
                "required": ["name", "phone"]
            }
        }

ToolRegistry.register(CreateLeadTool())
""",
    "application/tools/executor.py": """from src.application.tools.registry import ToolRegistry
from src.domain.models.tool_execution_log import ToolExecutionLog
from sqlalchemy.orm import Session

class ToolExecutor:
    def __init__(self, db: Session):
        self.db = db

    def execute_tool(self, org_id: str, session_id: str, tool_name: str, payload: dict) -> dict:
        tool = ToolRegistry.get_tool(tool_name)
        if not tool:
            return {"error": "Tool not found"}
            
        log = ToolExecutionLog(organization_id=org_id, session_id=session_id, tool_name=tool_name, input_payload=payload)
        
        try:
            if not tool.validate(org_id, payload):
                raise ValueError("Validation failed")
                
            result = tool.execute(org_id, payload)
            
            log.success = True
            log.output_payload = result
            # Add Task creation logic here if successful
            
        except Exception as e:
            log.success = False
            log.error_message = str(e)
            result = {"error": str(e)}
            
        self.db.add(log)
        self.db.commit()
        
        return result
"""
}

for name, content in files.items():
    dir_path = os.path.dirname(os.path.join(base_dir, name))
    os.makedirs(dir_path, exist_ok=True)
    with open(os.path.join(base_dir, name), "w") as f:
        f.write(content)

print("Phase 6 Backend Tool Engine architecture created.")

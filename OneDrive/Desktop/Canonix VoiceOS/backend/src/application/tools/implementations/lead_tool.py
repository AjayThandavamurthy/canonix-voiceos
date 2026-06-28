from src.domain.tools.base import BaseTool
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

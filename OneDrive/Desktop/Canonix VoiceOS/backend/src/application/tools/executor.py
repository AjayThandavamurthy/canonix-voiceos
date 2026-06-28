from src.application.tools.registry import ToolRegistry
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

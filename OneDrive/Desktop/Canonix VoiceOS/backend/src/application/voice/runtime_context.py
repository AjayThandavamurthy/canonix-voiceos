from sqlalchemy.orm import Session
from typing import Dict, Any

class RuntimeContextBuilder:
    def __init__(self, db: Session):
        self.db = db

    def build_context(self, phone_number: str) -> Dict[str, Any]:
        # Pseudo-logic: Load from database
        # phone = self.db.query(PhoneNumber).filter_by(number=phone_number).first()
        # agent = phone.agent
        # org = agent.organization
        # tools = agent.tools
        
        # Returning mock context for the MVP adapter integration
        return {
            "organization_id": "org_123",
            "agent_id": "agent_123",
            "system_prompt": "You are Canonix AI. Help the customer book an appointment.",
            "greeting_message": "Hello, thank you for calling Canonix Dental. How can I help you?",
            "voice_provider": "11labs",
            "voice_id": "rachel",
            "tools": [
                {
                    "name": "book_appointment",
                    "description": "Book a new appointment.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "date": {"type": "string"}
                        }
                    }
                }
            ]
        }

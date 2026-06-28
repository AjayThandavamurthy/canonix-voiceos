import uuid
from typing import List, Optional
from sqlalchemy.orm import Session
from src.domain.models.agent import Agent

class AgentRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, agent_id: uuid.UUID) -> Optional[Agent]:
        """Retrieve an agent by its unique identifier."""
        return self.db.query(Agent).filter(Agent.id == agent_id).first()

    def create(self, organization_id: uuid.UUID, agent_data: dict) -> Agent:
        """Create a new agent in the database."""
        db_agent = Agent(organization_id=organization_id, **agent_data)
        self.db.add(db_agent)
        self.db.commit()
        self.db.refresh(db_agent)
        return db_agent

    def list_by_organization(self, organization_id: uuid.UUID) -> List[Agent]:
        """List all agents belonging to a specific organization."""
        return self.db.query(Agent).filter(Agent.organization_id == organization_id).all()

    def update(self, agent_id: uuid.UUID, agent_data: dict) -> Optional[Agent]:
        """Update an existing agent's fields in the database."""
        db_agent = self.get_by_id(agent_id)
        if not db_agent:
            return None
        
        for key, value in agent_data.items():
            setattr(db_agent, key, value)
            
        self.db.commit()
        self.db.refresh(db_agent)
        return db_agent

    def delete(self, agent_id: uuid.UUID) -> bool:
        """Delete an agent from the database."""
        db_agent = self.get_by_id(agent_id)
        if not db_agent:
            return False
            
        self.db.delete(db_agent)
        self.db.commit()
        return True

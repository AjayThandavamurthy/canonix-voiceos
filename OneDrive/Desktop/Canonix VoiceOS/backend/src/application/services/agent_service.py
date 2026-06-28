import uuid
from typing import List, Optional, Union
from src.domain.models.agent import Agent
from src.domain.repositories.agent_repository import AgentRepository

class AgentService:
    """
    Service layer containing business logic for Agent management.
    Ensures security checks (e.g. organization checks) and input validation.
    """

    def __init__(self, repository: AgentRepository):
        self.repository = repository

    def create_agent(self, organization_id: Union[uuid.UUID, str], agent_data: dict) -> Agent:
        """Create a new agent within the specified organization."""
        org_id = uuid.UUID(str(organization_id))
        
        # Validation
        name = agent_data.get("name")
        if not name or not name.strip():
            raise ValueError("Agent name cannot be empty")
            
        agent_data["name"] = name.strip()
        
        # Optional validation for voice_provider, language, etc.
        return self.repository.create(org_id, agent_data)

    def get_agent(self, agent_id: Union[uuid.UUID, str], organization_id: Union[uuid.UUID, str]) -> Optional[Agent]:
        """Get an agent by ID, verifying that it belongs to the given organization."""
        a_id = uuid.UUID(str(agent_id))
        org_id = uuid.UUID(str(organization_id))
        
        agent = self.repository.get_by_id(a_id)
        if not agent:
            return None
            
        if agent.organization_id != org_id:
            raise PermissionError("Access denied: Agent belongs to a different organization")
            
        return agent

    def list_agents(self, organization_id: Union[uuid.UUID, str]) -> List[Agent]:
        """List all agents belonging to a specific organization."""
        org_id = uuid.UUID(str(organization_id))
        return self.repository.list_by_organization(org_id)

    def update_agent(
        self, agent_id: Union[uuid.UUID, str], organization_id: Union[uuid.UUID, str], agent_data: dict
    ) -> Optional[Agent]:
        """Update an agent after validating organization ownership and inputs."""
        a_id = uuid.UUID(str(agent_id))
        org_id = uuid.UUID(str(organization_id))
        
        agent = self.repository.get_by_id(a_id)
        if not agent:
            return None
            
        if agent.organization_id != org_id:
            raise PermissionError("Access denied: Cannot update agent from another organization")
            
        # Validation if name is updated
        if "name" in agent_data:
            name = agent_data["name"]
            if not name or not name.strip():
                raise ValueError("Agent name cannot be empty")
            agent_data["name"] = name.strip()

        return self.repository.update(a_id, agent_data)

    def delete_agent(self, agent_id: Union[uuid.UUID, str], organization_id: Union[uuid.UUID, str]) -> bool:
        """Delete an agent after validating organization ownership."""
        a_id = uuid.UUID(str(agent_id))
        org_id = uuid.UUID(str(organization_id))
        
        agent = self.repository.get_by_id(a_id)
        if not agent:
            return False
            
        if agent.organization_id != org_id:
            raise PermissionError("Access denied: Cannot delete agent from another organization")
            
        return self.repository.delete(a_id)

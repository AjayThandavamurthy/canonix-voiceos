import uuid
from datetime import datetime, timezone
from src.domain.models.agent import Agent
from src.domain.repositories.agent_repository import AgentRepository
from src.domain.repositories.knowledge_document_repository import KnowledgeDocumentRepository
from src.infrastructure.vapi.vapi_service import VapiService

class AgentDeploymentService:
    """
    S4ervice layerfor matching the deployment of AI Agents to Vapi.
    Implements business rules for syncing agent details and knowledge document metadata.
    """
    def __init__(
        self,
        agent_repository: AgentRepository,
        knowledge_repository: KnowledgeDocumentRepository,
        vapi_service: VapiService
    ):
        self.agent_repository = agent_repository
        self.knowledge_repository = knowledge_repository
        self.vapi_service = vapi_service

    def _get_agent_and_validate(self, agent_id: uuid.UUID, org_id: uuid.UUID) -> Agent:
        agent = self.agent_repository.get_by_id(agent_id)
        if not agent:
            raise ValueError("Agent not found")
        if agent.organization_id != org_id:
            raise PermissionError("Access denied: Agent does not belong to your organization")
        return agent

    def _get_documents_metadata(self, agent_id: uuid.UUID) -> list:
        docs = self.knowledge_repository.list_by_agent(agent_id)
        return [
            {
                "original_filename": d.original_filename,
                "content_type": d.content_type,
                "file_size": d.file_size
            } for d in docs
        ]

    def deploy_agent(self, agent_id: uuid.UUID, org_id: uuid.UUID) -> Agent:
        """Deploy the agent to Vapi, creating an assistant and saving details."""
        agent = self._get_agent_and_validate(agent_id, org_id)

        if agent.is_deployed and agent.vapi_assistant_id:
            # Already deployed, let's sync/update instead of creating a new one
            return self.sync_agent(agent_id, org_id)

        documents = self._get_documents_metadata(agent_id)
        
        # Create assistant on Vapi
        vapi_id = self.vapi_service.create_assistant(
            name=agent.name,
            system_prompt=agent.system_prompt,
            voice_provider=agent.voice_provider,
            voice_id=agent.voice,
            language=agent.language,
            documents=documents
        )

        update_data = {
            "vapi_assistant_id": vapi_id,
            "is_deployed": True,
            "deployment_status": "deployed",
            "last_deployed_at": datetime.now(timezone.utc)
        }

        updated_agent = self.agent_repository.update(agent_id, update_data)
        if not updated_agent:
            raise RuntimeError("Failed to update agent database state after deployment")
        return updated_agent

    def update_agent(self, agent_id: uuid.UUID, org_id: uuid.UUID) -> Agent:
        """Alias for sync_agent when updating deployment configs."""
        return self.sync_agent(agent_id, org_id)

    def sync_agent(self, agent_id: uuid.UUID, org_id: uuid.UUID) -> Agent:
        """Sync local agent configurations and knowledge documents to Vapi."""
        agent = self._get_agent_and_validate(agent_id, org_id)

        if not agent.vapi_assistant_id:
            # If not yet deployed, deploy it first
            return self.deploy_agent(agent_id, org_id)

        documents = self._get_documents_metadata(agent_id)

        # Update assistant on Vapi
        success = self.vapi_service.update_assistant(
            vapi_assistant_id=agent.vapi_assistant_id,
            name=agent.name,
            system_prompt=agent.system_prompt,
            voice_provider=agent.voice_provider,
            voice_id=agent.voice,
            language=agent.language,
            documents=documents
        )

        if not success:
            raise RuntimeError("Vapi assistant synchronization failed")

        update_data = {
            "deployment_status": "synced",
            "last_deployed_at": datetime.now(timezone.utc)
        }

        updated_agent = self.agent_repository.update(agent_id, update_data)
        if not updated_agent:
            raise RuntimeError("Failed to update agent database state after sync")
        return updated_agent

    def delete_deployment(self, agent_id: uuid.UUID, org_id: uuid.UUID) -> Agent:
        """Delete assistant from Vapi and clear deployment states locally."""
        agent = self._get_agent_and_validate(agent_id, org_id)

        if agent.vapi_assistant_id:
            # Delete from Vapi
            self.vapi_service.delete_assistant(agent.vapi_assistant_id)

        update_data = {
            "vapi_assistant_id": None,
            "is_deployed": False,
            "deployment_status": "undeployed",
            "last_deployed_at": None
        }

        updated_agent = self.agent_repository.update(agent_id, update_data)
        if not updated_agent:
            raise RuntimeError("Failed to update agent database state after undeployment")
        return updated_agent

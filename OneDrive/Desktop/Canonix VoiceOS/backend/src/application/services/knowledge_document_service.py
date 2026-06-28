import uuid
from typing import List, Optional, Union
from src.domain.models.knowledge_document import KnowledgeDocument
from src.domain.repositories.knowledge_document_repository import KnowledgeDocumentRepository
from src.domain.repositories.agent_repository import AgentRepository

class KnowledgeDocumentService:
    """
    Service layer containing business logic for Knowledge Document management.
    Handles ownership validation, filename checks, and file path validations.
    """

    def __init__(self, repository: KnowledgeDocumentRepository, agent_repository: AgentRepository):
        self.repository = repository
        self.agent_repository = agent_repository

    def create_document(
        self,
        organization_id: Union[uuid.UUID, str],
        agent_id: Union[uuid.UUID, str],
        document_data: dict
    ) -> KnowledgeDocument:
        """Create a new knowledge document after validating inputs and agent ownership."""
        org_uuid = uuid.UUID(str(organization_id))
        agent_uuid = uuid.UUID(str(agent_id))

        # Check if agent exists and belongs to organization
        agent = self.agent_repository.get_by_id(agent_uuid)
        if not agent:
            raise ValueError("Agent not found")
        if agent.organization_id != org_uuid:
            raise PermissionError("Access denied: Agent does not belong to your organization")

        # Check required fields
        original_filename = document_data.get("original_filename")
        file_path = document_data.get("file_path")

        if not original_filename or not original_filename.strip():
            raise ValueError("Uploaded filename is required")
        if not file_path or not file_path.strip():
            raise ValueError("File path is required")

        # Set default name to original filename if not provided
        if "name" not in document_data or not document_data["name"]:
            document_data["name"] = original_filename.strip()

        return self.repository.create(org_uuid, agent_uuid, document_data)

    def get_document(self, document_id: Union[uuid.UUID, str], organization_id: Union[uuid.UUID, str]) -> Optional[KnowledgeDocument]:
        """Retrieve a document, ensuring it belongs to the active organization."""
        doc_uuid = uuid.UUID(str(document_id))
        org_uuid = uuid.UUID(str(organization_id))

        doc = self.repository.get_by_id(doc_uuid)
        if not doc:
            return None
        if doc.organization_id != org_uuid:
            raise PermissionError("Access denied: Document belongs to a different organization")

        return doc

    def list_documents(self, agent_id: Union[uuid.UUID, str], organization_id: Union[uuid.UUID, str]) -> List[KnowledgeDocument]:
        """List all documents for an agent, ensuring the agent belongs to the organization."""
        agent_uuid = uuid.UUID(str(agent_id))
        org_uuid = uuid.UUID(str(organization_id))

        # Check agent ownership
        agent = self.agent_repository.get_by_id(agent_uuid)
        if not agent or agent.organization_id != org_uuid:
            raise PermissionError("Access denied: Agent does not belong to your organization")

        return self.repository.list_by_agent(agent_uuid)

    def update_document(
        self,
        document_id: Union[uuid.UUID, str],
        organization_id: Union[uuid.UUID, str],
        document_data: dict
    ) -> Optional[KnowledgeDocument]:
        """Update document metadata, ensuring organization ownership."""
        doc_uuid = uuid.UUID(str(document_id))
        org_uuid = uuid.UUID(str(organization_id))

        doc = self.repository.get_by_id(doc_uuid)
        if not doc:
            return None
        if doc.organization_id != org_uuid:
            raise PermissionError("Access denied: Cannot update document from another organization")

        return self.repository.update(doc_uuid, document_data)

    def delete_document(self, document_id: Union[uuid.UUID, str], organization_id: Union[uuid.UUID, str]) -> bool:
        """Delete a document record, ensuring organization ownership."""
        doc_uuid = uuid.UUID(str(document_id))
        org_uuid = uuid.UUID(str(organization_id))

        doc = self.repository.get_by_id(doc_uuid)
        if not doc:
            return False
        if doc.organization_id != org_uuid:
            raise PermissionError("Access denied: Cannot delete document from another organization")

        return self.repository.delete(doc_uuid)

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
import uuid

from src.infrastructure.database.session import get_db
from src.infrastructure.auth.supabase import get_current_user
from src.domain.repositories.organization_repository import OrganizationRepository
from src.application.services.organization_service import OrganizationService
from src.domain.repositories.agent_repository import AgentRepository
from src.application.services.agent_service import AgentService
from src.domain.repositories.knowledge_document_repository import KnowledgeDocumentRepository
from src.application.services.knowledge_document_service import KnowledgeDocumentService
from src.infrastructure.vapi.vapi_service import VapiService
from src.application.services.agent_deployment_service import AgentDeploymentService
from src.domain.models.organization_user import OrganizationUser


def get_organization_repository(db: Session = Depends(get_db)) -> OrganizationRepository:
    """Dependency provider for OrganizationRepository."""
    return OrganizationRepository(db)


def get_organization_service(
    repository: OrganizationRepository = Depends(get_organization_repository),
) -> OrganizationService:
    """Dependency provider for OrganizationService."""
    return OrganizationService(repository)


def get_agent_repository(db: Session = Depends(get_db)) -> AgentRepository:
    """Dependency provider for AgentRepository."""
    return AgentRepository(db)


def get_agent_service(
    repository: AgentRepository = Depends(get_agent_repository),
) -> AgentService:
    """Dependency provider for AgentService."""
    return AgentService(repository)


def get_knowledge_document_repository(db: Session = Depends(get_db)) -> KnowledgeDocumentRepository:
    """Dependency provider for KnowledgeDocumentRepository."""
    return KnowledgeDocumentRepository(db)


def get_knowledge_document_service(
    repository: KnowledgeDocumentRepository = Depends(get_knowledge_document_repository),
    agent_repository: AgentRepository = Depends(get_agent_repository),
) -> KnowledgeDocumentService:
    """Dependency provider for KnowledgeDocumentService."""
    return KnowledgeDocumentService(repository, agent_repository)


def get_vapi_service() -> VapiService:
    """Dependency provider for VapiService."""
    return VapiService()


def get_agent_deployment_service(
    agent_repository: AgentRepository = Depends(get_agent_repository),
    knowledge_repository: KnowledgeDocumentRepository = Depends(get_knowledge_document_repository),
    vapi_service: VapiService = Depends(get_vapi_service)
) -> AgentDeploymentService:
    """Dependency provider for AgentDeploymentService."""
    return AgentDeploymentService(agent_repository, knowledge_repository, vapi_service)


def get_active_organization_id(
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> uuid.UUID:
    """
    Resolve the active organization ID for the authenticated user.
    Throws a 403 error if the user is not associated with any organization.
    """
    user_id = uuid.UUID(user.get("sub"))
    mapping = db.query(OrganizationUser).filter(OrganizationUser.user_id == user_id).first()
    if not mapping:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User does not belong to any organization. Please complete setup first."
        )
    return mapping.organization_id

from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
import uuid

from src.interfaces.api.dependencies import (
    get_agent_service, 
    get_active_organization_id,
    get_agent_deployment_service
)
from src.application.services.agent_service import AgentService
from src.application.services.agent_deployment_service import AgentDeploymentService
from src.interfaces.api.v1.schemas.agent import (
    AgentCreate,
    AgentUpdate,
    AgentResponse,
    AgentDeploymentResponse,
)

router = APIRouter(prefix="/agents")


@router.post("", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
def create_new_agent(
    payload: AgentCreate,
    org_id: uuid.UUID = Depends(get_active_organization_id),
    service: AgentService = Depends(get_agent_service),
):
    """Create a new AI agent for the active organization."""
    try:
        agent_data = payload.model_dump(exclude_unset=True)
        return service.create_agent(organization_id=org_id, agent_data=agent_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("", response_model=List[AgentResponse])
def get_all_agents(
    org_id: uuid.UUID = Depends(get_active_organization_id),
    service: AgentService = Depends(get_agent_service),
):
    """Retrieve all AI agents belonging to the active organization."""
    return service.list_agents(organization_id=org_id)


@router.get("/{agent_id}", response_model=AgentResponse)
def get_agent_details(
    agent_id: uuid.UUID,
    org_id: uuid.UUID = Depends(get_active_organization_id),
    service: AgentService = Depends(get_agent_service),
):
    """Retrieve details of a specific AI agent."""
    try:
        agent = service.get_agent(agent_id=agent_id, organization_id=org_id)
        if not agent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Agent not found",
            )
        return agent
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )


@router.patch("/{agent_id}", response_model=AgentResponse)
def update_agent_details(
    agent_id: uuid.UUID,
    payload: AgentUpdate,
    org_id: uuid.UUID = Depends(get_active_organization_id),
    service: AgentService = Depends(get_agent_service),
):
    """Update details of an existing AI agent."""
    try:
        agent_data = payload.model_dump(exclude_unset=True)
        agent = service.update_agent(agent_id=agent_id, organization_id=org_id, agent_data=agent_data)
        if not agent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Agent not found",
            )
        return agent
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.delete("/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_agent(
    agent_id: uuid.UUID,
    org_id: uuid.UUID = Depends(get_active_organization_id),
    service: AgentService = Depends(get_agent_service),
):
    """Delete an AI agent from the organization."""
    try:
        success = service.delete_agent(agent_id=agent_id, organization_id=org_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Agent not found",
            )
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )


# ==========================================
# Deployment Routes
# ==========================================

@router.post("/{agent_id}/deploy", response_model=AgentResponse)
def deploy_agent_to_vapi(
    agent_id: uuid.UUID,
    org_id: uuid.UUID = Depends(get_active_organization_id),
    deployment_service: AgentDeploymentService = Depends(get_agent_deployment_service)
):
    """Deploy the AI Agent as a Vapi voice assistant."""
    try:
        return deployment_service.deploy_agent(agent_id=agent_id, org_id=org_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.patch("/{agent_id}/deploy", response_model=AgentResponse)
def sync_agent_deployment(
    agent_id: uuid.UUID,
    org_id: uuid.UUID = Depends(get_active_organization_id),
    deployment_service: AgentDeploymentService = Depends(get_agent_deployment_service)
):
    """Sync/Update the AI Agent configurations on Vapi."""
    try:
        return deployment_service.sync_agent(agent_id=agent_id, org_id=org_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.delete("/{agent_id}/deploy", response_model=AgentResponse)
def undeploy_agent_from_vapi(
    agent_id: uuid.UUID,
    org_id: uuid.UUID = Depends(get_active_organization_id),
    deployment_service: AgentDeploymentService = Depends(get_agent_deployment_service)
):
    """Delete the Vapi assistant and clear deployment info."""
    try:
        return deployment_service.delete_deployment(agent_id=agent_id, org_id=org_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/{agent_id}/deployment", response_model=AgentDeploymentResponse)
def get_agent_deployment_details(
    agent_id: uuid.UUID,
    org_id: uuid.UUID = Depends(get_active_organization_id),
    service: AgentService = Depends(get_agent_service)
):
    """Retrieve Vapi deployment fields for a specific AI agent."""
    try:
        agent = service.get_agent(agent_id=agent_id, organization_id=org_id)
        if not agent:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")
        return agent
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))

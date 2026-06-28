from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
import uuid

from src.infrastructure.auth.supabase import get_current_user
from src.interfaces.api.dependencies import get_organization_service
from src.application.services.organization_service import OrganizationService
from src.interfaces.api.v1.schemas.organization import (
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationResponse,
)

router = APIRouter(prefix="/organizations")


@router.post("", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
def create_org(
    payload: OrganizationCreate,
    user: dict = Depends(get_current_user),
    service: OrganizationService = Depends(get_organization_service),
):
    """
    Create a new organization and assign the authenticated user as the owner.
    """
    user_id = user.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User identity not found in credentials",
        )

    # Map request body properties to database properties
    # Note: request body fields: email/phone, database fields: business_email/business_phone
    create_data = {
        "business_email": payload.email,
        "business_phone": payload.phone,
        "industry": payload.industry,
        "website": payload.website,
        "timezone": payload.timezone,
    }

    try:
        org = service.create_organization(
            user_id=user_id, name=payload.name, **create_data
        )
        return org
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/me", response_model=List[OrganizationResponse])
def get_my_orgs(
    user: dict = Depends(get_current_user),
    service: OrganizationService = Depends(get_organization_service),
):
    """
    Retrieve all organizations associated with the current authenticated user.
    """
    user_id = user.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User identity not found in credentials",
        )

    return service.get_user_organizations(user_id)


@router.patch("/{organization_id}", response_model=OrganizationResponse)
def update_org(
    organization_id: uuid.UUID,
    payload: OrganizationUpdate,
    user: dict = Depends(get_current_user),
    service: OrganizationService = Depends(get_organization_service),
):
    """
    Update an organization's details.
    """
    update_data = {k: v for k, v in payload.model_dump(exclude_unset=True).items()}
    
    try:
        org = service.update_organization(organization_id, **update_data)
        if not org:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Organization not found",
            )
        return org
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

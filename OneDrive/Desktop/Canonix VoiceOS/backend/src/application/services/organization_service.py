import uuid
from typing import Optional, List, Union
from src.domain.models.organization import Organization
from src.domain.repositories.organization_repository import OrganizationRepository


class OrganizationService:
    """
    Service layer containing all business logic for managing organizations.
    Stands between API/Interface layer and Domain Repository layer.
    """

    def __init__(self, repository: OrganizationRepository):
        self.repository = repository

    def create_organization(self, user_id: Union[uuid.UUID, str], name: str, **kwargs) -> Organization:
        """
        Create a new organization and associate the creator as its 'owner'.
        """
        # Business logic validation
        cleaned_name = name.strip()
        if not cleaned_name:
            raise ValueError("Organization name cannot be empty")

        if not user_id:
            raise ValueError("User ID is required to create an organization")

        # Create organization
        org = self.repository.create(name=cleaned_name, **kwargs)

        # Associate user as owner
        self.repository.add_user(org_id=org.id, user_id=user_id, role="owner")

        return org

    def get_organization(self, org_id: Union[uuid.UUID, str]) -> Optional[Organization]:
        """Retrieve an organization by its ID."""
        if not org_id:
            raise ValueError("Organization ID is required")
        return self.repository.get_by_id(org_id)

    def get_user_organizations(self, user_id: Union[uuid.UUID, str]) -> List[Organization]:
        """Retrieve all organizations associated with a specific user."""
        if not user_id:
            raise ValueError("User ID is required")
        return self.repository.get_by_user(user_id)

    def update_organization(self, org_id: Union[uuid.UUID, str], **kwargs) -> Optional[Organization]:
        """
        Update fields on an existing organization.
        Validates name if it's being updated.
        """
        if not org_id:
            raise ValueError("Organization ID is required")

        if "name" in kwargs:
            cleaned_name = kwargs["name"].strip()
            if not cleaned_name:
                raise ValueError("Organization name cannot be empty")
            kwargs["name"] = cleaned_name

        return self.repository.update(org_id, **kwargs)

    def delete_organization(self, org_id: Union[uuid.UUID, str]) -> bool:
        """Delete an organization by ID."""
        if not org_id:
            raise ValueError("Organization ID is required")
        return self.repository.delete(org_id)

import uuid
from typing import Optional, List, Union
from sqlalchemy.orm import Session
from src.domain.models.organization import Organization
from src.domain.models.organization_user import OrganizationUser


class OrganizationRepository:
    """
    SQLAlchemy repository implementation for the Organization domain model.
    Handles all direct database CRUD operations for organizations.
    """

    def __init__(self, db: Session):
        self.db = db

    def _to_uuid(self, val: Union[uuid.UUID, str]) -> uuid.UUID:
        """Helper to ensure ID is a UUID object."""
        if isinstance(val, str):
            return uuid.UUID(val)
        return val

    def get_by_id(self, org_id: Union[uuid.UUID, str]) -> Optional[Organization]:
        """Retrieve an organization by its unique UUID."""
        uuid_val = self._to_uuid(org_id)
        return self.db.query(Organization).filter(Organization.id == uuid_val).first()

    def create(self, name: str, **kwargs) -> Organization:
        """
        Create a new organization with the given name and optional attributes.
        Commits the transaction and returns the refreshed model.
        """
        org = Organization(name=name, **kwargs)
        self.db.add(org)
        self.db.commit()
        self.db.refresh(org)
        return org

    def get_by_user(self, user_id: Union[uuid.UUID, str]) -> List[Organization]:
        """
        Retrieve all organizations associated with a specific user ID
        through the organization_users link table.
        """
        uuid_val = self._to_uuid(user_id)
        return (
            self.db.query(Organization)
            .join(OrganizationUser, Organization.id == OrganizationUser.organization_id)
            .filter(OrganizationUser.user_id == uuid_val)
            .all()
        )

    def update(self, org_id: Union[uuid.UUID, str], **kwargs) -> Optional[Organization]:
        """
        Update an existing organization's attributes.
        Returns the updated organization or None if not found.
        """
        org = self.get_by_id(org_id)
        if not org:
            return None

        for key, value in kwargs.items():
            if hasattr(org, key):
                setattr(org, key, value)

        self.db.commit()
        self.db.refresh(org)
        return org

    def delete(self, org_id: Union[uuid.UUID, str]) -> bool:
        """
        Delete an organization by ID.
        Returns True if deleted, False if not found.
        """
        org = self.get_by_id(org_id)
        if not org:
            return False

        self.db.delete(org)
        self.db.commit()
        return True

    def add_user(self, org_id: Union[uuid.UUID, str], user_id: Union[uuid.UUID, str], role: str) -> OrganizationUser:
        """
        Associate a user to an organization with a specific role.
        """
        uuid_org = self._to_uuid(org_id)
        uuid_user = self._to_uuid(user_id)
        org_user = OrganizationUser(organization_id=uuid_org, user_id=uuid_user, role=role)
        self.db.add(org_user)
        self.db.commit()
        return org_user


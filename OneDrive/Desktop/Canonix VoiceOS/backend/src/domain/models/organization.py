from sqlalchemy import Column, String, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid
from .base import Base

class Organization(Base):
    __tablename__ = "organizations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    logo_url = Column(String, nullable=True)
    description = Column(String, nullable=True)
    industry = Column(String, nullable=True)
    website = Column(String, nullable=True)
    address = Column(String, nullable=True)
    business_type = Column(String, nullable=True)
    business_email = Column(String, nullable=True)
    business_phone = Column(String, nullable=True)
    country = Column(String, nullable=True)
    timezone = Column(String, nullable=True)
    currency = Column(String, nullable=True)
    languages_supported = Column(JSONB, nullable=True)
    emergency_contact = Column(String, nullable=True)
    status = Column(String, default="open")
    working_hours = Column(JSONB, nullable=True)
    
    users = relationship("OrganizationUser", back_populates="organization")
    agents = relationship("Agent", back_populates="organization")

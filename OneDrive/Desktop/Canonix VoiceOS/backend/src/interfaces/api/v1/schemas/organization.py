import uuid
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, EmailStr, Field

class OrganizationBase(BaseModel):
    name: str
    industry: Optional[str] = None
    business_email: Optional[str] = None
    business_phone: Optional[str] = None
    website: Optional[str] = None
    timezone: Optional[str] = None
    logo_url: Optional[str] = None
    description: Optional[str] = None
    address: Optional[str] = None
    business_type: Optional[str] = None
    country: Optional[str] = None
    currency: Optional[str] = None
    languages_supported: Optional[List[str]] = None
    emergency_contact: Optional[str] = None
    status: Optional[str] = "open"
    working_hours: Optional[Dict[str, Any]] = None

class OrganizationCreate(BaseModel):
    name: str = Field(..., min_length=1)
    industry: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    timezone: Optional[str] = None

class OrganizationUpdate(BaseModel):
    name: Optional[str] = None
    industry: Optional[str] = None
    logo_url: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None
    address: Optional[str] = None
    business_type: Optional[str] = None
    business_email: Optional[str] = None
    business_phone: Optional[str] = None
    country: Optional[str] = None
    timezone: Optional[str] = None
    currency: Optional[str] = None
    languages_supported: Optional[List[str]] = None
    emergency_contact: Optional[str] = None
    status: Optional[str] = None
    working_hours: Optional[Dict[str, Any]] = None

class OrganizationResponse(BaseModel):
    id: uuid.UUID
    name: str
    industry: Optional[str] = None
    business_email: Optional[str] = None
    business_phone: Optional[str] = None
    website: Optional[str] = None
    timezone: Optional[str] = None
    logo_url: Optional[str] = None
    description: Optional[str] = None
    address: Optional[str] = None
    business_type: Optional[str] = None
    country: Optional[str] = None
    currency: Optional[str] = None
    languages_supported: Optional[List[str]] = None
    emergency_contact: Optional[str] = None
    status: str
    working_hours: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True

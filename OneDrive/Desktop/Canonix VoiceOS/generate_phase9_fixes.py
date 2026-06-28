import os

# Fix Database Relationships
base_dir = "backend/src/domain/models"

user_update = """from sqlalchemy import Column, String, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from .base import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, index=True, nullable=False)
    is_active = Column(Boolean, default=True)
    full_name = Column(String, nullable=True)
    
    organizations = relationship("OrganizationUser", back_populates="user")
"""
with open(os.path.join(base_dir, "user.py"), "w") as f: f.write(user_update)

org_update = """from sqlalchemy import Column, String, JSON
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
"""
with open(os.path.join(base_dir, "organization.py"), "w") as f: f.write(org_update)

org_user_update = """from sqlalchemy import Column, ForeignKey, String
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from .base import Base

class OrganizationUser(Base):
    __tablename__ = "organization_users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role = Column(String, nullable=False)
    
    organization = relationship("Organization", back_populates="users")
    user = relationship("User", back_populates="organizations")
"""
with open(os.path.join(base_dir, "organization_user.py"), "w") as f: f.write(org_user_update)

agent_update = """from sqlalchemy import Column, String, ForeignKey, Float, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid
from .base import Base

class Agent(Base):
    __tablename__ = "agents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    
    voice_provider = Column(String, nullable=True)
    voice = Column(String, nullable=True)
    language = Column(String, nullable=True)
    
    greeting_message = Column(String, nullable=True)
    personality = Column(String, nullable=True)
    temperature = Column(Float, default=0.7)
    system_prompt = Column(String, nullable=True)
    conversation_style = Column(String, nullable=True)
    fallback_message = Column(String, nullable=True)
    
    max_conversation_duration = Column(Integer, default=600)
    silence_timeout = Column(Integer, default=10)
    
    transfer_behaviour = Column(String, nullable=True)
    business_hours_behaviour = Column(String, nullable=True)
    
    organization = relationship("Organization", back_populates="agents")
"""
with open(os.path.join(base_dir, "agent.py"), "w") as f: f.write(agent_update)

# Fix Security
auth_update = """from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
import os

security = HTTPBearer()
SUPABASE_JWT_SECRET = os.environ.get("SUPABASE_JWT_SECRET", "super-secret-jwt-token-with-at-least-32-characters")

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SUPABASE_JWT_SECRET, algorithms=["HS256"], audience="authenticated")
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return payload
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
"""
os.makedirs("backend/src/infrastructure/auth", exist_ok=True)
with open("backend/src/infrastructure/auth/supabase.py", "w") as f: f.write(auth_update)

print("Critical Phase 9 Fixes Applied.")

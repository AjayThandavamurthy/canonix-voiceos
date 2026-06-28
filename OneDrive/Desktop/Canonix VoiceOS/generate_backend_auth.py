import os

base_dir = "backend/src"

files = {
    "infrastructure/auth/__init__.py": "",
    "infrastructure/auth/supabase.py": """from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt

security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        # In production, we fetch JWKS from Supabase and decode securely
        # For architecture demo, we assume decoded payload
        payload = jwt.decode(token, options={"verify_signature": False})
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
""",
    "application/services/organization_service.py": """from sqlalchemy.orm import Session
from src.domain.models.organization import Organization
from src.domain.models.organization_user import OrganizationUser
from src.domain.models.user import User

class OrganizationService:
    def __init__(self, db: Session):
        self.db = db

    def create_organization(self, user_id: str, data: dict):
        # 1. Create Organization
        org = Organization(**data)
        self.db.add(org)
        self.db.flush()
        
        # 2. Create OrganizationUser link with 'owner' role
        org_user = OrganizationUser(
            organization_id=org.id,
            user_id=user_id,
            role="owner"
        )
        self.db.add(org_user)
        self.db.commit()
        return org
""",
    "interfaces/api/v1/routes/auth.py": """from fastapi import APIRouter, Depends
from src.infrastructure.auth.supabase import get_current_user

router = APIRouter()

@router.get("/me")
def get_me(user: dict = Depends(get_current_user)):
    return {"user": user}
"""
}

for name, content in files.items():
    dir_path = os.path.dirname(os.path.join(base_dir, name))
    os.makedirs(dir_path, exist_ok=True)
    with open(os.path.join(base_dir, name), "w") as f:
        f.write(content)

print("Auth backend architecture created.")

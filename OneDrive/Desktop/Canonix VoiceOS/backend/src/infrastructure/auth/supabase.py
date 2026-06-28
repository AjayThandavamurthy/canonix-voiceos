"""
FastAPI authentication dependencies.

Provides get_current_user and get_current_organization dependencies
that extract and verify the JWT from the Authorization header,
then resolve the user's organization membership.
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import uuid

from src.infrastructure.database.session import get_db
from src.domain.models.user import User
from src.infrastructure.auth.jwt_verifier import get_jwt_verifier

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> dict:
    """
    Extract and verify the JWT from the Authorization header.
    Returns the decoded JWT payload containing user information.

    The payload includes at minimum:
    - sub: the user's Supabase UID
    - email: the user's email
    - aud: "authenticated"
    - iss: the Supabase issuer URL
    """
    token = credentials.credentials
    try:
        verifier = get_jwt_verifier()
        payload = verifier.verify(token)
        user_id_str = payload.get("sub")
        if not user_id_str:
            raise ValueError("Token payload missing 'sub' claim")

        # Automatically provision the user locally if they don't exist
        user_uuid = uuid.UUID(user_id_str)
        local_user = db.query(User).filter(User.id == user_uuid).first()
        if not local_user:
            # Generate a friendly full name from email if not present
            email = payload.get("email", "")
            full_name = payload.get("user_metadata", {}).get("full_name") or email.split("@")[0]
            
            new_user = User(
                id=user_uuid,
                email=email,
                is_active=True,
                full_name=full_name,
            )
            db.add(new_user)
            db.commit()
            db.refresh(new_user)

        return payload
    except Exception as e:
        import traceback
        print("JWT Verification failed:", e)
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Could not validate credentials: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )

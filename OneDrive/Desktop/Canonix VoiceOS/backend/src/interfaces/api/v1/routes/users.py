from fastapi import APIRouter, Depends
from src.infrastructure.auth.supabase import get_current_user

router = APIRouter()

@router.get("/me")
def get_me(user: dict = Depends(get_current_user)):
    """
    Returns the authenticated user details from the Supabase JWT.
    """
    return {
        "id": user.get("sub"),
        "email": user.get("email"),
        "role": user.get("role", "authenticated"),
    }

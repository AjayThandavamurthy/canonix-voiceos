from fastapi import APIRouter
from src.interfaces.api.v1.routes.users import router as users_router
from src.interfaces.api.v1.routes.organization import router as org_router
from src.interfaces.api.v1.routes.agent import router as agent_router
from src.interfaces.api.v1.routes.knowledge import router as knowledge_router

router = APIRouter()

router.include_router(users_router, tags=["users"])
router.include_router(org_router, tags=["organizations"])
router.include_router(agent_router, tags=["agents"])
router.include_router(knowledge_router, tags=["knowledge"])

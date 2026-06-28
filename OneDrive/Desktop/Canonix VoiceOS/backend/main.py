from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.interfaces.api.v1.routes import router as api_router
from src.infrastructure.config import settings

app = FastAPI(title="Canonix VoiceOS API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")

@app.get("/health")
def health_check():
    return {"status": "ok", "environment": settings.ENVIRONMENT}

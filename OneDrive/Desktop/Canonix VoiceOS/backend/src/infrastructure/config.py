from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    ENVIRONMENT: str = "development"
    DATABASE_URL: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/canonix"

    # Supabase (default fallback)
    SUPABASE_URL: str = ""

    # Vapi configurations
    VAPI_API_KEY: str = "mock_vapi_key"
    VAPI_BASE_URL: str = "https://api.vapi.ai"

    # Auth configuration (can be overridden via environment)
    AUTH_JWKS_URL: str = ""
    AUTH_ISSUER: str = ""
    AUTH_AUDIENCE: str = "authenticated"
    AUTH_ALGORITHMS: List[str] = ["RS256", "ES256"]
    AUTH_JWKS_CACHE_TTL: int = 3600
    AUTH_CLOCK_SKEW_TOLERANCE: int = 0  # leeway in seconds

    @property
    def jwks_url(self) -> str:
        """The JWKS endpoint URL, either configured directly or derived from SUPABASE_URL."""
        if self.AUTH_JWKS_URL:
            return self.AUTH_JWKS_URL
        if not self.SUPABASE_URL:
            raise ValueError(
                "Neither AUTH_JWKS_URL nor SUPABASE_URL is configured. "
                "Please configure one of these in backend/.env"
            )
        return f"{self.SUPABASE_URL.rstrip('/')}/auth/v1/.well-known/jwks.json"

    @property
    def issuer(self) -> str:
        """The expected JWT issuer, either configured directly or derived from SUPABASE_URL."""
        if self.AUTH_ISSUER:
            return self.AUTH_ISSUER
        if not self.SUPABASE_URL:
            raise ValueError(
                "Neither AUTH_ISSUER nor SUPABASE_URL is configured. "
                "Please configure one of these in backend/.env"
            )
        return f"{self.SUPABASE_URL.rstrip('/')}/auth/v1"

    class Config:
        env_file = ".env"


settings = Settings()


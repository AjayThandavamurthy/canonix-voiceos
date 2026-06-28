"""
JWKS-based JWT verification for provider-independent Authentication.

Fetches public keys from the JWKS endpoint, caches them,
and uses them to verify JWT signatures. Supports automatic key rotation
by re-fetching keys when an unknown kid is encountered.
"""

import time
import threading
from typing import Optional, List

import httpx
import jwt
from jwt import PyJWK, PyJWKSet

from src.infrastructure.config import settings


class JWKSClient:
    """Fetches and caches JWKS public keys from an OIDC provider."""

    def __init__(self, jwks_url: str, cache_ttl_seconds: int = 3600):
        self._jwks_url = jwks_url
        self._cache_ttl = cache_ttl_seconds
        self._jwk_set: Optional[PyJWKSet] = None
        self._last_fetched: float = 0
        self._lock = threading.Lock()

    def _fetch_jwks(self) -> PyJWKSet:
        """Fetch JWKS from the remote endpoint."""
        response = httpx.get(self._jwks_url, timeout=10)
        response.raise_for_status()
        return PyJWKSet.from_dict(response.json())

    def _ensure_loaded(self) -> None:
        """Load JWKS if not cached or if cache has expired."""
        now = time.time()
        if self._jwk_set is None or (now - self._last_fetched) > self._cache_ttl:
            with self._lock:
                # Double-check after acquiring lock
                if self._jwk_set is None or (now - self._last_fetched) > self._cache_ttl:
                    self._jwk_set = self._fetch_jwks()
                    self._last_fetched = time.time()

    def get_signing_key(self, kid: str) -> PyJWK:
        """
        Get the signing key for a given kid.
        If the kid is not found in the cache, re-fetch JWKS once
        to handle key rotation.
        """
        self._ensure_loaded()
        assert self._jwk_set is not None

        # Try to find the key
        for key in self._jwk_set.keys:
            if key.key_id == kid:
                return key

        # Key not found — force refresh in case of rotation
        with self._lock:
            self._jwk_set = self._fetch_jwks()
            self._last_fetched = time.time()

        for key in self._jwk_set.keys:
            if key.key_id == kid:
                return key

        raise ValueError(f"No key found for kid: {kid}")


class JWTVerifier:
    """Verifies JWTs using JWKS public keys, decoupled from specific providers."""

    def __init__(
        self,
        jwks_client: JWKSClient,
        issuer: str,
        audience: str = "authenticated",
        algorithms: List[str] = None,
        leeway: int = 0,
    ):
        self._jwks_client = jwks_client
        self._issuer = issuer
        self._audience = audience
        self._algorithms = algorithms or ["RS256"]
        self._leeway = leeway

    def verify(self, token: str) -> dict:
        """
        Decode and verify a JWT token.

        Checks:
        - Signature (via JWKS public key)
        - Expiration (exp) with leeway (clock skew tolerance)
        - Issuer (iss)
        - Audience (aud)

        Returns the decoded payload on success.
        Raises an exception on failure.
        """
        # Decode header without verification to get the kid
        unverified_header = jwt.get_unverified_header(token)
        kid = unverified_header.get("kid")
        if not kid:
            raise ValueError("JWT header missing 'kid'")

        # Get the public key
        signing_key = self._jwks_client.get_signing_key(kid)

        # Decode and verify
        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=self._algorithms,
            audience=self._audience,
            issuer=self._issuer,
            leeway=self._leeway,
        )

        return payload


def _build_jwks_client() -> JWKSClient:
    """Build a JWKSClient from application settings."""
    return JWKSClient(
        jwks_url=settings.jwks_url,
        cache_ttl_seconds=settings.AUTH_JWKS_CACHE_TTL,
    )


def _build_jwt_verifier() -> JWTVerifier:
    """Build a JWTVerifier from application settings."""
    return JWTVerifier(
        jwks_client=_build_jwks_client(),
        issuer=settings.issuer,
        audience=settings.AUTH_AUDIENCE,
        algorithms=settings.AUTH_ALGORITHMS,
        leeway=settings.AUTH_CLOCK_SKEW_TOLERANCE,
    )


# Module-level singleton — created lazily
_jwt_verifier: Optional[JWTVerifier] = None


def get_jwt_verifier() -> JWTVerifier:
    """Get or create the global JWTVerifier instance."""
    global _jwt_verifier
    if _jwt_verifier is None:
        _jwt_verifier = _build_jwt_verifier()
    return _jwt_verifier

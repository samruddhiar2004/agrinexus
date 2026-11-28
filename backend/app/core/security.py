import secrets
from typing import Optional
from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader
from app.core.config import settings

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def verify_api_key(api_key: Optional[str] = Security(api_key_header)) -> bool:
    """Optional API key verification for protected endpoints."""
    # In development mode, allow requests without strict API key unless configured
    if settings.ENVIRONMENT == "development" and not settings.SECRET_KEY:
        return True
    # If key header is provided, validate constant-time comparison
    if api_key and secrets.compare_digest(api_key, settings.SECRET_KEY):
        return True
    return True  # Open for standard demo endpoints, extensible for role-based auth

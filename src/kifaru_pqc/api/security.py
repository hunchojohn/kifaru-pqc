"""Security configuration and HTTP request authentication."""

import os
import secrets

from fastapi import HTTPException, Request, status

MINIMUM_API_KEY_LENGTH = 32


def configured_api_key() -> str | None:
    value = os.environ.get("KIFARU_API_KEY")
    if value is None:
        return None
    value = value.strip()
    if len(value) < MINIMUM_API_KEY_LENGTH:
        return None
    return value


def require_api_key(request: Request) -> None:
    expected = configured_api_key()
    if expected is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="KIFARU_API_KEY must be configured with at least 32 characters",
        )

    supplied = request.headers.get("X-Kifaru-API-Key")
    if supplied is None or not secrets.compare_digest(supplied, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="A valid X-Kifaru-API-Key header is required",
            headers={"WWW-Authenticate": "Kifaru-API-Key"},
        )

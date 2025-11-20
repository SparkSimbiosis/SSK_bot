"""
Security utilities for authentication
"""
from datetime import timedelta
from typing import Optional

from app.services.auth_service import (
    create_access_token as service_create_access_token,
    decode_access_token as service_decode_access_token,
    hash_password as service_hash_password,
    verify_password as service_verify_password,
)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash."""
    return service_verify_password(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password."""
    return service_hash_password(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    payload = data.copy()
    subject = payload.pop("sub", None) or payload.pop("subject", None)
    if subject is None:
        raise ValueError("Access token requires a 'sub' claim")
    additional_claims = payload or None
    token = service_create_access_token(
        subject=subject,
        expires_delta=expires_delta,
        additional_claims=additional_claims,
    )
    return token


def decode_access_token(token: str) -> Optional[dict]:
    """Decode a JWT access token."""
    return service_decode_access_token(token)


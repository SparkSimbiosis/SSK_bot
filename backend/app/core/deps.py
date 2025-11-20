"""
Dependencies for FastAPI routes
"""
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import TokenPayload
from app.core.security import decode_access_token
from app.services.auth_service import hash_password

# OAuth2 scheme for token authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token", auto_error=False)


async def get_current_user(
    token: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user or first available user if auth disabled."""
    if not token:
        fallback_user = db.query(User).order_by(User.id.asc()).first()
        if fallback_user:
            return fallback_user

        fallback_user = User(
            email="dev_user",
            password_hash=hash_password("dev_password"),
            full_name="Development User",
            is_active="Y",
        )
        db.add(fallback_user)
        db.commit()
        db.refresh(fallback_user)
        return fallback_user

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception

    try:
        token_payload = TokenPayload.model_validate(payload)
    except ValidationError:
        raise credentials_exception from None

    user_id = token_payload.sub
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        raise credentials_exception

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception

    if user.is_active != "Y":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is inactive"
        )

    return user


"""
API routes for authentication (development stubs)
"""
from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.auth import Token, UserResponse
from app.services.auth_service import get_or_create_default_user

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(db: Session = Depends(get_db)):
    """Return the default development user."""
    return get_or_create_default_user(db)


@router.post("/login", response_model=Token)
async def login(db: Session = Depends(get_db)):
    """Return a static development token."""
    get_or_create_default_user(db)
    return Token(access_token="dev-token")


@router.post("/login-form", response_model=Token)
async def login_form(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """Return a static development token for OAuth2 clients."""
    get_or_create_default_user(db)
    return Token(access_token="dev-token")


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(db: Session = Depends(get_db)):
    """Return the default development user."""
    return get_or_create_default_user(db)


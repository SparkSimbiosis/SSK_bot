from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.auth import Token, UserRegister, UserResponse
from app.services.auth_service import get_or_create_default_user

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(user_data: UserRegister, db: Session = Depends(get_db)):
    """Stub registration endpoint returning the default development user."""
    user = get_or_create_default_user(db)
    if user_data.full_name:
        user.full_name = user_data.full_name
        db.commit()
        db.refresh(user)
    return user


@router.post("/token", response_model=Token)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> Token:
    """Return a static development token."""
    get_or_create_default_user(db)
    return Token(access_token="dev-token")


@router.get("/me", response_model=UserResponse)
async def read_current_user(db: Session = Depends(get_db)):
    """Return the default development user."""
    return get_or_create_default_user(db)

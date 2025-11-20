"""
Pydantic schemas for Authentication API
"""
from typing import Optional

from pydantic import BaseModel, ConfigDict, model_validator


class UserRegister(BaseModel):
    """Schema for user registration."""

    model_config = ConfigDict(populate_by_name=True)

    email: Optional[str] = None
    username: Optional[str] = None
    password: str
    full_name: Optional[str] = None

    @model_validator(mode="after")
    def ensure_identifier(cls, values):
        if not values.email and not values.username:
            raise ValueError("Either 'email' or 'username' must be provided")
        return values

    def identifier(self) -> str:
        return self.email or self.username  # type: ignore[return-value]


class UserLogin(BaseModel):
    """Schema for user login."""

    model_config = ConfigDict(populate_by_name=True)

    email: Optional[str] = None
    username: Optional[str] = None
    password: str

    @model_validator(mode="after")
    def ensure_identifier(cls, values):
        if not values.email and not values.username:
            raise ValueError("Either 'email' or 'username' must be provided")
        return values

    def identifier(self) -> str:
        return self.email or self.username  # type: ignore[return-value]


class Token(BaseModel):
    """Schema for access token"""
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    """Schema representing JWT payload claims."""
    sub: str
    exp: int


class UserResponse(BaseModel):
    """Schema for user response"""
    id: int
    email: str
    full_name: Optional[str] = None
    plan: str
    is_active: str

    class Config:
        from_attributes = True


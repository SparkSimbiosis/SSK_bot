"""
Pydantic schemas for Client entity
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr


class ClientBase(BaseModel):
    name: str
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    comment: Optional[str] = None


class ClientCreate(ClientBase):
    name: str


class ClientUpdate(BaseModel):
    name: Optional[str] = None
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    comment: Optional[str] = None


class ClientResponse(ClientBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True



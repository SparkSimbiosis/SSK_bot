from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field


class ClientBase(BaseModel):
    name: str = Field(..., description="Назва компанії або клієнта.")
    contact_person: Optional[str] = Field(None, description="ПІБ контактної особи.")
    phone: Optional[str] = Field(None, description="Контактний номер телефону.")
    email: Optional[EmailStr] = Field(None, description="Електронна пошта клієнта.")


class ClientCreate(ClientBase):
    pass


class ClientUpdate(BaseModel):
    name: Optional[str] = None
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None


class Client(ClientBase):
    id: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True


class ProjectBase(BaseModel):
    name: str = Field(..., description="Назва проєкту.")
    status: str = Field(..., description="Статус проєкту (draft, active, completed тощо).")


class ProjectCreate(ProjectBase):
    client_id: str = Field(..., description="Ідентифікатор клієнта, якому належить проєкт.")


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[str] = None
    client_id: Optional[str] = None


class Project(ProjectBase):
    id: str
    client_id: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True


class RowSection(BaseModel):
    length_mm: int = Field(..., gt=0)
    qty: int = Field(..., gt=0)
    levels: int = Field(..., gt=0)
    shelf_load_kg: int = Field(..., gt=0)


class RowConfigBase(BaseModel):
    project_id: str
    name: Optional[str] = Field(None, description="Опис або назва конфігурації ряду.")
    kind: str = Field(..., description="Тип ряду (PALLET, SHELF, CI50 тощо).")
    depth_mm: int = Field(..., gt=0)
    upright_height_mm: int = Field(..., gt=0, description="Висота рами (стійки) у мм.")
    row_quantity: int = Field(1, gt=0, description="Кількість однакових рядів цієї конфігурації.")
    sections: List[RowSection]


class RowConfigCreate(RowConfigBase):
    pass


class RowConfigUpdate(BaseModel):
    project_id: Optional[str] = None
    name: Optional[str] = None
    kind: Optional[str] = None
    depth_mm: Optional[int] = Field(None, gt=0)
    upright_height_mm: Optional[int] = Field(None, gt=0)
    row_quantity: Optional[int] = Field(None, gt=0)
    sections: Optional[List[RowSection]] = None


class RowConfig(RowConfigBase):
    id: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True


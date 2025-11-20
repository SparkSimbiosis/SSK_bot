"""
Pydantic schemas for Project API
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from app.models.project import ProjectStatus
from app.schemas.client import ClientResponse


# Схемы для RowOrder (из rack_calculator.py)
class SectionOrder(BaseModel):
    """Секция в ряду стеллажа"""
    length_mm: int
    qty: int
    levels: int
    shelf_load_kg: int


class RowOrder(BaseModel):
    """Ряд стеллажа (паллетный или полочный)"""
    kind: str  # "PALLET" | "SHELF" | "CИ50"
    upright_height: int = Field(0, ge=0, description="Высота стойки в мм")
    depth_mm: int
    row_quantity: int = Field(1, ge=1, description="Количество одинаковых рядов")
    sections: List[SectionOrder]


# API схемы
class ProjectCreate(BaseModel):
    """Схема для создания проекта"""
    name: str
    client_id: int
    rows: List[RowOrder] = Field(..., min_items=1)
    comment: Optional[str] = None


class ProjectUpdate(BaseModel):
    """Схема для обновления проекта"""
    name: Optional[str] = None
    client_id: Optional[int] = None
    rows: Optional[List[RowOrder]] = Field(default=None, min_items=1)
    comment: Optional[str] = None


class ProjectResponse(BaseModel):
    """Схема ответа с данными проекта"""
    id: int
    user_id: int
    client_id: int
    name: str
    status: ProjectStatus
    rows: List[RowOrder]
    comment: Optional[str] = None
    calculation_result: Optional[Dict[str, Any]] = None
    excel_url: Optional[str] = None
    pdf_url: Optional[str] = None
    dxf_url: Optional[str] = None
    png_url: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    client: Optional[ClientResponse] = None
    
    class Config:
        from_attributes = True


class ProjectListResponse(BaseModel):
    """Схема списка проектов"""
    id: int
    client_id: int
    name: str
    status: ProjectStatus
    comment: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    client: Optional[ClientResponse] = None
    
    class Config:
        from_attributes = True


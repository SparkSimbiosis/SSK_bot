from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel

from app.models.crm import Client, Project


class SectionOrder(BaseModel):
    length_mm: int
    qty: int
    levels: int
    shelf_load_kg: int


class RowOrder(BaseModel):
    kind: str
    depth_mm: int
    upright_height_mm: int
    sections: List[SectionOrder]
    row_quantity: int = 1


class SpecLineModel(BaseModel):
    code: str
    name: str
    qty: int
    note: Optional[str] = ""


class CrossbarSpecModel(BaseModel):
    step_mm: int
    qty_per_shelf: int
    total_qty: int


class RackSpecificationModel(BaseModel):
    frames_qty: int
    shelves_qty: int
    frames: List[SpecLineModel]
    traverses: List[SpecLineModel]
    crossbars: Optional[CrossbarSpecModel]
    boards: List[SpecLineModel]
    area_m2: float
    warnings: List[str]


class RackCalculationResponse(BaseModel):
    spec: RackSpecificationModel
    summary_text: str


class CalculationResponse(RackCalculationResponse):
    client: Optional[Client] = None
    project: Optional[Project] = None


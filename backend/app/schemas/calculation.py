"""
Pydantic schemas for Calculation API
"""
from pydantic import BaseModel
from typing import Optional, Dict, Any


class CalculationRequest(BaseModel):
    """Запрос на расчет проекта"""
    project_id: int


class CalculationResponse(BaseModel):
    """Ответ с результатами расчета"""
    project_id: int
    specification: Dict[str, Any]
    excel_url: str
    summary: str
    status: str


class DrawingGenerationRequest(BaseModel):
    """Запрос на генерацию чертежа"""
    project_id: int
    format: str  # DXF, PDF, PNG


class DrawingGenerationResponse(BaseModel):
    """Ответ на запрос генерации чертежа"""
    task_id: str
    status: str
    message: str


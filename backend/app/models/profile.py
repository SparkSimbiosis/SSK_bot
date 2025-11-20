"""
Profile model - база профилей стеллажей
"""
from sqlalchemy import Column, Integer, String, JSON, Enum, DateTime
from sqlalchemy.sql import func
import enum
from app.db.base import Base


class ProfileType(str, enum.Enum):
    """Type of profile"""
    FRAME = "frame"           # Рама/стойка
    TRAVERSE = "traverse"     # Траверса
    CROSSBAR = "crossbar"     # Перемычка
    BOARD = "board"           # Полка ДСП


class Profile(Base):
    __tablename__ = "profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(100), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    type = Column(Enum(ProfileType), nullable=False)
    
    # Максимальная нагрузка (кг)
    max_load_kg = Column(Integer, nullable=True)
    
    # Размеры и параметры (JSONB для гибкости)
    dimensions_json = Column(JSON, nullable=True)
    # Пример структуры: {"length": 1800, "width": 40, "height": 40, "thickness": 1.5, "profile": "60x40x1.5"}
    
    # Дополнительные параметры
    material = Column(String(100), nullable=True)  # Сталь, ДСП, etc.
    series = Column(String(50), nullable=True)     # CИ50, etc.
    
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())


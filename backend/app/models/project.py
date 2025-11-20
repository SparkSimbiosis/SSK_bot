"""
Project model
"""
from sqlalchemy import Column, Integer, String, DateTime, JSON, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.base import Base


class ProjectStatus(str, enum.Enum):
    """Project status"""
    DRAFT = "draft"
    CALCULATED = "calculated"
    DRAWING_GENERATING = "drawing_generating"
    COMPLETED = "completed"
    ERROR = "error"


class Project(Base):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False)
    status = Column(Enum(ProjectStatus), default=ProjectStatus.DRAFT)
    comment = Column(String(2000), nullable=True)
    
    # Исходные данные (RowOrder в JSONB)
    row_data = Column(JSON, nullable=False)
    
    # Результаты расчета (RackSpecification в JSONB)
    calculation_result = Column(JSON, nullable=True)
    
    # Ссылки на файлы
    excel_url = Column(String(500), nullable=True)
    pdf_url = Column(String(500), nullable=True)
    dxf_url = Column(String(500), nullable=True)
    png_url = Column(String(500), nullable=True)
    
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="projects")
    client = relationship("Client", back_populates="projects")
    attachments = relationship("Attachment", back_populates="project", cascade="all, delete-orphan")

    @property
    def rows(self):
        """Return structured rows list from row_data JSON field."""
        if self.row_data is None:
            return []
        if isinstance(self.row_data, dict) and "rows" in self.row_data:
            raw_rows = self.row_data.get("rows") or []
        # Backward compatibility: earlier row_data stored a single row dict
        elif isinstance(self.row_data, list):
            raw_rows = self.row_data
        else:
            raw_rows = [self.row_data]

        normalized_rows = []
        for row in raw_rows:
            if not isinstance(row, dict):
                continue
            row_copy = dict(row)
            row_copy.setdefault("kind", "PALLET")
            row_copy.setdefault("depth_mm", 0)
            row_copy.setdefault("upright_height", row_copy.get("uprightHeight", 0))
            row_copy.setdefault("row_quantity", row_copy.get("rowQuantity", 1))
            sections = row_copy.get("sections") or []
            normalized_sections = []
            for section in sections:
                if not isinstance(section, dict):
                    continue
                section_copy = dict(section)
                section_copy.setdefault("shelf_load_kg", section_copy.get("load_kg", 0))
                normalized_sections.append(section_copy)
            row_copy["sections"] = normalized_sections
            normalized_rows.append(row_copy)
        return normalized_rows

    @rows.setter
    def rows(self, value):
        """Persist structured rows into row_data JSON field."""
        sanitized_rows = []
        for row in value or []:
            if not isinstance(row, dict):
                continue
            row_copy = dict(row)
            row_copy["kind"] = row_copy.get("kind") or "PALLET"
            row_copy["depth_mm"] = row_copy.get("depth_mm") or 0
            row_copy["upright_height"] = row_copy.get("upright_height") or 0
            row_copy["row_quantity"] = row_copy.get("row_quantity") or 1
            sections = row_copy.get("sections") or []
            normalized_sections = []
            for section in sections:
                if not isinstance(section, dict):
                    continue
                section_copy = dict(section)
                section_copy["shelf_load_kg"] = section_copy.get("shelf_load_kg") or section_copy.get("load_kg") or 0
                normalized_sections.append({
                    "length_mm": section_copy.get("length_mm") or 0,
                    "qty": section_copy.get("qty") or 0,
                    "levels": section_copy.get("levels") or 0,
                    "shelf_load_kg": section_copy.get("shelf_load_kg") or 0,
                })
            row_copy["sections"] = normalized_sections
            sanitized_rows.append(row_copy)
        self.row_data = {"rows": sanitized_rows}


class Attachment(Base):
    __tablename__ = "attachments"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    file_type = Column(String(20))  # XLSX, PDF, DXF, PNG
    s3_url = Column(String(500), nullable=False)
    file_name = Column(String(255), nullable=True)
    file_size = Column(Integer, nullable=True)
    
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    project = relationship("Project", back_populates="attachments")


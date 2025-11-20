"""
API routes for file downloads
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.project import Project
from app.config import settings
from app.services.auth_service import get_or_create_default_user
import os

router = APIRouter()


@router.get("/projects/{project_id}/excel")
async def download_excel(
    project_id: int,
    db: Session = Depends(get_db),
):
    """Скачать Excel спецификацию проекта"""
    default_user = get_or_create_default_user(db)
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == default_user.id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    if not project.excel_url:
        raise HTTPException(status_code=404, detail="Excel file not found")

    # Get file path from URL
    file_path = project.excel_url.replace("/media/", "media/")
    if file_path.startswith("/"):
        file_path = file_path[1:]

    # Check if file exists
    if not os.path.exists(file_path):
        # Try alternative path
        file_path = os.path.join(settings.OUTPUT_DIR, f"spec_{project_id}.xlsx")
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Excel file not found")

    return FileResponse(
        file_path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=f"spec_{project_id}.xlsx"
    )


@router.get("/projects/{project_id}/dxf")
async def download_dxf(
    project_id: int,
    db: Session = Depends(get_db),
):
    """Скачать DXF чертеж проекта"""
    default_user = get_or_create_default_user(db)
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == default_user.id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    if not project.dxf_url:
        raise HTTPException(status_code=404, detail="DXF file not found")

    # Get file path from URL
    file_path = project.dxf_url.replace("/media/", "media/")
    if file_path.startswith("/"):
        file_path = file_path[1:]

    # Check if file exists
    if not os.path.exists(file_path):
        # Try alternative path
        file_path = os.path.join(settings.OUTPUT_DIR, f"drawing_{project_id}.dxf")
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="DXF file not found")

    return FileResponse(
        file_path,
        media_type="application/dxf",
        filename=f"drawing_{project_id}.dxf"
    )


@router.get("/projects/{project_id}/pdf")
async def download_pdf(
    project_id: int,
    db: Session = Depends(get_db),
):
    """Скачать PDF чертеж проекта"""
    default_user = get_or_create_default_user(db)
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == default_user.id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    if not project.pdf_url:
        raise HTTPException(status_code=404, detail="PDF file not found")

    # Get file path from URL
    file_path = project.pdf_url.replace("/media/", "media/")
    if file_path.startswith("/"):
        file_path = file_path[1:]

    # Check if file exists
    if not os.path.exists(file_path):
        # Try alternative path
        file_path = os.path.join(settings.OUTPUT_DIR, f"drawing_{project_id}.pdf")
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="PDF file not found")

    return FileResponse(
        file_path,
        media_type="application/pdf",
        filename=f"drawing_{project_id}.pdf"
    )


@router.get("/projects/{project_id}/png")
async def download_png(
    project_id: int,
    db: Session = Depends(get_db),
):
    """Скачать PNG изображение проекта"""
    default_user = get_or_create_default_user(db)
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == default_user.id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    if not project.png_url:
        raise HTTPException(status_code=404, detail="PNG file not found")

    # Get file path from URL
    file_path = project.png_url.replace("/media/", "media/")
    if file_path.startswith("/"):
        file_path = file_path[1:]

    # Check if file exists
    if not os.path.exists(file_path):
        # Try alternative path
        file_path = os.path.join(settings.MEDIA_DIR, f"drawing_{project_id}.png")
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="PNG file not found")

    return FileResponse(
        file_path,
        media_type="image/png",
        filename=f"drawing_{project_id}.png"
    )


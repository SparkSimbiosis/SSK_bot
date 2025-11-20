"""
API routes for drawings
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.project import Project, ProjectStatus
from app.schemas.calculation import DrawingGenerationResponse
from app.tasks.drawing_tasks import generate_dxf_task, generate_pdf_task, generate_png_task, generate_all_drawings_task
from app.services.auth_service import get_or_create_default_user

router = APIRouter()


@router.post("/projects/{project_id}/generate-dxf", response_model=DrawingGenerationResponse)
async def generate_dxf(
    project_id: int,
    db: Session = Depends(get_db),
):
    """Запуск генерации DXF чертежа для проекта"""
    default_user = get_or_create_default_user(db)
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == default_user.id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    if not project.calculation_result:
        raise HTTPException(status_code=400, detail="Project must be calculated first")

    # Start Celery task
    task = generate_dxf_task.delay(project_id)

    project.status = ProjectStatus.DRAWING_GENERATING
    db.commit()

    return DrawingGenerationResponse(
        task_id=task.id,
        status="generating",
        message="Drawing generation started"
    )


@router.post("/projects/{project_id}/generate-pdf", response_model=DrawingGenerationResponse)
async def generate_pdf(
    project_id: int,
    db: Session = Depends(get_db),
):
    """Запуск генерации PDF чертежа для проекта"""
    default_user = get_or_create_default_user(db)
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == default_user.id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    if not project.calculation_result:
        raise HTTPException(status_code=400, detail="Project must be calculated first")

    # Start Celery task
    task = generate_pdf_task.delay(project_id)

    return DrawingGenerationResponse(
        task_id=task.id,
        status="generating",
        message="PDF generation started"
    )


@router.post("/projects/{project_id}/generate-png", response_model=DrawingGenerationResponse)
async def generate_png(
    project_id: int,
    db: Session = Depends(get_db),
):
    """Запуск генерации PNG изображения для проекта"""
    default_user = get_or_create_default_user(db)
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == default_user.id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    if not project.calculation_result:
        raise HTTPException(status_code=400, detail="Project must be calculated first")

    # Start Celery task
    task = generate_png_task.delay(project_id)

    return DrawingGenerationResponse(
        task_id=task.id,
        status="generating",
        message="PNG generation started"
    )


@router.post("/projects/{project_id}/generate-all", response_model=DrawingGenerationResponse)
async def generate_all_drawings(
    project_id: int,
    db: Session = Depends(get_db),
):
    """Запуск генерации всех форматов чертежей для проекта"""
    default_user = get_or_create_default_user(db)
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == default_user.id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    if not project.calculation_result:
        raise HTTPException(status_code=400, detail="Project must be calculated first")

    # Start Celery task
    task = generate_all_drawings_task.delay(project_id)

    project.status = ProjectStatus.DRAWING_GENERATING
    db.commit()

    return DrawingGenerationResponse(
        task_id=task.id,
        status="generating",
        message="All drawings generation started"
    )


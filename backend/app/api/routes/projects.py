"""
API routes for projects
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, selectinload
from typing import List
from app.db.session import get_db
from app.models.project import Project
from app.models.client import Client
from app.schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectListResponse,
    RowOrder,
)
from app.services.auth_service import get_or_create_default_user

router = APIRouter()


def _validate_rows(rows: List[RowOrder]):
    if not rows:
        raise HTTPException(status_code=422, detail="Project must contain at least one row")
    for idx, row in enumerate(rows, start=1):
        if row.upright_height <= 0:
            raise HTTPException(status_code=422, detail=f"Row #{idx} must include upright_height > 0")
        if row.depth_mm <= 0:
            raise HTTPException(status_code=422, detail=f"Row #{idx} must include depth_mm > 0")
        if not row.sections:
            raise HTTPException(status_code=422, detail=f"Row #{idx} must include at least one section")


@router.get("/", response_model=List[ProjectListResponse])
async def get_projects(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """Получить список проектов (общих для тестирования)."""
    default_user = get_or_create_default_user(db)
    projects = (
        db.query(Project)
        .options(selectinload(Project.client))
        .filter(Project.user_id == default_user.id)
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [
        ProjectListResponse.model_validate(project, from_attributes=True)
        for project in projects
    ]


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: int,
    db: Session = Depends(get_db),
):
    """Получить проект по ID."""
    default_user = get_or_create_default_user(db)
    project = (
        db.query(Project)
        .options(selectinload(Project.client))
        .filter(Project.id == project_id, Project.user_id == default_user.id)
        .first()
    )
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return ProjectResponse.model_validate(project, from_attributes=True)


@router.post("/", response_model=ProjectResponse)
async def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db),
):
    """Создать новый проект."""
    default_user = get_or_create_default_user(db)
    _validate_rows(project.rows)
    client = (
        db.query(Client)
        .filter(Client.id == project.client_id, Client.user_id == default_user.id)
        .first()
    )
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    db_project = Project(
        user_id=default_user.id,
        client_id=client.id,
        name=project.name,
        comment=project.comment,
    )
    db_project.rows = [row.dict() for row in project.rows]
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    db.refresh(db_project, attribute_names=["client"])
    return ProjectResponse.model_validate(db_project, from_attributes=True)


@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: int,
    project_update: ProjectUpdate,
    db: Session = Depends(get_db),
):
    """Обновить проект."""
    default_user = get_or_create_default_user(db)
    project = (
        db.query(Project)
        .filter(Project.id == project_id, Project.user_id == default_user.id)
        .first()
    )
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    if project_update.name:
        project.name = project_update.name
    if project_update.client_id:
        client = (
            db.query(Client)
            .filter(Client.id == project_update.client_id, Client.user_id == default_user.id)
            .first()
        )
        if not client:
            raise HTTPException(status_code=404, detail="Client not found")
        project.client_id = client.id
    if project_update.comment is not None:
        project.comment = project_update.comment
    if project_update.rows:
        _validate_rows(project_update.rows)
        project.rows = [row.dict() for row in project_update.rows]

    db.commit()
    db.refresh(project)
    db.refresh(project, attribute_names=["client"])
    return ProjectResponse.model_validate(project, from_attributes=True)


@router.delete("/{project_id}")
async def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
):
    """Удалить проект."""
    default_user = get_or_create_default_user(db)
    project = (
        db.query(Project)
        .filter(Project.id == project_id, Project.user_id == default_user.id)
        .first()
    )
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    db.delete(project)
    db.commit()
    return {"message": "Project deleted successfully"}


from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.core.firebase import get_current_user_id
from app.models.crm import Project, ProjectCreate, ProjectUpdate
from app.services import firestore as firestore_service

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("/", response_model=List[Project])
def list_projects(user_id: str = Depends(get_current_user_id)) -> List[Project]:
    documents = firestore_service.list_documents("projects", user_id)
    return [Project(**doc) for doc in documents]


@router.post("/", response_model=Project, status_code=status.HTTP_201_CREATED)
def create_project(payload: ProjectCreate, user_id: str = Depends(get_current_user_id)) -> Project:
    document = firestore_service.create_document("projects", payload, user_id)
    return Project(**document)


@router.get("/{project_id}", response_model=Project)
def get_project(project_id: str, user_id: str = Depends(get_current_user_id)) -> Project:
    document = firestore_service.get_document("projects", project_id, user_id)
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    return Project(**document)


@router.put("/{project_id}", response_model=Project)
def update_project(project_id: str, payload: ProjectUpdate, user_id: str = Depends(get_current_user_id)) -> Project:
    updated = firestore_service.update_document("projects", project_id, payload, user_id)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    return Project(**updated)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: str, user_id: str = Depends(get_current_user_id)) -> Response:
    deleted = firestore_service.delete_document("projects", project_id, user_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


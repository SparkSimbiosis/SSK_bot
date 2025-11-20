from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.core.firebase import get_current_user_id
from app.models.crm import RowConfig, RowConfigCreate, RowConfigUpdate
from app.services import firestore as firestore_service

router = APIRouter(prefix="/projects/{project_id}/rows", tags=["row-configs"])


def _ensure_project_match(document: dict, project_id: str) -> None:
    if document.get("project_id") != project_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Row config not found for project.")


@router.get("/", response_model=List[RowConfig])
def list_rows(project_id: str, user_id: str = Depends(get_current_user_id)) -> List[RowConfig]:
    documents = firestore_service.query_documents(
        "row_configs",
        filters=[("project_id", "==", project_id)],
        user_id=user_id,
    )
    return [RowConfig(**doc) for doc in documents]


@router.post("/", response_model=RowConfig, status_code=status.HTTP_201_CREATED)
def create_row(project_id: str, payload: RowConfigCreate, user_id: str = Depends(get_current_user_id)) -> RowConfig:
    if payload.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payload project_id does not match path parameter.",
        )
    document = firestore_service.create_document("row_configs", payload, user_id)
    return RowConfig(**document)


@router.get("/{row_id}", response_model=RowConfig)
def get_row(project_id: str, row_id: str, user_id: str = Depends(get_current_user_id)) -> RowConfig:
    document = firestore_service.get_document("row_configs", row_id, user_id)
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Row config not found.")
    _ensure_project_match(document, project_id)
    return RowConfig(**document)


@router.put("/{row_id}", response_model=RowConfig)
def update_row(
    project_id: str,
    row_id: str,
    payload: RowConfigUpdate,
    user_id: str = Depends(get_current_user_id),
) -> RowConfig:
    existing = firestore_service.get_document("row_configs", row_id, user_id)
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Row config not found.")
    _ensure_project_match(existing, project_id)

    # Prevent moving row config to another project unintentionally.
    if payload.project_id and payload.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot change project_id for an existing row config.",
        )
    updated = firestore_service.update_document("row_configs", row_id, payload, user_id)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Row config not found.")
    return RowConfig(**updated)


@router.delete("/{row_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_row(project_id: str, row_id: str, user_id: str = Depends(get_current_user_id)) -> Response:
    existing = firestore_service.get_document("row_configs", row_id, user_id)
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Row config not found.")
    _ensure_project_match(existing, project_id)
    firestore_service.delete_document("row_configs", row_id, user_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


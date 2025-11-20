from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.core.firebase import get_current_user_id
from app.models.crm import Client, ClientCreate, ClientUpdate
from app.services import firestore as firestore_service

router = APIRouter(prefix="/clients", tags=["clients"])


@router.post("/", response_model=Client, status_code=status.HTTP_201_CREATED)
def create_client(payload: ClientCreate, user_id: str = Depends(get_current_user_id)) -> Client:
    document = firestore_service.create_document("clients", payload, user_id)
    return Client(**document)


@router.get("/", response_model=List[Client])
def list_clients(user_id: str = Depends(get_current_user_id)) -> List[Client]:
    documents = firestore_service.list_documents("clients", user_id)
    return [Client(**doc) for doc in documents]


@router.get("/{client_id}", response_model=Client)
def get_client(client_id: str, user_id: str = Depends(get_current_user_id)) -> Client:
    document = firestore_service.get_document("clients", client_id, user_id)
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Client not found.")
    return Client(**document)


@router.put("/{client_id}", response_model=Client)
def update_client(client_id: str, payload: ClientUpdate, user_id: str = Depends(get_current_user_id)) -> Client:
    updated = firestore_service.update_document("clients", client_id, payload, user_id)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Client not found.")
    return Client(**updated)


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(client_id: str, user_id: str = Depends(get_current_user_id)) -> Response:
    deleted = firestore_service.delete_document("clients", client_id, user_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Client not found.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


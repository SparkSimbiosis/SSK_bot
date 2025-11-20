"""
API routes for clients
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.client import Client
from app.schemas.client import ClientCreate, ClientUpdate, ClientResponse
from app.services.auth_service import get_or_create_default_user

router = APIRouter()


@router.get("/", response_model=List[ClientResponse])
async def list_clients(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """Список клиентов текущего пользователя."""
    default_user = get_or_create_default_user(db)
    clients = (
        db.query(Client)
        .filter(Client.user_id == default_user.id)
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [
        ClientResponse.model_validate(client, from_attributes=True)
        for client in clients
    ]


@router.get("/{client_id}", response_model=ClientResponse)
async def get_client(
    client_id: int,
    db: Session = Depends(get_db),
):
    """Получить клиента по идентификатору."""
    default_user = get_or_create_default_user(db)
    client = (
        db.query(Client)
        .filter(Client.id == client_id, Client.user_id == default_user.id)
        .first()
    )
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    return ClientResponse.model_validate(client, from_attributes=True)


@router.post("/", response_model=ClientResponse, status_code=201)
async def create_client(
    client_create: ClientCreate,
    db: Session = Depends(get_db),
):
    """Создать нового клиента."""
    default_user = get_or_create_default_user(db)
    db_client = Client(
        user_id=default_user.id,
        name=client_create.name,
        contact_person=client_create.contact_person,
        phone=client_create.phone,
        email=client_create.email,
        comment=client_create.comment,
    )
    db.add(db_client)
    db.commit()
    db.refresh(db_client)
    return ClientResponse.model_validate(db_client, from_attributes=True)


@router.put("/{client_id}", response_model=ClientResponse)
async def update_client(
    client_id: int,
    client_update: ClientUpdate,
    db: Session = Depends(get_db),
):
    """Обновить данные клиента."""
    default_user = get_or_create_default_user(db)
    client = (
        db.query(Client)
        .filter(Client.id == client_id, Client.user_id == default_user.id)
        .first()
    )
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    for field, value in client_update.model_dump(exclude_unset=True).items():
        setattr(client, field, value)

    db.commit()
    db.refresh(client)
    return ClientResponse.model_validate(client, from_attributes=True)


@router.delete("/{client_id}", status_code=204)
async def delete_client(
    client_id: int,
    db: Session = Depends(get_db),
):
    """Удалить клиента."""
    default_user = get_or_create_default_user(db)
    client = (
        db.query(Client)
        .filter(Client.id == client_id, Client.user_id == default_user.id)
        .first()
    )
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    db.delete(client)
    db.commit()
    return None



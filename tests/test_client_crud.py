from __future__ import annotations

import uuid
from typing import Any, Dict, Tuple

import pytest
from fastapi.testclient import TestClient

from app.core.firebase import get_current_user_id
from app.main import app
from app.services import firestore as firestore_service


def _model_to_dict(payload: Any) -> Dict[str, Any]:
    if hasattr(payload, "model_dump"):
        return payload.model_dump(exclude_unset=True)
    if hasattr(payload, "dict"):
        return payload.dict(exclude_unset=True)
    if isinstance(payload, dict):
        return dict(payload)
    raise TypeError(f"Unsupported payload type: {type(payload)}")


@pytest.fixture(autouse=True)
def stub_firestore(monkeypatch: pytest.MonkeyPatch) -> Dict[Tuple[str, str], Dict[str, Dict[str, Any]]]:
    store: Dict[Tuple[str, str], Dict[str, Dict[str, Any]]] = {}

    def _bucket(user_id: str, collection: str) -> Dict[str, Dict[str, Any]]:
        return store.setdefault((user_id, collection), {})

    def create_document(collection_name: str, payload: Any, user_id: str) -> Dict[str, Any]:
        data = _model_to_dict(payload)
        doc_id = data.get("id", str(uuid.uuid4()))
        data["id"] = doc_id
        bucket = _bucket(user_id, collection_name)
        bucket[doc_id] = dict(data)
        return dict(data)

    def list_documents(collection_name: str, user_id: str):
        return list(_bucket(user_id, collection_name).values())

    def get_document(collection_name: str, document_id: str, user_id: str):
        return _bucket(user_id, collection_name).get(document_id)

    def update_document(collection_name: str, document_id: str, payload: Any, user_id: str):
        bucket = _bucket(user_id, collection_name)
        if document_id not in bucket:
            return None
        current = bucket[document_id]
        updates = {k: v for k, v in _model_to_dict(payload).items() if v is not None}
        current.update(updates)
        return dict(current)

    def delete_document(collection_name: str, document_id: str, user_id: str) -> bool:
        bucket = _bucket(user_id, collection_name)
        return bucket.pop(document_id, None) is not None

    def query_documents(collection_name: str, filters, user_id: str):
        results = list_documents(collection_name, user_id)
        for field, op, value in filters:
            if op != "==":
                raise NotImplementedError("Only equality filters are supported in the stub.")
            results = [item for item in results if item.get(field) == value]
        return results

    monkeypatch.setattr(firestore_service, "create_document", create_document)
    monkeypatch.setattr(firestore_service, "list_documents", list_documents)
    monkeypatch.setattr(firestore_service, "get_document", get_document)
    monkeypatch.setattr(firestore_service, "update_document", update_document)
    monkeypatch.setattr(firestore_service, "delete_document", delete_document)
    monkeypatch.setattr(firestore_service, "query_documents", query_documents)

    return store


@pytest.fixture
def test_client() -> TestClient:
    app.dependency_overrides[get_current_user_id] = lambda: "test-user"
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.pop(get_current_user_id, None)


def test_client_crud_flow(test_client: TestClient):
    payload = {
        "name": "Acme Ltd",
        "contact_person": "Alice",
        "phone": "+380123456789",
        "email": "alice@example.com",
    }

    # Create
    create_response = test_client.post("/api/v1/clients/", json=payload)
    assert create_response.status_code == 201
    created = create_response.json()
    client_id = created["id"]
    assert created["name"] == payload["name"]

    # Read
    get_response = test_client.get(f"/api/v1/clients/{client_id}")
    assert get_response.status_code == 200
    fetched = get_response.json()
    assert fetched["id"] == client_id
    assert fetched["contact_person"] == "Alice"

    # Update
    update_payload = {"name": "Acme International"}
    update_response = test_client.put(f"/api/v1/clients/{client_id}", json=update_payload)
    assert update_response.status_code == 200
    updated = update_response.json()
    assert updated["name"] == "Acme International"

    # Delete
    delete_response = test_client.delete(f"/api/v1/clients/{client_id}")
    assert delete_response.status_code == 204

    # Ensure record removed
    missing_response = test_client.get(f"/api/v1/clients/{client_id}")
    assert missing_response.status_code == 404


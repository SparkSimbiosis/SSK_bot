from __future__ import annotations

import os
import uuid
from typing import Any, Dict, List, Optional, Protocol, Tuple, TypeVar

from firebase_admin import firestore

from app.core.firebase import get_app_id, get_firestore_client

ModelT = TypeVar("ModelT")

# TEMPORARY: In-memory storage for development when auth is disabled
_dev_storage: Dict[Tuple[str, str], Dict[str, Dict[str, Any]]] = {}


class SupportsModelDump(Protocol):
    def dict(self, *args: Any, **kwargs: Any) -> Dict[str, Any]:
        ...

    def model_dump(self, *args: Any, **kwargs: Any) -> Dict[str, Any]:
        ...


def _as_dict(model: SupportsModelDump | Dict[str, Any]) -> Dict[str, Any]:
    if isinstance(model, dict):
        return model
    if hasattr(model, "model_dump"):
        return model.model_dump()
    if hasattr(model, "dict"):
        return model.dict()
    raise TypeError(f"Unsupported model type {type(model)} for Firestore serialization.")


def _user_collection(user_id: str, collection_name: str):
    # TEMPORARY: If auth is disabled, return None (will use in-memory storage)
    if os.environ.get("DISABLE_AUTH", "").lower() in ("1", "true", "yes"):
        return None
    
    db = get_firestore_client()
    app_id = get_app_id()
    return (
        db.collection("artifacts")
        .document(app_id)
        .collection("users")
        .document(user_id)
        .collection(collection_name)
    )


def _get_dev_storage_key(user_id: str, collection_name: str) -> Tuple[str, str]:
    """Get storage key for dev mode."""
    return (user_id, collection_name)


def _document_to_dict(snapshot) -> Dict[str, Any]:
    data = snapshot.to_dict() or {}
    data["id"] = snapshot.id
    return data


def _list_documents(collection_ref) -> List[Dict[str, Any]]:
    return [_document_to_dict(doc) for doc in collection_ref.stream()]


def create_document(collection_name: str, payload: SupportsModelDump | Dict[str, Any], user_id: str) -> Dict[str, Any]:
    data = _as_dict(payload)
    
    # TEMPORARY: Use in-memory storage if auth is disabled
    if os.environ.get("DISABLE_AUTH", "").lower() in ("1", "true", "yes"):
        from datetime import datetime
        doc_id = data.get("id", str(uuid.uuid4()))
        data["id"] = doc_id
        data["created_at"] = datetime.now().isoformat()
        data["updated_at"] = datetime.now().isoformat()
        key = _get_dev_storage_key(user_id, collection_name)
        if key not in _dev_storage:
            _dev_storage[key] = {}
        _dev_storage[key][doc_id] = dict(data)
        return dict(data)
    
    data["created_at"] = firestore.SERVER_TIMESTAMP
    data["updated_at"] = firestore.SERVER_TIMESTAMP

    collection_ref = _user_collection(user_id, collection_name)
    document_ref = collection_ref.document()
    document_ref.set(data)
    snapshot = document_ref.get()
    return _document_to_dict(snapshot)


def list_documents(collection_name: str, user_id: str) -> List[Dict[str, Any]]:
    # TEMPORARY: Use in-memory storage if auth is disabled
    if os.environ.get("DISABLE_AUTH", "").lower() in ("1", "true", "yes"):
        key = _get_dev_storage_key(user_id, collection_name)
        return list(_dev_storage.get(key, {}).values())
    
    collection_ref = _user_collection(user_id, collection_name)
    return _list_documents(collection_ref)


def query_documents(
    collection_name: str, filters: List[Tuple[str, str, Any]], user_id: str
) -> List[Dict[str, Any]]:
    # TEMPORARY: Use in-memory storage if auth is disabled
    if os.environ.get("DISABLE_AUTH", "").lower() in ("1", "true", "yes"):
        key = _get_dev_storage_key(user_id, collection_name)
        results = list(_dev_storage.get(key, {}).values())
        # Simple filter support (only == for now)
        for field, op, value in filters:
            if op == "==":
                results = [item for item in results if item.get(field) == value]
        return results
    
    query = _user_collection(user_id, collection_name)
    for field, op, value in filters:
        query = query.where(field, op, value)
    return [_document_to_dict(doc) for doc in query.stream()]


def get_document(collection_name: str, document_id: str, user_id: str) -> Optional[Dict[str, Any]]:
    # TEMPORARY: Use in-memory storage if auth is disabled
    if os.environ.get("DISABLE_AUTH", "").lower() in ("1", "true", "yes"):
        key = _get_dev_storage_key(user_id, collection_name)
        return _dev_storage.get(key, {}).get(document_id)
    
    doc_ref = _user_collection(user_id, collection_name).document(document_id)
    snapshot = doc_ref.get()
    if not snapshot.exists:
        return None
    return _document_to_dict(snapshot)


def update_document(
    collection_name: str, document_id: str, payload: SupportsModelDump | Dict[str, Any], user_id: str
) -> Optional[Dict[str, Any]]:
    # TEMPORARY: Use in-memory storage if auth is disabled
    if os.environ.get("DISABLE_AUTH", "").lower() in ("1", "true", "yes"):
        from datetime import datetime
        key = _get_dev_storage_key(user_id, collection_name)
        if document_id not in _dev_storage.get(key, {}):
            return None
        current = _dev_storage[key][document_id]
        updates = {k: v for k, v in _as_dict(payload).items() if v is not None}
        current.update(updates)
        current["updated_at"] = datetime.now().isoformat()
        return dict(current)
    
    data = _as_dict(payload)
    data["updated_at"] = firestore.SERVER_TIMESTAMP
    doc_ref = _user_collection(user_id, collection_name).document(document_id)
    snapshot = doc_ref.get()
    if not snapshot.exists:
        return None
    doc_ref.update(data)
    return _document_to_dict(doc_ref.get())


def delete_document(collection_name: str, document_id: str, user_id: str) -> bool:
    # TEMPORARY: Use in-memory storage if auth is disabled
    if os.environ.get("DISABLE_AUTH", "").lower() in ("1", "true", "yes"):
        key = _get_dev_storage_key(user_id, collection_name)
        if document_id not in _dev_storage.get(key, {}):
            return False
        del _dev_storage[key][document_id]
        return True
    
    doc_ref = _user_collection(user_id, collection_name).document(document_id)
    snapshot = doc_ref.get()
    if not snapshot.exists:
        return False
    doc_ref.delete()
    return True


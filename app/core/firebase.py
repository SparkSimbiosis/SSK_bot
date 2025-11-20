from __future__ import annotations

import json
import logging
import os
from typing import Any, Dict, Optional

import firebase_admin
from fastapi import Depends, Header, HTTPException, status
from firebase_admin import auth, credentials, firestore

logger = logging.getLogger(__name__)

_firebase_app: Optional[firebase_admin.App] = None
_firestore_client: Optional[firestore.Client] = None
_app_id: Optional[str] = None


class FirebaseInitializationError(RuntimeError):
    """Raised when Firebase cannot be initialised due to missing/invalid config."""


def _load_service_account() -> Dict[str, Any]:
    raw_config = os.environ.get("__firebase_config")
    if not raw_config:
        raise FirebaseInitializationError("Environment variable __firebase_config is not set.")

    try:
        data = json.loads(raw_config)
    except json.JSONDecodeError as exc:
        raise FirebaseInitializationError("Invalid JSON provided in __firebase_config.") from exc

    # Normalise multiline private key representation if present.
    private_key = data.get("private_key")
    if isinstance(private_key, str):
        data["private_key"] = private_key.replace("\\n", "\n")

    return data


def init_firebase() -> None:
    """Initialise Firebase Admin SDK and Firestore client (singleton)."""
    global _firebase_app, _firestore_client, _app_id

    # Skip initialization in test mode
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return

    # TEMPORARY: Skip Firebase initialization if auth is disabled
    if os.environ.get("DISABLE_AUTH", "").lower() in ("1", "true", "yes"):
        app_id = os.environ.get("__app_id", "test-app-dev")
        _app_id = app_id
        logger.warning("Firebase initialization skipped (DISABLE_AUTH=true). Using test app_id: %s", app_id)
        return

    if _firebase_app is not None and _firestore_client is not None and _app_id is not None:
        return

    if firebase_admin._apps:
        _firebase_app = firebase_admin.get_app()
        project_id = _firebase_app.project_id
    else:
        service_account = _load_service_account()
        credentials_obj = credentials.Certificate(service_account)
        project_id = service_account.get("project_id")
        _firebase_app = firebase_admin.initialize_app(
            credentials_obj,
            {"projectId": project_id},
        )

    _firestore_client = firestore.client(_firebase_app)

    app_id = os.environ.get("__app_id")
    if not app_id:
        raise FirebaseInitializationError("Environment variable __app_id must be provided.")

    _app_id = app_id
    logger.info("Firebase app initialised for project %s with appId=%s.", project_id, _app_id)


def get_firestore_client() -> firestore.Client:
    """Return an initialised Firestore client."""
    init_firebase()
    assert _firestore_client is not None  # mypy/Type checker hint
    return _firestore_client


def get_app_id() -> str:
    init_firebase()
    assert _app_id is not None
    return _app_id


def get_user_id(
    authorization: Optional[str] = Header(default=None),
    dev_user_id: Optional[str] = None,
) -> str:
    """
    Resolve user id from Authorization header. Falls back to DEV_USER_ID env for local dev.
    """
    # TEMPORARY: Disable auth check if DISABLE_AUTH is set
    if os.environ.get("DISABLE_AUTH", "").lower() in ("1", "true", "yes"):
        test_user_id = os.environ.get("DEV_USER_ID", "test-user-dev")
        logger.warning("AUTH DISABLED: Using test user (uid=%s). This should only be used for development!", test_user_id)
        return test_user_id
    
    init_firebase()
    if authorization:
        parts = authorization.split(" ", 1)
        if len(parts) != 2 or parts[0].lower() != "bearer":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authorization header must be a Bearer token.",
            )
        token = parts[1]
        try:
            decoded = auth.verify_id_token(token, app=_firebase_app)
        except Exception as exc:  # broad catch to translate into HTTP layer
            logger.exception("Failed to verify Firebase ID token.")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication token."
            ) from exc

        user_id = decoded.get("uid")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication token does not contain a user id.",
            )
        return user_id

    # Local/dev fallback (use with caution)
    fallback_user = dev_user_id or os.environ.get("DEV_USER_ID")
    if fallback_user:
        logger.warning("Using DEV_USER_ID fallback for authentication (uid=%s).", fallback_user)
        return fallback_user

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, detail="Authorization header missing."
    )


def get_current_user_id(authorization: Optional[str] = Header(default=None)) -> str:
    """
    FastAPI dependency wrapper around `get_user_id` to extract the uid.
    """
    return get_user_id(authorization=authorization)


def user_collection(
    collection_name: str, user_id: str = Depends(get_current_user_id)
) -> firestore.CollectionReference:
    """
    FastAPI dependency that yields a Firestore collection reference bound to a user.
    """
    db = get_firestore_client()
    app_id = get_app_id()
    return (
        db.collection("artifacts")
        .document(app_id)
        .collection("users")
        .document(user_id)
        .collection(collection_name)
    )


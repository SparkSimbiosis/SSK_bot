from __future__ import annotations

import argparse
import json
import os
from typing import Any, Dict

import firebase_admin
from firebase_admin import credentials, firestore


def _load_service_account() -> Dict[str, Any]:
    raw = os.environ.get("__firebase_config")
    if not raw:
        raise RuntimeError("Environment variable __firebase_config is required for seeding.")
    data = json.loads(raw)
    private_key = data.get("private_key")
    if isinstance(private_key, str):
        data["private_key"] = private_key.replace("\\n", "\n")
    return data


def initialise_firebase():
    if firebase_admin._apps:
        return firebase_admin.get_app(), firestore.client()
    config = _load_service_account()
    cred = credentials.Certificate(config)
    app = firebase_admin.initialize_app(cred, {"projectId": config.get("project_id")})
    return app, firestore.client(app)


def seed(user_id: str, app_id: str) -> None:
    _, db = initialise_firebase()
    base = (
        db.collection("artifacts")
        .document(app_id)
        .collection("users")
        .document(user_id)
    )

    clients = base.collection("clients")
    projects = base.collection("projects")
    row_configs = base.collection("row_configs")

    client_doc = clients.document()
    client_doc.set(
        {
            "name": "ТОВ «Логістик Тест»",
            "contact_person": "Іван Іванович",
            "phone": "+380441112233",
            "email": "client@example.com",
            "created_at": firestore.SERVER_TIMESTAMP,
            "updated_at": firestore.SERVER_TIMESTAMP,
        }
    )

    client_id = client_doc.id

    project_doc = projects.document()
    project_doc.set(
        {
            "client_id": client_id,
            "name": "Проєкт Тест-1",
            "status": "draft",
            "created_at": firestore.SERVER_TIMESTAMP,
            "updated_at": firestore.SERVER_TIMESTAMP,
        }
    )

    project_id = project_doc.id

    row_configs.document().set(
        {
            "project_id": project_id,
            "name": "Ряд №1",
            "kind": "CI50",
            "depth_mm": 600,
            "upright_height_mm": 3000,
            "row_quantity": 1,
            "sections": [
                {"length_mm": 1800, "qty": 2, "levels": 3, "shelf_load_kg": 400},
                {"length_mm": 2100, "qty": 1, "levels": 4, "shelf_load_kg": 350},
            ],
            "created_at": firestore.SERVER_TIMESTAMP,
            "updated_at": firestore.SERVER_TIMESTAMP,
        }
    )

    print("✅ Seed data created successfully.")
    print(f"- Client ID:  {client_id}")
    print(f"- Project ID: {project_id}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed Firestore with demo data for CRM.")
    parser.add_argument("--user-id", default=os.environ.get("DEV_USER_ID"), help="Firebase Auth user id.")
    parser.add_argument("--app-id", default=os.environ.get("__app_id"), help="Canvas app identifier.")

    args = parser.parse_args()
    if not args.user_id:
        raise SystemExit("User id must be provided via --user-id or DEV_USER_ID.")
    if not args.app_id:
        raise SystemExit("App id must be provided via --app-id or __app_id.")

    seed(args.user_id, args.app_id)


if __name__ == "__main__":
    main()


from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.core.firebase import get_current_user_id
from app.main import app


@pytest.fixture
def test_client() -> TestClient:
    app.dependency_overrides[get_current_user_id] = lambda: "test-user"
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.pop(get_current_user_id, None)


def test_rack_calculation_full_endpoint(test_client: TestClient):
    payload = {
        "kind": "CI50",
        "depth_mm": 600,
        "upright_height_mm": 3000,
        "row_quantity": 1,
        "sections": [
            {
                "length_mm": 1800,
                "qty": 2,
                "levels": 3,
                "shelf_load_kg": 500,
            },
            {
                "length_mm": 2100,
                "qty": 1,
                "levels": 4,
                "shelf_load_kg": 400,
            },
        ],
    }

    response = test_client.post("/api/v1/rack/calculate/full/", json=payload)
    assert response.status_code == 200

    body = response.json()
    assert "spec" in body and isinstance(body["spec"], dict)
    assert "summary_text" in body and isinstance(body["summary_text"], str)

    spec = body["spec"]
    for field in ["frames_qty", "shelves_qty", "traverses", "boards", "area_m2"]:
        assert field in spec

    assert spec["frames_qty"] > 0
    assert len(spec["traverses"]) > 0


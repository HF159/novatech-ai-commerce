"""Smoke tests for the FastAPI app (no databases needed: the lifespan is not started)."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_reports_healthy():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_openapi_schema_builds_for_every_route():
    response = client.get("/openapi.json")

    assert response.status_code == 200
    paths = response.json()["paths"]
    assert len(paths) > 50
    assert any(path.startswith("/api/v1/chat") for path in paths)

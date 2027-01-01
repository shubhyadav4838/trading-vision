"""Baseline smoke tests for the FastAPI health endpoint."""

from fastapi.testclient import TestClient

from main import app


def test_health_endpoint_returns_ok() -> None:
    """Verify GET /health returns HTTP 200 and expected JSON payload."""
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "trading-vision-backend",
    }

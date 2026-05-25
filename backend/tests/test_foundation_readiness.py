"""Readiness tests for the Foundation skeleton."""

from __future__ import annotations

from fastapi import Depends
from fastapi.testclient import TestClient

from src.api.errors import ErrorCode, PlatformException
from src.auth import verify_token
from src.config import Settings
from src.main import app


def test_health_check_returns_status() -> None:
    """The health endpoint should expose a stable readiness payload."""

    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_settings_defaults_are_loaded() -> None:
    """Settings should provide the API prefix and SQLite database URL."""

    settings = Settings()

    assert settings.api_v1_prefix == "/api/v1"
    assert settings.database_url.startswith("sqlite+aiosqlite:///")


def test_auth_dependency_rejects_missing_token() -> None:
    """Protected routes should reject requests without a bearer token."""

    @app.get("/api/v1/_readiness/protected", dependencies=[Depends(verify_token)])
    async def protected_readiness_route() -> dict[str, str]:
        """Temporary readiness route used only by this test module."""

        return {"status": "ok"}

    client = TestClient(app)
    response = client.get("/api/v1/_readiness/protected")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == ErrorCode.AUTH_INVALID_TOKEN


def test_platform_exception_uses_unified_shape() -> None:
    """PlatformException should be rendered as the standard error envelope."""

    @app.get("/api/v1/_readiness/error")
    async def error_readiness_route() -> dict[str, str]:
        """Temporary readiness route used only by this test module."""

        raise PlatformException(
            code=ErrorCode.VALIDATION_ERROR,
            message="Invalid readiness request",
            status_code=400,
            detail="readiness",
        )

    client = TestClient(app)
    response = client.get("/api/v1/_readiness/error")

    assert response.status_code == 400
    assert response.json() == {
        "error": {
            "code": ErrorCode.VALIDATION_ERROR,
            "message": "Invalid readiness request",
            "detail": "readiness",
        }
    }


def test_runtime_summary_exposes_hermes_runner() -> None:
    """The runtime summary should expose Hermes as the default agent runner."""

    client = TestClient(app)
    response = client.get("/api/v1/runtime/summary")

    assert response.status_code == 200
    payload = response.json()
    assert payload["default_runner"] == "hermes"
    assert payload["hermes_adapter_available"] is True
    assert len(payload["agents"]) >= 3


def test_runtime_summary_documents_human_review_boundaries() -> None:
    """AI-sensitive business agents should expose human review requirements."""

    client = TestClient(app)
    response = client.get("/api/v1/runtime/summary")
    agents = response.json()["agents"]

    material_agent = next(agent for agent in agents if agent["key"] == "material_pre_review_specialist")
    assert material_agent["human_review_required"] is True

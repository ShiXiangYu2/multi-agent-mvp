"""API tests for Agent, ModelProfile, and ToolsetProfile CRUD."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.config import Settings, get_settings
from src.database import Base, get_db_session
from src.main import app
from src.models import ModelProfile
from src.security import decrypt_secret, get_or_create_encryption_key

TEST_TOKEN = "b" * 32
TEST_ENCRYPTION_KEY = "test-encryption-key"


@pytest.fixture
def api_client(tmp_path: Path) -> Iterator[TestClient]:
    """Create a TestClient bound to an isolated SQLite database."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'api.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async def override_db_session() -> Iterator[object]:
        async with session_factory() as session:
            yield session

    def override_settings() -> Settings:
        return Settings(
            _env_file=None,
            platform_api_token=TEST_TOKEN,
            platform_encryption_key=TEST_ENCRYPTION_KEY,
            platform_env_file=tmp_path / ".env",
        )

    async def create_tables() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

    async def drop_tables() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
        await engine.dispose()

    import asyncio

    asyncio.run(create_tables())
    app.dependency_overrides[get_db_session] = override_db_session
    app.dependency_overrides[get_settings] = override_settings
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
        asyncio.run(drop_tables())


def auth_headers() -> dict[str, str]:
    """Return authorization headers for protected API routes."""

    return {"Authorization": f"Bearer {TEST_TOKEN}"}


def create_agent_payload(name: str = "企服知识助手") -> dict[str, object]:
    """Return a valid Agent creation payload."""

    return {
        "name": name,
        "role_description": "回答 SOP 和材料要求问题",
        "system_prompt": "必须引用来源",
        "knowledge_base_ids": ["kb_001"],
        "hermes_config": {"max_rounds": 5},
    }


def test_agent_crud_flow(api_client: TestClient) -> None:
    """Agent CRUD endpoints should create, list, read, update, and delete."""

    created = api_client.post(
        "/api/v1/agents",
        json=create_agent_payload(),
        headers=auth_headers(),
    )
    agent = created.json()
    listed = api_client.get("/api/v1/agents", headers=auth_headers())
    detail = api_client.get(f"/api/v1/agents/{agent['id']}", headers=auth_headers())
    updated = api_client.put(
        f"/api/v1/agents/{agent['id']}",
        json={"status": "idle", "system_prompt": "更新后的提示"},
        headers=auth_headers(),
    )
    deleted = api_client.delete(f"/api/v1/agents/{agent['id']}", headers=auth_headers())
    missing = api_client.get(f"/api/v1/agents/{agent['id']}", headers=auth_headers())

    assert created.status_code == 201
    assert agent["status"] == "created"
    assert listed.status_code == 200
    assert listed.json()[0]["id"] == agent["id"]
    assert detail.status_code == 200
    assert detail.json()["knowledge_base_ids"] == ["kb_001"]
    assert updated.status_code == 200
    assert updated.json()["status"] == "idle"
    assert updated.json()["system_prompt"] == "更新后的提示"
    assert deleted.status_code == 204
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "AGENT_NOT_FOUND"


def test_agent_list_pagination(api_client: TestClient) -> None:
    """Agent list should honor page/page_size parameters."""

    api_client.post("/api/v1/agents", json=create_agent_payload("A1"), headers=auth_headers())
    api_client.post("/api/v1/agents", json=create_agent_payload("A2"), headers=auth_headers())

    response = api_client.get(
        "/api/v1/agents?page=1&page_size=1",
        headers=auth_headers(),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_agent_update_missing_returns_unified_404(api_client: TestClient) -> None:
    """Updating a missing Agent should return AGENT_NOT_FOUND."""

    response = api_client.put(
        "/api/v1/agents/missing",
        json={"status": "idle"},
        headers=auth_headers(),
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "AGENT_NOT_FOUND"


def test_agent_delete_missing_returns_unified_404(api_client: TestClient) -> None:
    """Deleting a missing Agent should return AGENT_NOT_FOUND."""

    response = api_client.delete("/api/v1/agents/missing", headers=auth_headers())

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "AGENT_NOT_FOUND"


def test_protected_crud_rejects_missing_token(api_client: TestClient) -> None:
    """Protected CRUD endpoints should reject missing bearer tokens."""

    response = api_client.get("/api/v1/agents")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "AUTH_INVALID_TOKEN"


def model_profile_payload(name: str = "Default OpenAI") -> dict[str, object]:
    """Return a valid ModelProfile payload."""

    return {
        "name": name,
        "provider": "openai",
        "model": "gpt-4.1-mini",
        "base_url": "https://api.example.com/v1",
        "api_key": "sk-test",
        "parameters": {"temperature": 0.2, "max_tokens": 4096},
        "is_default": True,
    }


def test_model_profile_crud_and_test_connection(api_client: TestClient) -> None:
    """ModelProfile endpoints should support CRUD and connection test."""

    created = api_client.post(
        "/api/v1/settings/model-profiles",
        json=model_profile_payload(),
        headers=auth_headers(),
    )
    profile = created.json()
    listed = api_client.get("/api/v1/settings/model-profiles", headers=auth_headers())
    detail = api_client.get(
        f"/api/v1/settings/model-profiles/{profile['id']}",
        headers=auth_headers(),
    )
    tested = api_client.post(
        f"/api/v1/settings/model-profiles/{profile['id']}/test",
        headers=auth_headers(),
    )
    updated = api_client.put(
        f"/api/v1/settings/model-profiles/{profile['id']}",
        json={"model": "gpt-4.1", "parameters": {"temperature": 0.1}},
        headers=auth_headers(),
    )
    deleted = api_client.delete(
        f"/api/v1/settings/model-profiles/{profile['id']}",
        headers=auth_headers(),
    )

    assert created.status_code == 201
    assert profile["api_key_configured"] is True
    assert "api_key" not in profile
    assert listed.status_code == 200
    assert listed.json()[0]["id"] == profile["id"]
    assert detail.status_code == 200
    assert detail.json()["parameters"]["max_tokens"] == 4096
    assert tested.status_code == 200
    assert tested.json() == {"status": "ok", "message": "Model profile is configured"}
    assert updated.status_code == 200
    assert updated.json()["model"] == "gpt-4.1"
    assert updated.json()["parameters"] == {"temperature": 0.1}
    assert deleted.status_code == 204


def test_model_profile_create_encrypts_api_key(api_client: TestClient) -> None:
    """ModelProfile create should store encrypted API keys, not plaintext."""

    created = api_client.post(
        "/api/v1/settings/model-profiles",
        json=model_profile_payload(),
        headers=auth_headers(),
    )
    profile_id = created.json()["id"]

    import asyncio

    async def read_stored_key() -> str:
        async for session in app.dependency_overrides[get_db_session]():
            profile = await session.get(ModelProfile, profile_id)
            assert profile is not None
            return profile.encrypted_api_key or ""
        return ""

    stored_key = asyncio.run(read_stored_key())

    assert stored_key
    assert stored_key != "sk-test"
    assert (
        decrypt_secret(
            stored_key,
            Settings(_env_file=None, platform_encryption_key=TEST_ENCRYPTION_KEY),
        )
        == "sk-test"
    )
    assert "api_key" not in created.json()


def test_model_profile_update_encrypts_api_key(api_client: TestClient) -> None:
    """ModelProfile update should replace API keys with encrypted values."""

    created = api_client.post(
        "/api/v1/settings/model-profiles",
        json=model_profile_payload(),
        headers=auth_headers(),
    )
    profile_id = created.json()["id"]
    updated = api_client.put(
        f"/api/v1/settings/model-profiles/{profile_id}",
        json={"api_key": "sk-updated"},
        headers=auth_headers(),
    )

    import asyncio

    async def read_stored_key() -> str:
        async for session in app.dependency_overrides[get_db_session]():
            profile = await session.get(ModelProfile, profile_id)
            assert profile is not None
            return profile.encrypted_api_key or ""
        return ""

    stored_key = asyncio.run(read_stored_key())

    assert updated.status_code == 200
    assert "api_key" not in updated.json()
    assert stored_key
    assert stored_key != "sk-updated"
    assert (
        decrypt_secret(
            stored_key,
            Settings(_env_file=None, platform_encryption_key=TEST_ENCRYPTION_KEY),
        )
        == "sk-updated"
    )


def test_model_profile_encryption_key_is_generated_and_persisted(tmp_path: Path) -> None:
    """Missing encryption keys should be generated and persisted for stable decrypts."""

    env_file = tmp_path / ".env"
    settings = Settings(_env_file=None, platform_env_file=env_file)

    generated_key = get_or_create_encryption_key(settings)
    persisted_key = get_or_create_encryption_key(settings)

    assert generated_key == persisted_key
    assert generated_key
    assert f"PLATFORM_ENCRYPTION_KEY={generated_key}" in env_file.read_text(encoding="utf-8")


def test_model_profile_missing_returns_unified_404(api_client: TestClient) -> None:
    """Missing ModelProfile should use the unified error envelope."""

    response = api_client.get(
        "/api/v1/settings/model-profiles/missing",
        headers=auth_headers(),
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "MODEL_UNAVAILABLE"


def test_model_profile_test_missing_returns_unified_404(api_client: TestClient) -> None:
    """Testing a missing ModelProfile should use the unified error envelope."""

    response = api_client.post(
        "/api/v1/settings/model-profiles/missing/test",
        headers=auth_headers(),
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "MODEL_UNAVAILABLE"


def test_model_profile_delete_missing_returns_unified_404(api_client: TestClient) -> None:
    """Deleting a missing ModelProfile should use the unified error envelope."""

    response = api_client.delete(
        "/api/v1/settings/model-profiles/missing",
        headers=auth_headers(),
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "MODEL_UNAVAILABLE"


def toolset_profile_payload(name: str = "Default Tools") -> dict[str, object]:
    """Return a valid ToolsetProfile payload."""

    return {
        "name": name,
        "enabled_toolsets": ["rag"],
        "disabled_toolsets": ["shell"],
        "guardrails_config": {"human_review": True},
    }


def test_toolset_profile_crud_flow(api_client: TestClient) -> None:
    """ToolsetProfile endpoints should support CRUD."""

    created = api_client.post(
        "/api/v1/settings/toolset-profiles",
        json=toolset_profile_payload(),
        headers=auth_headers(),
    )
    profile = created.json()
    listed = api_client.get("/api/v1/settings/toolset-profiles", headers=auth_headers())
    detail = api_client.get(
        f"/api/v1/settings/toolset-profiles/{profile['id']}",
        headers=auth_headers(),
    )
    updated = api_client.put(
        f"/api/v1/settings/toolset-profiles/{profile['id']}",
        json={"disabled_toolsets": ["shell", "filesystem"]},
        headers=auth_headers(),
    )
    deleted = api_client.delete(
        f"/api/v1/settings/toolset-profiles/{profile['id']}",
        headers=auth_headers(),
    )

    assert created.status_code == 201
    assert profile["enabled_toolsets"] == ["rag"]
    assert listed.status_code == 200
    assert listed.json()[0]["id"] == profile["id"]
    assert detail.status_code == 200
    assert detail.json()["guardrails_config"] == {"human_review": True}
    assert updated.status_code == 200
    assert updated.json()["disabled_toolsets"] == ["shell", "filesystem"]
    assert deleted.status_code == 204


def test_toolset_profile_missing_returns_unified_404(api_client: TestClient) -> None:
    """Missing ToolsetProfile should use the unified error envelope."""

    response = api_client.get(
        "/api/v1/settings/toolset-profiles/missing",
        headers=auth_headers(),
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_toolset_profile_delete_missing_returns_unified_404(api_client: TestClient) -> None:
    """Deleting a missing ToolsetProfile should use the unified error envelope."""

    response = api_client.delete(
        "/api/v1/settings/toolset-profiles/missing",
        headers=auth_headers(),
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"

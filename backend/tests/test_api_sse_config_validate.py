"""Tests for Agent validate-config and SSE chat endpoints."""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.config import Settings, get_settings
from src.database import Base, get_db_session
from src.main import app

TEST_TOKEN = "b" * 32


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
            platform_encryption_key="test-encryption-key",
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


def create_agent(api_client: TestClient, hermes_config: dict[str, object] | None) -> str:
    """Create an Agent and return its id."""

    response = api_client.post(
        "/api/v1/agents",
        json={
            "name": "企服知识助手",
            "role_description": "回答 SOP 和材料要求问题",
            "system_prompt": "必须引用来源",
            "knowledge_base_ids": ["kb_001"],
            "hermes_config": hermes_config,
        },
        headers=auth_headers(),
    )

    assert response.status_code == 201
    return str(response.json()["id"])


def parse_sse_events(body: str) -> list[dict[str, object]]:
    """Parse an SSE body into event dictionaries for assertions."""

    events: list[dict[str, object]] = []
    for block in body.strip().split("\n\n"):
        parsed: dict[str, object] = {}
        for line in block.splitlines():
            name, value = line.split(": ", 1)
            parsed[name] = json.loads(value) if name == "data" else value
        events.append(parsed)
    return events


def test_validate_config_accepts_known_hermes_fields(api_client: TestClient) -> None:
    """validate-config should accept the supported Hermes L3 config fields."""

    agent_id = create_agent(
        api_client,
        {
            "max_iterations": 5,
            "tool_delay": 0.1,
            "context_engine": "default",
            "max_tokens": 4096,
            "temperature": 0.2,
            "top_p": 0.8,
        },
    )

    response = api_client.post(
        f"/api/v1/agents/{agent_id}/validate-config",
        headers=auth_headers(),
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["valid"] is True
    assert payload["errors"] == []
    assert payload["warnings"] == []
    assert payload["config"]["max_iterations"] == 5


def test_validate_config_rejects_unknown_fields(api_client: TestClient) -> None:
    """validate-config should reject unknown Hermes config keys."""

    agent_id = create_agent(api_client, {"max_iterations": 5, "unknown_field": True})

    response = api_client.post(
        f"/api/v1/agents/{agent_id}/validate-config",
        headers=auth_headers(),
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["valid"] is False
    assert payload["config"] is None
    assert payload["errors"][0]["field"] == "unknown_field"


def test_validate_config_missing_agent_returns_unified_404(api_client: TestClient) -> None:
    """validate-config should use the unified Agent 404 envelope."""

    response = api_client.post("/api/v1/agents/missing/validate-config", headers=auth_headers())

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "AGENT_NOT_FOUND"


def test_chat_stream_returns_sse_format(api_client: TestClient) -> None:
    """chat/stream should return text/event-stream with event ids and JSON data."""

    agent_id = create_agent(api_client, {"max_iterations": 5})

    response = api_client.post(
        f"/api/v1/agents/{agent_id}/chat/stream",
        json={"message": "工商注册需要哪些材料？"},
        headers=auth_headers(),
    )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert "event: token" in response.text
    assert "id: evt_1" in response.text
    assert "data: {" in response.text


def test_chat_stream_includes_required_event_types(api_client: TestClient) -> None:
    """chat/stream should include token, source_citation, and done events."""

    agent_id = create_agent(api_client, {"max_iterations": 5})

    response = api_client.post(
        f"/api/v1/agents/{agent_id}/chat/stream",
        json={"message": "代理记账报税流程是什么？"},
        headers=auth_headers(),
    )
    events = parse_sse_events(response.text)
    event_types = {event["event"] for event in events}

    assert response.status_code == 200
    assert {"token", "source_citation", "done"}.issubset(event_types)
    assert all("id" in event for event in events)
    assert all(isinstance(event["data"], dict) for event in events)

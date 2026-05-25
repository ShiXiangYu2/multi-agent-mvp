"""API tests for the business-service AI knowledge assistant."""

from __future__ import annotations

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
    """Create a TestClient bound to isolated database and data directories."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'ai-assistant.db'}"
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
            data_dir=tmp_path / "data",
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


def create_knowledge_base(api_client: TestClient, name: str) -> str:
    """Create a knowledge base and return its id."""

    response = api_client.post(
        "/api/v1/knowledge-bases",
        json={"name": name, "description": "企服知识库", "status": "ready"},
        headers=auth_headers(),
    )
    assert response.status_code == 201
    return str(response.json()["id"])


def upload_document(
    api_client: TestClient,
    knowledge_base_id: str,
    filename: str,
    content: str,
) -> str:
    """Upload one indexed document and return its id."""

    response = api_client.post(
        f"/api/v1/knowledge-bases/{knowledge_base_id}/documents",
        json={"filename": filename, "content": content, "content_type": "text/markdown"},
        headers=auth_headers(),
    )
    assert response.status_code == 201
    return str(response.json()["id"])


def test_ai_assistant_returns_citation_backed_answer(api_client: TestClient) -> None:
    """The assistant should answer SOP/material questions with source citations."""

    kb_id = create_knowledge_base(api_client, "工商注册 SOP")
    document_id = upload_document(
        api_client,
        kb_id,
        "business-registration.md",
        "工商注册 SOP：核名后需要法人身份证、注册地址证明和经营范围。报价口径：基础套餐 1980 元。",
    )

    response = api_client.post(
        "/api/v1/ai-assistant/query",
        json={
            "question": "工商注册需要哪些材料",
            "knowledge_base_ids": [kb_id],
            "service_type": "business_registration",
            "limit": 3,
        },
        headers=auth_headers(),
    )

    assert response.status_code == 200
    payload = response.json()
    assert "法人身份证" in payload["answer"]
    assert "[1]" in payload["answer"]
    assert payload["confidence"] >= 0.6
    assert payload["needs_human_confirmation"] is True
    assert payload["metadata"]["requires_human_confirmation"] is True
    assert payload["metadata"]["forbidden_scope"]
    assert payload["citations"][0]["knowledge_base_id"] == kb_id
    assert payload["citations"][0]["document_id"] == document_id
    assert payload["citations"][0]["source"] == "business-registration.md"
    assert payload["citations"][0]["score"] > 0


def test_ai_assistant_respects_knowledge_base_scope(api_client: TestClient) -> None:
    """The assistant should only search explicitly scoped knowledge bases."""

    registration_kb_id = create_knowledge_base(api_client, "工商注册 SOP")
    bookkeeping_kb_id = create_knowledge_base(api_client, "代理记账 SOP")
    upload_document(
        api_client,
        registration_kb_id,
        "registration.md",
        "工商注册需要法人身份证和注册地址证明。",
    )
    upload_document(
        api_client,
        bookkeeping_kb_id,
        "bookkeeping.md",
        "代理记账报税需要银行流水、发票、工资表和月度申报材料。",
    )

    response = api_client.post(
        "/api/v1/ai-assistant/query",
        json={"question": "银行流水属于什么材料", "knowledge_base_ids": [bookkeeping_kb_id]},
        headers=auth_headers(),
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["citations"]
    assert {item["knowledge_base_id"] for item in payload["citations"]} == {bookkeeping_kb_id}
    assert "银行流水" in payload["answer"]


def test_ai_assistant_returns_low_confidence_without_hits(api_client: TestClient) -> None:
    """The assistant should not fabricate answers when retrieval has no relevant hit."""

    kb_id = create_knowledge_base(api_client, "工商注册 SOP")
    upload_document(
        api_client,
        kb_id,
        "registration.md",
        "工商注册需要法人身份证和注册地址证明。",
    )

    response = api_client.post(
        "/api/v1/ai-assistant/query",
        json={"question": "火星移民火箭发射", "knowledge_base_ids": [kb_id]},
        headers=auth_headers(),
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["citations"] == []
    assert payload["confidence"] < 0.4
    assert "没有足够" in payload["answer"]
    assert payload["needs_human_confirmation"] is True


def test_ai_assistant_missing_knowledge_base_uses_error_envelope(
    api_client: TestClient,
) -> None:
    """Missing scoped knowledge bases should use the platform error envelope."""

    response = api_client.post(
        "/api/v1/ai-assistant/query",
        json={"question": "工商注册材料", "knowledge_base_ids": ["missing-kb"]},
        headers=auth_headers(),
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "KNOWLEDGE_NOT_FOUND"

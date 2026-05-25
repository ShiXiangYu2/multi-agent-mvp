"""Tests for RAG engine, document processing, and knowledge base API."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.ai.document_processor import chunk_text
from src.ai.rag_engine import RAGEngine, rrf_fuse
from src.config import Settings, get_settings
from src.database import Base, get_db_session
from src.main import app

TEST_TOKEN = "b" * 32


@pytest.fixture
def api_client(tmp_path: Path) -> Iterator[TestClient]:
    """Create a TestClient bound to isolated database and data directories."""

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
    app.state.test_data_dir = tmp_path / "data"
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
        asyncio.run(drop_tables())


def auth_headers() -> dict[str, str]:
    """Return authorization headers for protected API routes."""

    return {"Authorization": f"Bearer {TEST_TOKEN}"}


def create_knowledge_base(api_client: TestClient, name: str = "工商注册 SOP") -> str:
    """Create a knowledge base through the API and return its id."""

    response = api_client.post(
        "/api/v1/knowledge-bases",
        json={"name": name, "description": "企服材料与流程"},
        headers=auth_headers(),
    )
    assert response.status_code == 201
    return str(response.json()["id"])


def test_chunk_text_uses_overlap() -> None:
    """Document chunks should use the configured overlap."""

    text = "abcdefghijklmnopqrstuvwxyz"
    chunks = chunk_text(text, chunk_size=10, overlap=3)

    assert chunks == ["abcdefghij", "hijklmnopq", "opqrstuvwx", "vwxyz"]


def test_rrf_fuse_combines_ranked_lists() -> None:
    """RRF should reward items that appear in multiple rank lists."""

    scores = rrf_fuse([["a", "b"], ["b", "c"]], k=60)

    assert scores["b"] > scores["a"]
    assert scores["b"] > scores["c"]


def test_rag_engine_indexes_and_retrieves_chunks(tmp_path: Path) -> None:
    """RAGEngine should index chunks and retrieve relevant content."""

    engine = RAGEngine(tmp_path / "chroma")
    indexed = engine.index_document(
        knowledge_base_id="kb_1",
        document_id="doc_1",
        source="materials.md",
        chunks=["工商注册需要法人身份证和经营范围", "代理记账需要银行流水和发票"],
    )

    results = engine.search("kb_1", "法人身份证", limit=2)

    assert indexed == 2
    assert results
    assert results[0].source == "materials.md"
    assert "法人身份证" in results[0].content


def test_knowledge_base_crud_flow(api_client: TestClient) -> None:
    """Knowledge base API should create, list, read, update, and delete."""

    kb_id = create_knowledge_base(api_client)
    listed = api_client.get("/api/v1/knowledge-bases", headers=auth_headers())
    detail = api_client.get(f"/api/v1/knowledge-bases/{kb_id}", headers=auth_headers())
    updated = api_client.put(
        f"/api/v1/knowledge-bases/{kb_id}",
        json={"status": "ready", "description": "已启用"},
        headers=auth_headers(),
    )
    deleted = api_client.delete(f"/api/v1/knowledge-bases/{kb_id}", headers=auth_headers())
    missing = api_client.get(f"/api/v1/knowledge-bases/{kb_id}", headers=auth_headers())

    assert listed.status_code == 200
    assert listed.json()[0]["id"] == kb_id
    assert detail.status_code == 200
    assert updated.status_code == 200
    assert updated.json()["status"] == "ready"
    assert deleted.status_code == 204
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "KNOWLEDGE_NOT_FOUND"


def test_document_upload_indexes_and_lists_document(api_client: TestClient) -> None:
    """Uploading a document should persist metadata and index chunks."""

    kb_id = create_knowledge_base(api_client)
    uploaded = api_client.post(
        f"/api/v1/knowledge-bases/{kb_id}/documents",
        json={
            "filename": "materials.md",
            "content": "工商注册材料包括法人身份证、注册地址证明、经营范围。",
            "content_type": "text/markdown",
        },
        headers=auth_headers(),
    )
    listed = api_client.get(f"/api/v1/knowledge-bases/{kb_id}/documents", headers=auth_headers())

    assert uploaded.status_code == 201
    assert uploaded.json()["status"] == "ready"
    assert uploaded.json()["chunk_count"] >= 1
    assert Path(uploaded.json()["file_path"]).is_absolute() is False
    assert (api_client.app.state.test_data_dir / uploaded.json()["file_path"]).exists()
    assert listed.status_code == 200
    assert listed.json()[0]["filename"] == "materials.md"


def test_query_api_returns_indexed_hits(api_client: TestClient) -> None:
    """Query API should return RAG hits with source and chunk metadata."""

    kb_id = create_knowledge_base(api_client)
    api_client.post(
        f"/api/v1/knowledge-bases/{kb_id}/documents",
        json={
            "filename": "bookkeeping.txt",
            "content": "代理记账报税需要银行流水、发票、工资表，每月进行申报。",
        },
        headers=auth_headers(),
    )

    response = api_client.post(
        f"/api/v1/knowledge-bases/{kb_id}/query",
        json={"query": "银行流水", "limit": 3},
        headers=auth_headers(),
    )

    assert response.status_code == 200
    results = response.json()["results"]
    assert results
    assert results[0]["source"] == "bookkeeping.txt"
    assert "银行流水" in results[0]["content"]
    assert results[0]["score"] > 0


def test_document_delete_removes_document_from_query_results(api_client: TestClient) -> None:
    """Deleting a document should remove its indexed chunks."""

    kb_id = create_knowledge_base(api_client)
    uploaded = api_client.post(
        f"/api/v1/knowledge-bases/{kb_id}/documents",
        json={"filename": "delete-me.txt", "content": "特殊关键词 AlphaBetaGamma"},
        headers=auth_headers(),
    )
    document_id = uploaded.json()["id"]
    deleted = api_client.delete(
        f"/api/v1/knowledge-bases/{kb_id}/documents/{document_id}",
        headers=auth_headers(),
    )
    query = api_client.post(
        f"/api/v1/knowledge-bases/{kb_id}/query",
        json={"query": "AlphaBetaGamma"},
        headers=auth_headers(),
    )

    assert deleted.status_code == 204
    assert query.status_code == 200
    assert query.json()["results"] == []


def test_document_upload_rejects_unsupported_extension(api_client: TestClient) -> None:
    """Document upload should reject unsupported file extensions."""

    kb_id = create_knowledge_base(api_client)
    response = api_client.post(
        f"/api/v1/knowledge-bases/{kb_id}/documents",
        json={"filename": "image.png", "content": "not supported"},
        headers=auth_headers(),
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_knowledge_base_routes_reject_missing_token(api_client: TestClient) -> None:
    """Knowledge base routes should require bearer auth."""

    response = api_client.get("/api/v1/knowledge-bases")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "AUTH_INVALID_TOKEN"


def test_csv_upload_can_be_indexed_and_queried(api_client: TestClient) -> None:
    """CSV documents should be accepted and searchable."""

    kb_id = create_knowledge_base(api_client)
    uploaded = api_client.post(
        f"/api/v1/knowledge-bases/{kb_id}/documents",
        json={
            "filename": "prices.csv",
            "content": "service,material\n工商注册,法人身份证\n代理记账,银行流水\n",
            "content_type": "text/csv",
        },
        headers=auth_headers(),
    )
    query = api_client.post(
        f"/api/v1/knowledge-bases/{kb_id}/query",
        json={"query": "法人身份证"},
        headers=auth_headers(),
    )

    assert uploaded.status_code == 201
    assert uploaded.json()["status"] == "ready"
    assert query.status_code == 200
    assert query.json()["results"][0]["source"] == "prices.csv"


def test_duplicate_filename_uploads_use_distinct_storage_keys(api_client: TestClient) -> None:
    """Duplicate filenames in one knowledge base should not overwrite each other."""

    kb_id = create_knowledge_base(api_client)
    first = api_client.post(
        f"/api/v1/knowledge-bases/{kb_id}/documents",
        json={"filename": "same.md", "content": "第一份文件 AlphaOne"},
        headers=auth_headers(),
    )
    second = api_client.post(
        f"/api/v1/knowledge-bases/{kb_id}/documents",
        json={"filename": "same.md", "content": "第二份文件 BetaTwo"},
        headers=auth_headers(),
    )
    first_path = api_client.app.state.test_data_dir / first.json()["file_path"]
    second_path = api_client.app.state.test_data_dir / second.json()["file_path"]

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["file_path"] != second.json()["file_path"]
    assert first_path.exists()
    assert second_path.exists()

    deleted = api_client.delete(
        f"/api/v1/knowledge-bases/{kb_id}/documents/{first.json()['id']}",
        headers=auth_headers(),
    )

    assert deleted.status_code == 204
    assert first_path.exists() is False
    assert second_path.exists() is True


def test_knowledge_base_delete_removes_files_and_index(api_client: TestClient) -> None:
    """Deleting a knowledge base should remove files and indexed chunks."""

    kb_id = create_knowledge_base(api_client)
    uploaded = api_client.post(
        f"/api/v1/knowledge-bases/{kb_id}/documents",
        json={"filename": "kb-delete.txt", "content": "删除知识库同步清理 GammaDelta"},
        headers=auth_headers(),
    )
    file_path = api_client.app.state.test_data_dir / uploaded.json()["file_path"]
    assert file_path.exists() is True

    deleted = api_client.delete(f"/api/v1/knowledge-bases/{kb_id}", headers=auth_headers())
    engine = RAGEngine(api_client.app.state.test_data_dir / "chroma")

    assert deleted.status_code == 204
    assert file_path.exists() is False
    assert engine.search(kb_id, "GammaDelta") == []


def test_document_upload_rejects_content_over_size_limit(
    api_client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Document upload should enforce the byte-size limit."""

    monkeypatch.setattr("src.ai.document_processor.MAX_DOCUMENT_BYTES", 8)
    kb_id = create_knowledge_base(api_client)
    response = api_client.post(
        f"/api/v1/knowledge-bases/{kb_id}/documents",
        json={"filename": "too-large.txt", "content": "123456789"},
        headers=auth_headers(),
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"

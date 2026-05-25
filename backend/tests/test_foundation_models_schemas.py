"""Tests for Foundation ORM models, schemas, and token reset."""

from __future__ import annotations

from pathlib import Path
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import inspect, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import selectinload

from src.api.errors import ErrorCode
from src.auth import get_or_create_platform_token, rotate_platform_token
from src.config import Settings, get_settings
from src.database import Base
from src.main import app
from src.models import (
    Agent,
    AuditLog,
    ChannelBinding,
    Document,
    KnowledgeBase,
    ModelProfile,
    ToolsetProfile,
    Workflow,
    WorkflowNode,
)
from src.schemas import (
    AgentCreate,
    ChatRequest,
    DocumentRead,
    KnowledgeBaseCreate,
    ModelProfileCreate,
    ToolsetProfileCreate,
)


@pytest.mark.asyncio
async def test_foundation_metadata_create_all_creates_core_tables(tmp_path: Path) -> None:
    """Base.metadata.create_all should create all Foundation tables."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'models.db'}"
    engine = create_async_engine(database_url)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
        tables = await connection.run_sync(
            lambda sync_connection: inspect(sync_connection).get_table_names()
        )

    await engine.dispose()
    assert {
        "agents",
        "model_profiles",
        "toolset_profiles",
        "channel_bindings",
        "knowledge_bases",
        "documents",
        "audit_logs",
        "workflows",
        "workflow_nodes",
    }.issubset(set(tables))


@pytest.mark.asyncio
async def test_agent_relationships_are_mapped(tmp_path: Path) -> None:
    """Agent should relate to model, toolset, channel binding, and audit log records."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'relations.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        model_profile = ModelProfile(
            name="Default OpenAI",
            provider="openai",
            model="gpt-4.1-mini",
            parameters={"temperature": 0.2},
        )
        toolset_profile = ToolsetProfile(
            name="Default Tools",
            enabled_toolsets=["rag"],
            disabled_toolsets=["shell"],
            guardrails_config={"pii_masking": True},
        )
        agent = Agent(
            name="企服知识助手",
            role_description="回答 SOP 和材料要求问题",
            system_prompt="必须引用来源",
            knowledge_base_ids=["kb_001"],
            hermes_config={"max_rounds": 5},
            model_profile=model_profile,
            toolset_profile=toolset_profile,
        )
        agent.channel_bindings.append(
            ChannelBinding(
                platform="web",
                platform_channel_id="internal-workbench",
                config={"source": "workbench"},
            )
        )
        session.add(agent)
        await session.flush()
        session.add(
            AuditLog(
                type="system_operation",
                actor=agent.id,
                action="create",
                input_data='{"name":"企服知识助手"}',
                output_data='{"status":"created"}',
                metadata_json='{"duration_ms":1}',
            )
        )
        await session.commit()

        result = await session.execute(
            select(Agent).options(
                selectinload(Agent.model_profile),
                selectinload(Agent.toolset_profile),
                selectinload(Agent.channel_bindings),
            )
        )
        stored_agent = result.scalar_one()
        audit_result = await session.execute(select(AuditLog))
        audit_log = audit_result.scalar_one()

    await engine.dispose()
    UUID(stored_agent.id)
    assert stored_agent.model_profile is not None
    assert stored_agent.model_profile.provider == "openai"
    assert stored_agent.model_profile.model == "gpt-4.1-mini"
    assert stored_agent.model_profile.parameters == {"temperature": 0.2}
    assert stored_agent.toolset_profile is not None
    assert stored_agent.toolset_profile.enabled_toolsets == ["rag"]
    assert stored_agent.toolset_profile.disabled_toolsets == ["shell"]
    assert stored_agent.toolset_profile.guardrails_config == {"pii_masking": True}
    assert stored_agent.system_prompt == "必须引用来源"
    assert stored_agent.knowledge_base_ids == ["kb_001"]
    assert stored_agent.hermes_config == {"max_rounds": 5}
    assert stored_agent.channel_bindings[0].platform == "web"
    assert stored_agent.channel_bindings[0].routing_strategy == "fixed"
    assert stored_agent.channel_bindings[0].config == {"source": "workbench"}
    assert audit_log.type == "system_operation"
    assert audit_log.actor == stored_agent.id
    assert audit_log.action == "create"
    assert audit_log.input_data == '{"name":"企服知识助手"}'
    assert audit_log.output_data == '{"status":"created"}'
    assert audit_log.metadata_json == '{"duration_ms":1}'


@pytest.mark.asyncio
async def test_knowledge_base_and_workflow_relationships_are_mapped(tmp_path: Path) -> None:
    """Knowledge bases and workflows should own their child rows."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'children.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        knowledge_base = KnowledgeBase(name="企服 SOP")
        knowledge_base.documents.append(
            Document(
                filename="materials.md",
                content_type="text/markdown",
                file_size_bytes=128,
                file_path="/data/materials.md",
            )
        )
        workflow = Workflow(name="材料预审流程")
        workflow.nodes.append(WorkflowNode(key="review", node_type="agent_execute"))
        session.add_all([knowledge_base, workflow])
        await session.commit()

        kb_result = await session.execute(
            select(KnowledgeBase).options(selectinload(KnowledgeBase.documents))
        )
        workflow_result = await session.execute(
            select(Workflow).options(selectinload(Workflow.nodes))
        )
        stored_kb = kb_result.scalar_one()
        stored_workflow = workflow_result.scalar_one()

    await engine.dispose()
    assert stored_kb.documents[0].filename == "materials.md"
    assert stored_kb.documents[0].file_path == "/data/materials.md"
    assert stored_kb.documents[0].status == "indexing"
    assert stored_workflow.nodes[0].node_type == "agent_execute"


def test_agent_create_schema_defaults_are_stable() -> None:
    """AgentCreate should expose the default runner and created status."""

    payload = AgentCreate(name="test", role_description="helper").model_dump()

    assert payload["runner_type"] == "hermes"
    assert payload["status"] == "created"
    assert payload["model_profile_id"] is None
    assert payload["knowledge_base_ids"] == []
    assert payload["hermes_config"] is None


def test_agent_create_schema_rejects_empty_name() -> None:
    """AgentCreate should reject empty names."""

    with pytest.raises(ValidationError):
        AgentCreate(name="", role_description="helper")


def test_foundation_schemas_accept_minimal_payloads() -> None:
    """Foundation schemas should validate the minimal create payloads."""

    model_profile = ModelProfileCreate(
        name="Default",
        provider="openai",
        model="gpt-4.1-mini",
        parameters={"temperature": 0.2, "max_tokens": 4096},
    )
    toolset_profile = ToolsetProfileCreate(
        name="Default Tools",
        disabled_toolsets=["shell"],
        guardrails_config={"human_review": True},
    )
    knowledge_base = KnowledgeBaseCreate(name="SOP")
    chat_request = ChatRequest(
        message="工商注册需要哪些材料？",
        conversation_id="conv_001",
        knowledge_base_ids=["kb_001"],
        last_event_id="evt_001",
    )

    assert model_profile.parameters["temperature"] == 0.2
    assert toolset_profile.enabled_toolsets == []
    assert toolset_profile.disabled_toolsets == ["shell"]
    assert toolset_profile.guardrails_config == {"human_review": True}
    assert knowledge_base.status == "draft"
    assert chat_request.conversation_id == "conv_001"
    assert chat_request.knowledge_base_ids == ["kb_001"]
    assert chat_request.stream is True


def test_document_schema_exposes_file_path_contract() -> None:
    """DocumentRead should expose the Spec field file_path."""

    payload = DocumentRead.model_validate(
        {
            "id": "00000000-0000-0000-0000-000000000001",
            "knowledge_base_id": "00000000-0000-0000-0000-000000000002",
            "filename": "materials.md",
            "content_type": "text/markdown",
            "file_size_bytes": 128,
            "file_path": "/data/materials.md",
            "chunk_count": 0,
            "status": "indexing",
            "created_at": "2026-05-23T00:00:00Z",
        }
    )

    assert payload.file_path == "/data/materials.md"


def test_platform_token_is_persisted_to_env_file(tmp_path: Path) -> None:
    """Generated platform tokens should be persisted to dotenv storage."""

    env_file = tmp_path / ".env"
    settings = Settings(_env_file=None, platform_env_file=env_file)

    token = get_or_create_platform_token(settings, env_file=env_file)
    second_token = get_or_create_platform_token(settings, env_file=env_file)

    assert len(token) == 32
    assert second_token == token
    assert f"PLATFORM_API_TOKEN={token}" in env_file.read_text(encoding="utf-8")


def test_rotate_platform_token_invalidates_previous_value(tmp_path: Path) -> None:
    """Token rotation should replace the previously persisted token."""

    env_file = tmp_path / ".env"
    settings = Settings(_env_file=None, platform_env_file=env_file)

    old_token = get_or_create_platform_token(settings, env_file=env_file)
    new_token = rotate_platform_token(settings, env_file=env_file)

    assert new_token != old_token
    assert f"PLATFORM_API_TOKEN={new_token}" in env_file.read_text(encoding="utf-8")


def test_reset_token_endpoint_rotates_and_rejects_old_token(tmp_path: Path) -> None:
    """The reset-token endpoint should rotate the bearer token immediately."""

    env_file = tmp_path / ".env"
    settings = Settings(_env_file=None, platform_env_file=env_file)
    old_token = get_or_create_platform_token(settings, env_file=env_file)

    def override_settings() -> Settings:
        """Return settings loaded from the test dotenv file."""

        return Settings(_env_file=env_file, platform_env_file=env_file)

    app.dependency_overrides[get_settings] = override_settings
    try:
        client = TestClient(app)
        response = client.post(
            "/api/v1/settings/reset-token",
            headers={"Authorization": f"Bearer {old_token}"},
        )
        new_token = response.json()["token"]
        rejected_response = client.post(
            "/api/v1/settings/reset-token",
            headers={"Authorization": f"Bearer {old_token}"},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert len(new_token) == 32
    assert new_token != old_token
    assert rejected_response.status_code == 401
    assert rejected_response.json()["error"]["code"] == ErrorCode.AUTH_INVALID_TOKEN


def test_reset_token_endpoint_rejects_process_env_token(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The reset-token endpoint should not claim rotation for process env tokens."""

    env_file = tmp_path / ".env"
    process_token = "a" * 32
    monkeypatch.setenv("PLATFORM_API_TOKEN", process_token)

    def override_settings() -> Settings:
        """Return settings that read the process token and test dotenv file."""

        return Settings(_env_file=env_file, platform_env_file=env_file)

    app.dependency_overrides[get_settings] = override_settings
    try:
        client = TestClient(app)
        response = client.post(
            "/api/v1/settings/reset-token",
            headers={"Authorization": f"Bearer {process_token}"},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 400
    assert response.json()["error"]["code"] == ErrorCode.VALIDATION_ERROR

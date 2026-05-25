"""Tests for Hermes runtime orchestration and pipeline foundation."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncGenerator
from pathlib import Path

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.ai.agent_pool import AgentPool
from src.ai.runner import AgentRunner, AgentStatus, RunnerContext, RunnerEvent, RunnerHooks
from src.api.errors import PlatformException
from src.database import Base
from src.models import Agent, ModelProfile, ToolsetProfile
from src.pipeline import EventBus, PipelineEvent, PipelineScheduler, PipelineStage, StagePhase
from src.pipeline.stages import (
    DEFAULT_STAGES,
    AgentExecuteStage,
    AuditLogStage,
    CitationInjectStage,
    InputFilterStage,
    IntentRouterStage,
    OutputFilterStage,
    RAGRetrievalStage,
    RateLimitStage,
    RespondStage,
)
from src.security import encrypt_secret
from src.services.orchestrator import HermesRuntimeOrchestrator


class FakeRunner(AgentRunner[dict]):
    """Lightweight runner used to test pool/orchestrator behavior."""

    runner_type = "hermes"

    def __init__(self) -> None:
        self.context: RunnerContext[dict] | None = None
        self.status = AgentStatus.IDLE
        self.output: str | None = None

    async def mount(
        self,
        context: RunnerContext[dict],
        hooks: RunnerHooks | None = None,
    ) -> None:
        """Store context and mark the runner as mounted."""

        self.context = context
        self.status = AgentStatus.ACTIVE

    async def execute_turn(self) -> AsyncGenerator[RunnerEvent, None]:
        """Yield a deterministic token and completion event."""

        self.output = "fake-output"
        yield RunnerEvent(type="token", content="fake-output")
        yield RunnerEvent(type="completed", content="fake-output")
        self.status = AgentStatus.COMPLETED

    async def run_to_completion(self, max_rounds: int = 25) -> AsyncGenerator[RunnerEvent, None]:
        """Run the fake single-turn flow."""

        async for event in self.execute_turn():
            yield event

    def snapshot(self) -> AgentStatus:
        """Return the fake runner status."""

        return self.status

    def collect_output(self) -> str | None:
        """Return the fake output after execution."""

        return self.output


class RecordingStage(PipelineStage):
    """Stage that appends its name to the event trace."""

    timeout_seconds = 1.0

    def __init__(self, name: str, order: int, phase: StagePhase, stop: bool = False) -> None:
        self.name = name
        self.order = order
        self.phase = phase
        self.stop = stop

    async def process(self, event: PipelineEvent) -> None:
        """Record execution and optionally stop propagation."""

        event.metadata.setdefault("trace", []).append(self.name)
        if self.stop:
            event.stop_propagation()


class SlowStage(PipelineStage):
    """Stage that exceeds its configured timeout."""

    name = "slow"
    order = 1
    phase = StagePhase.PRE
    timeout_seconds = 0.01

    async def process(self, event: PipelineEvent) -> None:
        """Sleep longer than timeout_seconds."""

        await asyncio.sleep(0.05)


@pytest.fixture
async def db_session(tmp_path: Path) -> AsyncGenerator[AsyncSession, None]:
    """Create an isolated async DB session for orchestrator tests."""

    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'pipeline.db'}")
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    async with session_factory() as session:
        yield session
    await engine.dispose()


def make_event(event_id: str = "evt_1") -> PipelineEvent:
    """Build a pipeline event for tests."""

    return PipelineEvent(
        event_id=event_id,
        message="hello",
        conversation_id="conv_1",
        target_agent_id="agent_1",
    )


@pytest.mark.asyncio
async def test_agent_pool_reuses_and_recycles_runner() -> None:
    """AgentPool should reuse a conversation runner and recycle it on request."""

    pool = AgentPool(runner_factory=FakeRunner)

    first = await pool.get_or_create("agent_1", "conv_1", {"model": "fake"})
    second = await pool.get_or_create("agent_1", "conv_1", {"model": "fake"})
    await pool.recycle("agent_1", "conv_1")
    third = await pool.get_or_create("agent_1", "conv_1", {"model": "fake"})

    assert first is second
    assert first is not third
    assert pool.size == 1


@pytest.mark.asyncio
async def test_agent_pool_evicts_lru_when_limit_is_reached() -> None:
    """AgentPool should enforce the global max instance limit."""

    pool = AgentPool(max_total_instances=1, runner_factory=FakeRunner)

    first = await pool.get_or_create("agent_1", "conv_1", {"model": "fake"})
    second = await pool.get_or_create("agent_2", "conv_1", {"model": "fake"})

    assert first is not second
    assert pool.size == 1


@pytest.mark.asyncio
async def test_orchestrator_builds_runner_config_and_returns_runner(
    db_session: AsyncSession,
) -> None:
    """Orchestrator should map Agent/Profile records into a mounted runner config."""

    model_profile = ModelProfile(
        name="Default OpenAI",
        provider="openai",
        model="gpt-4.1-mini",
        base_url="https://api.example.com/v1",
        encrypted_api_key=encrypt_secret("sk-test"),
        parameters={"temperature": 0.2},
    )
    toolset_profile = ToolsetProfile(
        name="Default Tools",
        enabled_toolsets=["rag"],
        disabled_toolsets=["shell"],
        guardrails_config={"human_review": True},
    )
    agent = Agent(
        name="企服知识助手",
        role_description="回答 SOP 和材料要求问题",
        system_prompt="必须引用来源",
        hermes_config={"max_iterations": 5},
        model_profile=model_profile,
        toolset_profile=toolset_profile,
    )
    db_session.add(agent)
    await db_session.commit()
    pool = AgentPool(runner_factory=FakeRunner)
    orchestrator = HermesRuntimeOrchestrator(db_session, pool)

    runner = await orchestrator.get_or_create_agent(agent.id, "conv_1", "hello")

    assert isinstance(runner, FakeRunner)
    assert runner.context is not None
    assert runner.context.agent_config["provider"] == "openai"
    assert runner.context.agent_config["model"] == "gpt-4.1-mini"
    assert runner.context.agent_config["api_key"] == "sk-test"
    assert runner.context.agent_config["enabled_toolsets"] == ["rag"]
    assert runner.context.agent_config["max_iterations"] == 5


@pytest.mark.asyncio
async def test_orchestrator_rejects_unknown_hermes_config(
    db_session: AsyncSession,
) -> None:
    """Orchestrator should turn invalid Hermes config into VALIDATION_ERROR."""

    agent = Agent(
        name="Bad Config Agent",
        role_description="helper",
        hermes_config={"unknown_field": True},
    )
    db_session.add(agent)
    await db_session.commit()
    orchestrator = HermesRuntimeOrchestrator(db_session, AgentPool(runner_factory=FakeRunner))

    with pytest.raises(PlatformException) as error:
        await orchestrator.get_or_create_agent(agent.id)

    assert error.value.code == "VALIDATION_ERROR"


@pytest.mark.asyncio
async def test_event_bus_dispatches_events_in_publish_order() -> None:
    """EventBus should consume events in publish order."""

    scheduler = PipelineScheduler(
        [RecordingStage("stage", order=1, phase=StagePhase.PRE)]
    )
    bus = EventBus(scheduler)
    await bus.publish(make_event("evt_1"))
    await bus.publish(make_event("evt_2"))

    events = await bus.drain()

    assert [event.event_id for event in events] == ["evt_1", "evt_2"]
    assert [event.metadata["trace"] for event in events] == [["stage"], ["stage"]]


@pytest.mark.asyncio
async def test_pipeline_scheduler_runs_three_phases_in_order() -> None:
    """PipelineScheduler should run Pre -> Agent -> Post phases."""

    scheduler = PipelineScheduler(
        [
            RecordingStage("post", order=1, phase=StagePhase.POST),
            RecordingStage("agent", order=1, phase=StagePhase.AGENT),
            RecordingStage("pre", order=1, phase=StagePhase.PRE),
        ]
    )
    event = await scheduler.execute(make_event())

    assert event.metadata["trace"] == ["pre", "agent", "post"]


@pytest.mark.asyncio
async def test_pipeline_scheduler_stops_after_short_circuit() -> None:
    """PipelineScheduler should respect event.stop_propagation()."""

    scheduler = PipelineScheduler(
        [
            RecordingStage("pre_1", order=1, phase=StagePhase.PRE, stop=True),
            RecordingStage("pre_2", order=2, phase=StagePhase.PRE),
            RecordingStage("agent", order=1, phase=StagePhase.AGENT),
        ]
    )
    event = await scheduler.execute(make_event())

    assert event.metadata["trace"] == ["pre_1"]
    assert event.is_stopped() is True


@pytest.mark.asyncio
async def test_pipeline_scheduler_records_stage_timeouts() -> None:
    """PipelineScheduler should record timed-out stage names and continue."""

    scheduler = PipelineScheduler(
        [
            SlowStage(),
            RecordingStage("after_timeout", order=2, phase=StagePhase.PRE),
        ]
    )
    event = await scheduler.execute(make_event())

    assert event.metadata["timeouts"] == ["slow"]
    assert event.metadata["trace"] == ["after_timeout"]


def test_all_default_stage_files_import_and_keep_expected_order() -> None:
    """The nine default stages should be importable and ordered by stage number."""

    stages = [stage_cls() for stage_cls in DEFAULT_STAGES]

    assert [stage.name for stage in stages] == [
        "rate_limit",
        "input_filter",
        "intent_router",
        "rag_retrieval",
        "agent_execute",
        "output_filter",
        "citation_inject",
        "audit_log",
        "respond",
    ]


@pytest.mark.asyncio
async def test_default_pipeline_executes_end_to_end() -> None:
    """Default stages should produce audit payloads and response events."""

    writer_stage = AuditLogStage()
    scheduler = PipelineScheduler(
        [
            RateLimitStage(),
            InputFilterStage(),
            IntentRouterStage(),
            RAGRetrievalStage(),
            AgentExecuteStage(),
            OutputFilterStage(),
            CitationInjectStage(),
            writer_stage,
            RespondStage(),
        ]
    )

    event = await scheduler.execute(make_event())
    audit_payloads = await writer_stage.writer.drain()

    assert event.execution_result == "Agent agent_1 received: hello"
    assert event.response_events[-1]["type"] == "done"
    assert audit_payloads[0]["event_id"] == "evt_1"

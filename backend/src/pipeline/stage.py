"""Pipeline event and stage primitives."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum
from typing import Any


class StagePhase(IntEnum):
    """Execution phase used by the PipelineScheduler."""

    PRE = 1
    AGENT = 2
    POST = 3


@dataclass
class PipelineEvent:
    """Event context passed across pipeline stages."""

    event_id: str
    message: str
    conversation_id: str
    target_agent_id: str
    knowledge_base_ids: list[str] = field(default_factory=list)
    connection_id: str | None = None
    execution_result: str | None = None
    rag_results: list[dict[str, Any]] = field(default_factory=list)
    citations: list[dict[str, Any]] = field(default_factory=list)
    confidence: float | None = None
    response_events: list[dict[str, Any]] = field(default_factory=list)
    audit_payload: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    _stopped: bool = False

    def stop_propagation(self) -> None:
        """Stop execution of later stages in the current pipeline run."""

        self._stopped = True

    def is_stopped(self) -> bool:
        """Return whether the event has been short-circuited."""

        return self._stopped


class PipelineStage:
    """Base class for all Pipeline stages."""

    name = "pipeline_stage"
    order = 0
    phase = StagePhase.PRE
    timeout_seconds = 30.0

    async def process(self, event: PipelineEvent) -> None:
        """Process one pipeline event."""


StageType = type[PipelineStage]
STAGE_REGISTRY: dict[str, StageType] = {}


def register_stage(stage_cls: StageType) -> StageType:
    """Register a PipelineStage subclass by name."""

    STAGE_REGISTRY[stage_cls.name] = stage_cls
    return stage_cls

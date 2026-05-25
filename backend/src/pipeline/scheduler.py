"""3-phase Pipeline scheduler."""

from __future__ import annotations

import asyncio

from src.pipeline.stage import PipelineEvent, PipelineStage, StagePhase


class PipelineScheduler:
    """Execute pipeline stages in Pre -> Agent -> Post order."""

    def __init__(self, stages: list[PipelineStage] | None = None) -> None:
        self.stages = sorted(stages or [], key=lambda stage: (stage.phase, stage.order))

    async def execute(self, event: PipelineEvent) -> PipelineEvent:
        """Run configured stages for one event."""

        for phase in (StagePhase.PRE, StagePhase.AGENT, StagePhase.POST):
            for stage in self._stages_for_phase(phase):
                await self._run_stage(stage, event)
                if event.is_stopped():
                    return event
        return event

    def _stages_for_phase(self, phase: StagePhase) -> list[PipelineStage]:
        """Return all stages configured for one phase."""

        return [stage for stage in self.stages if stage.phase == phase]

    async def _run_stage(self, stage: PipelineStage, event: PipelineEvent) -> None:
        """Run one stage with its timeout."""

        try:
            await asyncio.wait_for(stage.process(event), timeout=stage.timeout_seconds)
        except TimeoutError:
            event.metadata.setdefault("timeouts", []).append(stage.name)

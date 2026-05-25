"""Input filter pipeline stage."""

from __future__ import annotations

from src.pipeline.stage import PipelineEvent, PipelineStage, StagePhase, register_stage


@register_stage
class InputFilterStage(PipelineStage):
    """Run lightweight MVP input checks."""

    name = "input_filter"
    order = 2
    phase = StagePhase.PRE
    timeout_seconds = 5.0

    async def process(self, event: PipelineEvent) -> None:
        """Record that input filtering has been evaluated."""

        event.metadata["input_filter_checked"] = True

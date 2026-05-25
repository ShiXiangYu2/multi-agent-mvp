"""Output filter pipeline stage."""

from __future__ import annotations

import re

from src.pipeline.stage import PipelineEvent, PipelineStage, StagePhase, register_stage


@register_stage
class OutputFilterStage(PipelineStage):
    """Apply lightweight sensitive-token masking to Agent output."""

    name = "output_filter"
    order = 6
    phase = StagePhase.POST
    timeout_seconds = 5.0

    async def process(self, event: PipelineEvent) -> None:
        """Mask API-key-like tokens in the execution result."""

        if event.execution_result:
            event.execution_result = re.sub(r"sk-[A-Za-z0-9_-]+", "sk-***", event.execution_result)
        event.metadata["output_filter_checked"] = True

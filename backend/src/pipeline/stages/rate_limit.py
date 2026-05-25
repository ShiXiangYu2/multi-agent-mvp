"""Rate limit pipeline stage."""

from __future__ import annotations

from src.pipeline.stage import PipelineEvent, PipelineStage, StagePhase, register_stage


@register_stage
class RateLimitStage(PipelineStage):
    """Mark rate limit checks as passed for the MVP pipeline foundation."""

    name = "rate_limit"
    order = 1
    phase = StagePhase.PRE
    timeout_seconds = 5.0

    async def process(self, event: PipelineEvent) -> None:
        """Record that rate limiting has been evaluated."""

        event.metadata["rate_limit_checked"] = True

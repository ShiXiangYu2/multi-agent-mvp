"""Intent router pipeline stage."""

from __future__ import annotations

from src.pipeline.stage import PipelineEvent, PipelineStage, StagePhase, register_stage


@register_stage
class IntentRouterStage(PipelineStage):
    """Keep the requested target Agent for MVP fixed routing."""

    name = "intent_router"
    order = 3
    phase = StagePhase.PRE
    timeout_seconds = 10.0

    async def process(self, event: PipelineEvent) -> None:
        """Record the selected target Agent."""

        event.metadata["routed_agent_id"] = event.target_agent_id

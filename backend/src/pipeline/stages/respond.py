"""Respond pipeline stage."""

from __future__ import annotations

from src.pipeline.stage import PipelineEvent, PipelineStage, StagePhase, register_stage


@register_stage
class RespondStage(PipelineStage):
    """Build response events for the transport layer."""

    name = "respond"
    order = 9
    phase = StagePhase.POST
    timeout_seconds = 30.0

    async def process(self, event: PipelineEvent) -> None:
        """Create token and done response events."""

        event.response_events = [
            {
                "id": f"{event.event_id}:token:1",
                "type": "token",
                "content": event.execution_result or "",
            },
            {
                "id": f"{event.event_id}:done",
                "type": "done",
                "content": "",
            },
        ]

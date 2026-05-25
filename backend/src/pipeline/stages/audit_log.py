"""Audit log pipeline stage."""

from __future__ import annotations

from src.pipeline.stage import PipelineEvent, PipelineStage, StagePhase, register_stage
from src.pipeline.stages.audit_batch_writer import AuditBatchWriter


@register_stage
class AuditLogStage(PipelineStage):
    """Queue pipeline audit payloads for asynchronous persistence."""

    name = "audit_log"
    order = 8
    phase = StagePhase.POST
    timeout_seconds = 5.0

    def __init__(self, writer: AuditBatchWriter | None = None) -> None:
        self.writer = writer or AuditBatchWriter()

    async def process(self, event: PipelineEvent) -> None:
        """Queue one audit payload."""

        payload = {
            "event_id": event.event_id,
            "agent_id": event.target_agent_id,
            "input": event.message,
            "output": event.execution_result,
            "confidence": event.confidence,
        }
        event.audit_payload = payload
        await self.writer.enqueue(payload)

"""Agent execution pipeline stage."""

from __future__ import annotations

from src.pipeline.stage import PipelineEvent, PipelineStage, StagePhase, register_stage
from src.services.orchestrator import HermesRuntimeOrchestrator


@register_stage
class AgentExecuteStage(PipelineStage):
    """Execute the target Agent or use a deterministic MVP response."""

    name = "agent_execute"
    order = 5
    phase = StagePhase.AGENT
    timeout_seconds = 60.0

    def __init__(self, orchestrator: HermesRuntimeOrchestrator | None = None) -> None:
        self.orchestrator = orchestrator

    async def process(self, event: PipelineEvent) -> None:
        """Populate the event with an execution result."""

        if self.orchestrator is None:
            event.execution_result = f"Agent {event.target_agent_id} received: {event.message}"
            event.confidence = 1.0
            return

        runner = await self.orchestrator.get_or_create_agent(
            event.target_agent_id,
            event.conversation_id,
            event.message,
        )
        tokens: list[str] = []
        async for runner_event in runner.run_to_completion():
            if runner_event.type == "token":
                tokens.append(runner_event.content)
        event.execution_result = runner.collect_output() or "".join(tokens)
        event.confidence = 1.0

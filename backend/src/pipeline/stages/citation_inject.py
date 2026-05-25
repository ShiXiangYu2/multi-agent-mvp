"""Citation injection pipeline stage."""

from __future__ import annotations

from src.pipeline.stage import PipelineEvent, PipelineStage, StagePhase, register_stage


@register_stage
class CitationInjectStage(PipelineStage):
    """Transform RAG results into citation metadata."""

    name = "citation_inject"
    order = 7
    phase = StagePhase.POST
    timeout_seconds = 5.0

    async def process(self, event: PipelineEvent) -> None:
        """Attach citations from RAG results when available."""

        event.citations = [
            {
                "source": result.get("source", "unknown"),
                "chunk": result.get("chunk", ""),
                "score": result.get("score", 0.0),
            }
            for result in event.rag_results
        ]

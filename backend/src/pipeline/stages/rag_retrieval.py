"""RAG retrieval pipeline stage."""

from __future__ import annotations

from src.pipeline.stage import PipelineEvent, PipelineStage, StagePhase, register_stage


@register_stage
class RAGRetrievalStage(PipelineStage):
    """Populate an empty retrieval result until the RAG engine lands."""

    name = "rag_retrieval"
    order = 4
    phase = StagePhase.PRE
    timeout_seconds = 30.0

    async def process(self, event: PipelineEvent) -> None:
        """Attach placeholder retrieval metadata."""

        event.rag_results = []
        event.metadata["rag_retrieval_checked"] = True

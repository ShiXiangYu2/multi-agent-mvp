"""Business-service knowledge assistant service."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai.business_service_prompts import build_business_assistant_policy_metadata
from src.ai.rag_engine import RAGEngine, tokenize_text
from src.api.errors import ErrorCode, PlatformException
from src.config import Settings, get_settings
from src.models import KnowledgeBase
from src.schemas.ai_assistant import (
    BusinessAssistantCitation,
    BusinessAssistantQueryRequest,
    BusinessAssistantQueryResponse,
)


@dataclass(frozen=True)
class AssistantHit:
    """One assistant retrieval hit with knowledge base context."""

    knowledge_base: KnowledgeBase
    document_id: str
    chunk_index: int
    source: str
    content: str
    score: float


class BusinessAssistantService:
    """Answer business-service questions from indexed knowledge bases."""

    def __init__(
        self,
        session: AsyncSession,
        settings: Settings | None = None,
        rag_engine: RAGEngine | None = None,
    ) -> None:
        self.session = session
        self.settings = settings or get_settings()
        self.rag_engine = rag_engine or RAGEngine(self.settings.data_dir / "chroma")

    async def query(
        self,
        payload: BusinessAssistantQueryRequest,
    ) -> BusinessAssistantQueryResponse:
        """Answer one business-service knowledge question with citations."""

        knowledge_bases = await self._resolve_knowledge_bases(payload.knowledge_base_ids)
        hits = self._search_knowledge_bases(
            question=payload.question,
            knowledge_bases=knowledge_bases,
            limit=payload.limit,
        )
        citations = self._build_citations(hits[: payload.limit])
        metadata = build_business_assistant_policy_metadata(
            service_type=payload.service_type,
            user_role=payload.user_role,
        )
        metadata.update(
            {
                "knowledge_base_ids": [item.id for item in knowledge_bases],
                "result_count": len(citations),
                "retrieval_mode": "rag_rrf_extract",
            }
        )
        return BusinessAssistantQueryResponse(
            answer=self._compose_answer(payload.question, citations),
            citations=citations,
            confidence=self._estimate_confidence(citations),
            needs_human_confirmation=True,
            safety_notes=self._safety_notes(),
            metadata=metadata,
        )

    async def _resolve_knowledge_bases(
        self,
        knowledge_base_ids: list[str],
    ) -> list[KnowledgeBase]:
        """Return target knowledge bases or raise a platform 404."""

        if knowledge_base_ids:
            result = await self.session.execute(
                select(KnowledgeBase).where(KnowledgeBase.id.in_(knowledge_base_ids))
            )
            knowledge_bases = list(result.scalars().all())
            found_ids = {item.id for item in knowledge_bases}
            missing_ids = [item_id for item_id in knowledge_base_ids if item_id not in found_ids]
            if missing_ids:
                raise PlatformException(
                    code=ErrorCode.KNOWLEDGE_NOT_FOUND,
                    message="Knowledge base not found",
                    status_code=404,
                    detail=",".join(missing_ids),
                )
            return sorted(
                knowledge_bases,
                key=lambda item: knowledge_base_ids.index(item.id),
            )

        result = await self.session.execute(
            select(KnowledgeBase).order_by(KnowledgeBase.created_at.desc())
        )
        return list(result.scalars().all())

    def _search_knowledge_bases(
        self,
        question: str,
        knowledge_bases: list[KnowledgeBase],
        limit: int,
    ) -> list[AssistantHit]:
        """Search target knowledge bases and filter unrelated chunks."""

        hits: list[AssistantHit] = []
        for knowledge_base in knowledge_bases:
            results = self.rag_engine.search(knowledge_base.id, question, limit=limit)
            for result in results:
                if not self._has_query_overlap(question, result.content):
                    continue
                hits.append(
                    AssistantHit(
                        knowledge_base=knowledge_base,
                        document_id=result.document_id,
                        chunk_index=result.chunk_index,
                        source=result.source,
                        content=result.content,
                        score=result.score,
                    )
                )
        return sorted(hits, key=lambda item: item.score, reverse=True)

    def _build_citations(self, hits: list[AssistantHit]) -> list[BusinessAssistantCitation]:
        """Build public citation payloads from retrieval hits."""

        citations: list[BusinessAssistantCitation] = []
        for index, hit in enumerate(hits, start=1):
            citations.append(
                BusinessAssistantCitation(
                    index=index,
                    knowledge_base_id=hit.knowledge_base.id,
                    knowledge_base_name=hit.knowledge_base.name,
                    document_id=hit.document_id,
                    chunk_index=hit.chunk_index,
                    source=hit.source,
                    content_excerpt=self._excerpt(hit.content),
                    score=hit.score,
                )
            )
        return citations

    def _compose_answer(
        self,
        question: str,
        citations: list[BusinessAssistantCitation],
    ) -> str:
        """Compose a citation-backed assistant answer."""

        if not citations:
            return (
                "没有足够的已索引知识可以回答该问题。请补充 SOP、材料要求或报价口径后"
                "重新查询，或转人工确认。"
            )

        lines = ["基于已索引知识库，检索到以下参考信息："]
        for citation in citations:
            source_marker = f"[来源: {citation.source} 第{citation.chunk_index + 1}段]"
            lines.append(
                f"{citation.index}. {citation.content_excerpt} [{citation.index}] {source_marker}"
            )
        lines.append("以上为 AI 辅助检索结果，税务、法律、付款和对外承诺事项需人工确认。")
        return "\n".join(lines)

    def _estimate_confidence(self, citations: list[BusinessAssistantCitation]) -> float:
        """Estimate response confidence from citation count."""

        if not citations:
            return 0.25
        return min(0.88, 0.62 + len(citations) * 0.06)

    def _has_query_overlap(self, question: str, content: str) -> bool:
        """Return whether a retrieved chunk shares meaningful query tokens."""

        question_tokens = set(tokenize_text(question)) - self._stopwords()
        content_tokens = set(tokenize_text(content)) - self._stopwords()
        return bool(question_tokens & content_tokens)

    def _excerpt(self, content: str, limit: int = 180) -> str:
        """Return a compact single-line content excerpt."""

        compact = " ".join(content.split())
        if len(compact) <= limit:
            return compact
        return f"{compact[:limit]}..."

    def _safety_notes(self) -> list[str]:
        """Return standard safety notes for assistant responses."""

        return [
            "AI response is based only on indexed knowledge sources.",
            "Tax conclusions, legal opinions, payments, refunds, and external commitments require human confirmation.",
            "Approval result and processing time promises are not allowed in MVP.",
        ]

    def _stopwords(self) -> set[str]:
        """Return lightweight stopwords used by retrieval relevance filtering."""

        return {
            "的",
            "了",
            "和",
            "与",
            "及",
            "需",
            "要",
            "哪",
            "些",
            "吗",
            "么",
            "是",
            "在",
            "有",
            "可",
            "以",
            "the",
            "a",
            "an",
            "and",
            "or",
            "to",
            "for",
            "of",
            "in",
            "what",
            "how",
        }

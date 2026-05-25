"""Business-service AI assistant schemas."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class BusinessAssistantQueryRequest(BaseModel):
    """Request payload for the business-service knowledge assistant."""

    question: str = Field(min_length=1, max_length=2000)
    knowledge_base_ids: list[str] = Field(default_factory=list)
    service_type: str | None = Field(default=None, max_length=64)
    user_role: str = Field(default="internal", min_length=1, max_length=80)
    limit: int = Field(default=5, ge=1, le=10)


class BusinessAssistantCitation(BaseModel):
    """Source citation returned by the business-service knowledge assistant."""

    index: int
    knowledge_base_id: str
    knowledge_base_name: str
    document_id: str
    chunk_index: int
    source: str
    content_excerpt: str
    score: float


class BusinessAssistantQueryResponse(BaseModel):
    """Response payload for the business-service knowledge assistant."""

    answer: str
    citations: list[BusinessAssistantCitation]
    confidence: float = Field(ge=0, le=1)
    needs_human_confirmation: bool
    safety_notes: list[str]
    metadata: dict[str, Any]

"""Knowledge base and document schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class KnowledgeBaseBase(BaseModel):
    """Shared fields for knowledge base payloads."""

    name: str = Field(min_length=1, max_length=120)
    description: str | None = None
    status: str = Field(default="draft", min_length=1, max_length=32)
    retrieval_config: dict[str, Any] = Field(default_factory=dict)


class KnowledgeBaseCreate(KnowledgeBaseBase):
    """Payload used to create a knowledge base."""


class KnowledgeBaseUpdate(BaseModel):
    """Payload used to update a knowledge base."""

    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = None
    status: str | None = Field(default=None, min_length=1, max_length=32)
    retrieval_config: dict[str, Any] | None = None


class KnowledgeBaseRead(KnowledgeBaseBase):
    """Knowledge base response payload."""

    id: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentRead(BaseModel):
    """Document response payload."""

    id: str
    knowledge_base_id: str
    filename: str
    content_type: str
    file_size_bytes: int
    file_path: str
    chunk_count: int
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentUploadRequest(BaseModel):
    """JSON document upload payload."""

    filename: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)
    content_type: str = Field(default="text/plain", min_length=1, max_length=120)


class KnowledgeQueryRequest(BaseModel):
    """Knowledge base retrieval query payload."""

    query: str = Field(min_length=1)
    limit: int = Field(default=5, ge=1, le=20)


class KnowledgeQueryResult(BaseModel):
    """Single knowledge base retrieval result."""

    document_id: str
    chunk_index: int
    source: str
    content: str
    score: float


class KnowledgeQueryResponse(BaseModel):
    """Knowledge base retrieval response."""

    results: list[KnowledgeQueryResult]

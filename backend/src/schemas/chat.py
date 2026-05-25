"""Chat and SSE payload schemas."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    """Single chat message exchanged with an Agent."""

    role: Literal["user", "assistant", "system", "tool"]
    content: str = Field(min_length=1)
    metadata: dict[str, Any] = Field(default_factory=dict)


class ChatRequest(BaseModel):
    """Request payload for Agent chat execution."""

    message: str = Field(min_length=1)
    conversation_id: str | None = None
    knowledge_base_ids: list[str] = Field(default_factory=list)
    last_event_id: str | None = None
    conversation_history: list[ChatMessage] = Field(default_factory=list)
    stream: bool = True


class SourceCitation(BaseModel):
    """Source citation payload emitted during streaming chat."""

    source: str
    chunk: str
    score: float = Field(ge=0.0, le=1.0)


class ChatStreamEvent(BaseModel):
    """Normalized SSE event payload for streaming chat."""

    id: str
    type: Literal["token", "tool_start", "tool_end", "error", "done", "source_citation"]
    content: str
    metadata: dict[str, Any] = Field(default_factory=dict)

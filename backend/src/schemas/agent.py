"""Agent request and response schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class AgentBase(BaseModel):
    """Shared fields for Agent payloads."""

    name: str = Field(min_length=1, max_length=120)
    role_description: str = Field(min_length=1)
    system_prompt: str | None = None
    runner_type: Literal["hermes", "dify", "coze"] = "hermes"
    status: Literal["created", "idle", "active", "error"] = "created"
    model_profile_id: str | None = None
    toolset_profile_id: str | None = None
    knowledge_base_ids: list[str] = Field(default_factory=list)
    hermes_config: dict[str, Any] | None = None


class AgentCreate(AgentBase):
    """Payload used to create an Agent."""


class AgentUpdate(BaseModel):
    """Payload used to update an Agent."""

    name: str | None = Field(default=None, min_length=1, max_length=120)
    role_description: str | None = Field(default=None, min_length=1)
    system_prompt: str | None = None
    runner_type: Literal["hermes", "dify", "coze"] | None = None
    status: Literal["created", "idle", "active", "error"] | None = None
    model_profile_id: str | None = None
    toolset_profile_id: str | None = None
    knowledge_base_ids: list[str] | None = None
    hermes_config: dict[str, Any] | None = None


class AgentRead(AgentBase):
    """Agent response payload."""

    id: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

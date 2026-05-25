"""ToolsetProfile request and response schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ToolsetProfileBase(BaseModel):
    """Shared fields for toolset configuration."""

    name: str = Field(min_length=1, max_length=120)
    enabled_toolsets: list[str] = Field(default_factory=list)
    disabled_toolsets: list[str] = Field(default_factory=list)
    guardrails_config: dict[str, Any] = Field(default_factory=dict)


class ToolsetProfileCreate(ToolsetProfileBase):
    """Payload used to create a toolset profile."""


class ToolsetProfileUpdate(BaseModel):
    """Payload used to update a toolset profile."""

    name: str | None = Field(default=None, min_length=1, max_length=120)
    enabled_toolsets: list[str] | None = None
    disabled_toolsets: list[str] | None = None
    guardrails_config: dict[str, Any] | None = None


class ToolsetProfileRead(ToolsetProfileBase):
    """Toolset profile response payload."""

    id: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

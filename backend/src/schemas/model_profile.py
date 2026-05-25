"""ModelProfile request and response schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ModelProfileBase(BaseModel):
    """Shared fields for model configuration."""

    name: str = Field(min_length=1, max_length=120)
    provider: Literal["ollama", "openai", "anthropic"]
    model: str = Field(min_length=1, max_length=120)
    base_url: str | None = Field(default=None, max_length=512)
    parameters: dict[str, Any] = Field(default_factory=dict)
    is_default: bool = False


class ModelProfileCreate(ModelProfileBase):
    """Payload used to create a model profile."""

    api_key: str | None = Field(default=None, min_length=1)


class ModelProfileUpdate(BaseModel):
    """Payload used to update a model profile."""

    name: str | None = Field(default=None, min_length=1, max_length=120)
    provider: Literal["ollama", "openai", "anthropic"] | None = None
    model: str | None = Field(default=None, min_length=1, max_length=120)
    base_url: str | None = Field(default=None, max_length=512)
    api_key: str | None = Field(default=None, min_length=1)
    parameters: dict[str, Any] | None = None
    is_default: bool | None = None


class ModelProfileRead(ModelProfileBase):
    """Model profile response payload without raw API key disclosure."""

    id: str
    api_key_configured: bool = False
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ModelProfileTestResponse(BaseModel):
    """Result returned by the model profile connection test endpoint."""

    status: Literal["ok", "error"]
    message: str

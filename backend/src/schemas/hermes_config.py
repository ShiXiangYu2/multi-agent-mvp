"""Hermes runtime configuration schemas."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, ValidationError


class HermesConfig(BaseModel):
    """Validated L3 Hermes runtime configuration."""

    max_iterations: int = Field(default=25, ge=1, le=100)
    tool_delay: float = Field(default=0.5, ge=0.0, le=10.0)
    context_engine: str | None = None
    max_tokens: int | None = Field(default=None, ge=1, le=128000)
    temperature: float | None = Field(default=None, ge=0.0, le=2.0)
    top_p: float | None = Field(default=None, ge=0.0, le=1.0)

    model_config = ConfigDict(extra="forbid")


class ConfigValidationIssue(BaseModel):
    """Single config validation issue returned to the client."""

    field: str
    message: str


class ConfigValidationResponse(BaseModel):
    """Result of validating an Agent Hermes config."""

    valid: bool
    errors: list[ConfigValidationIssue] = Field(default_factory=list)
    warnings: list[ConfigValidationIssue] = Field(default_factory=list)
    config: HermesConfig | None = None


def validation_error_to_issues(error: ValidationError) -> list[ConfigValidationIssue]:
    """Convert Pydantic validation errors into API response issues."""

    issues: list[ConfigValidationIssue] = []
    for item in error.errors():
        location = ".".join(str(part) for part in item["loc"])
        issues.append(ConfigValidationIssue(field=location, message=str(item["msg"])))
    return issues


def validate_hermes_config(config: dict[str, Any] | None) -> ConfigValidationResponse:
    """Validate a raw Hermes config dictionary."""

    try:
        validated = HermesConfig.model_validate(config or {})
    except ValidationError as error:
        return ConfigValidationResponse(
            valid=False,
            errors=validation_error_to_issues(error),
        )
    return ConfigValidationResponse(valid=True, config=validated)

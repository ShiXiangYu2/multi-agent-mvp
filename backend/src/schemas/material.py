"""Material requirement and submission schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

MaterialRequirementSource = Literal["template", "ai_generated", "manual"]
MaterialSubmissionStatus = Literal[
    "missing",
    "uploaded",
    "ai_reviewed",
    "human_approved",
    "needs_resubmission",
]
AIReviewStatus = Literal[
    "pending",
    "passed",
    "missing",
    "expired",
    "format_abnormal",
    "needs_human_judgement",
    "low_confidence",
]
HumanReviewStatus = Literal[
    "pending",
    "approved",
    "rejected",
    "needs_resubmission",
    "waived",
]


class MaterialRequirementBase(BaseModel):
    """Shared fields for material requirement payloads."""

    key: str = Field(min_length=1, max_length=120)
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None
    material_type: str = Field(default="document", max_length=64)
    is_required: bool = True
    sort_order: int = Field(default=0, ge=0)
    accepted_file_types: list[str] = Field(default_factory=list)
    validation_rules: dict[str, Any] = Field(default_factory=dict)
    example_files: list[str] = Field(default_factory=list)
    source: MaterialRequirementSource = "manual"


class MaterialRequirementCreate(MaterialRequirementBase):
    """Payload used to manually create a material requirement."""


class MaterialRequirementUpdate(BaseModel):
    """Payload used to update a material requirement."""

    key: str | None = Field(default=None, min_length=1, max_length=120)
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    material_type: str | None = Field(default=None, max_length=64)
    is_required: bool | None = None
    sort_order: int | None = Field(default=None, ge=0)
    accepted_file_types: list[str] | None = None
    validation_rules: dict[str, Any] | None = None
    example_files: list[str] | None = None
    source: MaterialRequirementSource | None = None


class MaterialRequirementRead(MaterialRequirementBase):
    """Material requirement response payload."""

    id: str
    service_catalog_id: str
    service_order_id: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MaterialSubmissionBase(BaseModel):
    """Shared fields for material submission payloads."""

    material_requirement_id: str = Field(min_length=1, max_length=36)
    submitted_by: str | None = Field(default=None, max_length=64)
    filename: str = Field(min_length=1, max_length=255)
    content_type: str = Field(min_length=1, max_length=120)
    file_size_bytes: int = Field(default=0, ge=0)
    file_path: str = Field(min_length=1, max_length=1024)
    checksum: str | None = Field(default=None, max_length=128)
    status: MaterialSubmissionStatus = "uploaded"
    submitted_at: datetime | None = None
    expires_at: datetime | None = None
    submission_metadata: dict[str, Any] = Field(default_factory=dict)


class MaterialSubmissionCreate(MaterialSubmissionBase):
    """Payload used to create uploaded material metadata."""


class MaterialSubmissionUpdate(BaseModel):
    """Payload used to update uploaded material metadata."""

    submitted_by: str | None = Field(default=None, max_length=64)
    filename: str | None = Field(default=None, min_length=1, max_length=255)
    content_type: str | None = Field(default=None, min_length=1, max_length=120)
    file_size_bytes: int | None = Field(default=None, ge=0)
    file_path: str | None = Field(default=None, min_length=1, max_length=1024)
    checksum: str | None = Field(default=None, max_length=128)
    status: MaterialSubmissionStatus | None = None
    submitted_at: datetime | None = None
    expires_at: datetime | None = None
    submission_metadata: dict[str, Any] | None = None


class MaterialSubmissionRead(MaterialSubmissionBase):
    """Material submission response payload."""

    id: str
    service_order_id: str
    submitted_at: datetime
    created_at: datetime
    updated_at: datetime
    material_requirement: MaterialRequirementRead

    model_config = ConfigDict(from_attributes=True)


class ChecklistReviewRead(BaseModel):
    """AI material pre-review response payload."""

    id: str
    service_order_id: str
    material_requirement_id: str
    material_submission_id: str | None
    ai_review_status: AIReviewStatus
    ai_confidence: float | None
    ai_findings: list[dict[str, Any]]
    ai_suggestion: str | None
    human_review_status: HumanReviewStatus
    human_reviewer_id: str | None
    human_review_notes: str | None
    reviewed_at: datetime | None
    review_metadata: dict[str, Any]
    created_at: datetime
    updated_at: datetime
    material_requirement: MaterialRequirementRead
    material_submission: MaterialSubmissionRead | None

    model_config = ConfigDict(from_attributes=True)

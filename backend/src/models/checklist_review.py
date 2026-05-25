"""Checklist review ORM model."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, Float, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base
from src.models.types import generate_uuid

AI_REVIEW_STATUS_PENDING = "pending"
AI_REVIEW_STATUS_PASSED = "passed"
AI_REVIEW_STATUS_MISSING = "missing"
AI_REVIEW_STATUS_EXPIRED = "expired"
AI_REVIEW_STATUS_FORMAT_ABNORMAL = "format_abnormal"
AI_REVIEW_STATUS_NEEDS_HUMAN_JUDGEMENT = "needs_human_judgement"
AI_REVIEW_STATUS_LOW_CONFIDENCE = "low_confidence"

SUPPORTED_AI_REVIEW_STATUSES: tuple[str, ...] = (
    AI_REVIEW_STATUS_PENDING,
    AI_REVIEW_STATUS_PASSED,
    AI_REVIEW_STATUS_MISSING,
    AI_REVIEW_STATUS_EXPIRED,
    AI_REVIEW_STATUS_FORMAT_ABNORMAL,
    AI_REVIEW_STATUS_NEEDS_HUMAN_JUDGEMENT,
    AI_REVIEW_STATUS_LOW_CONFIDENCE,
)

HUMAN_REVIEW_STATUS_PENDING = "pending"
HUMAN_REVIEW_STATUS_APPROVED = "approved"
HUMAN_REVIEW_STATUS_REJECTED = "rejected"
HUMAN_REVIEW_STATUS_NEEDS_RESUBMISSION = "needs_resubmission"
HUMAN_REVIEW_STATUS_WAIVED = "waived"

SUPPORTED_HUMAN_REVIEW_STATUSES: tuple[str, ...] = (
    HUMAN_REVIEW_STATUS_PENDING,
    HUMAN_REVIEW_STATUS_APPROVED,
    HUMAN_REVIEW_STATUS_REJECTED,
    HUMAN_REVIEW_STATUS_NEEDS_RESUBMISSION,
    HUMAN_REVIEW_STATUS_WAIVED,
)


class ChecklistReview(Base):
    """AI material pre-review and independent human review state."""

    __tablename__ = "checklist_reviews"
    __table_args__ = (
        CheckConstraint(
            "ai_review_status in ("
            "'pending', "
            "'passed', "
            "'missing', "
            "'expired', "
            "'format_abnormal', "
            "'needs_human_judgement', "
            "'low_confidence'"
            ")",
            name="ck_checklist_review_supported_ai_status",
        ),
        CheckConstraint(
            "human_review_status in ("
            "'pending', "
            "'approved', "
            "'rejected', "
            "'needs_resubmission', "
            "'waived'"
            ")",
            name="ck_checklist_review_supported_human_status",
        ),
        CheckConstraint(
            "ai_confidence IS NULL OR (ai_confidence >= 0 AND ai_confidence <= 1)",
            name="ck_checklist_review_ai_confidence_range",
        ),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    service_order_id: Mapped[str] = mapped_column(
        ForeignKey("service_orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    material_requirement_id: Mapped[str] = mapped_column(
        ForeignKey("material_requirements.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    material_submission_id: Mapped[str | None] = mapped_column(
        ForeignKey("material_submissions.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    ai_review_status: Mapped[str] = mapped_column(
        String(40),
        default=AI_REVIEW_STATUS_PENDING,
        nullable=False,
        index=True,
    )
    ai_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    ai_findings: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    ai_suggestion: Mapped[str | None] = mapped_column(Text, nullable=True)
    human_review_status: Mapped[str] = mapped_column(
        String(40),
        default=HUMAN_REVIEW_STATUS_PENDING,
        nullable=False,
        index=True,
    )
    human_reviewer_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    human_review_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    review_metadata: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    service_order: Mapped["ServiceOrder"] = relationship(back_populates="checklist_reviews")
    material_requirement: Mapped["MaterialRequirement"] = relationship(back_populates="reviews")
    material_submission: Mapped["MaterialSubmission | None"] = relationship(
        back_populates="reviews"
    )

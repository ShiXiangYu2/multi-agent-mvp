"""Material submission ORM model."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base
from src.models.types import generate_uuid

MATERIAL_SUBMISSION_STATUS_MISSING = "missing"
MATERIAL_SUBMISSION_STATUS_UPLOADED = "uploaded"
MATERIAL_SUBMISSION_STATUS_AI_REVIEWED = "ai_reviewed"
MATERIAL_SUBMISSION_STATUS_HUMAN_APPROVED = "human_approved"
MATERIAL_SUBMISSION_STATUS_NEEDS_RESUBMISSION = "needs_resubmission"

SUPPORTED_MATERIAL_SUBMISSION_STATUSES: tuple[str, ...] = (
    MATERIAL_SUBMISSION_STATUS_MISSING,
    MATERIAL_SUBMISSION_STATUS_UPLOADED,
    MATERIAL_SUBMISSION_STATUS_AI_REVIEWED,
    MATERIAL_SUBMISSION_STATUS_HUMAN_APPROVED,
    MATERIAL_SUBMISSION_STATUS_NEEDS_RESUBMISSION,
)


class MaterialSubmission(Base):
    """Customer or employee submitted material metadata for a service order."""

    __tablename__ = "material_submissions"
    __table_args__ = (
        CheckConstraint(
            "status in ("
            "'missing', "
            "'uploaded', "
            "'ai_reviewed', "
            "'human_approved', "
            "'needs_resubmission'"
            ")",
            name="ck_material_submission_supported_status",
        ),
        CheckConstraint("file_size_bytes >= 0", name="ck_material_submission_file_size"),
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
    submitted_by: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(120), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    file_path: Mapped[str] = mapped_column(String(1024), nullable=False)
    checksum: Mapped[str | None] = mapped_column(String(128), nullable=True)
    status: Mapped[str] = mapped_column(
        String(40),
        default=MATERIAL_SUBMISSION_STATUS_UPLOADED,
        nullable=False,
        index=True,
    )
    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    submission_metadata: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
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

    service_order: Mapped["ServiceOrder"] = relationship(back_populates="material_submissions")
    material_requirement: Mapped["MaterialRequirement"] = relationship(back_populates="submissions")
    reviews: Mapped[list["ChecklistReview"]] = relationship(
        back_populates="material_submission",
        cascade="all, delete-orphan",
    )

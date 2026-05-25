"""Material requirement ORM model."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base
from src.models.types import generate_uuid

MATERIAL_REQUIREMENT_SOURCE_TEMPLATE = "template"
MATERIAL_REQUIREMENT_SOURCE_AI_GENERATED = "ai_generated"
MATERIAL_REQUIREMENT_SOURCE_MANUAL = "manual"

SUPPORTED_MATERIAL_REQUIREMENT_SOURCES: tuple[str, ...] = (
    MATERIAL_REQUIREMENT_SOURCE_TEMPLATE,
    MATERIAL_REQUIREMENT_SOURCE_AI_GENERATED,
    MATERIAL_REQUIREMENT_SOURCE_MANUAL,
)


class MaterialRequirement(Base):
    """Required material item for a service catalog or specific service order."""

    __tablename__ = "material_requirements"
    __table_args__ = (
        CheckConstraint("sort_order >= 0", name="ck_material_requirement_sort_order"),
        CheckConstraint(
            "source in ('template', 'ai_generated', 'manual')",
            name="ck_material_requirement_supported_source",
        ),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    service_catalog_id: Mapped[str] = mapped_column(
        ForeignKey("service_catalogs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    service_order_id: Mapped[str | None] = mapped_column(
        ForeignKey("service_orders.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    key: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    material_type: Mapped[str] = mapped_column(String(64), default="document", nullable=False)
    is_required: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    accepted_file_types: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    validation_rules: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    example_files: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    source: Mapped[str] = mapped_column(
        String(32),
        default=MATERIAL_REQUIREMENT_SOURCE_TEMPLATE,
        nullable=False,
    )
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

    service_catalog: Mapped["ServiceCatalog"] = relationship(
        back_populates="material_requirements"
    )
    service_order: Mapped["ServiceOrder | None"] = relationship(
        back_populates="material_requirements"
    )
    submissions: Mapped[list["MaterialSubmission"]] = relationship(
        back_populates="material_requirement",
        cascade="all, delete-orphan",
    )
    reviews: Mapped[list["ChecklistReview"]] = relationship(
        back_populates="material_requirement",
        cascade="all, delete-orphan",
    )
    reminders: Mapped[list["Reminder"]] = relationship(back_populates="material_requirement")

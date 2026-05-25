"""Reminder ORM model."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base
from src.models.types import generate_uuid

REMINDER_TYPE_DUE_DATE = "due_date"
REMINDER_TYPE_RENEWAL = "renewal"
REMINDER_TYPE_MISSING_MATERIAL = "missing_material"

SUPPORTED_REMINDER_TYPES: tuple[str, ...] = (
    REMINDER_TYPE_DUE_DATE,
    REMINDER_TYPE_RENEWAL,
    REMINDER_TYPE_MISSING_MATERIAL,
)

REMINDER_STATUS_PENDING = "pending"
REMINDER_STATUS_SENT = "sent"
REMINDER_STATUS_COMPLETED = "completed"
REMINDER_STATUS_DISMISSED = "dismissed"
REMINDER_STATUS_CANCELLED = "cancelled"

SUPPORTED_REMINDER_STATUSES: tuple[str, ...] = (
    REMINDER_STATUS_PENDING,
    REMINDER_STATUS_SENT,
    REMINDER_STATUS_COMPLETED,
    REMINDER_STATUS_DISMISSED,
    REMINDER_STATUS_CANCELLED,
)


class Reminder(Base):
    """Operational reminder for delivery due dates, renewals, or missing materials."""

    __tablename__ = "reminders"
    __table_args__ = (
        CheckConstraint(
            "reminder_type in ('due_date', 'renewal', 'missing_material')",
            name="ck_reminder_supported_type",
        ),
        CheckConstraint(
            "status in ('pending', 'sent', 'completed', 'dismissed', 'cancelled')",
            name="ck_reminder_supported_status",
        ),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    customer_company_id: Mapped[str] = mapped_column(
        ForeignKey("customer_companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    service_order_id: Mapped[str | None] = mapped_column(
        ForeignKey("service_orders.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    material_requirement_id: Mapped[str | None] = mapped_column(
        ForeignKey("material_requirements.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    reminder_type: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    status: Mapped[str] = mapped_column(
        String(32),
        default=REMINDER_STATUS_PENDING,
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_draft_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    owner_user_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    dismissed_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    reminder_metadata: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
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

    customer_company: Mapped["CustomerCompany"] = relationship(back_populates="reminders")
    service_order: Mapped["ServiceOrder | None"] = relationship(back_populates="reminders")
    material_requirement: Mapped["MaterialRequirement | None"] = relationship(
        back_populates="reminders"
    )

"""Communication log ORM model."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base
from src.models.types import generate_uuid

COMMUNICATION_DIRECTION_INBOUND = "inbound"
COMMUNICATION_DIRECTION_OUTBOUND = "outbound"
COMMUNICATION_DIRECTION_INTERNAL = "internal"

SUPPORTED_COMMUNICATION_DIRECTIONS: tuple[str, ...] = (
    COMMUNICATION_DIRECTION_INBOUND,
    COMMUNICATION_DIRECTION_OUTBOUND,
    COMMUNICATION_DIRECTION_INTERNAL,
)


class CommunicationLog(Base):
    """Customer communication record for service delivery."""

    __tablename__ = "communication_logs"
    __table_args__ = (
        CheckConstraint(
            "direction in ('inbound', 'outbound', 'internal')",
            name="ck_communication_log_supported_direction",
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
    contact_id: Mapped[str | None] = mapped_column(
        ForeignKey("contacts.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    channel: Mapped[str] = mapped_column(String(64), default="manual", nullable=False)
    direction: Mapped[str] = mapped_column(
        String(32),
        default=COMMUNICATION_DIRECTION_OUTBOUND,
        nullable=False,
        index=True,
    )
    subject: Mapped[str | None] = mapped_column(String(200), nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_draft_content: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_generated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    human_confirmed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    follow_up_action: Mapped[str | None] = mapped_column(String(200), nullable=True)
    external_message_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    actor_user_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )
    communication_metadata: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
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

    customer_company: Mapped["CustomerCompany"] = relationship(
        back_populates="communication_logs"
    )
    service_order: Mapped["ServiceOrder | None"] = relationship(
        back_populates="communication_logs"
    )
    contact: Mapped["Contact | None"] = relationship(back_populates="communication_logs")

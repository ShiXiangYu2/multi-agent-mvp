"""Service task ORM model."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base
from src.models.types import generate_uuid

SERVICE_TASK_STATUS_PENDING = "pending"
SERVICE_TASK_STATUS_IN_PROGRESS = "in_progress"
SERVICE_TASK_STATUS_BLOCKED = "blocked"
SERVICE_TASK_STATUS_COMPLETED = "completed"
SERVICE_TASK_STATUS_SKIPPED = "skipped"

SUPPORTED_SERVICE_TASK_STATUSES: tuple[str, ...] = (
    SERVICE_TASK_STATUS_PENDING,
    SERVICE_TASK_STATUS_IN_PROGRESS,
    SERVICE_TASK_STATUS_BLOCKED,
    SERVICE_TASK_STATUS_COMPLETED,
    SERVICE_TASK_STATUS_SKIPPED,
)


class ServiceTask(Base):
    """Workflow task node inside a service order."""

    __tablename__ = "service_tasks"
    __table_args__ = (
        CheckConstraint(
            "status in ('pending', 'in_progress', 'blocked', 'completed', 'skipped')",
            name="ck_service_task_supported_status",
        ),
        CheckConstraint("sequence >= 0", name="ck_service_task_sequence_non_negative"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    service_order_id: Mapped[str] = mapped_column(
        ForeignKey("service_orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    key: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    sequence: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[str] = mapped_column(
        String(32),
        default=SERVICE_TASK_STATUS_PENDING,
        nullable=False,
        index=True,
    )
    owner_role: Mapped[str | None] = mapped_column(String(80), nullable=True)
    assignee_user_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    dependency_keys: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    task_metadata: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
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

    service_order: Mapped["ServiceOrder"] = relationship(back_populates="tasks")

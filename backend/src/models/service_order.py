"""Service order ORM model."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base
from src.models.types import generate_uuid

SERVICE_ORDER_STATUS_DRAFT = "draft"
SERVICE_ORDER_STATUS_PENDING_ACCEPTANCE = "pending_acceptance"
SERVICE_ORDER_STATUS_IN_PROGRESS = "in_progress"
SERVICE_ORDER_STATUS_WAITING_CUSTOMER_MATERIALS = "waiting_customer_materials"
SERVICE_ORDER_STATUS_WAITING_HUMAN_REVIEW = "waiting_human_review"
SERVICE_ORDER_STATUS_COMPLETED = "completed"
SERVICE_ORDER_STATUS_CANCELLED = "cancelled"

SUPPORTED_SERVICE_ORDER_STATUSES: tuple[str, ...] = (
    SERVICE_ORDER_STATUS_DRAFT,
    SERVICE_ORDER_STATUS_PENDING_ACCEPTANCE,
    SERVICE_ORDER_STATUS_IN_PROGRESS,
    SERVICE_ORDER_STATUS_WAITING_CUSTOMER_MATERIALS,
    SERVICE_ORDER_STATUS_WAITING_HUMAN_REVIEW,
    SERVICE_ORDER_STATUS_COMPLETED,
    SERVICE_ORDER_STATUS_CANCELLED,
)


class ServiceOrder(Base):
    """Service delivery order for a customer company."""

    __tablename__ = "service_orders"
    __table_args__ = (
        CheckConstraint(
            "status in ("
            "'draft', "
            "'pending_acceptance', "
            "'in_progress', "
            "'waiting_customer_materials', "
            "'waiting_human_review', "
            "'completed', "
            "'cancelled'"
            ")",
            name="ck_service_order_supported_status",
        ),
        CheckConstraint("quoted_price_cents >= 0", name="ck_service_order_price_non_negative"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    tenant_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    partner_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    customer_company_id: Mapped[str] = mapped_column(
        ForeignKey("customer_companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    service_catalog_id: Mapped[str] = mapped_column(
        ForeignKey("service_catalogs.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    service_package_id: Mapped[str | None] = mapped_column(
        ForeignKey("service_packages.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    order_no: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[str] = mapped_column(
        String(40),
        default=SERVICE_ORDER_STATUS_PENDING_ACCEPTANCE,
        nullable=False,
        index=True,
    )
    priority: Mapped[str] = mapped_column(String(16), default="normal", nullable=False)
    owner_user_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    quoted_price_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    material_snapshot: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    service_context: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    progress_metadata: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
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

    customer_company: Mapped["CustomerCompany"] = relationship(back_populates="service_orders")
    service_catalog: Mapped["ServiceCatalog"] = relationship(back_populates="service_orders")
    service_package: Mapped["ServicePackage | None"] = relationship(back_populates="service_orders")
    tasks: Mapped[list["ServiceTask"]] = relationship(
        back_populates="service_order",
        cascade="all, delete-orphan",
        order_by="ServiceTask.sequence",
    )
    material_requirements: Mapped[list["MaterialRequirement"]] = relationship(
        back_populates="service_order",
        cascade="all, delete-orphan",
        order_by="MaterialRequirement.sort_order",
    )
    material_submissions: Mapped[list["MaterialSubmission"]] = relationship(
        back_populates="service_order",
        cascade="all, delete-orphan",
    )
    checklist_reviews: Mapped[list["ChecklistReview"]] = relationship(
        back_populates="service_order",
        cascade="all, delete-orphan",
    )
    communication_logs: Mapped[list["CommunicationLog"]] = relationship(
        back_populates="service_order",
        cascade="all, delete-orphan",
    )
    financial_reports: Mapped[list["FinancialReport"]] = relationship(
        back_populates="service_order",
        cascade="all, delete-orphan",
    )
    reminders: Mapped[list["Reminder"]] = relationship(
        back_populates="service_order",
        cascade="all, delete-orphan",
    )

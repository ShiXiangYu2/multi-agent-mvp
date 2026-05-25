"""Financial and delivery report ORM model."""

from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base
from src.models.types import generate_uuid

REPORT_TYPE_MONTHLY_FINANCIAL = "monthly_financial"
REPORT_TYPE_SERVICE_DELIVERY = "service_delivery"

SUPPORTED_FINANCIAL_REPORT_TYPES: tuple[str, ...] = (
    REPORT_TYPE_MONTHLY_FINANCIAL,
    REPORT_TYPE_SERVICE_DELIVERY,
)

REPORT_STATUS_DRAFT = "draft"
REPORT_STATUS_PENDING_REVIEW = "pending_review"
REPORT_STATUS_CONFIRMED = "confirmed"
REPORT_STATUS_PUBLISHED = "published"
REPORT_STATUS_ARCHIVED = "archived"

SUPPORTED_FINANCIAL_REPORT_STATUSES: tuple[str, ...] = (
    REPORT_STATUS_DRAFT,
    REPORT_STATUS_PENDING_REVIEW,
    REPORT_STATUS_CONFIRMED,
    REPORT_STATUS_PUBLISHED,
    REPORT_STATUS_ARCHIVED,
)


class FinancialReport(Base):
    """Monthly financial or service delivery report for a customer."""

    __tablename__ = "financial_reports"
    __table_args__ = (
        CheckConstraint(
            "report_type in ('monthly_financial', 'service_delivery')",
            name="ck_financial_report_supported_type",
        ),
        CheckConstraint(
            "status in ('draft', 'pending_review', 'confirmed', 'published', 'archived')",
            name="ck_financial_report_supported_status",
        ),
        CheckConstraint("total_revenue_cents >= 0", name="ck_financial_report_revenue"),
        CheckConstraint("total_expense_cents >= 0", name="ck_financial_report_expense"),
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
    report_type: Mapped[str] = mapped_column(
        String(40),
        default=REPORT_TYPE_MONTHLY_FINANCIAL,
        nullable=False,
        index=True,
    )
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    period_end: Mapped[date] = mapped_column(Date, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default=REPORT_STATUS_DRAFT, nullable=False)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_draft_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    risk_notes: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    metrics: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    attachments: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    total_revenue_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_expense_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    visible_to_customer: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    human_confirmed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    confirmed_by: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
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

    customer_company: Mapped["CustomerCompany"] = relationship(back_populates="financial_reports")
    service_order: Mapped["ServiceOrder | None"] = relationship(back_populates="financial_reports")

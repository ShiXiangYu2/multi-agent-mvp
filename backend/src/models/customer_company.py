"""Customer company ORM model."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import DateTime, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base
from src.models.types import generate_uuid


class CustomerCompany(Base):
    """Customer company profile for business-service delivery."""

    __tablename__ = "customer_companies"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    tenant_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    partner_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    short_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    unified_social_credit_code: Mapped[str | None] = mapped_column(
        String(32),
        nullable=True,
        index=True,
    )
    legal_representative: Mapped[str | None] = mapped_column(String(120), nullable=True)
    registered_address: Mapped[str | None] = mapped_column(String(512), nullable=True)
    industry: Mapped[str | None] = mapped_column(String(64), nullable=True)
    scale: Mapped[str | None] = mapped_column(String(32), nullable=True)
    business_status: Mapped[str] = mapped_column(String(32), default="active", nullable=False)
    license_metadata: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    accounting_metadata: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    tags: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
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

    contacts: Mapped[list["Contact"]] = relationship(
        back_populates="company",
        cascade="all, delete-orphan",
    )
    service_orders: Mapped[list["ServiceOrder"]] = relationship(
        back_populates="customer_company",
        cascade="all, delete-orphan",
    )
    communication_logs: Mapped[list["CommunicationLog"]] = relationship(
        back_populates="customer_company",
        cascade="all, delete-orphan",
    )
    financial_reports: Mapped[list["FinancialReport"]] = relationship(
        back_populates="customer_company",
        cascade="all, delete-orphan",
    )
    reminders: Mapped[list["Reminder"]] = relationship(
        back_populates="customer_company",
        cascade="all, delete-orphan",
    )

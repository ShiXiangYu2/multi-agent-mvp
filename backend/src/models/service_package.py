"""Service package ORM model."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base
from src.models.types import generate_uuid


class ServicePackage(Base):
    """Commercial package for a service catalog entry."""

    __tablename__ = "service_packages"
    __table_args__ = (
        CheckConstraint("price_cents >= 0", name="ck_service_package_price_cents_non_negative"),
        CheckConstraint(
            "service_period_days IS NULL OR service_period_days >= 0",
            name="ck_service_package_period_days_non_negative",
        ),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    service_catalog_id: Mapped[str] = mapped_column(
        ForeignKey("service_catalogs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    price_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    billing_cycle: Mapped[str] = mapped_column(String(32), default="one_time", nullable=False)
    service_period_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    included_items: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    commercial_limits: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="active", nullable=False)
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

    service_catalog: Mapped["ServiceCatalog"] = relationship(back_populates="packages")
    service_orders: Mapped[list["ServiceOrder"]] = relationship(back_populates="service_package")

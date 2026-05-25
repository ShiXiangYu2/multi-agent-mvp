"""Service catalog ORM model."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base
from src.models.types import generate_uuid

SERVICE_TYPE_BUSINESS_REGISTRATION = "business_registration"
SERVICE_TYPE_BOOKKEEPING_TAX = "bookkeeping_tax"
SERVICE_TYPE_LICENSE_PERMIT = "license_permit"
SERVICE_TYPE_INTELLECTUAL_PROPERTY_LEGAL = "intellectual_property_legal"
SERVICE_TYPE_COMPANY_CHANGE_DEREGISTRATION = "company_change_deregistration"

SUPPORTED_SERVICE_TYPES: tuple[str, ...] = (
    SERVICE_TYPE_BUSINESS_REGISTRATION,
    SERVICE_TYPE_BOOKKEEPING_TAX,
    SERVICE_TYPE_LICENSE_PERMIT,
    SERVICE_TYPE_INTELLECTUAL_PROPERTY_LEGAL,
    SERVICE_TYPE_COMPANY_CHANGE_DEREGISTRATION,
)


class ServiceCatalog(Base):
    """Configurable business-service catalog entry."""

    __tablename__ = "service_catalogs"
    __table_args__ = (
        CheckConstraint(
            "service_type in ("
            "'business_registration', "
            "'bookkeeping_tax', "
            "'license_permit', "
            "'intellectual_property_legal', "
            "'company_change_deregistration'"
            ")",
            name="ck_service_catalog_supported_service_type",
        ),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    service_type: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    priority: Mapped[str] = mapped_column(String(16), default="P1", nullable=False)
    region_scope: Mapped[str] = mapped_column(String(120), default="nanjing", nullable=False)
    material_template: Mapped[list[dict[str, Any]]] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )
    task_template: Mapped[list[dict[str, Any]]] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )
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

    packages: Mapped[list["ServicePackage"]] = relationship(
        back_populates="service_catalog",
        cascade="all, delete-orphan",
    )
    service_orders: Mapped[list["ServiceOrder"]] = relationship(back_populates="service_catalog")
    material_requirements: Mapped[list["MaterialRequirement"]] = relationship(
        back_populates="service_catalog",
        cascade="all, delete-orphan",
    )

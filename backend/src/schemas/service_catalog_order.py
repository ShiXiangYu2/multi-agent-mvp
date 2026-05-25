"""Service catalog, service order, and service task schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

ServiceOrderStatus = Literal[
    "draft",
    "pending_acceptance",
    "in_progress",
    "waiting_customer_materials",
    "waiting_human_review",
    "completed",
    "cancelled",
]
ServiceTaskStatus = Literal["pending", "in_progress", "blocked", "completed", "skipped"]


class ServicePackageRead(BaseModel):
    """Service package response payload."""

    id: str
    service_catalog_id: str
    name: str
    description: str | None
    price_cents: int
    billing_cycle: str
    service_period_days: int | None
    included_items: list[str]
    commercial_limits: dict[str, Any]
    is_default: bool
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ServiceCatalogRead(BaseModel):
    """Service catalog response payload."""

    id: str
    service_type: str
    name: str
    description: str | None
    priority: str
    region_scope: str
    material_template: list[dict[str, Any]]
    task_template: list[dict[str, Any]]
    status: str
    packages: list[ServicePackageRead] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CustomerCompanySummaryRead(BaseModel):
    """Compact customer company summary embedded in service orders."""

    id: str
    tenant_id: str
    partner_id: str | None
    name: str
    short_name: str | None
    unified_social_credit_code: str | None
    business_status: str

    model_config = ConfigDict(from_attributes=True)


class ServiceTaskBase(BaseModel):
    """Shared fields for service task payloads."""

    key: str = Field(min_length=1, max_length=120)
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    sequence: int = Field(default=0, ge=0)
    status: ServiceTaskStatus = "pending"
    owner_role: str | None = Field(default=None, max_length=80)
    assignee_user_id: str | None = Field(default=None, max_length=64)
    due_at: datetime | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    dependency_keys: list[str] = Field(default_factory=list)
    task_metadata: dict[str, Any] = Field(default_factory=dict)
    notes: str | None = None


class ServiceTaskCreate(ServiceTaskBase):
    """Payload used to create a service task."""


class ServiceTaskUpdate(BaseModel):
    """Payload used to update a service task."""

    key: str | None = Field(default=None, min_length=1, max_length=120)
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    sequence: int | None = Field(default=None, ge=0)
    status: ServiceTaskStatus | None = None
    owner_role: str | None = Field(default=None, max_length=80)
    assignee_user_id: str | None = Field(default=None, max_length=64)
    due_at: datetime | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    dependency_keys: list[str] | None = None
    task_metadata: dict[str, Any] | None = None
    notes: str | None = None


class ServiceTaskRead(ServiceTaskBase):
    """Service task response payload."""

    id: str
    service_order_id: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ServiceOrderBase(BaseModel):
    """Shared fields for service order payloads."""

    customer_company_id: str = Field(min_length=1, max_length=36)
    service_catalog_id: str = Field(min_length=1, max_length=36)
    service_package_id: str | None = Field(default=None, max_length=36)
    order_no: str | None = Field(default=None, max_length=64)
    title: str = Field(min_length=1, max_length=200)
    status: ServiceOrderStatus = "pending_acceptance"
    priority: str = Field(default="normal", max_length=16)
    owner_user_id: str | None = Field(default=None, max_length=64)
    due_at: datetime | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    quoted_price_cents: int = Field(default=0, ge=0)
    material_snapshot: list[dict[str, Any]] = Field(default_factory=list)
    service_context: dict[str, Any] = Field(default_factory=dict)
    progress_metadata: dict[str, Any] = Field(default_factory=dict)
    notes: str | None = None


class ServiceOrderCreate(ServiceOrderBase):
    """Payload used to create a service order."""

    tasks: list[ServiceTaskCreate] = Field(default_factory=list)


class ServiceOrderUpdate(BaseModel):
    """Payload used to update a service order."""

    order_no: str | None = Field(default=None, max_length=64)
    title: str | None = Field(default=None, min_length=1, max_length=200)
    status: ServiceOrderStatus | None = None
    priority: str | None = Field(default=None, max_length=16)
    owner_user_id: str | None = Field(default=None, max_length=64)
    due_at: datetime | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    quoted_price_cents: int | None = Field(default=None, ge=0)
    material_snapshot: list[dict[str, Any]] | None = None
    service_context: dict[str, Any] | None = None
    progress_metadata: dict[str, Any] | None = None
    notes: str | None = None


class ServiceOrderRead(ServiceOrderBase):
    """Service order response payload with related business context."""

    id: str
    tenant_id: str
    partner_id: str | None
    customer_company: CustomerCompanySummaryRead
    service_catalog: ServiceCatalogRead
    service_package: ServicePackageRead | None
    tasks: list[ServiceTaskRead] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

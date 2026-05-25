"""Customer company and contact request/response schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ContactBase(BaseModel):
    """Shared fields for Contact payloads."""

    name: str = Field(min_length=1, max_length=120)
    role: str | None = Field(default=None, max_length=80)
    phone: str | None = Field(default=None, max_length=32)
    email: str | None = Field(default=None, max_length=255)
    wechat: str | None = Field(default=None, max_length=120)
    is_primary: bool = False
    notes: str | None = None


class ContactCreate(ContactBase):
    """Payload used to create a Contact."""


class ContactUpdate(BaseModel):
    """Payload used to update a Contact."""

    name: str | None = Field(default=None, min_length=1, max_length=120)
    role: str | None = Field(default=None, max_length=80)
    phone: str | None = Field(default=None, max_length=32)
    email: str | None = Field(default=None, max_length=255)
    wechat: str | None = Field(default=None, max_length=120)
    is_primary: bool | None = None
    notes: str | None = None


class ContactRead(ContactBase):
    """Contact response payload."""

    id: str
    company_id: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CustomerCompanyBase(BaseModel):
    """Shared fields for CustomerCompany payloads."""

    name: str = Field(min_length=1, max_length=200)
    short_name: str | None = Field(default=None, max_length=120)
    unified_social_credit_code: str | None = Field(default=None, max_length=32)
    legal_representative: str | None = Field(default=None, max_length=120)
    registered_address: str | None = Field(default=None, max_length=512)
    industry: str | None = Field(default=None, max_length=64)
    scale: str | None = Field(default=None, max_length=32)
    business_status: str = Field(default="active", max_length=32)
    license_metadata: dict[str, Any] = Field(default_factory=dict)
    accounting_metadata: dict[str, Any] = Field(default_factory=dict)
    tags: list[str] = Field(default_factory=list)
    notes: str | None = None


class CustomerCompanyCreate(CustomerCompanyBase):
    """Payload used to create a CustomerCompany."""


class CustomerCompanyUpdate(BaseModel):
    """Payload used to update a CustomerCompany."""

    name: str | None = Field(default=None, min_length=1, max_length=200)
    short_name: str | None = Field(default=None, max_length=120)
    unified_social_credit_code: str | None = Field(default=None, max_length=32)
    legal_representative: str | None = Field(default=None, max_length=120)
    registered_address: str | None = Field(default=None, max_length=512)
    business_status: str | None = Field(default=None, max_length=32)
    license_metadata: dict[str, Any] | None = None
    accounting_metadata: dict[str, Any] | None = None
    tags: list[str] | None = None
    notes: str | None = None


class CustomerCompanyRead(CustomerCompanyBase):
    """CustomerCompany response payload."""

    id: str
    tenant_id: str
    partner_id: str | None
    contacts: list[ContactRead] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

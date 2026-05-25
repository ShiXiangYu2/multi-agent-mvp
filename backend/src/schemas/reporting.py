"""Report and reminder schemas."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

ReportType = Literal["monthly_financial", "service_delivery"]
ReportStatus = Literal["draft", "pending_review", "confirmed", "published", "archived"]
ReminderType = Literal["due_date", "renewal", "missing_material"]
ReminderStatus = Literal["pending", "sent", "completed", "dismissed", "cancelled"]


class ReportGenerateRequest(BaseModel):
    """Payload used to generate a monthly or service delivery report."""

    report_type: ReportType = "service_delivery"
    period_start: date
    period_end: date
    title: str | None = Field(default=None, max_length=200)
    metrics: dict[str, Any] = Field(default_factory=dict)
    total_revenue_cents: int = Field(default=0, ge=0)
    total_expense_cents: int = Field(default=0, ge=0)


class FinancialReportRead(BaseModel):
    """Financial or service delivery report response payload."""

    id: str
    customer_company_id: str
    service_order_id: str | None
    report_type: ReportType
    period_start: date
    period_end: date
    title: str
    status: ReportStatus
    summary: str | None
    ai_draft_summary: str | None
    risk_notes: list[str]
    metrics: dict[str, Any]
    attachments: list[str]
    total_revenue_cents: int
    total_expense_cents: int
    visible_to_customer: bool
    human_confirmed: bool
    confirmed_by: str | None
    confirmed_at: datetime | None
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ReminderGenerateRequest(BaseModel):
    """Payload used to generate operational reminders for one service order."""

    include_due_date: bool = True
    include_renewal: bool = True
    include_missing_materials: bool = True
    owner_user_id: str | None = Field(default=None, max_length=64)
    missing_material_due_days: int = Field(default=1, ge=0, le=30)
    renewal_notice_days: int = Field(default=14, ge=0, le=90)


class ReminderRead(BaseModel):
    """Operational reminder response payload."""

    id: str
    customer_company_id: str
    service_order_id: str | None
    material_requirement_id: str | None
    reminder_type: ReminderType
    status: ReminderStatus
    title: str
    message: str | None
    ai_draft_message: str | None
    owner_user_id: str | None
    due_at: datetime
    sent_at: datetime | None
    completed_at: datetime | None
    dismissed_reason: str | None
    reminder_metadata: dict[str, Any]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

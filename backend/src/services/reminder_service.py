"""Reminder generation service for business-service orders."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.api.errors import ErrorCode, PlatformException
from src.models import MaterialRequirement, MaterialSubmission, Reminder, ServiceOrder
from src.models.reminder import (
    REMINDER_STATUS_PENDING,
    REMINDER_TYPE_DUE_DATE,
    REMINDER_TYPE_MISSING_MATERIAL,
    REMINDER_TYPE_RENEWAL,
)
from src.schemas.reporting import ReminderGenerateRequest


class ReminderService:
    """Generate operational reminders for due dates, renewals, and materials."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def generate_reminders(
        self,
        service_order_id: str,
        payload: ReminderGenerateRequest,
    ) -> list[Reminder]:
        """Generate reminders for one service order."""

        order = await self._get_service_order(service_order_id)
        reminders: list[Reminder] = []
        if payload.include_due_date and order.due_at is not None:
            reminders.append(self._build_due_date_reminder(order, payload))
        if payload.include_renewal and order.service_package is not None:
            renewal = self._build_renewal_reminder(order, payload)
            if renewal is not None:
                reminders.append(renewal)
        if payload.include_missing_materials:
            reminders.extend(self._build_missing_material_reminders(order, payload))

        self.session.add_all(reminders)
        await self.session.commit()
        return await self.list_reminders(service_order_id)

    async def list_reminders(self, service_order_id: str) -> list[Reminder]:
        """List reminders for one service order."""

        await self._get_service_order(service_order_id)
        result = await self.session.execute(
            select(Reminder)
            .where(Reminder.service_order_id == service_order_id)
            .order_by(Reminder.due_at.asc(), Reminder.created_at.asc())
        )
        return list(result.scalars().all())

    async def _get_service_order(self, service_order_id: str) -> ServiceOrder:
        """Return a service order with reminder context or raise 404."""

        result = await self.session.execute(
            select(ServiceOrder)
            .options(
                selectinload(ServiceOrder.customer_company),
                selectinload(ServiceOrder.service_package),
                selectinload(ServiceOrder.material_requirements),
                selectinload(ServiceOrder.material_submissions),
            )
            .where(ServiceOrder.id == service_order_id)
        )
        order = result.scalar_one_or_none()
        if order is None:
            raise PlatformException(
                code=ErrorCode.SERVICE_ORDER_NOT_FOUND,
                message="Service order not found",
                status_code=404,
                detail=service_order_id,
            )
        return order

    def _build_due_date_reminder(
        self,
        order: ServiceOrder,
        payload: ReminderGenerateRequest,
    ) -> Reminder:
        """Build a due-date reminder for one service order."""

        due_at = self._as_utc(order.due_at) or datetime.now(timezone.utc)
        return Reminder(
            customer_company_id=order.customer_company_id,
            service_order_id=order.id,
            reminder_type=REMINDER_TYPE_DUE_DATE,
            status=REMINDER_STATUS_PENDING,
            title=f"Service order due: {order.title}",
            message="Please review the service order before the due date.",
            ai_draft_message=(
                f"AI draft: service order '{order.title}' is due at {due_at.isoformat()}. "
                "Confirm progress and customer-facing message before sending."
            ),
            owner_user_id=payload.owner_user_id or order.owner_user_id,
            due_at=due_at,
            reminder_metadata=self._metadata("due_date"),
        )

    def _build_renewal_reminder(
        self,
        order: ServiceOrder,
        payload: ReminderGenerateRequest,
    ) -> Reminder | None:
        """Build a renewal reminder when the package has a service period."""

        service_period_days = order.service_package.service_period_days
        if service_period_days is None or service_period_days <= 0:
            return None
        base_time = self._as_utc(order.started_at) or self._as_utc(order.created_at)
        due_at = base_time + timedelta(days=service_period_days - payload.renewal_notice_days)
        return Reminder(
            customer_company_id=order.customer_company_id,
            service_order_id=order.id,
            reminder_type=REMINDER_TYPE_RENEWAL,
            status=REMINDER_STATUS_PENDING,
            title=f"Renewal opportunity: {order.title}",
            message="Review renewal opportunity and service continuation needs.",
            ai_draft_message=(
                f"AI draft: package period is {service_period_days} days. "
                f"Contact the customer around {due_at.date()} for renewal confirmation."
            ),
            owner_user_id=payload.owner_user_id or order.owner_user_id,
            due_at=due_at,
            reminder_metadata=self._metadata("renewal"),
        )

    def _build_missing_material_reminders(
        self,
        order: ServiceOrder,
        payload: ReminderGenerateRequest,
    ) -> list[Reminder]:
        """Build missing-material reminders for required materials."""

        submitted_requirement_ids = {
            submission.material_requirement_id
            for submission in order.material_submissions
            if self._is_active_submission(submission)
        }
        reminders: list[Reminder] = []
        due_at = datetime.now(timezone.utc) + timedelta(days=payload.missing_material_due_days)
        for requirement in order.material_requirements:
            if not requirement.is_required or requirement.id in submitted_requirement_ids:
                continue
            reminders.append(
                self._build_missing_material_reminder(
                    order=order,
                    requirement=requirement,
                    owner_user_id=payload.owner_user_id or order.owner_user_id,
                    due_at=due_at,
                )
            )
        return reminders

    def _build_missing_material_reminder(
        self,
        order: ServiceOrder,
        requirement: MaterialRequirement,
        owner_user_id: str | None,
        due_at: datetime,
    ) -> Reminder:
        """Build one missing-material reminder."""

        metadata = self._metadata("missing_material")
        metadata["material_requirement_key"] = requirement.key
        return Reminder(
            customer_company_id=order.customer_company_id,
            service_order_id=order.id,
            material_requirement_id=requirement.id,
            reminder_type=REMINDER_TYPE_MISSING_MATERIAL,
            status=REMINDER_STATUS_PENDING,
            title=f"Missing material: {requirement.name}",
            message=f"Please collect required material: {requirement.name}.",
            ai_draft_message=(
                f"AI draft: remind the customer to submit '{requirement.name}'. "
                "Human confirmation is required before sending."
            ),
            owner_user_id=owner_user_id,
            due_at=due_at,
            reminder_metadata=metadata,
        )

    def _metadata(self, source_type: str) -> dict[str, str | bool]:
        """Return auditable reminder metadata."""

        return {
            "source": "reminder_service",
            "source_type": source_type,
            "ai_generated": True,
            "requires_human_confirmation": True,
        }

    def _is_active_submission(self, submission: MaterialSubmission) -> bool:
        """Return whether a submission should count as present."""

        return submission.status != "missing"

    def _as_utc(self, value: datetime | None) -> datetime | None:
        """Normalize database datetimes for UTC calculations."""

        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)

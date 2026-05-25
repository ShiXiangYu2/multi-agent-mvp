"""Service order reminder endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth import verify_token
from src.database import get_db_session
from src.schemas.reporting import ReminderGenerateRequest, ReminderRead
from src.services.reminder_service import ReminderService

router = APIRouter(
    prefix="/service-orders/{service_order_id}/reminders",
    tags=["reminders"],
    dependencies=[Depends(verify_token)],
)


def get_reminder_service(
    session: AsyncSession = Depends(get_db_session),
) -> ReminderService:
    """Return the reminder service dependency."""

    return ReminderService(session)


@router.post("/generate", response_model=list[ReminderRead], status_code=201)
async def generate_reminders(
    service_order_id: str,
    payload: ReminderGenerateRequest,
    service: ReminderService = Depends(get_reminder_service),
) -> list[ReminderRead]:
    """Generate operational reminders for one service order."""

    reminders = await service.generate_reminders(service_order_id, payload)
    return [ReminderRead.model_validate(reminder) for reminder in reminders]


@router.get("", response_model=list[ReminderRead])
async def list_reminders(
    service_order_id: str,
    service: ReminderService = Depends(get_reminder_service),
) -> list[ReminderRead]:
    """List operational reminders for one service order."""

    reminders = await service.list_reminders(service_order_id)
    return [ReminderRead.model_validate(reminder) for reminder in reminders]

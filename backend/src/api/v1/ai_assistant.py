"""Business-service AI knowledge assistant endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth import verify_token
from src.config import Settings, get_settings
from src.database import get_db_session
from src.schemas.ai_assistant import (
    BusinessAssistantQueryRequest,
    BusinessAssistantQueryResponse,
)
from src.services.ai_assistant_service import BusinessAssistantService

router = APIRouter(
    prefix="/ai-assistant",
    tags=["ai-assistant"],
    dependencies=[Depends(verify_token)],
)


def get_business_assistant_service(
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> BusinessAssistantService:
    """Return the business assistant service dependency."""

    return BusinessAssistantService(session, settings)


@router.post("/query", response_model=BusinessAssistantQueryResponse)
async def query_business_assistant(
    payload: BusinessAssistantQueryRequest,
    service: BusinessAssistantService = Depends(get_business_assistant_service),
) -> BusinessAssistantQueryResponse:
    """Query the internal business-service knowledge assistant."""

    return await service.query(payload)

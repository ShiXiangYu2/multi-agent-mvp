"""Standalone aggregated material submission endpoints (cross-order)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth import verify_token
from src.database import get_db_session
from src.schemas.material import MaterialSubmissionRead
from src.services.material_service import MaterialService

router = APIRouter(
    prefix="/materials",
    tags=["materials-aggregate"],
    dependencies=[Depends(verify_token)],
)


def get_material_service(
    session: AsyncSession = Depends(get_db_session),
) -> MaterialService:
    """Return the material service dependency."""

    return MaterialService(session)


@router.get("/submissions", response_model=list[MaterialSubmissionRead])
async def list_all_material_submissions(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=100),
    ai_review_status: str | None = Query(default=None),
    human_review_status: str | None = Query(default=None),
    service: MaterialService = Depends(get_material_service),
) -> list[MaterialSubmissionRead]:
    """List material submissions across all service orders."""

    submissions = await service.list_all_submissions(
        page=page,
        page_size=page_size,
        ai_review_status=ai_review_status,
        human_review_status=human_review_status,
    )
    return [MaterialSubmissionRead.model_validate(item) for item in submissions]

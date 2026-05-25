"""ToolsetProfile CRUD endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth import verify_token
from src.database import get_db_session
from src.schemas import ToolsetProfileCreate, ToolsetProfileRead, ToolsetProfileUpdate
from src.services.toolset_profile_service import ToolsetProfileService

router = APIRouter(
    prefix="/settings/toolset-profiles",
    tags=["toolset-profiles"],
    dependencies=[Depends(verify_token)],
)


def get_toolset_profile_service(
    session: AsyncSession = Depends(get_db_session),
) -> ToolsetProfileService:
    """Return the ToolsetProfile service dependency."""

    return ToolsetProfileService(session)


@router.post("", response_model=ToolsetProfileRead, status_code=201)
async def create_toolset_profile(
    payload: ToolsetProfileCreate,
    service: ToolsetProfileService = Depends(get_toolset_profile_service),
) -> ToolsetProfileRead:
    """Create a toolset profile."""

    return ToolsetProfileRead.model_validate(await service.create_toolset_profile(payload))


@router.get("", response_model=list[ToolsetProfileRead])
async def list_toolset_profiles(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: ToolsetProfileService = Depends(get_toolset_profile_service),
) -> list[ToolsetProfileRead]:
    """List toolset profiles."""

    profiles = await service.list_toolset_profiles(page=page, page_size=page_size)
    return [ToolsetProfileRead.model_validate(profile) for profile in profiles]


@router.get("/{profile_id}", response_model=ToolsetProfileRead)
async def get_toolset_profile(
    profile_id: str,
    service: ToolsetProfileService = Depends(get_toolset_profile_service),
) -> ToolsetProfileRead:
    """Return one toolset profile."""

    return ToolsetProfileRead.model_validate(await service.get_toolset_profile(profile_id))


@router.put("/{profile_id}", response_model=ToolsetProfileRead)
async def update_toolset_profile(
    profile_id: str,
    payload: ToolsetProfileUpdate,
    service: ToolsetProfileService = Depends(get_toolset_profile_service),
) -> ToolsetProfileRead:
    """Update one toolset profile."""

    return ToolsetProfileRead.model_validate(
        await service.update_toolset_profile(profile_id, payload)
    )


@router.delete("/{profile_id}", status_code=204)
async def delete_toolset_profile(
    profile_id: str,
    service: ToolsetProfileService = Depends(get_toolset_profile_service),
) -> Response:
    """Delete one toolset profile."""

    await service.delete_toolset_profile(profile_id)
    return Response(status_code=204)

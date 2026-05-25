"""ModelProfile CRUD endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth import verify_token
from src.config import Settings, get_settings
from src.database import get_db_session
from src.schemas import (
    ModelProfileCreate,
    ModelProfileRead,
    ModelProfileTestResponse,
    ModelProfileUpdate,
)
from src.services.model_profile_service import ModelProfileService

router = APIRouter(
    prefix="/settings/model-profiles",
    tags=["model-profiles"],
    dependencies=[Depends(verify_token)],
)


def get_model_profile_service(
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> ModelProfileService:
    """Return the ModelProfile service dependency."""

    return ModelProfileService(session, settings)


def to_model_profile_read(profile: object) -> ModelProfileRead:
    """Convert a ModelProfile ORM object into a response schema."""

    response = ModelProfileRead.model_validate(profile)
    response.api_key_configured = bool(getattr(profile, "encrypted_api_key", None))
    return response


@router.post("", response_model=ModelProfileRead, status_code=201)
async def create_model_profile(
    payload: ModelProfileCreate,
    service: ModelProfileService = Depends(get_model_profile_service),
) -> ModelProfileRead:
    """Create a model profile."""

    return to_model_profile_read(await service.create_model_profile(payload))


@router.get("", response_model=list[ModelProfileRead])
async def list_model_profiles(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: ModelProfileService = Depends(get_model_profile_service),
) -> list[ModelProfileRead]:
    """List model profiles."""

    profiles = await service.list_model_profiles(page=page, page_size=page_size)
    return [to_model_profile_read(profile) for profile in profiles]


@router.get("/{profile_id}", response_model=ModelProfileRead)
async def get_model_profile(
    profile_id: str,
    service: ModelProfileService = Depends(get_model_profile_service),
) -> ModelProfileRead:
    """Return one model profile."""

    return to_model_profile_read(await service.get_model_profile(profile_id))


@router.put("/{profile_id}", response_model=ModelProfileRead)
async def update_model_profile(
    profile_id: str,
    payload: ModelProfileUpdate,
    service: ModelProfileService = Depends(get_model_profile_service),
) -> ModelProfileRead:
    """Update one model profile."""

    return to_model_profile_read(await service.update_model_profile(profile_id, payload))


@router.delete("/{profile_id}", status_code=204)
async def delete_model_profile(
    profile_id: str,
    service: ModelProfileService = Depends(get_model_profile_service),
) -> Response:
    """Delete one model profile."""

    await service.delete_model_profile(profile_id)
    return Response(status_code=204)


@router.post("/{profile_id}/test", response_model=ModelProfileTestResponse)
async def test_model_profile(
    profile_id: str,
    service: ModelProfileService = Depends(get_model_profile_service),
) -> ModelProfileTestResponse:
    """Test a model profile connection configuration."""

    return ModelProfileTestResponse.model_validate(await service.test_model_profile(profile_id))

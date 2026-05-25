"""Service layer for ModelProfile persistence."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.errors import ErrorCode, PlatformException
from src.config import Settings, get_settings
from src.models import ModelProfile
from src.schemas import ModelProfileCreate, ModelProfileUpdate
from src.security import encrypt_secret


class ModelProfileService:
    """Coordinate ModelProfile CRUD operations."""

    def __init__(self, session: AsyncSession, settings: Settings | None = None) -> None:
        self.session = session
        self.settings = settings or get_settings()

    async def create_model_profile(self, payload: ModelProfileCreate) -> ModelProfile:
        """Create and persist a model profile."""

        values = payload.model_dump(exclude={"api_key"})
        values["encrypted_api_key"] = (
            encrypt_secret(payload.api_key, self.settings) if payload.api_key else None
        )
        profile = ModelProfile(**values)
        self.session.add(profile)
        await self.session.commit()
        await self.session.refresh(profile)
        return profile

    async def list_model_profiles(self, page: int = 1, page_size: int = 20) -> list[ModelProfile]:
        """List model profiles using page/page_size pagination."""

        offset = (page - 1) * page_size
        result = await self.session.execute(
            select(ModelProfile)
            .order_by(ModelProfile.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        return list(result.scalars().all())

    async def get_model_profile(self, profile_id: str) -> ModelProfile:
        """Return a model profile by id or raise a platform 404."""

        profile = await self.session.get(ModelProfile, profile_id)
        if profile is None:
            raise PlatformException(
                code=ErrorCode.MODEL_UNAVAILABLE,
                message="Model profile not found",
                status_code=404,
                detail=profile_id,
            )
        return profile

    async def update_model_profile(
        self,
        profile_id: str,
        payload: ModelProfileUpdate,
    ) -> ModelProfile:
        """Update a model profile by id."""

        profile = await self.get_model_profile(profile_id)
        values = payload.model_dump(exclude_unset=True, exclude={"api_key"})
        for field, value in values.items():
            setattr(profile, field, value)
        if payload.api_key is not None:
            profile.encrypted_api_key = encrypt_secret(payload.api_key, self.settings)
        await self.session.commit()
        await self.session.refresh(profile)
        return profile

    async def delete_model_profile(self, profile_id: str) -> None:
        """Delete a model profile by id."""

        profile = await self.get_model_profile(profile_id)
        await self.session.delete(profile)
        await self.session.commit()

    async def test_model_profile(self, profile_id: str) -> dict[str, str]:
        """Return a deterministic connectivity result for a model profile."""

        profile = await self.get_model_profile(profile_id)
        if not profile.model:
            return {"status": "error", "message": "Model is not configured"}
        return {"status": "ok", "message": "Model profile is configured"}

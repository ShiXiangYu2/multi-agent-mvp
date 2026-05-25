"""Service layer for ToolsetProfile persistence."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.errors import ErrorCode, PlatformException
from src.models import ToolsetProfile
from src.schemas import ToolsetProfileCreate, ToolsetProfileUpdate


class ToolsetProfileService:
    """Coordinate ToolsetProfile CRUD operations."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_toolset_profile(self, payload: ToolsetProfileCreate) -> ToolsetProfile:
        """Create and persist a toolset profile."""

        profile = ToolsetProfile(**payload.model_dump())
        self.session.add(profile)
        await self.session.commit()
        await self.session.refresh(profile)
        return profile

    async def list_toolset_profiles(
        self,
        page: int = 1,
        page_size: int = 20,
    ) -> list[ToolsetProfile]:
        """List toolset profiles using page/page_size pagination."""

        offset = (page - 1) * page_size
        result = await self.session.execute(
            select(ToolsetProfile)
            .order_by(ToolsetProfile.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        return list(result.scalars().all())

    async def get_toolset_profile(self, profile_id: str) -> ToolsetProfile:
        """Return a toolset profile by id or raise a platform 404."""

        profile = await self.session.get(ToolsetProfile, profile_id)
        if profile is None:
            raise PlatformException(
                code=ErrorCode.VALIDATION_ERROR,
                message="Toolset profile not found",
                status_code=404,
                detail=profile_id,
            )
        return profile

    async def update_toolset_profile(
        self,
        profile_id: str,
        payload: ToolsetProfileUpdate,
    ) -> ToolsetProfile:
        """Update a toolset profile by id."""

        profile = await self.get_toolset_profile(profile_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(profile, field, value)
        await self.session.commit()
        await self.session.refresh(profile)
        return profile

    async def delete_toolset_profile(self, profile_id: str) -> None:
        """Delete a toolset profile by id."""

        profile = await self.get_toolset_profile(profile_id)
        await self.session.delete(profile)
        await self.session.commit()

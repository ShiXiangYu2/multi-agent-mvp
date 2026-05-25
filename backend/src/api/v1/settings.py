"""Settings endpoints for platform administration."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from src.auth import rotate_platform_token, verify_token
from src.config import Settings, get_settings

router = APIRouter(prefix="/settings", tags=["settings"])


class TokenResetResponse(BaseModel):
    """Response returned after rotating the platform API token."""

    token: str


@router.post(
    "/reset-token",
    response_model=TokenResetResponse,
    dependencies=[Depends(verify_token)],
)
async def reset_platform_token(settings: Settings = Depends(get_settings)) -> TokenResetResponse:
    """Rotate the platform bearer token and return the new value once."""

    return TokenResetResponse(token=rotate_platform_token(settings))

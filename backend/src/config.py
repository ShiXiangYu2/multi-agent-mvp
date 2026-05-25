"""Application settings loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the FastAPI backend."""

    app_name: str = "中小微企业服务协同 AI SaaS"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])
    data_dir: Path = Path("data")
    database_url: str = "sqlite+aiosqlite:///./data/platform.db"
    platform_api_token: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices("PLATFORM_API_TOKEN", "PLATFORM_PLATFORM_API_TOKEN"),
    )
    platform_encryption_key: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "PLATFORM_ENCRYPTION_KEY",
            "PLATFORM_PLATFORM_ENCRYPTION_KEY",
        ),
    )
    platform_env_file: Path = Field(
        default=Path(".env"),
        validation_alias=AliasChoices("PLATFORM_ENV_FILE", "PLATFORM_PLATFORM_ENV_FILE"),
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="PLATFORM_",
        extra="ignore",
        populate_by_name=True,
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings."""

    return Settings()

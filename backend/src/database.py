"""Database engine and session helpers."""

from __future__ import annotations

from collections.abc import AsyncGenerator
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from src.config import Settings, get_settings


class Base(DeclarativeBase):
    """Base class for SQLAlchemy ORM models."""


def _ensure_sqlite_parent(database_url: str) -> None:
    """Create the parent directory for file-based SQLite databases."""

    if not database_url.startswith("sqlite+aiosqlite:///"):
        return
    path = database_url.removeprefix("sqlite+aiosqlite:///")
    if path == ":memory:":
        return
    Path(path).parent.mkdir(parents=True, exist_ok=True)


def create_engine(settings: Settings | None = None) -> AsyncEngine:
    """Create an async SQLAlchemy engine from settings."""

    resolved_settings = settings or get_settings()
    _ensure_sqlite_parent(resolved_settings.database_url)
    return create_async_engine(resolved_settings.database_url, echo=False, future=True)


engine = create_engine()
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Yield an async database session for FastAPI dependencies."""

    async with AsyncSessionLocal() as session:
        yield session


async def init_database() -> None:
    """Create all registered database tables."""

    from src import models as registered_models

    _ = registered_models

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

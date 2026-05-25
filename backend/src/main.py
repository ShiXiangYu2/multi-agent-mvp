"""FastAPI application entry point."""

from __future__ import annotations

import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.api.errors import (
    PlatformException,
    platform_exception_handler,
    request_validation_exception_handler,
    unhandled_exception_handler,
)
from src.api.main import api_router
from src.config import get_settings
from src.database import engine, init_database
from src.seed import seed_service_catalog_if_empty

logger = logging.getLogger(__name__)


class HealthResponse(BaseModel):
    """Health check response payload."""

    status: str
    service: str
    environment: str


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Manage application lifecycle hooks."""

    await init_database()
    seeded = await seed_service_catalog_if_empty()
    if seeded:
        logger.info("Seeded %d service catalog entries on startup.", seeded)
    try:
        yield
    finally:
        await engine.dispose()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""

    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="Management API for the business-service AI SaaS foundation.",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_exception_handler(PlatformException, platform_exception_handler)
    app.add_exception_handler(
        RequestValidationError,
        request_validation_exception_handler,
    )
    app.add_exception_handler(Exception, unhandled_exception_handler)
    app.include_router(api_router, prefix=settings.api_v1_prefix)

    @app.get("/health", response_model=HealthResponse, tags=["system"])
    async def health_check() -> HealthResponse:
        """Return process health and basic runtime metadata."""

        return HealthResponse(
            status="ok",
            service=settings.app_name,
            environment=settings.environment,
        )

    return app


app = create_app()

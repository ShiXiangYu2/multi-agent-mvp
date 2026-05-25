"""Service catalog read endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth import verify_token
from src.database import get_db_session
from src.schemas.service_catalog_order import ServiceCatalogRead
from src.services.service_catalog_order_service import ServiceCatalogOrderService

router = APIRouter(
    prefix="/service-catalogs",
    tags=["service-catalogs"],
    dependencies=[Depends(verify_token)],
)


def get_service_catalog_order_service(
    session: AsyncSession = Depends(get_db_session),
) -> ServiceCatalogOrderService:
    """Return the service catalog/order service dependency."""

    return ServiceCatalogOrderService(session)


@router.get("", response_model=list[ServiceCatalogRead])
async def list_service_catalogs(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: ServiceCatalogOrderService = Depends(get_service_catalog_order_service),
) -> list[ServiceCatalogRead]:
    """List service catalog entries with packages."""

    catalogs = await service.list_service_catalogs(page=page, page_size=page_size)
    return [ServiceCatalogRead.model_validate(catalog) for catalog in catalogs]


@router.get("/{service_catalog_id}", response_model=ServiceCatalogRead)
async def get_service_catalog(
    service_catalog_id: str,
    service: ServiceCatalogOrderService = Depends(get_service_catalog_order_service),
) -> ServiceCatalogRead:
    """Return one service catalog entry with packages."""

    return ServiceCatalogRead.model_validate(
        await service.get_service_catalog(service_catalog_id)
    )

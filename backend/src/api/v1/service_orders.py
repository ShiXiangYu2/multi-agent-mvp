"""Service order endpoints with nested task node management."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth import verify_token
from src.database import get_db_session
from src.schemas.service_catalog_order import (
    ServiceOrderCreate,
    ServiceOrderRead,
    ServiceOrderUpdate,
    ServiceTaskCreate,
    ServiceTaskRead,
    ServiceTaskUpdate,
)
from src.services.service_catalog_order_service import ServiceCatalogOrderService

router = APIRouter(
    prefix="/service-orders",
    tags=["service-orders"],
    dependencies=[Depends(verify_token)],
)


def get_service_catalog_order_service(
    session: AsyncSession = Depends(get_db_session),
) -> ServiceCatalogOrderService:
    """Return the service catalog/order service dependency."""

    return ServiceCatalogOrderService(session)


@router.post("", response_model=ServiceOrderRead, status_code=201)
async def create_service_order(
    payload: ServiceOrderCreate,
    service: ServiceCatalogOrderService = Depends(get_service_catalog_order_service),
) -> ServiceOrderRead:
    """Create a service order."""

    return ServiceOrderRead.model_validate(await service.create_service_order(payload))


@router.get("", response_model=list[ServiceOrderRead])
async def list_service_orders(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: ServiceCatalogOrderService = Depends(get_service_catalog_order_service),
) -> list[ServiceOrderRead]:
    """List service orders with related customer and service context."""

    orders = await service.list_service_orders(page=page, page_size=page_size)
    return [ServiceOrderRead.model_validate(order) for order in orders]


@router.get("/{service_order_id}", response_model=ServiceOrderRead)
async def get_service_order(
    service_order_id: str,
    service: ServiceCatalogOrderService = Depends(get_service_catalog_order_service),
) -> ServiceOrderRead:
    """Return one service order."""

    return ServiceOrderRead.model_validate(await service.get_service_order(service_order_id))


@router.put("/{service_order_id}", response_model=ServiceOrderRead)
async def update_service_order(
    service_order_id: str,
    payload: ServiceOrderUpdate,
    service: ServiceCatalogOrderService = Depends(get_service_catalog_order_service),
) -> ServiceOrderRead:
    """Update one service order."""

    return ServiceOrderRead.model_validate(
        await service.update_service_order(service_order_id, payload)
    )


@router.delete("/{service_order_id}", status_code=204)
async def delete_service_order(
    service_order_id: str,
    service: ServiceCatalogOrderService = Depends(get_service_catalog_order_service),
) -> Response:
    """Delete one service order and its task nodes."""

    await service.delete_service_order(service_order_id)
    return Response(status_code=204)


@router.post("/{service_order_id}/tasks", response_model=ServiceTaskRead, status_code=201)
async def add_service_task(
    service_order_id: str,
    payload: ServiceTaskCreate,
    service: ServiceCatalogOrderService = Depends(get_service_catalog_order_service),
) -> ServiceTaskRead:
    """Add a task node to a service order."""

    return ServiceTaskRead.model_validate(
        await service.add_service_task(service_order_id, payload)
    )


@router.put("/{service_order_id}/tasks/{task_id}", response_model=ServiceTaskRead)
async def update_service_task(
    service_order_id: str,
    task_id: str,
    payload: ServiceTaskUpdate,
    service: ServiceCatalogOrderService = Depends(get_service_catalog_order_service),
) -> ServiceTaskRead:
    """Update a task node."""

    return ServiceTaskRead.model_validate(
        await service.update_service_task(service_order_id, task_id, payload)
    )


@router.delete("/{service_order_id}/tasks/{task_id}", status_code=204)
async def delete_service_task(
    service_order_id: str,
    task_id: str,
    service: ServiceCatalogOrderService = Depends(get_service_catalog_order_service),
) -> Response:
    """Delete a task node."""

    await service.delete_service_task(service_order_id, task_id)
    return Response(status_code=204)

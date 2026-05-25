"""Service layer for service catalogs, service orders, and task nodes."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.api.errors import ErrorCode, PlatformException
from src.models import (
    CustomerCompany,
    ServiceCatalog,
    ServiceOrder,
    ServicePackage,
    ServiceTask,
)
from src.schemas.service_catalog_order import (
    ServiceOrderCreate,
    ServiceOrderUpdate,
    ServiceTaskCreate,
    ServiceTaskUpdate,
)


class ServiceCatalogOrderService:
    """Coordinate service catalog, service order, and task persistence."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_service_catalogs(
        self,
        page: int = 1,
        page_size: int = 20,
    ) -> list[ServiceCatalog]:
        """List service catalogs with packages eagerly loaded."""

        offset = (page - 1) * page_size
        result = await self.session.execute(
            select(ServiceCatalog)
            .options(selectinload(ServiceCatalog.packages))
            .order_by(ServiceCatalog.priority.asc(), ServiceCatalog.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        return list(result.scalars().all())

    async def get_service_catalog(self, service_catalog_id: str) -> ServiceCatalog:
        """Return one service catalog with packages or raise a platform 404."""

        result = await self.session.execute(
            select(ServiceCatalog)
            .options(selectinload(ServiceCatalog.packages))
            .where(ServiceCatalog.id == service_catalog_id)
        )
        catalog = result.scalar_one_or_none()
        if catalog is None:
            raise PlatformException(
                code=ErrorCode.SERVICE_CATALOG_NOT_FOUND,
                message="Service catalog not found",
                status_code=404,
                detail=service_catalog_id,
            )
        return catalog

    async def list_service_orders(
        self,
        page: int = 1,
        page_size: int = 20,
    ) -> list[ServiceOrder]:
        """List service orders with customer, catalog, package, and tasks loaded."""

        offset = (page - 1) * page_size
        result = await self.session.execute(
            self._service_order_select()
            .order_by(ServiceOrder.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        return list(result.scalars().all())

    async def get_service_order(self, service_order_id: str) -> ServiceOrder:
        """Return a service order by id or raise a platform 404."""

        result = await self.session.execute(
            self._service_order_select().where(ServiceOrder.id == service_order_id)
        )
        order = result.scalar_one_or_none()
        if order is None:
            raise PlatformException(
                code=ErrorCode.SERVICE_ORDER_NOT_FOUND,
                message="Service order not found",
                status_code=404,
                detail=service_order_id,
            )
        return order

    async def create_service_order(self, payload: ServiceOrderCreate) -> ServiceOrder:
        """Create a service order and optional initial task nodes."""

        customer_company = await self._get_customer_company(payload.customer_company_id)
        catalog = await self.get_service_catalog(payload.service_catalog_id)
        if payload.service_package_id is not None:
            await self._get_service_package(catalog.id, payload.service_package_id)

        order_data = payload.model_dump(exclude={"tasks"})
        if order_data.get("order_no") is None:
            order_data["order_no"] = self._generate_order_no(catalog.service_type)
        order_data.setdefault("tenant_id", customer_company.tenant_id)
        order_data.setdefault("partner_id", customer_company.partner_id)

        order = ServiceOrder(**order_data)
        for task_payload in payload.tasks:
            order.tasks.append(ServiceTask(**task_payload.model_dump()))

        self.session.add(order)
        await self.session.commit()
        return await self.get_service_order(order.id)

    async def update_service_order(
        self,
        service_order_id: str,
        payload: ServiceOrderUpdate,
    ) -> ServiceOrder:
        """Update a service order by id."""

        order = await self.get_service_order(service_order_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(order, field, value)
        await self.session.commit()
        return await self.get_service_order(order.id)

    async def delete_service_order(self, service_order_id: str) -> None:
        """Delete a service order by id and cascade to its task nodes."""

        order = await self.get_service_order(service_order_id)
        await self.session.delete(order)
        await self.session.commit()

    async def add_service_task(
        self,
        service_order_id: str,
        payload: ServiceTaskCreate,
    ) -> ServiceTask:
        """Add a task node to a service order."""

        await self.get_service_order(service_order_id)
        task = ServiceTask(service_order_id=service_order_id, **payload.model_dump())
        self.session.add(task)
        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def update_service_task(
        self,
        service_order_id: str,
        task_id: str,
        payload: ServiceTaskUpdate,
    ) -> ServiceTask:
        """Update a task node by id."""

        task = await self._get_service_task(service_order_id, task_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(task, field, value)
        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def delete_service_task(self, service_order_id: str, task_id: str) -> None:
        """Delete a task node by id."""

        task = await self._get_service_task(service_order_id, task_id)
        await self.session.delete(task)
        await self.session.commit()

    def _service_order_select(self) -> object:
        """Build the common eager-loaded service order select statement."""

        return select(ServiceOrder).options(
            selectinload(ServiceOrder.customer_company),
            selectinload(ServiceOrder.service_catalog).selectinload(ServiceCatalog.packages),
            selectinload(ServiceOrder.service_package),
            selectinload(ServiceOrder.tasks),
        )

    async def _get_customer_company(self, customer_company_id: str) -> CustomerCompany:
        """Return a customer company by id or raise a platform 404."""

        customer_company = await self.session.get(CustomerCompany, customer_company_id)
        if customer_company is None:
            raise PlatformException(
                code=ErrorCode.CUSTOMER_COMPANY_NOT_FOUND,
                message="Customer company not found",
                status_code=404,
                detail=customer_company_id,
            )
        return customer_company

    async def _get_service_package(
        self,
        service_catalog_id: str,
        service_package_id: str,
    ) -> ServicePackage:
        """Return a package under a catalog or raise a platform 404."""

        service_package = await self.session.get(ServicePackage, service_package_id)
        if service_package is None or service_package.service_catalog_id != service_catalog_id:
            raise PlatformException(
                code=ErrorCode.SERVICE_PACKAGE_NOT_FOUND,
                message="Service package not found",
                status_code=404,
                detail=service_package_id,
            )
        return service_package

    async def _get_service_task(self, service_order_id: str, task_id: str) -> ServiceTask:
        """Return a task under an order or raise a platform 404."""

        await self.get_service_order(service_order_id)
        task = await self.session.get(ServiceTask, task_id)
        if task is None or task.service_order_id != service_order_id:
            raise PlatformException(
                code=ErrorCode.SERVICE_TASK_NOT_FOUND,
                message="Service task not found",
                status_code=404,
                detail=task_id,
            )
        return task

    def _generate_order_no(self, service_type: str) -> str:
        """Generate a compact service order number from service type and UTC time."""

        prefix = "".join(part[0].upper() for part in service_type.split("_"))
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f")
        return f"{prefix}-{timestamp}"

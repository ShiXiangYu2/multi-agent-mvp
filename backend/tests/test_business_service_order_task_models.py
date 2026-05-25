"""Tests for business service order and task models."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

import pytest
from sqlalchemy import inspect, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import selectinload

from src.database import Base
from src.models import (
    SUPPORTED_SERVICE_ORDER_STATUSES,
    SUPPORTED_SERVICE_TASK_STATUSES,
    CustomerCompany,
    ServiceCatalog,
    ServiceOrder,
    ServicePackage,
    ServiceTask,
)


@pytest.mark.asyncio
async def test_service_order_and_task_tables_are_registered(tmp_path: Path) -> None:
    """Base metadata should create service order and task tables."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'service-order.db'}"
    engine = create_async_engine(database_url)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
        tables = await connection.run_sync(
            lambda sync_connection: inspect(sync_connection).get_table_names()
        )

    await engine.dispose()
    assert {"service_orders", "service_tasks"}.issubset(set(tables))


@pytest.mark.asyncio
async def test_service_order_links_customer_catalog_package_and_tasks(tmp_path: Path) -> None:
    """ServiceOrder should link the customer, catalog, optional package, and task nodes."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'service-order-relations.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    due_at = datetime(2026, 6, 1, 10, 0, tzinfo=timezone.utc)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        customer = CustomerCompany(tenant_id="tenant_001", name="南京星河企服有限公司")
        catalog = ServiceCatalog(service_type="business_registration", name="工商注册", priority="P0")
        package = ServicePackage(name="基础注册套餐", price_cents=198000)
        catalog.packages.append(package)
        order = ServiceOrder(
            tenant_id="tenant_001",
            partner_id="partner_001",
            customer_company=customer,
            service_catalog=catalog,
            service_package=package,
            order_no="SO-20260524-001",
            title="南京星河企服工商注册",
            owner_user_id="user_gs_001",
            due_at=due_at,
            quoted_price_cents=198000,
            material_snapshot=[{"key": "legal_person_id_card", "required": True}],
            service_context={"region": "nanjing", "urgency": "normal"},
            progress_metadata={"current_node": "collect_materials"},
        )
        order.tasks.extend(
            [
                ServiceTask(
                    key="collect_materials",
                    title="收集注册材料",
                    sequence=10,
                    owner_role="工商专员",
                    assignee_user_id="user_gs_001",
                ),
                ServiceTask(
                    key="license_pickup",
                    title="执照领取进度",
                    sequence=20,
                    dependency_keys=["collect_materials"],
                ),
            ]
        )
        session.add(order)
        await session.commit()

        result = await session.execute(
            select(ServiceOrder).options(
                selectinload(ServiceOrder.customer_company),
                selectinload(ServiceOrder.service_catalog),
                selectinload(ServiceOrder.service_package),
                selectinload(ServiceOrder.tasks),
            )
        )
        stored_order = result.scalar_one()

    await engine.dispose()
    UUID(stored_order.id)
    assert stored_order.customer_company.name == "南京星河企服有限公司"
    assert stored_order.service_catalog.service_type == "business_registration"
    assert stored_order.service_package is not None
    assert stored_order.service_package.price_cents == 198000
    assert stored_order.quoted_price_cents == 198000
    assert isinstance(stored_order.quoted_price_cents, int)
    assert stored_order.owner_user_id == "user_gs_001"
    assert stored_order.due_at == due_at
    assert stored_order.material_snapshot[0]["required"] is True
    assert stored_order.progress_metadata["current_node"] == "collect_materials"
    assert [task.key for task in stored_order.tasks] == ["collect_materials", "license_pickup"]
    assert stored_order.tasks[1].dependency_keys == ["collect_materials"]


def test_service_order_and_task_status_sets_cover_workbench_states() -> None:
    """Order and task status constants should cover the MVP workbench lifecycle."""

    assert {
        "pending_acceptance",
        "in_progress",
        "waiting_customer_materials",
        "waiting_human_review",
        "completed",
        "cancelled",
    }.issubset(set(SUPPORTED_SERVICE_ORDER_STATUSES))
    assert {"pending", "in_progress", "blocked", "completed", "skipped"} == set(
        SUPPORTED_SERVICE_TASK_STATUSES
    )


@pytest.mark.asyncio
async def test_service_order_and_task_defaults_are_stable(tmp_path: Path) -> None:
    """Service order and task defaults should match the v2.2 workbench contract."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'service-order-defaults.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        order = ServiceOrder(
            tenant_id="tenant_001",
            customer_company=CustomerCompany(tenant_id="tenant_001", name="默认客户有限公司"),
            service_catalog=ServiceCatalog(service_type="bookkeeping_tax", name="代理记账报税"),
            order_no="SO-20260524-002",
            title="默认代理记账工单",
        )
        order.tasks.append(ServiceTask(key="collect_vouchers", title="归集票据", sequence=0))
        session.add(order)
        await session.commit()

        result = await session.execute(
            select(ServiceOrder).options(selectinload(ServiceOrder.tasks))
        )
        stored_order = result.scalar_one()

    await engine.dispose()
    assert stored_order.status == "pending_acceptance"
    assert stored_order.priority == "normal"
    assert stored_order.quoted_price_cents == 0
    assert stored_order.material_snapshot == []
    assert stored_order.service_context == {}
    assert stored_order.progress_metadata == {}
    assert stored_order.tasks[0].status == "pending"
    assert stored_order.tasks[0].dependency_keys == []
    assert stored_order.tasks[0].task_metadata == {}


@pytest.mark.asyncio
async def test_service_order_deletes_owned_tasks_by_cascade(tmp_path: Path) -> None:
    """Deleting a service order should delete its owned task nodes."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'service-order-cascade.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        order = ServiceOrder(
            tenant_id="tenant_001",
            customer_company=CustomerCompany(tenant_id="tenant_001", name="级联客户有限公司"),
            service_catalog=ServiceCatalog(service_type="license_permit", name="资质许可证办理"),
            order_no="SO-20260524-003",
            title="食品经营许可证办理",
        )
        order.tasks.append(ServiceTask(key="pre_review", title="许可证材料预审"))
        session.add(order)
        await session.commit()

        stored_order = (
            await session.execute(
                select(ServiceOrder).options(selectinload(ServiceOrder.tasks))
            )
        ).scalar_one()
        await session.delete(stored_order)
        await session.commit()

        remaining_tasks = await session.execute(select(ServiceTask))

    await engine.dispose()
    assert remaining_tasks.scalars().all() == []

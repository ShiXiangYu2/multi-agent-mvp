"""Tests for business service catalog and package models."""

from __future__ import annotations

from pathlib import Path
from uuid import UUID

import pytest
from sqlalchemy import inspect, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import selectinload

from src.database import Base
from src.models import SUPPORTED_SERVICE_TYPES, ServiceCatalog, ServicePackage


@pytest.mark.asyncio
async def test_service_catalog_and_package_tables_are_registered(tmp_path: Path) -> None:
    """Base metadata should create the service catalog and package tables."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'service-catalog.db'}"
    engine = create_async_engine(database_url)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
        tables = await connection.run_sync(
            lambda sync_connection: inspect(sync_connection).get_table_names()
        )

    await engine.dispose()
    assert {"service_catalogs", "service_packages"}.issubset(set(tables))


@pytest.mark.asyncio
async def test_service_catalog_supports_all_v22_service_types(tmp_path: Path) -> None:
    """ServiceCatalog should represent all five v2.2 service lines."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'service-types.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        for service_type in SUPPORTED_SERVICE_TYPES:
            session.add(
                ServiceCatalog(
                    service_type=service_type,
                    name=f"{service_type} service",
                    priority="P0" if service_type in SUPPORTED_SERVICE_TYPES[:2] else "P1",
                    material_template=[{"key": "identity_card", "required": True}],
                    task_template=[{"key": "collect_materials", "owner_role": "specialist"}],
                )
            )
        await session.commit()

        result = await session.execute(select(ServiceCatalog))
        catalogs = result.scalars().all()

    await engine.dispose()
    assert {catalog.service_type for catalog in catalogs} == set(SUPPORTED_SERVICE_TYPES)
    assert {catalog.priority for catalog in catalogs} == {"P0", "P1"}
    assert catalogs[0].material_template[0]["required"] is True
    assert catalogs[0].task_template[0]["owner_role"] == "specialist"


@pytest.mark.asyncio
async def test_service_package_relationship_and_commercial_config(tmp_path: Path) -> None:
    """ServicePackage should store pricing, cycle, included items, and limits."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'service-packages.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        catalog = ServiceCatalog(
            service_type="business_registration",
            name="工商注册",
            priority="P0",
            region_scope="nanjing",
        )
        catalog.packages.append(
            ServicePackage(
                name="基础注册套餐",
                price_cents=198000,
                billing_cycle="one_time",
                service_period_days=30,
                included_items=["核名", "注册材料准备", "执照领取进度"],
                commercial_limits={"company_count": 1, "order_count": 1, "account_count": 2},
                is_default=True,
            )
        )
        session.add(catalog)
        await session.commit()

        result = await session.execute(
            select(ServiceCatalog).options(selectinload(ServiceCatalog.packages))
        )
        stored_catalog = result.scalar_one()
        await session.delete(stored_catalog)
        await session.commit()

        remaining_packages = await session.execute(select(ServicePackage))

    await engine.dispose()
    package = stored_catalog.packages[0]
    UUID(stored_catalog.id)
    UUID(package.id)
    assert package.service_catalog_id == stored_catalog.id
    assert package.price_cents == 198000
    assert isinstance(package.price_cents, int)
    assert package.billing_cycle == "one_time"
    assert package.service_period_days == 30
    assert package.included_items == ["核名", "注册材料准备", "执照领取进度"]
    assert package.commercial_limits["account_count"] == 2
    assert package.is_default is True
    assert remaining_packages.scalars().all() == []

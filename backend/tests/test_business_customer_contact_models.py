"""Tests for business customer company and contact models."""

from __future__ import annotations

from pathlib import Path
from uuid import UUID

import pytest
from sqlalchemy import inspect, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import selectinload

from src.database import Base
from src.models import Contact, CustomerCompany


@pytest.mark.asyncio
async def test_customer_company_and_contact_tables_are_registered(tmp_path: Path) -> None:
    """Base metadata should create the business customer tables."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'business-models.db'}"
    engine = create_async_engine(database_url)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
        tables = await connection.run_sync(
            lambda sync_connection: inspect(sync_connection).get_table_names()
        )

    await engine.dispose()
    assert {"customer_companies", "contacts"}.issubset(set(tables))


@pytest.mark.asyncio
async def test_customer_company_contact_relationship_and_cascade(tmp_path: Path) -> None:
    """Customer companies should own contact rows and delete them by cascade."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'customer-contacts.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        company = CustomerCompany(
            tenant_id="tenant_001",
            partner_id="partner_001",
            name="南京星河企服有限公司",
            short_name="星河企服",
            unified_social_credit_code="91320100MA1TEST001",
            legal_representative="张三",
            registered_address="南京市玄武区中山东路1号",
            license_metadata={"business_license": "uploaded"},
            accounting_metadata={"bookkeeping_start_month": "2026-05"},
            tags=["工商注册", "代理记账"],
        )
        company.contacts.extend(
            [
                Contact(
                    name="李四",
                    role="老板",
                    phone="13800000000",
                    email="founder@example.com",
                    wechat="founder_wechat",
                    is_primary=True,
                ),
                Contact(name="王五", role="财务", phone="13900000000"),
            ]
        )
        session.add(company)
        await session.commit()

        result = await session.execute(
            select(CustomerCompany).options(selectinload(CustomerCompany.contacts))
        )
        stored_company = result.scalar_one()
        await session.delete(stored_company)
        await session.commit()

        remaining_contacts = await session.execute(select(Contact))

    await engine.dispose()
    UUID(stored_company.id)
    assert stored_company.tenant_id == "tenant_001"
    assert stored_company.partner_id == "partner_001"
    assert stored_company.contacts[0].company_id == stored_company.id
    assert stored_company.contacts[0].is_primary is True
    assert stored_company.contacts[0].wechat == "founder_wechat"
    assert remaining_contacts.scalars().all() == []


@pytest.mark.asyncio
async def test_customer_company_defaults_are_stable(tmp_path: Path) -> None:
    """Customer company and contact defaults should match the v2.2 data contract."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'customer-defaults.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        company = CustomerCompany(tenant_id="tenant_001", name="南京默认客户有限公司")
        company.contacts.append(Contact(name="赵六"))
        session.add(company)
        await session.commit()

        result = await session.execute(
            select(CustomerCompany).options(selectinload(CustomerCompany.contacts))
        )
        stored_company = result.scalar_one()

    await engine.dispose()
    assert stored_company.business_status == "active"
    assert stored_company.license_metadata == {}
    assert stored_company.accounting_metadata == {}
    assert stored_company.tags == []
    assert stored_company.contacts[0].is_primary is False
    assert stored_company.contacts[0].role is None

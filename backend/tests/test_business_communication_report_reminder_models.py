"""Tests for communication log, financial report, and reminder models."""

from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path
from uuid import UUID

import pytest
from sqlalchemy import inspect, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import selectinload

from src.database import Base
from src.models import (
    SUPPORTED_COMMUNICATION_DIRECTIONS,
    SUPPORTED_FINANCIAL_REPORT_STATUSES,
    SUPPORTED_FINANCIAL_REPORT_TYPES,
    SUPPORTED_REMINDER_STATUSES,
    SUPPORTED_REMINDER_TYPES,
    CommunicationLog,
    Contact,
    CustomerCompany,
    FinancialReport,
    MaterialRequirement,
    Reminder,
    ServiceCatalog,
    ServiceOrder,
)


@pytest.mark.asyncio
async def test_communication_report_reminder_tables_are_registered(tmp_path: Path) -> None:
    """Base metadata should create communication, report, and reminder tables."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'communication-report-reminder.db'}"
    engine = create_async_engine(database_url)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
        tables = await connection.run_sync(
            lambda sync_connection: inspect(sync_connection).get_table_names()
        )

    await engine.dispose()
    assert {"communication_logs", "financial_reports", "reminders"}.issubset(set(tables))


@pytest.mark.asyncio
async def test_communication_report_and_reminder_relationships(tmp_path: Path) -> None:
    """Communication, report, and reminder rows should link to customer and order context."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'communication-relations.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    due_at = datetime(2026, 6, 1, 9, 0, tzinfo=timezone.utc)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        customer = CustomerCompany(tenant_id="tenant_001", name="南京星河企服有限公司")
        contact = Contact(name="李四", role="老板", phone="13800000000", is_primary=True)
        customer.contacts.append(contact)
        catalog = ServiceCatalog(service_type="bookkeeping_tax", name="代理记账报税", priority="P0")
        order = ServiceOrder(
            tenant_id="tenant_001",
            customer_company=customer,
            service_catalog=catalog,
            order_no="SO-20260524-201",
            title="代理记账月报跟进",
        )
        requirement = MaterialRequirement(
            service_catalog=catalog,
            service_order=order,
            key="bank_statement",
            name="银行流水",
        )
        communication = CommunicationLog(
            customer_company=customer,
            service_order=order,
            contact=contact,
            channel="wechat",
            direction="outbound",
            subject="补充银行流水",
            content="请补充 5 月银行流水。",
            ai_draft_content="建议客户上传 5 月银行流水并说明用途。",
            ai_generated=True,
            human_confirmed=True,
            follow_up_action="等待客户上传材料",
            actor_user_id="user_cs_001",
            communication_metadata={"source": "workbench"},
        )
        report = FinancialReport(
            customer_company=customer,
            service_order=order,
            report_type="monthly_financial",
            period_start=date(2026, 5, 1),
            period_end=date(2026, 5, 31),
            title="2026 年 5 月代理记账月报",
            status="confirmed",
            summary="本月票据已归集，待客户确认银行流水。",
            ai_draft_summary="AI 草稿：本月暂无高风险异常，银行流水待补充。",
            risk_notes=["银行流水未完整上传"],
            metrics={"voucher_count": 28},
            attachments=["reports/2026-05.pdf"],
            total_revenue_cents=1280000,
            total_expense_cents=560000,
            human_confirmed=True,
            confirmed_by="user_acc_001",
            confirmed_at=due_at,
        )
        reminder = Reminder(
            customer_company=customer,
            service_order=order,
            material_requirement=requirement,
            reminder_type="missing_material",
            title="补充银行流水",
            message="客户需补充 5 月银行流水。",
            ai_draft_message="请上传 5 月银行流水，便于会计完成月报。",
            owner_user_id="user_cs_001",
            due_at=due_at,
            reminder_metadata={"material_key": "bank_statement"},
        )
        session.add_all([communication, report, reminder])
        await session.commit()

        result = await session.execute(
            select(ServiceOrder).options(
                selectinload(ServiceOrder.communication_logs),
                selectinload(ServiceOrder.financial_reports),
                selectinload(ServiceOrder.reminders),
            )
        )
        stored_order = result.scalar_one()

    await engine.dispose()
    stored_communication = stored_order.communication_logs[0]
    stored_report = stored_order.financial_reports[0]
    stored_reminder = stored_order.reminders[0]
    UUID(stored_communication.id)
    UUID(stored_report.id)
    UUID(stored_reminder.id)
    assert stored_communication.contact_id == contact.id
    assert stored_communication.ai_generated is True
    assert stored_communication.human_confirmed is True
    assert stored_report.report_type == "monthly_financial"
    assert stored_report.total_revenue_cents == 1280000
    assert isinstance(stored_report.total_revenue_cents, int)
    assert stored_report.risk_notes == ["银行流水未完整上传"]
    assert stored_report.human_confirmed is True
    assert stored_reminder.reminder_type == "missing_material"
    assert stored_reminder.status == "pending"
    assert stored_reminder.reminder_metadata["material_key"] == "bank_statement"


def test_status_sets_cover_reports_and_reminders() -> None:
    """Status constants should cover communication, report, and reminder lifecycles."""

    assert {"inbound", "outbound", "internal"} == set(SUPPORTED_COMMUNICATION_DIRECTIONS)
    assert {"monthly_financial", "service_delivery"} == set(SUPPORTED_FINANCIAL_REPORT_TYPES)
    assert {"draft", "pending_review", "confirmed", "published", "archived"} == set(
        SUPPORTED_FINANCIAL_REPORT_STATUSES
    )
    assert {"due_date", "renewal", "missing_material"} == set(SUPPORTED_REMINDER_TYPES)
    assert {"pending", "sent", "completed", "dismissed", "cancelled"} == set(
        SUPPORTED_REMINDER_STATUSES
    )


@pytest.mark.asyncio
async def test_communication_report_and_reminder_defaults_are_stable(tmp_path: Path) -> None:
    """Defaults should preserve human confirmation before customer-facing use."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'communication-defaults.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        customer = CustomerCompany(tenant_id="tenant_001", name="默认沟通客户有限公司")
        catalog = ServiceCatalog(service_type="business_registration", name="工商注册")
        order = ServiceOrder(
            tenant_id="tenant_001",
            customer_company=customer,
            service_catalog=catalog,
            order_no="SO-20260524-202",
            title="默认沟通报告提醒",
        )
        communication = CommunicationLog(
            customer_company=customer,
            service_order=order,
            content="客户询问当前办理进度。",
        )
        report = FinancialReport(
            customer_company=customer,
            service_order=order,
            period_start=date(2026, 5, 1),
            period_end=date(2026, 5, 31),
            title="默认报告",
        )
        reminder = Reminder(
            customer_company=customer,
            service_order=order,
            reminder_type="due_date",
            title="工单截止提醒",
            due_at=datetime(2026, 6, 2, 9, 0, tzinfo=timezone.utc),
        )
        session.add_all([communication, report, reminder])
        await session.commit()

        result = await session.execute(
            select(ServiceOrder).options(
                selectinload(ServiceOrder.communication_logs),
                selectinload(ServiceOrder.financial_reports),
                selectinload(ServiceOrder.reminders),
            )
        )
        stored_order = result.scalar_one()

    await engine.dispose()
    assert stored_order.communication_logs[0].channel == "manual"
    assert stored_order.communication_logs[0].direction == "outbound"
    assert stored_order.communication_logs[0].ai_generated is False
    assert stored_order.communication_logs[0].human_confirmed is False
    assert stored_order.financial_reports[0].report_type == "monthly_financial"
    assert stored_order.financial_reports[0].status == "draft"
    assert stored_order.financial_reports[0].visible_to_customer is False
    assert stored_order.financial_reports[0].human_confirmed is False
    assert stored_order.financial_reports[0].metrics == {}
    assert stored_order.financial_reports[0].attachments == []
    assert stored_order.reminders[0].status == "pending"
    assert stored_order.reminders[0].reminder_metadata == {}


@pytest.mark.asyncio
async def test_service_order_deletes_communication_report_and_reminder_rows(
    tmp_path: Path,
) -> None:
    """Deleting a service order should delete owned communication, report, and reminder rows."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'communication-cascade.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        customer = CustomerCompany(tenant_id="tenant_001", name="级联沟通客户有限公司")
        catalog = ServiceCatalog(service_type="company_change_deregistration", name="企业变更与注销")
        order = ServiceOrder(
            tenant_id="tenant_001",
            customer_company=customer,
            service_catalog=catalog,
            order_no="SO-20260524-203",
            title="变更工单提醒",
        )
        communication = CommunicationLog(
            customer_company=customer,
            service_order=order,
            content="已通知客户准备变更材料。",
        )
        report = FinancialReport(
            customer_company=customer,
            service_order=order,
            report_type="service_delivery",
            period_start=date(2026, 5, 1),
            period_end=date(2026, 5, 31),
            title="变更工单交付报告",
        )
        reminder = Reminder(
            customer_company=customer,
            service_order=order,
            reminder_type="renewal",
            title="服务续费提醒",
            due_at=datetime(2026, 6, 3, 9, 0, tzinfo=timezone.utc),
        )
        session.add_all([communication, report, reminder])
        await session.commit()

        stored_order = (
            await session.execute(
                select(ServiceOrder).options(
                    selectinload(ServiceOrder.communication_logs),
                    selectinload(ServiceOrder.financial_reports),
                    selectinload(ServiceOrder.reminders),
                )
            )
        ).scalar_one()
        await session.delete(stored_order)
        await session.commit()

        remaining_communications = await session.execute(select(CommunicationLog))
        remaining_reports = await session.execute(select(FinancialReport))
        remaining_reminders = await session.execute(select(Reminder))

    await engine.dispose()
    assert remaining_communications.scalars().all() == []
    assert remaining_reports.scalars().all() == []
    assert remaining_reminders.scalars().all() == []

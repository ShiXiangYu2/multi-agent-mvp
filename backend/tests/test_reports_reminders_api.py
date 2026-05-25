"""API tests for generated reports and operational reminders."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import date, datetime, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.config import Settings, get_settings
from src.database import Base, get_db_session
from src.main import app
from src.models import ServiceCatalog, ServicePackage

TEST_TOKEN = "b" * 32


@pytest.fixture
def api_client(tmp_path: Path) -> Iterator[TestClient]:
    """Create a TestClient bound to an isolated SQLite database."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'reports-reminders.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async def override_db_session() -> Iterator[AsyncSession]:
        async with session_factory() as session:
            yield session

    def override_settings() -> Settings:
        return Settings(
            _env_file=None,
            platform_api_token=TEST_TOKEN,
            platform_encryption_key="test-encryption-key",
            platform_env_file=tmp_path / ".env",
        )

    async def create_tables() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

    async def drop_tables() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
        await engine.dispose()

    import asyncio

    asyncio.run(create_tables())
    app.dependency_overrides[get_db_session] = override_db_session
    app.dependency_overrides[get_settings] = override_settings
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
        asyncio.run(drop_tables())


def auth_headers() -> dict[str, str]:
    """Return authorization headers for protected API routes."""

    return {"Authorization": f"Bearer {TEST_TOKEN}"}


def create_company(api_client: TestClient) -> str:
    """Create a customer company and return its id."""

    response = api_client.post(
        "/api/v1/customer-companies",
        json={"name": "南京报告提醒测试有限公司"},
        headers=auth_headers(),
    )
    assert response.status_code == 201
    return str(response.json()["id"])


def seed_catalog() -> dict[str, str]:
    """Seed one service catalog with package and material template."""

    async def seed() -> dict[str, str]:
        async for session in app.dependency_overrides[get_db_session]():
            existing = await session.execute(
                select(ServiceCatalog).where(
                    ServiceCatalog.service_type == "bookkeeping_tax"
                )
            )
            existing_catalog = existing.scalar_one_or_none()
            if existing_catalog is not None:
                package_result = await session.execute(
                    select(ServicePackage).where(
                        ServicePackage.service_catalog_id == existing_catalog.id
                    )
                )
                existing_package = package_result.scalar_one()
                return {
                    "catalog_id": existing_catalog.id,
                    "package_id": existing_package.id,
                }

            catalog = ServiceCatalog(
                service_type="bookkeeping_tax",
                name="代理记账报税",
                priority="P0",
                material_template=[
                    {"key": "bank_statement", "name": "银行流水", "required": True},
                    {"key": "invoice", "name": "发票", "required": True},
                ],
            )
            package = ServicePackage(
                name="年度代账套餐",
                price_cents=298000,
                service_period_days=365,
                is_default=True,
            )
            catalog.packages.append(package)
            session.add(catalog)
            await session.flush()
            seeded = {"catalog_id": catalog.id, "package_id": package.id}
            await session.commit()
            return seeded
        return {}

    import asyncio

    return asyncio.run(seed())


def create_service_order(api_client: TestClient) -> str:
    """Create a service order and return its id."""

    seeded = seed_catalog()
    company_id = create_company(api_client)
    response = api_client.post(
        "/api/v1/service-orders",
        json={
            "customer_company_id": company_id,
            "service_catalog_id": seeded["catalog_id"],
            "service_package_id": seeded["package_id"],
            "title": "代理记账报告提醒工单",
            "started_at": datetime(2026, 1, 1, 9, 0, tzinfo=timezone.utc).isoformat(),
            "due_at": datetime(2026, 6, 15, 18, 0, tzinfo=timezone.utc).isoformat(),
            "quoted_price_cents": 298000,
            "tasks": [
                {"key": "collect_materials", "title": "收集材料", "status": "completed"},
                {"key": "monthly_review", "title": "月度复核", "status": "pending"},
            ],
        },
        headers=auth_headers(),
    )
    assert response.status_code == 201
    return str(response.json()["id"])


def generate_checklist(api_client: TestClient, order_id: str) -> None:
    """Generate the material checklist for a service order."""

    response = api_client.post(
        f"/api/v1/service-orders/{order_id}/materials/checklist",
        headers=auth_headers(),
    )
    assert response.status_code == 201


def report_payload(report_type: str = "service_delivery") -> dict[str, object]:
    """Return a report generation payload."""

    return {
        "report_type": report_type,
        "period_start": date(2026, 5, 1).isoformat(),
        "period_end": date(2026, 5, 31).isoformat(),
        "metrics": {"manual_metric": 7},
        "total_revenue_cents": 1280000,
        "total_expense_cents": 560000,
    }


def test_generate_service_delivery_report(api_client: TestClient) -> None:
    """Service delivery report generation should produce an AI draft."""

    order_id = create_service_order(api_client)
    generate_checklist(api_client, order_id)

    response = api_client.post(
        f"/api/v1/service-orders/{order_id}/reports",
        json=report_payload("service_delivery"),
        headers=auth_headers(),
    )

    assert response.status_code == 201
    report = response.json()
    assert report["report_type"] == "service_delivery"
    assert report["status"] == "pending_review"
    assert report["visible_to_customer"] is False
    assert report["human_confirmed"] is False
    assert report["metrics"]["total_tasks"] == 2
    assert report["metrics"]["completed_tasks"] == 1
    assert report["metrics"]["missing_required_materials"] == 2
    assert report["metrics"]["manual_metric"] == 7
    assert "Human confirmation is required" in report["ai_draft_summary"]
    assert "Required materials are still missing." in report["risk_notes"]


def test_generate_monthly_financial_report(api_client: TestClient) -> None:
    """Monthly report generation should preserve integer cents fields."""

    order_id = create_service_order(api_client)
    response = api_client.post(
        f"/api/v1/service-orders/{order_id}/reports",
        json=report_payload("monthly_financial"),
        headers=auth_headers(),
    )

    assert response.status_code == 201
    report = response.json()
    assert report["report_type"] == "monthly_financial"
    assert report["total_revenue_cents"] == 1280000
    assert report["total_expense_cents"] == 560000
    assert isinstance(report["total_revenue_cents"], int)
    assert "monthly financial report" in report["ai_draft_summary"]


def test_list_reports(api_client: TestClient) -> None:
    """Generated reports should be queryable by service order."""

    order_id = create_service_order(api_client)
    generated = api_client.post(
        f"/api/v1/service-orders/{order_id}/reports",
        json=report_payload("service_delivery"),
        headers=auth_headers(),
    )
    assert generated.status_code == 201

    listed = api_client.get(
        f"/api/v1/service-orders/{order_id}/reports",
        headers=auth_headers(),
    )

    assert listed.status_code == 200
    assert listed.json()[0]["id"] == generated.json()["id"]


def test_invalid_report_period_uses_error_envelope(api_client: TestClient) -> None:
    """Invalid report periods should return the platform error envelope."""

    order_id = create_service_order(api_client)
    payload = report_payload("service_delivery")
    payload["period_start"] = date(2026, 6, 1).isoformat()
    payload["period_end"] = date(2026, 5, 1).isoformat()

    response = api_client.post(
        f"/api/v1/service-orders/{order_id}/reports",
        json=payload,
        headers=auth_headers(),
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_generate_due_renewal_and_missing_material_reminders(
    api_client: TestClient,
) -> None:
    """Reminder generation should cover due date, renewal, and missing materials."""

    order_id = create_service_order(api_client)
    generate_checklist(api_client, order_id)

    response = api_client.post(
        f"/api/v1/service-orders/{order_id}/reminders/generate",
        json={"owner_user_id": "user_cs_001"},
        headers=auth_headers(),
    )

    assert response.status_code == 201
    reminders = response.json()
    reminder_types = {item["reminder_type"] for item in reminders}
    assert {"due_date", "renewal", "missing_material"}.issubset(reminder_types)
    missing_materials = [
        item for item in reminders if item["reminder_type"] == "missing_material"
    ]
    assert len(missing_materials) == 2
    assert all(item["material_requirement_id"] for item in missing_materials)
    assert all(item["owner_user_id"] == "user_cs_001" for item in reminders)
    assert all(item["reminder_metadata"]["requires_human_confirmation"] for item in reminders)
    assert all(item["ai_draft_message"] for item in reminders)


def test_list_reminders(api_client: TestClient) -> None:
    """Generated reminders should be queryable by service order."""

    order_id = create_service_order(api_client)
    generate_checklist(api_client, order_id)
    generated = api_client.post(
        f"/api/v1/service-orders/{order_id}/reminders/generate",
        json={},
        headers=auth_headers(),
    )
    assert generated.status_code == 201

    listed = api_client.get(
        f"/api/v1/service-orders/{order_id}/reminders",
        headers=auth_headers(),
    )

    assert listed.status_code == 200
    assert len(listed.json()) == len(generated.json())


def test_missing_service_order_uses_error_envelope(api_client: TestClient) -> None:
    """Missing service orders should return the platform error envelope."""

    report_response = api_client.post(
        "/api/v1/service-orders/missing-order/reports",
        json=report_payload("service_delivery"),
        headers=auth_headers(),
    )
    reminder_response = api_client.post(
        "/api/v1/service-orders/missing-order/reminders/generate",
        json={},
        headers=auth_headers(),
    )

    assert report_response.status_code == 404
    assert reminder_response.status_code == 404
    assert report_response.json()["error"]["code"] == "SERVICE_ORDER_NOT_FOUND"
    assert reminder_response.json()["error"]["code"] == "SERVICE_ORDER_NOT_FOUND"

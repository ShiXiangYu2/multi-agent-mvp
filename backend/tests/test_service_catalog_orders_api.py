"""API tests for service catalogs, service orders, and nested task management."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.config import Settings, get_settings
from src.database import Base, get_db_session
from src.main import app
from src.models import CustomerCompany, ServiceCatalog, ServicePackage

TEST_TOKEN = "b" * 32
TEST_ENCRYPTION_KEY = "test-encryption-key"
SERVICE_TYPES = (
    "business_registration",
    "bookkeeping_tax",
    "license_permit",
    "intellectual_property_legal",
    "company_change_deregistration",
)


@pytest.fixture
def api_client(tmp_path: Path) -> Iterator[TestClient]:
    """Create a TestClient bound to an isolated SQLite database."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'service-orders.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async def override_db_session() -> Iterator[AsyncSession]:
        async with session_factory() as session:
            yield session

    def override_settings() -> Settings:
        return Settings(
            _env_file=None,
            platform_api_token=TEST_TOKEN,
            platform_encryption_key=TEST_ENCRYPTION_KEY,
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


def create_company(api_client: TestClient, name: str = "南京企服测试有限公司") -> str:
    """Create a customer company through the public API and return its id."""

    response = api_client.post(
        "/api/v1/customer-companies",
        json={
            "name": name,
            "short_name": "企服测试",
            "unified_social_credit_code": "91320100MA7654321X",
            "legal_representative": "王五",
        },
        headers=auth_headers(),
    )
    assert response.status_code == 201
    return str(response.json()["id"])


def seed_service_catalogs(api_client: TestClient) -> dict[str, dict[str, str]]:
    """Seed the five v2.2 service catalogs and one package per catalog."""

    service_names = {
        "business_registration": "工商注册",
        "bookkeeping_tax": "代理记账报税",
        "license_permit": "资质许可证办理",
        "intellectual_property_legal": "知识产权与法律咨询",
        "company_change_deregistration": "企业变更与注销",
    }

    async def seed() -> dict[str, dict[str, str]]:
        async for session in app.dependency_overrides[get_db_session]():
            seeded: dict[str, dict[str, str]] = {}
            for service_type, name in service_names.items():
                catalog = ServiceCatalog(
                    service_type=service_type,
                    name=name,
                    description=f"{name}标准服务",
                    priority=(
                        "P0"
                        if service_type in {"business_registration", "bookkeeping_tax"}
                        else "P1"
                    ),
                    material_template=[{"key": "license", "name": "营业执照"}],
                    task_template=[{"key": "acceptance", "title": "受理"}],
                )
                package = ServicePackage(
                    name=f"{name}基础套餐",
                    price_cents=198000,
                    included_items=["材料清单", "进度跟进"],
                    is_default=True,
                )
                catalog.packages.append(package)
                session.add(catalog)
                await session.flush()
                seeded[service_type] = {
                    "catalog_id": catalog.id,
                    "package_id": package.id,
                }
            await session.commit()
            return seeded
        return {}

    import asyncio

    return asyncio.run(seed())


def order_payload(
    customer_company_id: str,
    catalog_id: str,
    package_id: str | None = None,
    title: str = "工商注册服务工单",
) -> dict[str, object]:
    """Return a valid service order creation payload."""

    return {
        "customer_company_id": customer_company_id,
        "service_catalog_id": catalog_id,
        "service_package_id": package_id,
        "title": title,
        "status": "pending_acceptance",
        "priority": "normal",
        "quoted_price_cents": 198000,
        "service_context": {"region": "nanjing"},
        "tasks": [
            {
                "key": "collect_materials",
                "title": "收集材料",
                "sequence": 0,
                "owner_role": "delivery",
            }
        ],
    }


def create_order(
    api_client: TestClient,
    customer_company_id: str,
    catalog_id: str,
    package_id: str | None = None,
) -> dict[str, object]:
    """Create a service order through the public API and return its response."""

    response = api_client.post(
        "/api/v1/service-orders",
        json=order_payload(customer_company_id, catalog_id, package_id),
        headers=auth_headers(),
    )
    assert response.status_code == 201
    return response.json()


def test_list_and_get_service_catalogs(api_client: TestClient) -> None:
    """Service catalogs should be queryable and include packages."""

    seeded = seed_service_catalogs(api_client)

    list_response = api_client.get("/api/v1/service-catalogs", headers=auth_headers())
    assert list_response.status_code == 200
    catalogs = list_response.json()
    assert len(catalogs) == 5
    assert {catalog["service_type"] for catalog in catalogs} == set(SERVICE_TYPES)
    assert all(catalog["packages"] for catalog in catalogs)

    get_response = api_client.get(
        f"/api/v1/service-catalogs/{seeded['bookkeeping_tax']['catalog_id']}",
        headers=auth_headers(),
    )
    assert get_response.status_code == 200
    assert get_response.json()["service_type"] == "bookkeeping_tax"


@pytest.mark.parametrize("service_type", SERVICE_TYPES)
def test_create_service_order_for_each_supported_service_line(
    api_client: TestClient,
    service_type: str,
) -> None:
    """POST /service-orders should support all five v2.2 service lines."""

    seeded = seed_service_catalogs(api_client)
    company_id = create_company(api_client, name=f"{service_type} 客户")
    catalog_id = seeded[service_type]["catalog_id"]
    package_id = seeded[service_type]["package_id"]

    response = api_client.post(
        "/api/v1/service-orders",
        json=order_payload(
            customer_company_id=company_id,
            catalog_id=catalog_id,
            package_id=package_id,
            title=f"{service_type} 工单",
        ),
        headers=auth_headers(),
    )

    assert response.status_code == 201
    order = response.json()
    assert order["service_catalog"]["service_type"] == service_type
    assert order["service_package"]["id"] == package_id
    assert order["customer_company"]["id"] == company_id
    assert order["tasks"][0]["key"] == "collect_materials"
    assert order["order_no"]


def test_list_get_update_and_delete_service_order(api_client: TestClient) -> None:
    """Service order CRUD should include customer, catalog, package, and tasks."""

    seeded = seed_service_catalogs(api_client)
    company_id = create_company(api_client)
    order = create_order(
        api_client,
        company_id,
        seeded["business_registration"]["catalog_id"],
        seeded["business_registration"]["package_id"],
    )
    order_id = order["id"]

    list_response = api_client.get("/api/v1/service-orders", headers=auth_headers())
    assert list_response.status_code == 200
    assert list_response.json()[0]["id"] == order_id

    get_response = api_client.get(
        f"/api/v1/service-orders/{order_id}",
        headers=auth_headers(),
    )
    assert get_response.status_code == 200
    assert get_response.json()["customer_company"]["name"] == "南京企服测试有限公司"

    update_response = api_client.put(
        f"/api/v1/service-orders/{order_id}",
        json={
            "status": "in_progress",
            "priority": "urgent",
            "progress_metadata": {"current_node": "acceptance"},
        },
        headers=auth_headers(),
    )
    assert update_response.status_code == 200
    assert update_response.json()["status"] == "in_progress"
    assert update_response.json()["priority"] == "urgent"

    delete_response = api_client.delete(
        f"/api/v1/service-orders/{order_id}",
        headers=auth_headers(),
    )
    assert delete_response.status_code == 204

    missing_response = api_client.get(
        f"/api/v1/service-orders/{order_id}",
        headers=auth_headers(),
    )
    assert missing_response.status_code == 404
    assert missing_response.json()["error"]["code"] == "SERVICE_ORDER_NOT_FOUND"


def test_service_task_create_update_and_delete(api_client: TestClient) -> None:
    """Nested task nodes should be creatable, updatable, and deletable."""

    seeded = seed_service_catalogs(api_client)
    company_id = create_company(api_client)
    order = create_order(
        api_client,
        company_id,
        seeded["bookkeeping_tax"]["catalog_id"],
        seeded["bookkeeping_tax"]["package_id"],
    )
    order_id = str(order["id"])

    add_response = api_client.post(
        f"/api/v1/service-orders/{order_id}/tasks",
        json={"key": "tax_review", "title": "税务资料复核", "sequence": 1},
        headers=auth_headers(),
    )
    assert add_response.status_code == 201
    task_id = add_response.json()["id"]

    update_response = api_client.put(
        f"/api/v1/service-orders/{order_id}/tasks/{task_id}",
        json={"status": "completed", "notes": "已完成人工复核"},
        headers=auth_headers(),
    )
    assert update_response.status_code == 200
    assert update_response.json()["status"] == "completed"
    assert update_response.json()["notes"] == "已完成人工复核"

    delete_response = api_client.delete(
        f"/api/v1/service-orders/{order_id}/tasks/{task_id}",
        headers=auth_headers(),
    )
    assert delete_response.status_code == 204

    get_response = api_client.get(
        f"/api/v1/service-orders/{order_id}",
        headers=auth_headers(),
    )
    assert [task["key"] for task in get_response.json()["tasks"]] == ["collect_materials"]


def test_service_order_rejects_missing_customer(api_client: TestClient) -> None:
    """Creating an order for a missing customer should use the unified 404 envelope."""

    seeded = seed_service_catalogs(api_client)
    response = api_client.post(
        "/api/v1/service-orders",
        json=order_payload(
            customer_company_id="missing-company",
            catalog_id=seeded["license_permit"]["catalog_id"],
            title="资质许可服务工单",
        ),
        headers=auth_headers(),
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "CUSTOMER_COMPANY_NOT_FOUND"


def test_service_order_delete_cascades_tasks(api_client: TestClient) -> None:
    """Deleting an order should cascade delete task nodes."""

    seeded = seed_service_catalogs(api_client)
    company_id = create_company(api_client)
    order = create_order(
        api_client,
        company_id,
        seeded["company_change_deregistration"]["catalog_id"],
    )
    order_id = str(order["id"])

    delete_response = api_client.delete(
        f"/api/v1/service-orders/{order_id}",
        headers=auth_headers(),
    )
    assert delete_response.status_code == 204

    async def count_remaining_tasks() -> int:
        async for session in app.dependency_overrides[get_db_session]():
            result = await session.execute(
                select(CustomerCompany).where(CustomerCompany.id == company_id)
            )
            assert result.scalar_one_or_none() is not None
            task_rows = await session.execute(select(ServiceCatalog))
            assert len(task_rows.scalars().all()) == 5
            from src.models import ServiceTask

            remaining = await session.execute(select(ServiceTask))
            return len(remaining.scalars().all())
        return -1

    import asyncio

    assert asyncio.run(count_remaining_tasks()) == 0

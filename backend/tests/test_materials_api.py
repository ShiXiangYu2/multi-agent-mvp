"""API tests for service order material checklist and upload metadata."""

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
from src.models import MaterialSubmission, ServiceCatalog, ServicePackage

TEST_TOKEN = "b" * 32
TEST_ENCRYPTION_KEY = "test-encryption-key"


@pytest.fixture
def api_client(tmp_path: Path) -> Iterator[TestClient]:
    """Create a TestClient bound to an isolated SQLite database."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'materials-api.db'}"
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


def create_company(api_client: TestClient) -> str:
    """Create a customer company and return its id."""

    response = api_client.post(
        "/api/v1/customer-companies",
        json={"name": "南京材料测试有限公司"},
        headers=auth_headers(),
    )
    assert response.status_code == 201
    return str(response.json()["id"])


def seed_catalog() -> dict[str, str]:
    """Seed one service catalog with two material template entries."""

    async def seed() -> dict[str, str]:
        async for session in app.dependency_overrides[get_db_session]():
            existing = await session.execute(
                select(ServiceCatalog).where(
                    ServiceCatalog.service_type == "business_registration"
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
                service_type="business_registration",
                name="工商注册",
                material_template=[
                    {
                        "key": "legal_person_id_card",
                        "name": "法人身份证",
                        "required": True,
                        "accepted_file_types": ["pdf", "jpg"],
                    },
                    {
                        "key": "registered_address",
                        "name": "注册地址证明",
                        "is_required": True,
                        "material_type": "document",
                    },
                ],
            )
            package = ServicePackage(name="基础套餐", price_cents=198000, is_default=True)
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
    """Create a service order through public APIs and return its id."""

    company_id = create_company(api_client)
    seeded = seed_catalog()
    response = api_client.post(
        "/api/v1/service-orders",
        json={
            "customer_company_id": company_id,
            "service_catalog_id": seeded["catalog_id"],
            "service_package_id": seeded["package_id"],
            "title": "工商注册材料工单",
        },
        headers=auth_headers(),
    )
    assert response.status_code == 201
    return str(response.json()["id"])


def generate_checklist(api_client: TestClient, order_id: str) -> list[dict[str, object]]:
    """Generate a material checklist and return its response rows."""

    response = api_client.post(
        f"/api/v1/service-orders/{order_id}/materials/checklist",
        headers=auth_headers(),
    )
    assert response.status_code == 201
    return response.json()


def test_generate_and_list_material_checklist(api_client: TestClient) -> None:
    """A service order can generate and list material requirements."""

    order_id = create_service_order(api_client)
    checklist = generate_checklist(api_client, order_id)

    assert [item["key"] for item in checklist] == [
        "legal_person_id_card",
        "registered_address",
    ]
    assert checklist[0]["source"] == "template"
    assert checklist[0]["accepted_file_types"] == ["pdf", "jpg"]

    list_response = api_client.get(
        f"/api/v1/service-orders/{order_id}/materials/requirements",
        headers=auth_headers(),
    )
    assert list_response.status_code == 200
    assert len(list_response.json()) == 2


def test_create_update_and_delete_material_requirement(api_client: TestClient) -> None:
    """Manual material requirements can be created, updated, and deleted."""

    order_id = create_service_order(api_client)
    create_response = api_client.post(
        f"/api/v1/service-orders/{order_id}/materials/requirements",
        json={
            "key": "shareholder_resolution",
            "name": "股东会决议",
            "source": "manual",
            "sort_order": 9,
        },
        headers=auth_headers(),
    )
    assert create_response.status_code == 201
    requirement_id = create_response.json()["id"]

    update_response = api_client.put(
        f"/api/v1/service-orders/{order_id}/materials/requirements/{requirement_id}",
        json={"name": "股东会决议扫描件", "accepted_file_types": ["pdf"]},
        headers=auth_headers(),
    )
    assert update_response.status_code == 200
    assert update_response.json()["name"] == "股东会决议扫描件"
    assert update_response.json()["accepted_file_types"] == ["pdf"]

    delete_response = api_client.delete(
        f"/api/v1/service-orders/{order_id}/materials/requirements/{requirement_id}",
        headers=auth_headers(),
    )
    assert delete_response.status_code == 204

    list_response = api_client.get(
        f"/api/v1/service-orders/{order_id}/materials/requirements",
        headers=auth_headers(),
    )
    assert list_response.json() == []


def test_create_list_update_and_delete_material_submission(api_client: TestClient) -> None:
    """Customers or employees can upload material metadata and update its status."""

    order_id = create_service_order(api_client)
    requirement_id = str(generate_checklist(api_client, order_id)[0]["id"])

    create_response = api_client.post(
        f"/api/v1/service-orders/{order_id}/materials/submissions",
        json={
            "material_requirement_id": requirement_id,
            "submitted_by": "customer_user_001",
            "filename": "legal-person-id-card.pdf",
            "content_type": "application/pdf",
            "file_size_bytes": 2048,
            "file_path": "materials/order/legal-person-id-card.pdf",
            "checksum": "sha256:test",
            "submission_metadata": {"source": "portal"},
        },
        headers=auth_headers(),
    )
    assert create_response.status_code == 201
    submission = create_response.json()
    submission_id = submission["id"]
    assert submission["status"] == "uploaded"
    assert submission["material_requirement"]["id"] == requirement_id

    list_response = api_client.get(
        f"/api/v1/service-orders/{order_id}/materials/submissions",
        headers=auth_headers(),
    )
    assert list_response.status_code == 200
    assert list_response.json()[0]["filename"] == "legal-person-id-card.pdf"

    update_response = api_client.put(
        f"/api/v1/service-orders/{order_id}/materials/submissions/{submission_id}",
        json={"status": "needs_resubmission", "submission_metadata": {"reason": "blurred"}},
        headers=auth_headers(),
    )
    assert update_response.status_code == 200
    assert update_response.json()["status"] == "needs_resubmission"
    assert update_response.json()["submission_metadata"]["reason"] == "blurred"

    delete_response = api_client.delete(
        f"/api/v1/service-orders/{order_id}/materials/submissions/{submission_id}",
        headers=auth_headers(),
    )
    assert delete_response.status_code == 204

    empty_response = api_client.get(
        f"/api/v1/service-orders/{order_id}/materials/submissions",
        headers=auth_headers(),
    )
    assert empty_response.json() == []


def test_material_upload_rejects_requirement_from_another_order(
    api_client: TestClient,
) -> None:
    """Submission metadata cannot be attached to another order's requirement."""

    first_order_id = create_service_order(api_client)
    first_requirement_id = str(generate_checklist(api_client, first_order_id)[0]["id"])
    second_order_id = create_service_order(api_client)

    response = api_client.post(
        f"/api/v1/service-orders/{second_order_id}/materials/submissions",
        json={
            "material_requirement_id": first_requirement_id,
            "filename": "wrong-order.pdf",
            "content_type": "application/pdf",
            "file_size_bytes": 1024,
            "file_path": "materials/wrong-order.pdf",
        },
        headers=auth_headers(),
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "MATERIAL_REQUIREMENT_NOT_FOUND"


def test_deleting_requirement_cascades_submission_metadata(api_client: TestClient) -> None:
    """Deleting a requirement should remove uploaded submission metadata."""

    order_id = create_service_order(api_client)
    requirement_id = str(generate_checklist(api_client, order_id)[0]["id"])
    create_response = api_client.post(
        f"/api/v1/service-orders/{order_id}/materials/submissions",
        json={
            "material_requirement_id": requirement_id,
            "filename": "legal-person-id-card.pdf",
            "content_type": "application/pdf",
            "file_size_bytes": 2048,
            "file_path": "materials/order/legal-person-id-card.pdf",
        },
        headers=auth_headers(),
    )
    assert create_response.status_code == 201

    delete_response = api_client.delete(
        f"/api/v1/service-orders/{order_id}/materials/requirements/{requirement_id}",
        headers=auth_headers(),
    )
    assert delete_response.status_code == 204

    async def count_submissions() -> int:
        async for session in app.dependency_overrides[get_db_session]():
            result = await session.execute(select(MaterialSubmission))
            return len(result.scalars().all())
        return -1

    import asyncio

    assert asyncio.run(count_submissions()) == 0

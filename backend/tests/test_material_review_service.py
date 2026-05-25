"""API tests for AI-assisted material pre-review."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime, timedelta, timezone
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
TEST_ENCRYPTION_KEY = "test-encryption-key"


@pytest.fixture
def api_client(tmp_path: Path) -> Iterator[TestClient]:
    """Create a TestClient bound to an isolated SQLite database."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'material-review.db'}"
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
        json={"name": "南京预审测试有限公司"},
        headers=auth_headers(),
    )
    assert response.status_code == 201
    return str(response.json()["id"])


def seed_catalog() -> dict[str, str]:
    """Seed one service catalog with material review rules."""

    async def seed() -> dict[str, str]:
        async for session in app.dependency_overrides[get_db_session]():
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
                        "required": True,
                        "accepted_file_types": ["pdf"],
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
    """Create a service order and return its id."""

    company_id = create_company(api_client)
    seeded = seed_catalog()
    response = api_client.post(
        "/api/v1/service-orders",
        json={
            "customer_company_id": company_id,
            "service_catalog_id": seeded["catalog_id"],
            "service_package_id": seeded["package_id"],
            "title": "工商注册预审工单",
        },
        headers=auth_headers(),
    )
    assert response.status_code == 201
    return str(response.json()["id"])


def generate_checklist(api_client: TestClient, order_id: str) -> list[dict[str, object]]:
    """Generate material requirements and return response rows."""

    response = api_client.post(
        f"/api/v1/service-orders/{order_id}/materials/checklist",
        headers=auth_headers(),
    )
    assert response.status_code == 201
    return response.json()


def create_submission(
    api_client: TestClient,
    order_id: str,
    requirement_id: str,
    filename: str,
    content_type: str,
    expires_at: str | None = None,
    file_size_bytes: int = 2048,
) -> dict[str, object]:
    """Create uploaded material metadata and return its response."""

    payload: dict[str, object] = {
        "material_requirement_id": requirement_id,
        "filename": filename,
        "content_type": content_type,
        "file_size_bytes": file_size_bytes,
        "file_path": f"materials/{order_id}/{filename}",
    }
    if expires_at is not None:
        payload["expires_at"] = expires_at
    response = api_client.post(
        f"/api/v1/service-orders/{order_id}/materials/submissions",
        json=payload,
        headers=auth_headers(),
    )
    assert response.status_code == 201
    return response.json()


def review_by_requirement(reviews: list[dict[str, object]]) -> dict[str, dict[str, object]]:
    """Index review responses by material requirement key."""

    indexed: dict[str, dict[str, object]] = {}
    for review in reviews:
        requirement = review["material_requirement"]
        assert isinstance(requirement, dict)
        indexed[str(requirement["key"])] = review
    return indexed


def test_run_review_marks_passed_and_missing_materials(api_client: TestClient) -> None:
    """Pre-review should pass submitted valid material and flag missing required material."""

    order_id = create_service_order(api_client)
    checklist = generate_checklist(api_client, order_id)
    id_card_requirement_id = str(checklist[0]["id"])
    create_submission(
        api_client,
        order_id,
        id_card_requirement_id,
        filename="legal-person-id-card.pdf",
        content_type="application/pdf",
    )

    response = api_client.post(
        f"/api/v1/service-orders/{order_id}/materials/reviews/run",
        headers=auth_headers(),
    )

    assert response.status_code == 201
    reviews = review_by_requirement(response.json())
    assert reviews["legal_person_id_card"]["ai_review_status"] == "passed"
    assert reviews["registered_address"]["ai_review_status"] == "missing"
    assert reviews["legal_person_id_card"]["human_review_status"] == "pending"
    assert reviews["registered_address"]["human_review_status"] == "pending"
    assert reviews["legal_person_id_card"]["review_metadata"]["is_ai_suggestion"] is True
    assert reviews["legal_person_id_card"]["review_metadata"][
        "requires_human_confirmation"
    ] is True


def test_run_review_flags_expired_material(api_client: TestClient) -> None:
    """Pre-review should flag expired submitted material."""

    order_id = create_service_order(api_client)
    requirement_id = str(generate_checklist(api_client, order_id)[0]["id"])
    expired_at = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    create_submission(
        api_client,
        order_id,
        requirement_id,
        filename="legal-person-id-card.pdf",
        content_type="application/pdf",
        expires_at=expired_at,
    )

    response = api_client.post(
        f"/api/v1/service-orders/{order_id}/materials/reviews/run",
        headers=auth_headers(),
    )

    assert response.status_code == 201
    reviews = review_by_requirement(response.json())
    review = reviews["legal_person_id_card"]
    assert review["ai_review_status"] == "expired"
    assert review["ai_findings"][0]["type"] == "expired"
    assert review["human_review_status"] == "pending"


def test_run_review_flags_format_abnormal_material(api_client: TestClient) -> None:
    """Pre-review should flag unsupported file types as format abnormalities."""

    order_id = create_service_order(api_client)
    requirement_id = str(generate_checklist(api_client, order_id)[0]["id"])
    create_submission(
        api_client,
        order_id,
        requirement_id,
        filename="legal-person-id-card.docx",
        content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )

    response = api_client.post(
        f"/api/v1/service-orders/{order_id}/materials/reviews/run",
        headers=auth_headers(),
    )

    assert response.status_code == 201
    review = review_by_requirement(response.json())["legal_person_id_card"]
    assert review["ai_review_status"] == "format_abnormal"
    assert review["ai_findings"][0]["accepted_file_types"] == ["jpg", "pdf"]
    assert review["human_review_status"] == "pending"


def test_list_reviews_returns_latest_review_results(api_client: TestClient) -> None:
    """Review results should be queryable after a review run."""

    order_id = create_service_order(api_client)
    requirement_id = str(generate_checklist(api_client, order_id)[0]["id"])
    create_submission(
        api_client,
        order_id,
        requirement_id,
        filename="legal-person-id-card.pdf",
        content_type="application/pdf",
    )

    run_response = api_client.post(
        f"/api/v1/service-orders/{order_id}/materials/reviews/run",
        headers=auth_headers(),
    )
    assert run_response.status_code == 201

    list_response = api_client.get(
        f"/api/v1/service-orders/{order_id}/materials/reviews",
        headers=auth_headers(),
    )

    assert list_response.status_code == 200
    listed = review_by_requirement(list_response.json())
    created = review_by_requirement(run_response.json())
    assert listed.keys() == created.keys()
    assert listed["legal_person_id_card"]["id"] == created["legal_person_id_card"]["id"]
    assert listed["legal_person_id_card"]["ai_review_status"] == "passed"
    assert listed["registered_address"]["ai_review_status"] == "missing"


def test_review_missing_service_order_returns_error_envelope(api_client: TestClient) -> None:
    """Missing service orders should use the platform error envelope."""

    response = api_client.post(
        "/api/v1/service-orders/missing-order/materials/reviews/run",
        headers=auth_headers(),
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "SERVICE_ORDER_NOT_FOUND"

"""API tests for CustomerCompany CRUD and nested Contact management."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.config import Settings, get_settings
from src.database import Base, get_db_session
from src.main import app

TEST_TOKEN = "b" * 32
TEST_ENCRYPTION_KEY = "test-encryption-key"


@pytest.fixture
def api_client(tmp_path: Path) -> Iterator[TestClient]:
    """Create a TestClient bound to an isolated SQLite database."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'api.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async def override_db_session() -> Iterator[object]:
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


def create_company_payload(name: str = "南京创业科技有限公司") -> dict[str, object]:
    """Return a valid CustomerCompany creation payload."""

    return {
        "name": name,
        "short_name": "创业科技",
        "unified_social_credit_code": "91320100MA1234567X",
        "legal_representative": "张三",
        "registered_address": "南京市建邺区某某路 1 号",
        "business_status": "active",
        "license_metadata": {"license_type": "有限责任公司"},
        "accounting_metadata": {"tax_type": "小规模纳税人"},
        "tags": ["初创", "科技"],
        "notes": "由销售李四 2026-05-24 录入",
    }


def create_contact_payload(name: str = "张三") -> dict[str, object]:
    """Return a valid Contact creation payload."""

    return {
        "name": name,
        "role": "法人",
        "phone": "13800138000",
        "email": "zhangsan@example.com",
        "wechat": "zhangsan_wx",
        "is_primary": True,
        "notes": "主要联系人",
    }


class TestCustomerCompanyCRUD:
    """Cover customer company create, list, get, update, delete."""

    def test_create_customer_company(self, api_client: TestClient) -> None:
        """POST /customer-companies creates a new company."""

        payload = create_company_payload()
        response = api_client.post(
            "/api/v1/customer-companies", json=payload, headers=auth_headers()
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == payload["name"]
        assert data["short_name"] == payload["short_name"]
        assert data["unified_social_credit_code"] == payload["unified_social_credit_code"]
        assert data["legal_representative"] == payload["legal_representative"]
        assert data["business_status"] == payload["business_status"]
        assert data["tags"] == payload["tags"]
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data
        assert data["contacts"] == []

    def test_list_customer_companies(self, api_client: TestClient) -> None:
        """GET /customer-companies returns paginated companies."""

        api_client.post(
            "/api/v1/customer-companies",
            json=create_company_payload("公司 A"),
            headers=auth_headers(),
        )
        api_client.post(
            "/api/v1/customer-companies",
            json=create_company_payload("公司 B"),
            headers=auth_headers(),
        )

        response = api_client.get("/api/v1/customer-companies", headers=auth_headers())
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 2
        assert data[0]["name"] == "公司 B"
        assert data[1]["name"] == "公司 A"

    def test_get_customer_company(self, api_client: TestClient) -> None:
        """GET /customer-companies/{id} returns one company."""

        create_resp = api_client.post(
            "/api/v1/customer-companies",
            json=create_company_payload(),
            headers=auth_headers(),
        )
        company_id = create_resp.json()["id"]

        response = api_client.get(
            f"/api/v1/customer-companies/{company_id}", headers=auth_headers()
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == company_id
        assert data["name"] == "南京创业科技有限公司"

    def test_get_customer_company_not_found(self, api_client: TestClient) -> None:
        """GET /customer-companies/{id} returns 404 for unknown id."""

        response = api_client.get(
            "/api/v1/customer-companies/non-existent-id", headers=auth_headers()
        )
        assert response.status_code == 404
        error = response.json()["error"]
        assert error["code"] == "CUSTOMER_COMPANY_NOT_FOUND"

    def test_create_customer_company_validation_error(
        self, api_client: TestClient
    ) -> None:
        """Invalid payloads use the unified validation error envelope."""

        response = api_client.post(
            "/api/v1/customer-companies",
            json={},
            headers=auth_headers(),
        )

        assert response.status_code == 400
        error = response.json()["error"]
        assert error["code"] == "VALIDATION_ERROR"
        assert error["message"] == "Request validation failed"
        assert error["detail"][0]["loc"] == ["body", "name"]

    def test_customer_company_routes_reject_missing_token(
        self, api_client: TestClient
    ) -> None:
        """Customer company routes require bearer auth."""

        response = api_client.get("/api/v1/customer-companies")

        assert response.status_code == 401
        assert response.json()["error"]["code"] == "AUTH_INVALID_TOKEN"

    def test_update_customer_company(self, api_client: TestClient) -> None:
        """PUT /customer-companies/{id} updates fields."""

        create_resp = api_client.post(
            "/api/v1/customer-companies",
            json=create_company_payload(),
            headers=auth_headers(),
        )
        company_id = create_resp.json()["id"]

        response = api_client.put(
            f"/api/v1/customer-companies/{company_id}",
            json={"name": "南京创业科技有限公司（已更名）", "tags": ["更名"]},
            headers=auth_headers(),
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "南京创业科技有限公司（已更名）"
        assert data["tags"] == ["更名"]

    def test_delete_customer_company(self, api_client: TestClient) -> None:
        """DELETE /customer-companies/{id} removes the company."""

        create_resp = api_client.post(
            "/api/v1/customer-companies",
            json=create_company_payload(),
            headers=auth_headers(),
        )
        company_id = create_resp.json()["id"]

        del_resp = api_client.delete(
            f"/api/v1/customer-companies/{company_id}", headers=auth_headers()
        )
        assert del_resp.status_code == 204

        get_resp = api_client.get(
            f"/api/v1/customer-companies/{company_id}", headers=auth_headers()
        )
        assert get_resp.status_code == 404


class TestContactManagement:
    """Cover nested contact create, update, delete."""

    def test_add_contact(self, api_client: TestClient) -> None:
        """POST /customer-companies/{id}/contacts adds a contact."""

        company_resp = api_client.post(
            "/api/v1/customer-companies",
            json=create_company_payload(),
            headers=auth_headers(),
        )
        company_id = company_resp.json()["id"]

        response = api_client.post(
            f"/api/v1/customer-companies/{company_id}/contacts",
            json=create_contact_payload(),
            headers=auth_headers(),
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "张三"
        assert data["company_id"] == company_id
        assert data["is_primary"] is True

    def test_update_contact(self, api_client: TestClient) -> None:
        """PUT /customer-companies/{id}/contacts/{contact_id} updates a contact."""

        company_resp = api_client.post(
            "/api/v1/customer-companies",
            json=create_company_payload(),
            headers=auth_headers(),
        )
        company_id = company_resp.json()["id"]

        contact_resp = api_client.post(
            f"/api/v1/customer-companies/{company_id}/contacts",
            json=create_contact_payload(),
            headers=auth_headers(),
        )
        contact_id = contact_resp.json()["id"]

        response = api_client.put(
            f"/api/v1/customer-companies/{company_id}/contacts/{contact_id}",
            json={"name": "张三丰", "phone": "13900139000"},
            headers=auth_headers(),
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "张三丰"
        assert data["phone"] == "13900139000"
        assert data["email"] == "zhangsan@example.com"

    def test_delete_contact(self, api_client: TestClient) -> None:
        """DELETE /customer-companies/{id}/contacts/{contact_id} removes a contact."""

        company_resp = api_client.post(
            "/api/v1/customer-companies",
            json=create_company_payload(),
            headers=auth_headers(),
        )
        company_id = company_resp.json()["id"]

        contact_resp = api_client.post(
            f"/api/v1/customer-companies/{company_id}/contacts",
            json=create_contact_payload(),
            headers=auth_headers(),
        )
        contact_id = contact_resp.json()["id"]

        del_resp = api_client.delete(
            f"/api/v1/customer-companies/{company_id}/contacts/{contact_id}",
            headers=auth_headers(),
        )
        assert del_resp.status_code == 204

        get_resp = api_client.get(
            f"/api/v1/customer-companies/{company_id}", headers=auth_headers()
        )
        assert get_resp.status_code == 200
        assert get_resp.json()["contacts"] == []

    def test_contact_not_found(self, api_client: TestClient) -> None:
        """Updating or deleting a non-existent contact returns 404."""

        company_resp = api_client.post(
            "/api/v1/customer-companies",
            json=create_company_payload(),
            headers=auth_headers(),
        )
        company_id = company_resp.json()["id"]

        response = api_client.put(
            f"/api/v1/customer-companies/{company_id}/contacts/no-such-contact",
            json={"name": "李四"},
            headers=auth_headers(),
        )
        assert response.status_code == 404
        assert response.json()["error"]["code"] == "CONTACT_NOT_FOUND"

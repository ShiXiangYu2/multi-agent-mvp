"""Customer company CRUD endpoints with nested contact management."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth import verify_token
from src.database import get_db_session
from src.schemas.customer_company import (
    ContactCreate,
    ContactRead,
    ContactUpdate,
    CustomerCompanyCreate,
    CustomerCompanyRead,
    CustomerCompanyUpdate,
)
from src.services.customer_company_service import CustomerCompanyService

router = APIRouter(
    prefix="/customer-companies",
    tags=["customer-companies"],
    dependencies=[Depends(verify_token)],
)


def get_customer_company_service(
    session: AsyncSession = Depends(get_db_session),
) -> CustomerCompanyService:
    """Return the CustomerCompany service dependency."""

    return CustomerCompanyService(session)


@router.post("", response_model=CustomerCompanyRead, status_code=201)
async def create_customer_company(
    payload: CustomerCompanyCreate,
    service: CustomerCompanyService = Depends(get_customer_company_service),
) -> CustomerCompanyRead:
    """Create a new customer company."""

    return CustomerCompanyRead.model_validate(await service.create_company(payload))


@router.get("", response_model=list[CustomerCompanyRead])
async def list_customer_companies(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: CustomerCompanyService = Depends(get_customer_company_service),
) -> list[CustomerCompanyRead]:
    """List customer companies with contacts."""

    companies = await service.list_companies(page=page, page_size=page_size)
    return [CustomerCompanyRead.model_validate(c) for c in companies]


@router.get("/{company_id}", response_model=CustomerCompanyRead)
async def get_customer_company(
    company_id: str,
    service: CustomerCompanyService = Depends(get_customer_company_service),
) -> CustomerCompanyRead:
    """Return one customer company with contacts."""

    return CustomerCompanyRead.model_validate(await service.get_company(company_id))


@router.put("/{company_id}", response_model=CustomerCompanyRead)
async def update_customer_company(
    company_id: str,
    payload: CustomerCompanyUpdate,
    service: CustomerCompanyService = Depends(get_customer_company_service),
) -> CustomerCompanyRead:
    """Update one customer company."""

    return CustomerCompanyRead.model_validate(
        await service.update_company(company_id, payload)
    )


@router.delete("/{company_id}", status_code=204)
async def delete_customer_company(
    company_id: str,
    service: CustomerCompanyService = Depends(get_customer_company_service),
) -> Response:
    """Delete one customer company (cascades to contacts)."""

    await service.delete_company(company_id)
    return Response(status_code=204)


@router.post("/{company_id}/contacts", response_model=ContactRead, status_code=201)
async def add_contact(
    company_id: str,
    payload: ContactCreate,
    service: CustomerCompanyService = Depends(get_customer_company_service),
) -> ContactRead:
    """Add a contact to a customer company."""

    return ContactRead.model_validate(await service.add_contact(company_id, payload))


@router.put("/{company_id}/contacts/{contact_id}", response_model=ContactRead)
async def update_contact(
    company_id: str,
    contact_id: str,
    payload: ContactUpdate,
    service: CustomerCompanyService = Depends(get_customer_company_service),
) -> ContactRead:
    """Update a contact."""

    return ContactRead.model_validate(
        await service.update_contact(company_id, contact_id, payload)
    )


@router.delete("/{company_id}/contacts/{contact_id}", status_code=204)
async def delete_contact(
    company_id: str,
    contact_id: str,
    service: CustomerCompanyService = Depends(get_customer_company_service),
) -> Response:
    """Delete a contact."""

    await service.delete_contact(company_id, contact_id)
    return Response(status_code=204)

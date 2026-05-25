"""Service layer for CustomerCompany and Contact persistence."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.api.errors import ErrorCode, PlatformException
from src.models import Contact, CustomerCompany
from src.schemas.customer_company import (
    ContactCreate,
    ContactUpdate,
    CustomerCompanyCreate,
    CustomerCompanyUpdate,
)


class CustomerCompanyService:
    """Coordinate CustomerCompany and Contact CRUD operations."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def _load_company_with_contacts(self, company_id: str) -> CustomerCompany:
        """Eager-load contacts for a company after mutation."""

        result = await self.session.execute(
            select(CustomerCompany)
            .options(selectinload(CustomerCompany.contacts))
            .where(CustomerCompany.id == company_id)
        )
        return result.scalar_one()

    async def create_company(self, payload: CustomerCompanyCreate) -> CustomerCompany:
        """Create and persist a CustomerCompany."""

        company_data = payload.model_dump()
        company_data.setdefault("tenant_id", "default")
        company = CustomerCompany(**company_data)
        self.session.add(company)
        await self.session.commit()
        await self.session.refresh(company)
        return await self._load_company_with_contacts(company.id)

    async def list_companies(
        self, page: int = 1, page_size: int = 20
    ) -> list[CustomerCompany]:
        """List customer companies with contacts eagerly loaded."""

        offset = (page - 1) * page_size
        result = await self.session.execute(
            select(CustomerCompany)
            .options(selectinload(CustomerCompany.contacts))
            .order_by(CustomerCompany.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        return list(result.scalars().all())

    async def get_company(self, company_id: str) -> CustomerCompany:
        """Return a CustomerCompany by id or raise a platform 404."""

        result = await self.session.execute(
            select(CustomerCompany)
            .options(selectinload(CustomerCompany.contacts))
            .where(CustomerCompany.id == company_id)
        )
        company = result.scalar_one_or_none()
        if company is None:
            raise PlatformException(
                code=ErrorCode.CUSTOMER_COMPANY_NOT_FOUND,
                message="Customer company not found",
                status_code=404,
                detail=company_id,
            )
        return company

    async def update_company(
        self, company_id: str, payload: CustomerCompanyUpdate
    ) -> CustomerCompany:
        """Update a CustomerCompany by id."""

        company = await self.get_company(company_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(company, field, value)
        await self.session.commit()
        await self.session.refresh(company)
        return await self._load_company_with_contacts(company.id)

    async def delete_company(self, company_id: str) -> None:
        """Delete a CustomerCompany by id (cascades to contacts)."""

        company = await self.get_company(company_id)
        await self.session.delete(company)
        await self.session.commit()

    async def add_contact(
        self, company_id: str, payload: ContactCreate
    ) -> Contact:
        """Add a Contact to a CustomerCompany."""

        await self.get_company(company_id)
        contact = Contact(company_id=company_id, **payload.model_dump())
        self.session.add(contact)
        await self.session.commit()
        await self.session.refresh(contact)
        return contact

    async def update_contact(
        self, company_id: str, contact_id: str, payload: ContactUpdate
    ) -> Contact:
        """Update a Contact by id."""

        await self.get_company(company_id)
        contact = await self.session.get(Contact, contact_id)
        if contact is None or contact.company_id != company_id:
            raise PlatformException(
                code=ErrorCode.CONTACT_NOT_FOUND,
                message="Contact not found",
                status_code=404,
                detail=contact_id,
            )
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(contact, field, value)
        await self.session.commit()
        await self.session.refresh(contact)
        return contact

    async def delete_contact(self, company_id: str, contact_id: str) -> None:
        """Delete a Contact by id."""

        await self.get_company(company_id)
        contact = await self.session.get(Contact, contact_id)
        if contact is None or contact.company_id != company_id:
            raise PlatformException(
                code=ErrorCode.CONTACT_NOT_FOUND,
                message="Contact not found",
                status_code=404,
                detail=contact_id,
            )
        await self.session.delete(contact)
        await self.session.commit()

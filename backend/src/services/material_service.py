"""Service layer for service order material requirements and submissions."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.api.errors import ErrorCode, PlatformException
from src.models import MaterialRequirement, MaterialSubmission, ServiceOrder
from src.schemas.material import (
    MaterialRequirementCreate,
    MaterialRequirementUpdate,
    MaterialSubmissionCreate,
    MaterialSubmissionUpdate,
)


class MaterialService:
    """Coordinate material checklist and upload metadata persistence."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def generate_checklist(self, service_order_id: str) -> list[MaterialRequirement]:
        """Generate order material requirements from the service catalog template."""

        order = await self._get_service_order(service_order_id)
        if order.material_requirements:
            return list(order.material_requirements)

        requirements: list[MaterialRequirement] = []
        for index, item in enumerate(order.service_catalog.material_template):
            requirement = MaterialRequirement(
                service_catalog_id=order.service_catalog_id,
                service_order_id=order.id,
                key=str(item.get("key") or f"material_{index + 1}"),
                name=str(item.get("name") or item.get("title") or f"材料 {index + 1}"),
                description=self._optional_string(item.get("description")),
                material_type=str(item.get("material_type") or "document"),
                is_required=bool(item.get("is_required", item.get("required", True))),
                sort_order=int(item.get("sort_order", index)),
                accepted_file_types=list(item.get("accepted_file_types", [])),
                validation_rules=dict(item.get("validation_rules", {})),
                example_files=list(item.get("example_files", [])),
                source="template",
            )
            self.session.add(requirement)
            requirements.append(requirement)

        await self.session.commit()
        return await self.list_requirements(service_order_id)

    async def list_requirements(self, service_order_id: str) -> list[MaterialRequirement]:
        """List material requirements for a service order."""

        await self._get_service_order(service_order_id)
        result = await self.session.execute(
            select(MaterialRequirement)
            .where(MaterialRequirement.service_order_id == service_order_id)
            .order_by(MaterialRequirement.sort_order.asc(), MaterialRequirement.created_at.asc())
        )
        return list(result.scalars().all())

    async def create_requirement(
        self,
        service_order_id: str,
        payload: MaterialRequirementCreate,
    ) -> MaterialRequirement:
        """Create a manual material requirement for a service order."""

        order = await self._get_service_order(service_order_id)
        requirement = MaterialRequirement(
            service_catalog_id=order.service_catalog_id,
            service_order_id=order.id,
            **payload.model_dump(),
        )
        self.session.add(requirement)
        await self.session.commit()
        await self.session.refresh(requirement)
        return requirement

    async def update_requirement(
        self,
        service_order_id: str,
        requirement_id: str,
        payload: MaterialRequirementUpdate,
    ) -> MaterialRequirement:
        """Update a material requirement by id."""

        requirement = await self._get_requirement(service_order_id, requirement_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(requirement, field, value)
        await self.session.commit()
        await self.session.refresh(requirement)
        return requirement

    async def delete_requirement(self, service_order_id: str, requirement_id: str) -> None:
        """Delete a material requirement and cascade to submissions."""

        requirement = await self._get_requirement(service_order_id, requirement_id)
        await self.session.delete(requirement)
        await self.session.commit()

    async def create_submission(
        self,
        service_order_id: str,
        payload: MaterialSubmissionCreate,
    ) -> MaterialSubmission:
        """Create uploaded material metadata for a service order."""

        requirement = await self._get_requirement(
            service_order_id,
            payload.material_requirement_id,
        )
        submission_data = payload.model_dump(exclude={"material_requirement_id"})
        if submission_data.get("submitted_at") is None:
            submission_data["submitted_at"] = datetime.now(timezone.utc)
        submission = MaterialSubmission(
            service_order_id=service_order_id,
            material_requirement_id=requirement.id,
            **submission_data,
        )
        self.session.add(submission)
        await self.session.commit()
        return await self._get_submission(service_order_id, submission.id)

    async def list_all_submissions(
        self,
        page: int = 1,
        page_size: int = 50,
        ai_review_status: str | None = None,
        human_review_status: str | None = None,
    ) -> list[MaterialSubmission]:
        """List material submissions across all service orders with optional status filters."""

        query = (
            select(MaterialSubmission)
            .options(selectinload(MaterialSubmission.material_requirement))
            .order_by(MaterialSubmission.submitted_at.desc())
        )
        if ai_review_status:
            query = query.where(MaterialSubmission.ai_review_status == ai_review_status)
        if human_review_status:
            query = query.where(MaterialSubmission.human_review_status == human_review_status)
        offset = (page - 1) * page_size
        result = await self.session.execute(query.offset(offset).limit(page_size))
        return list(result.scalars().all())

    async def list_submissions(self, service_order_id: str) -> list[MaterialSubmission]:
        """List uploaded material metadata for a service order."""

        await self._get_service_order(service_order_id)
        result = await self.session.execute(
            select(MaterialSubmission)
            .options(selectinload(MaterialSubmission.material_requirement))
            .where(MaterialSubmission.service_order_id == service_order_id)
            .order_by(MaterialSubmission.submitted_at.desc())
        )
        return list(result.scalars().all())

    async def update_submission(
        self,
        service_order_id: str,
        submission_id: str,
        payload: MaterialSubmissionUpdate,
    ) -> MaterialSubmission:
        """Update uploaded material metadata by id."""

        submission = await self._get_submission(service_order_id, submission_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(submission, field, value)
        await self.session.commit()
        return await self._get_submission(service_order_id, submission.id)

    async def delete_submission(self, service_order_id: str, submission_id: str) -> None:
        """Delete uploaded material metadata by id."""

        submission = await self._get_submission(service_order_id, submission_id)
        await self.session.delete(submission)
        await self.session.commit()

    async def _get_service_order(self, service_order_id: str) -> ServiceOrder:
        """Return a service order with material context or raise a platform 404."""

        result = await self.session.execute(
            select(ServiceOrder)
            .options(
                selectinload(ServiceOrder.service_catalog),
                selectinload(ServiceOrder.material_requirements),
            )
            .where(ServiceOrder.id == service_order_id)
        )
        order = result.scalar_one_or_none()
        if order is None:
            raise PlatformException(
                code=ErrorCode.SERVICE_ORDER_NOT_FOUND,
                message="Service order not found",
                status_code=404,
                detail=service_order_id,
            )
        return order

    async def _get_requirement(
        self,
        service_order_id: str,
        requirement_id: str,
    ) -> MaterialRequirement:
        """Return an order material requirement or raise a platform 404."""

        await self._get_service_order(service_order_id)
        requirement = await self.session.get(MaterialRequirement, requirement_id)
        if requirement is None or requirement.service_order_id != service_order_id:
            raise PlatformException(
                code=ErrorCode.MATERIAL_REQUIREMENT_NOT_FOUND,
                message="Material requirement not found",
                status_code=404,
                detail=requirement_id,
            )
        return requirement

    async def _get_submission(
        self,
        service_order_id: str,
        submission_id: str,
    ) -> MaterialSubmission:
        """Return uploaded material metadata or raise a platform 404."""

        await self._get_service_order(service_order_id)
        result = await self.session.execute(
            select(MaterialSubmission)
            .options(selectinload(MaterialSubmission.material_requirement))
            .where(MaterialSubmission.id == submission_id)
        )
        submission = result.scalar_one_or_none()
        if submission is None or submission.service_order_id != service_order_id:
            raise PlatformException(
                code=ErrorCode.MATERIAL_SUBMISSION_NOT_FOUND,
                message="Material submission not found",
                status_code=404,
                detail=submission_id,
            )
        return submission

    def _optional_string(self, value: Any) -> str | None:
        """Convert optional template values into strings."""

        if value is None:
            return None
        return str(value)

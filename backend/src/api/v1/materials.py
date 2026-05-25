"""Material checklist and upload metadata endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth import verify_token
from src.database import get_db_session
from src.schemas.material import (
    ChecklistReviewRead,
    MaterialRequirementCreate,
    MaterialRequirementRead,
    MaterialRequirementUpdate,
    MaterialSubmissionCreate,
    MaterialSubmissionRead,
    MaterialSubmissionUpdate,
)
from src.services.material_review_service import MaterialReviewService
from src.services.material_service import MaterialService

router = APIRouter(
    prefix="/service-orders/{service_order_id}/materials",
    tags=["materials"],
    dependencies=[Depends(verify_token)],
)


def get_material_service(
    session: AsyncSession = Depends(get_db_session),
) -> MaterialService:
    """Return the material service dependency."""

    return MaterialService(session)


def get_material_review_service(
    session: AsyncSession = Depends(get_db_session),
) -> MaterialReviewService:
    """Return the material review service dependency."""

    return MaterialReviewService(session)


@router.post("/checklist", response_model=list[MaterialRequirementRead], status_code=201)
async def generate_material_checklist(
    service_order_id: str,
    service: MaterialService = Depends(get_material_service),
) -> list[MaterialRequirementRead]:
    """Generate a material checklist for one service order."""

    requirements = await service.generate_checklist(service_order_id)
    return [MaterialRequirementRead.model_validate(item) for item in requirements]


@router.get("/requirements", response_model=list[MaterialRequirementRead])
async def list_material_requirements(
    service_order_id: str,
    service: MaterialService = Depends(get_material_service),
) -> list[MaterialRequirementRead]:
    """List material requirements for one service order."""

    requirements = await service.list_requirements(service_order_id)
    return [MaterialRequirementRead.model_validate(item) for item in requirements]


@router.post("/requirements", response_model=MaterialRequirementRead, status_code=201)
async def create_material_requirement(
    service_order_id: str,
    payload: MaterialRequirementCreate,
    service: MaterialService = Depends(get_material_service),
) -> MaterialRequirementRead:
    """Create a manual material requirement for one service order."""

    return MaterialRequirementRead.model_validate(
        await service.create_requirement(service_order_id, payload)
    )


@router.put("/requirements/{requirement_id}", response_model=MaterialRequirementRead)
async def update_material_requirement(
    service_order_id: str,
    requirement_id: str,
    payload: MaterialRequirementUpdate,
    service: MaterialService = Depends(get_material_service),
) -> MaterialRequirementRead:
    """Update a material requirement."""

    return MaterialRequirementRead.model_validate(
        await service.update_requirement(service_order_id, requirement_id, payload)
    )


@router.delete("/requirements/{requirement_id}", status_code=204)
async def delete_material_requirement(
    service_order_id: str,
    requirement_id: str,
    service: MaterialService = Depends(get_material_service),
) -> Response:
    """Delete a material requirement and its submissions."""

    await service.delete_requirement(service_order_id, requirement_id)
    return Response(status_code=204)


@router.post("/submissions", response_model=MaterialSubmissionRead, status_code=201)
async def create_material_submission(
    service_order_id: str,
    payload: MaterialSubmissionCreate,
    service: MaterialService = Depends(get_material_service),
) -> MaterialSubmissionRead:
    """Create uploaded material metadata for one service order."""

    return MaterialSubmissionRead.model_validate(
        await service.create_submission(service_order_id, payload)
    )


@router.get("/submissions", response_model=list[MaterialSubmissionRead])
async def list_material_submissions(
    service_order_id: str,
    service: MaterialService = Depends(get_material_service),
) -> list[MaterialSubmissionRead]:
    """List uploaded material metadata for one service order."""

    submissions = await service.list_submissions(service_order_id)
    return [MaterialSubmissionRead.model_validate(item) for item in submissions]


@router.put("/submissions/{submission_id}", response_model=MaterialSubmissionRead)
async def update_material_submission(
    service_order_id: str,
    submission_id: str,
    payload: MaterialSubmissionUpdate,
    service: MaterialService = Depends(get_material_service),
) -> MaterialSubmissionRead:
    """Update uploaded material metadata."""

    return MaterialSubmissionRead.model_validate(
        await service.update_submission(service_order_id, submission_id, payload)
    )


@router.delete("/submissions/{submission_id}", status_code=204)
async def delete_material_submission(
    service_order_id: str,
    submission_id: str,
    service: MaterialService = Depends(get_material_service),
) -> Response:
    """Delete uploaded material metadata."""

    await service.delete_submission(service_order_id, submission_id)
    return Response(status_code=204)


@router.post("/reviews/run", response_model=list[ChecklistReviewRead], status_code=201)
async def run_material_reviews(
    service_order_id: str,
    service: MaterialReviewService = Depends(get_material_review_service),
) -> list[ChecklistReviewRead]:
    """Run AI-assisted material pre-review for one service order."""

    reviews = await service.run_review(service_order_id)
    return [ChecklistReviewRead.model_validate(item) for item in reviews]


@router.get("/reviews", response_model=list[ChecklistReviewRead])
async def list_material_reviews(
    service_order_id: str,
    service: MaterialReviewService = Depends(get_material_review_service),
) -> list[ChecklistReviewRead]:
    """List AI-assisted material pre-review results for one service order."""

    reviews = await service.list_reviews(service_order_id)
    return [ChecklistReviewRead.model_validate(item) for item in reviews]

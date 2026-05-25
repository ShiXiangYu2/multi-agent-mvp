"""Service order report endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth import verify_token
from src.database import get_db_session
from src.schemas.reporting import FinancialReportRead, ReportGenerateRequest
from src.services.report_generation_service import ReportGenerationService

router = APIRouter(
    prefix="/service-orders/{service_order_id}/reports",
    tags=["reports"],
    dependencies=[Depends(verify_token)],
)


def get_report_generation_service(
    session: AsyncSession = Depends(get_db_session),
) -> ReportGenerationService:
    """Return the report generation service dependency."""

    return ReportGenerationService(session)


@router.post("", response_model=FinancialReportRead, status_code=201)
async def generate_report(
    service_order_id: str,
    payload: ReportGenerateRequest,
    service: ReportGenerationService = Depends(get_report_generation_service),
) -> FinancialReportRead:
    """Generate a monthly financial or service delivery report draft."""

    return FinancialReportRead.model_validate(
        await service.generate_report(service_order_id, payload)
    )


@router.get("", response_model=list[FinancialReportRead])
async def list_reports(
    service_order_id: str,
    service: ReportGenerationService = Depends(get_report_generation_service),
) -> list[FinancialReportRead]:
    """List report drafts for one service order."""

    reports = await service.list_reports(service_order_id)
    return [FinancialReportRead.model_validate(report) for report in reports]

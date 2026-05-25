"""Report generation service for business-service orders."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.api.errors import ErrorCode, PlatformException
from src.models import FinancialReport, MaterialSubmission, ServiceCatalog, ServiceOrder
from src.models.financial_report import REPORT_STATUS_PENDING_REVIEW
from src.models.service_task import SERVICE_TASK_STATUS_BLOCKED, SERVICE_TASK_STATUS_COMPLETED
from src.schemas.reporting import ReportGenerateRequest


class ReportGenerationService:
    """Generate monthly financial and service delivery report drafts."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def generate_report(
        self,
        service_order_id: str,
        payload: ReportGenerateRequest,
    ) -> FinancialReport:
        """Generate and persist a report draft for one service order."""

        if payload.period_end < payload.period_start:
            raise PlatformException(
                code=ErrorCode.VALIDATION_ERROR,
                message="Invalid report period",
                status_code=400,
                detail="period_end must be greater than or equal to period_start",
            )

        order = await self._get_service_order(service_order_id)
        computed_metrics = self._compute_metrics(order)
        computed_metrics.update(payload.metrics)
        report = FinancialReport(
            customer_company_id=order.customer_company_id,
            service_order_id=order.id,
            report_type=payload.report_type,
            period_start=payload.period_start,
            period_end=payload.period_end,
            title=payload.title or self._default_title(order, payload.report_type),
            status=REPORT_STATUS_PENDING_REVIEW,
            summary=None,
            ai_draft_summary=self._build_ai_draft_summary(order, payload, computed_metrics),
            risk_notes=self._build_risk_notes(order, computed_metrics),
            metrics=computed_metrics,
            total_revenue_cents=payload.total_revenue_cents,
            total_expense_cents=payload.total_expense_cents,
            visible_to_customer=False,
            human_confirmed=False,
        )
        self.session.add(report)
        await self.session.commit()
        await self.session.refresh(report)
        return report

    async def list_reports(self, service_order_id: str) -> list[FinancialReport]:
        """List report drafts for one service order."""

        await self._get_service_order(service_order_id)
        result = await self.session.execute(
            select(FinancialReport)
            .where(FinancialReport.service_order_id == service_order_id)
            .order_by(FinancialReport.created_at.desc())
        )
        return list(result.scalars().all())

    async def _get_service_order(self, service_order_id: str) -> ServiceOrder:
        """Return a service order with report generation context or raise 404."""

        result = await self.session.execute(
            select(ServiceOrder)
            .options(
                selectinload(ServiceOrder.customer_company),
                selectinload(ServiceOrder.service_catalog).selectinload(ServiceCatalog.packages),
                selectinload(ServiceOrder.service_package),
                selectinload(ServiceOrder.tasks),
                selectinload(ServiceOrder.material_requirements),
                selectinload(ServiceOrder.material_submissions),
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

    def _compute_metrics(self, order: ServiceOrder) -> dict[str, int | str]:
        """Compute stable delivery metrics for report drafts."""

        required_materials = [item for item in order.material_requirements if item.is_required]
        submitted_requirement_ids = {
            submission.material_requirement_id
            for submission in order.material_submissions
            if self._is_active_submission(submission)
        }
        missing_required_materials = [
            item for item in required_materials if item.id not in submitted_requirement_ids
        ]
        completed_tasks = [
            task for task in order.tasks if task.status == SERVICE_TASK_STATUS_COMPLETED
        ]
        blocked_tasks = [task for task in order.tasks if task.status == SERVICE_TASK_STATUS_BLOCKED]
        return {
            "service_order_status": order.status,
            "total_tasks": len(order.tasks),
            "completed_tasks": len(completed_tasks),
            "blocked_tasks": len(blocked_tasks),
            "required_materials": len(required_materials),
            "submitted_materials": len(submitted_requirement_ids),
            "missing_required_materials": len(missing_required_materials),
        }

    def _build_ai_draft_summary(
        self,
        order: ServiceOrder,
        payload: ReportGenerateRequest,
        metrics: dict[str, int | str],
    ) -> str:
        """Build an AI draft report summary that requires human confirmation."""

        report_label = (
            "monthly financial report"
            if payload.report_type == "monthly_financial"
            else "service delivery report"
        )
        return (
            f"AI draft {report_label}: service order '{order.title}' is currently "
            f"{order.status}. Completed tasks {metrics['completed_tasks']}/"
            f"{metrics['total_tasks']}. Materials submitted {metrics['submitted_materials']}/"
            f"{metrics['required_materials']}. Revenue {payload.total_revenue_cents} cents, "
            f"expense {payload.total_expense_cents} cents. Human confirmation is required "
            "before this report becomes customer-visible."
        )

    def _build_risk_notes(
        self,
        order: ServiceOrder,
        metrics: dict[str, int | str],
    ) -> list[str]:
        """Build report risk notes from order state."""

        risk_notes: list[str] = []
        if int(metrics["missing_required_materials"]) > 0:
            risk_notes.append("Required materials are still missing.")
        if int(metrics["blocked_tasks"]) > 0:
            risk_notes.append("At least one service task is blocked.")
        due_at = self._as_utc(order.due_at)
        if due_at is not None and due_at < datetime.now(timezone.utc):
            risk_notes.append("Service order due date has passed.")
        return risk_notes

    def _default_title(self, order: ServiceOrder, report_type: str) -> str:
        """Return a default title for a generated report."""

        label = "Monthly report" if report_type == "monthly_financial" else "Delivery report"
        return f"{label}: {order.title}"

    def _is_active_submission(self, submission: MaterialSubmission) -> bool:
        """Return whether a submission should count as present."""

        return submission.status != "missing"

    def _as_utc(self, value: datetime | None) -> datetime | None:
        """Normalize database datetimes for UTC comparisons."""

        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)

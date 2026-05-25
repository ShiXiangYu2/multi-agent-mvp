"""AI-assisted material pre-review service."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.ai.business_service_prompts import build_material_review_policy_metadata
from src.api.errors import ErrorCode, PlatformException
from src.models import ChecklistReview, MaterialRequirement, MaterialSubmission, ServiceOrder
from src.models.checklist_review import (
    AI_REVIEW_STATUS_EXPIRED,
    AI_REVIEW_STATUS_FORMAT_ABNORMAL,
    AI_REVIEW_STATUS_MISSING,
    AI_REVIEW_STATUS_PASSED,
    HUMAN_REVIEW_STATUS_PENDING,
)
from src.models.material_submission import MATERIAL_SUBMISSION_STATUS_AI_REVIEWED


class MaterialReviewService:
    """Generate AI suggestion records for order material submissions."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def run_review(self, service_order_id: str) -> list[ChecklistReview]:
        """Run material pre-review for a service order and persist review records."""

        order = await self._get_service_order(service_order_id)
        requirements = sorted(order.material_requirements, key=lambda item: item.sort_order)
        submissions_by_requirement = self._group_submissions(order.material_submissions)

        await self.session.execute(
            delete(ChecklistReview).where(ChecklistReview.service_order_id == service_order_id)
        )

        reviews: list[ChecklistReview] = []
        for requirement in requirements:
            submissions = submissions_by_requirement.get(requirement.id, [])
            if not submissions:
                if requirement.is_required:
                    reviews.append(self._build_missing_review(order, requirement))
                continue

            for submission in submissions:
                review = self._build_submission_review(order, requirement, submission)
                submission.status = MATERIAL_SUBMISSION_STATUS_AI_REVIEWED
                reviews.append(review)

        self.session.add_all(reviews)
        await self.session.commit()
        return await self.list_reviews(service_order_id)

    async def list_reviews(self, service_order_id: str) -> list[ChecklistReview]:
        """List material pre-review results for a service order."""

        await self._get_service_order(service_order_id)
        result = await self.session.execute(
            select(ChecklistReview)
            .options(
                selectinload(ChecklistReview.material_requirement),
                selectinload(ChecklistReview.material_submission).selectinload(
                    MaterialSubmission.material_requirement
                ),
            )
            .where(ChecklistReview.service_order_id == service_order_id)
            .order_by(ChecklistReview.created_at.asc())
        )
        return list(result.scalars().all())

    async def _get_service_order(self, service_order_id: str) -> ServiceOrder:
        """Return a service order with material review context or raise 404."""

        result = await self.session.execute(
            select(ServiceOrder)
            .options(
                selectinload(ServiceOrder.service_catalog),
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

    def _group_submissions(
        self,
        submissions: list[MaterialSubmission],
    ) -> dict[str, list[MaterialSubmission]]:
        """Group submissions by material requirement id."""

        grouped: dict[str, list[MaterialSubmission]] = {}
        for submission in submissions:
            grouped.setdefault(submission.material_requirement_id, []).append(submission)
        return grouped

    def _build_missing_review(
        self,
        order: ServiceOrder,
        requirement: MaterialRequirement,
    ) -> ChecklistReview:
        """Build an AI suggestion for a missing required material."""

        finding = {
            "type": AI_REVIEW_STATUS_MISSING,
            "severity": "high",
            "message": f"Required material '{requirement.name}' has not been submitted.",
        }
        return self._build_review(
            order=order,
            requirement=requirement,
            submission=None,
            status=AI_REVIEW_STATUS_MISSING,
            confidence=0.95,
            findings=[finding],
            suggestion="AI 建议：请补充该必需材料，负责人复核后再进入下一节点。",
        )

    def _build_submission_review(
        self,
        order: ServiceOrder,
        requirement: MaterialRequirement,
        submission: MaterialSubmission,
    ) -> ChecklistReview:
        """Build an AI suggestion for one uploaded material submission."""

        findings = self._inspect_submission(requirement, submission)
        if findings:
            status = str(findings[0]["type"])
            confidence = 0.9 if status == AI_REVIEW_STATUS_EXPIRED else 0.86
            suggestion = "AI 建议：材料存在异常，请人工复核并按需要求客户重新提交。"
            return self._build_review(
                order=order,
                requirement=requirement,
                submission=submission,
                status=status,
                confidence=confidence,
                findings=findings,
                suggestion=suggestion,
            )

        return self._build_review(
            order=order,
            requirement=requirement,
            submission=submission,
            status=AI_REVIEW_STATUS_PASSED,
            confidence=0.82,
            findings=[
                {
                    "type": AI_REVIEW_STATUS_PASSED,
                    "severity": "info",
                    "message": "Material metadata matches the current checklist rules.",
                }
            ],
            suggestion="AI 建议：材料元数据初步通过，仍需负责人进行人工确认。",
        )

    def _inspect_submission(
        self,
        requirement: MaterialRequirement,
        submission: MaterialSubmission,
    ) -> list[dict[str, Any]]:
        """Return detected submission abnormalities."""

        findings: list[dict[str, Any]] = []
        now = datetime.now(timezone.utc)
        expires_at = self._as_utc(submission.expires_at)
        if expires_at is not None and expires_at < now:
            findings.append(
                {
                    "type": AI_REVIEW_STATUS_EXPIRED,
                    "severity": "high",
                    "message": f"Material '{submission.filename}' is expired.",
                    "expires_at": expires_at.isoformat(),
                }
            )

        file_type = self._extract_file_type(submission)
        accepted_types = self._normalize_file_types(requirement.accepted_file_types)
        if accepted_types and file_type not in accepted_types:
            findings.append(
                {
                    "type": AI_REVIEW_STATUS_FORMAT_ABNORMAL,
                    "severity": "medium",
                    "message": (
                        f"Material '{submission.filename}' file type '{file_type}' "
                        "does not match accepted types."
                    ),
                    "accepted_file_types": sorted(accepted_types),
                    "detected_file_type": file_type,
                }
            )

        if submission.file_size_bytes <= 0:
            findings.append(
                {
                    "type": AI_REVIEW_STATUS_FORMAT_ABNORMAL,
                    "severity": "medium",
                    "message": f"Material '{submission.filename}' has invalid file size.",
                    "file_size_bytes": submission.file_size_bytes,
                }
            )

        return findings

    def _build_review(
        self,
        order: ServiceOrder,
        requirement: MaterialRequirement,
        submission: MaterialSubmission | None,
        status: str,
        confidence: float,
        findings: list[dict[str, Any]],
        suggestion: str,
    ) -> ChecklistReview:
        """Build a ChecklistReview ORM object with required AI boundaries."""

        metadata = build_material_review_policy_metadata(order.service_catalog.service_type)
        metadata.update(
            {
                "source": "rule_based_ai_pre_review",
                "material_requirement_key": requirement.key,
            }
        )
        return ChecklistReview(
            service_order_id=order.id,
            material_requirement_id=requirement.id,
            material_submission_id=submission.id if submission is not None else None,
            ai_review_status=status,
            ai_confidence=confidence,
            ai_findings=findings,
            ai_suggestion=suggestion,
            human_review_status=HUMAN_REVIEW_STATUS_PENDING,
            reviewed_at=datetime.now(timezone.utc),
            review_metadata=metadata,
        )

    def _extract_file_type(self, submission: MaterialSubmission) -> str:
        """Extract a normalized file type from submission metadata."""

        suffix = Path(submission.filename).suffix.lower().lstrip(".")
        if suffix:
            return "jpg" if suffix == "jpeg" else suffix
        if "/" in submission.content_type:
            token = submission.content_type.rsplit("/", maxsplit=1)[-1].lower()
            return "jpg" if token == "jpeg" else token
        return submission.content_type.lower()

    def _as_utc(self, value: datetime | None) -> datetime | None:
        """Normalize database datetimes for UTC comparisons."""

        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)

    def _normalize_file_types(self, file_types: list[str]) -> set[str]:
        """Normalize accepted file type tokens for comparison."""

        normalized: set[str] = set()
        for file_type in file_types:
            token = file_type.lower().strip().lstrip(".")
            if "/" in token:
                token = token.rsplit("/", maxsplit=1)[-1]
            if token == "jpeg":
                token = "jpg"
            if token:
                normalized.add(token)
        return normalized

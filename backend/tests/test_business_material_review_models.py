"""Tests for business material requirement, submission, and checklist review models."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

import pytest
from sqlalchemy import inspect, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import selectinload

from src.database import Base
from src.models import (
    SUPPORTED_AI_REVIEW_STATUSES,
    SUPPORTED_HUMAN_REVIEW_STATUSES,
    SUPPORTED_MATERIAL_REQUIREMENT_SOURCES,
    SUPPORTED_MATERIAL_SUBMISSION_STATUSES,
    ChecklistReview,
    CustomerCompany,
    MaterialRequirement,
    MaterialSubmission,
    ServiceCatalog,
    ServiceOrder,
)


@pytest.mark.asyncio
async def test_material_review_tables_are_registered(tmp_path: Path) -> None:
    """Base metadata should create material requirement, submission, and review tables."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'material-review.db'}"
    engine = create_async_engine(database_url)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
        tables = await connection.run_sync(
            lambda sync_connection: inspect(sync_connection).get_table_names()
        )

    await engine.dispose()
    assert {
        "material_requirements",
        "material_submissions",
        "checklist_reviews",
    }.issubset(set(tables))


@pytest.mark.asyncio
async def test_material_requirement_submission_and_review_relationships(tmp_path: Path) -> None:
    """Material rows should link to service catalog, service order, submission, and review."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'material-relations.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    expires_at = datetime(2026, 12, 31, 23, 59, tzinfo=timezone.utc)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        catalog = ServiceCatalog(service_type="business_registration", name="工商注册", priority="P0")
        order = ServiceOrder(
            tenant_id="tenant_001",
            customer_company=CustomerCompany(tenant_id="tenant_001", name="南京星河企服有限公司"),
            service_catalog=catalog,
            order_no="SO-20260524-101",
            title="工商注册材料预审",
        )
        requirement = MaterialRequirement(
            service_catalog=catalog,
            service_order=order,
            key="legal_person_id_card",
            name="法人身份证",
            material_type="identity_document",
            accepted_file_types=["pdf", "jpg", "png"],
            validation_rules={"expires_after_days": 180, "requires_front_back": True},
            example_files=["legal_person_id_card_example.pdf"],
            source="template",
        )
        submission = MaterialSubmission(
            service_order=order,
            material_requirement=requirement,
            submitted_by="contact_001",
            filename="legal-person-id-card.pdf",
            content_type="application/pdf",
            file_size_bytes=2048,
            file_path="materials/SO-20260524-101/legal-person-id-card.pdf",
            checksum="sha256:abc",
            expires_at=expires_at,
            submission_metadata={"uploaded_from": "client_portal"},
        )
        review = ChecklistReview(
            service_order=order,
            material_requirement=requirement,
            material_submission=submission,
            ai_review_status="format_abnormal",
            ai_confidence=0.72,
            ai_findings=[{"code": "LOW_RESOLUTION", "message": "图片分辨率偏低"}],
            ai_suggestion="建议客户重新上传清晰扫描件，等待人工确认。",
            human_review_status="needs_resubmission",
            human_reviewer_id="user_gs_001",
            human_review_notes="人工确认图片无法辨识证件号。",
            reviewed_at=datetime(2026, 5, 24, 10, 0, tzinfo=timezone.utc),
        )
        session.add(review)
        await session.commit()

        result = await session.execute(
            select(ServiceOrder).options(
                selectinload(ServiceOrder.material_requirements).selectinload(
                    MaterialRequirement.submissions
                ),
                selectinload(ServiceOrder.material_submissions).selectinload(
                    MaterialSubmission.reviews
                ),
                selectinload(ServiceOrder.checklist_reviews),
            )
        )
        stored_order = result.scalar_one()

    await engine.dispose()
    stored_requirement = stored_order.material_requirements[0]
    stored_submission = stored_order.material_submissions[0]
    stored_review = stored_order.checklist_reviews[0]
    UUID(stored_requirement.id)
    UUID(stored_submission.id)
    UUID(stored_review.id)
    assert stored_requirement.key == "legal_person_id_card"
    assert stored_requirement.accepted_file_types == ["pdf", "jpg", "png"]
    assert stored_requirement.validation_rules["requires_front_back"] is True
    assert stored_submission.material_requirement_id == stored_requirement.id
    assert stored_submission.expires_at == expires_at
    assert stored_submission.submission_metadata["uploaded_from"] == "client_portal"
    assert stored_review.material_submission_id == stored_submission.id
    assert stored_review.ai_review_status == "format_abnormal"
    assert stored_review.ai_confidence == 0.72
    assert stored_review.human_review_status == "needs_resubmission"
    assert stored_review.human_reviewer_id == "user_gs_001"


def test_material_review_status_sets_cover_ai_and_human_boundaries() -> None:
    """AI review statuses should stay advisory and human review statuses stay independent."""

    assert {"template", "ai_generated", "manual"} == set(SUPPORTED_MATERIAL_REQUIREMENT_SOURCES)
    assert {
        "missing",
        "uploaded",
        "ai_reviewed",
        "human_approved",
        "needs_resubmission",
    } == set(SUPPORTED_MATERIAL_SUBMISSION_STATUSES)
    assert {
        "passed",
        "missing",
        "expired",
        "format_abnormal",
        "needs_human_judgement",
        "low_confidence",
    }.issubset(set(SUPPORTED_AI_REVIEW_STATUSES))
    assert {"pending", "approved", "rejected", "needs_resubmission", "waived"} == set(
        SUPPORTED_HUMAN_REVIEW_STATUSES
    )


@pytest.mark.asyncio
async def test_material_review_defaults_are_stable(tmp_path: Path) -> None:
    """Material model defaults should match the MVP material pre-review lifecycle."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'material-defaults.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        catalog = ServiceCatalog(service_type="bookkeeping_tax", name="代理记账报税")
        order = ServiceOrder(
            tenant_id="tenant_001",
            customer_company=CustomerCompany(tenant_id="tenant_001", name="默认材料客户有限公司"),
            service_catalog=catalog,
            order_no="SO-20260524-102",
            title="代理记账材料默认值",
        )
        requirement = MaterialRequirement(
            service_catalog=catalog,
            service_order=order,
            key="bank_statement",
            name="银行流水",
        )
        submission = MaterialSubmission(
            service_order=order,
            material_requirement=requirement,
            filename="bank-statement.pdf",
            content_type="application/pdf",
            file_path="materials/SO-20260524-102/bank-statement.pdf",
        )
        review = ChecklistReview(
            service_order=order,
            material_requirement=requirement,
            material_submission=submission,
        )
        session.add(review)
        await session.commit()

        result = await session.execute(
            select(ChecklistReview).options(
                selectinload(ChecklistReview.material_requirement),
                selectinload(ChecklistReview.material_submission),
            )
        )
        stored_review = result.scalar_one()

    await engine.dispose()
    assert stored_review.material_requirement.is_required is True
    assert stored_review.material_requirement.material_type == "document"
    assert stored_review.material_requirement.source == "template"
    assert stored_review.material_requirement.accepted_file_types == []
    assert stored_review.material_requirement.validation_rules == {}
    assert stored_review.material_submission.status == "uploaded"
    assert stored_review.material_submission.file_size_bytes == 0
    assert stored_review.material_submission.submission_metadata == {}
    assert stored_review.ai_review_status == "pending"
    assert stored_review.ai_findings == []
    assert stored_review.human_review_status == "pending"
    assert stored_review.review_metadata == {}


@pytest.mark.asyncio
async def test_service_order_deletes_material_rows_by_cascade(tmp_path: Path) -> None:
    """Deleting a service order should delete material requirements, submissions, and reviews."""

    database_url = f"sqlite+aiosqlite:///{tmp_path / 'material-cascade.db'}"
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        catalog = ServiceCatalog(service_type="license_permit", name="资质许可证办理")
        order = ServiceOrder(
            tenant_id="tenant_001",
            customer_company=CustomerCompany(tenant_id="tenant_001", name="级联材料客户有限公司"),
            service_catalog=catalog,
            order_no="SO-20260524-103",
            title="食品经营许可证材料",
        )
        requirement = MaterialRequirement(
            service_catalog=catalog,
            service_order=order,
            key="food_license_site_photo",
            name="经营场所照片",
        )
        submission = MaterialSubmission(
            service_order=order,
            material_requirement=requirement,
            filename="site-photo.jpg",
            content_type="image/jpeg",
            file_path="materials/SO-20260524-103/site-photo.jpg",
        )
        review = ChecklistReview(
            service_order=order,
            material_requirement=requirement,
            material_submission=submission,
            ai_review_status="passed",
            human_review_status="approved",
        )
        session.add(review)
        await session.commit()

        stored_order = (
            await session.execute(
                select(ServiceOrder).options(
                    selectinload(ServiceOrder.material_requirements),
                    selectinload(ServiceOrder.material_submissions),
                    selectinload(ServiceOrder.checklist_reviews),
                )
            )
        ).scalar_one()
        await session.delete(stored_order)
        await session.commit()

        remaining_requirements = await session.execute(select(MaterialRequirement))
        remaining_submissions = await session.execute(select(MaterialSubmission))
        remaining_reviews = await session.execute(select(ChecklistReview))

    await engine.dispose()
    assert remaining_requirements.scalars().all() == []
    assert remaining_submissions.scalars().all() == []
    assert remaining_reviews.scalars().all() == []

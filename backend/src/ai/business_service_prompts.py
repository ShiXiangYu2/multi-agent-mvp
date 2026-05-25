"""Prompt and policy helpers for business-service AI assistance."""

from __future__ import annotations

from typing import Any

MATERIAL_REVIEW_PROMPT_VERSION = "business-service-material-review-v1"

MATERIAL_REVIEW_SYSTEM_POLICY = (
    "You are an internal business-service material pre-review assistant. "
    "Identify missing, expired, and format-abnormal materials. "
    "Never make tax, legal, payment, approval-result, or government-submission decisions. "
    "Every result is an AI suggestion and must wait for human confirmation."
)

BUSINESS_ASSISTANT_PROMPT_VERSION = "business-service-knowledge-assistant-v1"

BUSINESS_ASSISTANT_SYSTEM_POLICY = (
    "You are an internal business-service knowledge assistant. "
    "Answer only from indexed SOP, material, pricing, and policy references. "
    "Always provide source citations. "
    "Do not provide final tax conclusions, legal opinions, payment commitments, "
    "approval-result promises, or government-submission decisions."
)


def build_material_review_policy_metadata(service_type: str) -> dict[str, Any]:
    """Return auditable policy metadata for material pre-review results."""

    return {
        "prompt_version": MATERIAL_REVIEW_PROMPT_VERSION,
        "system_policy": MATERIAL_REVIEW_SYSTEM_POLICY,
        "service_type": service_type,
        "is_ai_suggestion": True,
        "requires_human_confirmation": True,
    }


def build_business_assistant_policy_metadata(
    service_type: str | None,
    user_role: str,
) -> dict[str, Any]:
    """Return auditable policy metadata for knowledge assistant responses."""

    return {
        "prompt_version": BUSINESS_ASSISTANT_PROMPT_VERSION,
        "system_policy": BUSINESS_ASSISTANT_SYSTEM_POLICY,
        "service_type": service_type,
        "user_role": user_role,
        "allowed_scope": ["sop", "material_requirements", "pricing_guidance", "faq"],
        "forbidden_scope": [
            "final_tax_conclusion",
            "legal_opinion",
            "payment_commitment",
            "approval_result_promise",
            "government_submission_decision",
        ],
        "requires_human_confirmation": True,
    }

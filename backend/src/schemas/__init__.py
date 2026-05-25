"""Pydantic schemas exposed by the Foundation API layer."""

from __future__ import annotations

from src.schemas.agent import AgentCreate, AgentRead, AgentUpdate
from src.schemas.ai_assistant import (
    BusinessAssistantCitation,
    BusinessAssistantQueryRequest,
    BusinessAssistantQueryResponse,
)
from src.schemas.chat import ChatMessage, ChatRequest, ChatStreamEvent, SourceCitation
from src.schemas.customer_company import (
    ContactCreate,
    ContactRead,
    ContactUpdate,
    CustomerCompanyCreate,
    CustomerCompanyRead,
    CustomerCompanyUpdate,
)
from src.schemas.hermes_config import ConfigValidationIssue, ConfigValidationResponse, HermesConfig
from src.schemas.knowledge_base import (
    DocumentRead,
    DocumentUploadRequest,
    KnowledgeBaseCreate,
    KnowledgeBaseRead,
    KnowledgeBaseUpdate,
    KnowledgeQueryRequest,
    KnowledgeQueryResponse,
    KnowledgeQueryResult,
)
from src.schemas.material import (
    ChecklistReviewRead,
    MaterialRequirementCreate,
    MaterialRequirementRead,
    MaterialRequirementUpdate,
    MaterialSubmissionCreate,
    MaterialSubmissionRead,
    MaterialSubmissionUpdate,
)
from src.schemas.model_profile import (
    ModelProfileCreate,
    ModelProfileRead,
    ModelProfileTestResponse,
    ModelProfileUpdate,
)
from src.schemas.reporting import (
    FinancialReportRead,
    ReminderGenerateRequest,
    ReminderRead,
    ReportGenerateRequest,
)
from src.schemas.service_catalog_order import (
    CustomerCompanySummaryRead,
    ServiceCatalogRead,
    ServiceOrderCreate,
    ServiceOrderRead,
    ServiceOrderUpdate,
    ServicePackageRead,
    ServiceTaskCreate,
    ServiceTaskRead,
    ServiceTaskUpdate,
)
from src.schemas.toolset_profile import ToolsetProfileCreate, ToolsetProfileRead, ToolsetProfileUpdate

__all__ = [
    "AgentCreate",
    "AgentRead",
    "AgentUpdate",
    "BusinessAssistantCitation",
    "BusinessAssistantQueryRequest",
    "BusinessAssistantQueryResponse",
    "ChatMessage",
    "ChatRequest",
    "ChatStreamEvent",
    "ChecklistReviewRead",
    "ConfigValidationIssue",
    "ConfigValidationResponse",
    "ContactCreate",
    "ContactRead",
    "ContactUpdate",
    "CustomerCompanyCreate",
    "CustomerCompanyRead",
    "CustomerCompanyUpdate",
    "DocumentRead",
    "DocumentUploadRequest",
    "FinancialReportRead",
    "HermesConfig",
    "KnowledgeBaseCreate",
    "KnowledgeBaseRead",
    "KnowledgeBaseUpdate",
    "KnowledgeQueryRequest",
    "KnowledgeQueryResponse",
    "KnowledgeQueryResult",
    "MaterialRequirementCreate",
    "MaterialRequirementRead",
    "MaterialRequirementUpdate",
    "MaterialSubmissionCreate",
    "MaterialSubmissionRead",
    "MaterialSubmissionUpdate",
    "ModelProfileCreate",
    "ModelProfileRead",
    "ModelProfileTestResponse",
    "ModelProfileUpdate",
    "ReminderGenerateRequest",
    "ReminderRead",
    "ReportGenerateRequest",
    "CustomerCompanySummaryRead",
    "ServiceCatalogRead",
    "ServiceOrderCreate",
    "ServiceOrderRead",
    "ServiceOrderUpdate",
    "ServicePackageRead",
    "ServiceTaskCreate",
    "ServiceTaskRead",
    "ServiceTaskUpdate",
    "SourceCitation",
    "ToolsetProfileCreate",
    "ToolsetProfileRead",
    "ToolsetProfileUpdate",
]

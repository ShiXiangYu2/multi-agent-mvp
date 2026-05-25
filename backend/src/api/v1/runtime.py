"""Runtime metadata endpoints for agentic engineering visibility."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

from src.ai.runner.hermes_adapter import HermesAgentRunner

router = APIRouter(prefix="/runtime", tags=["runtime"])


class RuntimeAgentSummary(BaseModel):
    """Summary of an available internal agent profile."""

    key: str
    name: str
    responsibility: str
    runner_type: str
    human_review_required: bool


class RuntimeSummaryResponse(BaseModel):
    """Runtime summary exposed to the workbench UI."""

    default_runner: str
    hermes_adapter_available: bool
    implementation_stage: str
    agents: list[RuntimeAgentSummary]
    next_integration_steps: list[str]


def build_runtime_summary() -> RuntimeSummaryResponse:
    """Build the current platform runtime summary."""

    hermes_path = Path(__file__).resolve().parents[4] / ".hermes"
    return RuntimeSummaryResponse(
        default_runner=HermesAgentRunner.runner_type,
        hermes_adapter_available=hermes_path.exists(),
        implementation_stage=(
            "Hermes Runner/Adapter and Foundation ORM/Schemas are available; persisted "
            "Agent CRUD, Pipeline, and RAG retrieval are scheduled in the next sessions."
        ),
        agents=[
            RuntimeAgentSummary(
                key="business_knowledge_assistant",
                name="企服知识助手",
                responsibility="回答 SOP、材料要求、报价口径和办理流程问题。",
                runner_type=HermesAgentRunner.runner_type,
                human_review_required=False,
            ),
            RuntimeAgentSummary(
                key="material_pre_review_specialist",
                name="材料预审专员",
                responsibility="识别材料缺失、过期、格式异常，并生成待人工确认的预审建议。",
                runner_type=HermesAgentRunner.runner_type,
                human_review_required=True,
            ),
            RuntimeAgentSummary(
                key="customer_followup_specialist",
                name="客户跟进专员",
                responsibility="起草补材料提醒、进度同步和月报解释口径。",
                runner_type=HermesAgentRunner.runner_type,
                human_review_required=True,
            ),
        ],
        next_integration_steps=[
            "Implement Agent CRUD and ModelProfile/ToolsetProfile settings APIs.",
            "Implement HermesRuntimeOrchestrator and PipelineScheduler.",
            "Wire AI Chat to SSE POST /api/v1/agents/{id}/chat/stream.",
            "Connect RAG citations for SOP and material requirement answers.",
        ],
    )


@router.get("/summary", response_model=RuntimeSummaryResponse)
async def get_runtime_summary() -> RuntimeSummaryResponse:
    """Return current Agent/Hermes runtime integration metadata."""

    return build_runtime_summary()

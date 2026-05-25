"""
AgentRunner — Agent 执行引擎抽象基类（策略模式）。

职责:
  - 封装不同 Agent 后端的执行逻辑（Hermes / Dify / Coze / OpenAI）
  - 提供统一的对话/流式/工具调用接口
  - 平台业务逻辑与 Agent 执行解耦

设计来源:
  - 策略模式 (Gamma et al.)
  - 生命周期钩子系统（参考 AstrBot hooks 思想，重新设计接口和命名）
  - 状态机模式（AgentStatus 四态）

实现映射:
  | Runner               | runner_type | 后端                | 适用场景              |
  |----------------------|-------------|---------------------|-----------------------|
  | HermesAgentRunner    | hermes      |  Vendored Hermes     | 默认，标准 Agent 对话  |
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, AsyncGenerator, Callable, Generic, TypeVar

# ---------------------------------------------------------------------------
# 1. Agent 状态机
# ---------------------------------------------------------------------------


class AgentStatus(Enum):
    """Agent 执行引擎的生命周期状态。

    四态模型:
      IDLE → ACTIVE → COMPLETED
                    ↘ FAILED
    """

    IDLE = auto()       # 初始状态，等待 mount
    ACTIVE = auto()     # 正在执行
    COMPLETED = auto()  # 正常完成
    FAILED = auto()     # 执行异常


# ---------------------------------------------------------------------------
# 2. 运行时上下文
# ---------------------------------------------------------------------------

TContext = TypeVar("TContext")


@dataclass
class RunnerContext(Generic[TContext]):
    """Agent 执行引擎的运行时上下文。

    由 ConfigMapper 的 3 层映射生成，包含执行 Agent 所需的全部配置。
    """

    agent_config: dict[str, Any]          # Agent 配置（模型、提示词等）
    user_message: str = ""                # 当前用户输入
    conversation_history: list[dict] | None = None  # 对话历史（可选）
    extra: dict[str, Any] = field(default_factory=dict)  # 扩展字段


# ---------------------------------------------------------------------------
# 3. Hook 系统
# ---------------------------------------------------------------------------


@dataclass
class RunnerHooks:
    """Agent 生命周期钩子 — 非侵入式观测点。

    所有钩子都是可选的（默认为 None），异常会被吞掉，不影响主流程。
    用于监控、审计日志、Telemetry、父 Agent 监督。
    """

    on_start: Callable[[RunnerContext], None] | None = None
    on_tool_invoke: Callable[[str, dict], None] | None = None
    on_tool_result: Callable[[str, dict, Any], None] | None = None
    on_token: Callable[[str], None] | None = None
    on_finish: Callable[[RunnerContext, str | None], None] | None = None
    on_error: Callable[[Exception], None] | None = None


# ---------------------------------------------------------------------------
# 4. 响应事件
# ---------------------------------------------------------------------------


@dataclass
class RunnerEvent:
    """Agent 执行过程中的事件单元。

    用于 Pipeline AgentExecuteStage 的流式输出：
      - 每产生一个 token 发送一次 token 事件
      - 工具调用时发送 tool_invoke/tool_result 事件
      - 执行完成时发送 completed 事件（含最终回复）
    """

    type: str  # "token" | "tool_invoke" | "tool_result" | "completed" | "error"
    content: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# 5. AgentRunner 抽象基类
# ---------------------------------------------------------------------------


class AgentRunner(ABC, Generic[TContext]):
    """Agent 执行引擎基类。

    所有 Agent 后端（Hermes / Dify / Coze / OpenAI）必须实现此接口。
    """

    runner_type: str = ""

    @abstractmethod
    async def mount(
        self,
        context: RunnerContext[TContext],
        hooks: RunnerHooks | None = None,
    ) -> None:
        """将 Agent 执行引擎挂载到指定上下文。

        必须在 execute_turn() 或 run_to_completion() 之前调用。
        多次调用 mount() 会重新挂载（重置状态）。

        Args:
            context: 运行时上下文（含 Agent 配置、用户输入等）
            hooks:   生命周期钩子（可选）
        """

    @abstractmethod
    async def execute_turn(self) -> AsyncGenerator[RunnerEvent, None]:
        """执行单轮 Agent 处理。

        一轮 = LLM 调用 + 工具调用循环（1 次 request-response 周期）。
        多次调用 execute_turn() 可逐轮推进对话。

        Yields:
            RunnerEvent — token / tool_invoke / tool_result / completed / error
        """

    @abstractmethod
    async def run_to_completion(
        self,
        max_rounds: int = 25,
    ) -> AsyncGenerator[RunnerEvent, None]:
        """执行完整对话直至 Agent 结束或达到 max_rounds。

        内部循环调用 execute_turn()，适合对话场景。
        在 Pipeline AgentExecuteStage 中使用此方法。

        Args:
            max_rounds: 最大执行轮数（默认 25）

        Yields:
            RunnerEvent — token / tool_invoke / tool_result / completed / error
        """

    @abstractmethod
    def snapshot(self) -> AgentStatus:
        """查询执行引擎当前的生命周期状态。

        Returns:
            AgentStatus 枚举: IDLE / ACTIVE / COMPLETED / FAILED
        """

    @abstractmethod
    def collect_output(self) -> str | None:
        """获取 Agent 执行完成后的最终 LLM 回复。

        在 snapshot() 返回 COMPLETED 后调用。
        若 Agent 尚未完成或失败，返回 None。

        Returns:
            str | None — 最终 LLM 回复文本
        """

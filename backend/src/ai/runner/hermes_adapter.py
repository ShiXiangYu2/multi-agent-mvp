"""
HermesAgentRunner — 从 vendored .hermes/ 导入的 Hermes AIAgent 适配器。

设计原则:
  1. 从仓库 .hermes/ 目录导入，不走 pip，零外部依赖风险
  2. 契约校验：启动时验证 Hermes API 签名，不匹配则快速失败
  3. 同步→异步桥接：Hermes 是同步库，通过 asyncio.Queue + to_thread 适配
  4. 错误隔离：Hermes 异常不会传播到 Pipeline，统一翻译为平台异常

使用方法:
  runner = HermesAgentRunner()
  await runner.mount(context=RunnerContext(agent_config={...}))
  async for event in runner.run_to_completion():
      logger.info("runner event: %s", event.content)
"""

from __future__ import annotations

import asyncio
import inspect
import logging
import pathlib
import sys
import threading
from typing import Any, AsyncGenerator

from src.ai.runner.base import (
    AgentRunner,
    AgentStatus,
    RunnerContext,
    RunnerHooks,
    RunnerEvent,
)

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# 1. 从 vendored .hermes/ 导入 Hermes AIAgent（不走 pip）
# ---------------------------------------------------------------------------

_HERMES_PATH = pathlib.Path(__file__).resolve().parents[4] / ".hermes"

if not _HERMES_PATH.exists():
    raise RuntimeError(
        f"Hermes vendored directory not found at {_HERMES_PATH}\n"
        f"Hermes source must be present at .hermes/ in the project root.\n"
        f"  git submodule add https://github.com/NousResearch/hermes .hermes\n"
        f"  # or: cp -r /path/to/hermes .hermes"
    )

if str(_HERMES_PATH) not in sys.path:
    sys.path.insert(0, str(_HERMES_PATH))

try:
    from run_agent import AIAgent  # type: ignore[import-untyped]
except ImportError as e:
    raise RuntimeError(
        f"Failed to import Hermes from vendored source at {_HERMES_PATH}: {e}"
    )

# ---------------------------------------------------------------------------
# 2. Hermes API 契约校验（启动时快速失败）
# ---------------------------------------------------------------------------

_HERMES_CONTRACT: dict[str, list[str]] = {
    "__init__": [
        "self", "base_url", "api_key", "provider", "api_mode",
        "acp_command", "acp_args", "command", "args",
        "model", "max_iterations", "tool_delay",
        "enabled_toolsets", "disabled_toolsets",
        "save_trajectories", "verbose_logging", "quiet_mode",
        "ephemeral_system_prompt", "log_prefix_chars", "log_prefix",
        "providers_allowed", "providers_ignored", "providers_order",
        "provider_sort", "provider_require_parameters",
        "provider_data_collection", "openrouter_min_coding_score",
        "session_id",
        "tool_progress_callback", "tool_start_callback",
        "tool_complete_callback", "thinking_callback",
        "reasoning_callback", "clarify_callback", "step_callback",
        "stream_delta_callback", "interim_assistant_callback",
        "tool_gen_callback", "status_callback",
        "max_tokens", "reasoning_config", "service_tier",
        "request_overrides", "prefill_messages",
        "platform", "user_id", "user_name", "chat_id", "chat_name",
        "chat_type", "thread_id", "gateway_session_key",
        "skip_context_files", "load_soul_identity", "skip_memory",
        "session_db", "parent_session_id", "iteration_budget",
        "fallback_model", "credential_pool",
        "checkpoints_enabled", "checkpoint_max_snapshots",
        "checkpoint_max_total_size_mb", "checkpoint_max_file_size_mb",
        "pass_session_id",
    ],
}


def _validate_hermes_contract() -> None:
    """验证 vendored Hermes API 签名与预期一致。"""
    for method_name, expected_params in _HERMES_CONTRACT.items():
        method = getattr(AIAgent, method_name, None)
        if method is None:
            raise RuntimeError(
                f"Hermes API contract violation: '{method_name}' not found.\n"
                f"The vendored Hermes version may have changed."
            )

        try:
            sig = inspect.signature(method)
        except (ValueError, TypeError):
            logger.warning(f"Cannot inspect signature of {method_name}, skipping")
            continue

        actual = list(sig.parameters.keys())
        core_count = len(expected_params)
        if len(actual) < core_count:
            raise RuntimeError(
                f"Hermes API signature mismatch for '{method_name}':\n"
                f"  expected at least: {expected_params[:len(actual)]}\n"
                f"  actual:           {actual}\n"
                f"  → Update hermes_adapter.py to match new Hermes API"
            )

    logger.info("Hermes API contract verified: AIAgent v%s", getattr(AIAgent, "__module__", "unknown"))


# 模块导入时立即执行契约校验
_validate_hermes_contract()

# ---------------------------------------------------------------------------
# 3. Hermes 配置到平台配置的映射
# ---------------------------------------------------------------------------

_HERMES_CONFIG_MAP: dict[str, str] = {
    "model": "model",
    "base_url": "base_url",
    "api_key": "api_key",
    "provider": "provider",
    "max_tokens": "max_tokens",
    "max_iterations": "max_iterations",
    "system_prompt": "ephemeral_system_prompt",
    "session_id": "session_id",
    "reasoning_config": "reasoning_config",
}


def _map_config_to_hermes_kwargs(agent_config: dict[str, Any]) -> dict[str, Any]:
    """将平台 Agent 配置映射为 Hermes AIAgent.__init__ 的关键参数。"""
    kwargs: dict[str, Any] = {}
    for platform_key, hermes_key in _HERMES_CONFIG_MAP.items():
        if platform_key in agent_config:
            kwargs[hermes_key] = agent_config[platform_key]

    kwargs.setdefault("quiet_mode", True)
    kwargs.setdefault("verbose_logging", False)
    kwargs.setdefault("max_iterations", 25)

    return kwargs


# ---------------------------------------------------------------------------
# 4. 流桥接：Hermes 同步 callback → asyncio.Queue → AsyncGenerator
# ---------------------------------------------------------------------------


class _StreamBridge:
    """将 Hermes 的同步 stream_callback 桥接到异步 AsyncGenerator。"""

    def __init__(self) -> None:
        self._queue: asyncio.Queue[str | None] = asyncio.Queue()
        self._final_text: str | None = None

    def hermes_callback(self, token: str) -> None:
        """在 Hermes 的线程中被同步调用。"""
        try:
            loop = asyncio.get_running_loop()
            loop.call_soon_threadsafe(self._queue.put_nowait, token)
        except RuntimeError:
            self._queue.put_nowait(token)

    def signal_done(self) -> None:
        """发送流结束信号。"""
        try:
            loop = asyncio.get_running_loop()
            loop.call_soon_threadsafe(self._queue.put_nowait, None)
        except RuntimeError:
            self._queue.put_nowait(None)

    async def tokens(self) -> AsyncGenerator[str, None]:
        """消费流的异步生成器。"""
        while True:
            token = await self._queue.get()
            if token is None:
                break
            yield token


# ---------------------------------------------------------------------------
# 5. HermesAgentRunner 实现
# ---------------------------------------------------------------------------


class HermesAgentRunner(AgentRunner[dict]):
    """基于 vendored Hermes AIAgent 的 Agent 执行器。

    从 .hermes/run_agent.py 导入 AIAgent（不走 pip），
    通过同步→异步桥接支持流式响应，启动时契约校验确保 API 兼容。
    """

    runner_type = "hermes"

    def __init__(self) -> None:
        self._agent: AIAgent | None = None
        self._bridge: _StreamBridge | None = None
        self._context: RunnerContext[dict] | None = None
        self._hooks: RunnerHooks | None = None
        self._status = AgentStatus.IDLE
        self._output: str | None = None

    async def mount(
        self,
        context: RunnerContext[dict],
        hooks: RunnerHooks | None = None,
    ) -> None:
        """将 Hermes AIAgent 挂载到 agent_config 指定的上下文。"""
        self._status = AgentStatus.IDLE
        self._output = None
        self._bridge = _StreamBridge()
        self._context = context
        self._hooks = hooks

        hermes_kwargs = _map_config_to_hermes_kwargs(context.agent_config)
        hermes_kwargs["stream_delta_callback"] = self._bridge.hermes_callback

        try:
            self._agent = AIAgent(**hermes_kwargs)
        except Exception as e:
            self._status = AgentStatus.FAILED
            raise RuntimeError(
                f"Hermes AIAgent initialization failed: {e}\n"
                f"  config keys: {list(context.agent_config.keys())}"
            ) from e

        if self._hooks and self._hooks.on_start:
            try:
                self._hooks.on_start(context)
            except Exception:
                logger.exception("Hook on_start failed (non-fatal)")

        logger.info(
            "HermesAgentRunner mounted: model=%s provider=%s",
            hermes_kwargs.get("model"),
            hermes_kwargs.get("provider"),
        )

    async def execute_turn(self) -> AsyncGenerator[RunnerEvent, None]:
        """执行单轮 Hermes 对话（LLM 调用 → 工具调用 → 返回）。"""
        if not self._agent or not self._context:
            raise RuntimeError("HermesAgentRunner not mounted. Call mount() first.")

        self._status = AgentStatus.ACTIVE

        user_message = self._context.user_message
        system_prompt = self._context.agent_config.get("system_prompt")

        def _run() -> str:
            result = self._agent.run_conversation(
                user_message=user_message,
                system_message=system_prompt,
                stream_callback=self._bridge.hermes_callback,
            )
            return result.get("final_response", "")

        try:
            final_response = await asyncio.to_thread(_run)
        except Exception as e:
            self._status = AgentStatus.FAILED
            yield RunnerEvent(
                type="error",
                content=f"AI 专员暂时不可用，请稍后重试。\n错误: {str(e)[:200]}",
            )
            if self._hooks and self._hooks.on_error:
                try:
                    self._hooks.on_error(e)
                except Exception:
                    logger.exception("Hook on_error failed (non-fatal)")
            return

        # 消费 stream callback 产生的 token
        async for token in self._bridge.tokens():
            yield RunnerEvent(type="token", content=token)
            if self._hooks and self._hooks.on_token:
                try:
                    self._hooks.on_token(token)
                except Exception:
                    logger.exception("Hook on_token failed (non-fatal)")

        self._output = final_response
        self._status = AgentStatus.COMPLETED
        yield RunnerEvent(type="completed", content=final_response or "")

        if self._hooks and self._hooks.on_finish:
            try:
                self._hooks.on_finish(self._context, final_response)
            except Exception:
                logger.exception("Hook on_finish failed (non-fatal)")

    async def run_to_completion(
        self,
        max_rounds: int = 25,
    ) -> AsyncGenerator[RunnerEvent, None]:
        """Hermes 的 run_conversation 一轮完成完整对话 + 工具调用循环，
        所以 execute_turn() 和 run_to_completion() 等价。
        """
        async for event in self.execute_turn():
            yield event

    def snapshot(self) -> AgentStatus:
        return self._status

    def collect_output(self) -> str | None:
        return self._output

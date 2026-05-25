"""Agent runner pool with per-conversation isolation."""

from __future__ import annotations

from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from src.ai.runner import AgentRunner, HermesAgentRunner, RunnerContext
from src.api.errors import ErrorCode, PlatformException


@dataclass(frozen=True)
class PoolKey:
    """Pool key that isolates one Agent per conversation."""

    agent_id: str
    conversation_id: str


@dataclass
class PooledAgent:
    """Runner metadata stored in the AgentPool."""

    runner: AgentRunner[dict]
    agent_id: str
    conversation_id: str
    created_at: datetime
    last_used: datetime


RunnerFactory = Callable[[], AgentRunner[dict]]


class AgentPool:
    """Manage AgentRunner instances with LRU and idle cleanup policies."""

    def __init__(
        self,
        max_total_instances: int = 128,
        max_conversations_per_agent: int = 5,
        idle_ttl: timedelta = timedelta(hours=1),
        runner_factory: RunnerFactory | None = None,
    ) -> None:
        self.max_total_instances = max_total_instances
        self.max_conversations_per_agent = max_conversations_per_agent
        self.idle_ttl = idle_ttl
        self.runner_factory = runner_factory or HermesAgentRunner
        self._pool: OrderedDict[PoolKey, PooledAgent] = OrderedDict()

    @property
    def size(self) -> int:
        """Return the current pool size."""

        return len(self._pool)

    async def get_or_create(
        self,
        agent_id: str,
        conversation_id: str,
        config: dict,
        user_message: str = "",
    ) -> AgentRunner[dict]:
        """Return an existing runner or create a mounted runner for the conversation."""

        key = PoolKey(agent_id=agent_id, conversation_id=conversation_id)
        now = datetime.now(timezone.utc)
        if key in self._pool:
            pooled = self._pool[key]
            pooled.last_used = now
            self._pool.move_to_end(key)
            return pooled.runner

        await self._evict_if_needed(agent_id)
        runner = self.runner_factory()
        await runner.mount(RunnerContext(agent_config=config, user_message=user_message))
        self._pool[key] = PooledAgent(
            runner=runner,
            agent_id=agent_id,
            conversation_id=conversation_id,
            created_at=now,
            last_used=now,
        )
        return runner

    async def recycle(self, agent_id: str, conversation_id: str | None = None) -> None:
        """Recycle one conversation runner or all runners for an Agent."""

        keys = [
            key
            for key in self._pool
            if key.agent_id == agent_id
            and (conversation_id is None or key.conversation_id == conversation_id)
        ]
        for key in keys:
            await self._evict(key)

    async def cleanup_stale(self) -> int:
        """Remove idle runners and return the number of recycled instances."""

        now = datetime.now(timezone.utc)
        stale = [
            key for key, pooled in self._pool.items() if now - pooled.last_used > self.idle_ttl
        ]
        for key in stale:
            await self._evict(key)
        return len(stale)

    async def _evict_if_needed(self, agent_id: str) -> None:
        """Evict LRU runners when per-agent or global limits are exceeded."""

        agent_keys = [key for key in self._pool if key.agent_id == agent_id]
        if len(agent_keys) >= self.max_conversations_per_agent:
            await self._evict(agent_keys[0])

        if len(self._pool) >= self.max_total_instances:
            if self._pool:
                await self._evict(next(iter(self._pool)))
            else:
                raise PlatformException(
                    code=ErrorCode.AGENT_BUSY,
                    message="Agent pool is full",
                    status_code=503,
                )

    async def _evict(self, key: PoolKey) -> None:
        """Remove one runner from the pool."""

        self._pool.pop(key, None)

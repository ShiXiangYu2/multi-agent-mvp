"""Hermes runtime orchestration service."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.ai.agent_pool import AgentPool
from src.ai.runner import AgentRunner
from src.api.errors import ErrorCode, PlatformException
from src.config import Settings, get_settings
from src.models import Agent
from src.schemas.hermes_config import HermesConfig
from src.security import decrypt_secret


class HermesRuntimeOrchestrator:
    """Build runner configs and coordinate pooled AgentRunner instances."""

    def __init__(
        self,
        session: AsyncSession,
        pool: AgentPool | None = None,
        settings: Settings | None = None,
    ) -> None:
        self.session = session
        self.pool = pool or AgentPool()
        self.settings = settings or get_settings()

    async def get_or_create_agent(
        self,
        agent_id: str,
        conversation_id: str = "default",
        user_message: str = "",
    ) -> AgentRunner[dict]:
        """Return a mounted runner for an Agent conversation."""

        agent = await self._get_agent(agent_id)
        config = self.build_runner_config(agent)
        return await self.pool.get_or_create(
            agent_id=agent.id,
            conversation_id=conversation_id,
            config=config,
            user_message=user_message,
        )

    async def recycle_agent(self, agent_id: str, conversation_id: str | None = None) -> None:
        """Recycle one Agent conversation or all pooled conversations for an Agent."""

        await self.pool.recycle(agent_id, conversation_id)

    def build_runner_config(self, agent: Agent) -> dict:
        """Map Agent, ModelProfile, and ToolsetProfile records into runner config."""

        try:
            hermes_config = HermesConfig.model_validate(agent.hermes_config or {})
        except ValueError as error:
            raise PlatformException(
                code=ErrorCode.VALIDATION_ERROR,
                message="Invalid Hermes runtime config",
                status_code=400,
                detail=str(error),
            ) from error

        config = hermes_config.model_dump(exclude_none=True)
        config.update(
            {
                "agent_id": agent.id,
                "agent_name": agent.name,
                "runner_type": agent.runner_type,
                "role_description": agent.role_description,
                "system_prompt": agent.system_prompt,
                "knowledge_base_ids": agent.knowledge_base_ids,
            }
        )

        if agent.model_profile is not None:
            config.update(
                {
                    "provider": agent.model_profile.provider,
                    "model": agent.model_profile.model,
                    "base_url": agent.model_profile.base_url,
                    "parameters": agent.model_profile.parameters,
                }
            )
            if agent.model_profile.encrypted_api_key:
                config["api_key"] = decrypt_secret(
                    agent.model_profile.encrypted_api_key,
                    self.settings,
                )

        if agent.toolset_profile is not None:
            config.update(
                {
                    "enabled_toolsets": agent.toolset_profile.enabled_toolsets,
                    "disabled_toolsets": agent.toolset_profile.disabled_toolsets,
                    "guardrails_config": agent.toolset_profile.guardrails_config,
                }
            )

        return config

    async def _get_agent(self, agent_id: str) -> Agent:
        """Load an Agent or raise a unified not-found error."""

        result = await self.session.execute(
            select(Agent)
            .options(
                selectinload(Agent.model_profile),
                selectinload(Agent.toolset_profile),
            )
            .where(Agent.id == agent_id)
        )
        agent = result.scalar_one_or_none()
        if agent is None:
            raise PlatformException(
                code=ErrorCode.AGENT_NOT_FOUND,
                message="Agent not found",
                status_code=404,
                detail=agent_id,
            )
        return agent

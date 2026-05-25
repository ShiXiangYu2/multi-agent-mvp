"""Service layer for Agent persistence."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.errors import ErrorCode, PlatformException
from src.models import Agent
from src.schemas import AgentCreate, AgentUpdate


class AgentService:
    """Coordinate Agent CRUD operations."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_agent(self, payload: AgentCreate) -> Agent:
        """Create and persist an Agent."""

        agent = Agent(**payload.model_dump())
        self.session.add(agent)
        await self.session.commit()
        await self.session.refresh(agent)
        return agent

    async def list_agents(self, page: int = 1, page_size: int = 20) -> list[Agent]:
        """List agents using page/page_size pagination."""

        offset = (page - 1) * page_size
        result = await self.session.execute(
            select(Agent).order_by(Agent.created_at.desc()).offset(offset).limit(page_size)
        )
        return list(result.scalars().all())

    async def get_agent(self, agent_id: str) -> Agent:
        """Return an Agent by id or raise a platform 404."""

        agent = await self.session.get(Agent, agent_id)
        if agent is None:
            raise PlatformException(
                code=ErrorCode.AGENT_NOT_FOUND,
                message="Agent not found",
                status_code=404,
                detail=agent_id,
            )
        return agent

    async def update_agent(self, agent_id: str, payload: AgentUpdate) -> Agent:
        """Update an Agent by id."""

        agent = await self.get_agent(agent_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(agent, field, value)
        await self.session.commit()
        await self.session.refresh(agent)
        return agent

    async def delete_agent(self, agent_id: str) -> None:
        """Delete an Agent by id."""

        agent = await self.get_agent(agent_id)
        await self.session.delete(agent)
        await self.session.commit()

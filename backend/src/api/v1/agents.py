"""Agent CRUD endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth import verify_token
from src.database import get_db_session
from src.schemas import AgentCreate, AgentRead, AgentUpdate, ConfigValidationResponse
from src.schemas.hermes_config import validate_hermes_config
from src.services.agent_service import AgentService

router = APIRouter(prefix="/agents", tags=["agents"], dependencies=[Depends(verify_token)])


def get_agent_service(session: AsyncSession = Depends(get_db_session)) -> AgentService:
    """Return the Agent service dependency."""

    return AgentService(session)


@router.post("", response_model=AgentRead, status_code=201)
async def create_agent(
    payload: AgentCreate,
    service: AgentService = Depends(get_agent_service),
) -> AgentRead:
    """Create a new Agent."""

    return AgentRead.model_validate(await service.create_agent(payload))


@router.get("", response_model=list[AgentRead])
async def list_agents(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: AgentService = Depends(get_agent_service),
) -> list[AgentRead]:
    """List Agents."""

    agents = await service.list_agents(page=page, page_size=page_size)
    return [AgentRead.model_validate(agent) for agent in agents]


@router.get("/{agent_id}", response_model=AgentRead)
async def get_agent(
    agent_id: str,
    service: AgentService = Depends(get_agent_service),
) -> AgentRead:
    """Return one Agent."""

    return AgentRead.model_validate(await service.get_agent(agent_id))


@router.put("/{agent_id}", response_model=AgentRead)
async def update_agent(
    agent_id: str,
    payload: AgentUpdate,
    service: AgentService = Depends(get_agent_service),
) -> AgentRead:
    """Update one Agent."""

    return AgentRead.model_validate(await service.update_agent(agent_id, payload))


@router.delete("/{agent_id}", status_code=204)
async def delete_agent(
    agent_id: str,
    service: AgentService = Depends(get_agent_service),
) -> Response:
    """Delete one Agent."""

    await service.delete_agent(agent_id)
    return Response(status_code=204)


@router.post("/{agent_id}/validate-config", response_model=ConfigValidationResponse)
async def validate_agent_config(
    agent_id: str,
    service: AgentService = Depends(get_agent_service),
) -> ConfigValidationResponse:
    """Validate the L3 Hermes runtime config for one Agent."""

    agent = await service.get_agent(agent_id)
    return validate_hermes_config(agent.hermes_config)

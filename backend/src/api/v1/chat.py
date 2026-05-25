"""Agent chat streaming endpoints."""

from __future__ import annotations

import json
from collections.abc import AsyncGenerator

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth import verify_token
from src.database import get_db_session
from src.schemas import ChatRequest, ChatStreamEvent, SourceCitation
from src.services.agent_service import AgentService

router = APIRouter(prefix="/agents", tags=["agent-chat"], dependencies=[Depends(verify_token)])


def get_agent_service(session: AsyncSession = Depends(get_db_session)) -> AgentService:
    """Return the Agent service dependency."""

    return AgentService(session)


def encode_sse_event(event: ChatStreamEvent) -> str:
    """Encode one chat stream event using the SSE wire format."""

    data = event.model_dump_json()
    return f"event: {event.type}\nid: {event.id}\ndata: {data}\n\n"


def build_stream_events(agent_name: str, payload: ChatRequest) -> list[ChatStreamEvent]:
    """Build deterministic MVP stream events until the Pipeline is available."""

    tokens = [
        f"{agent_name} 已收到：",
        payload.message,
    ]
    events = [
        ChatStreamEvent(id=f"evt_{index}", type="token", content=token)
        for index, token in enumerate(tokens, start=1)
    ]
    citation = SourceCitation(source="agent-profile", chunk="current-agent", score=1.0)
    events.append(
        ChatStreamEvent(
            id="evt_3",
            type="source_citation",
            content=json.dumps(citation.model_dump(), ensure_ascii=False),
            metadata=citation.model_dump(),
        )
    )
    events.append(
        ChatStreamEvent(
            id="evt_4",
            type="done",
            content="",
            metadata={"usage": {"prompt_tokens": 0, "completion_tokens": len(payload.message)}},
        )
    )
    return events


async def stream_chat_events(
    agent_name: str,
    payload: ChatRequest,
) -> AsyncGenerator[str, None]:
    """Yield encoded chat events in SSE format."""

    for event in build_stream_events(agent_name, payload):
        yield encode_sse_event(event)


@router.post("/{agent_id}/chat/stream")
async def stream_agent_chat(
    agent_id: str,
    payload: ChatRequest,
    service: AgentService = Depends(get_agent_service),
) -> StreamingResponse:
    """Stream one Agent chat response using POST-compatible SSE."""

    agent = await service.get_agent(agent_id)
    return StreamingResponse(
        stream_chat_events(agent.name, payload),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )

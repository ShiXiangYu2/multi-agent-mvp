"""Knowledge base and document management endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth import verify_token
from src.config import Settings, get_settings
from src.database import get_db_session
from src.schemas import (
    DocumentRead,
    DocumentUploadRequest,
    KnowledgeBaseCreate,
    KnowledgeBaseRead,
    KnowledgeBaseUpdate,
    KnowledgeQueryRequest,
    KnowledgeQueryResponse,
)
from src.services.knowledge_base_service import KnowledgeBaseService

router = APIRouter(
    prefix="/knowledge-bases",
    tags=["knowledge-bases"],
    dependencies=[Depends(verify_token)],
)


def get_knowledge_base_service(
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> KnowledgeBaseService:
    """Return the knowledge base service dependency."""

    return KnowledgeBaseService(session, settings)


@router.post("", response_model=KnowledgeBaseRead, status_code=201)
async def create_knowledge_base(
    payload: KnowledgeBaseCreate,
    service: KnowledgeBaseService = Depends(get_knowledge_base_service),
) -> KnowledgeBaseRead:
    """Create a knowledge base."""

    return KnowledgeBaseRead.model_validate(await service.create_knowledge_base(payload))


@router.get("", response_model=list[KnowledgeBaseRead])
async def list_knowledge_bases(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: KnowledgeBaseService = Depends(get_knowledge_base_service),
) -> list[KnowledgeBaseRead]:
    """List knowledge bases."""

    knowledge_bases = await service.list_knowledge_bases(page=page, page_size=page_size)
    return [KnowledgeBaseRead.model_validate(item) for item in knowledge_bases]


@router.get("/{knowledge_base_id}", response_model=KnowledgeBaseRead)
async def get_knowledge_base(
    knowledge_base_id: str,
    service: KnowledgeBaseService = Depends(get_knowledge_base_service),
) -> KnowledgeBaseRead:
    """Return one knowledge base."""

    return KnowledgeBaseRead.model_validate(await service.get_knowledge_base(knowledge_base_id))


@router.put("/{knowledge_base_id}", response_model=KnowledgeBaseRead)
async def update_knowledge_base(
    knowledge_base_id: str,
    payload: KnowledgeBaseUpdate,
    service: KnowledgeBaseService = Depends(get_knowledge_base_service),
) -> KnowledgeBaseRead:
    """Update one knowledge base."""

    knowledge_base = await service.update_knowledge_base(knowledge_base_id, payload)
    return KnowledgeBaseRead.model_validate(knowledge_base)


@router.delete("/{knowledge_base_id}", status_code=204)
async def delete_knowledge_base(
    knowledge_base_id: str,
    service: KnowledgeBaseService = Depends(get_knowledge_base_service),
) -> Response:
    """Delete one knowledge base."""

    await service.delete_knowledge_base(knowledge_base_id)
    return Response(status_code=204)


@router.post("/{knowledge_base_id}/documents", response_model=DocumentRead, status_code=201)
async def upload_document(
    knowledge_base_id: str,
    payload: DocumentUploadRequest,
    service: KnowledgeBaseService = Depends(get_knowledge_base_service),
) -> DocumentRead:
    """Upload and index one document."""

    return DocumentRead.model_validate(await service.upload_document(knowledge_base_id, payload))


@router.get("/{knowledge_base_id}/documents", response_model=list[DocumentRead])
async def list_documents(
    knowledge_base_id: str,
    service: KnowledgeBaseService = Depends(get_knowledge_base_service),
) -> list[DocumentRead]:
    """List documents in one knowledge base."""

    documents = await service.list_documents(knowledge_base_id)
    return [DocumentRead.model_validate(document) for document in documents]


@router.delete("/{knowledge_base_id}/documents/{document_id}", status_code=204)
async def delete_document(
    knowledge_base_id: str,
    document_id: str,
    service: KnowledgeBaseService = Depends(get_knowledge_base_service),
) -> Response:
    """Delete one indexed document."""

    await service.delete_document(knowledge_base_id, document_id)
    return Response(status_code=204)


@router.post("/{knowledge_base_id}/query", response_model=KnowledgeQueryResponse)
async def query_knowledge_base(
    knowledge_base_id: str,
    payload: KnowledgeQueryRequest,
    service: KnowledgeBaseService = Depends(get_knowledge_base_service),
) -> KnowledgeQueryResponse:
    """Search a knowledge base."""

    results = await service.query(knowledge_base_id, payload.query, payload.limit)
    return KnowledgeQueryResponse(results=results)

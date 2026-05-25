"""Service layer for knowledge base and document operations."""

from __future__ import annotations

from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai.document_processor import chunk_text, ensure_content_size, save_document_content
from src.ai.rag_engine import RAGEngine
from src.api.errors import ErrorCode, PlatformException
from src.config import Settings, get_settings
from src.models import Document, KnowledgeBase
from src.schemas import (
    DocumentUploadRequest,
    KnowledgeBaseCreate,
    KnowledgeBaseUpdate,
    KnowledgeQueryResult,
)


class KnowledgeBaseService:
    """Coordinate knowledge base persistence, document processing, and retrieval."""

    def __init__(
        self,
        session: AsyncSession,
        settings: Settings | None = None,
        rag_engine: RAGEngine | None = None,
    ) -> None:
        self.session = session
        self.settings = settings or get_settings()
        self._rag_engine = rag_engine

    def _get_rag_engine(self) -> RAGEngine:
        """Return the RAG engine, creating it lazily if needed."""

        if self._rag_engine is None:
            self._rag_engine = RAGEngine(self.settings.data_dir / "chroma")
        return self._rag_engine

    async def create_knowledge_base(self, payload: KnowledgeBaseCreate) -> KnowledgeBase:
        """Create and persist a knowledge base."""

        knowledge_base = KnowledgeBase(**payload.model_dump())
        self.session.add(knowledge_base)
        await self.session.commit()
        await self.session.refresh(knowledge_base)
        return knowledge_base

    async def list_knowledge_bases(
        self,
        page: int = 1,
        page_size: int = 20,
    ) -> list[KnowledgeBase]:
        """List knowledge bases using page/page_size pagination."""

        offset = (page - 1) * page_size
        result = await self.session.execute(
            select(KnowledgeBase)
            .order_by(KnowledgeBase.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        return list(result.scalars().all())

    async def get_knowledge_base(self, knowledge_base_id: str) -> KnowledgeBase:
        """Return a knowledge base by id or raise a platform 404."""

        knowledge_base = await self.session.get(KnowledgeBase, knowledge_base_id)
        if knowledge_base is None:
            raise PlatformException(
                code=ErrorCode.KNOWLEDGE_NOT_FOUND,
                message="Knowledge base not found",
                status_code=404,
                detail=knowledge_base_id,
            )
        return knowledge_base

    async def update_knowledge_base(
        self,
        knowledge_base_id: str,
        payload: KnowledgeBaseUpdate,
    ) -> KnowledgeBase:
        """Update a knowledge base by id."""

        knowledge_base = await self.get_knowledge_base(knowledge_base_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(knowledge_base, field, value)
        await self.session.commit()
        await self.session.refresh(knowledge_base)
        return knowledge_base

    async def delete_knowledge_base(self, knowledge_base_id: str) -> None:
        """Delete a knowledge base and its indexed documents."""

        knowledge_base = await self.get_knowledge_base(knowledge_base_id)
        documents = await self.list_documents(knowledge_base_id)
        for document in documents:
            self._get_rag_engine().delete_document(document.id)
            self._unlink_document(document.file_path)
        await self.session.delete(knowledge_base)
        await self.session.commit()

    async def upload_document(
        self,
        knowledge_base_id: str,
        payload: DocumentUploadRequest,
    ) -> Document:
        """Persist, chunk, and index one document."""

        await self.get_knowledge_base(knowledge_base_id)
        try:
            file_size_bytes = ensure_content_size(payload.content)
            chunks = chunk_text(payload.content)
            if not chunks:
                raise ValueError("Document content must contain non-whitespace text")
        except ValueError as error:
            raise self._invalid_upload_error(error) from error

        document = Document(
            knowledge_base_id=knowledge_base_id,
            filename=payload.filename,
            content_type=payload.content_type,
            file_size_bytes=file_size_bytes,
            file_path="",
            chunk_count=len(chunks),
            status="indexing",
        )
        self.session.add(document)
        await self.session.commit()
        await self.session.refresh(document)

        try:
            file_path = save_document_content(
                self.settings.data_dir,
                knowledge_base_id,
                document.id,
                payload.filename,
                payload.content,
            )
        except ValueError as error:
            await self.session.delete(document)
            await self.session.commit()
            raise self._invalid_upload_error(error) from error

        document.file_path = str(file_path)

        indexed_count = self._get_rag_engine().index_document(
            knowledge_base_id=knowledge_base_id,
            document_id=document.id,
            source=document.filename,
            chunks=chunks,
        )
        document.chunk_count = indexed_count
        document.status = "ready"
        await self.session.commit()
        await self.session.refresh(document)
        return document

    async def list_documents(self, knowledge_base_id: str) -> list[Document]:
        """List documents in a knowledge base."""

        await self.get_knowledge_base(knowledge_base_id)
        result = await self.session.execute(
            select(Document)
            .where(Document.knowledge_base_id == knowledge_base_id)
            .order_by(Document.created_at.desc())
        )
        return list(result.scalars().all())

    async def delete_document(self, knowledge_base_id: str, document_id: str) -> None:
        """Delete one document and its indexed chunks."""

        await self.get_knowledge_base(knowledge_base_id)
        document = await self.session.get(Document, document_id)
        if document is None or document.knowledge_base_id != knowledge_base_id:
            raise PlatformException(
                code=ErrorCode.KNOWLEDGE_NOT_FOUND,
                message="Document not found",
                status_code=404,
                detail=document_id,
            )
        self._get_rag_engine().delete_document(document.id)
        self._unlink_document(document.file_path)
        await self.session.delete(document)
        await self.session.commit()

    async def query(
        self,
        knowledge_base_id: str,
        query: str,
        limit: int = 5,
    ) -> list[KnowledgeQueryResult]:
        """Run RAG retrieval for one knowledge base."""

        await self.get_knowledge_base(knowledge_base_id)
        results = self._get_rag_engine().search(knowledge_base_id, query, limit)
        return [
            KnowledgeQueryResult(
                document_id=result.document_id,
                chunk_index=result.chunk_index,
                source=result.source,
                content=result.content,
                score=result.score,
            )
            for result in results
        ]

    def _unlink_document(self, file_path: str) -> None:
        """Remove a stored document file if it exists."""

        path = self.settings.data_dir / Path(file_path)
        if path.exists():
            path.unlink()
            for parent in path.parents:
                if parent == self.settings.data_dir:
                    break
                try:
                    parent.rmdir()
                except OSError:
                    break

    def _invalid_upload_error(self, error: ValueError) -> PlatformException:
        """Build a unified document upload validation exception."""

        return PlatformException(
            code=ErrorCode.VALIDATION_ERROR,
            message="Invalid document upload",
            status_code=400,
            detail=str(error),
        )

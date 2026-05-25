"""RAG engine with Chroma vector search, BM25, and RRF fusion."""

from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any



@dataclass(frozen=True)
class RAGChunk:
    """One indexed chunk loaded from the vector store."""

    id: str
    document_id: str
    chunk_index: int
    source: str
    content: str


@dataclass(frozen=True)
class RAGSearchResult:
    """One fused RAG search result."""

    document_id: str
    chunk_index: int
    source: str
    content: str
    score: float


def tokenize_text(value: str) -> list[str]:
    """Tokenize English words and CJK characters for sparse retrieval."""

    lowered = value.lower()
    words = re.findall(r"[a-z0-9_]+|[\u4e00-\u9fff]", lowered)
    return words or [lowered]


def embed_text(value: str, dimensions: int = 64) -> list[float]:
    """Create a deterministic local embedding vector without network downloads."""

    vector = [0.0] * dimensions
    tokens = tokenize_text(value)
    for token in tokens:
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        index = int.from_bytes(digest[:4], "big") % dimensions
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vector[index] += sign
    norm = math.sqrt(sum(item * item for item in vector)) or 1.0
    return [item / norm for item in vector]


def rrf_fuse(
    ranked_lists: list[list[str]],
    k: int = 60,
) -> dict[str, float]:
    """Fuse multiple ranked document-id lists using Reciprocal Rank Fusion."""

    fused: dict[str, float] = {}
    for ranked in ranked_lists:
        for rank, item_id in enumerate(ranked, start=1):
            fused[item_id] = fused.get(item_id, 0.0) + 1.0 / (k + rank)
    return fused


class RAGEngine:
    """Index and search knowledge chunks using Chroma + BM25 + RRF."""

    def __init__(self, persist_path: Path, collection_name: str = "knowledge_chunks") -> None:
        import chromadb

        self.persist_path = persist_path
        self.persist_path.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(self.persist_path))
        self.collection = self.client.get_or_create_collection(name=collection_name)

    def index_document(
        self,
        knowledge_base_id: str,
        document_id: str,
        source: str,
        chunks: list[str],
    ) -> int:
        """Index document chunks into Chroma."""

        self.delete_document(document_id)
        if not chunks:
            return 0

        ids = [f"{document_id}:{index}" for index in range(len(chunks))]
        metadatas: list[dict[str, str | int]] = [
            {
                "knowledge_base_id": knowledge_base_id,
                "document_id": document_id,
                "chunk_index": index,
                "source": source,
            }
            for index in range(len(chunks))
        ]
        embeddings = [embed_text(chunk) for chunk in chunks]
        self.collection.add(
            ids=ids,
            documents=chunks,
            metadatas=metadatas,
            embeddings=embeddings,
        )
        return len(chunks)

    def delete_document(self, document_id: str) -> None:
        """Delete all indexed chunks for one document."""

        self.collection.delete(where={"document_id": document_id})

    def search(
        self,
        knowledge_base_id: str,
        query: str,
        limit: int = 5,
    ) -> list[RAGSearchResult]:
        """Search chunks with vector retrieval, BM25, and RRF fusion."""

        chunks = self._load_chunks(knowledge_base_id)
        if not chunks:
            return []

        sparse_ranked = self._bm25_rank(query, chunks, limit)
        dense_ranked = self._dense_rank(knowledge_base_id, query, limit)
        fused_scores = rrf_fuse([dense_ranked, sparse_ranked])
        chunk_by_id = {chunk.id: chunk for chunk in chunks}
        ranked_ids = sorted(fused_scores, key=fused_scores.get, reverse=True)[:limit]
        return [
            RAGSearchResult(
                document_id=chunk_by_id[item_id].document_id,
                chunk_index=chunk_by_id[item_id].chunk_index,
                source=chunk_by_id[item_id].source,
                content=chunk_by_id[item_id].content,
                score=fused_scores[item_id],
            )
            for item_id in ranked_ids
            if item_id in chunk_by_id
        ]

    def _load_chunks(self, knowledge_base_id: str) -> list[RAGChunk]:
        """Load all chunks for one knowledge base from Chroma."""

        result = self.collection.get(
            where={"knowledge_base_id": knowledge_base_id},
            include=["documents", "metadatas"],
        )
        ids = result.get("ids", [])
        documents = result.get("documents", [])
        metadatas = result.get("metadatas", [])
        chunks: list[RAGChunk] = []
        for item_id, document, metadata in zip(ids, documents, metadatas, strict=False):
            resolved_metadata: dict[str, Any] = metadata or {}
            chunks.append(
                RAGChunk(
                    id=str(item_id),
                    document_id=str(resolved_metadata.get("document_id", "")),
                    chunk_index=int(resolved_metadata.get("chunk_index", 0)),
                    source=str(resolved_metadata.get("source", "")),
                    content=str(document or ""),
                )
            )
        return chunks

    def _bm25_rank(self, query: str, chunks: list[RAGChunk], limit: int) -> list[str]:
        """Return chunk ids ranked by BM25 score."""

        from rank_bm25 import BM25Okapi

        tokenized_corpus = [tokenize_text(chunk.content) for chunk in chunks]
        bm25 = BM25Okapi(tokenized_corpus)
        scores = bm25.get_scores(tokenize_text(query))
        ranked = sorted(
            zip(chunks, scores, strict=False),
            key=lambda item: float(item[1]),
            reverse=True,
        )
        return [chunk.id for chunk, score in ranked[:limit] if float(score) >= 0.0]

    def _dense_rank(self, knowledge_base_id: str, query: str, limit: int) -> list[str]:
        """Return chunk ids ranked by Chroma vector distance."""

        result = self.collection.query(
            query_embeddings=[embed_text(query)],
            n_results=limit,
            where={"knowledge_base_id": knowledge_base_id},
            include=["distances"],
        )
        ids = result.get("ids", [[]])[0]
        return [str(item_id) for item_id in ids]

"""Document processing helpers for the RAG pipeline."""

from __future__ import annotations

import re
from pathlib import Path


SUPPORTED_EXTENSIONS = {".txt", ".md", ".csv"}
MAX_DOCUMENT_BYTES = 20 * 1024 * 1024


def sanitize_filename(filename: str) -> str:
    """Return a filesystem-safe filename."""

    sanitized = re.sub(r"[^A-Za-z0-9._-]+", "_", filename).strip("._")
    return sanitized or "document.txt"


def ensure_supported_filename(filename: str) -> None:
    """Validate a document filename extension."""

    extension = Path(filename).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise ValueError(f"Unsupported document type: {extension}. Supported: {supported}")


def ensure_content_size(content: str) -> int:
    """Validate document content size and return UTF-8 byte length."""

    content_size = len(content.encode("utf-8"))
    if content_size > MAX_DOCUMENT_BYTES:
        raise ValueError("Document content exceeds the 20MB upload limit")
    return content_size


def chunk_text(text: str, chunk_size: int = 512, overlap: int = 64) -> list[str]:
    """Split text into overlapping chunks using a character approximation."""

    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return []
    if chunk_size <= overlap:
        raise ValueError("chunk_size must be greater than overlap")

    chunks: list[str] = []
    start = 0
    while start < len(normalized):
        end = min(start + chunk_size, len(normalized))
        chunks.append(normalized[start:end])
        if end == len(normalized):
            break
        start = end - overlap
    return chunks


def save_document_content(
    base_dir: Path,
    knowledge_base_id: str,
    document_id: str,
    filename: str,
    content: str,
) -> Path:
    """Persist uploaded document content and return a relative storage key."""

    ensure_supported_filename(filename)
    ensure_content_size(content)
    safe_filename = sanitize_filename(filename)
    relative_path = Path("files") / knowledge_base_id / document_id / safe_filename
    target_dir = base_dir / relative_path.parent
    target_dir.mkdir(parents=True, exist_ok=True)
    target_path = base_dir / relative_path
    target_path.write_text(content, encoding="utf-8")
    return relative_path

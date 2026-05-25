"""Shared model helpers."""

from __future__ import annotations

from uuid import uuid4


def generate_uuid() -> str:
    """Generate a UUID string for primary keys."""

    return str(uuid4())

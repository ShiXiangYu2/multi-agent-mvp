"""Asynchronous audit batch writer placeholder."""

from __future__ import annotations

import asyncio
from typing import Any


class AuditBatchWriter:
    """Collect audit payloads for asynchronous persistence."""

    def __init__(self) -> None:
        self._queue: asyncio.Queue[dict[str, Any]] = asyncio.Queue()

    async def enqueue(self, payload: dict[str, Any]) -> None:
        """Add one audit payload to the writer queue."""

        await self._queue.put(payload)

    async def drain(self) -> list[dict[str, Any]]:
        """Drain queued audit payloads for tests or shutdown."""

        payloads: list[dict[str, Any]] = []
        while not self._queue.empty():
            payloads.append(await self._queue.get())
            self._queue.task_done()
        return payloads

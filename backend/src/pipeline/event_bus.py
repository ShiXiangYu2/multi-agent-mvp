"""Async EventBus for routing platform messages into the Pipeline."""

from __future__ import annotations

import asyncio

from src.pipeline.scheduler import PipelineScheduler
from src.pipeline.stage import PipelineEvent


class EventBus:
    """Single-entry async queue for pipeline events."""

    def __init__(self, scheduler: PipelineScheduler | None = None) -> None:
        self.scheduler = scheduler
        self._queue: asyncio.Queue[PipelineEvent] = asyncio.Queue()

    async def publish(self, event: PipelineEvent) -> None:
        """Publish one event into the bus."""

        await self._queue.put(event)

    async def dispatch_once(self) -> PipelineEvent | None:
        """Consume and route one queued event to the configured scheduler."""

        if self._queue.empty():
            return None
        event = await self._queue.get()
        try:
            if self.scheduler is not None:
                await self.scheduler.execute(event)
            return event
        finally:
            self._queue.task_done()

    async def drain(self) -> list[PipelineEvent]:
        """Dispatch all queued events and return them in consumption order."""

        events: list[PipelineEvent] = []
        while not self._queue.empty():
            event = await self.dispatch_once()
            if event is not None:
                events.append(event)
        return events

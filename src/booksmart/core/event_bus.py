"""Lightweight async event bus for inter-module communication.

Events: AbsorptionDetected, ProgramDetected, DeltaUpdate,
         LiquidityChange, SignalGenerated, etc.
Subscribers register by event type.
Used to decouple indicators from AI engine and Telegram delivery.
"""

from __future__ import annotations

import asyncio
import inspect
import logging
from collections import defaultdict
from typing import Any, Callable

logger = logging.getLogger(__name__)


class EventBus:
    """In-process async pub/sub event bus.

    Usage::

        bus = EventBus()

        # Subscribe - handler can be sync or async
        bus.subscribe(TradeEvent, my_handler)

        # Publish - fires all matching handlers concurrently
        await bus.publish(TradeEvent(...))

        # Or publish from sync code (fire-and-forget into the running loop)
        bus.publish_sync(TradeEvent(...))
    """

    def __init__(self) -> None:
        self._subscribers: dict[type, list[Callable]] = defaultdict(list)
        self._loop: asyncio.AbstractEventLoop | None = None

    def subscribe(self, event_type: type, handler: Callable) -> None:
        """Register *handler* to be called whenever *event_type* is published."""
        self._subscribers[event_type].append(handler)
        logger.debug(
            "Subscribed %s to %s (total: %d)",
            getattr(handler, "__name__", repr(handler)),
            event_type.__name__,
            len(self._subscribers[event_type]),
        )

    def unsubscribe(self, event_type: type, handler: Callable) -> None:
        """Remove a previously registered handler."""
        handlers = self._subscribers.get(event_type)
        if handlers:
            try:
                handlers.remove(handler)
            except ValueError:
                pass

    async def publish(self, event: Any) -> None:
        """Publish an event, invoking all subscribers concurrently."""
        event_type = type(event)
        handlers = self._subscribers.get(event_type, [])
        if not handlers:
            return

        tasks: list[asyncio.Task | Any] = []
        for handler in handlers:
            try:
                if inspect.iscoroutinefunction(handler):
                    tasks.append(asyncio.create_task(handler(event)))
                else:
                    handler(event)
            except Exception:
                logger.exception(
                    "Error in event handler %s for %s",
                    getattr(handler, "__name__", repr(handler)),
                    event_type.__name__,
                )

        # Await async tasks and log any exceptions
        for task in tasks:
            try:
                await task
            except Exception:
                logger.exception("Async handler error for %s", event_type.__name__)

    def publish_sync(self, event: Any) -> None:
        """Fire-and-forget publish from synchronous code.

        Schedules the publish coroutine onto the running event loop.
        If no loop is running, the event is silently dropped.
        """
        try:
            loop = asyncio.get_running_loop()
            loop.create_task(self.publish(event))
        except RuntimeError:
            logger.warning("No running event loop — event dropped: %s", type(event).__name__)

    def subscriber_count(self, event_type: type) -> int:
        return len(self._subscribers.get(event_type, []))

    def clear(self) -> None:
        """Remove all subscribers."""
        self._subscribers.clear()

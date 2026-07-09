"""E2E test fixtures and WebSocket test client helper."""

from __future__ import annotations

import asyncio
import json
from typing import Any

import pytest
import websockets
from websockets.asyncio.client import ClientConnection


class WSTestClient:
    """WebSocket test client for E2E testing."""

    def __init__(self, url: str = "ws://localhost:8765", subprotocols: list[str] | None = None) -> None:
        self.url = url
        self.subprotocols = subprotocols
        self._ws: ClientConnection | None = None
        self._events: list[dict[str, Any]] = []
        self._receive_task: asyncio.Task[None] | None = None

    async def connect(self) -> None:
        """Establish WebSocket connection."""
        try:
            self._ws = await websockets.connect(self.url, subprotocols=self.subprotocols)
        except (OSError, websockets.exceptions.InvalidHandshake) as exc:
            pytest.skip(f"Live WebSocket server unavailable at {self.url}: {exc}")
        self._events = []
        self._receive_task = asyncio.create_task(self._receive_loop())

    async def _receive_loop(self) -> None:
        """Background task to receive and store events."""
        if self._ws is None:
            return
        try:
            async for message in self._ws:
                try:
                    event = json.loads(message)
                    self._events.append(event)
                except json.JSONDecodeError:
                    pass
        except websockets.exceptions.ConnectionClosed:
            pass
        except asyncio.CancelledError:
            pass

    async def wait_for_event(
        self,
        event_type: str,
        timeout: float = 10.0,
    ) -> dict[str, Any]:
        """Wait for a specific event type, return first match.

        Args:
            event_type: The eventType value to wait for
            timeout: Maximum seconds to wait

        Returns:
            The matching event dict

        Raises:
            TimeoutError: If no matching event received within timeout
        """
        deadline = asyncio.get_event_loop().time() + timeout
        check_interval = 0.1

        while asyncio.get_event_loop().time() < deadline:
            for event in self._events:
                if event.get("eventType") == event_type:
                    return event
            await asyncio.sleep(check_interval)

        raise TimeoutError(f"No {event_type} event received within {timeout}s")

    async def collect(self, duration: float) -> list[dict[str, Any]]:
        """Collect all events for N seconds.

        Args:
            duration: Seconds to collect events

        Returns:
            List of all events received during the duration
        """
        start_count = len(self._events)
        await asyncio.sleep(duration)
        return self._events[start_count:]

    async def disconnect(self) -> None:
        """Close WebSocket connection."""
        if self._receive_task is not None:
            self._receive_task.cancel()
            try:
                await self._receive_task
            except asyncio.CancelledError:
                pass
            self._receive_task = None

        if self._ws is not None:
            await self._ws.close()
            self._ws = None

    @property
    def is_connected(self) -> bool:
        """Check if WebSocket is connected."""
        if self._ws is None:
            return False
        try:
            from websockets.protocol import State

            return self._ws.state == State.OPEN
        except (AttributeError, ImportError):
            return True

    @property
    def events(self) -> list[dict[str, Any]]:
        """Get all received events."""
        return self._events


@pytest.fixture
async def ws_client() -> WSTestClient:
    """Pytest fixture that connects and disconnects automatically."""
    client = WSTestClient()
    await client.connect()
    yield client
    await client.disconnect()


@pytest.fixture
def ws_client_factory() -> type[WSTestClient]:
    """Factory fixture to create multiple clients."""
    return WSTestClient

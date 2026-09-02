"""In-memory stand-in for a websockets server connection.

Covers the send-only depth WebSocketServer's outbound path needs. Three
`FakeWS` doubles under tests/websocket/ fake the same type at a duplex depth
this one does not reach (they add `recv`); a duplex test wants one of those.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field


# eq=False keeps identity hashing: WebSocketServer holds clients in a set.
@dataclass(eq=False)
class FakeWebSocket:
    remote_address: tuple[str, int] = ("127.0.0.1", 8765)
    subprotocol: str | None = None
    send_blocker: asyncio.Event | None = None
    send_started: asyncio.Event = field(default_factory=asyncio.Event)
    sent_messages: list[str | bytes] = field(default_factory=list)

    async def send(self, message: str | bytes) -> None:
        self.send_started.set()
        if self.send_blocker is not None:
            await self.send_blocker.wait()
        self.sent_messages.append(message)

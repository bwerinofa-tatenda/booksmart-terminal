"""In-memory stand-in for the nats-py client, no broker required."""

from __future__ import annotations

from typing import Awaitable, Callable


class FakeMsg:
    """The two attributes NatsFeed reads off an inbound nats Msg."""

    def __init__(self, subject: str, data: bytes):
        self.subject = subject
        self.data = data


class FakeSubscription:
    def __init__(self, subject: str, callback: Callable[..., Awaitable[None]]):
        self.subject = subject
        self.callback = callback


class FakeNatsClient:
    """Records publishes and dispatches inbound messages to the handlers.

    `subscribe` keeps the real client's parameter ORDER, queue ahead of cb, so
    a positional callback fails here exactly as it would against a broker.
    """

    def __init__(self):
        self.is_connected = True
        self.subscriptions: list[FakeSubscription] = []
        # (subject, payload-bytes)
        self.published: list[tuple[str, bytes]] = []

    async def subscribe(
        self,
        subject: str,
        queue: str = "",
        cb: Callable[..., Awaitable[None]] | None = None,
        **kwargs,
    ) -> FakeSubscription:
        if cb is None:
            raise TypeError(
                f"FakeNatsClient.subscribe({subject!r}) needs cb=; the real client's "
                "future-based and iterator modes are not faked here"
            )
        sub = FakeSubscription(subject, cb)
        self.subscriptions.append(sub)
        return sub

    async def publish(self, subject: str, payload: bytes = b"") -> None:
        self.published.append((subject, payload))

    async def drain(self) -> None:
        self.is_connected = False

    def _matches_wildcard(self, sub_subject: str, msg_subject: str) -> bool:
        if sub_subject.endswith(">"):
            prefix = sub_subject[:-1]
            return msg_subject.startswith(prefix)
        return sub_subject == msg_subject

    async def dispatch(self, subject: str, payload: bytes) -> None:
        """Deliver a message to every matching subscription's callback."""
        msg = FakeMsg(subject, payload)
        for sub in self.subscriptions:
            if self._matches_wildcard(sub.subject, subject):
                await sub.callback(msg)

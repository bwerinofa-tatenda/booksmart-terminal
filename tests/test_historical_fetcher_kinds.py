from __future__ import annotations

import asyncio
import json
from datetime import datetime, timezone
from typing import Any

import pytest

try:  # pragma: no cover - import guard
    import msgpack

    from booksmart.feeds.historical import HistoricalBarFetcher, _decode_bar

    HAS_DEPS = True
except ImportError:
    HAS_DEPS = False

pytestmark = pytest.mark.skipif(not HAS_DEPS, reason="msgpack not installed")


class _FakeSubscription:
    def __init__(self, fake_nats: "_FakeNats", subject: str) -> None:
        self._fake_nats = fake_nats
        self._subject = subject

    async def unsubscribe(self) -> None:
        self._fake_nats.unsubscribe(self._subject)


class _FakeNats:
    def __init__(self) -> None:
        self._handlers: dict[str, Any] = {}
        self.published: list[tuple[str, bytes]] = []

    async def subscribe(self, subject: str, *, cb):
        self._handlers[subject] = cb
        return _FakeSubscription(self, subject)

    def unsubscribe(self, subject: str) -> None:
        self._handlers.pop(subject, None)

    async def publish(self, subject: str, data: bytes) -> None:
        self.published.append((subject, data))

    async def deliver_status(self, payload: dict[str, Any]) -> None:
        cb = self._handlers.get("rithmic.history.status")
        if cb is not None:
            await cb(type("_Msg", (), {"data": json.dumps(payload).encode()})())


async def test_history_command_includes_bar_kind_and_second_period():
    nats = _FakeNats()
    fetcher = HistoricalBarFetcher(nats)
    start = datetime(2026, 5, 18, 4, 0, tzinfo=timezone.utc)
    end = datetime(2026, 5, 18, 4, 30, tzinfo=timezone.utc)

    fetch_task = asyncio.create_task(
        fetcher.fetch_minute_bars(
            symbol="GCM6",
            exchange="COMEX",
            start_utc=start,
            end_utc=end,
            timeout_s=2.0,
            bar_kind="second",
            bar_period_seconds=15,
        )
    )

    for _ in range(50):
        if nats.published:
            break
        await asyncio.sleep(0.01)

    assert nats.published
    subject, payload = nats.published[0]
    assert subject == "rithmic.command"
    cmd = json.loads(payload.decode())
    assert cmd["bar_kind"] == "second"
    assert cmd["bar_period_seconds"] == 15
    request_id = cmd["request_id"]

    await nats.deliver_status(
        {"request_id": request_id, "status": "empty", "bar_count": 0, "error": None}
    )
    await asyncio.wait_for(fetch_task, timeout=2.0)


def test_decode_bar_profile_arrays_present():
    payload = msgpack.packb(
        [
            "req-123",
            "GCM6",
            "COMEX",
            1_717_500_000,
            0,
            2350.1,
            2351.0,
            2349.8,
            2350.7,
            120,
            50,
            70,
            33,
            None,
            [2349.9, 2350.0],
            [10, 20],
            [30, 40],
            [5, 6],
        ],
        use_bin_type=True,
    )

    bar = _decode_bar(payload)

    assert bar is not None
    assert bar.profile_prices == [2349.9, 2350.0]
    assert bar.profile_bid_volumes == [10, 20]
    assert bar.profile_ask_volumes == [30, 40]
    assert bar.profile_no_aggressor_volumes == [5, 6]
    assert bar.settlement_price is None


def test_decode_bar_optional_keys_absent_default_to_none():
    payload = msgpack.packb(
        [
            "req-123",
            "GCM6",
            "COMEX",
            1_717_500_000,
            0,
            2350.1,
            2351.0,
            2349.8,
            2350.7,
            120,
            50,
            70,
            33,
        ],
        use_bin_type=True,
    )

    bar = _decode_bar(payload)

    assert bar is not None
    assert bar.settlement_price is None
    assert bar.profile_prices is None
    assert bar.profile_bid_volumes is None
    assert bar.profile_ask_volumes is None
    assert bar.profile_no_aggressor_volumes is None

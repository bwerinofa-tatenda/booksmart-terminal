"""Unit tests for HistoricalBarFetcher.

The fetcher communicates with the C# bridge over NATS:
  * publishes ``history_replay`` JSON to ``rithmic.command``
  * consumes MessagePack ``HistoricalBar`` rows from
    ``rithmic.history.bars.{sym}.{exch}``
  * waits for a JSON status on ``rithmic.history.status``

These tests stub the NATS client to verify the request/response
handshake without needing a live broker.
"""

from __future__ import annotations

import asyncio
import json
from datetime import datetime, timezone
from typing import Any

import pytest

try:  # pragma: no cover - import guard
    import msgpack  # noqa: F401

    from booksmart.feeds.historical import HistoricalBarFetcher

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
    """Minimal stand-in for the NATS client used by HistoricalBarFetcher."""

    def __init__(self) -> None:
        self.is_connected = True
        self._handlers: dict[str, Any] = {}
        self.published: list[tuple[str, bytes]] = []

    async def subscribe(self, subject: str, *, cb):
        self._handlers[subject] = cb
        return _FakeSubscription(self, subject)

    def unsubscribe(self, subject: str) -> None:
        self._handlers.pop(subject, None)

    async def publish(self, subject: str, data: bytes) -> None:
        self.published.append((subject, data))

    async def deliver_bar(self, subject: str, payload: bytes) -> None:
        cb = self._handlers.get(subject)
        if cb is not None:
            await cb(_FakeMessage(payload))

    async def deliver_status(self, payload: dict) -> None:
        cb = self._handlers.get("rithmic.history.status")
        if cb is not None:
            await cb(_FakeMessage(json.dumps(payload).encode()))


class _FakeMessage:
    def __init__(self, data: bytes) -> None:
        self.data = data


def _pack_bar(
    *,
    request_id: str,
    symbol: str = "GCM6",
    exchange: str = "COMEX",
    ssboe: int = 1_700_000_000,
    close_price: float = 4500.0,
    bid_volume: int = 30,
    ask_volume: int = 70,
) -> bytes:
    """Serialise a HistoricalBar in the array format the bridge sends.

    Keys mirror ``services/rithmic-bridge/src/Models/HistoricalBar.cs``.
    """
    bar = [
        request_id,            # 0
        symbol,                # 1
        exchange,              # 2
        ssboe,                 # 3
        0,                     # 4 usecs
        close_price - 1.0,     # 5 open
        close_price + 0.5,     # 6 high
        close_price - 1.5,     # 7 low
        close_price,           # 8 close
        bid_volume + ask_volume,  # 9 volume
        bid_volume,            # 10 bid_volume
        ask_volume,            # 11 ask_volume
        5,                     # 12 num_trades
    ]
    return msgpack.packb(bar, use_bin_type=True)


async def test_fetch_returns_bars_when_status_complete():
    nats = _FakeNats()
    fetcher = HistoricalBarFetcher(nats)

    start = datetime(2026, 5, 18, 4, 0, tzinfo=timezone.utc)
    end = datetime(2026, 5, 18, 6, 30, tzinfo=timezone.utc)

    fetch_task = asyncio.create_task(
        fetcher.fetch_minute_bars(
            symbol="GCM6",
            exchange="COMEX",
            start_utc=start,
            end_utc=end,
            timeout_s=2.0,
        )
    )

    # Wait briefly for the fetcher to register subscriptions and publish
    # the command, then peek at the published request to extract the
    # request_id and feed bars + status back through the fake nats.
    for _ in range(50):
        if nats.published:
            break
        await asyncio.sleep(0.01)

    assert nats.published, "fetcher must publish history_replay command"
    subject, payload = nats.published[0]
    assert subject == "rithmic.command"
    cmd = json.loads(payload.decode())
    assert cmd["action"] == "history_replay"
    assert cmd["symbol"] == "GCM6"
    assert cmd["exchange"] == "COMEX"
    assert cmd["start_ssboe"] == int(start.timestamp())
    assert cmd["finish_ssboe"] == int(end.timestamp())
    assert cmd["bar_period_minutes"] == 1
    request_id = cmd["request_id"]

    await nats.deliver_bar(
        "rithmic.history.bars.GCM6.COMEX",
        _pack_bar(request_id=request_id, ssboe=1_700_000_000),
    )
    await nats.deliver_bar(
        "rithmic.history.bars.GCM6.COMEX",
        _pack_bar(request_id=request_id, ssboe=1_700_000_060, close_price=4502.0),
    )
    await nats.deliver_status(
        {"request_id": request_id, "status": "complete", "bar_count": 2, "error": None}
    )

    bars, status = await asyncio.wait_for(fetch_task, timeout=2.0)

    assert len(bars) == 2
    assert status["status"] == "complete"
    assert status["bar_count"] == 2
    assert bars[0].symbol == "GCM6"
    assert bars[0].close_price == 4500.0
    assert bars[0].bid_volume == 30
    assert bars[0].ask_volume == 70


async def test_fetch_ignores_bars_for_other_request_ids():
    nats = _FakeNats()
    fetcher = HistoricalBarFetcher(nats)

    start = datetime(2026, 5, 18, 5, 0, tzinfo=timezone.utc)
    end = datetime(2026, 5, 18, 6, 0, tzinfo=timezone.utc)

    fetch_task = asyncio.create_task(
        fetcher.fetch_minute_bars(
            symbol="GCM6",
            exchange="COMEX",
            start_utc=start,
            end_utc=end,
            timeout_s=2.0,
        )
    )

    for _ in range(50):
        if nats.published:
            break
        await asyncio.sleep(0.01)
    request_id = json.loads(nats.published[0][1].decode())["request_id"]

    # A bar from a stale concurrent recovery — must be ignored.
    await nats.deliver_bar(
        "rithmic.history.bars.GCM6.COMEX",
        _pack_bar(request_id="stale-id", close_price=999.0),
    )
    # And one matching ours — must be kept.
    await nats.deliver_bar(
        "rithmic.history.bars.GCM6.COMEX",
        _pack_bar(request_id=request_id, close_price=4501.0),
    )
    await nats.deliver_status(
        {"request_id": request_id, "status": "complete", "bar_count": 1, "error": None}
    )

    bars, status = await asyncio.wait_for(fetch_task, timeout=2.0)

    assert status["status"] == "complete"
    assert [bar.close_price for bar in bars] == [4501.0]


async def test_fetch_returns_timeout_status_when_bridge_silent():
    nats = _FakeNats()
    fetcher = HistoricalBarFetcher(nats)

    start = datetime(2026, 5, 18, 4, 0, tzinfo=timezone.utc)
    end = datetime(2026, 5, 18, 6, 0, tzinfo=timezone.utc)

    bars, status = await fetcher.fetch_minute_bars(
        symbol="GCM6",
        exchange="COMEX",
        start_utc=start,
        end_utc=end,
        timeout_s=0.2,
    )

    assert bars == []
    assert status["status"] == "timeout"
    # Timeout with 0 bars triggers one retry, so 2 commands published
    cmds = [s for s, _ in nats.published if s == "rithmic.command"]
    assert len(cmds) == 2


async def test_fetch_retries_once_on_initial_timeout():
    """First attempt times out with 0 bars; retry succeeds."""
    nats = _FakeNats()
    fetcher = HistoricalBarFetcher(nats)

    start = datetime(2026, 5, 18, 4, 0, tzinfo=timezone.utc)
    end = datetime(2026, 5, 18, 6, 0, tzinfo=timezone.utc)

    fetch_task = asyncio.create_task(
        fetcher.fetch_minute_bars(
            symbol="GCM6",
            exchange="COMEX",
            start_utc=start,
            end_utc=end,
            timeout_s=0.3,
        )
    )

    # Wait for the first attempt to time out and the retry to publish
    # (first timeout ~0.3s + 2s sleep + retry publish).
    # We monitor for the second command publication.
    for _ in range(500):
        cmds = [p for s, p in nats.published if s == "rithmic.command"]
        if len(cmds) >= 2:
            break
        await asyncio.sleep(0.02)

    assert len(cmds) >= 2, "retry must publish a second command"

    # Extract the retry's request_id and feed bars + complete status
    retry_cmd = json.loads(cmds[-1].decode())
    retry_request_id = retry_cmd["request_id"]

    await nats.deliver_bar(
        "rithmic.history.bars.GCM6.COMEX",
        _pack_bar(request_id=retry_request_id, ssboe=1_700_000_000),
    )
    await nats.deliver_status(
        {"request_id": retry_request_id, "status": "complete", "bar_count": 1, "error": None}
    )

    bars, status = await asyncio.wait_for(fetch_task, timeout=5.0)

    assert len(bars) == 1
    assert status["status"] == "complete"


async def test_fetch_skips_non_positive_window():
    nats = _FakeNats()
    fetcher = HistoricalBarFetcher(nats)

    now = datetime(2026, 5, 18, 6, 0, tzinfo=timezone.utc)

    bars, status = await fetcher.fetch_minute_bars(
        symbol="GCM6",
        exchange="COMEX",
        start_utc=now,
        end_utc=now,
        timeout_s=1.0,
    )

    assert bars == []
    assert status["status"] == "skipped"
    assert nats.published == []

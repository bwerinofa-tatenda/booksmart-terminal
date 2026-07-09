"""Chart-history dispatch tests for bars and large trades."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

import pytest

from booksmart.config import WebSocketAuthConfig
from booksmart.core.event_bus import EventBus
from booksmart.feeds.bars.series import Bar
from booksmart.websocket import auth as ws_auth
from booksmart.websocket import serializers
from booksmart.websocket.server import WebSocketServer, _UnknownAction


def _make_auth_config() -> WebSocketAuthConfig:
    return WebSocketAuthConfig(
        passphrase_hash=ws_auth.hash_passphrase("test-pass"),
        secret="test-secret-0123456789abcdef0123456789abcdef",
    )


def _make_server(
    *,
    bar_repo=None,
    large_trade_repo=None,
) -> WebSocketServer:
    return WebSocketServer(
        EventBus(),
        port=0,
        auth_config=_make_auth_config(),
        bar_repo=bar_repo,
        large_trade_repo=large_trade_repo,
    )


@dataclass
class _FakeBarRepo:
    instrument: str | None = "GCQ6"
    bars: list[Bar] = field(default_factory=list)
    resolve_calls: list[tuple[str, int, int]] = field(default_factory=list)
    load_calls: list[tuple[str, int, int]] = field(default_factory=list)

    async def resolve_front_month_instrument(
        self,
        root: str,
        start_epoch: int,
        end_epoch: int,
    ) -> str | None:
        self.resolve_calls.append((root, start_epoch, end_epoch))
        return self.instrument

    async def load_range(self, instrument: str, start_epoch: int, end_epoch: int) -> list[Bar]:
        self.load_calls.append((instrument, start_epoch, end_epoch))
        return list(self.bars)


@dataclass
class _FakeLargeTradeRepo:
    rows: list[dict]
    calls: list[tuple[str, int]] = field(default_factory=list)

    async def load_recent(self, instrument: str, *, limit: int = 50) -> list[dict]:
        self.calls.append((instrument, limit))
        return list(self.rows)


def test_normalize_bar_shape() -> None:
    bar = Bar(
        epoch=1_700_000_000,
        open=2350.0,
        high=2351.0,
        low=2349.5,
        close=2350.5,
        volume=120,
        bid_volume=55,
        ask_volume=65,
        num_trades=12,
    )

    assert serializers.normalize_bar(bar) == {
        "time": 1_700_000_000,
        "open": 2350.0,
        "high": 2351.0,
        "low": 2349.5,
        "close": 2350.5,
        "volume": 120,
        "bidVolume": 55,
        "askVolume": 65,
    }


def test_normalize_large_trade_shape() -> None:
    row = {
        "ts": datetime(2026, 6, 20, 12, 0, tzinfo=timezone.utc),
        "instrument": "GCQ6",
        "threshold_contracts": 20,
        "trade_volume": 48,
        "side": "SELL",
        "price": 2352.25,
        "trade_id": "trade-7",
    }

    assert serializers.normalize_large_trade(row) == {
        "trade_id": "trade-7",
        "instrument": "GCQ6",
        "exchange_timestamp": "2026-06-20T12:00:00+00:00",
        "price": 2352.25,
        "volume": 48,
        "side": "SELL",
    }


async def test_dispatch_get_bars_returns_normalized_payload_and_clamps_limit() -> None:
    end = 1_700_000_600
    bar_repo = _FakeBarRepo(
        instrument="GCQ6",
        bars=[
            Bar(
                epoch=end - 60,
                open=2350.0,
                high=2351.0,
                low=2349.5,
                close=2350.5,
                volume=120,
                bid_volume=55,
                ask_volume=65,
                num_trades=12,
            )
        ],
    )
    server = _make_server(bar_repo=bar_repo)

    out = await server._dispatch_history_action(
        "get_bars",
        {"root": "GC", "limit": 99_999, "end": end},
    )

    expected_start = end - 5000 * 60
    assert bar_repo.resolve_calls == [("GC", expected_start, end)]
    assert bar_repo.load_calls == [("GCQ6", expected_start, end)]
    assert out == {
        "instrument": "GCQ6",
        "bars": [serializers.normalize_bar(bar_repo.bars[0])],
    }


async def test_dispatch_get_large_trades_returns_normalized_rows_and_clamps_limit() -> None:
    row = {
        "ts": datetime(2026, 6, 20, 12, 0, tzinfo=timezone.utc),
        "instrument": "GCQ6",
        "threshold_contracts": 20,
        "trade_volume": 52,
        "side": "BUY",
        "price": 2351.75,
        "trade_id": "trade-9",
    }
    large_trade_repo = _FakeLargeTradeRepo(rows=[row])
    server = _make_server(large_trade_repo=large_trade_repo)

    out = await server._dispatch_history_action(
        "get_large_trades",
        {"instrument": "GCQ6", "limit": 9999, "threshold": 30},
    )

    assert large_trade_repo.calls == [("GCQ6", 500)]
    assert out == [serializers.normalize_large_trade(row)]


async def test_dispatch_history_returns_empty_shapes_without_repos() -> None:
    server = _make_server()

    bars = await server._dispatch_history_action("get_bars", {"root": "GC"})
    trades = await server._dispatch_history_action(
        "get_large_trades",
        {"instrument": "GCQ6"},
    )

    assert bars == {"instrument": "", "bars": []}
    assert trades == []


async def test_dispatch_history_unknown_action_still_raises() -> None:
    server = _make_server()

    with pytest.raises(_UnknownAction):
        await server._dispatch_history_action("unknown_action", {})

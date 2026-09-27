"""HELLO payload + emission tests (frontend v2 plan §4.1)."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, MagicMock

from booksmart.config import WebSocketAuthConfig
from booksmart.core.event_bus import EventBus
from booksmart.websocket import auth as ws_auth
from booksmart.websocket.hello import (
    RETENTION_DAYS,
    SESSIONS,
    WS_CONTRACT_VERSION,
    build_hello,
)
from booksmart.websocket.server import WebSocketServer


def _make_server() -> WebSocketServer:
    return WebSocketServer(
        EventBus(),
        port=0,
        auth_config=WebSocketAuthConfig(
            passphrase_hash=ws_auth.hash_passphrase("test-pass"),
            secret="test-secret-0123456789abcdef0123456789abcdef",
        ),
    )


def test_build_hello_shape() -> None:
    hello = build_hello()
    assert hello["eventType"] == "HELLO"
    assert set(hello["data"].keys()) == {"product", "server"}

    product = hello["data"]["product"]
    assert set(product.keys()) == {
        "product_id",
        "root_symbol",
        "exchange",
        "name",
        "tick_size",
        "tick_value",
        "price_decimals",
        "contract",
        "roll_epoch",
        "sessions",
        "market_hours",
    }
    # Default (no BOOKSMART_PROFILE) resolves to GC.
    assert product["product_id"] == "GC"
    assert product["root_symbol"] == "GC"
    assert product["exchange"] == "COMEX"
    assert product["price_decimals"] == 1
    assert product["tick_size"] == 0.1
    # Front-month contract from the active-instrument provider.
    assert isinstance(product["contract"], str) and product["contract"].startswith("GC")


def test_hello_carries_the_exchange_calendar() -> None:
    """The client resolves its range presets off this block and nothing else.

    Only the four fields a trading-day walk-back reads are sent. The daily
    maintenance break and ES/NQ's extra halt are deliberately absent: a break
    does not close a trading DAY, so it cannot move a preset boundary.
    """
    cal = build_hello()["data"]["product"]["market_hours"]
    assert set(cal.keys()) == {"tz", "open", "close", "holidays"}
    assert cal["tz"] == "America/New_York"
    assert cal["open"] == "18:00"
    assert cal["close"] == "17:00"
    assert cal["holidays"][0] == "2026-01-01"
    assert "2026-09-07" in cal["holidays"]
    assert len(cal["holidays"]) == 9


def test_roll_epoch_is_null_until_something_rolls() -> None:
    """D13's marker is absent by default, and that is the honest answer.

    A process that has never rolled has no roll to mark. Zero would be a
    perfectly good epoch, in 1970, so the empty answer has to be null.
    """
    assert build_hello()["data"]["product"]["roll_epoch"] is None


def test_roll_epoch_is_the_providers_stamp_in_whole_seconds() -> None:
    """Seconds because the chart's whole time axis is in them: bar times, the
    overlay ring timestamps and every ``visibleIndexForTs`` argument are epoch
    seconds, so milliseconds here would be a unit that has to be divided at
    exactly one call site and is silently three orders out if it is not."""
    from datetime import datetime, timezone

    from booksmart.core import active_instrument as ai

    rolled_at = datetime(2026, 8, 17, 21, 15, tzinfo=timezone.utc)
    saved = ai._provider
    try:
        provider = ai.ActiveInstrumentProvider()
        provider.prime_initial_instrument("GCZ6:COMEX", confirmed_at=rolled_at)
        ai.set_active_instrument_provider(provider)

        assert build_hello()["data"]["product"]["roll_epoch"] == int(
            rolled_at.timestamp()
        )
    finally:
        ai._provider = saved


def test_build_hello_sessions_are_the_literal_4_session_table() -> None:
    sessions = build_hello()["data"]["product"]["sessions"]
    assert [s["name"] for s in sessions] == ["SYDNEY", "ASIA", "LONDON", "NEW_YORK"]
    for session in sessions:
        assert set(session.keys()) == {"name", "start_utc", "end_utc"}
    # Constant is the source of truth.
    assert sessions == [dict(s) for s in SESSIONS]


def test_build_hello_server_block() -> None:
    server = build_hello()["data"]["server"]
    assert server["ws_contract"] == WS_CONTRACT_VERSION == 2
    assert server["retention_days"] == RETENTION_DAYS
    # Honest unlimited retentions preserved as null.
    assert server["retention_days"]["bars"] is None
    assert server["retention_days"]["delta"] == 30
    assert server["retention_days"]["options_strikes"] == 90


async def test_get_hello_action_returns_hello() -> None:
    server = _make_server()
    out = await server._dispatch_history_action("get_hello", {})
    assert out == build_hello()


async def test_send_hello_on_connect_sends_hello_frame() -> None:
    server = _make_server()
    sent: list[str] = []
    ws = MagicMock()
    ws.send = AsyncMock(side_effect=lambda msg: sent.append(msg))
    ws.remote_address = ("127.0.0.1", 12345)
    server._client_formats[ws] = "json"

    await server._send_hello_on_connect(ws)

    assert len(sent) == 1
    payload = json.loads(sent[0])
    assert payload["eventType"] == "HELLO"
    assert payload["data"]["product"]["product_id"] == "GC"

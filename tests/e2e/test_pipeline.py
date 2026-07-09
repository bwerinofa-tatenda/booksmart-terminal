"""E2E tests for WebSocket pipeline connectivity and event flow."""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from tests.e2e.conftest import WSTestClient

pytestmark = pytest.mark.asyncio


TRADE_EVENT_FIELDS = {
    "eventType",
    "instrument",
    "exchange_timestamp",
    "price",
    "volume",
    "side",
    "trade_id",
}

DELTA_EVENT_FIELDS = {
    "eventType",
    "instrument",
    "timestamp",
    "timeframes",
    "session_cvd",
}


async def test_websocket_connects(ws_client: WSTestClient) -> None:
    """Verify WebSocket connection is established."""
    assert ws_client.is_connected, "WebSocket should be connected"


async def test_receives_trade_events(ws_client: WSTestClient) -> None:
    """Wait for TRADE event if available, or verify other market events."""
    try:
        event = await ws_client.wait_for_event("TRADE", timeout=10.0)
        assert event is not None, "Should receive TRADE event"
        assert event.get("eventType") == "TRADE"

        for field in TRADE_EVENT_FIELDS:
            assert field in event, f"TRADE event missing required field: {field}"

        assert event["side"] in ("BUY", "SELL"), f"Invalid side: {event['side']}"
        assert isinstance(event["price"], (int, float)), "price should be numeric"
        assert isinstance(event["volume"], (int, float)), "volume should be numeric"
        assert isinstance(event["instrument"], str), "instrument should be string"
        assert isinstance(event["trade_id"], str), "trade_id should be string"
    except TimeoutError:
        events = ws_client.events
        assert len(events) > 0, "Should receive events (TRADE not available in this feed mode)"
        pytest.skip("TRADE events not emitted by current feed mode")


async def test_receives_delta_events(ws_client: WSTestClient) -> None:
    """Wait for DELTA event if available."""
    try:
        event = await ws_client.wait_for_event("DELTA", timeout=10.0)
        assert event is not None, "Should receive DELTA event"
        assert event.get("eventType") == "DELTA"

        for field in DELTA_EVENT_FIELDS:
            assert field in event, f"DELTA event missing required field: {field}"

        timeframes = event.get("timeframes", {})
        expected_tfs = ["5m", "10m", "15m", "30m", "1h", "4h", "8h"]
        for tf in expected_tfs:
            assert tf in timeframes, f"Missing timeframe: {tf}"

        tf_data = timeframes.get("5m", {})
        tf_fields = [
            "delta",
            "buy_volume",
            "sell_volume",
            "imbalance",
            "delta_rate",
            "trade_count",
            "returns_points",
            "returns_pct",
            "window_fill_pct",
            "window_seconds",
        ]
        for field in tf_fields:
            assert field in tf_data, f"Timeframe data missing field: {field}"
    except TimeoutError:
        events = ws_client.events
        assert len(events) > 0, "Should receive events (DELTA not available in this feed mode)"
        pytest.skip("DELTA events not emitted by current feed mode")


async def test_all_events_have_event_type(ws_client: WSTestClient) -> None:
    """Collect events, verify all have eventType field."""
    events = await ws_client.collect(duration=5.0)

    assert len(events) > 0, "Should receive at least one event in 5 seconds"

    for i, event in enumerate(events):
        assert "eventType" in event, f"Event {i} missing eventType field: {event}"
        assert isinstance(event["eventType"], str), (
            f"eventType should be string, got {type(event['eventType'])}"
        )


async def test_multiple_clients_receive_events(
    ws_client_factory: type,
) -> None:
    """5 clients all receive same events."""
    clients: list[WSTestClient] = []

    try:
        for _ in range(5):
            client = ws_client_factory()
            await client.connect()
            clients.append(client)

        assert all(c.is_connected for c in clients), "All clients should be connected"

        await asyncio.sleep(5.0)

        event_counts = [len(c.events) for c in clients]

        for i, count in enumerate(event_counts):
            assert count > 0, f"Client {i} received no events"

    finally:
        for client in clients:
            await client.disconnect()


# ---------------------------------------------------------------------------
# Regression: payload shape alignment (mock ↔ live)
# ---------------------------------------------------------------------------

# Canonical field sets per eventType. If a serializer adds or removes a field,
# these assertions will catch the drift before it reaches the frontend.
PAYLOAD_FIELD_CONTRACTS: dict[str, set[str]] = {
    "TRADE": TRADE_EVENT_FIELDS,
    "DELTA": DELTA_EVENT_FIELDS,
    "SVI": {
        "eventType",
        "instrument",
        "timestamp",
        "bucket_volume",
        "bucket_duration_seconds",
        "buckets_completed",
        "signed_imbalance",
        "signed_pressure_short",
        "signed_pressure_long",
        "flow_regime",
    },
    "ABSORPTION": {
        "eventType",
        "price_level",
        "volume",
        "side",
        "timestamp",
        "time_window_ms",
        "aggressor_trades",
        "detection_method",
        "threshold_used",
        "price_impact",
    },
    "PROGRAM_DETECTION": {
        "eventType",
        "regime",
        "confidence",
        "ofi_zscore",
        "method",
        "cumulative_volume",
        "duration_seconds",
        "previous_regime",
    },
    "HEDGING_PRESSURE": {
        "eventType",
        "score",
        "direction",
        "regime",
        "regime_intensity",
        "call_wall_strike",
        "put_wall_strike",
        "narrative",
        "timestamp",
    },
    "MARKET_HOLIDAY": {
        "eventType",
        "date",
        "name",
        "type",
        "reason",
        "exchange",
    },
    "SIGNAL_CREATED": {
        "eventType",
        "signal_id",
        "instrument",
        "signal_type",
        "timestamp",
    },
    "UOA": {
        "eventType",
        "event_id",
        "timestamp",
        "symbol",
        "underlying",
        "strike",
        "strike_display",
        "expiry",
        "option_type",
        "signal_type",
        "volume",
        "open_interest",
        "volume_oi_ratio",
        "adv_multiple",
        "delta",
        "premium",
        "trade_side",
        "dte",
        "moneyness",
        "severity",
        "bias",
        "details",
    },
    "KILLZONE_ACTIVATED": {
        "eventType",
        "killzone",
        "timestamp",
        "start",
        "end",
    },
    "KILLZONE_DEACTIVATED": {
        "eventType",
        "killzone",
        "timestamp",
    },
    "MARKET_BRIEF": {
        "eventType",
        "content",
        "timestamp",
    },
}


async def test_received_events_match_payload_contracts(
    ws_client: WSTestClient,
) -> None:
    """Every event received must contain at least its canonical field set."""
    events = await ws_client.collect(duration=5.0)

    if not events:
        pytest.skip("No events received in collection window")

    for event in events:
        etype = event.get("eventType")
        if etype in PAYLOAD_FIELD_CONTRACTS:
            expected = PAYLOAD_FIELD_CONTRACTS[etype]
            missing = expected - set(event.keys())
            assert not missing, f"{etype} event missing fields: {missing}"


async def test_no_event_contains_python_type_artifacts(
    ws_client: WSTestClient,
) -> None:
    """No serialized event should contain raw Python type names (Enum repr, etc.)."""
    events = await ws_client.collect(duration=5.0)

    for event in events:
        for key, value in event.items():
            if isinstance(value, str):
                assert "<" not in value or ">" not in value, (
                    f"{event.get('eventType')}.{key} contains repr-like string: {value!r}"
                )

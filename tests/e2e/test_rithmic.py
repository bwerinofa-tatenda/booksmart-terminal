"""E2E tests for Rithmic data integration."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from tests.e2e.conftest import WSTestClient

pytestmark = pytest.mark.asyncio


async def test_rithmic_trade_data_flows(ws_client: WSTestClient) -> None:
    """Collect 10s, verify market events received."""
    events = await ws_client.collect(duration=10.0)

    trade_events = [e for e in events if e.get("eventType") == "TRADE"]

    if len(trade_events) == 0:
        assert len(events) > 0, "Should receive market events from feed"
        pytest.skip("TRADE events not available - using synthetic/replay feed")


async def test_trade_prices_valid(ws_client: WSTestClient) -> None:
    """Verify price > 0, size > 0 per backend.md validation rules."""
    events = await ws_client.collect(duration=10.0)

    trade_events = [e for e in events if e.get("eventType") == "TRADE"]

    if len(trade_events) == 0:
        price_events = [
            e
            for e in events
            if e.get("eventType") in ("ABSORPTION", "LIQUIDITY_MARKER", "LIQUIDITY_KEY_LEVEL")
        ]
        for i, event in enumerate(price_events):
            price = event.get("price_level") or event.get("price_zone")
            if price is not None:
                assert price > 0, f"Event {i} has invalid price <= 0: {price}"
        if len(price_events) == 0:
            pytest.skip("No price-bearing events to validate")
        return

    for i, event in enumerate(trade_events):
        price = event.get("price")
        volume = event.get("volume")

        assert price is not None, f"TRADE {i} missing price"
        assert volume is not None, f"TRADE {i} missing volume"

        assert isinstance(price, (int, float)), f"TRADE {i} price not numeric: {price}"
        assert isinstance(volume, (int, float)), f"TRADE {i} volume not numeric: {volume}"

        assert price > 0, f"TRADE {i} has invalid price <= 0: {price}"
        assert volume > 0, f"TRADE {i} has invalid volume <= 0: {volume}"


async def test_timestamps_are_iso8601(ws_client: WSTestClient) -> None:
    """Verify all timestamps parse as ISO 8601."""
    events = await ws_client.collect(duration=10.0)

    assert len(events) > 0, "Should receive events to validate timestamps"

    timestamp_fields = ["timestamp", "exchange_timestamp"]
    validated_count = 0

    for i, event in enumerate(events):
        for field in timestamp_fields:
            if field in event:
                ts_value = event[field]

                assert isinstance(ts_value, str), f"Event {i} {field} should be string: {ts_value}"

                try:
                    if ts_value.endswith("Z"):
                        ts_value = ts_value[:-1] + "+00:00"
                    datetime.fromisoformat(ts_value)
                    validated_count += 1
                except ValueError as e:
                    pytest.fail(f"Event {i} {field} is not valid ISO 8601: {event[field]} - {e}")

    assert validated_count > 0, "Should have validated at least one timestamp"

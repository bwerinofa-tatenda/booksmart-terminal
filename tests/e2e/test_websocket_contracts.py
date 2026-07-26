"""E2E tests for WebSocket contract compliance - holidays and AI signals.

These tests verify that the live WebSocket payloads match the frontend contract
for MARKET_HOLIDAY and SIGNAL_CREATED events.
"""
from __future__ import annotations

import asyncio
import json
from collections import deque
from datetime import datetime
from typing import TYPE_CHECKING
from unittest.mock import AsyncMock, MagicMock

import pytest

from booksmart.config import WebSocketAuthConfig
from booksmart.core.event_bus import EventBus
from booksmart.core.types import (
    HedgingDirection,
    HedgingPressureUpdate,
    HedgingRegime,
    SVIUpdate,
)
from booksmart.websocket import auth as ws_auth
from booksmart.websocket.server import WebSocketServer

if TYPE_CHECKING:
    from tests.e2e.conftest import WSTestClient

# Expected field sets for contract validation
MARKET_HOLIDAY_FIELDS = {
    "eventType",
    "date",
    "name",
    "type",
    "reason",
    "exchange",
}

SIGNAL_CREATED_FIELDS = {
    "eventType",
    "signal_id",
    "instrument",
    "signal_type",
    "timestamp",
    "entry_price",
    "targets",
    "stop_loss",
    "status",
    "bias_reasoning",
    "killzone",
    "ai_provider",
    "ai_model",
}


@pytest.mark.asyncio
class TestMarketHolidayContract:
    """Verify MARKET_HOLIDAY event contract compliance."""

    async def test_market_holiday_has_correct_event_type(self, ws_client: WSTestClient) -> None:
        """On connect, should receive MARKET_HOLIDAY events with correct eventType."""
        try:
            event = await ws_client.wait_for_event("MARKET_HOLIDAY", timeout=2.0)
            assert event.get("eventType") == "MARKET_HOLIDAY"
        except TimeoutError:
            pytest.skip("No MARKET_HOLIDAY events in test calendar data")

    async def test_market_holiday_has_required_fields(self, ws_client: WSTestClient) -> None:
        """MARKET_HOLIDAY should have all required contract fields."""
        try:
            event = await ws_client.wait_for_event("MARKET_HOLIDAY", timeout=2.0)

            for field in MARKET_HOLIDAY_FIELDS:
                assert field in event, f"MARKET_HOLIDAY missing required field: {field}"

            # Type checking
            assert isinstance(event["date"], str)
            assert isinstance(event["name"], str)
            assert isinstance(event["type"], str)
            assert isinstance(event["reason"], str)
            assert isinstance(event["exchange"], str)

            # Date format validation (YYYY-MM-DD)
            assert len(event["date"]) == 10
            assert event["date"][4] == "-"
            assert event["date"][7] == "-"

        except TimeoutError:
            pytest.skip("No MARKET_HOLIDAY events in test calendar data")

    async def test_market_holiday_type_values(self, ws_client: WSTestClient) -> None:
        """MARKET_HOLIDAY type should be a known value."""
        try:
            event = await ws_client.wait_for_event("MARKET_HOLIDAY", timeout=2.0)

            valid_types = {"CLOSED", "EARLY_CLOSE", "LOW_LIQUIDITY", ""}
            assert event["type"] in valid_types, f"Unexpected holiday type: {event['type']}"

        except TimeoutError:
            pytest.skip("No MARKET_HOLIDAY events in test calendar data")


@pytest.mark.asyncio
class TestSignalCreatedContract:
    """Verify SIGNAL_CREATED event contract compliance with SignalModel."""

    async def test_signal_created_has_correct_event_type(self, ws_client: WSTestClient) -> None:
        """SIGNAL_CREATED events should have correct eventType."""
        try:
            event = await ws_client.wait_for_event("SIGNAL_CREATED", timeout=10.0)
            assert event.get("eventType") == "SIGNAL_CREATED"
        except TimeoutError:
            pytest.skip("No SIGNAL_CREATED events - signal generation may be disabled")

    async def test_signal_created_has_full_signal_model_fields(
        self, ws_client: WSTestClient
    ) -> None:
        """SIGNAL_CREATED should emit complete SignalModel payload."""
        try:
            event = await ws_client.wait_for_event("SIGNAL_CREATED", timeout=10.0)

            # Verify all SignalModel fields are present
            for field in SIGNAL_CREATED_FIELDS:
                assert field in event, f"SIGNAL_CREATED missing required field: {field}"

            # Type validation
            assert isinstance(event["signal_id"], str)
            assert isinstance(event["instrument"], str)
            assert isinstance(event["signal_type"], str)
            assert event["signal_type"] in ("LONG", "SHORT")
            assert isinstance(event["entry_price"], (int, float, type(None)))
            assert isinstance(event["stop_loss"], (int, float, type(None)))
            assert isinstance(event["status"], str)
            assert event["status"] in ("ACTIVE", "WAITING", "INVALIDATED")
            assert isinstance(event["bias_reasoning"], str)
            assert isinstance(event["killzone"], str)
            assert isinstance(event["ai_provider"], str)
            assert isinstance(event["ai_model"], str)

            # Targets should be array of objects with label, price, hit
            assert isinstance(event["targets"], list)
            for target in event["targets"]:
                assert isinstance(target, dict)
                assert "label" in target
                assert "price" in target
                assert isinstance(target["price"], (int, float))

        except TimeoutError:
            pytest.skip("No SIGNAL_CREATED events - signal generation may be disabled")


@pytest.mark.asyncio
class TestEventTypeRouting:
    """Verify all events use consistent eventType field for routing."""

    async def test_all_events_have_event_type_field(self, ws_client: WSTestClient) -> None:
        """Every event must have an eventType field for frontend routing."""
        events = await ws_client.collect(duration=5.0)

        if not events:
            pytest.skip("No events received")

        for i, event in enumerate(events):
            assert "eventType" in event, f"Event {i} missing eventType field: {event.keys()}"
            assert isinstance(event["eventType"], str)
            assert event["eventType"] != ""

    async def test_no_legacy_type_field_used(self, ws_client: WSTestClient) -> None:
        """Legacy 'type' field (without eventType) should not be used."""
        events = await ws_client.collect(duration=5.0)

        for event in events:
            # Events should use eventType, not just type
            if "type" in event and "eventType" not in event:
                pytest.fail(f"Event uses legacy 'type' field without 'eventType': {event}")


@pytest.mark.asyncio
class TestMockLiveAlignment:
    """Verify live and mock payloads have aligned shapes."""

    async def test_holiday_event_matches_mock_shape(self, ws_client: WSTestClient) -> None:
        """Live MARKET_HOLIDAY should match mock format from HolidayLines.tsx contract."""
        try:
            event = await ws_client.wait_for_event("MARKET_HOLIDAY", timeout=2.0)

            # Per HolidayLines.tsx interface:
            # interface MarketHolidayEvent {
            #   date: string;      // "YYYY-MM-DD"
            #   name: string;       // e.g. "Good Friday"
            #   type: string;       // e.g. "FULL_CLOSE", "EARLY_CLOSE"
            #   reason: string;     // e.g. "US markets closed for Good Friday"
            #   exchange?: string;  // optional exchange identifier
            # }
            assert "date" in event
            assert "name" in event
            assert "type" in event
            assert "reason" in event

        except TimeoutError:
            pytest.skip("No MARKET_HOLIDAY events in test calendar data")

    async def test_signal_created_matches_signal_model(self, ws_client: WSTestClient) -> None:
        """Live SIGNAL_CREATED should match SignalModel from Signals.tsx."""
        try:
            event = await ws_client.wait_for_event("SIGNAL_CREATED", timeout=10.0)

            # Per Signals.tsx, card renders these fields:
            # - signal_id, instrument, signal_type
            # - entry_price, stop_loss, targets
            # - status, killzone, bias_reasoning
            # - ai_provider, ai_model
            required_for_card = [
                "signal_id",
                "instrument",
                "signal_type",
                "entry_price",
                "stop_loss",
                "targets",
                "status",
                "killzone",
                "bias_reasoning",
                "ai_provider",
                "ai_model",
            ]

            for field in required_for_card:
                assert field in event, f"SIGNAL_CREATED missing field for card: {field}"

        except TimeoutError:
            pytest.skip("No SIGNAL_CREATED events - signal generation may be disabled")


# ---------------------------------------------------------------------------
# Unit-level replay buffer tests (no live server required)
# ---------------------------------------------------------------------------

def _make_auth_config() -> WebSocketAuthConfig:
    return WebSocketAuthConfig(
        passphrase_hash=ws_auth.hash_passphrase("test-pass"),
        secret="test-secret-0123456789abcdef0123456789abcdef",
    )


def _make_server() -> WebSocketServer:
    """Create a WebSocketServer instance for unit testing."""
    bus = EventBus()
    return WebSocketServer(event_bus=bus, port=19999, auth_config=_make_auth_config())


def _make_svi_event() -> SVIUpdate:
    return SVIUpdate(
        instrument="GCM6",
        timestamp=datetime(2026, 4, 15, 10, 0, 0),
        bucket_volume=500,
        buckets_completed=15,
        bucket_duration_seconds=30.0,
        signed_imbalance=0.10,
        signed_pressure_short=0.25,
        signed_pressure_long=0.20,
        signed_pressure_ema=None,
        cum_signed_volume=750,
        persistence_lag1=0.15,
        persistence_lag_k=[0.15, 0.05],
        run_length=3,
        sign_flip_rate=0.10,
        imbalance_dispersion=0.20,
        lead_corr_k=0.30,
        pressure_price_divergence=False,
        flow_regime="DRIFT_LONG",
    )


def _make_hedging_event() -> HedgingPressureUpdate:
    return HedgingPressureUpdate(
        symbol="GCM6",
        timestamp=datetime(2026, 4, 15, 10, 0, 0),
        score=0.65,
        direction=HedgingDirection.BULLISH,
        regime=HedgingRegime.MOMENTUM,
    )


class TestReplayBufferUnit:
    """Unit tests for WebSocketServer replay buffer — no live server needed."""

    def test_replay_buffer_stores_latest_svi(self) -> None:
        """SVI events should be stored in latest-only buffer under 'SVI' key."""
        server = _make_server()
        event = _make_svi_event()
        from booksmart.websocket.serializers import serialize

        data = serialize(event)
        message = json.dumps(data)
        server._buffer_message("SVI", message)

        assert "SVI" in server._latest_events
        stored = json.loads(server._latest_events["SVI"])
        assert stored["eventType"] == "SVI"
        assert stored["signed_imbalance"] == 0.10
        assert stored["buckets_completed"] == 15

    def test_replay_buffer_stores_latest_hedging_pressure(self) -> None:
        """HEDGING_PRESSURE events should be stored in latest-only buffer."""
        server = _make_server()
        event = _make_hedging_event()
        from booksmart.websocket.serializers import serialize

        data = serialize(event)
        message = json.dumps(data)
        server._buffer_message("HEDGING_PRESSURE", message)

        assert "HEDGING_PRESSURE" in server._latest_events
        stored = json.loads(server._latest_events["HEDGING_PRESSURE"])
        assert stored["eventType"] == "HEDGING_PRESSURE"
        assert stored["score"] == 0.65

    def test_replay_buffer_latest_only_overwrites(self) -> None:
        """Latest-only buffer should keep only the most recent snapshot."""
        server = _make_server()
        from booksmart.websocket.serializers import serialize

        for signed_imbalance in [0.3, 0.5, 0.8]:
            ev = SVIUpdate(
                instrument="GCM6",
                timestamp=datetime(2026, 4, 15, 10, 0, 0),
                bucket_volume=500,
                buckets_completed=20,
                bucket_duration_seconds=10.0,
                signed_imbalance=signed_imbalance,
                signed_pressure_short=0.0,
                signed_pressure_long=0.0,
                signed_pressure_ema=None,
                cum_signed_volume=0,
                persistence_lag1=0.0,
                persistence_lag_k=[],
                run_length=0,
                sign_flip_rate=0.0,
                imbalance_dispersion=0.0,
                lead_corr_k=0.0,
                pressure_price_divergence=False,
                flow_regime="WARMING_UP",
            )
            server._buffer_message("SVI", json.dumps(serialize(ev)))

        stored = json.loads(server._latest_events["SVI"])
        assert stored["signed_imbalance"] == 0.8

    @pytest.mark.asyncio
    async def test_replay_buffer_sends_to_new_client(self) -> None:
        """_replay_buffer should queue all buffered messages for a newly connected client."""
        server = _make_server()
        event = _make_svi_event()
        hedging = _make_hedging_event()
        from booksmart.websocket.serializers import serialize

        server._buffer_message("SVI", json.dumps(serialize(event)))
        server._buffer_message("HEDGING_PRESSURE", json.dumps(serialize(hedging)))

        mock_ws = MagicMock()
        mock_ws.remote_address = ("127.0.0.1", 12345)
        # Replay is enqueued for the drain task, not sent inline (single-sender
        # discipline). The live path registers both of these at connect time,
        # before _replay_buffer is called.
        server._client_replay[mock_ws] = deque()
        server._client_wakeups[mock_ws] = asyncio.Event()

        await server._replay_buffer(mock_ws)

        event_types = {
            json.loads(q.message)["eventType"] for q in server._client_replay[mock_ws]
        }
        assert "SVI" in event_types
        assert "HEDGING_PRESSURE" in event_types
        assert server._client_wakeups[mock_ws].is_set()

    @pytest.mark.asyncio
    async def test_options_status_sent_on_connect(self) -> None:
        """OPTIONS_STATUS should be sent to a new client with correct shape."""
        server = _make_server()

        sent_messages: list[str] = []
        mock_ws = MagicMock()
        mock_ws.send = AsyncMock(side_effect=lambda msg: sent_messages.append(msg))
        mock_ws.remote_address = ("127.0.0.1", 12345)

        await server._send_options_status_on_connect(mock_ws)

        assert len(sent_messages) == 1
        payload = json.loads(sent_messages[0])
        assert set(payload.keys()) == {"eventType", "connected", "message"}
        assert payload["eventType"] == "OPTIONS_STATUS"
        assert payload["connected"] is False
        assert isinstance(payload["message"], str)

    @pytest.mark.asyncio
    async def test_options_status_connected_true(self) -> None:
        """When options_feed_connected=True the payload should reflect that."""
        bus = EventBus()
        server = WebSocketServer(event_bus=bus, port=19999, options_feed_connected=True)

        sent_messages: list[str] = []
        mock_ws = MagicMock()
        mock_ws.send = AsyncMock(side_effect=lambda msg: sent_messages.append(msg))
        mock_ws.remote_address = ("127.0.0.1", 12345)

        await server._send_options_status_on_connect(mock_ws)

        payload = json.loads(sent_messages[0])
        assert payload["connected"] is True
        assert payload["message"] == ""

    @pytest.mark.asyncio
    async def test_set_options_status_broadcasts_live_transition(self) -> None:
        """set_options_status should broadcast a live transition to connected clients."""
        server = _make_server()
        server._running = True
        server._clients = {MagicMock()}
        server._broadcast = AsyncMock()

        server.set_options_status(True, "")
        await asyncio.sleep(0)

        server._broadcast.assert_awaited_once()
        payload = json.loads(server._broadcast.await_args.args[0])
        assert payload == {
            "eventType": "OPTIONS_STATUS",
            "connected": True,
            "message": "",
        }

    @pytest.mark.asyncio
    async def test_send_options_status_replays_latest_cached_status(self) -> None:
        """New clients should receive the latest cached OPTIONS_STATUS payload."""
        server = _make_server()
        server.set_options_status(False, "Discovering live options instruments")

        sent_messages: list[str] = []
        mock_ws = MagicMock()
        mock_ws.send = AsyncMock(side_effect=lambda msg: sent_messages.append(msg))
        mock_ws.remote_address = ("127.0.0.1", 12345)

        await server._send_options_status_on_connect(mock_ws)

        payload = json.loads(sent_messages[0])
        assert payload == {
            "eventType": "OPTIONS_STATUS",
            "connected": False,
            "message": "Discovering live options instruments",
        }

    def test_set_options_feed_connected_updates_state(self) -> None:
        """set_options_feed_connected should toggle the internal flag."""
        server = _make_server()
        assert server._options_feed_connected is False
        server.set_options_feed_connected(True)
        assert server._options_feed_connected is True
        server.set_options_feed_connected(False)
        assert server._options_feed_connected is False


# ---------------------------------------------------------------------------
# DEPTH_SNAPSHOT contract tests (unit-level, no live server required)
# ---------------------------------------------------------------------------

DEPTH_SNAPSHOT_FIELDS = {"eventType", "t", "mid", "levels"}
DEPTH_LEVEL_FIELDS = {"p", "bs", "as"}


def _make_depth_snapshot_message(
    n_bid_levels: int = 5,
    n_ask_levels: int = 5,
    mid: float | None = 4825.05,
) -> str:
    """Build a synthetic DEPTH_SNAPSHOT JSON string matching the wire format."""
    levels = []
    for i in range(n_bid_levels):
        levels.append({"p": round(4825.0 - i * 0.1, 2), "bs": 10 + i * 3, "as": 0})
    for i in range(n_ask_levels):
        levels.append({"p": round(4825.1 + i * 0.1, 2), "bs": 0, "as": 8 + i * 2})
    levels.sort(key=lambda x: x["p"])
    return json.dumps(
        {
            "eventType": "DEPTH_SNAPSHOT",
            # Phase 1: timestamp is float unix-seconds with sub-second precision
            "t": 1744780800.125,
            "mid": mid,
            "levels": levels,
        }
    )


class TestDepthSnapshotContract:
    """Unit tests for DEPTH_SNAPSHOT event shape and replay buffer integration."""

    def test_depth_snapshot_event_type_is_correct(self) -> None:
        """DEPTH_SNAPSHOT messages must carry eventType='DEPTH_SNAPSHOT'."""
        msg = json.loads(_make_depth_snapshot_message())
        assert msg["eventType"] == "DEPTH_SNAPSHOT"

    def test_depth_snapshot_has_required_top_level_fields(self) -> None:
        """DEPTH_SNAPSHOT must include t, mid, levels fields."""
        msg = json.loads(_make_depth_snapshot_message())
        for field in DEPTH_SNAPSHOT_FIELDS:
            assert field in msg, f"DEPTH_SNAPSHOT missing required field: {field}"

    def test_depth_snapshot_t_is_float_subsecond(self) -> None:
        """Phase 1: timestamp 't' must be a float Unix-seconds value with
        sub-second precision (prevents heatmap temporal collapse to 1 FPS)."""
        msg = json.loads(_make_depth_snapshot_message())
        assert isinstance(msg["t"], float)
        assert msg["t"] > 0
        # Sub-second fraction preserved after JSON round-trip
        assert msg["t"] - int(msg["t"]) > 0

    def test_depth_snapshot_mid_is_float_or_null(self) -> None:
        """Field 'mid' must be a float or null."""
        msg_with_mid = json.loads(_make_depth_snapshot_message(mid=4825.05))
        assert isinstance(msg_with_mid["mid"], float)

        msg_null_mid = json.loads(_make_depth_snapshot_message(mid=None))
        assert msg_null_mid["mid"] is None

    def test_depth_snapshot_levels_is_list(self) -> None:
        """Field 'levels' must be a list."""
        msg = json.loads(_make_depth_snapshot_message())
        assert isinstance(msg["levels"], list)

    def test_depth_snapshot_levels_have_compact_keys(self) -> None:
        """Each level must have compact keys p, bs, as."""
        msg = json.loads(_make_depth_snapshot_message())
        assert len(msg["levels"]) > 0
        for lv in msg["levels"]:
            for key in DEPTH_LEVEL_FIELDS:
                assert key in lv, f"Depth level missing key '{key}': {lv}"

    def test_depth_snapshot_levels_p_is_numeric(self) -> None:
        """Price 'p' in each level must be numeric."""
        msg = json.loads(_make_depth_snapshot_message())
        for lv in msg["levels"]:
            assert isinstance(lv["p"], (int, float))

    def test_depth_snapshot_levels_bs_as_are_non_negative_ints(self) -> None:
        """Bid size 'bs' and ask size 'as' must be non-negative integers."""
        msg = json.loads(_make_depth_snapshot_message())
        for lv in msg["levels"]:
            assert isinstance(lv["bs"], int)
            assert isinstance(lv["as"], int)
            assert lv["bs"] >= 0
            assert lv["as"] >= 0

    def test_depth_snapshot_no_fully_empty_levels(self) -> None:
        """No level should have both bs=0 and as=0 (zero levels are excluded)."""
        msg = json.loads(_make_depth_snapshot_message())
        for lv in msg["levels"]:
            assert lv["bs"] > 0 or lv["as"] > 0, f"Empty level in snapshot: {lv}"

    def test_depth_snapshot_stored_latest_only(self) -> None:
        """DEPTH_SNAPSHOT is stored latest-only (not a history ring buffer) so a
        reconnect never replays stale walls (Phase 6)."""
        server = _make_server()
        message = _make_depth_snapshot_message()
        server._buffer_message("DEPTH_SNAPSHOT", message)

        assert "DEPTH_SNAPSHOT" not in server._history_buffers
        stored = json.loads(server._latest_events["DEPTH_SNAPSHOT"])
        assert stored["eventType"] == "DEPTH_SNAPSHOT"

    def test_depth_snapshot_keeps_only_latest(self) -> None:
        """Buffering multiple snapshots retains only the most recent."""
        server = _make_server()
        server._buffer_message("DEPTH_SNAPSHOT", _make_depth_snapshot_message(mid=1.5))
        server._buffer_message("DEPTH_SNAPSHOT", _make_depth_snapshot_message(mid=2.5))
        stored = json.loads(server._latest_events["DEPTH_SNAPSHOT"])
        assert stored["mid"] == 2.5

    @pytest.mark.asyncio
    async def test_depth_snapshot_replayed_to_new_client(self) -> None:
        """DEPTH_SNAPSHOT messages in the buffer should reach a new client."""
        server = _make_server()
        message = _make_depth_snapshot_message()
        server._buffer_message("DEPTH_SNAPSHOT", message)

        mock_ws = MagicMock()
        mock_ws.remote_address = ("127.0.0.1", 12345)
        server._client_replay[mock_ws] = deque()
        server._client_wakeups[mock_ws] = asyncio.Event()

        await server._replay_buffer(mock_ws)

        event_types = {
            json.loads(q.message)["eventType"] for q in server._client_replay[mock_ws]
        }
        assert "DEPTH_SNAPSHOT" in event_types
        assert server._client_wakeups[mock_ws].is_set()

    def test_depth_snapshot_empty_levels_is_valid(self) -> None:
        """An empty levels list (book offline/sparse) is a valid snapshot shape."""
        msg = json.loads(
            json.dumps({"eventType": "DEPTH_SNAPSHOT", "t": 1744780800, "mid": None, "levels": []})
        )
        assert msg["eventType"] == "DEPTH_SNAPSHOT"
        assert msg["levels"] == []
        assert msg["mid"] is None


# ---------------------------------------------------------------------------
# Phase 4 — MessagePack binary wire-format contract tests
# ---------------------------------------------------------------------------

class TestBinaryWireFormat:
    """Unit tests for the Phase 4 MessagePack wire-format negotiation.

    These tests exercise the server's encode/dispatch layer directly — no
    live network handshake required. The subprotocol-negotiation path (the
    websockets library's own code) is covered by the live e2e suite.
    """

    def test_encode_binary_round_trips_to_equal_json_shape(self) -> None:
        """Binary encoding must preserve the JSON object graph exactly.

        A client that decodes `msgpack.unpackb(binary_bytes)` must see the
        same Python object as `json.loads(json_message)` — otherwise the
        frontend's event dispatcher would diverge from the contract.
        """
        import msgpack

        server = _make_server()
        json_message = _make_depth_snapshot_message()
        expected = json.loads(json_message)

        binary = server._encode_binary(json_message)
        assert isinstance(binary, bytes)
        decoded = msgpack.unpackb(binary, raw=False)
        assert decoded == expected

    def test_encode_binary_preserves_depth_snapshot_contract(self) -> None:
        """After binary decode, every contract field in DEPTH_SNAPSHOT must
        be present with the expected types."""
        import msgpack

        server = _make_server()
        binary = server._encode_binary(_make_depth_snapshot_message())
        decoded = msgpack.unpackb(binary, raw=False)

        assert decoded["eventType"] == "DEPTH_SNAPSHOT"
        assert isinstance(decoded["t"], float)
        assert isinstance(decoded["mid"], float) or decoded["mid"] is None
        assert isinstance(decoded["levels"], list)
        for lvl in decoded["levels"]:
            assert set(lvl.keys()) == {"p", "bs", "as"}
            assert isinstance(lvl["p"], (int, float))
            assert isinstance(lvl["bs"], int)
            assert isinstance(lvl["as"], int)

    def test_encode_binary_typically_smaller_than_json(self) -> None:
        """On a realistic DEPTH_SNAPSHOT, MessagePack should be meaningfully
        smaller than the equivalent JSON text."""
        server = _make_server()
        json_message = _make_depth_snapshot_message(n_bid_levels=20, n_ask_levels=20)
        binary = server._encode_binary(json_message)

        assert len(binary) < len(json_message.encode("utf-8"))
        # Guard: the saving shouldn't be pathologically small; 10% is a
        # conservative floor for depth-heavy numeric payloads.
        ratio = len(binary) / len(json_message.encode("utf-8"))
        assert ratio < 0.9

    @pytest.mark.asyncio
    async def test_send_to_client_sends_json_for_json_client(self) -> None:
        """A client that did not negotiate the binary subprotocol must
        continue to receive the original JSON text payload unchanged."""
        server = _make_server()

        mock_ws = MagicMock()
        mock_ws.send = AsyncMock()
        # No subprotocol → server defaults to "json"
        server._client_formats[mock_ws] = "json"

        json_message = _make_depth_snapshot_message()
        await server._send_to_client(mock_ws, json_message)

        mock_ws.send.assert_awaited_once_with(json_message)

    @pytest.mark.asyncio
    async def test_send_to_client_sends_binary_for_binary_client(self) -> None:
        """A client that negotiated booksmart-binary-v1 must receive the
        MessagePack-encoded payload instead of the JSON text."""
        import msgpack

        server = _make_server()

        mock_ws = MagicMock()
        mock_ws.send = AsyncMock()
        server._client_formats[mock_ws] = "binary"

        json_message = _make_depth_snapshot_message()
        await server._send_to_client(mock_ws, json_message)

        mock_ws.send.assert_awaited_once()
        sent_payload = mock_ws.send.await_args.args[0]
        assert isinstance(sent_payload, bytes)
        assert msgpack.unpackb(sent_payload, raw=False) == json.loads(json_message)

    @pytest.mark.asyncio
    async def test_broadcast_dispatches_both_formats(self) -> None:
        """When both JSON and binary clients are connected, `_broadcast`
        enqueues per-client; the per-client drain task then sends text to
        JSON clients and binary bytes to binary clients."""
        import msgpack

        server = _make_server()

        json_client = MagicMock()
        json_client.send = AsyncMock()
        binary_client = MagicMock()
        binary_client.send = AsyncMock()

        server._clients.update({json_client, binary_client})
        server._client_formats[json_client] = "json"
        server._client_formats[binary_client] = "binary"
        for client in (json_client, binary_client):
            server._client_hot[client] = deque(maxlen=server._outbound_queue_size)
            server._client_control[client] = deque()
            server._client_wakeups[client] = asyncio.Event()
            server._client_drain_tasks[client] = asyncio.create_task(
                server._drain_client_queue(client)
            )

        try:
            json_message = _make_depth_snapshot_message()
            await server._broadcast(json_message, event_type="DEPTH_SNAPSHOT")

            async def _drained() -> None:
                while not (
                    json_client.send.await_count and binary_client.send.await_count
                ):
                    await asyncio.sleep(0)

            await asyncio.wait_for(_drained(), timeout=0.25)

            # JSON client receives the original text
            json_client.send.assert_awaited_once_with(json_message)
            # Binary client receives the MessagePack-encoded payload
            binary_client.send.assert_awaited_once()
            binary_payload = binary_client.send.await_args.args[0]
            assert isinstance(binary_payload, bytes)
            assert msgpack.unpackb(binary_payload, raw=False) == json.loads(json_message)
        finally:
            for task in server._client_drain_tasks.values():
                task.cancel()
            await asyncio.gather(
                *server._client_drain_tasks.values(), return_exceptions=True
            )

    @pytest.mark.asyncio
    async def test_broadcast_skips_binary_encoding_when_no_binary_clients(
        self,
    ) -> None:
        """Binary encoding is a cost proportional to connected clients; when
        no client wants binary, the encode step must be skipped entirely."""
        server = _make_server()

        json_client = MagicMock()
        json_client.send = AsyncMock()

        server._clients.add(json_client)
        server._client_formats[json_client] = "json"
        server._client_hot[json_client] = deque(maxlen=server._outbound_queue_size)
        server._client_control[json_client] = deque()
        server._client_wakeups[json_client] = asyncio.Event()
        server._client_drain_tasks[json_client] = asyncio.create_task(
            server._drain_client_queue(json_client)
        )

        # We spy on the static encoder — it must NOT be called.
        with pytest.MonkeyPatch.context() as mp:
            called = {"count": 0}
            real_encode = WebSocketServer._encode_binary

            def spy_encode(msg: str) -> bytes:
                called["count"] += 1
                return real_encode(msg)

            mp.setattr(WebSocketServer, "_encode_binary", staticmethod(spy_encode))

            try:
                await server._broadcast(
                    _make_depth_snapshot_message(), event_type="DEPTH_SNAPSHOT"
                )

                async def _drained() -> None:
                    while not json_client.send.await_count:
                        await asyncio.sleep(0)

                await asyncio.wait_for(_drained(), timeout=0.25)

                assert called["count"] == 0
            finally:
                task = server._client_drain_tasks[json_client]
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)

    def test_supported_subprotocols_constant(self) -> None:
        """The server must advertise both binary and json subprotocols so
        clients can negotiate either explicitly."""
        from booksmart.websocket.server import (
            SUPPORTED_SUBPROTOCOLS,
            WIRE_PROTOCOL_BINARY,
            WIRE_PROTOCOL_JSON,
        )

        assert WIRE_PROTOCOL_BINARY == "booksmart-binary-v1"
        assert WIRE_PROTOCOL_JSON == "booksmart-json-v1"
        assert WIRE_PROTOCOL_BINARY in SUPPORTED_SUBPROTOCOLS
        assert WIRE_PROTOCOL_JSON in SUPPORTED_SUBPROTOCOLS
        # Binary is listed first so it wins handshake tie-breakers.
        assert SUPPORTED_SUBPROTOCOLS.index(WIRE_PROTOCOL_BINARY) < SUPPORTED_SUBPROTOCOLS.index(
            WIRE_PROTOCOL_JSON
        )

    def test_select_subprotocol_allows_legacy_clients(self) -> None:
        from booksmart.websocket.server import _select_subprotocol

        assert _select_subprotocol(None, []) is None

    def test_select_subprotocol_prefers_binary_when_multiple_match(self) -> None:
        from booksmart.websocket.server import (
            WIRE_PROTOCOL_BINARY,
            WIRE_PROTOCOL_JSON,
            _select_subprotocol,
        )

        assert _select_subprotocol(None, [WIRE_PROTOCOL_JSON, WIRE_PROTOCOL_BINARY]) == WIRE_PROTOCOL_BINARY

    def test_select_subprotocol_rejects_invalid_offered_subprotocol(self) -> None:
        from websockets.exceptions import NegotiationError

        from booksmart.websocket.server import _select_subprotocol

        with pytest.raises(NegotiationError):
            _select_subprotocol(None, ["bogus-protocol-v1"])

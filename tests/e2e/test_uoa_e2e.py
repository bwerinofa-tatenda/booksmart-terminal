"""E2E tests for UOA (Unusual Options Activity) pipeline.

Tests the full pipeline:
1. Mock streaming options feed emits snapshots
2. UOASnapshotAdapter processes them into UOAEvents
3. Events are published to EventBus
4. WebSocket server broadcasts the event
5. Serialized format matches frontend contract
"""

from __future__ import annotations

import asyncio
import json
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING

import pytest

from booksmart.config import WebSocketAuthConfig
from booksmart.core.event_bus import EventBus
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType
from booksmart.options.uoa.snapshot_adapter import UOASnapshotAdapter
from booksmart.options.uoa.types import TradeSide, UOAEvent, UOASignalType
from booksmart.websocket import auth as ws_auth
from booksmart.websocket.serializers import serialize
from booksmart.websocket.server import WebSocketServer

if TYPE_CHECKING:
    from tests.e2e.conftest import WSTestClient

pytestmark = pytest.mark.asyncio


_WS_SECRET = "test-secret-0123456789abcdef0123456789abcdef"


def _make_auth_config() -> WebSocketAuthConfig:
    """WS auth so WebSocketServer.start() does not fail-closed in these tests."""
    return WebSocketAuthConfig(
        passphrase_hash=ws_auth.hash_passphrase("test-pass"),
        secret=_WS_SECRET,
    )


def _auth_subprotocols() -> list[str]:
    """Wire + valid session-token subprotocols for an authenticated client.

    The auth gate gives unauthenticated (login-only) connections no events, so
    the broadcast tests must present a valid token to receive UOA frames.
    """
    token = ws_auth.issue_session_token(_WS_SECRET)
    return ["booksmart-json-v1", f"booksmart-auth.{token}"]


async def _recv_until_event(ws, event_type: str, *, timeout: float = 2.0, max_frames: int = 6) -> dict:
    """Read on-connect frames until the named eventType arrives.

    HELLO (frontend v2 §4.1) now precedes the status/brief frames on connect;
    this skips past it (and any brief) without asserting a fixed frame order.
    """
    for _ in range(max_frames):
        frame = json.loads(await asyncio.wait_for(ws.recv(), timeout=timeout))
        if frame.get("eventType") == event_type:
            return frame
    raise AssertionError(f"{event_type} not received within {max_frames} frames")


# ---------------------------------------------------------------------------
# Expected frontend contract fields for UOA events
# ---------------------------------------------------------------------------

UOA_EVENT_REQUIRED_FIELDS = {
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
}

UOA_STATUS_REQUIRED_FIELDS = {
    "eventType",
    "degraded",
    "message",
    "supported_signals",
}


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def event_bus() -> EventBus:
    """Create a fresh EventBus for testing."""
    return EventBus()


@pytest.fixture
def uoa_adapter() -> UOASnapshotAdapter:
    """Create a UOASnapshotAdapter with short warmup for testing."""
    adapter = UOASnapshotAdapter(adv_warmup_snapshots=2)
    return adapter


def make_option_quote(
    symbol: str = "OGJ6C2800",
    underlying: str = "GC",
    strike: float = 2800.0,
    option_type: OptionType = OptionType.CALL,
    volume: int = 100,
    open_interest: int = 500,
    bid: float = 10.0,
    ask: float = 10.5,
    delta: float = 0.5,
    expiration: datetime | None = None,
) -> OptionQuote:
    """Create a test OptionQuote."""
    if expiration is None:
        expiration = datetime.now(timezone.utc) + timedelta(days=30)
    return OptionQuote(
        symbol=symbol,
        underlying=underlying,
        strike=strike,
        expiration=expiration,
        option_type=option_type,
        bid=bid,
        ask=ask,
        volume=volume,
        open_interest=open_interest,
        timestamp=datetime.now(timezone.utc),
        delta=delta,
    )


def make_snapshot(
    quotes: list[OptionQuote],
    underlying: str = "GC",
    spot_price: float = 2750.0,
) -> OptionsChainSnapshot:
    """Create a test OptionsChainSnapshot."""
    return OptionsChainSnapshot(
        underlying=underlying,
        spot_price=spot_price,
        quotes=quotes,
        timestamp=datetime.now(timezone.utc),
        provider="test",
    )


# ---------------------------------------------------------------------------
# Unit Tests: UOASnapshotAdapter
# ---------------------------------------------------------------------------


async def test_adapter_processes_snapshots_and_emits_volume_spike(
    uoa_adapter: UOASnapshotAdapter,
) -> None:
    """Verify UOASnapshotAdapter detects volume spikes from snapshots."""
    symbol = "OGJ6C2800"

    # Snapshot 1: baseline volume
    quote1 = make_option_quote(symbol=symbol, volume=100)
    snapshot1 = make_snapshot([quote1])
    events1 = uoa_adapter.process_snapshot(snapshot1)
    assert events1 == [], "First snapshot should not emit events (baseline)"

    # Snapshot 2: warmup continues
    quote2 = make_option_quote(symbol=symbol, volume=200)
    snapshot2 = make_snapshot([quote2])
    events2 = uoa_adapter.process_snapshot(snapshot2)
    assert events2 == [], "Second snapshot should not emit (warmup)"

    # Now ADV should be established (warmup_snapshots=2)
    # ADV = cumulative_volume / snapshots = 100 / 2 = 50

    # Snapshot 3: big volume spike (should trigger event)
    # Need volume delta > ADV * low_multiplier (default 2.0)
    # ADV ~50, so delta of 500 = 10x ADV
    quote3 = make_option_quote(symbol=symbol, volume=700)
    snapshot3 = make_snapshot([quote3])
    events3 = uoa_adapter.process_snapshot(snapshot3)

    assert len(events3) == 1, f"Should emit 1 volume spike event, got {len(events3)}"
    event = events3[0]
    assert isinstance(event, UOAEvent)
    assert event.signal_type.value == "VOLUME_SPIKE"
    assert event.symbol == symbol
    assert event.volume > 0


async def test_adapter_supported_signals() -> None:
    """Verify adapter reports correct supported/unsupported signals."""
    adapter = UOASnapshotAdapter()

    supported = adapter.get_supported_signals()
    unsupported = adapter.get_unsupported_signals()

    assert "VOLUME_SPIKE" in supported
    assert "BLOCK_TRADE" in unsupported
    assert "SHORT_DATED_OTM" in unsupported


# ---------------------------------------------------------------------------
# Integration Tests: EventBus Publishing
# ---------------------------------------------------------------------------


async def test_uoa_event_published_to_event_bus(
    event_bus: EventBus,
    uoa_adapter: UOASnapshotAdapter,
) -> None:
    """Verify UOA events can be published and received via EventBus."""
    received_events: list[UOAEvent] = []

    async def handler(event: UOAEvent) -> None:
        received_events.append(event)

    event_bus.subscribe(UOAEvent, handler)

    # Generate a UOA event via adapter
    symbol = "OGJ6C2800"

    # Warmup
    for vol in [100, 200]:
        quote = make_option_quote(symbol=symbol, volume=vol)
        snapshot = make_snapshot([quote])
        uoa_adapter.process_snapshot(snapshot)

    # Trigger spike
    quote = make_option_quote(symbol=symbol, volume=1000)
    snapshot = make_snapshot([quote])
    events = uoa_adapter.process_snapshot(snapshot)

    # Publish to bus
    for event in events:
        await event_bus.publish(event)

    assert len(received_events) == 1
    assert received_events[0].signal_type.value == "VOLUME_SPIKE"


# ---------------------------------------------------------------------------
# Integration Tests: Serialization
# ---------------------------------------------------------------------------


async def test_uoa_event_serialization_matches_frontend_contract(
    uoa_adapter: UOASnapshotAdapter,
) -> None:
    """Verify serialized UOA event matches frontend TypeScript interface."""
    symbol = "OGJ6C2800"

    # Warmup
    for vol in [100, 200]:
        quote = make_option_quote(symbol=symbol, volume=vol)
        snapshot = make_snapshot([quote])
        uoa_adapter.process_snapshot(snapshot)

    # Trigger spike
    quote = make_option_quote(symbol=symbol, volume=1000)
    snapshot = make_snapshot([quote])
    events = uoa_adapter.process_snapshot(snapshot)

    assert len(events) == 1
    event = events[0]

    # Serialize
    serialized = serialize(event)

    # Check all required fields present
    for field in UOA_EVENT_REQUIRED_FIELDS:
        assert field in serialized, f"Missing required field: {field}"

    # Check eventType
    assert serialized["eventType"] == "UOA"

    # Check signal_type mapping (VOLUME_SPIKE -> SPIKE)
    assert serialized["signal_type"] == "SPIKE"

    # Check option_type is valid
    assert serialized["option_type"] in ("CALL", "PUT")

    # Check severity is valid
    assert serialized["severity"] in ("LOW", "MEDIUM", "HIGH", "EXTREME")

    # Check bias is valid
    assert serialized["bias"] in ("BULLISH", "BEARISH", "NEUTRAL")

    # Check numeric fields
    assert isinstance(serialized["volume"], int)
    assert isinstance(serialized["premium"], (int, float))
    assert isinstance(serialized["delta"], (int, float))
    assert isinstance(serialized["adv_multiple"], (int, float))


# ---------------------------------------------------------------------------
# E2E Tests: WebSocket Server
# ---------------------------------------------------------------------------


async def test_websocket_server_broadcasts_uoa_event() -> None:
    """Verify WebSocket server broadcasts UOA events to clients."""
    event_bus = EventBus()
    ws_server = WebSocketServer(
        event_bus, port=18765, uoa_degraded=True, auth_config=_make_auth_config()
    )

    await ws_server.start()

    try:
        # Create a mock client connection
        import websockets

        async with websockets.connect("ws://localhost:18765", subprotocols=_auth_subprotocols()) as ws:
            # First message should be UOA_STATUS (sent on connect)
            # Wait for initial messages
            messages: list[dict] = []
            try:
                async with asyncio.timeout(2.0):
                    while True:
                        msg = await ws.recv()
                        messages.append(json.loads(msg))
            except asyncio.TimeoutError:
                pass

            # Check UOA_STATUS was received
            status_msgs = [m for m in messages if m.get("eventType") == "UOA_STATUS"]
            assert len(status_msgs) >= 1, "Should receive UOA_STATUS on connect"

            status = status_msgs[0]
            for field in UOA_STATUS_REQUIRED_FIELDS:
                assert field in status, f"UOA_STATUS missing field: {field}"

            assert status["degraded"] is True
            assert "message" in status
            assert "supported_signals" in status

    finally:
        await ws_server.stop()


async def test_uoa_status_degraded_true_includes_message() -> None:
    """Verify UOA_STATUS with degraded=true includes warning message."""
    event_bus = EventBus()
    ws_server = WebSocketServer(
        event_bus, port=18766, uoa_degraded=True, auth_config=_make_auth_config()
    )

    await ws_server.start()

    try:
        import websockets

        async with websockets.connect("ws://localhost:18766", subprotocols=_auth_subprotocols()) as ws:
            # HELLO is now the first on-connect frame (frontend v2 §4.1); read
            # past it (plus any brief) to the UOA_STATUS frame.
            status = await _recv_until_event(ws, "UOA_STATUS")

            assert status["eventType"] == "UOA_STATUS"
            assert status["degraded"] is True
            assert len(status["message"]) > 0, "Degraded status should have message"
            assert "volume" in status["message"].lower() or "spike" in status["message"].lower()
            assert status["supported_signals"] == ["SPIKE"]

    finally:
        await ws_server.stop()


async def test_uoa_status_degraded_false_empty_message() -> None:
    """Verify UOA_STATUS with degraded=false has empty message."""
    event_bus = EventBus()
    ws_server = WebSocketServer(
        event_bus, port=18767, uoa_degraded=False, auth_config=_make_auth_config()
    )

    await ws_server.start()

    try:
        import websockets

        async with websockets.connect("ws://localhost:18767", subprotocols=_auth_subprotocols()) as ws:
            # HELLO is now the first on-connect frame (frontend v2 §4.1); read
            # past it (plus any brief) to the UOA_STATUS frame.
            status = await _recv_until_event(ws, "UOA_STATUS")

            assert status["eventType"] == "UOA_STATUS"
            assert status["degraded"] is False
            assert status["message"] == ""
            assert status["supported_signals"] == []

    finally:
        await ws_server.stop()


async def test_uoa_pipeline_volume_spike_reaches_frontend() -> None:
    """Full E2E: snapshot -> adapter -> event_bus -> websocket -> client.

    This is the primary E2E test verifying the complete UOA pipeline.
    """
    event_bus = EventBus()
    ws_server = WebSocketServer(
        event_bus, port=18768, uoa_degraded=True, auth_config=_make_auth_config()
    )
    adapter = UOASnapshotAdapter(adv_warmup_snapshots=2)

    await ws_server.start()

    try:
        import websockets

        async with websockets.connect("ws://localhost:18768", subprotocols=_auth_subprotocols()) as ws:
            # Drain initial UOA_STATUS message
            _ = await asyncio.wait_for(ws.recv(), timeout=2.0)

            # Warmup the adapter
            symbol = "OGJ6C2800"
            for vol in [100, 200]:
                quote = make_option_quote(symbol=symbol, volume=vol)
                snapshot = make_snapshot([quote])
                adapter.process_snapshot(snapshot)

            # Trigger volume spike
            quote = make_option_quote(symbol=symbol, volume=1000)
            snapshot = make_snapshot([quote])
            events = adapter.process_snapshot(snapshot)

            assert len(events) == 1, "Adapter should emit 1 event"

            # Publish to event bus (which broadcasts to WebSocket)
            await event_bus.publish(events[0])

            # Receive the UOA event on WebSocket
            while True:
                msg = await asyncio.wait_for(ws.recv(), timeout=2.0)
                uoa_event = json.loads(msg)
                if uoa_event.get("eventType") == "UOA":
                    break

            # Verify full frontend contract
            assert uoa_event["eventType"] == "UOA"
            assert uoa_event["signal_type"] == "SPIKE"
            assert uoa_event["symbol"] == symbol

            for field in UOA_EVENT_REQUIRED_FIELDS:
                assert field in uoa_event, f"Missing field: {field}"

    finally:
        await ws_server.stop()


# ---------------------------------------------------------------------------
# Regression: UOA degraded behavior
# ---------------------------------------------------------------------------


async def test_adapter_only_emits_volume_spike_signal_type(
    uoa_adapter: UOASnapshotAdapter,
) -> None:
    """Degraded adapter must only emit VOLUME_SPIKE; no BLOCK_TRADE, etc."""
    symbol = "OGJ6C2800"

    # Warmup
    for vol in [100, 200]:
        quote = make_option_quote(symbol=symbol, volume=vol)
        snapshot = make_snapshot([quote])
        uoa_adapter.process_snapshot(snapshot)

    # Trigger spike
    quote = make_option_quote(symbol=symbol, volume=1000)
    snapshot = make_snapshot([quote])
    events = uoa_adapter.process_snapshot(snapshot)

    for event in events:
        assert event.signal_type == UOASignalType.VOLUME_SPIKE, (
            f"Degraded adapter emitted {event.signal_type.value}, expected VOLUME_SPIKE"
        )


async def test_adapter_trade_side_always_unknown_from_snapshots(
    uoa_adapter: UOASnapshotAdapter,
) -> None:
    """Snapshot-based adapter cannot infer trade side; must always be UNKNOWN."""
    symbol = "OGJ6P2600"

    for vol in [50, 100]:
        quote = make_option_quote(symbol=symbol, volume=vol)
        snapshot = make_snapshot([quote])
        uoa_adapter.process_snapshot(snapshot)

    quote = make_option_quote(symbol=symbol, volume=600)
    snapshot = make_snapshot([quote])
    events = uoa_adapter.process_snapshot(snapshot)

    for event in events:
        assert event.trade_side == TradeSide.UNKNOWN


async def test_adapter_no_events_during_warmup() -> None:
    """Adapter must not emit events before ADV warmup completes."""
    adapter = UOASnapshotAdapter(adv_warmup_snapshots=5)
    symbol = "OGJ6C2800"

    all_events: list[UOAEvent] = []
    for vol in [100, 200, 300, 400, 500]:
        quote = make_option_quote(symbol=symbol, volume=vol)
        snapshot = make_snapshot([quote])
        events = adapter.process_snapshot(snapshot)
        all_events.extend(events)

    assert all_events == [], f"Should not emit events during warmup, got {len(all_events)}"


async def test_adapter_supported_and_unsupported_are_disjoint() -> None:
    """Supported and unsupported signal lists must not overlap."""
    adapter = UOASnapshotAdapter()
    supported = set(adapter.get_supported_signals())
    unsupported = set(adapter.get_unsupported_signals())

    assert supported & unsupported == set(), (
        f"Overlap between supported and unsupported: {supported & unsupported}"
    )

    # Together they should cover all UOASignalType values
    all_signal_types = {s.value for s in UOASignalType}
    assert supported | unsupported == all_signal_types, (
        f"Missing coverage: {all_signal_types - (supported | unsupported)}"
    )


# ---------------------------------------------------------------------------
# Live System Tests (require running server)
# ---------------------------------------------------------------------------


@pytest.mark.skipif(
    True,
    reason="Requires running BookSmart server - run manually with --run-live",
)
async def test_live_uoa_status_on_connect(ws_client: "WSTestClient") -> None:
    """Test UOA_STATUS is received on connect to live server."""
    # This test requires the live server to be running
    # Run with: pytest tests/e2e/test_uoa_e2e.py::test_live_uoa_status_on_connect --run-live

    try:
        status = await ws_client.wait_for_event("UOA_STATUS", timeout=5.0)
        assert "degraded" in status
        assert "message" in status
        assert isinstance(status["degraded"], bool)
    except TimeoutError:
        pytest.fail("UOA_STATUS not received within timeout")

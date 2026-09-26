"""E2E tests for UOA WebSocket contract.

Verifies that UOA events flow from the backend through WebSocket
to the frontend in the expected format.
"""

from datetime import datetime, timezone

import pytest

from booksmart.options.uoa.types import (
    Moneyness,
    OptionSide,
    Severity,
    TradeSide,
    UOAEvent,
    UOASignalType,
)
from booksmart.websocket.serializers import serialize

# It serializes a UOA event and reads the dict back. No socket, no stack, 9
# tests in 0.27s: the directory default is a default, not a ceiling.
pytestmark = pytest.mark.small


class TestUOAWebSocketContract:
    """Test UOA event serialization for WebSocket."""

    def test_uoa_event_serialization(self):
        """Test that UOAEvent serializes to expected frontend contract."""
        event = UOAEvent(
            timestamp=datetime(2026, 3, 31, 14, 30, 0, tzinfo=timezone.utc),
            symbol="OGJ6C2800",
            underlying="GC",
            strike=2800.0,
            expiry=datetime(2026, 4, 15, tzinfo=timezone.utc),
            option_type=OptionSide.CALL,
            signal_type=UOASignalType.VOLUME_SPIKE,
            volume=500,
            open_interest=1000,
            volume_oi_ratio=0.5,
            volume_vs_adv=5.0,
            delta=0.45,
            premium=50000.0,
            trade_side=TradeSide.BUY,
            dte=15,
            moneyness=Moneyness.ATM,
            severity=Severity.HIGH,
        )

        serialized = serialize(event)

        # Verify required fields
        assert serialized["eventType"] == "UOA"
        assert serialized["symbol"] == "OGJ6C2800"
        assert serialized["underlying"] == "GC"
        assert serialized["strike"] == 2800.0
        assert serialized["strike_display"] == "2800"
        assert serialized["option_type"] == "CALL"
        assert serialized["signal_type"] == "SPIKE"  # mapped from VOLUME_SPIKE
        assert serialized["volume"] == 500
        assert serialized["open_interest"] == 1000
        assert serialized["volume_oi_ratio"] == 0.5
        assert serialized["adv_multiple"] == 5.0
        assert serialized["delta"] == 0.45
        assert serialized["premium"] == 50000.0
        assert serialized["trade_side"] == "BUY"
        assert serialized["dte"] == 15
        assert serialized["moneyness"] == "ATM"
        assert serialized["severity"] == "HIGH"
        assert serialized["bias"] == "BULLISH"  # CALL + BUY = BULLISH
        assert "details" in serialized
        assert "event_id" in serialized
        assert "timestamp" in serialized
        assert "expiry" in serialized

    def test_uoa_bearish_put_serialization(self):
        """Test bearish bias for put buying."""
        event = UOAEvent(
            timestamp=datetime(2026, 3, 31, 14, 30, 0, tzinfo=timezone.utc),
            symbol="OGJ6P2800",
            underlying="GC",
            strike=2800.0,
            expiry=datetime(2026, 4, 15, tzinfo=timezone.utc),
            option_type=OptionSide.PUT,
            signal_type=UOASignalType.VOLUME_SPIKE,
            volume=500,
            open_interest=1000,
            volume_oi_ratio=0.5,
            volume_vs_adv=3.0,
            delta=0.45,
            premium=50000.0,
            trade_side=TradeSide.BUY,
            dte=15,
            moneyness=Moneyness.OTM,
            severity=Severity.MEDIUM,
        )

        serialized = serialize(event)
        assert serialized["bias"] == "BEARISH"  # PUT + BUY = BEARISH
        assert serialized["moneyness"] == "OTM"

    def test_uoa_neutral_unknown_side(self):
        """Test neutral bias when trade side is unknown."""
        event = UOAEvent(
            timestamp=datetime(2026, 3, 31, 14, 30, 0, tzinfo=timezone.utc),
            symbol="OGJ6C2800",
            underlying="GC",
            strike=2800.0,
            expiry=datetime(2026, 4, 15, tzinfo=timezone.utc),
            option_type=OptionSide.CALL,
            signal_type=UOASignalType.VOLUME_SPIKE,
            volume=500,
            open_interest=1000,
            volume_oi_ratio=0.5,
            volume_vs_adv=2.0,
            delta=0.45,
            premium=50000.0,
            trade_side=TradeSide.UNKNOWN,
            dte=15,
            moneyness=Moneyness.ATM,
            severity=Severity.LOW,
        )

        serialized = serialize(event)
        assert serialized["bias"] == "NEUTRAL"
        assert serialized["trade_side"] == "UNKNOWN"

    def test_uoa_strike_display_formatting(self):
        """Test strike display formatting for integer and float strikes."""
        # Integer strike
        event_int = UOAEvent(
            timestamp=datetime(2026, 3, 31, 14, 30, 0, tzinfo=timezone.utc),
            symbol="OGJ6C2800",
            underlying="GC",
            strike=2800.0,
            expiry=datetime(2026, 4, 15, tzinfo=timezone.utc),
            option_type=OptionSide.CALL,
            signal_type=UOASignalType.VOLUME_SPIKE,
            volume=100,
            open_interest=500,
            volume_oi_ratio=0.2,
            volume_vs_adv=2.0,
            delta=0.5,
            premium=10000.0,
            trade_side=TradeSide.SELL,
            dte=15,
            moneyness=Moneyness.ATM,
            severity=Severity.MEDIUM,
        )

        serialized_int = serialize(event_int)
        assert serialized_int["strike_display"] == "2800"

        # Float strike
        event_float = UOAEvent(
            timestamp=datetime(2026, 3, 31, 14, 30, 0, tzinfo=timezone.utc),
            symbol="OGJ6C2802.5",
            underlying="GC",
            strike=2802.5,
            expiry=datetime(2026, 4, 15, tzinfo=timezone.utc),
            option_type=OptionSide.CALL,
            signal_type=UOASignalType.VOLUME_SPIKE,
            volume=100,
            open_interest=500,
            volume_oi_ratio=0.2,
            volume_vs_adv=2.0,
            delta=0.5,
            premium=10000.0,
            trade_side=TradeSide.SELL,
            dte=15,
            moneyness=Moneyness.ATM,
            severity=Severity.MEDIUM,
        )

        serialized_float = serialize(event_float)
        assert serialized_float["strike_display"] == "2802.5"

    def test_uoa_event_id_generation(self):
        """Test that event_id is generated and contains symbol + timestamp."""
        timestamp = datetime(2026, 3, 31, 14, 30, 0, tzinfo=timezone.utc)
        event = UOAEvent(
            timestamp=timestamp,
            symbol="OGJ6C2800",
            underlying="GC",
            strike=2800.0,
            expiry=datetime(2026, 4, 15, tzinfo=timezone.utc),
            option_type=OptionSide.CALL,
            signal_type=UOASignalType.VOLUME_SPIKE,
            volume=100,
            open_interest=500,
            volume_oi_ratio=0.2,
            volume_vs_adv=2.0,
            delta=0.5,
            premium=10000.0,
            trade_side=TradeSide.BUY,
            dte=15,
            moneyness=Moneyness.ATM,
            severity=Severity.MEDIUM,
        )

        serialized = serialize(event)
        assert "OGJ6C2800_" in serialized["event_id"]
        assert str(timestamp.timestamp()) in serialized["event_id"]

    def test_uoa_event_id_uniqueness(self):
        """Test that two events with same symbol+timestamp get different IDs."""
        timestamp = datetime(2026, 3, 31, 14, 30, 0, tzinfo=timezone.utc)
        event = UOAEvent(
            timestamp=timestamp,
            symbol="OGJ6C2800",
            underlying="GC",
            strike=2800.0,
            expiry=datetime(2026, 4, 15, tzinfo=timezone.utc),
            option_type=OptionSide.CALL,
            signal_type=UOASignalType.VOLUME_SPIKE,
            volume=100,
            open_interest=500,
            volume_oi_ratio=0.2,
            volume_vs_adv=2.0,
            delta=0.5,
            premium=10000.0,
            trade_side=TradeSide.BUY,
            dte=15,
            moneyness=Moneyness.ATM,
            severity=Severity.MEDIUM,
        )

        s1 = serialize(event)
        s2 = serialize(event)
        assert s1["event_id"] != s2["event_id"]

    def test_short_dated_otm_has_its_own_wire_value(self):
        """SHORT_DATED_OTM serializes as OTM, not folded into SPIKE.

        Measured over 30 days of public.uoa_events: SHORT_DATED_OTM is 37.0%
        of all rows and 39.0% of what the SPIKE chip renders, so folding it in
        makes two different findings indistinguishable on the desk. The feed
        renders the string verbatim, so the wire value IS the label (D-A3.1).
        """
        event = UOAEvent(
            timestamp=datetime(2026, 3, 31, 14, 30, 0, tzinfo=timezone.utc),
            symbol="OGJ6C2800",
            underlying="GC",
            strike=2800.0,
            expiry=datetime(2026, 4, 15, tzinfo=timezone.utc),
            option_type=OptionSide.CALL,
            signal_type=UOASignalType.SHORT_DATED_OTM,
            volume=500,
            open_interest=1000,
            volume_oi_ratio=0.5,
            volume_vs_adv=5.0,
            delta=0.45,
            premium=50000.0,
            trade_side=TradeSide.BUY,
            dte=15,
            moneyness=Moneyness.ATM,
            severity=Severity.HIGH,
        )

        serialized = serialize(event)

        assert serialized["signal_type"] == "OTM", (
            f"SHORT_DATED_OTM serialized as {serialized['signal_type']!r}, so a "
            f"short-dated OTM sweep and a volume spike render the same chip"
        )

    def test_uoa_signal_type_mapping(self):
        """Test that all backend signal types map to valid frontend values."""
        from booksmart.websocket.serializers import _UOA_SIGNAL_TYPE_MAP

        valid_frontend = {"BLOCK", "SPIKE", "OTM", "UNUSUAL_RATIO", "ACCUMULATION"}

        for backend_val, frontend_val in _UOA_SIGNAL_TYPE_MAP.items():
            assert frontend_val in valid_frontend, (
                f"Backend {backend_val} maps to {frontend_val} which is not in frontend union"
            )

        # Every backend enum value must have a mapping
        for sig_type in UOASignalType:
            assert sig_type.value in _UOA_SIGNAL_TYPE_MAP, (
                f"Backend signal type {sig_type.value} has no frontend mapping"
            )

    def test_uoa_timestamp_iso_format(self):
        """Test that timestamp is serialized in ISO format."""
        timestamp = datetime(2026, 3, 31, 14, 30, 0, tzinfo=timezone.utc)
        event = UOAEvent(
            timestamp=timestamp,
            symbol="OGJ6C2800",
            underlying="GC",
            strike=2800.0,
            expiry=datetime(2026, 4, 15, tzinfo=timezone.utc),
            option_type=OptionSide.CALL,
            signal_type=UOASignalType.VOLUME_SPIKE,
            volume=100,
            open_interest=500,
            volume_oi_ratio=0.2,
            volume_vs_adv=2.0,
            delta=0.5,
            premium=10000.0,
            trade_side=TradeSide.BUY,
            dte=15,
            moneyness=Moneyness.ATM,
            severity=Severity.MEDIUM,
        )

        serialized = serialize(event)
        assert serialized["timestamp"] == "2026-03-31T14:30:00+00:00"
        assert serialized["expiry"] == "2026-04-15T00:00:00+00:00"

    def test_uoa_rounding(self):
        """Test that numeric values are properly rounded."""
        event = UOAEvent(
            timestamp=datetime(2026, 3, 31, 14, 30, 0, tzinfo=timezone.utc),
            symbol="OGJ6C2800",
            underlying="GC",
            strike=2800.0,
            expiry=datetime(2026, 4, 15, tzinfo=timezone.utc),
            option_type=OptionSide.CALL,
            signal_type=UOASignalType.VOLUME_SPIKE,
            volume=100,
            open_interest=500,
            volume_oi_ratio=0.333333,
            volume_vs_adv=2.666666,
            delta=0.123456,
            premium=12345.6789,
            trade_side=TradeSide.BUY,
            dte=15,
            moneyness=Moneyness.ATM,
            severity=Severity.MEDIUM,
        )

        serialized = serialize(event)
        assert serialized["volume_oi_ratio"] == 0.33
        assert serialized["adv_multiple"] == 2.7
        assert serialized["delta"] == 0.12
        assert serialized["premium"] == 12345.68
        assert serialized["signal_type"] == "SPIKE"  # mapped from VOLUME_SPIKE

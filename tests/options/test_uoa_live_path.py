"""Tests for the live UOA path.

Two paths are covered:
- The live trade path: NatsOptionsFeed parses option trades into OptionTrade
  objects carrying the underlying futures spot price.
- The snapshot path: UOASnapshotAdapter turns quote snapshots into UOA events
  for feeds that provide snapshots but not individual trades.
"""

from datetime import datetime, timezone

import msgpack

from booksmart.options.feeds.config import RithmicOptionsConfig
from booksmart.options.feeds.nats_options_feed import (
    _K_ASK_PRICE,
    _K_BID_PRICE,
    _K_SYMBOL,
    _K_TRADE_PRICE,
    _K_TRADE_SIZE,
    NatsOptionsFeed,
)
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType
from booksmart.options.uoa.snapshot_adapter import UOASnapshotAdapter
from booksmart.options.uoa.types import Moneyness, OptionTrade, Severity, UOASignalType


def create_test_quote(
    symbol: str,
    strike: float,
    option_type: OptionType,
    volume: int,
    open_interest: int,
    bid: float = 10.0,
    ask: float = 11.0,
    delta: float | None = 0.5,
) -> OptionQuote:
    """Create a test option quote."""
    return OptionQuote(
        symbol=symbol,
        underlying="GC",
        strike=strike,
        expiration=datetime(2026, 4, 15, tzinfo=timezone.utc),
        option_type=option_type,
        bid=bid,
        ask=ask,
        volume=volume,
        open_interest=open_interest,
        timestamp=datetime.now(timezone.utc),
        delta=delta,
        gamma=None,
        iv=None,
        last=None,
    )


def create_test_snapshot(
    quotes: list[OptionQuote],
    spot_price: float = 2800.0,
) -> OptionsChainSnapshot:
    """Create a test options chain snapshot."""
    return OptionsChainSnapshot(
        underlying="GC",
        spot_price=spot_price,
        quotes=quotes,
        timestamp=datetime.now(timezone.utc),
        provider="test",
    )


class _FakeMsg:
    """Minimal NATS message stub carrying a msgpack-encoded tick."""

    def __init__(self, tick: dict) -> None:
        self.data = msgpack.packb(tick, use_bin_type=True)


class TestLiveTradePathUnderlyingPrice:
    """The live trade path stamps each OptionTrade with the feed spot price."""

    async def test_option_trade_carries_underlying_price_from_spot_bbo(self):
        """A parsed option trade carries the spot set from the underlying BBO."""
        feed = NatsOptionsFeed(config=RithmicOptionsConfig())

        captured: list[OptionTrade] = []

        async def on_trade(trade: OptionTrade) -> None:
            captured.append(trade)

        feed.set_trade_callback(on_trade)

        # Underlying futures BBO sets the spot (midpoint of bid/ask).
        await feed._on_spot_bbo(_FakeMsg({_K_BID_PRICE: 3050.0, _K_ASK_PRICE: 3051.0}))
        assert feed._spot_price == 3050.5

        # An option trade flows through the live path.
        await feed._on_option_trade(
            _FakeMsg(
                {
                    _K_SYMBOL: "OGM6C3060",
                    _K_TRADE_PRICE: 12.5,
                    _K_TRADE_SIZE: 25,
                }
            )
        )

        assert len(captured) == 1
        assert captured[0].underlying_price == 3050.5

    async def test_option_trade_underlying_price_none_before_spot(self):
        """Before any underlying BBO, the trade's underlying_price is None."""
        feed = NatsOptionsFeed(config=RithmicOptionsConfig())

        captured: list[OptionTrade] = []

        async def on_trade(trade: OptionTrade) -> None:
            captured.append(trade)

        feed.set_trade_callback(on_trade)

        await feed._on_option_trade(
            _FakeMsg(
                {
                    _K_SYMBOL: "OGM6C3060",
                    _K_TRADE_PRICE: 12.5,
                    _K_TRADE_SIZE: 25,
                }
            )
        )

        assert len(captured) == 1
        assert captured[0].underlying_price is None


class TestUOASnapshotAdapter:
    """Test the UOA snapshot adapter."""

    def test_adapter_creation(self):
        """Test adapter can be created."""
        adapter = UOASnapshotAdapter()
        assert adapter.config is not None

    def test_supported_signals(self):
        """Test adapter reports supported signals correctly."""
        adapter = UOASnapshotAdapter()
        supported = adapter.get_supported_signals()
        unsupported = adapter.get_unsupported_signals()

        assert "VOLUME_SPIKE" in supported
        # SKEW_SHIFT is gone entirely (B4): it named a detector nothing can run.
        assert "SKEW_SHIFT" not in supported
        assert "SKEW_SHIFT" not in unsupported
        assert "BLOCK_TRADE" in unsupported
        assert "SHORT_DATED_OTM" in unsupported

    def test_volume_state_tracking(self):
        """Test adapter tracks volume state per symbol."""
        adapter = UOASnapshotAdapter()

        # First snapshot - baseline volume
        quote1 = create_test_quote(
            "OGJ6C2800", 2800, OptionType.CALL, volume=100, open_interest=500
        )
        snapshot1 = create_test_snapshot([quote1])

        events = adapter.process_snapshot(snapshot1)
        assert len(events) == 0  # First snapshot is just baseline

        # Check volume state was created
        assert "OGJ6C2800" in adapter._volume_states
        assert adapter._volume_states["OGJ6C2800"].last_volume == 100

    def test_volume_spike_detection(self):
        """Test volume spike detection with ADV data."""
        adapter = UOASnapshotAdapter()

        # Set ADV for the symbol
        adapter.set_adv("OGJ6C2800", 50)  # ADV = 50

        # First snapshot - baseline
        quote1 = create_test_quote(
            "OGJ6C2800", 2800, OptionType.CALL, volume=100, open_interest=500
        )
        snapshot1 = create_test_snapshot([quote1])
        adapter.process_snapshot(snapshot1)

        # Second snapshot - significant volume increase (3x ADV)
        quote2 = create_test_quote(
            "OGJ6C2800", 2800, OptionType.CALL, volume=250, open_interest=500
        )
        snapshot2 = create_test_snapshot([quote2])
        events = adapter.process_snapshot(snapshot2)

        assert len(events) == 1
        event = events[0]
        assert event.signal_type == UOASignalType.VOLUME_SPIKE
        assert event.symbol == "OGJ6C2800"
        assert event.volume_vs_adv >= 3.0  # 150 delta / 50 ADV = 3x

    def test_volume_spike_detection_without_explicit_adv_lookup(self):
        """Test volume spike fires when ADV set via set_adv() without adv_lookup param.

        This tests the S1 fix: the original code required adv_lookup to be
        passed on every call, which engine.py never did.
        """
        adapter = UOASnapshotAdapter()
        adapter.set_adv("OGJ6C2800", 50)

        # First snapshot - baseline
        quote1 = create_test_quote(
            "OGJ6C2800", 2800, OptionType.CALL, volume=100, open_interest=500
        )
        snapshot1 = create_test_snapshot([quote1])
        adapter.process_snapshot(snapshot1)  # no adv_lookup

        # Second snapshot - volume spike
        quote2 = create_test_quote(
            "OGJ6C2800", 2800, OptionType.CALL, volume=250, open_interest=500
        )
        snapshot2 = create_test_snapshot([quote2])
        events = adapter.process_snapshot(snapshot2)  # no adv_lookup

        assert len(events) == 1
        assert events[0].signal_type == UOASignalType.VOLUME_SPIKE

    def test_volume_spike_severity_levels(self):
        """Test different severity levels based on volume ratio."""
        adapter = UOASnapshotAdapter()
        adapter.set_adv("OGJ6C2800", 100)

        # First snapshot - baseline
        quote1 = create_test_quote(
            "OGJ6C2800", 2800, OptionType.CALL, volume=100, open_interest=500
        )
        snapshot1 = create_test_snapshot([quote1])
        adapter.process_snapshot(snapshot1)

        # Test LOW severity (1.5-9x ADV) — delta=250, ratio=2.5x
        quote2 = create_test_quote(
            "OGJ6C2800", 2800, OptionType.CALL, volume=350, open_interest=500
        )
        snapshot2 = create_test_snapshot([quote2])
        events = adapter.process_snapshot(snapshot2)
        assert events[0].severity == Severity.LOW

        # Reset and test MEDIUM severity (9-25x ADV) — delta=1100, ratio=11x
        adapter.reset()
        adapter.set_adv("OGJ6C2800", 100)
        quote3 = create_test_quote(
            "OGJ6C2800", 2800, OptionType.CALL, volume=100, open_interest=500
        )
        snapshot3 = create_test_snapshot([quote3])
        adapter.process_snapshot(snapshot3)

        quote4 = create_test_quote(
            "OGJ6C2800", 2800, OptionType.CALL, volume=1200, open_interest=500
        )
        snapshot4 = create_test_snapshot([quote4])
        events = adapter.process_snapshot(snapshot4)
        assert events[0].severity == Severity.MEDIUM

    def test_no_event_below_threshold(self):
        """Test that small volume changes don't trigger events."""
        adapter = UOASnapshotAdapter()
        adapter.set_adv("OGJ6C2800", 1000)  # High ADV

        # First snapshot - baseline
        quote1 = create_test_quote(
            "OGJ6C2800", 2800, OptionType.CALL, volume=100, open_interest=500
        )
        snapshot1 = create_test_snapshot([quote1])
        adapter.process_snapshot(snapshot1)

        # Small volume increase (below 1.5x ADV threshold)
        quote2 = create_test_quote(
            "OGJ6C2800", 2800, OptionType.CALL, volume=200, open_interest=500
        )
        snapshot2 = create_test_snapshot([quote2])
        events = adapter.process_snapshot(snapshot2)

        assert len(events) == 0

    def test_multiple_symbols_in_snapshot(self):
        """Test handling multiple symbols in one snapshot."""
        adapter = UOASnapshotAdapter()
        adapter.set_adv("OGJ6C2800", 50)
        adapter.set_adv("OGJ6C2900", 50)

        # First snapshot - baseline
        quote1 = create_test_quote(
            "OGJ6C2800", 2800, OptionType.CALL, volume=100, open_interest=500
        )
        quote2 = create_test_quote(
            "OGJ6C2900", 2900, OptionType.CALL, volume=100, open_interest=500
        )
        snapshot1 = create_test_snapshot([quote1, quote2])
        adapter.process_snapshot(snapshot1)

        # Both symbols have volume spikes
        quote3 = create_test_quote(
            "OGJ6C2800", 2800, OptionType.CALL, volume=300, open_interest=500
        )
        quote4 = create_test_quote(
            "OGJ6C2900", 2900, OptionType.CALL, volume=300, open_interest=500
        )
        snapshot2 = create_test_snapshot([quote3, quote4])

        events = adapter.process_snapshot(snapshot2)

        assert len(events) == 2
        assert events[0].symbol == "OGJ6C2800"
        assert events[1].symbol == "OGJ6C2900"

    def test_reset_clears_state(self):
        """Test that reset clears all tracked state."""
        adapter = UOASnapshotAdapter()
        adapter.set_adv("OGJ6C2800", 50)

        quote1 = create_test_quote(
            "OGJ6C2800", 2800, OptionType.CALL, volume=100, open_interest=500
        )
        snapshot1 = create_test_snapshot([quote1])
        adapter.process_snapshot(snapshot1)

        assert len(adapter._volume_states) > 0

        adapter.reset()

        assert len(adapter._volume_states) == 0
        assert adapter._last_snapshot_time is None
        # ADV cache should also be cleared on reset
        assert adapter.get_adv("OGJ6C2800") == 0.0

    def test_call_option_classification(self):
        """Test that call options are correctly classified."""
        adapter = UOASnapshotAdapter()
        adapter.set_adv("OGJ6C2800", 50)

        quote1 = create_test_quote(
            "OGJ6C2800", 2800, OptionType.CALL, volume=100, open_interest=500
        )
        snapshot1 = create_test_snapshot([quote1])
        adapter.process_snapshot(snapshot1)

        quote2 = create_test_quote(
            "OGJ6C2800", 2800, OptionType.CALL, volume=300, open_interest=500
        )
        snapshot2 = create_test_snapshot([quote2])
        events = adapter.process_snapshot(snapshot2)

        assert events[0].option_type.value == "CALL"

    def test_put_option_classification(self):
        """Test that put options are correctly classified."""
        adapter = UOASnapshotAdapter()
        adapter.set_adv("OGJ6P2800", 50)

        quote1 = create_test_quote("OGJ6P2800", 2800, OptionType.PUT, volume=100, open_interest=500)
        snapshot1 = create_test_snapshot([quote1])
        adapter.process_snapshot(snapshot1)

        quote2 = create_test_quote("OGJ6P2800", 2800, OptionType.PUT, volume=300, open_interest=500)
        snapshot2 = create_test_snapshot([quote2])
        events = adapter.process_snapshot(snapshot2)

        assert events[0].option_type.value == "PUT"

    def test_volume_reset_handling(self):
        """Test handling of volume reset (e.g., new session)."""
        adapter = UOASnapshotAdapter()
        adapter.set_adv("OGJ6C2800", 50)

        # First snapshot - baseline
        quote1 = create_test_quote(
            "OGJ6C2800", 2800, OptionType.CALL, volume=500, open_interest=500
        )
        snapshot1 = create_test_snapshot([quote1])
        adapter.process_snapshot(snapshot1)

        # Volume decreased - simulates session reset
        quote2 = create_test_quote(
            "OGJ6C2800", 2800, OptionType.CALL, volume=100, open_interest=500
        )
        snapshot2 = create_test_snapshot([quote2])
        events = adapter.process_snapshot(snapshot2)

        # Should not crash and should treat as new baseline
        assert len(events) == 0
        assert adapter._volume_states["OGJ6C2800"].last_volume == 100


class TestMoneynessClassification:
    """Test moneyness classification with delta=None fallback (C3 fix)."""

    def test_moneyness_with_delta(self):
        """Test moneyness classification using delta value."""
        adapter = UOASnapshotAdapter()

        # ATM: delta 0.40 - 0.60
        assert adapter._classify_moneyness(delta=0.50) == Moneyness.ATM
        assert adapter._classify_moneyness(delta=-0.50) == Moneyness.ATM

        # ITM: delta >= 0.60
        assert adapter._classify_moneyness(delta=0.70) == Moneyness.ITM

        # OTM: delta < 0.40
        assert adapter._classify_moneyness(delta=0.20) == Moneyness.OTM

    def test_moneyness_with_delta_none_uses_strike_spot(self):
        """Test that delta=None falls back to strike/spot comparison."""
        adapter = UOASnapshotAdapter()

        # Call OTM: strike > spot * 1.03
        result = adapter._classify_moneyness(
            delta=None, strike=3000.0, spot_price=2800.0, is_call=True
        )
        assert result == Moneyness.OTM

        # Call ITM: strike < spot * 0.97
        result = adapter._classify_moneyness(
            delta=None, strike=2600.0, spot_price=2800.0, is_call=True
        )
        assert result == Moneyness.ITM

        # Call ATM: strike ≈ spot
        result = adapter._classify_moneyness(
            delta=None, strike=2800.0, spot_price=2800.0, is_call=True
        )
        assert result == Moneyness.ATM

    def test_moneyness_put_with_delta_none(self):
        """Test put moneyness with delta=None falls back correctly."""
        adapter = UOASnapshotAdapter()

        # Put ITM: strike > spot * 1.03 (puts are ITM above spot)
        result = adapter._classify_moneyness(
            delta=None, strike=3000.0, spot_price=2800.0, is_call=False
        )
        assert result == Moneyness.ITM

        # Put OTM: strike < spot * 0.97 (puts are OTM below spot)
        result = adapter._classify_moneyness(
            delta=None, strike=2600.0, spot_price=2800.0, is_call=False
        )
        assert result == Moneyness.OTM

    def test_moneyness_no_data_defaults_atm(self):
        """Test that when both delta and spot are unavailable, defaults to ATM."""
        adapter = UOASnapshotAdapter()

        result = adapter._classify_moneyness(delta=None, strike=None, spot_price=None)
        assert result == Moneyness.ATM

    def test_moneyness_from_snapshot_with_delta_none(self):
        """Integration test: volume spike event uses strike/spot moneyness when delta is None."""
        adapter = UOASnapshotAdapter()
        adapter.set_adv("OGJ6C3000", 50)

        # Quote with delta=None (like Rithmic provides), OTM call at 3000 with spot 2800
        quote1 = create_test_quote(
            "OGJ6C3000", 3000, OptionType.CALL, volume=100, open_interest=500, delta=None
        )
        snapshot1 = create_test_snapshot([quote1], spot_price=2800.0)
        adapter.process_snapshot(snapshot1)

        quote2 = create_test_quote(
            "OGJ6C3000", 3000, OptionType.CALL, volume=300, open_interest=500, delta=None
        )
        snapshot2 = create_test_snapshot([quote2], spot_price=2800.0)
        events = adapter.process_snapshot(snapshot2)

        assert len(events) == 1
        # Strike 3000 with spot 2800 = OTM call (3000/2800 > 1.03)
        assert events[0].moneyness == Moneyness.OTM


class TestADVAutoPopulation:
    """Test ADV auto-population during warmup period."""

    def test_adv_auto_population_during_warmup(self):
        """Test that ADV is auto-populated after warmup period completes.

        Verifies:
        - No events during warmup (first N snapshots)
        - ADV is calculated and set after warmup
        - Events fire after warmup with proper severity
        """
        # Use short warmup for testing
        warmup_count = 5
        adapter = UOASnapshotAdapter(adv_warmup_snapshots=warmup_count)

        symbol = "OGJ6C2800"

        # Process warmup snapshots - should NOT emit any events
        base_volume = 100
        for i in range(warmup_count):
            quote = create_test_quote(
                symbol,
                2800,
                OptionType.CALL,
                volume=base_volume + (i * 20),  # Incrementing volume
                open_interest=500,
            )
            snapshot = create_test_snapshot([quote])
            events = adapter.process_snapshot(snapshot)

            if i < warmup_count - 1:
                # During warmup, no events should fire
                assert len(events) == 0, f"Expected no events during warmup snapshot {i}"
                # ADV should not be set yet
                assert adapter.get_adv(symbol) == 0.0

        # After warmup completes, ADV should be set
        assert adapter.get_adv(symbol) > 0.0, "ADV should be set after warmup"

        # Now trigger a volume spike - should emit event
        # Current volume after warmup: 100 + (4 * 20) = 180
        # ADV is cumulative_volume / warmup_count
        # cumulative_volume = 100 (first) + 20 + 20 + 20 + 20 = 180 total volume delta
        # Actually: first snapshot sets cumulative_volume=100, then adds deltas
        # So ADV = (100 + 20 + 20 + 20 + 20) / 5 = 36

        # Spike: add 30x ADV worth of volume
        adv = adapter.get_adv(symbol)
        spike_volume = int(180 + (adv * 30))  # 30x ADV spike

        spike_quote = create_test_quote(
            symbol,
            2800,
            OptionType.CALL,
            volume=spike_volume,
            open_interest=500,
        )
        spike_snapshot = create_test_snapshot([spike_quote])
        events = adapter.process_snapshot(spike_snapshot)

        assert len(events) == 1, "Should emit volume spike event after warmup"
        assert events[0].signal_type == UOASignalType.VOLUME_SPIKE
        assert events[0].severity in (Severity.HIGH, Severity.EXTREME)

    def test_no_events_during_warmup_period(self):
        """Test that no events are emitted during the warmup period."""
        warmup_count = 3
        adapter = UOASnapshotAdapter(adv_warmup_snapshots=warmup_count)

        symbol = "OGJ6C2800"
        all_events = []

        # Process snapshots during warmup
        for i in range(warmup_count - 1):
            quote = create_test_quote(
                symbol,
                2800,
                OptionType.CALL,
                volume=100 + (i * 50),  # Large volume changes
                open_interest=500,
            )
            snapshot = create_test_snapshot([quote])
            events = adapter.process_snapshot(snapshot)
            all_events.extend(events)

        # No events should have been emitted during warmup
        assert len(all_events) == 0, "No events should fire during warmup"

    def test_warmup_state_reset_on_volume_reset(self):
        """Test that warmup state resets when volume resets (new session)."""
        warmup_count = 3
        adapter = UOASnapshotAdapter(adv_warmup_snapshots=warmup_count)

        symbol = "OGJ6C2800"

        # Process 2 warmup snapshots
        for i in range(2):
            quote = create_test_quote(
                symbol,
                2800,
                OptionType.CALL,
                volume=100 + (i * 20),
                open_interest=500,
            )
            snapshot = create_test_snapshot([quote])
            adapter.process_snapshot(snapshot)

        # Simulate session reset - volume drops
        reset_quote = create_test_quote(
            symbol,
            2800,
            OptionType.CALL,
            volume=50,  # Lower than previous
            open_interest=500,
        )
        reset_snapshot = create_test_snapshot([reset_quote])
        adapter.process_snapshot(reset_snapshot)

        # Warmup should have reset
        assert adapter._warmup_state[symbol].snapshots_seen == 1
        assert adapter._warmup_state[symbol].warmup_complete is False

    def test_explicit_adv_bypasses_warmup(self):
        """Test that explicitly setting ADV bypasses warmup period."""
        warmup_count = 10
        adapter = UOASnapshotAdapter(adv_warmup_snapshots=warmup_count)

        symbol = "OGJ6C2800"

        # Explicitly set ADV
        adapter.set_adv(symbol, 50)

        # First snapshot - baseline
        quote1 = create_test_quote(symbol, 2800, OptionType.CALL, volume=100, open_interest=500)
        snapshot1 = create_test_snapshot([quote1])
        adapter.process_snapshot(snapshot1)

        # Second snapshot - volume spike (should fire immediately, no warmup)
        quote2 = create_test_quote(symbol, 2800, OptionType.CALL, volume=300, open_interest=500)
        snapshot2 = create_test_snapshot([quote2])
        events = adapter.process_snapshot(snapshot2)

        # Should emit event even though warmup_count=10 hasn't been reached
        assert len(events) == 1
        assert events[0].signal_type == UOASignalType.VOLUME_SPIKE

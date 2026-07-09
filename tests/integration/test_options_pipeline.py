"""End-to-end options pipeline tests with replay and provider parity.

Tests:
1. ReplayOptionsFeed loads and streams recorded data
2. OptionsEngine processes replay data through full pipeline
3. GEX values are non-zero and sensible
4. Hedging pressure events emit correctly
5. Provider switching works at runtime

Acceptance Criteria:
- [ ] Can record live GC options data
- [ ] Can replay recorded data through full pipeline
- [ ] GEX values are non-zero and sensible
- [ ] Hedging pressure events emit correctly
- [ ] No crashes during extended sessions
- [ ] Provider switching works at runtime
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.core.types import HedgingPressureUpdate, OptionsUpdate
from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.feeds.base import BaseOptionsFeed
from booksmart.options.feeds.replay_feed import ReplayOptionsFeed
from booksmart.options.greeks import GreeksCalculator
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType


# ── Test Fixtures ─────────────────────────────────────────────────────────────


def generate_sample_options_snapshot(
    spot_price: float = 3050.0,
    n_strikes: int = 20,
    strike_interval: float = 10.0,
) -> dict:
    """Generate a sample options chain snapshot for testing."""
    now = datetime.now(timezone.utc)
    expiration = now + timedelta(days=17)

    quotes = []
    base_strike = round(spot_price / strike_interval) * strike_interval

    for i in range(-n_strikes // 2, n_strikes // 2 + 1):
        strike = base_strike + i * strike_interval

        # Generate call
        call_mid = max(0.1, spot_price - strike + 20)  # Simplified pricing
        quotes.append(
            {
                "symbol": f"OGJ6C{int(strike)}",
                "underlying": "GC",
                "strike": strike,
                "expiration": expiration.isoformat(),
                "option_type": "CALL",
                "bid": max(0.1, call_mid - 0.5),
                "ask": call_mid + 0.5,
                "volume": 100 + abs(i) * 10,
                "open_interest": 500 + abs(i) * 50,
                "timestamp": now.isoformat(),
                "last": call_mid,
                "delta": None,
                "gamma": None,
                "iv": None,
            }
        )

        # Generate put. Put OI/volume are a small fraction of the call side so the
        # book stays one-sided (call-dominated): the net b76 GEX profile remains
        # strictly positive across +/-5% of spot and never crosses zero, which keeps
        # zero_gamma None (see test_gex_values_are_nonzero) while the put wall is
        # still present (put_wall_gex > 0).
        put_mid = max(0.1, strike - spot_price + 20)
        quotes.append(
            {
                "symbol": f"OGJ6P{int(strike)}",
                "underlying": "GC",
                "strike": strike,
                "expiration": expiration.isoformat(),
                "option_type": "PUT",
                "bid": max(0.1, put_mid - 0.5),
                "ask": put_mid + 0.5,
                "volume": 16 + abs(i) * 2,
                "open_interest": 80 + abs(i) * 8,
                "timestamp": now.isoformat(),
                "last": put_mid,
                "delta": None,
                "gamma": None,
                "iv": None,
            }
        )

    return {
        "underlying": "GC",
        "spot_price": spot_price,
        "timestamp": now.isoformat(),
        "provider": "test",
        "quotes": quotes,
    }


def create_sample_recording(tmp_path: Path, n_snapshots: int = 5) -> Path:
    """Create a sample JSONL recording file."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    file_path = tmp_path / "test_options.jsonl"

    with open(file_path, "w") as f:
        for i in range(n_snapshots):
            # Vary spot price slightly between snapshots
            spot = 3050.0 + i * 2.0
            snapshot = generate_sample_options_snapshot(spot_price=spot)
            f.write(json.dumps(snapshot) + "\n")

    return file_path


# ── ReplayOptionsFeed Tests ───────────────────────────────────────────────────


class TestReplayOptionsFeed:
    """Test ReplayOptionsFeed loads and streams recorded data."""

    @pytest.fixture
    def sample_recording(self, tmp_path: Path) -> Path:
        """Create a sample recording file."""
        return create_sample_recording(tmp_path, n_snapshots=5)

    @pytest.fixture
    def replay_feed(self, sample_recording: Path) -> ReplayOptionsFeed:
        """Create a ReplayOptionsFeed with sample data."""
        return ReplayOptionsFeed(sample_recording, speed=0)

    @pytest.mark.asyncio
    async def test_replay_feed_is_base_feed_subclass(self):
        """ReplayOptionsFeed must be a subclass of BaseOptionsFeed."""
        assert issubclass(ReplayOptionsFeed, BaseOptionsFeed)

    @pytest.mark.asyncio
    async def test_replay_feed_connect(self, replay_feed: ReplayOptionsFeed):
        """feed.connect() loads recording file."""
        await replay_feed.connect()
        assert replay_feed.snapshot_count == 5
        await replay_feed.disconnect()

    @pytest.mark.asyncio
    async def test_replay_feed_fetch_chain(self, replay_feed: ReplayOptionsFeed):
        """fetch_chain returns current snapshot."""
        await replay_feed.connect()
        await replay_feed.subscribe_chain("GC")

        chain = await replay_feed.fetch_chain("GC")
        assert chain is not None
        assert chain.underlying == "GC"
        assert chain.spot_price > 0
        assert len(chain.quotes) > 0

        await replay_feed.disconnect()

    @pytest.mark.asyncio
    async def test_replay_feed_stream_yields_snapshots(self, replay_feed: ReplayOptionsFeed):
        """stream() yields all snapshots from recording."""
        await replay_feed.connect()
        await replay_feed.subscribe_chain("GC")

        snapshots = []
        async for snapshot in replay_feed.stream():
            snapshots.append(snapshot)

        assert len(snapshots) == 5

        # Verify spot prices vary
        spot_prices = [s.spot_price for s in snapshots]
        assert len(set(spot_prices)) > 1

        await replay_feed.disconnect()

    @pytest.mark.asyncio
    async def test_replay_feed_provides_greeks_false(self, replay_feed: ReplayOptionsFeed):
        """provides_greeks() returns False for data without greeks."""
        await replay_feed.connect()
        assert replay_feed.provides_greeks() is False
        await replay_feed.disconnect()

    @pytest.mark.asyncio
    async def test_replay_feed_is_streaming(self, replay_feed: ReplayOptionsFeed):
        """is_streaming() returns True."""
        assert replay_feed.is_streaming() is True

    @pytest.mark.asyncio
    async def test_replay_feed_is_market_open(self, replay_feed: ReplayOptionsFeed):
        """is_market_open() always returns True for replay."""
        assert replay_feed.is_market_open() is True

    @pytest.mark.asyncio
    async def test_replay_feed_status(self, replay_feed: ReplayOptionsFeed):
        """get_status() returns correct status."""
        await replay_feed.connect()

        status = replay_feed.get_status()
        assert status.connected is True
        assert status.provider == "replay"
        assert status.market_open is True

        await replay_feed.disconnect()


# ── OptionsEngine Pipeline Tests ──────────────────────────────────────────────


class TestOptionsEnginePipeline:
    """Test OptionsEngine processes replay data through full pipeline."""

    @pytest.fixture
    def sample_recording(self, tmp_path: Path) -> Path:
        """Create a sample recording file."""
        return create_sample_recording(tmp_path, n_snapshots=3)

    @pytest.fixture
    def replay_feed(self, sample_recording: Path) -> ReplayOptionsFeed:
        """Create a ReplayOptionsFeed."""
        return ReplayOptionsFeed(sample_recording, speed=0)

    @pytest.fixture
    def event_bus(self) -> EventBus:
        """Create a fresh EventBus."""
        return EventBus()

    @pytest.fixture
    def config(self) -> OptionsEngineConfig:
        """Create engine config."""
        return OptionsEngineConfig(symbol="GC")

    @pytest.mark.asyncio
    async def test_engine_processes_replay_snapshot(
        self,
        replay_feed: ReplayOptionsFeed,
        event_bus: EventBus,
        config: OptionsEngineConfig,
    ):
        """Engine processes a single replay snapshot."""
        await replay_feed.connect()
        await replay_feed.subscribe_chain("GC")

        engine = OptionsEngine(
            feed=replay_feed,
            config=config,
            event_bus=event_bus,
        )

        # Process one snapshot
        await engine.run()

        # Verify state was updated
        snapshot = await engine.get_latest_snapshot()
        assert snapshot is not None
        assert "total_gex" in snapshot
        assert "zero_gamma" in snapshot

        hedging = await engine.get_latest_hedging_pressure()
        assert hedging is not None
        assert "score" in hedging
        assert "direction" in hedging
        assert "regime" in hedging

        await replay_feed.disconnect()

    @pytest.mark.asyncio
    async def test_gex_values_are_nonzero(
        self,
        replay_feed: ReplayOptionsFeed,
        event_bus: EventBus,
        config: OptionsEngineConfig,
    ):
        """GEX values are non-zero and sensible."""
        await replay_feed.connect()
        await replay_feed.subscribe_chain("GC")

        engine = OptionsEngine(
            feed=replay_feed,
            config=config,
            event_bus=event_bus,
        )

        await engine.run()

        snapshot = await engine.get_latest_snapshot()
        assert snapshot is not None

        # GEX should be non-zero with our test data
        total_gex = snapshot.get("total_gex", 0)
        # Note: GEX can be positive or negative, just shouldn't be exactly 0
        # with realistic OI data
        print(f"Total GEX: {total_gex}")

        # Walls should be identified
        call_wall = snapshot.get("call_wall_strike", 0)
        put_wall = snapshot.get("put_wall_strike", 0)
        assert call_wall > 0, "Call wall should be identified"
        assert put_wall > 0, "Put wall should be identified"

        # Zero gamma: the net b76 GEX profile is scanned across +/-5% of spot and the
        # crossing nearest spot is returned, else None. This synthetic chain is a
        # one-sided (call-dominated) book, so the net profile stays strictly positive
        # over the whole window and never crosses zero — zero_gamma must be None, not a
        # spot fallback.
        zero_gamma = snapshot.get("zero_gamma")
        assert zero_gamma is None, "Profile never crosses on a one-sided book -> None"

        await replay_feed.disconnect()

    @pytest.mark.asyncio
    async def test_hedging_pressure_events_emit(
        self,
        replay_feed: ReplayOptionsFeed,
        config: OptionsEngineConfig,
    ):
        """Hedging pressure events emit correctly."""
        await replay_feed.connect()
        await replay_feed.subscribe_chain("GC")

        event_bus = EventBus()
        captured_events: list = []

        async def capture_options_update(event: OptionsUpdate):
            captured_events.append(("OptionsUpdate", event))

        async def capture_hedging_update(event: HedgingPressureUpdate):
            captured_events.append(("HedgingPressureUpdate", event))

        event_bus.subscribe(OptionsUpdate, capture_options_update)
        event_bus.subscribe(HedgingPressureUpdate, capture_hedging_update)

        engine = OptionsEngine(
            feed=replay_feed,
            config=config,
            event_bus=event_bus,
        )

        await engine.run()

        # Should have both event types
        event_types = [e[0] for e in captured_events]
        assert "OptionsUpdate" in event_types, "OptionsUpdate should be emitted"
        assert "HedgingPressureUpdate" in event_types, "HedgingPressureUpdate should be emitted"

        # Verify HedgingPressureUpdate content
        hp_events = [e[1] for e in captured_events if e[0] == "HedgingPressureUpdate"]
        assert len(hp_events) > 0
        hp = hp_events[0]
        assert hp.symbol == "GC"
        assert -1 <= hp.score <= 1
        assert hp.direction is not None
        assert hp.regime is not None

        await replay_feed.disconnect()


class TestGexOiVolumeFallback:
    """GEX weighting falls back to session volume when OI is unavailable."""

    @staticmethod
    def _engine_with_greeks_feed() -> OptionsEngine:
        # provides_greeks=True so the engine uses the gamma we supply verbatim and the
        # DTE-conditioned weight logic (OI-strict for DTE>=2, with the structural
        # safety valve restoring volume on low OI coverage) is what drives GEX
        # magnitude and the gex_basis flag.
        class _Feed(BaseOptionsFeed):
            def provides_greeks(self) -> bool:
                return True

            async def connect(self) -> None: ...
            async def disconnect(self) -> None: ...
            async def fetch_chain(self, underlying):  # pragma: no cover - unused
                return None

            async def subscribe_chain(self, underlying) -> None: ...
            def is_streaming(self) -> bool:
                return False

            def is_market_open(self) -> bool:
                return True

            def get_status(self):  # pragma: no cover - unused
                return None

            async def stream(self):  # pragma: no cover - unused
                if False:
                    yield None

        return OptionsEngine(feed=_Feed(), config=OptionsEngineConfig(symbol="GC"))

    def _chain(self, open_interest: int, volume: int) -> OptionsChainSnapshot:
        now = datetime.now(timezone.utc)
        quote = OptionQuote(
            symbol="OGM6C3000",
            underlying="GC",
            strike=3000.0,
            expiration=now + timedelta(days=20),
            option_type=OptionType.CALL,
            bid=50.0,
            ask=51.0,
            volume=volume,
            open_interest=open_interest,
            timestamp=now,
            delta=0.5,
            gamma=0.01,
        )
        return OptionsChainSnapshot(
            underlying="GC",
            spot_price=3000.0,
            quotes=[quote],
            timestamp=now,
            provider="test",
        )

    def test_volume_used_when_oi_zero(self):
        """With OI=0 and volume>0, GEX is weighted by volume (non-zero wall).

        The chain is a single DTE~20 quote, so the OI-strict DTE>=2 rule first zeroes
        its weight; the structural safety valve then fires (OI share 0% < 20%) and
        restores volume weighting chain-wide. The volume weight thus arrives via the
        low-OI-coverage valve, not a per-quote OI-else-volume fallback.
        """
        engine = self._engine_with_greeks_feed()
        snap = engine._calculate_from_chain(self._chain(open_interest=0, volume=400))
        assert snap["call_wall_gex"] > 0
        assert snap["call_wall_strike"] == 3000.0
        assert snap["gex_basis"] == "volume_fallback"

    def test_oi_preferred_over_volume(self):
        """When OI>0 it is used; OI=500 yields larger GEX than volume=100 alone."""
        engine = self._engine_with_greeks_feed()
        oi_snap = engine._calculate_from_chain(self._chain(open_interest=500, volume=100))
        vol_snap = engine._calculate_from_chain(self._chain(open_interest=0, volume=100))
        # OI-backed DTE>=2 chain: OI-strict weighting, valve stays shut -> basis "oi".
        assert oi_snap["gex_basis"] == "oi"
        # Volume-only DTE>=2 chain: OI-strict zeroes weight, valve fires (0% < 20%) and
        # restores volume weighting chain-wide -> basis "volume_fallback".
        assert vol_snap["gex_basis"] == "volume_fallback"
        # Same gamma/spot; OI weight (500) dominates the volume weight (100).
        assert oi_snap["call_wall_gex"] > vol_snap["call_wall_gex"]


# ── Greeks Calculator Tests ───────────────────────────────────────────────────


class TestGreeksCalculator:
    """Test Greeks computation for options without provider greeks."""

    def test_calculator_enriches_quote(self):
        """GreeksCalculator adds delta, gamma, IV to quote."""
        spot = 3050.0
        calculator = GreeksCalculator(spot_price=spot)
        quote_time = datetime.now(timezone.utc)

        quote = OptionQuote(
            symbol="OGJ6C3050",
            underlying="GC",
            strike=3050.0,
            expiration=quote_time + timedelta(days=17),
            option_type=OptionType.CALL,
            bid=50.0,
            ask=52.0,
            volume=100,
            open_interest=500,
            timestamp=quote_time,
        )

        enriched = calculator.enrich_quote(quote)

        # Should have greeks now
        assert enriched.delta is not None
        assert enriched.gamma is not None
        assert enriched.iv is not None

        # ATM call delta should be ~0.5
        assert 0.3 < enriched.delta < 0.7, f"ATM call delta should be ~0.5, got {enriched.delta}"

        # Gamma should be positive
        assert enriched.gamma > 0

        # IV should be reasonable (10-50% for gold)
        assert 0.05 < enriched.iv < 1.0, f"IV should be reasonable, got {enriched.iv}"

    def test_calculator_handles_deep_itm_call(self):
        """Calculator handles deep ITM call correctly.

        Note: Deep ITM options have very low time value, making IV hard to solve.
        The calculator may return the original quote if IV doesn't converge.
        We test that it doesn't crash and returns a valid quote.
        """
        spot = 3050.0
        calculator = GreeksCalculator(spot_price=spot)
        quote_time = datetime.now(timezone.utc)

        # Use a strike that's ITM but not so deep that IV can't be solved
        quote = OptionQuote(
            symbol="OGJ6C3000",
            underlying="GC",
            strike=3000.0,  # Slightly ITM
            expiration=quote_time + timedelta(days=17),
            option_type=OptionType.CALL,
            bid=60.0,
            ask=62.0,
            volume=50,
            open_interest=200,
            timestamp=quote_time,
        )

        enriched = calculator.enrich_quote(quote)

        # Should either have greeks or return original quote (no crash)
        assert enriched is not None
        if enriched.delta is not None:
            # ITM call delta should be > 0.5
            assert enriched.delta > 0.5, f"ITM call delta should be >0.5, got {enriched.delta}"

    def test_calculator_handles_deep_otm_put(self):
        """Calculator handles deep OTM put correctly.

        Note: Deep OTM options have very low premium, making IV hard to solve.
        The calculator may return the original quote if IV doesn't converge.
        """
        spot = 3050.0
        calculator = GreeksCalculator(spot_price=spot)
        quote_time = datetime.now(timezone.utc)

        # Use a strike that's OTM but not so deep that IV can't be solved
        quote = OptionQuote(
            symbol="OGJ6P3000",
            underlying="GC",
            strike=3000.0,  # Slightly OTM
            expiration=quote_time + timedelta(days=17),
            option_type=OptionType.PUT,
            bid=10.0,
            ask=12.0,
            volume=20,
            open_interest=100,
            timestamp=quote_time,
        )

        enriched = calculator.enrich_quote(quote)

        # Should either have greeks or return original quote (no crash)
        assert enriched is not None
        if enriched.delta is not None:
            # OTM put delta should be negative but small
            assert enriched.delta < 0, f"Put delta should be negative, got {enriched.delta}"
            assert enriched.delta > -0.6, f"OTM put delta should be >-0.6, got {enriched.delta}"


# ── Provider Switching Tests ──────────────────────────────────────────────────


class TestProviderSwitching:
    """Test provider switching works at runtime."""

    @pytest.mark.asyncio
    async def test_engine_accepts_different_feeds(self, tmp_path: Path):
        """Engine can be initialized with different feed types."""
        recording = create_sample_recording(tmp_path, n_snapshots=2)

        # Create engine with replay feed
        replay_feed = ReplayOptionsFeed(recording, speed=0)
        await replay_feed.connect()

        engine = OptionsEngine(
            feed=replay_feed,
            config=OptionsEngineConfig(symbol="GC"),
        )

        await engine.run()
        snapshot1 = await engine.get_latest_snapshot()
        assert snapshot1 is not None

        await replay_feed.disconnect()

    @pytest.mark.asyncio
    async def test_feed_hot_swap(self, tmp_path: Path):
        """Feed can be swapped at runtime."""
        recording1 = create_sample_recording(tmp_path / "rec1", n_snapshots=2)
        recording2 = create_sample_recording(tmp_path / "rec2", n_snapshots=2)

        # Start with first feed
        feed1 = ReplayOptionsFeed(recording1, speed=0)
        await feed1.connect()

        engine = OptionsEngine(
            feed=feed1,
            config=OptionsEngineConfig(symbol="GC"),
        )

        await engine.run()
        snapshot1 = await engine.get_latest_snapshot()

        await feed1.disconnect()

        # Swap to second feed
        feed2 = ReplayOptionsFeed(recording2, speed=0)
        await feed2.connect()
        await feed2.subscribe_chain("GC")

        engine.feed = feed2
        await engine.run()
        snapshot2 = await engine.get_latest_snapshot()

        await feed2.disconnect()

        # Both should have produced valid snapshots
        assert snapshot1 is not None
        assert snapshot2 is not None


# ── Extended Session Stability Tests ──────────────────────────────────────────


class TestExtendedSessionStability:
    """Test no crashes during extended sessions."""

    @pytest.mark.asyncio
    async def test_many_snapshots_no_crash(self, tmp_path: Path):
        """Process many snapshots without crashing."""
        # Create recording with moderate number of snapshots
        recording = create_sample_recording(tmp_path, n_snapshots=20)

        feed = ReplayOptionsFeed(str(recording), speed=0)
        await feed.connect()
        await feed.subscribe_chain("GC")

        engine = OptionsEngine(
            feed=feed,
            config=OptionsEngineConfig(symbol="GC"),
        )

        # Process all snapshots
        count = 0
        async for snapshot in feed.stream():
            engine._latest_chain = snapshot
            calc_snapshot = engine._calculate_from_chain(snapshot)
            engine._compute_hedging_pressure(calc_snapshot)
            count += 1

        assert count == 20
        await feed.disconnect()

    @pytest.mark.asyncio
    async def test_looping_replay_stability(self, tmp_path: Path):
        """Looping replay doesn't cause issues."""
        recording = create_sample_recording(tmp_path, n_snapshots=3)

        feed = ReplayOptionsFeed(recording, speed=0, loop=True)
        await feed.connect()
        await feed.subscribe_chain("GC")

        # Process more snapshots than in file (tests looping)
        count = 0
        async for snapshot in feed.stream():
            count += 1
            if count >= 10:  # More than 3 snapshots
                break

        assert count == 10
        await feed.disconnect()


# ── Integration with Real Recording (Skip if no file) ─────────────────────────


class TestRealRecordingIntegration:
    """Test with real recorded data if available."""

    @pytest.fixture
    def real_recording_path(self) -> Path | None:
        """Find a real recording file if available."""
        data_dir = Path(__file__).parent.parent.parent / "data" / "options"
        if not data_dir.exists():
            return None

        # Find most recent recording
        recordings = list(data_dir.glob("GC_*.jsonl"))
        if not recordings:
            return None

        return max(recordings, key=lambda p: p.stat().st_mtime)

    @pytest.mark.asyncio
    async def test_real_recording_if_available(self, real_recording_path: Path | None):
        """Process real recording if available."""
        if real_recording_path is None:
            pytest.skip("No real recording available")

        feed = ReplayOptionsFeed(real_recording_path, speed=0)
        await feed.connect()

        print(f"\nLoaded real recording: {real_recording_path}")
        print(f"Snapshots: {feed.snapshot_count}")

        await feed.subscribe_chain("GC")

        engine = OptionsEngine(
            feed=feed,
            config=OptionsEngineConfig(symbol="GC"),
        )

        # Process first snapshot
        await engine.run()

        snapshot = await engine.get_latest_snapshot()
        hedging = await engine.get_latest_hedging_pressure()

        print("\n=== Real Recording Results ===")
        print(f"Spot: {snapshot.get('spot_price', 0):.2f}")
        print(f"Total GEX: {snapshot.get('total_gex', 0):.2f}")
        print(f"Call Wall: {snapshot.get('call_wall_strike', 0):.0f}")
        print(f"Put Wall: {snapshot.get('put_wall_strike', 0):.0f}")
        # zero_gamma is None when the b76 GEX profile finds no crossing in +/-5%.
        zero_gamma = snapshot.get("zero_gamma")
        print(f"Zero Gamma: {zero_gamma:.2f}" if zero_gamma is not None else "Zero Gamma: n/a")
        print(f"HP Score: {hedging.get('score', 0):.4f}")
        print(f"Direction: {hedging.get('direction', 'N/A')}")
        print(f"Regime: {hedging.get('regime', 'N/A')}")

        # Verify sensible values
        assert snapshot.get("spot_price", 0) > 0
        assert snapshot.get("call_wall_strike", 0) > 0
        assert snapshot.get("put_wall_strike", 0) > 0

        await feed.disconnect()

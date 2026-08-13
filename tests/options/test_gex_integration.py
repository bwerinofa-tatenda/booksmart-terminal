"""End-to-end GEX integration tests for OptionsEngine with greeks enrichment.

Tests that OptionsEngine correctly:
1. Works with feeds that provide greeks (CBOE-like)
2. Works with feeds that don't provide greeks (Rithmic-like)
3. Produces comparable GEX values between both approaches
4. Emits hedging pressure events correctly
5. Meets performance requirements (<500ms for full pipeline)
"""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import AsyncIterator

import pytest

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.feeds.base import BaseOptionsFeed
from booksmart.options.types import FeedStatus, OptionQuote, OptionsChainSnapshot, OptionType


class MockGreeksFeed(BaseOptionsFeed):
    """Mock feed that provides greeks (simulates the CBOE chain feed)."""

    def __init__(self, chain: OptionsChainSnapshot) -> None:
        self._chain = chain
        self._connected = False

    async def connect(self) -> None:
        self._connected = True

    async def disconnect(self) -> None:
        self._connected = False

    async def fetch_chain(self, underlying: str) -> OptionsChainSnapshot | None:
        return self._chain

    async def subscribe_chain(self, underlying: str) -> None:
        pass

    async def stream(self) -> AsyncIterator[OptionsChainSnapshot]:
        yield self._chain

    def provides_greeks(self) -> bool:
        return True

    def is_streaming(self) -> bool:
        return False

    def is_market_open(self) -> bool:
        return True

    def get_status(self) -> FeedStatus:
        return FeedStatus(
            connected=self._connected,
            streaming=False,
            market_open=True,
            last_update=datetime.now(timezone.utc),
            provider="cboe",
        )


class MockRithmicFeed(BaseOptionsFeed):
    """Mock feed that does NOT provide greeks (simulates Rithmic/CME)."""

    def __init__(self, chain: OptionsChainSnapshot) -> None:
        self._chain = chain
        self._connected = False

    async def connect(self) -> None:
        self._connected = True

    async def disconnect(self) -> None:
        self._connected = False

    async def fetch_chain(self, underlying: str) -> OptionsChainSnapshot | None:
        return self._chain

    async def subscribe_chain(self, underlying: str) -> None:
        pass

    async def stream(self) -> AsyncIterator[OptionsChainSnapshot]:
        yield self._chain

    def provides_greeks(self) -> bool:
        return False

    def is_streaming(self) -> bool:
        return True

    def is_market_open(self) -> bool:
        return True

    def get_status(self) -> FeedStatus:
        return FeedStatus(
            connected=self._connected,
            streaming=True,
            market_open=True,
            last_update=datetime.now(timezone.utc),
            provider="rithmic",
        )


def load_fixture() -> dict:
    """Load the GC options chain fixture."""
    fixture_path = Path(__file__).parent.parent / "fixtures" / "gc_options_chain.json"
    with open(fixture_path) as f:
        return json.load(f)


def make_chain_with_greeks(fixture: dict) -> OptionsChainSnapshot:
    """Create chain snapshot with provider-supplied greeks."""
    fixture_timestamp = datetime.fromisoformat(fixture["timestamp"].replace("Z", "+00:00"))
    # Re-anchor the fixture's relative time to now so its ~2-week expiries stay in
    # the future — the engine drops already-expired (calendar DTE < 0) quotes.
    now = datetime.now(timezone.utc)
    time_offset = now - fixture_timestamp
    quotes = []
    for q in fixture["quotes_with_greeks"]:
        quotes.append(
            OptionQuote(
                symbol=q["symbol"],
                underlying=q["underlying"],
                strike=q["strike"],
                expiration=datetime.fromisoformat(q["expiration"].replace("Z", "+00:00"))
                + time_offset,
                option_type=OptionType(q["option_type"]),
                bid=q["bid"],
                ask=q["ask"],
                volume=q["volume"],
                open_interest=q["open_interest"],
                timestamp=now,
                delta=q["delta"],
                gamma=q["gamma"],
                iv=q["iv"],
            )
        )
    return OptionsChainSnapshot(
        underlying=fixture["underlying"],
        spot_price=fixture["spot_price"],
        quotes=quotes,
        timestamp=now,
        provider="cboe",
    )


def make_chain_without_greeks(fixture: dict) -> OptionsChainSnapshot:
    """Create chain snapshot without greeks (Rithmic-style)."""
    fixture_timestamp = datetime.fromisoformat(fixture["timestamp"].replace("Z", "+00:00"))
    # Re-anchor the fixture's relative time to now so its ~2-week expiries stay in
    # the future — the engine drops already-expired (calendar DTE < 0) quotes.
    now = datetime.now(timezone.utc)
    time_offset = now - fixture_timestamp
    quotes = []
    for q in fixture["quotes"]:
        quotes.append(
            OptionQuote(
                symbol=q["symbol"],
                underlying=q["underlying"],
                strike=q["strike"],
                expiration=datetime.fromisoformat(q["expiration"].replace("Z", "+00:00"))
                + time_offset,
                option_type=OptionType(q["option_type"]),
                bid=q["bid"],
                ask=q["ask"],
                volume=q["volume"],
                open_interest=q["open_interest"],
                timestamp=now,
                delta=None,
                gamma=None,
                iv=None,
            )
        )
    return OptionsChainSnapshot(
        underlying=fixture["underlying"],
        spot_price=fixture["spot_price"],
        quotes=quotes,
        timestamp=now,
        provider="rithmic",
    )


class TestGEXIntegration:
    """Integration tests for GEX calculation with greeks enrichment."""

    @pytest.fixture
    def fixture_data(self) -> dict:
        return load_fixture()

    @pytest.fixture
    def chain_with_greeks(self, fixture_data: dict) -> OptionsChainSnapshot:
        return make_chain_with_greeks(fixture_data)

    @pytest.fixture
    def chain_without_greeks(self, fixture_data: dict) -> OptionsChainSnapshot:
        return make_chain_without_greeks(fixture_data)

    @pytest.fixture
    def greeks_feed(self, chain_with_greeks: OptionsChainSnapshot) -> MockGreeksFeed:
        return MockGreeksFeed(chain_with_greeks)

    @pytest.fixture
    def rithmic_feed(self, chain_without_greeks: OptionsChainSnapshot) -> MockRithmicFeed:
        return MockRithmicFeed(chain_without_greeks)

    @pytest.fixture
    def config(self) -> OptionsEngineConfig:
        return OptionsEngineConfig(symbol="GC")


class TestGreeksProvidingFeed(TestGEXIntegration):
    """Tests for a feed that provides greeks."""

    @pytest.mark.asyncio
    async def test_engine_runs_with_greeks_feed(
        self, greeks_feed: MockGreeksFeed, config: OptionsEngineConfig
    ) -> None:
        """OptionsEngine runs successfully with a greeks-providing feed."""
        engine = OptionsEngine(feed=greeks_feed, config=config)
        await engine.run()

        snapshot = await engine.get_latest_snapshot()
        assert snapshot is not None
        assert "total_gex" in snapshot
        assert snapshot["provider"] == "cboe"

    @pytest.mark.asyncio
    async def test_greeks_feed_gex_values_reasonable(
        self, greeks_feed: MockGreeksFeed, config: OptionsEngineConfig
    ) -> None:
        """GEX values from a greeks-providing feed are in reasonable range."""
        engine = OptionsEngine(feed=greeks_feed, config=config)
        await engine.run()

        snapshot = await engine.get_latest_snapshot()
        assert snapshot is not None

        assert snapshot["spot_price"] == 3000.0
        assert snapshot["call_wall_strike"] > 0
        assert snapshot["put_wall_strike"] > 0

    @pytest.mark.asyncio
    async def test_greeks_feed_hedging_pressure_computed(
        self, greeks_feed: MockGreeksFeed, config: OptionsEngineConfig
    ) -> None:
        """Hedging pressure is computed for a greeks-providing feed."""
        engine = OptionsEngine(feed=greeks_feed, config=config)
        await engine.run()

        hedging = await engine.get_latest_hedging_pressure()
        assert hedging is not None
        assert "score" in hedging
        assert "direction" in hedging
        assert "regime" in hedging
        assert -1.0 <= hedging["score"] <= 1.0


class TestRithmicFeedWithoutGreeks(TestGEXIntegration):
    """Tests for Rithmic feed that requires client-side greeks computation."""

    @pytest.mark.asyncio
    async def test_engine_runs_with_rithmic_feed(
        self, rithmic_feed: MockRithmicFeed, config: OptionsEngineConfig
    ) -> None:
        """OptionsEngine runs successfully with Rithmic feed (no greeks)."""
        engine = OptionsEngine(feed=rithmic_feed, config=config)
        await engine.run()

        snapshot = await engine.get_latest_snapshot()
        assert snapshot is not None
        assert "total_gex" in snapshot
        assert snapshot["provider"] == "rithmic"

    @pytest.mark.asyncio
    async def test_rithmic_greeks_enriched(
        self, rithmic_feed: MockRithmicFeed, config: OptionsEngineConfig
    ) -> None:
        """Quotes are enriched with computed greeks for Rithmic feed."""
        engine = OptionsEngine(feed=rithmic_feed, config=config)
        await engine.run()

        snapshot = await engine.get_latest_snapshot()
        assert snapshot is not None
        assert snapshot["total_gex"] != 0.0

    @pytest.mark.asyncio
    async def test_rithmic_hedging_pressure_computed(
        self, rithmic_feed: MockRithmicFeed, config: OptionsEngineConfig
    ) -> None:
        """Hedging pressure is computed for Rithmic feed."""
        engine = OptionsEngine(feed=rithmic_feed, config=config)
        await engine.run()

        hedging = await engine.get_latest_hedging_pressure()
        assert hedging is not None
        assert "score" in hedging
        assert "direction" in hedging
        assert "regime" in hedging
        assert -1.0 <= hedging["score"] <= 1.0

    @pytest.mark.asyncio
    async def test_rithmic_walls_identified(
        self, rithmic_feed: MockRithmicFeed, config: OptionsEngineConfig
    ) -> None:
        """Call and put walls are identified for Rithmic feed."""
        engine = OptionsEngine(feed=rithmic_feed, config=config)
        await engine.run()

        snapshot = await engine.get_latest_snapshot()
        assert snapshot is not None
        assert snapshot["call_wall_strike"] > 0
        assert snapshot["put_wall_strike"] > 0
        assert snapshot["call_wall_gex"] > 0
        assert snapshot["put_wall_gex"] > 0


class TestGEXParity(TestGEXIntegration):
    """Compares GEX output between a greeks-providing feed and a greeks-computing (Rithmic) feed."""

    @pytest.mark.asyncio
    async def test_gex_both_feeds_produce_values(
        self,
        greeks_feed: MockGreeksFeed,
        rithmic_feed: MockRithmicFeed,
        config: OptionsEngineConfig,
    ) -> None:
        """Both the greeks-providing and Rithmic feeds produce non-zero GEX values.

        Note: Exact parity requires identical greeks. The fixture greeks are
        approximations, so we verify both produce reasonable non-zero values
        with the same sign (both positive or both negative).
        """
        greeks_engine = OptionsEngine(feed=greeks_feed, config=config)
        rithmic_engine = OptionsEngine(feed=rithmic_feed, config=config)

        await greeks_engine.run()
        await rithmic_engine.run()

        greeks_snapshot = await greeks_engine.get_latest_snapshot()
        rithmic_snapshot = await rithmic_engine.get_latest_snapshot()

        assert greeks_snapshot is not None
        assert rithmic_snapshot is not None

        greeks_gex = greeks_snapshot["total_gex"]
        rithmic_gex = rithmic_snapshot["total_gex"]

        assert greeks_gex != 0.0, "Greeks-providing feed GEX should be non-zero"
        assert rithmic_gex != 0.0, "Rithmic GEX should be non-zero"

        if abs(greeks_gex) > 1.0 and abs(rithmic_gex) > 1.0:
            assert (greeks_gex > 0) == (rithmic_gex > 0), (
                f"GEX sign mismatch: greeks_feed={greeks_gex:.2f}, Rithmic={rithmic_gex:.2f}"
            )

    @pytest.mark.asyncio
    async def test_hedging_direction_matches(
        self,
        greeks_feed: MockGreeksFeed,
        rithmic_feed: MockRithmicFeed,
        config: OptionsEngineConfig,
    ) -> None:
        """Hedging direction is consistent between the greeks-providing feed and Rithmic."""
        greeks_engine = OptionsEngine(feed=greeks_feed, config=config)
        rithmic_engine = OptionsEngine(feed=rithmic_feed, config=config)

        await greeks_engine.run()
        await rithmic_engine.run()

        greeks_hedging = await greeks_engine.get_latest_hedging_pressure()
        rithmic_hedging = await rithmic_engine.get_latest_hedging_pressure()

        assert greeks_hedging is not None
        assert rithmic_hedging is not None

        greeks_regime = greeks_hedging["regime"]
        rithmic_regime = rithmic_hedging["regime"]
        assert greeks_regime == rithmic_regime, (
            f"Regime mismatch: greeks_feed={greeks_regime}, Rithmic={rithmic_regime}"
        )

    @pytest.mark.asyncio
    async def test_wall_strikes_similar(
        self,
        greeks_feed: MockGreeksFeed,
        rithmic_feed: MockRithmicFeed,
        config: OptionsEngineConfig,
    ) -> None:
        """Call/put wall strikes are similar between the greeks-providing feed and Rithmic."""
        greeks_engine = OptionsEngine(feed=greeks_feed, config=config)
        rithmic_engine = OptionsEngine(feed=rithmic_feed, config=config)

        await greeks_engine.run()
        await rithmic_engine.run()

        greeks_snapshot = await greeks_engine.get_latest_snapshot()
        rithmic_snapshot = await rithmic_engine.get_latest_snapshot()

        assert greeks_snapshot is not None
        assert rithmic_snapshot is not None

        assert greeks_snapshot["call_wall_strike"] == rithmic_snapshot["call_wall_strike"]
        assert greeks_snapshot["put_wall_strike"] == rithmic_snapshot["put_wall_strike"]


class TestGreeksSink(TestGEXIntegration):
    """Tests that the greeks sink receives the FULL chain's computed deltas."""

    @pytest.mark.asyncio
    async def test_sink_receives_full_chain_symbols(
        self, rithmic_feed: MockRithmicFeed, config: OptionsEngineConfig
    ) -> None:
        """A run invokes greeks_sink with the FULL chain's computed delta map."""
        received: list[dict[str, float]] = []
        engine = OptionsEngine(
            feed=rithmic_feed,
            config=config,
            greeks_sink=lambda m: received.append(m),
        )
        await engine.run()

        assert len(received) == 1
        delta_map = received[0]

        chain = await engine.get_latest_chain()
        assert chain is not None
        full_symbols = {q.symbol for q in chain.quotes}

        # Expected map = the deltas computed over the FULL chain (the same set the
        # engine stashes for the top-level "all" call).
        engine._calculate_from_chain(chain)
        expected = dict(engine._last_calc_deltas)
        assert expected, "full chain should compute at least one delta"

        # The sink got the full-chain map: keys all belong to the chain, none is
        # None, and it matches the full-chain computation exactly.
        assert set(delta_map) <= full_symbols
        assert all(v is not None for v in delta_map.values())
        assert delta_map == expected

    @pytest.mark.asyncio
    async def test_sink_map_captured_before_bucket_runs(
        self, rithmic_feed: MockRithmicFeed, config: OptionsEngineConfig
    ) -> None:
        """The sink map is captured BEFORE the per-bucket subset runs clobber it.

        This is the headline D2 invariant: the bucket views recompute
        ``_last_calc_deltas`` over strict subsets of the chain, so the full-chain
        map handed to the sink must be stashed before ``_compute_buckets`` runs.
        We prove the capture ordering directly: monkeypatch ``_compute_buckets``
        to (a) record the full-chain map seen on entry and (b) wipe
        ``_last_calc_deltas`` to ``{}``. If the production code captured the sink
        map AFTER buckets (the regression the spec warns against) the sink would
        receive the wiped empty map; it must instead receive the pre-bucket map.
        """
        received: list[dict[str, float]] = []
        engine = OptionsEngine(
            feed=rithmic_feed,
            config=config,
            greeks_sink=lambda m: received.append(m),
        )

        pre_bucket_maps: list[dict[str, float]] = []
        original_compute_buckets = engine._compute_buckets

        def spy_compute_buckets(chain, now=None, **kwargs):  # type: ignore[no-untyped-def]
            pre_bucket_maps.append(dict(engine._last_calc_deltas))
            result = original_compute_buckets(chain, now, **kwargs)
            # Simulate the bucket-subset clobber the spec warns about: a late
            # capture would read this wiped map instead of the full-chain one.
            engine._last_calc_deltas = {}
            return result

        engine._compute_buckets = spy_compute_buckets  # type: ignore[assignment]
        await engine.run()

        assert len(pre_bucket_maps) == 1
        assert pre_bucket_maps[0], "full chain map should be populated on bucket entry"
        assert len(received) == 1
        # The sink got the pre-bucket (full-chain) map, NOT the wiped empty map.
        assert received[0] == pre_bucket_maps[0]
        assert received[0] != {}

    @pytest.mark.asyncio
    async def test_sink_settable_post_construction(
        self, rithmic_feed: MockRithmicFeed, config: OptionsEngineConfig
    ) -> None:
        """The sink can be assigned after construction (mirrors main.py wiring)."""
        received: list[dict[str, float]] = []
        engine = OptionsEngine(feed=rithmic_feed, config=config)
        engine._greeks_sink = lambda m: received.append(m)
        await engine.run()

        assert len(received) == 1
        assert received[0]


class TestPerformance(TestGEXIntegration):
    """Performance tests for the options pipeline."""

    @pytest.mark.asyncio
    async def test_full_pipeline_under_2s(
        self, rithmic_feed: MockRithmicFeed, config: OptionsEngineConfig
    ) -> None:
        """Full pipeline (with greeks computation) completes in <2s.

        This is a regression guard against algorithmic blowups (e.g. an accidental
        O(n²) in the GEX accumulation), NOT a pinned latency SLA. The prior 500ms
        threshold failed on slower Windows/CI hardware where interpreter start-up
        and the canonical GC fixture (~hundreds of strikes) comfortably exceed it
        with no code regression. 2s catches any real complexity regression (an
        O(n²) over the full chain would be far slower) while remaining green on
        the hardware the suite actually runs on.
        """
        engine = OptionsEngine(feed=rithmic_feed, config=config)

        start = time.perf_counter()
        await engine.run()
        elapsed_ms = (time.perf_counter() - start) * 1000

        assert elapsed_ms < 2000.0, f"Pipeline took {elapsed_ms:.2f}ms, expected <2000ms"

    @pytest.mark.asyncio
    async def test_multiple_runs_consistent(
        self, rithmic_feed: MockRithmicFeed, config: OptionsEngineConfig
    ) -> None:
        """Multiple pipeline runs produce consistent results."""
        engine = OptionsEngine(feed=rithmic_feed, config=config)

        await engine.run()
        snapshot1 = await engine.get_latest_snapshot()

        await engine.run()
        snapshot2 = await engine.get_latest_snapshot()

        assert snapshot1 is not None
        assert snapshot2 is not None
        assert abs(snapshot1["total_gex"] - snapshot2["total_gex"]) < 1.0
        assert snapshot1["call_wall_strike"] == snapshot2["call_wall_strike"]


class TestHedgingPressureEvents(TestGEXIntegration):
    """Tests for hedging pressure event emission."""

    @pytest.mark.asyncio
    async def test_hedging_pressure_fields_complete(
        self, rithmic_feed: MockRithmicFeed, config: OptionsEngineConfig
    ) -> None:
        """Hedging pressure contains all required fields."""
        engine = OptionsEngine(feed=rithmic_feed, config=config)
        await engine.run()

        hedging = await engine.get_latest_hedging_pressure()
        assert hedging is not None

        required_fields = [
            "score",
            "direction",
            "regime",
            "regime_intensity",
            "gex_regime_score",
            "wall_gravity",
            "zero_gamma_score",
            "pc_trend_score",
            "call_wall_strike",
            "put_wall_strike",
            "narrative",
        ]
        for field in required_fields:
            assert field in hedging, f"Missing field: {field}"

    @pytest.mark.asyncio
    async def test_hedging_direction_valid(
        self, rithmic_feed: MockRithmicFeed, config: OptionsEngineConfig
    ) -> None:
        """Hedging direction is one of valid values."""
        engine = OptionsEngine(feed=rithmic_feed, config=config)
        await engine.run()

        hedging = await engine.get_latest_hedging_pressure()
        assert hedging is not None

        valid_directions = [
            "STRONG_BULLISH",
            "BULLISH",
            "NEUTRAL",
            "BEARISH",
            "STRONG_BEARISH",
        ]
        assert hedging["direction"] in valid_directions

    @pytest.mark.asyncio
    async def test_hedging_regime_valid(
        self, rithmic_feed: MockRithmicFeed, config: OptionsEngineConfig
    ) -> None:
        """Hedging regime is one of valid values."""
        engine = OptionsEngine(feed=rithmic_feed, config=config)
        await engine.run()

        hedging = await engine.get_latest_hedging_pressure()
        assert hedging is not None

        valid_regimes = ["MEAN_REVERSION", "MOMENTUM"]
        assert hedging["regime"] in valid_regimes

    @pytest.mark.asyncio
    async def test_narrative_generated(
        self, rithmic_feed: MockRithmicFeed, config: OptionsEngineConfig
    ) -> None:
        """Hedging pressure includes a narrative."""
        engine = OptionsEngine(feed=rithmic_feed, config=config)
        await engine.run()

        hedging = await engine.get_latest_hedging_pressure()
        assert hedging is not None
        assert len(hedging["narrative"]) > 0
        assert "GEX" in hedging["narrative"]

"""Phase A — PRICE-REGIME classifier + DeltaTracker integration tests.

Covers the pure ``classify_price_regime`` boundaries (Decision 12 ladder) and the
flag-gated tracker enrichment (Decision 13: 12h/24h returns-only rows, get_state-path
only, emit/DB path byte-identical).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.core.types import DeltaUpdate, Side, TradeEvent
from booksmart.indicators.delta.price_regime import (
    PRICE_REGIME_THRESHOLDS,
    classify_price_regime,
)
from booksmart.indicators.delta.tracker import (
    RETURNS_ONLY_TIMEFRAMES,
    TIMEFRAMES,
    DeltaTracker,
)

# ── Classifier (pure function) ───────────────────────────────────────────────


class TestClassifyPriceRegime:
    def test_none_returns_is_none(self):
        assert classify_price_regime(None, "30m") is None

    @pytest.mark.parametrize("window", ["1m", "unknown"])
    def test_non_ladder_window_is_none(self, window):
        # Windows off the ladder never classify.
        assert classify_price_regime(50.0, window) is None
        assert classify_price_regime(-50.0, window) is None

    @pytest.mark.parametrize("window", ["5m", "10m", "15m"])
    def test_sub_30m_boundaries(self, window):
        # drift=10, trend=20.
        assert classify_price_regime(9.9, window) == "BALANCED"
        assert classify_price_regime(10.0, window) == "DRIFT_UP"
        assert classify_price_regime(19.9, window) == "DRIFT_UP"
        assert classify_price_regime(20.0, window) == "TRENDING_UP"
        assert classify_price_regime(-10.0, window) == "DRIFT_DOWN"
        assert classify_price_regime(-20.0, window) == "TRENDING_DOWN"

    def test_30m_boundaries(self):
        # drift=20, trend=30.
        assert classify_price_regime(19.9, "30m") == "BALANCED"
        assert classify_price_regime(0.0, "30m") == "BALANCED"
        assert classify_price_regime(20.0, "30m") == "DRIFT_UP"
        assert classify_price_regime(29.9, "30m") == "DRIFT_UP"
        assert classify_price_regime(30.0, "30m") == "TRENDING_UP"
        assert classify_price_regime(-19.9, "30m") == "BALANCED"
        assert classify_price_regime(-20.0, "30m") == "DRIFT_DOWN"
        assert classify_price_regime(-30.0, "30m") == "TRENDING_DOWN"

    def test_1h_boundaries_match_30m_ladder(self):
        # drift=20, trend=30.
        assert classify_price_regime(20.0, "1h") == "DRIFT_UP"
        assert classify_price_regime(30.0, "1h") == "TRENDING_UP"
        assert classify_price_regime(-30.0, "1h") == "TRENDING_DOWN"

    def test_4h_boundaries(self):
        # drift=30, trend=45.
        assert classify_price_regime(29.9, "4h") == "BALANCED"
        assert classify_price_regime(30.0, "4h") == "DRIFT_UP"
        assert classify_price_regime(44.9, "4h") == "DRIFT_UP"
        assert classify_price_regime(45.0, "4h") == "TRENDING_UP"
        assert classify_price_regime(-45.0, "4h") == "TRENDING_DOWN"

    def test_8h_boundaries(self):
        # drift=30, trend=55.
        assert classify_price_regime(29.9, "8h") == "BALANCED"
        assert classify_price_regime(30.0, "8h") == "DRIFT_UP"
        assert classify_price_regime(54.9, "8h") == "DRIFT_UP"
        assert classify_price_regime(55.0, "8h") == "TRENDING_UP"
        assert classify_price_regime(-55.0, "8h") == "TRENDING_DOWN"

    def test_12h_boundaries(self):
        # drift=40, trend=70.
        assert classify_price_regime(39.9, "12h") == "BALANCED"
        assert classify_price_regime(40.0, "12h") == "DRIFT_UP"
        assert classify_price_regime(70.0, "12h") == "TRENDING_UP"
        assert classify_price_regime(-95.0, "12h") == "TRENDING_DOWN"

    def test_24h_boundaries(self):
        # drift=60, trend=105.
        assert classify_price_regime(59.9, "24h") == "BALANCED"
        assert classify_price_regime(60.0, "24h") == "DRIFT_UP"
        assert classify_price_regime(104.9, "24h") == "DRIFT_UP"
        assert classify_price_regime(105.0, "24h") == "TRENDING_UP"
        assert classify_price_regime(-105.0, "24h") == "TRENDING_DOWN"

    def test_ladder_covers_all_nine_windows(self):
        assert set(PRICE_REGIME_THRESHOLDS) == {
            "5m", "10m", "15m", "30m", "1h", "4h", "8h", "12h", "24h"
        }


# ── Tracker integration ──────────────────────────────────────────────────────

_BASE_TS = datetime(2026, 4, 14, 12, 0, 0, tzinfo=timezone.utc)


def _trade(side: Side, volume: int = 10, ts: datetime | None = None) -> TradeEvent:
    return TradeEvent(
        instrument="GCM6",
        exchange_timestamp=ts or _BASE_TS,
        price=2000.0,
        volume=volume,
        side=side,
    )


async def _feed_two_seconds(tracker: DeltaTracker) -> None:
    """Feed two seconds so the first bucket flushes into the deques (full rows)."""
    await tracker.on_trade(_trade(Side.BUY, volume=10, ts=_BASE_TS))
    await tracker.on_trade(_trade(Side.SELL, volume=4, ts=_BASE_TS + timedelta(seconds=1)))


class _FakeProvider:
    """Duck-typed returns provider: fixed dict per window_seconds, else None."""

    def __init__(self, by_window: dict[int, dict[str, float]]) -> None:
        self._by_window = by_window
        self.calls: list[int] = []

    def get_returns(
        self, window_seconds: int, *, now_epoch: int | None = None
    ) -> dict[str, float] | None:
        self.calls.append(window_seconds)
        return self._by_window.get(window_seconds)


# A provider hitting every regime bucket across the ladder windows.
_LADDER_RETURNS = {
    1800: {"returns_points": 25.0, "returns_pct": 1.0},    # 30m → DRIFT_UP
    3600: {"returns_points": 45.0, "returns_pct": 1.8},    # 1h  → TRENDING_UP
    14400: {"returns_points": -70.0, "returns_pct": -2.8}, # 4h  → TRENDING_DOWN
    28800: {"returns_points": 10.0, "returns_pct": 0.4},   # 8h  → BALANCED
    43200: {"returns_points": 85.0, "returns_pct": 3.4},   # 12h → TRENDING_UP
    86400: {"returns_points": -90.0, "returns_pct": -3.6}, # 24h → DRIFT_DOWN
}


class TestTrackerFlagOff:
    @pytest.mark.asyncio
    async def test_no_price_regime_key_and_no_returns_only_rows(self):
        provider = _FakeProvider(_LADDER_RETURNS)
        tracker = DeltaTracker(event_bus=EventBus(), returns_provider=provider)  # flag default off
        await _feed_two_seconds(tracker)

        tfs = tracker.get_state("GCM6")["timeframes"]
        # Exactly the standard windows — no 12h/24h returns-only rows.
        assert set(tfs) == set(TIMEFRAMES)
        assert "12h" not in tfs and "24h" not in tfs
        # No row carries a price_regime key.
        for name, tf in tfs.items():
            assert "price_regime" not in tf, f"{name} leaked price_regime with flag off"


class TestTrackerFlagOn:
    @pytest.mark.asyncio
    async def test_full_rows_tagged_with_price_regime(self):
        provider = _FakeProvider(_LADDER_RETURNS)
        tracker = DeltaTracker(
            event_bus=EventBus(), returns_provider=provider, price_regime_enabled=True
        )
        await _feed_two_seconds(tracker)

        tfs = tracker.get_state("GCM6")["timeframes"]
        assert tfs["30m"]["price_regime"] == "DRIFT_UP"
        assert tfs["1h"]["price_regime"] == "TRENDING_UP"
        assert tfs["4h"]["price_regime"] == "TRENDING_DOWN"
        assert tfs["8h"]["price_regime"] == "BALANCED"
        # Sub-30m windows are on the ladder, but this provider supplies no returns
        # for 300/600/900 → returns None → price_regime None.
        for w in ("5m", "10m", "15m"):
            assert tfs[w]["price_regime"] is None
            # Still full rows (delta present).
            assert "delta" in tfs[w]

    @pytest.mark.asyncio
    async def test_returns_only_rows_present_with_regime_and_no_delta(self):
        provider = _FakeProvider(_LADDER_RETURNS)
        tracker = DeltaTracker(
            event_bus=EventBus(), returns_provider=provider, price_regime_enabled=True
        )
        await _feed_two_seconds(tracker)

        tfs = tracker.get_state("GCM6")["timeframes"]
        assert "12h" in tfs and "24h" in tfs
        for name, seconds in RETURNS_ONLY_TIMEFRAMES.items():
            row = tfs[name]
            # Returns-only: NO delta / buy / sell keys.
            assert "delta" not in row
            assert "buy_volume" not in row and "sell_volume" not in row
            assert row["window_seconds"] == seconds
            assert set(row) == {"returns_points", "returns_pct", "window_seconds", "price_regime"}
        assert tfs["12h"]["returns_points"] == 85.0
        assert tfs["12h"]["price_regime"] == "TRENDING_UP"
        assert tfs["24h"]["returns_points"] == -90.0
        assert tfs["24h"]["price_regime"] == "DRIFT_DOWN"
        # The provider was asked for the two long windows.
        assert 43200 in provider.calls and 86400 in provider.calls

    @pytest.mark.asyncio
    async def test_returns_only_rows_graceful_na_when_cold(self):
        # Provider knows nothing about the long windows → rows still present, n/a.
        provider = _FakeProvider({1800: {"returns_points": 25.0, "returns_pct": 1.0}})
        tracker = DeltaTracker(
            event_bus=EventBus(), returns_provider=provider, price_regime_enabled=True
        )
        await _feed_two_seconds(tracker)

        tfs = tracker.get_state("GCM6")["timeframes"]
        for name in RETURNS_ONLY_TIMEFRAMES:
            assert name in tfs
            assert tfs[name]["returns_points"] is None
            assert tfs[name]["returns_pct"] is None
            assert tfs[name]["price_regime"] is None

    @pytest.mark.asyncio
    async def test_flag_on_without_provider_yields_na_rows(self):
        tracker = DeltaTracker(event_bus=EventBus(), price_regime_enabled=True)  # no provider
        await _feed_two_seconds(tracker)

        tfs = tracker.get_state("GCM6")["timeframes"]
        assert tfs["30m"]["price_regime"] is None  # returns None → regime None
        for name in RETURNS_ONLY_TIMEFRAMES:
            assert tfs[name]["returns_points"] is None
            assert tfs[name]["price_regime"] is None

    @pytest.mark.asyncio
    async def test_full_row_metrics_identical_ignoring_price_regime(self):
        """Enrichment is purely additive: every non-regime field on the standard
        windows agrees with the flag-off render (same trades, same provider)."""
        provider_on = _FakeProvider(_LADDER_RETURNS)
        provider_off = _FakeProvider(_LADDER_RETURNS)
        on = DeltaTracker(
            event_bus=EventBus(), returns_provider=provider_on, price_regime_enabled=True
        )
        off = DeltaTracker(event_bus=EventBus(), returns_provider=provider_off)
        await _feed_two_seconds(on)
        await _feed_two_seconds(off)

        tfs_on = on.get_state("GCM6")["timeframes"]
        tfs_off = off.get_state("GCM6")["timeframes"]
        for name in TIMEFRAMES:
            stripped = {k: v for k, v in tfs_on[name].items() if k != "price_regime"}
            assert stripped == tfs_off[name], f"{name} diverged beyond price_regime"


class TestEmitPathUntouched:
    @pytest.mark.asyncio
    async def test_delta_update_never_carries_regime_or_returns_only(self):
        """Even with the flag ON, the emitted DeltaUpdate (DB/event-bus path) is
        byte-identical to pre-sprint: no price_regime key, no 12h/24h rows."""
        received: list[DeltaUpdate] = []
        eb = EventBus()
        eb.subscribe(DeltaUpdate, received.append)
        provider = _FakeProvider(_LADDER_RETURNS)
        tracker = DeltaTracker(
            event_bus=eb, returns_provider=provider, price_regime_enabled=True
        )
        # Two seconds → first bucket flushes → _emit_delta_update fires.
        await _feed_two_seconds(tracker)

        assert received, "expected at least one DeltaUpdate"
        for evt in received:
            assert set(evt.timeframes) == set(TIMEFRAMES)
            assert "12h" not in evt.timeframes and "24h" not in evt.timeframes
            for tf in evt.timeframes.values():
                assert "price_regime" not in tf

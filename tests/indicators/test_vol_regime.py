"""Phase 2 — VOL-REGIME (range axis) classifier + DeltaTracker integration tests.

Covers the pure ``classify_vol_regime`` boundaries (matched-anchor ladder) and the
flag-gated tracker enrichment (get_state-path only; emit/DB path byte-identical, and
the vol keys are purely additive over the price-regime render).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.core.types import DeltaUpdate, Side, TradeEvent
from booksmart.indicators.delta.tracker import (
    RETURNS_ONLY_TIMEFRAMES,
    TIMEFRAMES,
    DeltaTracker,
)
from booksmart.indicators.delta.vol_regime import (
    VOL_REGIME_THRESHOLDS,
    classify_vol_regime,
)

# ── Classifier (pure function) ───────────────────────────────────────────────


class TestClassifyVolRegime:
    def test_none_range_is_none(self):
        assert classify_vol_regime(None, "30m") is None

    @pytest.mark.parametrize("window", ["1m", "unknown"])
    def test_non_ladder_window_is_none(self, window):
        assert classify_vol_regime(50.0, window) is None
        assert classify_vol_regime(0.0, window) is None

    @pytest.mark.parametrize("window", ["5m", "10m", "15m"])
    def test_sub_30m_boundaries(self, window):
        # elevated=15, expanded=28.
        assert classify_vol_regime(14.9, window) == "QUIET"
        assert classify_vol_regime(15.0, window) == "ELEVATED"
        assert classify_vol_regime(27.9, window) == "ELEVATED"
        assert classify_vol_regime(28.0, window) == "EXPANDED"

    def test_30m_boundaries(self):
        # elevated=30, expanded=45.
        assert classify_vol_regime(29.9, "30m") == "QUIET"
        assert classify_vol_regime(30.0, "30m") == "ELEVATED"
        assert classify_vol_regime(44.9, "30m") == "ELEVATED"
        assert classify_vol_regime(45.0, "30m") == "EXPANDED"

    def test_1h_boundaries_match_30m_ladder(self):
        # elevated=30, expanded=45.
        assert classify_vol_regime(30.0, "1h") == "ELEVATED"
        assert classify_vol_regime(45.0, "1h") == "EXPANDED"

    def test_4h_boundaries(self):
        # elevated=55, expanded=70.
        assert classify_vol_regime(54.9, "4h") == "QUIET"
        assert classify_vol_regime(55.0, "4h") == "ELEVATED"
        assert classify_vol_regime(69.9, "4h") == "ELEVATED"
        assert classify_vol_regime(70.0, "4h") == "EXPANDED"

    def test_8h_boundaries(self):
        # elevated=55, expanded=85.
        assert classify_vol_regime(54.9, "8h") == "QUIET"
        assert classify_vol_regime(55.0, "8h") == "ELEVATED"
        assert classify_vol_regime(84.9, "8h") == "ELEVATED"
        assert classify_vol_regime(85.0, "8h") == "EXPANDED"

    def test_12h_boundaries(self):
        # elevated=75, expanded=105.
        assert classify_vol_regime(74.9, "12h") == "QUIET"
        assert classify_vol_regime(75.0, "12h") == "ELEVATED"
        assert classify_vol_regime(105.0, "12h") == "EXPANDED"

    def test_24h_boundaries(self):
        # elevated=115, expanded=160.
        assert classify_vol_regime(114.9, "24h") == "QUIET"
        assert classify_vol_regime(115.0, "24h") == "ELEVATED"
        assert classify_vol_regime(159.9, "24h") == "ELEVATED"
        assert classify_vol_regime(160.0, "24h") == "EXPANDED"

    def test_ladder_covers_all_nine_windows(self):
        assert set(VOL_REGIME_THRESHOLDS) == {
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
    await tracker.on_trade(_trade(Side.BUY, volume=10, ts=_BASE_TS))
    await tracker.on_trade(_trade(Side.SELL, volume=4, ts=_BASE_TS + timedelta(seconds=1)))


class _FakeReturnsProvider:
    def __init__(self, by_window: dict[int, dict[str, float]]) -> None:
        self._by_window = by_window
        self.calls: list[int] = []

    def get_returns(
        self, window_seconds: int, *, now_epoch: int | None = None
    ) -> dict[str, float] | None:
        self.calls.append(window_seconds)
        return self._by_window.get(window_seconds)


class _FakeRangeProvider:
    def __init__(self, by_window: dict[int, dict[str, float]]) -> None:
        self._by_window = by_window
        self.calls: list[int] = []

    def get_range(
        self, window_seconds: int, *, now_epoch: int | None = None
    ) -> dict[str, float] | None:
        self.calls.append(window_seconds)
        return self._by_window.get(window_seconds)


_LADDER_RETURNS = {
    1800: {"returns_points": 25.0, "returns_pct": 1.0},    # 30m → DRIFT_UP
    3600: {"returns_points": 45.0, "returns_pct": 1.8},    # 1h  → TRENDING_UP
    14400: {"returns_points": -70.0, "returns_pct": -2.8}, # 4h  → TRENDING_DOWN
    28800: {"returns_points": 10.0, "returns_pct": 0.4},   # 8h  → BALANCED
    43200: {"returns_points": 85.0, "returns_pct": 3.4},   # 12h → TRENDING_UP
    86400: {"returns_points": -90.0, "returns_pct": -3.6}, # 24h → DRIFT_DOWN
}

# range >= |displacement| by construction; each hits a distinct vol bucket.
_LADDER_RANGES = {
    300: {"range_points": 16.0},    # 5m  elevated=15  → ELEVATED
    600: {"range_points": 14.0},    # 10m               → QUIET
    900: {"range_points": 30.0},    # 15m expanded=28  → EXPANDED
    1800: {"range_points": 46.0},   # 30m expanded=45  → EXPANDED
    3600: {"range_points": 30.0},   # 1h  elevated=30  → ELEVATED
    14400: {"range_points": 72.0},  # 4h  expanded=70  → EXPANDED
    28800: {"range_points": 60.0},  # 8h  elevated=55  → ELEVATED
    43200: {"range_points": 80.0},  # 12h elevated=75  → ELEVATED
    86400: {"range_points": 200.0}, # 24h expanded=160 → EXPANDED
}


class TestVolFlagOff:
    @pytest.mark.asyncio
    async def test_no_range_keys_in_get_state_or_emit(self):
        received: list[DeltaUpdate] = []
        eb = EventBus()
        eb.subscribe(DeltaUpdate, received.append)
        tracker = DeltaTracker(
            event_bus=eb,
            returns_provider=_FakeReturnsProvider(_LADDER_RETURNS),
            range_provider=_FakeRangeProvider(_LADDER_RANGES),
            price_regime_enabled=True,  # price on, vol OFF
        )
        await _feed_two_seconds(tracker)

        tfs = tracker.get_state("GCM6")["timeframes"]
        for name, tf in tfs.items():
            assert "range_points" not in tf, f"{name} leaked range_points with vol off"
            assert "vol_regime" not in tf, f"{name} leaked vol_regime with vol off"
        # Emitted DeltaUpdate path is untouched too.
        assert received
        for evt in received:
            for tf in evt.timeframes.values():
                assert "range_points" not in tf
                assert "vol_regime" not in tf


class TestVolFlagOnPriceOn:
    @pytest.mark.asyncio
    async def test_standard_rows_carry_both_new_keys(self):
        tracker = DeltaTracker(
            event_bus=EventBus(),
            returns_provider=_FakeReturnsProvider(_LADDER_RETURNS),
            range_provider=_FakeRangeProvider(_LADDER_RANGES),
            price_regime_enabled=True,
            vol_regime_enabled=True,
        )
        await _feed_two_seconds(tracker)

        tfs = tracker.get_state("GCM6")["timeframes"]
        assert tfs["5m"]["range_points"] == 16.0
        assert tfs["5m"]["vol_regime"] == "ELEVATED"
        assert tfs["10m"]["vol_regime"] == "QUIET"
        assert tfs["15m"]["vol_regime"] == "EXPANDED"
        assert tfs["30m"]["vol_regime"] == "EXPANDED"
        assert tfs["4h"]["vol_regime"] == "EXPANDED"
        assert tfs["8h"]["vol_regime"] == "ELEVATED"

    @pytest.mark.asyncio
    async def test_returns_only_rows_exact_key_set(self):
        rng = _FakeRangeProvider(_LADDER_RANGES)
        tracker = DeltaTracker(
            event_bus=EventBus(),
            returns_provider=_FakeReturnsProvider(_LADDER_RETURNS),
            range_provider=rng,
            price_regime_enabled=True,
            vol_regime_enabled=True,
        )
        await _feed_two_seconds(tracker)

        tfs = tracker.get_state("GCM6")["timeframes"]
        for name, _seconds in RETURNS_ONLY_TIMEFRAMES.items():
            assert set(tfs[name]) == {
                "returns_points", "returns_pct", "window_seconds",
                "price_regime", "range_points", "vol_regime",
            }
        assert tfs["12h"]["vol_regime"] == "ELEVATED"
        assert tfs["24h"]["vol_regime"] == "EXPANDED"
        # The range provider was asked for the two long windows.
        assert 43200 in rng.calls and 86400 in rng.calls

    @pytest.mark.asyncio
    async def test_additive_identity_over_vol_axis(self):
        """Stripping the two new keys from the vol-on render reproduces the
        vol-off render (price on in both) byte-for-byte."""
        on = DeltaTracker(
            event_bus=EventBus(),
            returns_provider=_FakeReturnsProvider(_LADDER_RETURNS),
            range_provider=_FakeRangeProvider(_LADDER_RANGES),
            price_regime_enabled=True,
            vol_regime_enabled=True,
        )
        off = DeltaTracker(
            event_bus=EventBus(),
            returns_provider=_FakeReturnsProvider(_LADDER_RETURNS),
            range_provider=_FakeRangeProvider(_LADDER_RANGES),
            price_regime_enabled=True,  # vol OFF
        )
        await _feed_two_seconds(on)
        await _feed_two_seconds(off)

        tfs_on = on.get_state("GCM6")["timeframes"]
        tfs_off = off.get_state("GCM6")["timeframes"]
        assert set(tfs_on) == set(tfs_off)
        for name in tfs_on:
            stripped = {
                k: v for k, v in tfs_on[name].items()
                if k not in ("range_points", "vol_regime")
            }
            assert stripped == tfs_off[name], f"{name} diverged beyond the vol keys"


class TestVolFlagOnPriceOff:
    @pytest.mark.asyncio
    async def test_returns_only_rows_have_no_price_regime_key(self):
        tracker = DeltaTracker(
            event_bus=EventBus(),
            returns_provider=_FakeReturnsProvider(_LADDER_RETURNS),
            range_provider=_FakeRangeProvider(_LADDER_RANGES),
            vol_regime_enabled=True,  # price OFF, vol on
        )
        await _feed_two_seconds(tracker)

        tfs = tracker.get_state("GCM6")["timeframes"]
        assert "12h" in tfs and "24h" in tfs
        for name in RETURNS_ONLY_TIMEFRAMES:
            assert set(tfs[name]) == {
                "returns_points", "returns_pct", "window_seconds",
                "range_points", "vol_regime",
            }
            assert "price_regime" not in tfs[name]
        # Standard rows carry vol keys but never price_regime.
        for name in TIMEFRAMES:
            assert "vol_regime" in tfs[name]
            assert "price_regime" not in tfs[name]

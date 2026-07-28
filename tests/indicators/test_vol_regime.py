"""Phase 2 — VOL-REGIME (range axis) classifier + DeltaTracker integration tests.

Covers the pure ``classify_vol_regime`` boundaries (matched-anchor ladder) and the
flag-gated tracker enrichment (get_state-path only; emit/DB path byte-identical, and
the vol keys are purely additive over the price-regime render).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from math import nextafter

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.core.types import DeltaUpdate, Side, TradeEvent
from booksmart.indicators.delta.price_regime import PRICE_REGIME_THRESHOLDS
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

_LADDER_WINDOWS = ("5m", "10m", "15m", "30m", "1h", "4h", "8h", "12h", "24h")


class TestClassifyVolRegime:
    def test_none_range_is_none(self):
        assert classify_vol_regime(None, "30m") is None

    @pytest.mark.parametrize("window", ["1m", "unknown"])
    def test_non_ladder_window_is_none(self, window):
        assert classify_vol_regime(50.0, window) is None
        assert classify_vol_regime(0.0, window) is None

    @pytest.mark.parametrize("window", _LADDER_WINDOWS)
    def test_boundaries_resolve_through_the_live_ladder(self, window):
        """The rung VALUES are not the subject here — the split convention is.

        These used to transcribe the ladder (``# elevated=15, expanded=28.``),
        i.e. they were a copy of the implementation and the #129/D118 re-seed
        would have been "fixed" by re-copying from the thing under test.
        Resolving through the production dict pins ``range < elevated`` =
        QUIET, ``elevated <= range < expanded`` = ELEVATED, ``>= expanded`` =
        EXPANDED for whatever ladder is deployed. Ladder shape is pinned in
        ``test_regime_ladder_shape.py``; the level is the calibration script's.
        """
        elevated = VOL_REGIME_THRESHOLDS[window]["elevated"]
        expanded = VOL_REGIME_THRESHOLDS[window]["expanded"]
        # ``nextafter`` toward zero is the largest float strictly below the rung,
        # so the strict ``<`` is what is tested rather than a hand-picked epsilon.
        assert classify_vol_regime(0.0, window) == "QUIET"
        assert classify_vol_regime(nextafter(elevated, 0.0), window) == "QUIET"
        assert classify_vol_regime(elevated, window) == "ELEVATED"
        assert classify_vol_regime(nextafter(expanded, 0.0), window) == "ELEVATED"
        assert classify_vol_regime(expanded, window) == "EXPANDED"

    def test_classifier_reads_the_ladder_by_reference(self, monkeypatch):
        """Mutation proof, and an R3 binding guard.

        ``configure_vol_regime`` overwrites this dict IN PLACE at boot, so every
        product's live ladder arrives by reference and the module literal is only
        the pre-boot fallback. A classifier that bound its thresholds at import
        would pass every other test here and silently ignore ES/NQ.
        """
        monkeypatch.setitem(
            VOL_REGIME_THRESHOLDS, "5m", {"elevated": 1000.0, "expanded": 2000.0}
        )
        assert classify_vol_regime(999.0, "5m") == "QUIET"
        assert classify_vol_regime(1000.0, "5m") == "ELEVATED"
        assert classify_vol_regime(2000.0, "5m") == "EXPANDED"

    def test_ladder_covers_all_nine_windows(self):
        assert set(VOL_REGIME_THRESHOLDS) == set(_LADDER_WINDOWS)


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


_ALL_TIMEFRAMES = {**TIMEFRAMES, **RETURNS_ONLY_TIMEFRAMES}


def _range_for(window: str, bucket: str) -> float:
    """A range that lands squarely in ``bucket`` under the LIVE ladder.

    Derived from the production thresholds rather than transcribed: these rows
    exercise PLUMBING (does the provider's number reach the row and get tagged),
    so a re-seed must not be able to silently retarget one at a different
    bucket. It could before — #129/D118 moved 5m ``elevated`` 15.0 -> 9.0, which
    turned the old literal ``16.0`` from ELEVATED into EXPANDED.
    """
    elevated = VOL_REGIME_THRESHOLDS[window]["elevated"]
    expanded = VOL_REGIME_THRESHOLDS[window]["expanded"]
    if bucket == "QUIET":
        return elevated / 2.0
    if bucket == "ELEVATED":
        return (elevated + expanded) / 2.0
    return expanded * 1.5


# The price axis is not under test in this file; a BALANCED read at every window
# keeps the fixture coherent with ``range >= |displacement|`` (half a drift rung
# is below half an elevated rung, since elevated > drift everywhere — the
# invariant pinned in ``test_regime_ladder_shape.py``).
_LADDER_RETURNS = {
    seconds: {
        "returns_points": PRICE_REGIME_THRESHOLDS[window]["drift"] / 2.0,
        "returns_pct": 0.5,
    }
    for window, seconds in _ALL_TIMEFRAMES.items()
}

# Each window hits a distinct vol bucket.
_LADDER_BUCKETS = {
    "5m": "ELEVATED",
    "10m": "QUIET",
    "15m": "EXPANDED",
    "30m": "EXPANDED",
    "1h": "ELEVATED",
    "4h": "EXPANDED",
    "8h": "ELEVATED",
    "12h": "ELEVATED",
    "24h": "EXPANDED",
}
_LADDER_RANGES = {
    _ALL_TIMEFRAMES[window]: {"range_points": _range_for(window, bucket)}
    for window, bucket in _LADDER_BUCKETS.items()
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
        assert tfs["5m"]["range_points"] == _range_for("5m", "ELEVATED")
        for window in TIMEFRAMES:
            assert tfs[window]["vol_regime"] == _LADDER_BUCKETS[window]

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
        assert tfs["12h"]["vol_regime"] == _LADDER_BUCKETS["12h"]
        assert tfs["24h"]["vol_regime"] == _LADDER_BUCKETS["24h"]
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

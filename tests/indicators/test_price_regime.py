"""Phase A — PRICE-REGIME classifier + DeltaTracker integration tests.

Covers the pure ``classify_price_regime`` boundaries (Decision 12 ladder) and the
flag-gated tracker enrichment (Decision 13: 12h/24h returns-only rows, get_state-path
only, emit/DB path byte-identical).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from math import nextafter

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

_LADDER_WINDOWS = ("5m", "10m", "15m", "30m", "1h", "4h", "8h", "12h", "24h")


class TestClassifyPriceRegime:
    def test_none_returns_is_none(self):
        assert classify_price_regime(None, "30m") is None

    @pytest.mark.parametrize("window", ["1m", "unknown"])
    def test_non_ladder_window_is_none(self, window):
        # Windows off the ladder never classify.
        assert classify_price_regime(50.0, window) is None
        assert classify_price_regime(-50.0, window) is None

    @pytest.mark.parametrize("window", _LADDER_WINDOWS)
    def test_boundaries_resolve_through_the_live_ladder(self, window):
        """The rung VALUES are not the subject here — the split convention is.

        These used to transcribe the ladder (``# drift=10, trend=20.``), which
        made them a copy of the implementation: the #129/D118 re-seed moved
        every rung and the transcription would have had to be re-copied from
        the thing under test to go green again. Resolving through the
        production dict instead pins ``|x| < drift`` = BALANCED,
        ``drift <= |x| < trend`` = DRIFT, ``|x| >= trend`` = TRENDING for
        whatever ladder is deployed. A re-seed must NOT touch this test; a
        change to the comparison operators must break it.

        The ladder's own shape and level are pinned elsewhere — shape in
        ``test_regime_ladder_shape.py``, level by ``scripts/calibrate_regime_cdf.py``
        against real bars.
        """
        drift = PRICE_REGIME_THRESHOLDS[window]["drift"]
        trend = PRICE_REGIME_THRESHOLDS[window]["trend"]
        # ``nextafter`` toward zero is the largest float strictly below the rung,
        # so the strict ``<`` is what is tested — not a hand-picked epsilon that
        # merely happens to be smaller than the gap between rungs.
        assert classify_price_regime(0.0, window) == "BALANCED"
        assert classify_price_regime(nextafter(drift, 0.0), window) == "BALANCED"
        assert classify_price_regime(drift, window) == "DRIFT_UP"
        assert classify_price_regime(nextafter(trend, 0.0), window) == "DRIFT_UP"
        assert classify_price_regime(trend, window) == "TRENDING_UP"
        # Magnitude picks the rung; sign only picks the label.
        assert classify_price_regime(-nextafter(drift, 0.0), window) == "BALANCED"
        assert classify_price_regime(-drift, window) == "DRIFT_DOWN"
        assert classify_price_regime(nextafter(-trend, 0.0), window) == "DRIFT_DOWN"
        assert classify_price_regime(-trend, window) == "TRENDING_DOWN"

    def test_classifier_reads_the_ladder_by_reference(self, monkeypatch):
        """Mutation proof, and an R3 binding guard.

        ``products/templates.py:configure_price_regime`` overwrites this dict
        IN PLACE at boot (``clear()``/``update()``) — every product's live
        ladder arrives that way, and the module literal is only the pre-boot
        fallback. So the classifier must read the dict by reference: swap a
        rung and the same input has to change label. A classifier that bound
        the thresholds at import (default arg, module-level copy) would pass
        every other test in this file and silently ignore ES/NQ's ladders.
        """
        monkeypatch.setitem(
            PRICE_REGIME_THRESHOLDS, "5m", {"drift": 1000.0, "trend": 2000.0}
        )
        assert classify_price_regime(999.0, "5m") == "BALANCED"
        assert classify_price_regime(1000.0, "5m") == "DRIFT_UP"
        assert classify_price_regime(2000.0, "5m") == "TRENDING_UP"

    def test_ladder_covers_all_nine_windows(self):
        assert set(PRICE_REGIME_THRESHOLDS) == set(_LADDER_WINDOWS)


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


_ALL_TIMEFRAMES = {**TIMEFRAMES, **RETURNS_ONLY_TIMEFRAMES}


def _returns_for(window: str, label: str) -> float:
    """A displacement that lands squarely in ``label`` under the LIVE ladder.

    Derived from the production thresholds rather than transcribed: what the
    tracker tests are about is PLUMBING (does the provider's number reach the
    row and get tagged), not the rung values, so a re-seed must not be able to
    silently retarget a fixture row at a different bucket. Before #129/D118
    these were literals and ``25.0`` meant DRIFT_UP at 30m; after it, the same
    literal means TRENDING_UP.
    """
    drift = PRICE_REGIME_THRESHOLDS[window]["drift"]
    trend = PRICE_REGIME_THRESHOLDS[window]["trend"]
    sign = -1.0 if label.endswith("_DOWN") else 1.0
    if label == "BALANCED":
        return sign * drift / 2.0  # nonzero, so a falsy-check bug still shows
    if label.startswith("DRIFT"):
        return sign * (drift + trend) / 2.0
    return sign * trend * 1.5


# A provider hitting every regime bucket across the ladder windows.
_LADDER_LABELS = {
    "30m": "DRIFT_UP",
    "1h": "TRENDING_UP",
    "4h": "TRENDING_DOWN",
    "8h": "BALANCED",
    "12h": "TRENDING_UP",
    "24h": "DRIFT_DOWN",
}
_LADDER_RETURNS = {
    _ALL_TIMEFRAMES[window]: {
        "returns_points": _returns_for(window, label),
        "returns_pct": _returns_for(window, label) / 25.0,
    }
    for window, label in _LADDER_LABELS.items()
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
        assert tfs["12h"]["returns_points"] == _returns_for("12h", "TRENDING_UP")
        assert tfs["12h"]["price_regime"] == "TRENDING_UP"
        assert tfs["24h"]["returns_points"] == _returns_for("24h", "DRIFT_DOWN")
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

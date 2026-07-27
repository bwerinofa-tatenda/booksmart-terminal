"""Feed gaps must not wipe SVI's warm-up (bug register M1, svi warmup arm 1).

WHAT this pins: a feed gap — a bridge reconnect, or the scheduled market break —
calls ``SVITracker.on_feed_gap()``, which keeps every CLOSED volume bucket and
drops only the in-flight one. A genuine CME session boundary and a contract roll
still call ``reset_session()``, and that still wipes everything.

WHY it matters: ``_compute_freshness_meta`` grades SVI ``warmup="incomplete"``
below 20 closed buckets, ``runtime.py`` defers the whole SVI specialist on any
such class, and ``fusion.py`` zeroes the flow vote when the finding is degraded —
so a directional regime, which needs every dimension to report, loses one.
Wiping the count on every reconnect made the bar unreachable: ES closes 1-2
buckets an hour on a quiet overnight tape, so 20 buckets is 10-20 HOURS away.

Measured live 2026-07-27. ES's ``buckets_completed`` high-water mark in
``svi_metrics`` sat pinned at **1** for eleven consecutive hours (22:00-09:00
UTC) and was seen dropping 15 -> 9 -> 6 mid-session. Over 48h, ``svi`` was the
single largest starvation contributor at 55.9% of specialist slots degraded, and
panels with ZERO degraded specialists ran ES 4.2% / NQ 8.7% / GC 23.8%.

ES and NQ additionally take a daily wipe GC cannot: their 16:15-16:30 ET CME
equity-index break makes ``market_data_allowed()`` false, which disconnects the
feed through the same ``reset_market_runtime_state`` path. COMEX metals carry no
such break, which is a large part of why GC's clean-panel rate is ~5x ES's.

These assertions resolve through the REAL ``SVITracker`` driven into the REAL
``ContextEngine`` — deliberately NOT the ``FakeSVITracker`` stub used by
``test_context_engine_svi_clock.py`` — because the defect lives in the seam
between the two, and a stub would just re-assert whatever we chose to stub.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.ai.context_engine import ContextEngine
from booksmart.core.event_bus import EventBus
from booksmart.core.types import Side, TradeEvent
from booksmart.indicators.svi.config import SVIConfig
from booksmart.indicators.svi.tracker import SVITracker

# _compute_freshness_meta's hardcoded bar. Pinned as a local literal ON PURPOSE:
# importing the module's own constant would let a change to it silently redefine
# the requirement this file exists to state.
WARMUP_BUCKETS_REQUIRED = 20


def _config(**overrides) -> SVIConfig:
    values = {
        "bucket_volume": 10,
        "short_window": 3,
        "long_window": 6,
        "snr_window": 4,
        "warm_up_buckets": 4,
        "directional_min_buckets": 3,
        "k_persistence": 2,
        "k_lead": 2,
        "cooldown_seconds": 120,
    }
    values.update(overrides)
    return SVIConfig(**values)


async def _warmed_tracker(
    n_buckets: int = 25, *, last_close: datetime | None = None
) -> SVITracker:
    """A tracker past the 20-bucket bar, its final close stamped ``last_close``.

    One trade of exactly ``bucket_volume`` closes exactly one bucket, so the
    bucket count is the trade count and no carry volume is left in flight.
    """
    tracker = SVITracker(EventBus(), _config())
    end = last_close or datetime.now(timezone.utc)
    start = end - timedelta(seconds=n_buckets - 1)
    for index in range(n_buckets):
        await tracker.on_trade(
            TradeEvent(
                instrument="ESU6",
                exchange_timestamp=start + timedelta(seconds=index),
                price=100.0 + index,
                volume=10,
                side=Side.BUY if index % 2 == 0 else Side.SELL,
            )
        )
    assert tracker._total_buckets_completed == n_buckets
    return tracker


async def _svi_meta(tracker: SVITracker) -> dict:
    engine = ContextEngine(svi_tracker=tracker)
    ctx = await engine.build_context("ESU6")
    return ctx["_freshness_meta"]["svi"]


@pytest.mark.asyncio
async def test_feed_gap_keeps_warmup_complete():
    """THE defect. A reconnect must not send SVI back to square one."""
    tracker = await _warmed_tracker()
    assert (await _svi_meta(tracker))["warmup"] == "complete"

    tracker.on_feed_gap()

    meta = await _svi_meta(tracker)
    assert meta["warmup"] == "complete"
    assert meta["buckets_completed"] >= WARMUP_BUCKETS_REQUIRED


@pytest.mark.asyncio
async def test_session_reset_still_wipes_warmup():
    """The control. If this ever matches the test above, ``on_feed_gap`` has
    stopped being a distinct thing and the session boundary has been broken."""
    tracker = await _warmed_tracker()
    assert (await _svi_meta(tracker))["warmup"] == "complete"

    tracker.reset_session()

    meta = await _svi_meta(tracker)
    assert meta["warmup"] == "incomplete"
    assert meta["buckets_completed"] == 0


@pytest.mark.asyncio
async def test_feed_gap_drops_the_straddling_bucket():
    """No bucket may span the gap.

    The in-flight bucket holds pre-gap volume; keeping it would let post-gap
    trades finish filling it, producing one bucket whose middle is missing and
    whose price return is measured across the outage.
    """
    tracker = await _warmed_tracker()
    # Half-fill the next bucket, then lose the feed.
    await tracker.on_trade(
        TradeEvent(
            instrument="ESU6",
            exchange_timestamp=datetime.now(timezone.utc),
            price=250.0,
            volume=5,
            side=Side.BUY,
        )
    )
    assert tracker._current_bucket.total_volume == 5

    tracker.on_feed_gap()

    assert tracker._current_bucket.total_volume == 0
    assert tracker._current_bucket.start_time is None
    assert tracker._current_bucket.start_price == 0.0


@pytest.mark.asyncio
async def test_feed_gap_preserves_accumulators_but_bumps_generation():
    """Closed-bucket derivatives are historical fact and must survive.

    The generation bump is the D8 hazard: a ``_close_bucket`` awaiting mid-flight
    must abandon its post-await tail rather than restore carry volume into the
    bucket we just replaced.
    """
    tracker = await _warmed_tracker()
    completed = list(tracker._completed_buckets)
    ema, weighted = tracker._ema, tracker._weighted_short
    cum, regime = tracker._cum_signed_volume, tracker._confirmed_regime
    generation_before = tracker._reset_generation

    tracker.on_feed_gap()

    assert list(tracker._completed_buckets) == completed
    assert tracker._total_buckets_completed == len(completed)
    assert tracker._ema == ema
    assert tracker._weighted_short == weighted
    assert tracker._cum_signed_volume == cum
    assert tracker._confirmed_regime == regime
    assert tracker._last_update is not None
    assert tracker._reset_generation == generation_before + 1


@pytest.mark.asyncio
async def test_feed_gap_does_not_make_a_stale_clock_look_live():
    """Preserving warm-up must not paper over a genuinely dead feed.

    This is the safety property of the whole change. Warm-up survives the gap,
    but the AGE arm still grades the suite ``stale`` while no new bucket closes,
    so ``coverage_complete`` stays false and the specialist still defers. If this
    test fails, the fix has bought clean panels by voting on frozen data.
    """
    stale_close = datetime.now(timezone.utc) - timedelta(seconds=3600)
    tracker = await _warmed_tracker(last_close=stale_close)

    tracker.on_feed_gap()

    meta = await _svi_meta(tracker)
    assert meta["warmup"] == "complete"
    assert meta["freshness"] == "stale"
    assert meta["coverage_complete"] is False

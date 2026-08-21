"""D358 step 1: the refill sensor, driven through the production entry point.

The sensor exists because the marker path cannot see a refill at all. Its flush
loop gates on NET book change (``dynamics.py`` ``_flush_window``), and a level
that is consumed and replenished nets to about zero by construction, so it is
skipped every window. Worse, and this is what shapes the tests below: the
sub-comparison that BUILDS an accumulator skips ``delta == 0``, so a level whose
size is restored between two samples has no accumulator at all. A sensor driven
by the accumulators would therefore miss precisely the fastest, most mechanical
refill. Every test here drives the tape instead, which is the only source that
sees it.

Tests run through ``LiquidityMarker.on_frame``, the production entry point,
rather than against the tracker in isolation. Async for the reason
``test_liquidity_trade_input`` records: ``EventBus.publish_sync`` schedules onto
the running loop and drops the event silently when there is none, so a
synchronous version captures nothing and every assertion below it passes
vacuously. Each test asserts something was emitted before asserting anything
about it.
"""

from __future__ import annotations

import asyncio
import time
from datetime import datetime, timezone

from booksmart.core.event_bus import EventBus
from booksmart.core.types import LiquidityRefillEvent, Side, TradeEvent
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.liquidity.dynamics import LiquidityMarker

_INSTRUMENT = "GCZ6"
_MID = 3300.0
_BID = 3299.0  # 10 ticks below the mid at tick_size 0.10, so NEAR
_ASK = 3301.0
_FAR_BID = 3280.0  # 200 ticks below, past near_max_ticks 100


def _config() -> HeatmapConfig:
    return HeatmapConfig(
        tick_size=0.10,
        near_max_ticks=100,
        cluster_ticks=5,
        min_cluster_persistence_pct=0.30,
        min_cluster_volume=1,
        min_persistence_frames=10,
        trend_shift_lookback_frames=20,
        frame_interval_ms=100,
    )


def _trade(price: float, volume: int) -> TradeEvent:
    return TradeEvent(
        instrument=_INSTRUMENT,
        exchange_timestamp=datetime.now(timezone.utc),
        price=price,
        volume=volume,
        side=Side.BUY,
    )


class _Tape:
    """Drives windows through ``on_frame`` and collects refill events.

    One ``window()`` call is one observation window: the trades are fed first,
    which is where they land in production (inside the window the next frame
    closes), then the frame that closes it. Both cadences are zeroed so every
    frame after the first runs a sub-comparison and a flush, which is the same
    harness the trade-input tests use.
    """

    def __init__(self, config: HeatmapConfig | None = None) -> None:
        self.bus = EventBus()
        self.seen: list[LiquidityRefillEvent] = []

        async def _collect(event: LiquidityRefillEvent) -> None:
            self.seen.append(event)

        self.bus.subscribe(LiquidityRefillEvent, _collect)
        self.dyn = LiquidityMarker(config or _config(), self.bus)
        self.dyn._sub_comparison_seconds = 0.0
        self.dyn._comparison_window_seconds = 0.0

    def prime(self, bids: dict[float, int], asks: dict[float, int], mid: float) -> None:
        """The first frame initialises the window snapshot and flushes nothing."""
        self.dyn.on_frame(
            bids, asks, mid, datetime.now(timezone.utc), [], _INSTRUMENT
        )

    async def window(
        self,
        bids: dict[float, int],
        asks: dict[float, int],
        mid: float,
        trades: tuple[tuple[float, int], ...] = (),
        key_levels: list[dict] | None = None,
    ) -> list[LiquidityRefillEvent]:
        before = len(self.seen)
        for price, volume in trades:
            self.dyn.on_trade(_trade(price, volume))
        self.dyn.on_frame(
            bids,
            asks,
            mid,
            datetime.now(timezone.utc),
            key_levels or [],
            _INSTRUMENT,
        )
        await asyncio.sleep(0.05)
        return self.seen[before:]


def _at(events: list[LiquidityRefillEvent], price: float) -> LiquidityRefillEvent:
    match = [e for e in events if abs(e.price_level - price) < 0.05]
    assert len(match) == 1, f"expected exactly one refill event at {price}, got {len(match)}"
    return match[0]


# ── The candidate gate ───────────────────────────────────────────────────────


async def test_a_level_that_absorbs_and_stays_put_opens_an_episode():
    """The core case, and it is also the one an accumulator-driven sensor misses.

    The displayed size is identical in both frames, so no sub-comparison ever
    sees a delta, so ``_accumulators`` is EMPTY at the moment of the flush. The
    assertion on that is not decoration: it is the whole reason the sensor reads
    the tape rather than the book deltas, and without it a later refactor onto
    the accumulators would leave every other test in this file green.
    """
    tape = _Tape()
    tape.prime({_BID: 100}, {_ASK: 100}, _MID)

    for price, volume in ((_BID, 200), (_BID, 200)):
        tape.dyn.on_trade(_trade(price, volume))
    assert tape.dyn._accumulators == {}, (
        "a size that never changed produced an accumulator, so this test no "
        "longer exercises the cadence-blind case it exists for"
    )

    tape.dyn.on_frame(
        {_BID: 100}, {_ASK: 100}, _MID, datetime.now(timezone.utc), [], _INSTRUMENT
    )
    await asyncio.sleep(0.05)

    assert tape.seen, "no refill episode opened at a level that absorbed 4x its size"
    event = _at(tape.seen, _BID)
    assert event.phase == "OPEN"
    assert event.side == "BUY"
    assert event.consumed_window == 400
    assert event.display_size == 100
    assert event.replenishment_ratio == 4.0
    assert event.refill_windows == 1
    assert event.book_oscillation is False, (
        "the book never oscillated here, and reporting that it did would make "
        "the flag meaningless"
    )
    assert event.end_reason == ""


async def test_light_volume_at_a_level_opens_nothing():
    """The discrimination. A level that trades less than it shows is ordinary."""
    tape = _Tape()
    tape.prime({_BID: 100}, {_ASK: 100}, _MID)
    events = await tape.window({_BID: 100}, {_ASK: 100}, _MID, trades=((_BID, 40),))
    assert events == []


async def test_a_tiny_level_eaten_by_a_tiny_print_opens_nothing():
    """The ratio is scale-free, so on its own it fires on two lots into one.

    A level showing 2 that takes 4 contracts has a replenishment ratio of 2.0
    and ends flat, so it clears every other gate in `_qualifies`. Only the
    absolute floor stops it. Without that floor the log fills with two-lot
    episodes, and the distributions this sensor exists to collect are measured
    off a population that is mostly noise.
    """
    tape = _Tape()
    tape.prime({_BID: 2}, {_ASK: 100}, _MID)
    events = await tape.window(
        {_BID: 2}, {_ASK: 100}, _MID, trades=((_BID, 2), (_BID, 2))
    )
    assert events == []


async def test_a_far_level_opens_nothing():
    """Doctrine 6: far depth is noisy and frequently spoofed. Same near cut F16 uses."""
    tape = _Tape()
    tape.prime({_FAR_BID: 100}, {_ASK: 100}, _MID)
    events = await tape.window(
        {_FAR_BID: 100}, {_ASK: 100}, _MID, trades=((_FAR_BID, 400),)
    )
    assert events == []


async def test_an_untraded_level_opens_nothing():
    """A level nobody hits is not absorbing, however large it is."""
    tape = _Tape()
    tape.prime({_BID: 400}, {_ASK: 100}, _MID)
    events = await tape.window({_BID: 400}, {_ASK: 100}, _MID)
    assert events == []


async def test_a_level_that_is_eaten_and_not_replaced_opens_nothing():
    """The arm that makes REFILL mean refill rather than volume.

    Heavy prints into a level that then collapses is an ordinary break, and it
    is what the marker path already reports. Without this arm the sensor would
    fire on every consumed level and the word would mean nothing.
    """
    tape = _Tape()
    tape.prime({_BID: 400}, {_ASK: 100}, _MID)
    events = await tape.window({_BID: 5}, {_ASK: 100}, _MID, trades=((_BID, 400),))
    assert events == []


async def test_a_level_that_rests_nothing_opens_nothing():
    """A price the book never showed is not a refilling level, however much traded.

    A traded price can be absent from the snapshot for ordinary reasons: the
    distance clip, the depth limit, or a level consumed and never replaced. The
    ratio is against displayed size, and the divisor carries a floor of 1 so it
    cannot divide by zero, so without an explicit gate every such print clears a
    ratio of 1.0 and the level qualifies on the flat-net test as well, since
    nothing to nothing is flat.
    """
    tape = _Tape()
    tape.prime({}, {_ASK: 100}, _MID)
    events = await tape.window({}, {_ASK: 100}, _MID, trades=((_BID, 400),))
    assert events == []


async def test_the_key_level_flag_rides_along():
    tape = _Tape()
    tape.prime({_BID: 100}, {_ASK: 100}, _MID)
    events = await tape.window(
        {_BID: 100},
        {_ASK: 100},
        _MID,
        trades=((_BID, 400),),
        key_levels=[{"bucket_start": _BID - 0.5, "bucket_end": _BID + 0.5}],
    )
    assert events, "nothing emitted, so the key-level flag is untested"
    assert _at(events, _BID).at_key_level is True


# ── Extension ────────────────────────────────────────────────────────────────


async def test_a_second_qualifying_window_extends_rather_than_reopens():
    """Persistence is the signal. Two windows of the same defence is one episode."""
    tape = _Tape()
    tape.prime({_BID: 100}, {_ASK: 100}, _MID)
    first = await tape.window({_BID: 100}, {_ASK: 100}, _MID, trades=((_BID, 400),))
    assert first and _at(first, _BID).phase == "OPEN"

    second = await tape.window({_BID: 100}, {_ASK: 100}, _MID, trades=((_BID, 300),))
    assert second, "the second qualifying window emitted nothing"
    event = _at(second, _BID)
    assert event.phase == "EXTEND"
    assert event.refill_windows == 2
    assert event.consumed_total == 700
    assert event.consumed_window == 300
    assert event.max_replenishment_ratio == 4.0


# ── The four endings ─────────────────────────────────────────────────────────


async def test_the_episode_ends_consumed_through_when_price_crosses_the_level():
    """The defender was overwhelmed. The strongest break confirmation available,
    because the defence that just failed was measured rather than assumed."""
    tape = _Tape()
    tape.prime({_BID: 100}, {_ASK: 100}, _MID)
    assert await tape.window({_BID: 100}, {_ASK: 100}, _MID, trades=((_BID, 400),))

    ending = await tape.window(
        {_BID: 5}, {_ASK: 100}, _MID - 2.0, trades=((_BID, 120),)
    )
    assert ending, "the episode never ended"
    event = _at(ending, _BID)
    assert event.phase == "END"
    assert event.end_reason == "CONSUMED_THROUGH"
    assert event.refill_windows == 1


async def test_the_episode_ends_pulled_when_the_size_leaves_untouched():
    """The defender stopped voluntarily: loaded in full, or gave up. Which one is
    resolved by what price does next, downstream, not guessed here."""
    tape = _Tape()
    tape.prime({_BID: 100}, {_ASK: 100}, _MID)
    assert await tape.window({_BID: 100}, {_ASK: 100}, _MID, trades=((_BID, 400),))

    ending = await tape.window({_BID: 5}, {_ASK: 100}, _MID)
    assert ending, "the episode never ended"
    event = _at(ending, _BID)
    assert event.phase == "END"
    assert event.end_reason == "PULLED"


async def test_the_episode_ends_price_left_when_the_defence_works():
    """The loading-to-move transition the family exists to catch."""
    tape = _Tape()
    tape.prime({_BID: 100}, {_ASK: 100}, _MID)
    assert await tape.window({_BID: 100}, {_ASK: 100}, _MID, trades=((_BID, 400),))

    # Mid runs up past near_max_ticks (100 ticks at 0.10 = $10) from the level.
    ending = await tape.window({_BID: 100}, {_ASK: 100}, _MID + 20.0)
    assert ending, "the episode never ended"
    event = _at(ending, _BID)
    assert event.phase == "END"
    assert event.end_reason == "PRICE_LEFT"


async def test_the_episode_ends_faded_when_nothing_decisive_happens():
    """The boring ending, logged like the rest. One quiet window is tolerated so
    a decisive resolution has a window to arrive in; the second closes it."""
    tape = _Tape()
    tape.prime({_BID: 100}, {_ASK: 100}, _MID)
    assert await tape.window({_BID: 100}, {_ASK: 100}, _MID, trades=((_BID, 400),))

    quiet = await tape.window({_BID: 100}, {_ASK: 100}, _MID)
    assert quiet == [], "the gap tolerance did not absorb the first quiet window"

    ending = await tape.window({_BID: 100}, {_ASK: 100}, _MID)
    assert ending, "the episode never ended"
    event = _at(ending, _BID)
    assert event.phase == "END"
    assert event.end_reason == "FADED"


# ── Identity ─────────────────────────────────────────────────────────────────


async def test_the_side_is_fixed_at_open_and_survives_the_mid_crossing_it():
    """A passive BUYER stays a passive buyer when price trades down through them.

    Re-deriving the side from the live mid every window would flip the episode
    to SELL exactly when the defence is being tested, which inverts the armed
    direction at the worst possible moment.
    """
    tape = _Tape()
    tape.prime({_BID: 100}, {_ASK: 100}, _MID)
    opened = await tape.window({_BID: 100}, {_ASK: 100}, _MID, trades=((_BID, 400),))
    assert opened and _at(opened, _BID).side == "BUY"

    # The mid drops below the level: it is now on the ask side of the book.
    later = await tape.window(
        {_BID: 100}, {_ASK: 100}, _BID - 0.5, trades=((_BID, 400),)
    )
    assert later, "the second window emitted nothing, so the side check is vacuous"
    assert _at(later, _BID).side == "BUY"


# ── The clip statistic ───────────────────────────────────────────────────────


async def test_uniform_clip_sizes_are_reported():
    """An iceberg's display quantity is constant, so its prints cluster at one
    size. This is the trade-side corroboration of the book-side read."""
    tape = _Tape()
    tape.prime({_BID: 100}, {_ASK: 100}, _MID)
    events = await tape.window(
        {_BID: 100}, {_ASK: 100}, _MID, trades=tuple((_BID, 50) for _ in range(8))
    )
    assert events, "nothing emitted, so the clip statistic is untested"
    event = _at(events, _BID)
    assert event.modal_clip_share == 1.0
    assert event.mode_size == 50
    assert event.distinct_sizes == 1


async def test_mixed_clip_sizes_report_a_lower_share():
    """The discrimination arm: a statistic that reads 1.0 everywhere is worthless."""
    tape = _Tape()
    tape.prime({_BID: 100}, {_ASK: 100}, _MID)
    sizes = (50, 50, 37, 91, 22, 64, 43, 43)
    events = await tape.window(
        {_BID: 100}, {_ASK: 100}, _MID, trades=tuple((_BID, s) for s in sizes)
    )
    assert events, "nothing emitted, so the clip statistic is untested"
    event = _at(events, _BID)
    assert event.modal_clip_share < 0.5
    assert event.distinct_sizes == 6


async def test_prints_before_the_episode_do_not_enter_its_clip_profile():
    """Housekeeping that is really a correctness rule.

    Clips are keyed by price and a price is reused all session. `_settle` drops
    them when an episode ends, but the commoner case is a price that printed and
    never qualified at all, and those samples belong to nobody. If they survive,
    the next episode at that price opens reporting a profile mixed with
    unrelated prints, and the clip statistic silently stops describing the
    episode it is attached to. The first window here is deliberately below both
    the ratio and the absolute floor, so it opens nothing and leaves only its
    samples behind.
    """
    tape = _Tape()
    tape.prime({_BID: 100}, {_ASK: 100}, _MID)
    quiet = await tape.window(
        {_BID: 100}, {_ASK: 100}, _MID, trades=tuple((_BID, 10) for _ in range(2))
    )
    assert quiet == [], "the first window qualified, so nothing is being carried over"

    events = await tape.window(
        {_BID: 100}, {_ASK: 100}, _MID, trades=tuple((_BID, 200) for _ in range(2))
    )
    assert events, "nothing emitted, so the carry-over is untested"
    event = _at(events, _BID)
    assert event.distinct_sizes == 1
    assert event.mode_size == 200
    assert event.modal_clip_share == 1.0


# ── The book-oscillation flag ────────────────────────────────────────────────


async def test_book_oscillation_is_reported_when_the_size_dips_and_recovers():
    """Reported as confidence, never as a gate.

    A refill slower than the sub-comparison cadence DOES leave alternating
    deltas, and that is worth carrying. It is not required, because the core
    test above fires with no accumulator at all. This window holds several
    sub-comparisons, so the dip and the recovery are both sampled; the flush is
    forced by winding the window clock back rather than by sleeping, so the test
    is deterministic.
    """
    config = _config()
    tape = _Tape(config)
    tape.dyn._sub_comparison_seconds = 0.0
    tape.dyn._comparison_window_seconds = 5.0

    ts = datetime.now(timezone.utc)
    tape.prime({_BID: 100}, {_ASK: 100}, _MID)
    tape.dyn.on_frame({_BID: 20}, {_ASK: 100}, _MID, ts, [], _INSTRUMENT)
    tape.dyn.on_frame({_BID: 100}, {_ASK: 100}, _MID, ts, [], _INSTRUMENT)
    for _ in range(8):
        tape.dyn.on_trade(_trade(_BID, 50))

    tape.dyn._window_start_mono = time.monotonic() - 10.0
    tape.dyn.on_frame({_BID: 100}, {_ASK: 100}, _MID, ts, [], _INSTRUMENT)
    await asyncio.sleep(0.05)

    assert tape.seen, "no episode opened, so the oscillation flag is untested"
    event = _at(tape.seen, _BID)
    assert event.book_oscillation is True
    assert event.stacking_count >= 1
    assert event.pulling_count >= 1


async def test_stacking_without_pulling_is_not_oscillation():
    """Oscillation means the level went down AND came back, not that it grew.

    A level being added to is ordinary book behaviour and happens constantly.
    Only the round trip carries the refill signature, which is why the flag is
    an AND. The core test above has both counts at zero, so it holds against a
    flag that reads either count alone; this arm is what separates them.
    """
    config = _config()
    tape = _Tape(config)
    tape.dyn._sub_comparison_seconds = 0.0
    tape.dyn._comparison_window_seconds = 5.0

    ts = datetime.now(timezone.utc)
    tape.prime({_BID: 100}, {_ASK: 100}, _MID)
    # One-way growth, and small enough that the window still ends net flat.
    tape.dyn.on_frame({_BID: 120}, {_ASK: 100}, _MID, ts, [], _INSTRUMENT)
    for _ in range(8):
        tape.dyn.on_trade(_trade(_BID, 50))

    tape.dyn._window_start_mono = time.monotonic() - 10.0
    tape.dyn.on_frame({_BID: 120}, {_ASK: 100}, _MID, ts, [], _INSTRUMENT)
    await asyncio.sleep(0.05)

    assert tape.seen, "no episode opened, so the oscillation flag is untested"
    event = _at(tape.seen, _BID)
    assert event.stacking_count >= 1, (
        "nothing stacked, so this test no longer exercises the one-sided case"
    )
    assert event.pulling_count == 0
    assert event.book_oscillation is False


# ── Robustness ───────────────────────────────────────────────────────────────


async def test_malformed_input_never_reaches_the_feed_loop():
    """This runs inside the feed loop. A sensor must never be able to take it down.

    Same contract as ``LiquidityMarker.on_trade`` and ``level_reaction.on_trade``,
    its siblings on the same tape.
    """
    tape = _Tape()
    tape.prime({_BID: 100}, {_ASK: 100}, _MID)

    # Through the production path, which is where these shapes actually arrive.
    tape.dyn.on_trade(_trade(_BID, 0))
    tape.dyn.on_trade(_trade(float("nan"), 10))
    await tape.window({}, {}, _MID)
    await tape.window({_BID: -5}, {_ASK: 100}, _MID, trades=((_BID, 400),))
    await tape.window({_BID: 100}, {_ASK: 100}, 0.0, trades=((_BID, 400),))

    # And straight into the sensor's own entry points, for the shapes the
    # sampler's own guard absorbs before they ever get this far. A non-finite
    # mid is one of them: `_tick_key` raises on it inside `on_trade`, and
    # `HeatmapCalculator` builds the mid as `(bid + ask) / 2`, so nothing on
    # this tape can deliver one. The guard is still the sensor's to hold,
    # because it is what keeps the call site's contract local to this file.
    tape.dyn._refill.on_trade(float("nan"), 10)
    tape.dyn._refill.on_trade(_BID, -3)
    tape.dyn._refill.observe_window(
        instrument=_INSTRUMENT,
        timestamp=datetime.now(timezone.utc),
        mid_price=float("nan"),
        size_start={_BID: 100},
        size_now={_BID: 100},
        traded_volume={_BID: 400},
        oscillation={},
        key_levels=[],
        window_seconds=1.0,
    )

    # And the chain still works afterwards, which is what proves the guard
    # swallowed the bad input rather than the whole sensor.
    tape.prime({_BID: 100}, {_ASK: 100}, _MID)
    events = await tape.window({_BID: 100}, {_ASK: 100}, _MID, trades=((_BID, 400),))
    assert events, "the sensor stopped working after malformed input"

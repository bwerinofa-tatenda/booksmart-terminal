"""The column sampler: one 1 Hz task per product, four tier accumulators.

Written to POC Phase 1.4's signature (A-D27), so ``ColumnSampler(order_book,
tick_size, row_count=1024, interval_ms=1000)`` and ``sample(now_ms) -> bytes``
and ``run(emit)`` all mean what the POC plan says they mean. Everything Part A
needs on top of that is keyword-only with a default, so the POC's own
construction call keeps working unchanged.

This module does not import BatchWriter and does not know the table exists
(A-D27). It hands finished frames to a caller-supplied ``emit``, which is what
lets A2 be pure and testable with no database, and leaves A4 as the only place
that binds ``emit`` to the writer.
"""

from __future__ import annotations

import asyncio
import logging
import math
import time
from collections import deque
from collections.abc import Callable

from booksmart.feeds.rithmic.order_book import SeedState

from .column import (
    FLAG_DIVERGED,
    FLAG_PARTIAL,
    FLAG_RESYNC,
    FLAG_SATURATED,
    FLAG_SUSPECT,
    FLAG_UNCONFIRMED,
    FLAG_UNSEEDED,
    MAX_U16,
    band_origin,
    encode_column,
)

logger = logging.getLogger(__name__)

# A-D3. Powers of four, because the ruled pixel budget is about 162 seconds per
# pixel at the 3-day zoom, so the coarsest tier is about 1.6 px wide and each 4x
# zoom step moves exactly one tier.
TIER_SECONDS: tuple[int, ...] = (1, 4, 16, 64, 256)

# A-D25. These flags are monotone, so they OR across a coarse bucket's sources.
# PARTIAL is recomputed from source_count and the seed bits have their own rule,
# because a blanket OR would let one unseeded source condemn a 256 s window.
_MONOTONE_FLAGS = FLAG_RESYNC | FLAG_SATURATED | FLAG_SUSPECT | FLAG_DIVERGED


class _TierState:
    """One tier's open bucket: its sizes, how many sources fed it, its flags."""

    __slots__ = (
        "bucket", "diverged_sources", "flags", "handed_up", "levels", "mid_tick",
        "seen_states", "sources",
    )

    def __init__(self) -> None:
        self.bucket: int | None = None
        self.levels: dict[tuple[int, int], int] = {}
        self.sources = 0
        self.diverged_sources = 0
        self.flags = 0
        self.mid_tick: int | None = None
        self.seen_states: list[SeedState] = []
        self.handed_up = False

    def reset(self, bucket: int) -> None:
        """A-D4: cleared in whole at its own bucket close, never pruned."""
        self.bucket = bucket
        self.levels = {}
        self.sources = 0
        self.diverged_sources = 0
        self.flags = 0
        self.mid_tick = None
        self.seen_states = []
        self.handed_up = False

    def add(self, keyed, mid_tick: int | None, flags: int, state: SeedState) -> None:
        """Take one sample."""
        levels = self.levels
        for key, size in keyed.items():
            levels[key] = levels.get(key, 0) + size
        self.sources += 1
        if flags & FLAG_DIVERGED:
            self.diverged_sources += 1
        self.flags |= flags & _MONOTONE_FLAGS
        self.seen_states.append(state)
        if mid_tick is not None:
            # A-D25: the LAST contributing source's mid, not a mean. A
            # mean of mids is a price that never traded.
            self.mid_tick = mid_tick

    def hand_up(self) -> _TierState:
        """This bucket's totals for the tiers above, marked as given (D638).

        A copy of the references, because ``reset`` rebinds them on this state
        before the tiers above have read them.
        """
        self.handed_up = True
        totals = _TierState()
        totals.bucket = self.bucket
        totals.levels = self.levels
        totals.sources = self.sources
        totals.diverged_sources = self.diverged_sources
        totals.flags = self.flags
        totals.mid_tick = self.mid_tick
        totals.seen_states = self.seen_states
        return totals

    def absorb(self, totals: _TierState) -> None:
        """Take a lower bucket's totals: every field ``add`` keeps, in one step."""
        levels = self.levels
        for key, total in totals.levels.items():
            levels[key] = levels.get(key, 0) + total
        self.sources += totals.sources
        self.diverged_sources += totals.diverged_sources
        self.flags |= totals.flags
        self.seen_states.extend(totals.seen_states)
        if totals.mid_tick is not None:
            self.mid_tick = totals.mid_tick


class ColumnSampler:
    """Samples one OrderBook on a clock and rolls it up into five tiers."""

    def __init__(
        self,
        order_book,
        tick_size: float,
        row_count: int = 1024,
        interval_ms: int = 1000,
        *,
        price_per_row: int = 1,
        monotonic: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], object] = asyncio.sleep,
        epoch_ms: Callable[[], int] | None = None,
        extra_flags: Callable[[], int] | None = None,
        on_missed_observation: Callable[[], None] | None = None,
        scale_window_seconds: int = 60,
        scale_recompute_seconds: int = 10,
        mid_carry_seconds: int = 64,
        tiers: tuple[int, ...] = TIER_SECONDS,
    ) -> None:
        # Council minors N1 and N2 as ONE guard. Dividing 1000 EXACTLY is the
        # constraint, not positivity: _pack_tier's divisor is the true sample
        # count only when the division is exact. Placement and wording: D356.
        if interval_ms <= 0 or 1000 % interval_ms != 0:
            raise ValueError(
                f"HEATMAP_SAMPLE_INTERVAL_MS must divide 1000 exactly, got {interval_ms}. "
                "Valid: 1, 2, 4, 5, 8, 10, 20, 25, 40, 50, 100, 125, 200, 250, 500, 1000."
            )
        # A tier-0 bucket is handed whole to ONE bucket of each tier above it.
        if any(period % tiers[0] for period in tiers):
            raise ValueError(
                f"every tier period must be a multiple of the first, got {tiers}"
            )
        self._book = order_book
        self._tick_size = tick_size
        self._row_count = row_count
        self._price_per_row = price_per_row
        self._interval_ms = interval_ms
        self._monotonic = monotonic
        self._sleep = sleep
        self._epoch_ms = epoch_ms or (lambda: int(time.time() * 1000))
        self._extra_flags = extra_flags
        self._on_missed_observation = on_missed_observation
        self._tiers = tiers
        # How many samples a one-second tier expects. A-D5's divisor is what a
        # bucket SHOULD have, which equalled the tier period only while the
        # sample grid and the second grid were one thing. At 1000 ms this is 1.
        self._samples_per_second = max(1, 1000 // interval_ms)

        # A-D11: SECONDS, not columns, and tier-independent. One observation per
        # second at any cadence, so a 60 s window is at most 60 entries whatever
        # the interval. Council blocker B1; enforced in _recompute_scale_ref.
        self.scale_window_seconds = scale_window_seconds
        self._scale_recompute_seconds = scale_recompute_seconds
        self._scale_samples: deque[tuple[int, list[int]]] = deque()
        self._scale_bucket: int | None = None
        self._scale_ref = 1
        self.scale_ref_recomputes = 0

        # A-D10's fifth link: the previous column's mid, if under 64 s old.
        self._mid_carry_ms = mid_carry_seconds * 1000
        self._last_mid_tick: int | None = None
        self._last_mid_ms: int | None = None

        self._states = [_TierState() for _ in tiers]

        # Re-review opus F6. Public and cumulative, the way BboDivergenceMonitor
        # exposes firings: N4's counter was a local that reset on recovery, so a
        # sampler failing once a minute all day reported zero forever.
        self.failed_slots = 0

        # Public and cumulative for the same reason failed_slots is: a host that
        # suspends nightly re-anchors nightly, and that is worth being able to
        # read from outside without parsing logs.
        self.resyncs = 0

    # How often N4's containment breaks its own silence while a failure
    # persists. 1,200 slots is one traceback a minute at 50 ms and one every
    # twenty minutes at 1 Hz, which is N4's trade made repeatedly, not once.
    _RELOG_EVERY_SLOTS = 1200

    # How far the wall clock may drift from the grid before run() re-anchors.
    # Two seconds rather than a period count: at 50 ms two periods is 100 ms,
    # which jitter clears, so a period threshold re-anchors constantly (D419).
    _RESYNC_DRIFT_MS = 2000

    # -- introspection the tests and A4 use -------------------------------

    def accumulator(self, tier: int) -> dict[tuple[int, int], int]:
        """One upper tier's open bucket, without what tier 0 still holds for it."""
        return self._states[tier].levels

    def sample(self, now_ms: int, *, emit: Callable[[bytes, int, int], None] | None = None) -> bytes:
        """Take one column, feed every tier, emit whatever closed.

        Returns the LIVE frame, stamped on the sample grid. That frame is what
        goes on the wire; the stored tier-0 row is a roll-up of every sample in
        its second and is emitted by ``_accumulate`` like any other tier. At
        1000 ms the two coincide, which is why they used to be one object.
        ``emit`` is Part A's addition and is optional for exactly that reason:
        without it this is the POC's ``sample(now_ms) -> bytes`` unchanged.
        """
        levels = self._book.get_resting_levels()
        state = self._book.seed_state()
        mid_tick = self._resolve_mid(levels, now_ms)

        flags = self._extra_flags() if self._extra_flags is not None else 0
        # A-D19: three states, one persistence rule each. UNSEEDED keeps its
        # levels; POC D10's row_count = 0 is a render rule, not a storage rule.
        if state is SeedState.UNSEEDED:
            flags |= FLAG_UNSEEDED
        elif state is SeedState.UNCONFIRMED:
            flags |= FLAG_UNCONFIRMED

        keyed = self._to_ticks(levels)
        self._recompute_scale_ref(now_ms, keyed, mid_tick)

        frame = encode_column(
            epoch_ms=self._live_stamp_ms(now_ms),
            mid_tick=mid_tick,
            levels=[(side, tick, size) for (side, tick), size in keyed.items()],
            scale_ref=self._scale_ref,
            tier=0,
            source_count=1,
            flags=flags,
            row_count=self._row_count,
            price_per_row=self._price_per_row,
        )

        # Council major M5. With no store consumer this whole ladder is work
        # whose output is discarded, measured at 36.6% of the sampler's CPU, and
        # emit cannot change under a running sampler: main.py binds it once.
        if emit is not None:
            self._accumulate(now_ms, keyed, mid_tick, flags, state, emit)
        return frame

    async def run(
        self,
        emit: Callable[[bytes, int, int], None] | None = None,
        *,
        live: Callable[[bytes], None] | None = None,
        live_wanted: Callable[[], bool] | None = None,
    ) -> None:
        """Sample on POC D22's absolute-target clock. Never ``sleep(period)``.

        A-D23's three branches all matter: on time or early sleeps, more than
        one whole period late re-anchors and emits NOTHING so missed buckets
        are absent rather than back-dated, and anything between samples now.

        Args:
            emit: takes the stored tier roll-up.
            live: takes the frame on the sample grid. Neither implies the
                other: D345 puts the store and the wire behind separate
                settings.
            live_wanted: gates the WIRE arm alone. Council blocker B2 moved
                D23's cost gate here from ``broadcast_heat_column``, which
                skipped only the fan-out while the book walk happened anyway.
        """
        period = self._interval_ms / 1000.0
        now_mono = self._monotonic()
        now_ms = self._epoch_ms()
        # Anchor the grid to the next whole period boundary in epoch time, so
        # A-D3's alignment is a property of the clock rather than of when the
        # process happened to start.
        first_ms = ((now_ms // self._interval_ms) + 1) * self._interval_ms
        t0 = now_mono + (first_ms - now_ms) / 1000.0

        k = 0
        # The STREAK: drives the log-once behaviour and clears on recovery,
        # where self.failed_slots is cumulative. The two answer different
        # questions - is it broken now, and what has it lost this session.
        consecutive = 0
        try:
            while True:
                delay = t0 + k * period - self._monotonic()
                if delay > 0:
                    await self._sleep(delay)
                elif delay < -period:
                    k = math.floor((self._monotonic() - t0) / period)
                    self._missed_observation()
                    continue
                # The slot is taken and the grid advanced BEFORE the gate below,
                # so a skipped slot cannot also skip the increment. Under the
                # gate's continue the loop spins on an elapsed target forever.
                slot_ms = first_ms + k * self._interval_ms
                k += 1
                # The grid is anchored to the wall clock once and then advanced
                # by monotonic sleeps, which do not tick across a host suspend,
                # so it comes back one nap behind. A mis-stamp, not a gap. D419.
                epoch_now = self._epoch_ms()
                drift_ms = epoch_now - slot_ms
                if abs(drift_ms) >= self._RESYNC_DRIFT_MS:
                    self.resyncs += 1
                    logger.warning(
                        "heatmap sampler re-anchoring, the grid was %.1fs from "
                        "the wall clock (%d resync(s) this session)",
                        drift_ms / 1000.0,
                        self.resyncs,
                    )
                    first_ms = ((epoch_now // self._interval_ms) + 1) * self._interval_ms
                    t0 = self._monotonic() + (first_ms - epoch_now) / 1000.0
                    k = 0
                    self._missed_observation()
                    continue
                # N4. One bad slot must not end the stream: nothing restarts
                # this task, so an escaping exception takes the columns down for
                # the life of the process. Council gate N7 was exactly that.
                try:
                    # Two things here look removable and are not. The discarded
                    # _extra_flags() call is F1's fix (the monitor is stateful), and
                    # it sits inside the try per N4. tasks/heatmap-phase-2-2026-08-21.md.
                    if emit is None and live_wanted is not None and not live_wanted():
                        if self._extra_flags is not None:
                            self._extra_flags()
                        continue
                    frame = self.sample(slot_ms, emit=emit)
                    if live is not None:
                        live(frame)
                except Exception:
                    # Re-review opus F6. Counted rather than logged per slot,
                    # because at 50 ms a persistent failure is twenty tracebacks
                    # a second and buries the evidence for what is producing it.
                    self.failed_slots += 1
                    consecutive += 1
                    if consecutive == 1 or consecutive % self._RELOG_EVERY_SLOTS == 0:
                        logger.exception(
                            "heatmap sampler slot failed, staying on the clock "
                            "(%d consecutive, %d total)",
                            consecutive,
                            self.failed_slots,
                        )
                    self._missed_observation()
                    continue
                if consecutive:
                    logger.warning("heatmap sampler recovered after %d failed slots", consecutive)
                    consecutive = 0
        finally:
            # A-D32's shutdown report, restored where it can still fire: after
            # N4 the task carries no exception, so _stop_sampler's branch is
            # unreachable for the very failure mode it was written for (F6).
            if self.failed_slots:
                logger.warning(
                    "heatmap sampler stopping after %d failed slots, %d consecutive",
                    self.failed_slots,
                    consecutive,
                )

    # -- internals -------------------------------------------------------

    def _missed_observation(self) -> None:
        """Tell the divergence monitor a slot was skipped. D532 stage 1."""
        if self._on_missed_observation is not None:
            self._on_missed_observation()

    def _to_ticks(self, levels) -> dict[tuple[int, int], int]:
        """(price, side, size, age) to {(side_bit, abs_tick): size}."""
        keyed: dict[tuple[int, int], int] = {}
        for price, side, size, *_ in levels:
            side_bit = 0 if side == "BUY" else 1
            tick = round(price / self._tick_size)
            keyed[(side_bit, tick)] = keyed.get((side_bit, tick), 0) + size
        return keyed

    def _resolve_mid(self, levels, now_ms: int) -> int | None:
        """A-D10's chain. The first four links are the in-repo precedent."""
        bbo = self._book.get_bbo() if hasattr(self._book, "get_bbo") else None

        if bbo is not None and bbo.bid > 0 and bbo.ask > 0:
            mid = (bbo.bid + bbo.ask) / 2.0
        else:
            bids = [price for price, side, *_ in levels if side == "BUY"]
            asks = [price for price, side, *_ in levels if side == "SELL"]
            if bids and asks:
                mid = (max(bids) + min(asks)) / 2.0
            elif bids:
                mid = max(bids)
            elif asks:
                mid = min(asks)
            else:
                mid = None

        if mid is not None:
            tick = round(mid / self._tick_size)
            self._last_mid_tick = tick
            self._last_mid_ms = now_ms
            return tick

        # Link 5: the carried mid, anchored to the last REAL mid rather than to
        # the last frame, so carrying does not extend its own life.
        if (
            self._last_mid_tick is not None
            and self._last_mid_ms is not None
            and now_ms - self._last_mid_ms < self._mid_carry_ms
        ):
            return self._last_mid_tick
        return None  # link 6: the header-only frame, defined by A-D10

    def _recompute_scale_ref(self, now_ms: int, keyed, mid_tick: int | None) -> None:
        """A-D11. p99 of non-zero in-band sizes over the last 60 s, every 10 s."""
        epoch_s = now_ms // 1000
        # A-D11 bounds this window by SECONDS, so one observation per second
        # and not one per sample. At 50 ms the per-call append made the window
        # 1,200 entries instead of 60 and sorted twenty times the pool. B1.
        if not self._scale_samples or self._scale_samples[-1][0] != epoch_s:
            sizes = [size for size in keyed.values() if size > 0]
            if mid_tick is not None:
                # DQ3's own origin, so the window is exactly the band the frame
                # carries. Only the BOUNDS widen: the pool stays one entry per
                # tick, which is what DQ2's MAX rests on.
                base = band_origin(mid_tick, self._row_count, self._price_per_row)
                span = self._row_count * self._price_per_row
                sizes = [
                    size
                    for (_, tick), size in keyed.items()
                    if size > 0 and base <= tick < base + span
                ]
            self._scale_samples.append((epoch_s, sizes))
            cutoff = epoch_s - self.scale_window_seconds
            while self._scale_samples and self._scale_samples[0][0] <= cutoff:
                self._scale_samples.popleft()

        bucket = epoch_s // self._scale_recompute_seconds
        if bucket == self._scale_bucket:
            return
        self._scale_bucket = bucket
        self.scale_ref_recomputes += 1
        pool = sorted(size for _, window in self._scale_samples for size in window)
        if pool:
            index = min(len(pool) - 1, int(math.ceil(0.99 * len(pool))) - 1)
            self._scale_ref = min(max(pool[max(index, 0)], 1), MAX_U16)
        else:
            self._scale_ref = 1

    def _live_stamp_ms(self, now_ms: int) -> int:
        """A-D3 plus A-D26 on the SAMPLE grid: floor, then report the CLOSE.

        This used to floor to whole seconds, because the sample grid was the
        second grid. It is the same arithmetic at 1000 ms and the whole of the
        defect at 50 ms, where twenty consecutive samples floored to one stamp.
        """
        return ((now_ms // self._interval_ms) + 1) * self._interval_ms

    def _accumulate(self, now_ms, keyed, mid_tick, flags, state, emit) -> None:
        """Feed tier 0 this sample, and the tiers above it once per tier-0 bucket.

        Adding every sample to every tier was five passes over the book twenty
        times a second, a quarter of NQ's loop thread (D638).
        """
        epoch_s = now_ms // 1000
        first_failure: Exception | None = None
        base_period = self._tiers[0]
        base = self._states[0]
        moved_past: _TierState | None = None
        completed: _TierState | None = None
        # True while the tiers above must take this sample themselves, because
        # tier 0 dropped it or holds it in a bucket already handed up.
        direct = True
        # Re-review codex MAJOR 1. The tiers share one pass, not one fate. The
        # whole tier body is in the try, not the emit alone, so a failing tier
        # keeps its pending row and the rollover retries it.
        try:
            bucket = epoch_s // base_period
            if base.bucket != bucket:
                # A bucket moved past still emits at ITS OWN ts, short:
                # A-D5's source_count and PARTIAL exist so one that lost its
                # closing second is reported. A-D3 is the sources == 0 arm.
                if base.sources > 0:
                    # Handed up BEFORE the emit, so a store failure on tier 0
                    # can't keep the bucket from the tiers above.
                    if not base.handed_up:
                        moved_past = base.hand_up()
                    emit(
                        self._pack_tier(base, 0, base_period),
                        (base.bucket + 1) * base_period * 1000,
                        0,
                    )
                base.reset(bucket)

            direct = base.handed_up
            base.add(keyed, mid_tick, flags, state)

            if self._closes(now_ms, base_period):
                if not base.handed_up:
                    completed = base.hand_up()
                emit(
                    self._pack_tier(base, 0, base_period),
                    (bucket + 1) * base_period * 1000,
                    0,
                )
                base.reset(bucket + 1)
        except Exception as exc:
            first_failure = exc

        for tier in range(1, len(self._tiers)):
            try:
                period = self._tiers[tier]
                tier_state = self._states[tier]
                if moved_past is not None:
                    self._roll(
                        tier_state, tier, period,
                        moved_past.bucket * base_period // period, emit,
                    )
                    tier_state.absorb(moved_past)
                bucket = epoch_s // period
                self._roll(tier_state, tier, period, bucket, emit)
                if direct:
                    tier_state.add(keyed, mid_tick, flags, state)
                if completed is not None:
                    tier_state.absorb(completed)
                if self._closes(now_ms, period):
                    emit(
                        self._pack_tier(tier_state, tier, period),
                        (bucket + 1) * period * 1000,
                        tier,
                    )
                    tier_state.reset(bucket + 1)
            except Exception as exc:  # noqa: PERF203
                if first_failure is None:
                    first_failure = exc

        if first_failure is not None:
            # Re-raised, so run()'s N4 containment still logs and counts the
            # slot. Swallowing here would buy tier isolation at the price of an
            # invisible failure, which is the half of MAJOR 1 that did damage.
            raise first_failure

    def _closes(self, now_ms: int, period: int) -> bool:
        """Whether this is the last SAMPLE of its bucket, not its last second.

        The old (epoch_s + 1) % period == 0 asked once per second and so fired
        on all twenty samples of a 50 ms second.
        """
        return (now_ms % (period * 1000)) + self._interval_ms >= period * 1000

    def _roll(self, tier_state: _TierState, tier: int, period: int, bucket: int, emit) -> None:
        """Move a tier above 0 to ``bucket``, emitting the one it leaves, short."""
        if tier_state.bucket != bucket:
            if tier_state.sources > 0:
                emit(
                    self._pack_tier(tier_state, tier, period),
                    (tier_state.bucket + 1) * period * 1000,
                    tier,
                )
            tier_state.reset(bucket)

    def _pack_tier(self, tier_state: _TierState, tier: int, period: int) -> bytes:
        """A-D4's divisor and A-D25's header, in one place."""
        flags = tier_state.flags
        # A-D5: the divisor is what the bucket EXPECTS, always. Dividing by the
        # source count would rescale a one-second outage into invisibility, and
        # at 50 ms a tier-0 bucket expects twenty, not the tier period's one.
        expected = period * self._samples_per_second
        rolled = {key: total // expected for key, total in tier_state.levels.items()}

        if tier_state.sources < expected:
            flags |= FLAG_PARTIAL  # recomputed here, never inherited

        # The share of OBSERVED sources that diverged, not of expected ones, so
        # a short bucket is not diluted by slots it never had. The floor of 1
        # keeps any divergence distinguishable from none, which is also what
        # makes an unset byte an exact legacy discriminator. D538.
        # budget: four lines, and the last sentence is the Q2 argument.
        diverged_fraction = (
            max(1, round(255 * tier_state.diverged_sources / tier_state.sources))
            if tier_state.diverged_sources
            else 0
        )

        # A-D25: bit1 only when EVERY source was unseeded, because one seeded
        # source in the window makes "never seeded" false. bit5 is the honest
        # middle state and it already exists.
        seen = tier_state.seen_states
        if seen and all(s is SeedState.UNSEEDED for s in seen):
            flags |= FLAG_UNSEEDED
        elif any(s in (SeedState.UNSEEDED, SeedState.UNCONFIRMED) for s in seen):
            flags |= FLAG_UNCONFIRMED

        return encode_column(
            epoch_ms=0,
            mid_tick=tier_state.mid_tick,
            levels=[(side, tick, size) for (side, tick), size in rolled.items()],
            scale_ref=self._scale_ref,
            tier=tier,
            diverged_fraction=diverged_fraction,
            source_count=min(tier_state.sources, MAX_U16),
            flags=flags,
            row_count=self._row_count,
            price_per_row=self._price_per_row,
        )

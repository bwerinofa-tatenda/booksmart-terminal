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
    encode_column,
)

logger = logging.getLogger(__name__)

# A-D3. Powers of four, because the ruled pixel budget is about 162 seconds per
# pixel at the 3-day zoom, so the coarsest tier is about 1.6 px wide and each 4x
# zoom step moves exactly one tier.
TIER_SECONDS: tuple[int, ...] = (1, 4, 16, 64, 256)

# A-D25. "Something went wrong in this window" is monotone, so these OR across
# the sources of a coarse bucket. PARTIAL is not here: it is recomputed from
# source_count and is never inherited. The seed bits are not here either; they
# have their own rule, because a blanket OR would make one unseeded source in a
# 256 second window claim the whole window was never seeded.
_MONOTONE_FLAGS = FLAG_RESYNC | FLAG_SATURATED | FLAG_SUSPECT | FLAG_DIVERGED


class _TierState:
    """One tier's open bucket: its sizes, how many sources fed it, its flags."""

    __slots__ = ("bucket", "flags", "levels", "mid_tick", "seen_states", "sources")

    def __init__(self) -> None:
        self.bucket: int | None = None
        self.levels: dict[tuple[int, int], int] = {}
        self.sources = 0
        self.flags = 0
        self.mid_tick: int | None = None
        self.seen_states: list[SeedState] = []

    def reset(self, bucket: int) -> None:
        """A-D4: cleared in whole at its own bucket close, never pruned."""
        self.bucket = bucket
        self.levels = {}
        self.sources = 0
        self.flags = 0
        self.mid_tick = None
        self.seen_states = []


class ColumnSampler:
    """Samples one OrderBook on a clock and rolls it up into five tiers."""

    def __init__(
        self,
        order_book,
        tick_size: float,
        row_count: int = 1024,
        interval_ms: int = 1000,
        *,
        monotonic: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], object] = asyncio.sleep,
        epoch_ms: Callable[[], int] | None = None,
        extra_flags: Callable[[], int] | None = None,
        scale_window_seconds: int = 60,
        scale_recompute_seconds: int = 10,
        mid_carry_seconds: int = 64,
        tiers: tuple[int, ...] = TIER_SECONDS,
    ) -> None:
        # Council minors N1 and N2, one guard because it is one typo. Dividing
        # a second EXACTLY is the constraint, not merely being positive:
        # _pack_tier's divisor is period * (1000 // interval_ms), which is the
        # true sample count only when that division is exact. At 300 ms every
        # stored size overstates by up to a third and FLAG_PARTIAL never sets;
        # at 1500 ms sizes understate and PARTIAL sets on every bucket. Zero
        # raises ZeroDivisionError right below, and a negative clamps to 1 and
        # corrupts silently.
        #
        # The message names the SETTING and not this parameter, because the
        # value arrives from .env.prod, which is the delayed-action live path
        # (D305): it sits inert for as long as the containers live and then
        # fires on the next recreate, in a different session from the one that
        # wrote it. Whoever reads this line is holding an env file.
        #
        # Here and not on the Settings field, which is where the council asked
        # for it. _start_column_sampler returns None when the heatmap is off
        # entirely, so a field validator would take down every product for a
        # setting nothing reads; and this is the only place the divisor lives,
        # so one site cannot drift from another.
        if interval_ms <= 0 or 1000 % interval_ms != 0:
            raise ValueError(
                f"HEATMAP_SAMPLE_INTERVAL_MS must divide 1000 exactly, got {interval_ms}. "
                "Valid: 1, 2, 4, 5, 8, 10, 20, 25, 40, 50, 100, 125, 200, 250, 500, 1000."
            )
        self._book = order_book
        self._tick_size = tick_size
        self._row_count = row_count
        self._interval_ms = interval_ms
        self._monotonic = monotonic
        self._sleep = sleep
        self._epoch_ms = epoch_ms or (lambda: int(time.time() * 1000))
        self._extra_flags = extra_flags
        self._tiers = tiers
        # How many samples a one-second tier expects. A-D5's divisor is the
        # number of sources a bucket SHOULD have, which was the tier period only
        # while the sample grid and the second grid were the same thing. At
        # 1000 ms this is 1 and every divisor below reduces to the period.
        self._samples_per_second = max(1, 1000 // interval_ms)

        # A-D11: seconds, not columns, and tier-independent. One observation
        # per second at ANY cadence, so a 60 s window is at most 60 entries and
        # about 12,000 size samples, and the p99 knee rests on about 120
        # observations. This used to read "at 1 Hz", which was the cadence
        # where seconds and columns coincided rather than a property of the
        # window; see _recompute_scale_ref and council blocker B1.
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

        # Re-review opus F6. Public and cumulative, the way
        # BboDivergenceMonitor exposes firings: N4's counter was a local that
        # reset on every recovery, so nothing outside run() could read it and a
        # sampler failing once a minute all day reported zero forever.
        self.failed_slots = 0

        # Public and cumulative for the same reason failed_slots is: a host that
        # suspends nightly re-anchors nightly, and that is worth being able to
        # read from outside without parsing logs.
        self.resyncs = 0

    # How often N4's containment breaks its own silence while a failure
    # persists. 1,200 consecutive failed slots is one traceback a minute at
    # 50 ms and one every twenty minutes at 1 Hz, which is the same trade N4
    # made and simply does not stop making it after the first record.
    _RELOG_EVERY_SLOTS = 1200

    # How far the wall clock may move out from under the grid before run()
    # re-anchors. Not expressed in periods: at 50 ms two periods is 100 ms,
    # which ordinary scheduling jitter clears, and the check would re-anchor
    # constantly. Two seconds is above any plausible jitter or NTP slew step
    # and still bounds the mis-stamp at about one second either way.
    _RESYNC_DRIFT_MS = 2000

    # -- introspection the tests and A4 use -------------------------------

    def accumulator(self, tier: int) -> dict[tuple[int, int], int]:
        """The open bucket's accumulated sizes for one tier above 0."""
        return self._states[tier].levels

    # -- the sample ------------------------------------------------------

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
        )

        # Council major M5. Every path in _accumulate with an effect outside
        # self._states is already behind an emit check, and self._states is read
        # by accumulator() alone, which nothing outside the tests calls. So with
        # no store consumer this whole ladder is work whose output is discarded,
        # measured at 36.6% of the sampler's CPU. That is the configuration the
        # POC deploys, and B2 gates the no-subscriber case away, so the case
        # that remains is a live subscriber watching with the store off.
        #
        # emit cannot change under a running sampler: main.py binds it once from
        # heatmap_writer and hands it to run() once, and the setting is read at
        # boot. Turning the store on means a new process and a fresh ladder, so
        # there is no warm-across-the-flag case to lose.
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
        """POC D22's absolute-target clock. Never ``sleep(period)``.

        Three branches, and all three matter (A-D23). ``delay > 0`` is on time
        or early. ``delay < -period`` is more than one whole period late, which
        re-anchors and emits NOTHING, so the missed buckets are absent rather
        than back-dated. Anything between is late but recoverable and samples
        immediately without sleeping.

        ``emit`` takes the stored roll-up and ``live`` takes the frame on the
        sample grid. Both are optional and neither implies the other: D345 puts
        the store and the wire behind separate settings, so the POC's 50 ms tail
        runs with ``emit`` None while every other product runs with ``live``
        None.

        ``live_wanted`` moves D23's cost gate to where the plan's deploy-order
        argument already assumed it was. That argument at
        ``docs/heatmap-poc-plan.md:2585-2587`` calls a Python image with no
        subscriber "inert"; D23's real gate is at ``broadcast_heat_column`` and
        skips only the per-client fan-out, so the book walk happened either
        way. Council blocker B2. It gates the WIRE arm alone: ``emit`` is a
        separate setting under D345 and keeps sampling whatever the wire wants,
        which is what GC and ES run on.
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
        # The STREAK, which drives the log-once behaviour and clears on
        # recovery. self.failed_slots is the cumulative total and never clears,
        # so the two answer different questions: is it broken right now, and
        # how much has it lost this session.
        consecutive = 0
        try:
            while True:
                delay = t0 + k * period - self._monotonic()
                if delay > 0:
                    await self._sleep(delay)
                elif delay < -period:
                    k = math.floor((self._monotonic() - t0) / period)
                    continue
                # The slot is taken and the grid advanced BEFORE the gate below,
                # so a skipped slot cannot also skip the increment. That shape is
                # not defensive: with the increment under the gate's continue, the
                # loop spins on the same already-elapsed target and never awaits.
                slot_ms = first_ms + k * self._interval_ms
                k += 1
                # The grid is anchored to the wall clock ONCE, above, and then
                # advanced by monotonic sleeps. Those are not the same clock
                # across a host suspend: monotonic does not tick while the
                # machine sleeps and realtime is corrected on resume, so the
                # grid comes back exactly one nap behind and stays there for the
                # life of the process. None of A-D23's three branches can see
                # it, because all three compute delay from the monotonic clock
                # on both sides and so remain perfectly on time by their own
                # reckoning. The result is not a gap but a silent mis-stamp:
                # columns keep arriving on cadence, all dated in the past, so
                # nothing counts short. Measured in production 2026-08-26 at
                # 11m14s on GC, matching its process clock to the second.
                #
                # Re-anchored rather than stamped from the wall clock per slot,
                # which would give up A-D3's absolute alignment and POC D22's
                # absolute-target clock to fix a rare event.
                #
                # Nothing is emitted for the jump. That is A-D23's own rule for
                # a re-anchor: the buckets slept through are absent rather than
                # back-dated. The open tier accumulators need no handling here,
                # because _accumulate banks each one at its own ts as soon as it
                # sees a bucket number it is not already holding.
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
                    continue
                # N4. One bad slot is not a reason to end the stream. Nothing
                # restarts this task: main.py attaches log_background_task_exception,
                # which records the death and stops there, so an escaping exception
                # takes the columns down for the life of the process and leaves
                # every dashboard dark until the next deploy. The shape is not
                # hypothetical, since council gate N7 was a KeyError raised out of
                # broadcast_heat_column, which is what `live` is bound to.
                # _drain_client_queue is the in-repo precedent, catching per send
                # rather than letting one bad client end the fan-out.
                #
                # The slot was taken above, so a failure is a hole rather than a
                # shift and the grid does not re-anchor around it (A-D23).
                try:
                    # B2. Asked per slot rather than captured once, because a
                    # subscriber can arrive and leave while this loop runs. The
                    # grid advanced above, so the sampler resumes on the same
                    # absolute clock rather than re-anchoring to whenever somebody
                    # connected.
                    #
                    # Re-review opus F1. extra_flags is still polled on a skipped
                    # slot and its answer thrown away, because the one caller is
                    # BboDivergenceMonitor.check and that is a STATEFUL observer of
                    # the tape, not a formatter of this frame: it opens an episode
                    # on the first disagreement and only check() itself can close
                    # one. Skipping it freezes the episode for the length of the
                    # gap, so the first column after a subscriber returns measures a
                    # 0 ms-old disagreement against a start that can be hours stale
                    # and clears a 100 ms dwell that exists to tell a quote update
                    # apart from a real loss. firings would report events that never
                    # happened, which is the number D21 put there to make the
                    # false-positive rate observable.
                    #
                    # Inside the try and not above it. It is a call out to a
                    # collaborator and can raise, and an escape here would end the
                    # sampler for the life of the process, which is the whole of
                    # what N4 exists to prevent. Cost is two BBO reads and a counter
                    # compare, against the O(levels) book walk B2 is saving.
                    if emit is None and live_wanted is not None and not live_wanted():
                        if self._extra_flags is not None:
                            self._extra_flags()
                        continue
                    frame = self.sample(slot_ms, emit=emit)
                    if live is not None:
                        live(frame)
                except Exception:
                    # Counted rather than logged per slot. At 50 ms a persistent
                    # failure is twenty tracebacks a second; docker rotates this
                    # log, so that does not fill a disk, it buries every other line
                    # in the window and takes out the evidence for diagnosing the
                    # thing producing it. One traceback, then the count on recovery.
                    #
                    # Re-review opus F6. The recovery line is the only report N4
                    # had, and a failure that never clears never recovers, so the
                    # first traceback was the whole record for the life of the
                    # process. The streak breaks its own silence on a bound
                    # instead: one traceback per _RELOG_EVERY_SLOTS, which is a
                    # minute at 50 ms, so it is the same trade N4 made rather
                    # than a retreat from it.
                    self.failed_slots += 1
                    consecutive += 1
                    if consecutive == 1 or consecutive % self._RELOG_EVERY_SLOTS == 0:
                        logger.exception(
                            "heatmap sampler slot failed, staying on the clock "
                            "(%d consecutive, %d total)",
                            consecutive,
                            self.failed_slots,
                        )
                    continue
                if consecutive:
                    logger.warning("heatmap sampler recovered after %d failed slots", consecutive)
                    consecutive = 0
        finally:
            # A-D32's shutdown report, restored where it can still fire. Before
            # N4 an exception ended the task and _stop_sampler logged it; after
            # N4 the task carries no exception, so that branch is unreachable
            # for the failure mode it was written for and a heatmap that
            # produced nothing all session went out silently.
            #
            # Here rather than threaded through main() into _stop_sampler:
            # cancellation is what shutdown does to this task, this sees it, and
            # it needs no signature to change in a function no test can call.
            if self.failed_slots:
                logger.warning(
                    "heatmap sampler stopping after %d failed slots, %d consecutive",
                    self.failed_slots,
                    consecutive,
                )

    # -- internals -------------------------------------------------------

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
        bids = [price for price, side, *_ in levels if side == "BUY"]
        asks = [price for price, side, *_ in levels if side == "SELL"]

        if bbo is not None and bbo.bid > 0 and bbo.ask > 0:
            mid = (bbo.bid + bbo.ask) / 2.0
        elif bids and asks:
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
        # A-D11 bounds this window by SECONDS, so take one observation per
        # second and not one per sample. The two were the same thing while the
        # sample grid was the second grid, which is why appending per call was
        # correct until 2.4a moved them apart. At 50 ms it made the window 1200
        # entries instead of 60 and the pool below twenty times larger, sorted
        # on the event loop inside sample(). Council blocker B1.
        if not self._scale_samples or self._scale_samples[-1][0] != epoch_s:
            sizes = [size for size in keyed.values() if size > 0]
            if mid_tick is not None:
                base = mid_tick - self._row_count // 2
                sizes = [
                    size
                    for (_, tick), size in keyed.items()
                    if size > 0 and base <= tick < base + self._row_count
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
        epoch_s = now_ms // 1000
        first_failure: Exception | None = None
        for tier in range(len(self._tiers)):
            # Re-review codex MAJOR 1. The tiers share one loop but they do not
            # share one fate. An emit that raises for tier 0 used to leave this
            # loop, so tiers 1 to 4 never ingested the slot and went out short
            # by one source with PARTIAL set - and N4's containment upstream
            # then swallowed the traceback, so nothing anywhere said so.
            #
            # The failing tier keeps its PENDING ROW rather than losing it: the
            # raise skips the reset below it, so the tier is still holding that
            # bucket on the next slot, and the rollover branch above re-emits
            # it at its own close. That is the retry, and it is why the whole
            # tier body is inside the try rather than the emit alone - ingesting
            # this slot into a bucket whose row has not been banked yet would
            # mix two buckets into one row, which is worse than dropping it.
            try:
                period = self._tiers[tier]
                bucket = epoch_s // period
                tier_state = self._states[tier]
                if tier_state.bucket != bucket:
                    # An open bucket we have moved past still emits, at ITS OWN
                    # ts, short: A-D5's source_count and PARTIAL exist precisely
                    # so a bucket that lost its closing second is reported
                    # rather than thrown away. What must be absent is a bucket
                    # that got no source at all (A-D3), and that is the
                    # sources == 0 guard: it never had a frame to emit, so the
                    # missed bucket has no ts in the output rather than a
                    # shifted one.
                    if tier_state.sources > 0:
                        emit(
                            self._pack_tier(tier_state, tier, period),
                            (tier_state.bucket + 1) * period * 1000,
                            tier,
                        )
                    tier_state.reset(bucket)

                for key, size in keyed.items():
                    tier_state.levels[key] = tier_state.levels.get(key, 0) + size
                tier_state.sources += 1
                tier_state.flags |= flags & _MONOTONE_FLAGS
                tier_state.seen_states.append(state)
                if mid_tick is not None:
                    # A-D25: the LAST contributing source's mid, not a mean. A
                    # mean of mids is a price that never traded.
                    tier_state.mid_tick = mid_tick

                # The bucket closes on its last SAMPLE, not on its last second.
                # The old test was (epoch_s + 1) % period == 0, which asks the
                # same question once per second and so fired on all twenty
                # samples of a 50 ms second. Identical arithmetic at 1000 ms
                # for every tier.
                if (now_ms % (period * 1000)) + self._interval_ms >= period * 1000:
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
            # Re-raised, so run()'s N4 containment still logs the traceback and
            # counts the slot. Swallowing it here would buy tier isolation at
            # the price of making the failure invisible, which is the half of
            # MAJOR 1 that actually did the damage.
            raise first_failure

    def _pack_tier(self, tier_state: _TierState, tier: int, period: int) -> bytes:
        """A-D4's divisor and A-D25's header, in one place."""
        flags = tier_state.flags
        # A-D5: the divisor is what the bucket EXPECTS, always. Dividing by the
        # source count would rescale a one-second outage into invisibility. It
        # was the tier period while a bucket expected one sample per second; at
        # 50 ms a tier-0 bucket expects twenty, and dividing by 1 would report
        # twenty times the resting size on every wall.
        expected = period * self._samples_per_second
        rolled = {key: total // expected for key, total in tier_state.levels.items()}

        if tier_state.sources < expected:
            flags |= FLAG_PARTIAL  # recomputed here, never inherited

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
            source_count=min(tier_state.sources, MAX_U16),
            flags=flags,
        )

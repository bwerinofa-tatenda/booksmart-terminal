"""A2 step 1: the sampler's red tests, driven by a fake clock and a stub book.

Every test here names the decision it pins. The sampler is pure with respect to
storage (A-D27): it takes an ``emit`` callback and does not import BatchWriter
or know the table exists, so none of this touches a database.

Bucket convention, which the whole file depends on. A-D3 aligns boundaries to
absolute epoch seconds through ``floor(epoch_s / period) * period``, and A-D26
makes ``ts`` the bucket CLOSE. So a sample at epoch second ``t`` belongs to
bucket ``floor(t / period)`` and that bucket's frame carries
``ts = (floor(t / period) + 1) * period * 1000``. The worked case in A2 step 1
is the tier-1 frame fed by the columns at t = 0, 1, 2, 3, which carries
ts = 4000.
"""

from __future__ import annotations

import logging

import pytest

from booksmart.feeds.rithmic.order_book import SeedState
from booksmart.heatmap.column import (
    FLAG_DIVERGED,
    FLAG_NO_MID,
    FLAG_PARTIAL,
    FLAG_RESYNC,
    FLAG_SATURATED,
    FLAG_SUSPECT,
    FLAG_UNCONFIRMED,
    FLAG_UNSEEDED,
    decode_column,
)
from booksmart.heatmap.divergence import BboDivergenceMonitor
from booksmart.heatmap.sampler import TIER_SECONDS, ColumnSampler


class _StopRun(BaseException):
    """Breaks out of run()'s infinite loop from inside an injected callable.

    BaseException and not Exception, which is load-bearing rather than pedantic.
    This is control flow, in the same class as CancelledError, and N4 put a
    ``except Exception`` around the slot body. Two arms raise it from inside
    ``emit``, which now runs inside that catch, so as an Exception the sentinel
    was swallowed and both tests hung instead of failing. Modelling it below
    Exception is what the class always meant, and it keeps the sentinel out of
    reach of any future containment as well.
    """


class _BBO:
    def __init__(self, bid: float, ask: float) -> None:
        self.bid = bid
        self.ask = ask


class _StubBook:
    """The producer surface the sampler is allowed to touch (A-D7, A-D19)."""

    def __init__(
        self,
        levels: list[tuple[float, str, int]] | None = None,
        *,
        bbo: _BBO | None = None,
        seed: SeedState = SeedState.SEEDED,
    ) -> None:
        self.levels = levels if levels is not None else []
        self.bbo = bbo
        self.seed = seed

    def get_resting_levels(self) -> list[tuple[float, str, int, float]]:
        return [(price, side, size, 0.0) for price, side, size in self.levels]

    def get_bbo(self) -> _BBO | None:
        return self.bbo

    def seed_state(self, now_mono: float | None = None) -> SeedState:
        return self.seed


class _Clock:
    """A monotonic clock the test advances by hand, and the wall clock with it.

    Pass ``epoch_ms=clock.epoch_ms`` to any arm that hand-advances ``now`` at
    all. The threshold is not on how far one advance moves it: ``run`` anchors
    the grid to the epoch once, so the gap widens by ``interval_ms`` per slot
    and re-anchors at slot ``_RESYNC_DRIFT_MS // interval_ms`` however small
    each step was. A hand-advanced monotonic paired with the real wall clock or
    a frozen ``epoch_ms`` is that incoherent pair, and it reads as a host
    suspend. A stall advances both clocks, which is what this models; only a
    suspend advances one. The arms freezing ``epoch_ms`` at a literal stay
    inside the threshold by construction, since at ``interval_ms=50`` that slot
    is 40 and the longest of them stops at 20.
    """

    def __init__(self, start: float = 1000.0, epoch_start_ms: int = 1_750_000_000_000) -> None:
        self.now = start
        self._mono_start = start
        self._epoch_start_ms = epoch_start_ms
        self.slept: list[float] = []

    def monotonic(self) -> float:
        return self.now

    def epoch_ms(self) -> int:
        return int(self._epoch_start_ms + (self.now - self._mono_start) * 1000)

    async def sleep(self, seconds: float) -> None:
        self.slept.append(seconds)
        self.now += seconds


def _sampler(book: _StubBook, **kwargs) -> ColumnSampler:
    """Tick size 1.0 throughout, so a price is its own absolute tick."""
    return ColumnSampler(book, tick_size=1.0, **kwargs)


def _emitted(sampler: ColumnSampler, epoch_seconds, book: _StubBook | None = None):
    """Drive sample() over a list of epoch seconds and collect every emission."""
    out: list[tuple[bytes, int, int]] = []
    for t in epoch_seconds:
        sampler.sample(int(t * 1000), emit=lambda f, ts, tier: out.append((f, ts, tier)))
    return out


def _by_tier(emissions, tier: int):
    return [(decode_column(f), ts) for f, ts, k in emissions if k == tier]


# Bucketing and the clock


def test_tier_ladder_is_one_four_sixteen_sixtyfour_twofiftysix() -> None:
    """A-D3. Powers of four, so each 4x zoom step moves exactly one tier."""
    assert TIER_SECONDS == (1, 4, 16, 64, 256)


def test_bucket_boundaries_are_epoch_aligned() -> None:
    """A-D3, A-D26, council open question 1.

    The bucket for a given epoch second does not depend on whether the
    preceding columns arrived, and ``ts`` is the bucket close.
    """
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    full = _emitted(_sampler(book), [0, 1, 2, 3])
    tier1_full = _by_tier(full, 1)
    assert [ts for _, ts in tier1_full] == [4000]

    # Same bucket, but the first three columns never arrived. The boundary and
    # the ts must be identical; only source_count differs.
    sparse = _emitted(_sampler(book), [3])
    tier1_sparse = _by_tier(sparse, 1)
    assert [ts for _, ts in tier1_sparse] == [4000]
    assert tier1_full[0][0].source_count == 4
    assert tier1_sparse[0][0].source_count == 1


def test_tier_zero_ts_is_the_bucket_close() -> None:
    """A-D26. A frame covers (ts - period, ts], so a 1 s column at t=0 is 1000."""
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    emissions = _emitted(_sampler(book), [0, 1, 2])
    assert [ts for _, ts in _by_tier(emissions, 0)] == [1000, 2000, 3000]


async def test_a_one_second_clock_jump_emits_one_column() -> None:
    """A-D23 branch 3, gate 2 BL4, copied from docs/heatmap-poc-plan.md:1511.

    One whole period consumed inside a single iteration: sample immediately
    without sleeping, at the correct absolute target, with no drift carried
    into the next iteration.
    """
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    clock = _Clock()
    out: list[int] = []

    async def sleep(seconds: float) -> None:
        # Backstop only: branch 3 must not sleep, so a second sleep means the
        # implementation collapsed the branches and the test would otherwise hang.
        if len(clock.slept) >= 2:
            raise _StopRun
        clock.slept.append(seconds)
        clock.now += seconds

    sampler = _sampler(book, monotonic=clock.monotonic, sleep=sleep, epoch_ms=clock.epoch_ms)

    def emit(frame, ts, tier):
        if tier != 0:
            return
        out.append(ts)
        if len(out) == 2:
            raise _StopRun
        clock.now += 1.0  # the iteration itself burns one whole period

    with pytest.raises(_StopRun):
        await sampler.run(emit)

    assert len(out) == 2
    # Second target is exactly one period after the first, not one period after
    # the late wakeup, so nothing drifted.
    assert out[1] - out[0] == 1000
    # The late iteration did not sleep: branch 3 samples immediately. The only
    # sleep is the first one, which anchors the grid to the epoch.
    assert len(clock.slept) == 1


async def test_a_multi_period_stall_resynchronises_and_emits_one_column() -> None:
    """A-D23 branch 2, gate 3 blocker 3.

    Ten whole periods inside one iteration: re-anchor, emit NO back-dated
    columns at all, and land the next emission on the next real boundary.

    Mutation carried from rev 1's A4 step 8: backfill the skipped buckets and
    this fails while the one-period test above still passes. Rev 3 collapsed
    the two branches and inverted this one.
    """
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    clock = _Clock()
    out: list[int] = []
    stalled = False

    async def sleep(seconds: float) -> None:
        # Backstop: the re-anchor must land the next target exactly on the
        # current instant, so branch 3 takes it and nothing sleeps again.
        if len(clock.slept) >= 2:
            raise _StopRun
        clock.slept.append(seconds)
        clock.now += seconds

    sampler = _sampler(book, monotonic=clock.monotonic, sleep=sleep, epoch_ms=clock.epoch_ms)

    def emit(frame, ts, tier):
        nonlocal stalled
        if tier != 0:
            return
        out.append(ts)
        if len(out) == 2:
            raise _StopRun
        if not stalled:
            stalled = True
            clock.now += 10.0  # ten whole periods vanish

    with pytest.raises(_StopRun):
        await sampler.run(emit)

    assert len(out) == 2, "exactly one column after the stall, not ten"
    assert out[1] - out[0] >= 10_000, "the next emission is past the stall"
    assert out[1] % 1000 == 0, "and it sits on a real epoch boundary"


# The two arms below extend the pair above rather than replacing them. Both were
# found by mutating run() during council minor N4: the two tests above pin only
# the BOUNDARY values of A-D23's branches, so a mutant inside either branch
# survived the whole heatmap suite. Measured against the commit before N4 as
# well, so neither is something the containment unpinned.


async def test_a_wakeup_late_by_part_of_a_period_samples_where_it_is_due() -> None:
    """A-D23 branch 3's interior, which the one-second jump test never reaches.

    That test bumps the clock by exactly one period, which makes ``delay`` land
    on exactly zero, and zero is the one value branches 2 and 3 agree on. So
    narrowing branch 2's test from ``delay < -period`` to ``delay < 0`` survived
    it, and that mutant is not a subtle mis-timing: the re-anchor computes the
    same k it already had, continues, recomputes the same negative delay and
    re-anchors again, forever, without ever awaiting. A spin lock inside the
    product's event loop.

    Half a period is what puts delay strictly inside the interval, so this arm
    fails by hanging rather than by asserting, which is the honest shape for a
    mutant whose effect is a spin.
    """
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    clock = _Clock()
    out: list[int] = []

    async def sleep(seconds: float) -> None:
        if len(clock.slept) >= 3:
            raise _StopRun
        clock.slept.append(seconds)
        clock.now += seconds

    sampler = _sampler(book, monotonic=clock.monotonic, sleep=sleep, epoch_ms=clock.epoch_ms)

    def emit(frame, ts, tier):
        if tier != 0:
            return
        out.append(ts)
        if len(out) == 2:
            raise _StopRun
        clock.now += 1.5  # one and a half periods, so delay lands at -0.5

    with pytest.raises(_StopRun):
        await sampler.run(emit)

    assert len(out) == 2
    assert out[1] - out[0] == 1000, "the slot it was due, not a re-anchored one"
    assert len(clock.slept) == 1, "branch 3 does not sleep; only the anchor did"


async def test_the_re_anchor_lands_on_the_slot_it_is_in_not_the_next_one() -> None:
    """A-D23 branch 2's floor, which a stall of whole periods cannot see.

    The multi-period test stalls by exactly ten periods, where floor and ceil
    agree, and then asserts the gap is ``>= 10_000`` and lands on a boundary. A
    ceiling assertion is weaker than an identity one: both survive a grid
    shifted a whole period late, so ``math.floor`` could become ``math.ceil``
    with nothing failing.

    Ten and a half periods separates them. Floor resumes at the slot the clock
    is actually inside and samples immediately; ceil resumes at the following
    one, which costs an extra sleep and stamps every later column half a period
    away from where the grid puts it.
    """
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    clock = _Clock()
    out: list[int] = []
    stalled = False

    async def sleep(seconds: float) -> None:
        if len(clock.slept) >= 3:
            raise _StopRun
        clock.slept.append(seconds)
        clock.now += seconds

    sampler = _sampler(book, monotonic=clock.monotonic, sleep=sleep, epoch_ms=clock.epoch_ms)

    def emit(frame, ts, tier):
        nonlocal stalled
        if tier != 0:
            return
        out.append(ts)
        if len(out) == 2:
            raise _StopRun
        if not stalled:
            stalled = True
            clock.now += 10.5

    with pytest.raises(_StopRun):
        await sampler.run(emit)

    assert len(out) == 2
    assert out[1] - out[0] == 10_000, "the slot the clock is in, not the next"
    assert len(clock.slept) == 1, "and it samples immediately rather than waiting"


@pytest.mark.parametrize(
    ("step_ms", "what"),
    [(600_000, "a ten minute suspend"), (-600_000, "a ten minute step back")],
)
async def test_a_wall_clock_step_does_not_leave_the_grid_behind(step_ms, what) -> None:
    """The grid must not slide away from real time when the wall clock moves.

    Both directions, because they are one guard and it is an absolute value.
    Forward is the host suspend measured in production. Backward is an NTP step
    back, which leaves the grid AHEAD and stamps columns in the future; that is
    the same defect and the same repair, and without this arm the ``abs`` is
    unpinned.

    ``run`` reads the wall clock exactly once, in ``first_ms``, and from then on
    advances the grid by monotonic sleeps alone. Those two clocks are not the
    same clock across a host suspend: CLOCK_MONOTONIC does not tick while the
    machine is asleep and CLOCK_REALTIME is corrected on resume, so the grid
    comes back exactly one nap behind and stays there for the life of the
    process. Nothing in A-D23's three branches sees it, because ``delay`` is
    computed from the monotonic clock on both sides and so stays perfectly on
    time by its own reckoning.

    That is a silent mis-stamp rather than a gap: the columns keep arriving one
    a second, they are simply all dated in the past, and only a restart clears
    it. Measured in production on 2026-08-26, GC's stored columns were 11m14s
    early against a predicted 11m14s of monotonic-versus-wall divergence.

    The step is injected between the first column and the second.
    """
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    clock = _Clock()
    mono_start = clock.now
    wall_start = 1_750_000_000_000
    stepped = False

    def epoch_ms() -> int:
        moved = step_ms if stepped else 0
        return int(wall_start + (clock.now - mono_start) * 1000 + moved)

    out: list[int] = []
    drifts: list[int] = []

    async def sleep(seconds: float) -> None:
        if len(clock.slept) >= 12:
            raise _StopRun
        clock.slept.append(seconds)
        clock.now += seconds

    sampler = _sampler(book, monotonic=clock.monotonic, sleep=sleep, epoch_ms=epoch_ms)

    def emit(frame, ts, tier):
        nonlocal stepped
        if tier != 0:
            return
        out.append(ts)
        drifts.append(epoch_ms() - ts)
        if len(out) == 1:
            stepped = True
        if len(out) == 4:
            raise _StopRun

    with pytest.raises(_StopRun):
        await sampler.run(emit)

    assert len(drifts) >= 2, "the run has to get past the step to say anything"
    # A tier-0 row is stamped at its bucket CLOSE, so on time reads as one whole
    # period ahead of the wall clock. Two periods is that, plus room to spare.
    assert abs(drifts[-1]) <= 2000, (
        f"the grid is {drifts[-1] / 1000:.0f}s from the wall clock after "
        f"{what}; it reads the wall clock once at start and never again, so "
        "every stored column is stamped that far out"
    )
    assert sampler.resyncs == 1, "one step, one re-anchor, and it is countable"


def test_bucket_spanning_full_downtime_is_absent_not_shifted() -> None:
    """A-D3, A. Risks, gate 3 minor 19.

    Stopped before a tier-1 boundary and restarted after it: nothing is emitted
    for the bucket that was missed entirely, and the next emission sits on the
    next epoch-aligned boundary rather than one period after the restart.

    Mutation: anchor the grid to the sampler's start time and this fails while
    test_bucket_boundaries_are_epoch_aligned also fails. Two restart shapes,
    one rule.
    """
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book)
    # Sample at t=1 (bucket [0,4)), then nothing until t=9 (bucket [8,12)).
    # Bucket [4,8) never had a source and must not appear at all.
    emissions = _emitted(sampler, [1, 9, 10, 11])
    tier1 = [ts for _, ts in _by_tier(emissions, 1)]
    assert 8000 not in tier1, "the wholly missed bucket is absent, not shifted"
    assert tier1 == [4000, 12000]


# The rollup


def test_tier_rolls_from_tier_zero() -> None:
    """A-D4, B5. Direct from tier 0, never cascaded through the tier below.

    Sixteen columns of one level, sizes [0,0,0,3] x3 then [0,0,0,15].
    Direct:  24 // 16 == 1.
    Cascade: mean(3//4, 3//4, 3//4, 15//4) == (0+0+0+3)//4 == 0.
    """
    sizes = [0, 0, 0, 3] * 3 + [0, 0, 0, 15]
    assert sum(sizes) == 24
    book = _StubBook(bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book)
    out: list[tuple[bytes, int, int]] = []
    for t, size in enumerate(sizes):
        book.levels = [(100.0, "BUY", size)]
        sampler.sample(t * 1000, emit=lambda f, ts, k: out.append((f, ts, k)))

    tier2 = _by_tier(out, 2)
    assert len(tier2) == 1
    column, ts = tier2[0]
    assert ts == 16_000
    assert column.levels[(0, 100)] == 1, "direct rollup is 1; a cascade gives 0"


def test_divisor_is_the_period_not_the_source_count() -> None:
    """A-D5. The same input over 14 sources is a different number; assert 16.

    The two absent columns are absent, not empty. That distinction is the whole
    test: ``source_count`` counts columns that ARRIVED, so a column sampled from
    a book with nothing resting is a real contributor and still counts. Written
    the other way round the mutant survives, because 16 sources make the two
    divisors equal and the assertion stops discriminating.
    """
    book = _StubBook([(100.0, "BUY", 16)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book)
    out: list[tuple[bytes, int, int]] = []
    # Total 224 over 14 present sources: 224//16 == 14, 224//14 == 16.
    for t in range(16):
        if t % 8 == 0:
            continue  # this column never arrived
        sampler.sample(t * 1000, emit=lambda f, ts, k: out.append((f, ts, k)))

    column, _ = _by_tier(out, 2)[0]
    assert column.levels[(0, 100)] == 14, "divided by the period, not by 14"


def test_missing_source_sets_partial_and_source_count() -> None:
    """A-D5, M9. Withhold 2 of 16: source_count 14 and bit6 PARTIAL."""
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book)
    out: list[tuple[bytes, int, int]] = []
    for t in range(16):
        if t in (5, 9):
            continue  # this column never arrived
        sampler.sample(t * 1000, emit=lambda f, ts, k: out.append((f, ts, k)))

    column, _ = _by_tier(out, 2)[0]
    assert column.source_count == 14
    assert column.flags & FLAG_PARTIAL


def test_partial_bucket_emits_with_short_source_count() -> None:
    """A. Risks, gate 3 minor 19. Starting mid-bucket emits, never suppresses."""
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book)
    emissions = _emitted(sampler, [2, 3])  # bucket [0,4) joined halfway

    tier1 = _by_tier(emissions, 1)
    assert len(tier1) == 1
    column, ts = tier1[0]
    assert ts == 4000
    assert column.source_count == 2
    assert column.flags & FLAG_PARTIAL


def test_accumulator_is_cleared_at_its_own_bucket_close() -> None:
    """A-D4, A-D25, gate 2 m5, re-aimed in rev 4 for gate 3 major 10.

    After a tier-1 emit the tier-1 accumulator is empty and tiers 2, 3 and 4
    are untouched, still holding every key they held.

    Mutation: prune to the emitted band instead of clearing and the tier-1 half
    fails; clear every accumulator at every emit and the untouched half fails.
    """
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book)
    _emitted(sampler, [0, 1, 2, 3])  # closes tier 1 only

    assert sampler.accumulator(1) == {}
    for tier in (2, 3, 4):
        assert sampler.accumulator(tier) == {(0, 100): 16}, f"tier {tier} untouched"


def test_the_tier_ladder_does_no_work_when_nothing_consumes_it() -> None:
    """M5. With no store consumer the whole tier ladder is dead work.

    Every path in ``_accumulate`` with an effect outside ``self._states`` is
    already behind ``if emit is not None``, and ``self._states`` is read by
    ``accumulator()`` alone, which nothing outside this file calls. So with
    ``emit=None`` the sampler maintains five accumulators whose output is
    discarded. Measured while closing B1: **5,712.6 ms of 15,624.2 ms, 36.6% of
    the sampler's CPU**.

    That is the configuration the POC deploys. Production runs
    ``HEATMAP_STORE_ENABLED=false`` on all three product containers, so
    ``heatmap_writer`` is None and ``emit`` is None, and B2's gate means the
    remaining case is precisely the one that matters: a live subscriber
    watching, with the store off.

    The council cautioned against skipping it, on the grounds that a later
    ``HEATMAP_STORE_ENABLED=true`` would need the accumulator warm across the
    flag. There is no across-the-flag here: ``main.py:2066-2073`` binds ``emit``
    once from ``heatmap_writer`` and hands it to ``run()`` once, and the setting
    is read at boot, so changing it means a new process and a fresh ladder.

    ``test_accumulator_is_cleared_at_its_own_bucket_close`` above is the
    positive control and drives the same ladder through ``_emitted``, which
    supplies an emit. It must stay green: this is about skipping work nobody
    consumes, not about breaking the ladder.
    """
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book)

    for second in range(8):
        sampler.sample(second * 1000)

    for tier in range(len(sampler._states)):
        assert sampler.accumulator(tier) == {}, (
            f"tier {tier} accumulated {len(sampler.accumulator(tier))} keys with "
            "no consumer to read them"
        )


# The coarse header (A-D25)


def test_coarse_base_tick_follows_the_last_source() -> None:
    """A-D25, gate 2 M2. Last source's mid, not a mean; band recomputed."""
    book = _StubBook(bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book)
    out: list[tuple[bytes, int, int]] = []
    mids = [100.0, 200.0, 300.0, 400.0]
    for t, mid in enumerate(mids):
        book.bbo = _BBO(mid, mid)
        # A level that is in band for the first column and out of band for the
        # emitted frame, whose band is 400 - 512 = -112 .. 911.
        book.levels = [(100.0, "BUY", 8), (mid, "BUY", 8)]
        sampler.sample(t * 1000, emit=lambda f, ts, k: out.append((f, ts, k)))

    column, _ = _by_tier(out, 1)[0]
    assert column.mid_tick == 400, "the fourth column's mid, not the mean 250"
    assert column.base_tick == 400 - 512
    assert (0, 100) in column.levels, "100 is in band for base_tick -112"
    # Push the band far enough that 100 falls out, and it must be counted as
    # dropped on the coarse frame rather than clamped to an edge row.
    book.bbo = _BBO(2000.0, 2000.0)
    out.clear()
    for t in range(4, 8):
        book.levels = [(100.0, "BUY", 8), (2000.0, "BUY", 8)]
        sampler.sample(t * 1000, emit=lambda f, ts, k: out.append((f, ts, k)))
    column, _ = _by_tier(out, 1)[0]
    assert column.base_tick == 2000 - 512
    assert (0, 100) not in column.levels
    assert column.dropped >= 1


@pytest.mark.parametrize(
    ("bit", "name"),
    [(FLAG_SATURATED, "SATURATED"), (FLAG_SUSPECT, "SUSPECT"),
     (FLAG_DIVERGED, "DIVERGED"), (FLAG_RESYNC, "RESYNC")],
)
def test_coarse_flag_aggregation_ors_the_monotone_bits(bit: int, name: str) -> None:
    """A-D25, and stage 2's byte 37, which counts one of these four alone."""
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))
    flags = 0
    sampler = _sampler(book, extra_flags=lambda: flags)
    out: list[tuple[bytes, int, int]] = []
    for t in range(4):
        flags = bit if t == 2 else 0  # one source only
        sampler.sample(t * 1000, emit=lambda f, ts, k: out.append((f, ts, k)))

    column, _ = _by_tier(out, 1)[0]
    assert column.flags & bit, f"{name} ORs across sources"
    frame = [f for f, _, k in out if k == 1][0]
    assert frame[37] == (64 if bit == FLAG_DIVERGED else 0), (
        f"byte 37 counts DIVERGED alone, and this window carried {name}"
    )


def test_coarse_partial_is_recomputed_and_never_inherited() -> None:
    """A-D25. PARTIAL is a property of the emitted frame, not of its sources."""
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book, extra_flags=lambda: FLAG_PARTIAL)
    emissions = _emitted(sampler, [0, 1, 2, 3])  # a complete bucket

    column, _ = _by_tier(emissions, 1)[0]
    assert column.source_count == 4
    assert not column.flags & FLAG_PARTIAL, "inherited from the sources, not recomputed"


def test_coarse_unseeded_only_when_every_source_was_unseeded() -> None:
    """A-D25. One seeded source in the window makes 'never seeded' false."""
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0), seed=SeedState.UNSEEDED)
    sampler = _sampler(book)
    all_unseeded = _emitted(sampler, [0, 1, 2, 3])
    column, _ = _by_tier(all_unseeded, 1)[0]
    assert column.flags & FLAG_UNSEEDED
    assert not column.flags & FLAG_UNCONFIRMED


def test_coarse_mixed_window_sets_unconfirmed_and_not_unseeded() -> None:
    """A-D25. bit5 is the honest middle state and it already exists."""
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book)
    out: list[tuple[bytes, int, int]] = []
    for t in range(4):
        book.seed = SeedState.UNSEEDED if t < 2 else SeedState.SEEDED
        sampler.sample(t * 1000, emit=lambda f, ts, k: out.append((f, ts, k)))

    column, _ = _by_tier(out, 1)[0]
    assert column.flags & FLAG_UNCONFIRMED
    assert not column.flags & FLAG_UNSEEDED


# The diverged fraction, HC1b stage 2. decode_column drops byte 37, so these
# read the raw frame, which is also what heatmap_flag_survey.sql queries.


def test_an_emitted_tier_frame_carries_the_diverged_fraction() -> None:
    """HC1b stage 2. The share of OBSERVED sources that diverged."""
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))
    flags = 0
    sampler = _sampler(book, extra_flags=lambda: flags)
    out: list[tuple[bytes, int, int]] = []
    for t in range(4):
        flags = FLAG_DIVERGED if t == 2 else 0
        sampler.sample(t * 1000, emit=lambda f, ts, k: out.append((f, ts, k)))

    frame = [f for f, _, k in out if k == 1][0]
    assert decode_column(frame).source_count == 4
    assert frame[37] == 64, "round(255 * 1 / 4)"


def test_the_diverged_count_resets_with_the_bucket() -> None:
    """HC1b stage 2. Per bucket, like sources and flags, never cumulative."""
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))
    flags = 0
    sampler = _sampler(book, extra_flags=lambda: flags)
    out: list[tuple[bytes, int, int]] = []
    for t in range(8):
        flags = FLAG_DIVERGED if t == 2 else 0
        sampler.sample(t * 1000, emit=lambda f, ts, k: out.append((f, ts, k)))

    first, second = [f for f, _, k in out if k == 1]
    assert first[37] == 64
    assert second[37] == 0, "carried over from the first bucket"
    assert decode_column(second).source_count == 4, "not merely an empty bucket"


def test_a_single_diverged_source_in_a_thousand_still_reads_nonzero() -> None:
    """HC1b stage 2. The floor is what makes an unset byte unambiguous, D538."""
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))
    flags = 0
    sampler = _sampler(book, interval_ms=1, extra_flags=lambda: flags)
    out: list[tuple[bytes, int, int]] = []
    for now_ms in range(1000):
        flags = FLAG_DIVERGED if now_ms == 500 else 0
        sampler.sample(now_ms, emit=lambda f, ts, k: out.append((f, ts, k)))

    frame = [f for f, _, k in out if k == 0][0]
    assert decode_column(frame).source_count == 1000
    assert frame[37] == 1, "a bare round gives 0 at one in a thousand"


def test_the_header_only_frame_carries_the_diverged_fraction() -> None:
    """HC1b stage 2. encode_column has two pack sites and this is the other."""
    book = _StubBook()  # no levels and no bbo, so no mid resolves
    flags = 0
    sampler = _sampler(book, extra_flags=lambda: flags)
    out: list[tuple[bytes, int, int]] = []
    for t in range(4):
        flags = FLAG_DIVERGED if t == 2 else 0
        sampler.sample(t * 1000, emit=lambda f, ts, k: out.append((f, ts, k)))

    frame = [f for f, _, k in out if k == 1][0]
    assert len(frame) == 40
    assert decode_column(frame).flags & FLAG_NO_MID
    assert frame[37] == 64


def test_the_fraction_divides_by_observed_sources_not_expected_ones() -> None:
    """HC1b stage 2. A short bucket is not diluted by slots it never had."""
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book, extra_flags=lambda: FLAG_DIVERGED)
    out: list[tuple[bytes, int, int]] = []
    # One sample at epoch second 3 closes tier-1 bucket 0 holding one source of
    # an expected four, which is the only shape the two denominators differ on.
    sampler.sample(3000, emit=lambda f, ts, k: out.append((f, ts, k)))

    frame = [f for f, _, k in out if k == 1][0]
    decoded = decode_column(frame)
    assert decoded.source_count == 1
    assert decoded.flags & FLAG_PARTIAL, "the short bucket this arm turns on"
    assert frame[37] == 255, "1 of 1 observed; over the expected 4 it reads 64"


def test_the_live_frame_never_carries_the_diverged_fraction() -> None:
    """HC1b stage 2. byte 37 is a tier roll-up and a live frame is not one."""
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book, extra_flags=lambda: FLAG_DIVERGED)

    frame = sampler.sample(0)
    assert decode_column(frame).flags & FLAG_DIVERGED, "the source did diverge"
    assert frame[37] == 0, "a live frame carrying it would disagree with history"


# mid, scale_ref and the seed states


def test_mid_fallback_chain() -> None:
    """A-D10, M5. One case per link, ending in the header-only frame."""
    # 1. BBO mid.
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(98.0, 102.0))
    assert _by_tier(_emitted(_sampler(book), [0]), 0)[0][0].mid_tick == 100

    # 2. Best bid and ask from the resting levels when there is no BBO.
    book = _StubBook([(90.0, "BUY", 4), (110.0, "SELL", 4)], bbo=None)
    assert _by_tier(_emitted(_sampler(book), [0]), 0)[0][0].mid_tick == 100

    # 3. Best bid alone.
    book = _StubBook([(90.0, "BUY", 4)], bbo=None)
    assert _by_tier(_emitted(_sampler(book), [0]), 0)[0][0].mid_tick == 90

    # 4. Best ask alone.
    book = _StubBook([(110.0, "SELL", 4)], bbo=None)
    assert _by_tier(_emitted(_sampler(book), [0]), 0)[0][0].mid_tick == 110

    # 5. The carried mid, still inside 64 s.
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book)
    _emitted(sampler, [0])
    book.levels = []
    book.bbo = None
    carried = _by_tier(_emitted(sampler, [63]), 0)[0][0]
    assert carried.mid_tick == 100
    assert not carried.flags & FLAG_NO_MID

    # 6. Expired at 64 s: the header-only frame, defined exactly by A-D10.
    expired = _by_tier(_emitted(sampler, [200]), 0)[0][0]
    assert expired.flags & FLAG_NO_MID
    assert expired.level_count == 0
    assert expired.row_count == 1024
    assert expired.base_tick == 0
    assert expired.mid_tick == 0
    assert expired.scale_ref == 1
    assert expired.dropped == 0


def test_scale_ref_follows_seconds_not_columns() -> None:
    """A-D11, M6. 60 s window, recomputed every 10 s, at 1 Hz."""
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book)
    _emitted(sampler, range(60))

    assert sampler.scale_ref_recomputes == 6, "every 10 s over 60 s"
    assert sampler.scale_window_seconds == 60


@pytest.mark.parametrize("interval_ms", [1000, 50])
def test_scale_window_holds_one_entry_per_second_at_any_cadence(interval_ms: int) -> None:
    """B1. A-D11 says SECONDS, not columns, and that has to hold off the 1 Hz grid.

    The 1000 ms arm is the control and passes today. It is the whole reason the
    defect survived review: at 1 Hz one sample IS one second, so
    ``test_scale_ref_follows_seconds_not_columns`` above asserts this property by
    name at the single cadence where it cannot fail. Parametrising it is what
    makes the assertion load-bearing.

    ``_scale_samples`` is reached directly because the invariant is structural:
    the window is the thing that is meant to be bounded by seconds, and the
    class exposes only the recompute COUNT, which is identical in both arms and
    so cannot see this. The pool that ``_recompute_scale_ref`` sorts on the event
    loop is the concatenation of these entries, so entry count is the defect.
    """
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book, interval_ms=interval_ms)

    step_ms = interval_ms
    for index in range(60_000 // step_ms):
        sampler.sample(index * step_ms)

    assert len(sampler._scale_samples) <= 60, (
        f"at {interval_ms} ms the 60 s scale window holds "
        f"{len(sampler._scale_samples)} entries; A-D11 bounds it by SECONDS, so "
        "60 is the ceiling at every cadence"
    )


def test_scale_window_is_the_last_sixty_seconds_and_not_merely_bounded() -> None:
    """B1 follow-up. The guard above sits IN FRONT of the prune, so it hides it.

    Mutation run of 2026-08-21: with only the two tests above, inverting the
    new guard, disabling the prune entirely and moving the prune off by one all
    SURVIVED the whole heatmap suite. Each is a real defect. The inverted guard
    freezes the window on its first entry, so the p99 rests on one snapshot
    forever; the disabled prune grows it without bound, which is B1 again at a
    slower rate; the off-by-one keeps 61 seconds of a 60 second window.

    A ceiling cannot see any of them, because 1, 61 and 120 entries are all
    consistent with "at most 60 at any cadence" only by accident. So this
    asserts the identity of the window rather than its size, over twice the
    window so the prune has to have run.
    """
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book)
    _emitted(sampler, range(120))

    seconds = [second for second, _ in sampler._scale_samples]
    assert seconds == list(range(60, 120)), (
        "A-D11's window is the last 60 seconds. Got "
        f"{len(seconds)} entries spanning {seconds[:1]}..{seconds[-1:]}"
    )


def test_scale_ref_is_the_p99_and_not_some_other_quantile() -> None:
    """A-D11 names p99, and nothing pinned the quantile itself.

    Same mutation run: turning the 0.99 into 0.50 changed every rendered
    colour and the suite stayed green. The book here is 100 levels sized 1 to
    100, so the pool separates the quantiles by construction and the assertion
    names one number rather than a threshold.

    Read through the decoded frame, not off the attribute, because scale_ref is
    a wire field the browser divides by and the production path is what has to
    carry it.
    """
    book = _StubBook(
        [(float(price), "BUY", price) for price in range(1, 101)],
        bbo=_BBO(50.0, 51.0),
    )
    sampler = _sampler(book)

    # 0..19 leaves the last recompute at t=10, over the 11 entries 0..10. The
    # pool is then 11 copies of 1..100, whose p99 is 99 and whose median is 50.
    frames = _by_tier(_emitted(sampler, range(20)), 0)

    assert frames[-1][0].scale_ref == 99, (
        "A-D11 is the p99 of non-zero in-band sizes; 50 would be the median"
    )


def test_sampler_band_width_reaches_the_frame() -> None:
    """W5 B6.4 step 1: the sampler's band and the encoder's are two constants.

    ColumnSampler takes a row_count and filters scale_ref's pool by it, while
    encode_column re-bases and drops against the module constant. A sampler
    built at any other width therefore emits a frame describing a band it never
    selected, and its scale_ref denominator covers a different set of levels
    than the frame carries.

    Read through the decoded frame rather than off the attribute, because the
    frame is what the browser lays out its rows from.
    """
    book = _StubBook(
        [(1000.0, "BUY", 5), (1400.0, "BUY", 7)],
        bbo=_BBO(999.0, 1001.0),
    )
    sampler = _sampler(book, row_count=512)

    column = decode_column(sampler.sample(0))

    assert column.row_count == 512, (
        f"the frame must describe the band the sampler filtered to, got {column.row_count}"
    )
    assert column.base_tick == 744, (
        f"base_tick is the mid 1000 less half a 512-row band, got {column.base_tick}"
    )
    assert (0, 1400) not in column.levels, (
        "1400 is 144 ticks outside a 512-row band centred on 1000 and must be dropped"
    )
    assert column.dropped == 1, f"the out-of-band level is counted, got {column.dropped}"


def test_rolled_up_frames_carry_the_sampler_band_too() -> None:
    """The third pack call, and it was unpinned as well.

    Both arms above read ``sample()``, the live pack. ``_pack_tier`` has its own
    ``encode_column``, so a sampler at 512 archived live frames at 512 and every
    tier above at 1024, and the client lays each frame out from its own header.
    Two tiers, because tier 1 rolls up tier 0.
    """
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))
    emissions = _emitted(_sampler(book, row_count=512), [0, 1, 2, 3])

    for tier in (0, 1):
        frames = _by_tier(emissions, tier)
        assert frames, f"tier {tier} never closed, so this arm asserts nothing"
        for column, ts in frames:
            assert column.row_count == 512, (
                f"tier {tier} frame at ts {ts} declares a {column.row_count}-row "
                "band, the sampler filtered to 512"
            )


def test_header_only_frame_carries_the_sampler_band_too() -> None:
    """The A-D10 frame has its own pack call, and it was unpinned.

    Found by a surviving mutant rather than by reading: restoring the module
    constant in the no-mid branch alone left the whole suite green. A no-mid
    frame declaring a band its neighbours do not is a lie about the wire, and
    the client sizes its row plane from that field.
    """
    sampler = _sampler(_StubBook([]), row_count=512)

    column = decode_column(sampler.sample(0))

    assert column.flags & FLAG_NO_MID, "an empty book with no bbo has no mid"
    assert column.row_count == 512, (
        f"the header-only frame declares the sampler's band, got {column.row_count}"
    )


# D557 C3: the product's price quantum, through the same three pack calls the
# three arms above cover, plus the scale_ref window, which carries a fourth copy
# of the band formula. Q = 4 and row_count = 512, so the band is 2,048 ticks.


def test_the_price_quantum_reaches_the_live_frame() -> None:
    """A sampler quantised at 4 that emits 1 describes a band a quarter of the
    one it selected, and the client lays its rows out from that field."""
    book = _StubBook(
        [(20_000.0, "BUY", 5), (20_500.0, "BUY", 7)],
        bbo=_BBO(19_999.0, 20_001.0),
    )
    sampler = _sampler(book, row_count=512, price_per_row=4)

    column = decode_column(sampler.sample(0))

    assert column.price_per_row == 4, (
        f"the frame must declare the quantum the sampler was built at, got "
        f"{column.price_per_row}"
    )
    assert column.base_tick == 18_976, (
        f"base_tick is the mid 20000 snapped to the row grid less 256 rows of 4 "
        f"ticks, got {column.base_tick}"
    )
    assert column.levels == {(0, 20_000): 5, (0, 20_500): 7}, (
        f"20500 is 500 ticks out, inside a 2048-tick band and outside a 512-tick "
        f"one, got {column.levels}"
    )
    assert column.dropped == 0, f"nothing is out of band here, got {column.dropped}"


def test_rolled_up_frames_carry_the_quantum_too() -> None:
    """``_pack_tier`` has its own ``encode_column``, so a sampler quantised at 4
    archived live frames at 4 and every tier above at 1. Two tiers, because
    tier 1 rolls up tier 0."""
    book = _StubBook([(20_000.0, "BUY", 4)], bbo=_BBO(20_000.0, 20_000.0))
    emissions = _emitted(_sampler(book, row_count=512, price_per_row=4), [0, 1, 2, 3])

    for tier in (0, 1):
        frames = _by_tier(emissions, tier)
        assert frames, f"tier {tier} never closed, so this arm asserts nothing"
        for column, ts in frames:
            assert column.price_per_row == 4, (
                f"tier {tier} frame at ts {ts} declares a quantum of "
                f"{column.price_per_row}, the sampler was built at 4"
            )


def test_the_header_only_frame_carries_the_quantum_too() -> None:
    """DQ4 clears the client ring on a quantum change, so a no-mid bucket
    emitting a legacy zero while live frames emit 4 would clear it on every
    quiet bucket, discarding history nothing was wrong with."""
    sampler = _sampler(_StubBook([]), row_count=512, price_per_row=4)

    column = decode_column(sampler.sample(0))

    assert column.flags & FLAG_NO_MID, "an empty book with no bbo has no mid"
    assert column.price_per_row == 4, (
        f"the header-only frame declares the sampler's quantum, got "
        f"{column.price_per_row}"
    )


def test_the_scale_ref_window_covers_the_row_space_band() -> None:
    """A-D11's window keeps its own copy of the band, in TICK space, so above
    quantum 1 it is a quarter of the band the frame carries. A level the frame
    holds whose size never reaches its own reference renders against a p99 drawn
    from a different set of levels, which is the D555 washout one layer down.

    The BOUNDS move and the POPULATION must not: the pool stays one entry per
    tick, because a p99 over per-tick sizes is the premise DQ2's MAX rests on.
    """
    book = _StubBook(
        [(20_000.0, "BUY", 10), (20_500.0, "BUY", 900)],
        bbo=_BBO(19_999.0, 20_001.0),
    )
    sampler = _sampler(book, row_count=512, price_per_row=4)

    column = decode_column(sampler.sample(0))

    assert (0, 20_500) in column.levels, "the frame carries it, so scale_ref must see it"
    assert column.scale_ref == 900, (
        f"the p99 over both in-band sizes is 900; {column.scale_ref} is the p99 "
        "over the 512 ticks around the mid, which is a quarter of this band"
    )


def test_the_scale_ref_window_starts_at_the_snapped_band_origin() -> None:
    """The arm above pins the window's WIDTH and not where it begins.

    Found by a surviving mutant (C4 M7): putting the pre-D557
    ``mid_tick - row_count // 2`` back here left the whole suite green, because
    that base shifts the window 768 ticks up the band and both of that arm's
    levels sit inside either one. A level below the mid is what separates them.
    """
    book = _StubBook(
        [(19_000.0, "BUY", 900), (20_000.0, "BUY", 10)],
        bbo=_BBO(19_999.0, 20_001.0),
    )
    sampler = _sampler(book, row_count=512, price_per_row=4)

    column = decode_column(sampler.sample(0))

    assert (0, 19_000) in column.levels, "the frame carries it, so scale_ref must see it"
    assert column.scale_ref == 900, (
        f"the p99 over both in-band sizes is 900; {column.scale_ref} is the p99 "
        "over a window starting at the unsnapped mid, which begins 768 ticks "
        "above this band and so drops its bottom 192 rows"
    )


@pytest.mark.parametrize(
    ("state", "bit"),
    [(SeedState.SEEDED, 0), (SeedState.UNCONFIRMED, FLAG_UNCONFIRMED),
     (SeedState.UNSEEDED, FLAG_UNSEEDED)],
)
def test_seed_state_flags(state: SeedState, bit: int) -> None:
    """A-D19, M8. One test per state, and UNSEEDED KEEPS its levels.

    The row_count = 0 render rule of POC D10 is deliberately not applied here:
    this is a storage rule, and discarding the levels the book did hold is
    destructive for no gain. Mutation: set row_count = 0 on UNSEEDED and this
    fails, which is the guard on that divergence.
    """
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0), seed=state)
    column = _by_tier(_emitted(_sampler(book), [0]), 0)[0][0]

    assert column.row_count == 1024
    assert column.levels[(0, 100)] == 4
    if bit:
        assert column.flags & bit
    else:
        assert not column.flags & (FLAG_UNSEEDED | FLAG_UNCONFIRMED)


# No composition test exists, deliberately. B5's ruling deleted it. It is named
# here as absent so a later reader does not add it back believing it was
# forgotten.


# Phase 2 step 2.4a: the ingestion seam.
#
# sample() stamps its returned frame with _bucket_close_ms(now_ms, 0), which
# floors to whole seconds, and emits that same frame to tier 0 on every call.
# At interval_ms=1000 the sample grid and the tier-0 grid coincide, which is
# why part A never sees it. At 50 ms, four consecutive samples return ONE
# distinct epoch_ms between them, and tier 0 takes twenty rows a second all
# claiming the same bucket close, on a live production table part A already
# writes. That is a write-path defect, not a rendering one.
#
# Arm 5 is not in the plan's list of four. The plan says the fix "narrows to
# two lines"; it does not, because _pack_tier's divisor is the tier PERIOD, so
# a tier-0 bucket fed twenty samples would report twenty times the resting
# size. Recorded rather than folded in silently.


def test_live_frame_is_stamped_on_the_sample_grid() -> None:
    """Arm 1. Four samples 50 ms apart return four DISTINCT epoch_ms."""
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book, interval_ms=50)

    base = 1_750_000_000_000
    stamps = [
        decode_column(sampler.sample(base + k * 50)).epoch_ms for k in range(4)
    ]

    assert stamps == [base + 50, base + 100, base + 150, base + 200]


def test_twenty_samples_emit_one_tier_zero_frame() -> None:
    """Arm 2. Tier 0 closes on its own second, not on the sample."""
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book, interval_ms=50)

    out: list[tuple[bytes, int, int]] = []
    base = 1_750_000_000_000
    for k in range(20):
        sampler.sample(base + k * 50, emit=lambda f, ts, t: out.append((f, ts, t)))

    tier0 = _by_tier(out, 0)
    assert len(tier0) == 1
    assert tier0[0][1] == base + 1000
    assert tier0[0][0].source_count == 20


def test_tier_zero_rollup_is_an_average_not_a_sum() -> None:
    """Arm 5, and it is NOT in the plan's four.

    _pack_tier divides by the tier PERIOD, which is 1 for tier 0. Twenty
    samples of a resting 5 would be reported as 100, a twentyfold inflation of
    every wall on the stored column, and nothing in arms 1 to 4 would notice.
    The divisor has to be the number of samples the bucket EXPECTS, which is
    period * (1000 // interval_ms); at 1 Hz that is the period, unchanged.

    GREEN before the fix, for a reason worth naming: today tier 0 emits the
    per-sample encode_column frame directly and never reaches _pack_tier, so
    this reads the FIRST sample rather than a roll-up and sees 5 by accident.
    Its evidence is the mutation after the fix, not this run.
    """
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book, interval_ms=50)

    out: list[tuple[bytes, int, int]] = []
    base = 1_750_000_000_000
    for k in range(20):
        sampler.sample(base + k * 50, emit=lambda f, ts, t: out.append((f, ts, t)))

    assert _by_tier(out, 0)[0][0].levels[(0, 100)] == 5


def test_a_short_tier_zero_bucket_dips_and_is_flagged_partial() -> None:
    """Arm 6, and it is not in the plan's four either.

    Found by mutation, not by reading: leaving FLAG_PARTIAL's threshold at the
    tier PERIOD survived all five arms above. At 1 Hz a tier-0 bucket has one
    expected source and the threshold is unreachable either way, so the bug is
    invisible until the sample grid moves. At 50 ms a bucket that lost three of
    its twenty samples reads sources 17 against a threshold of 1 and is
    reported COMPLETE, which is the exact failure A-D5's divisor exists to
    prevent, one field over.

    The size assertion is the other half of A-D5 and pins the divisor as
    EXPECTED rather than actual: 85 // 20 is 4, a visible dip, where 85 // 17
    is 5 and the dropout has been rescaled into invisibility.
    """
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book, interval_ms=50)

    out: list[tuple[bytes, int, int]] = []
    base = 1_750_000_000_000
    for k in range(20):
        if k in (5, 9, 13):
            continue  # these three samples never happened
        sampler.sample(base + k * 50, emit=lambda f, ts, t: out.append((f, ts, t)))

    tier0 = _by_tier(out, 0)
    assert len(tier0) == 1
    column, ts = tier0[0]
    assert ts == base + 1000
    assert column.source_count == 17
    assert column.flags & FLAG_PARTIAL
    assert column.levels[(0, 100)] == 4


def test_one_hertz_tier_zero_is_unchanged() -> None:
    """Arm 3, the positive control, built from part A's own assertions.

    Copied from test_tier_zero_ts_is_the_bucket_close and
    test_bucket_boundaries_are_epoch_aligned rather than written by loosening
    arm 2 until it admits the old behaviour.
    """
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    emissions = _emitted(_sampler(book), [0, 1, 2])

    tier0 = _by_tier(emissions, 0)
    assert [ts for _, ts in tier0] == [1000, 2000, 3000]
    assert [c.source_count for c, _ in tier0] == [1, 1, 1]
    assert tier0[0][0].levels[(0, 100)] == 5


async def test_run_hands_the_live_frame_to_the_live_callback() -> None:
    """Arm 7. The two grids leave run() through two different callables.

    Phase 2 needs the 50 ms frame on the wire and the 1 s roll-up in the table,
    and sample() already returns one and emits the other. What run() did with
    the return value was DISCARD it, so there was no way out of the clock loop
    for the live half at all. D345 refuses a second sampler on the same book,
    which makes this callback the only seam left.
    """
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    clock = _Clock()
    live: list[bytes] = []
    stored: list[tuple[bytes, int, int]] = []

    async def sleep(seconds: float) -> None:
        if len(clock.slept) >= 5:
            raise _StopRun
        clock.slept.append(seconds)
        clock.now += seconds

    sampler = _sampler(
        book,
        interval_ms=50,
        monotonic=clock.monotonic,
        sleep=sleep,
        epoch_ms=lambda: 1_750_000_000_000,
    )

    with pytest.raises(_StopRun):
        await sampler.run(
            lambda f, ts, t: stored.append((f, ts, t)), live=live.append
        )

    # run() anchors its grid to the next whole interval, so the first sample
    # instant is 1_750_000_000_050, and each frame carries the CLOSE of the
    # interval its instant opens: A-D26, the same convention the 1 Hz path
    # already uses, where a sample at t=0 is stamped 1000.
    first_instant = 1_750_000_000_050
    assert [decode_column(f).epoch_ms for f in live] == [
        first_instant + (k + 1) * 50 for k in range(5)
    ]
    # And none of them reached the store: 250 ms closes no tier-0 bucket.
    assert stored == []


async def test_run_feeds_live_with_no_store_emit_at_all() -> None:
    """Arm 8. Live-only is a supported mode, so ``emit`` has to be optional.

    D345 turns the store and the wire on with two separate settings, because
    cadence and audience are different questions. The POC runs the 50 ms tail
    on NQ with the store off, and a required ``emit`` makes that unreachable.
    """
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    clock = _Clock()
    live: list[bytes] = []

    async def sleep(seconds: float) -> None:
        if len(clock.slept) >= 2:
            raise _StopRun
        clock.slept.append(seconds)
        clock.now += seconds

    sampler = _sampler(
        book,
        interval_ms=50,
        monotonic=clock.monotonic,
        sleep=sleep,
        epoch_ms=lambda: 1_750_000_000_000,
    )

    with pytest.raises(_StopRun):
        await sampler.run(live=live.append)

    assert len(live) == 2


class _CountingBook(_StubBook):
    """A book that records how many times the sampler walked it."""

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.walks = 0

    def get_resting_levels(self):
        self.walks += 1
        return super().get_resting_levels()


def _gated_sampler(book: _CountingBook, sleeps: int = 4):
    """A 50 ms sampler on a hand-driven clock that stops after ``sleeps``."""
    clock = _Clock()

    async def sleep(seconds: float) -> None:
        if len(clock.slept) >= sleeps:
            raise _StopRun
        clock.slept.append(seconds)
        clock.now += seconds

    return _sampler(
        book,
        interval_ms=50,
        monotonic=clock.monotonic,
        sleep=sleep,
        epoch_ms=lambda: 1_750_000_000_000,
    )


async def test_run_skips_the_book_walk_when_nothing_is_listening() -> None:
    """B2. D23's gate has to sit where the plan's deploy argument assumes it is.

    The plan justifies shipping the Python image before the frontend with
    "a Python image carrying HEAT_COLUMN with no client to subscribe emits
    nothing, because D23 gates the loop on a subscriber, so that half-landed
    state is inert" (docs/heatmap-poc-plan.md:2585-2587). That was false.
    D23's gate is at broadcast_heat_column and skips only the per-client
    fan-out, so main.py:2075-2077 says in its own comment that the book walk
    happens either way. At 50 ms that is twenty walks a second buying zero
    delivered frames, and nothing in frontend/ subscribes to HEAT_COLUMN until
    Phase 3.5.
    """
    book = _CountingBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    sampler = _gated_sampler(book)
    live: list[bytes] = []

    with pytest.raises(_StopRun):
        await sampler.run(live=live.append, live_wanted=lambda: False)

    assert book.walks == 0, (
        f"the book was walked {book.walks} times with no subscriber; the plan's "
        "deploy-order argument requires this state to be inert"
    )
    assert live == []


async def test_run_still_samples_once_a_subscriber_arrives() -> None:
    """B2's positive control. The gate must not be a permanent off switch.

    Without this arm the fix above is satisfied by never sampling at all, which
    is the failure mode a one-sided gate test cannot see.
    """
    book = _CountingBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    sampler = _gated_sampler(book)
    live: list[bytes] = []

    with pytest.raises(_StopRun):
        await sampler.run(live=live.append, live_wanted=lambda: True)

    assert book.walks == 4
    assert len(live) == 4


async def test_a_subscriber_arriving_mid_run_resumes_on_the_shared_grid() -> None:
    """Re-review codex MAJOR 2, a test gap of N9's exact shape.

    The two arms above hold the gate CONSTANT, false and then true. Neither one
    moves it, so a mutant that reads ``live_wanted`` once before the loop and
    caches the answer satisfies both and survives the whole suite. Measured
    before this arm was written: applied at `0f1ae357` in a detached worktree,
    the capture-once mutant passed 392 tests across `tests/heatmap` and
    `tests/websocket`.

    ``sampler.py:268-271`` says the gate is asked PER SLOT precisely because a
    subscriber can arrive and leave while the loop runs, and until this arm that
    sentence was load-bearing in prose only.

    The second assertion is the one worth having. The slot index advances ABOVE
    the gate, so a sampler that resumes must land on the grid the clock would
    have given it anyway rather than re-anchoring to whenever somebody
    connected. Skipped slots are therefore a HOLE and not a SHIFT, which is the
    same convention A-D23 applies to a stall.
    """
    book = _CountingBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    clock = _Clock()
    subscribed = {"now": False}

    async def sleep(seconds: float) -> None:
        if len(clock.slept) >= 5:
            raise _StopRun
        clock.slept.append(seconds)
        clock.now += seconds
        # The subscriber arrives DURING the run, once two slots have already
        # been skipped. Slot k is taken immediately after sleep number k + 1.
        if len(clock.slept) == 3:
            subscribed["now"] = True

    sampler = _sampler(
        book,
        interval_ms=50,
        monotonic=clock.monotonic,
        sleep=sleep,
        epoch_ms=lambda: 1_750_000_000_000,
    )
    live: list[bytes] = []

    with pytest.raises(_StopRun):
        await sampler.run(live=live.append, live_wanted=lambda: subscribed["now"])

    assert book.walks == 3, "slots 0 and 1 skipped, then 2, 3 and 4 walked"
    assert len(live) == 3

    # A-D26: a column is stamped with its slot's CLOSE, not with the instant the
    # slot was taken, so slot k reads first_ms + (k + 1) * 50. Slots 2, 3 and 4
    # are the ones that survived the gate.
    first_ms = 1_750_000_000_050
    assert [decode_column(f).epoch_ms for f in live] == [
        first_ms + (k + 1) * 50 for k in (2, 3, 4)
    ], "the resumed sampler stayed on the absolute grid instead of re-anchoring"


class _DivergingBook(_StubBook):
    """Carries all four surfaces this arm needs on one object.

    The sampler wants ``get_resting_levels``/``get_bbo``/``seed_state``; the
    monitor wants ``get_bbo``/``best_bid_ask``. ``disagreeing`` is the tape.
    """

    def __init__(self) -> None:
        super().__init__([(100.0, "BUY", 5)], bbo=_BBO(100.0, 101.0))
        self.disagreeing = True

    def best_bid_ask(self) -> tuple[float | None, float | None]:
        return (99.9 if self.disagreeing else 100.0, 101.0)


async def test_the_subscriber_gate_does_not_freeze_the_divergence_monitor() -> None:
    """Re-review opus F1, a defect B2's own gate introduced.

    ``BboDivergenceMonitor.check`` IS the sampler's ``extra_flags``
    (``main.py:2054-2063``), so it is polled once per SAMPLED slot and from
    nowhere else. B2's gate skips ``sample()``, which skips ``check()`` with it,
    and ``_end_episode`` - the only thing that clears ``_since_ms`` - lives
    inside ``check()``. So while nobody is subscribed the monitor is frozen
    mid-episode, and on the next subscribe it measures a fresh disagreement
    against a timestamp that can be hours old.

    Two arms, identical tape, identical clock. The ONLY difference is whether
    anybody was subscribed for the middle slots. The disagreement on the last
    slot is 0 ms old, so the correct answer is "no flag" in BOTH arms, and the
    dwell exists precisely to separate that from the one real event on record,
    a 51,750.8 ms book drift.

    This was dormant when the leg filed it, because nothing subscribed to
    HEAT_COLUMN until Step 3.5. D357 pulled that subscription into Phase 2, so
    it lands live in the same fix set and is fixed here rather than deferred.
    """
    gap_start, last = 2, 6

    async def arm(gated: bool) -> tuple[bool | None, int]:
        book = _DivergingBook()
        clock = _Clock()
        monitor = BboDivergenceMonitor(book, monotonic=clock.monotonic, dwell_ms=100)
        slot = {"k": -1}
        frames: dict[int, bytes] = {}

        async def sleep(seconds: float) -> None:
            if slot["k"] >= last:
                raise _StopRun
            clock.slept.append(seconds)
            clock.now += seconds
            slot["k"] += 1
            # Disagree on slots 0, 1 and `last`; agree on everything between,
            # so the first episode is genuinely over before the gap ends.
            book.disagreeing = slot["k"] in (0, 1, last)

        sampler = _sampler(
            book,
            interval_ms=50,
            monotonic=clock.monotonic,
            sleep=sleep,
            epoch_ms=lambda: 1_750_000_000_000,
            extra_flags=monitor.check,
        )

        def live(frame: bytes) -> None:
            frames[slot["k"]] = frame

        def live_wanted() -> bool:
            if not gated:
                return True
            return not (gap_start <= slot["k"] < last)

        with pytest.raises(_StopRun):
            await sampler.run(live=live, live_wanted=live_wanted)

        final = frames.get(last)
        flagged = None if final is None else bool(decode_column(final).flags & FLAG_DIVERGED)
        return flagged, monitor.firings

    control_flag, control_firings = await arm(gated=False)
    gated_flag, gated_firings = await arm(gated=True)

    # The control has to reach the last slot at all, or both arms agree on None
    # and the comparison below passes by observing nothing.
    assert control_flag is False, "the control saw a 0 ms-old disagreement and did not flag"
    assert control_firings == 0

    assert gated_flag is False, "a subscriber gap must not manufacture a DIVERGED column"
    assert gated_firings == 0, "nor count a firing that never happened"


async def test_a_raising_extra_flags_does_not_end_the_run_on_a_skipped_slot(caplog) -> None:
    """The pin for where F1's poll was PUT, which the arm above cannot see.

    That arm proves the poll happens. It cannot tell the poll inside N4's
    containment from the same poll two lines above it, because its monitor
    never raises. The placement is the half that matters operationally: the
    skipped path now calls out to a collaborator, nothing restarts this task
    (``main.py`` attaches ``log_background_task_exception``, which records the
    death and stops), so an escape here leaves every dashboard dark until the
    next deploy. An unpinnable guard rots, and this one would rot back into the
    exact defect N4 exists to prevent.

    The book-walk assertion is the second half. Containment must not be bought
    by falling through into ``sample()``, which would hand B2's saving back.
    """
    book = _CountingBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    clock = _Clock()
    polls = {"n": 0}

    def extra_flags() -> int:
        polls["n"] += 1
        raise RuntimeError("the divergence monitor blew up")

    async def sleep(seconds: float) -> None:
        if len(clock.slept) >= 4:
            raise _StopRun
        clock.slept.append(seconds)
        clock.now += seconds

    sampler = _sampler(
        book,
        interval_ms=50,
        monotonic=clock.monotonic,
        sleep=sleep,
        epoch_ms=lambda: 1_750_000_000_000,
        extra_flags=extra_flags,
    )

    with caplog.at_level(logging.ERROR, logger="booksmart.heatmap.sampler"):
        with pytest.raises(_StopRun):
            await sampler.run(live=lambda frame: None, live_wanted=lambda: False)

    assert polls["n"] == 4, (
        f"the run ended after {polls['n']} polls; a raising monitor took the "
        "sampler down with it instead of costing one slot"
    )
    assert book.walks == 0, "and containment must not be bought by dropping B2's gate"
    tracebacks = [r for r in caplog.records if r.exc_info is not None]
    assert len(tracebacks) == 1, "one traceback, then the count, per N4's second half"


async def test_a_skipped_slot_is_clean_when_no_monitor_is_wired(caplog) -> None:
    """``extra_flags`` is optional, so F1's poll needs its None guard pinned.

    Found by mutation: dropping the guard leaves the poll on a path that now
    runs for every skipped slot, and the ``TypeError`` lands inside N4's
    containment, so the sampler survives and nothing fails. What it costs is
    the instrument. Every skipped slot counts as a failed slot and the one
    traceback N4 allows is spent on a typo, so the next real failure recovers
    silently and the log names the wrong thing. That is invisible to every
    other arm here, because they all wire a monitor.

    ``_gated_sampler`` wires none, which is what GC and ES run.
    """
    book = _CountingBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    sampler = _gated_sampler(book)

    with caplog.at_level(logging.ERROR, logger="booksmart.heatmap.sampler"):
        with pytest.raises(_StopRun):
            await sampler.run(live=lambda frame: None, live_wanted=lambda: False)

    tracebacks = [r for r in caplog.records if r.exc_info is not None]
    assert not tracebacks, (
        f"skipping a slot with no monitor logged {len(tracebacks)} tracebacks and "
        "burned N4's one-traceback budget on a slot that did nothing"
    )
    assert book.walks == 0


async def test_the_re_anchor_tells_the_monitor_the_slot_was_never_observed() -> None:
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    clock = _Clock()
    spy = {"n": 0}

    def on_missed_observation() -> None:
        spy["n"] += 1

    async def sleep(seconds: float) -> None:
        if len(clock.slept) >= 4:
            raise _StopRun
        clock.slept.append(seconds)
        clock.now += seconds + 1.0

    sampler = _sampler(
        book,
        interval_ms=50,
        monotonic=clock.monotonic,
        sleep=sleep,
        epoch_ms=clock.epoch_ms,
        on_missed_observation=on_missed_observation,
    )

    with pytest.raises(_StopRun):
        await sampler.run()

    assert spy["n"] >= 1
    assert sampler.resyncs == 0


async def test_a_resync_tells_the_monitor_the_slot_was_never_observed() -> None:
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    clock = _Clock()
    spy = {"n": 0}
    jump = {"ms": 0}

    def on_missed_observation() -> None:
        spy["n"] += 1

    def epoch_ms() -> int:
        return clock.epoch_ms() + jump["ms"]

    async def sleep(seconds: float) -> None:
        if len(clock.slept) >= 5:
            raise _StopRun
        clock.slept.append(seconds)
        clock.now += seconds
        if len(clock.slept) == 1:
            jump["ms"] = 5000

    sampler = _sampler(
        book,
        interval_ms=50,
        monotonic=clock.monotonic,
        sleep=sleep,
        epoch_ms=epoch_ms,
        on_missed_observation=on_missed_observation,
    )

    with pytest.raises(_StopRun):
        await sampler.run()

    assert spy["n"] >= 1
    assert sampler.resyncs >= 1


async def test_a_failed_slot_tells_the_monitor_the_slot_was_never_observed() -> None:
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    clock = _Clock()
    spy = {"n": 0}

    def on_missed_observation() -> None:
        spy["n"] += 1

    async def sleep(seconds: float) -> None:
        if len(clock.slept) >= 4:
            raise _StopRun
        clock.slept.append(seconds)
        clock.now += seconds

    def live(frame: bytes) -> None:
        raise RuntimeError("the wire is gone")

    sampler = _sampler(
        book,
        interval_ms=50,
        monotonic=clock.monotonic,
        sleep=sleep,
        epoch_ms=lambda: 1_750_000_000_000,
        on_missed_observation=on_missed_observation,
    )

    with pytest.raises(_StopRun):
        await sampler.run(live=live)

    assert spy["n"] >= 1
    assert sampler.failed_slots >= 1


async def test_a_late_but_taken_slot_is_not_a_missed_observation() -> None:
    book = _DivergingBook()
    clock = _Clock()
    monitor = BboDivergenceMonitor(book, monotonic=clock.monotonic, dwell_ms=100)
    spy = {"n": 0}

    def on_missed_observation() -> None:
        spy["n"] += 1

    async def sleep(seconds: float) -> None:
        if len(clock.slept) >= 5:
            raise _StopRun
        clock.slept.append(seconds)
        clock.now += seconds + 0.001

    sampler = _sampler(
        book,
        interval_ms=50,
        monotonic=clock.monotonic,
        sleep=sleep,
        epoch_ms=clock.epoch_ms,
        extra_flags=monitor.check,
        on_missed_observation=on_missed_observation,
    )
    frames: list[bytes] = []

    def live(frame: bytes) -> None:
        frames.append(frame)
        if len(frames) == 1:
            # One-off, 1.5 periods: the next slot is late but still taken. A
            # constant jump accumulates instead, because the late branch does
            # not sleep, and it reaches the re-anchor by the third frame.
            clock.now += 0.075

    with pytest.raises(_StopRun):
        await sampler.run(live=live)

    assert decode_column(frames[-1]).flags & FLAG_DIVERGED
    assert spy["n"] == 0
    assert sampler.resyncs == 0


async def test_the_store_path_is_not_gated_on_a_wire_subscriber() -> None:
    """B2's second control, and the one that decides the shape of the fix.

    D345 puts the store and the wire behind separate settings, so a gate
    written as "no subscriber means no sample" would silently stop persisting
    heatmap_columns on GC and ES, which run with live None and a writer
    attached. The subscriber question governs the WIRE arm only.
    """
    book = _CountingBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    sampler = _gated_sampler(book)
    stored: list[tuple[bytes, int, int]] = []

    with pytest.raises(_StopRun):
        await sampler.run(
            lambda f, ts, tier: stored.append((f, ts, tier)),
            live_wanted=lambda: False,
        )

    assert book.walks == 4, "the store arm samples whatever the wire arm wants"


def test_the_live_frame_is_never_handed_to_the_store_emit() -> None:
    """Arm 4. A 50 ms sampler yields no tier-0 row per sample."""
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book, interval_ms=50)

    out: list[tuple[bytes, int, int]] = []
    base = 1_750_000_000_000
    for k in range(4):
        sampler.sample(base + k * 50, emit=lambda f, ts, t: out.append((f, ts, t)))

    assert _by_tier(out, 0) == []


# Re-review opus F6. N4 bought the stream's survival with the stream's
# visibility, and the three arms below are the three ways that shows up. Its
# containment logs ONE traceback and then counts, and reports the count only on
# RECOVERY, so a sampler that fails every slot recovers never and that single
# traceback is the whole record for the life of the process. It also took
# A-D32's shutdown report with it: before N4 the exception ended the task and
# _stop_sampler logged it, and after N4 the task carries no exception at all.


def _failing_sampler(slots: int, book: _StubBook | None = None):
    """A 50 ms sampler whose wire is dead, stopping after ``slots`` sleeps."""
    clock = _Clock()

    async def sleep(seconds: float) -> None:
        if len(clock.slept) >= slots:
            raise _StopRun
        clock.slept.append(seconds)
        clock.now += seconds

    return _sampler(
        book if book is not None else _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0)),
        interval_ms=50,
        monotonic=clock.monotonic,
        sleep=sleep,
        epoch_ms=lambda: 1_750_000_000_000,
    )


def _mixed_tape():
    """Five slots, failing on 1, 2 and 5, so the total is 3 and the streak is 1.

    The two numbers have to DIFFER at the end, or nothing can tell which one is
    being reported. Mutation found both places that mattered.
    """
    calls = {"n": 0}

    def live(frame: bytes) -> None:
        calls["n"] += 1
        if calls["n"] in (1, 2, 5):
            raise RuntimeError("the wire is gone")

    return _failing_sampler(5), live


async def test_the_failed_slot_count_is_cumulative_and_readable() -> None:
    """F6, first of three: the count exists only as a local that resets.

    N4's counter is a local inside ``run()`` and is zeroed on every recovery, so
    nothing outside the loop can read it and a sampler that fails once a minute
    all day reports zero forever. A producer's health has to be readable from
    the object, the way ``BboDivergenceMonitor`` exposes ``firings``.

    ⚠️ **The tape has failures on BOTH sides of the recovery, and mutation is
    what said so.** The first draft failed twice and then recovered, which makes
    the total and the streak-at-its-peak the same number, so a mutant that only
    tracks the streak passed. Two numbers that happen to be equal in the
    scenario cannot tell which one the code reports.
    """
    sampler, live = _mixed_tape()

    with pytest.raises(_StopRun):
        await sampler.run(live=live)

    assert sampler.failed_slots == 3, "the total has to survive the recovery that clears the streak"


async def test_a_permanently_failing_slot_re_logs_on_a_bound(caplog) -> None:
    """F6, second of three: log-once is unbounded silence when nothing recovers.

    One traceback then a count is right for a transient. For a failure that
    never clears there is no recovery line either, so the process emits exactly
    one record at the moment it breaks and nothing afterwards, however many
    hours it runs. Whoever opens the log an hour later finds nothing at all.

    The bound is 1,200 consecutive failed slots, which is one traceback a minute
    at 50 ms and one every twenty at 1 Hz. The assertion is an identity rather
    than a ceiling: 1 satisfies "not a flood" and is the defect, and 2,500
    satisfies "at least one" and is the flood.
    """
    def live(frame: bytes) -> None:
        raise RuntimeError("the wire is gone")

    sampler = _failing_sampler(2500)

    with caplog.at_level(logging.ERROR, logger="booksmart.heatmap.sampler"):
        with pytest.raises(_StopRun):
            await sampler.run(live=live)

    tracebacks = [r for r in caplog.records if r.exc_info is not None]
    assert len(tracebacks) == 3, (
        f"2,500 consecutive failed slots produced {len(tracebacks)} tracebacks; "
        "expected one at the break and one per 1,200 after it"
    )


async def test_a_sampler_that_stops_after_failures_says_so(caplog) -> None:
    """F6, third of three: A-D32's shutdown report, restored where it can fire.

    Before N4 an exception ended the task and ``_stop_sampler`` logged
    ``heatmap.sampler_shutdown_failed``. After N4 the task carries no exception,
    so that branch is unreachable for the failure mode it was written for and
    shutdown is silent about a heatmap that produced nothing all session.

    Reported from ``run()``'s own finally rather than by threading the sampler
    through ``main()`` into ``_stop_sampler``: cancellation is what shutdown
    does to this task, the finally sees it, and it needs no signature to change
    in a function no test can call.

    ⚠️ **Same tape as the count arm, for the same reason mutation gave.** With
    every slot failing, the session total and the open streak are one number,
    and a report that prints the streak twice reads identically. Here they are
    3 and 1.
    """
    sampler, live = _mixed_tape()

    with caplog.at_level(logging.WARNING, logger="booksmart.heatmap.sampler"):
        with pytest.raises(_StopRun):
            await sampler.run(live=live)

    stopping = [r for r in caplog.records if "stopping" in r.getMessage()]
    assert len(stopping) == 1, "a sampler that produced nothing all session must say so on the way out"
    assert stopping[0].getMessage() == (
        "heatmap sampler stopping after 3 failed slots, 1 consecutive"
    ), "the report carries the SESSION TOTAL, not whichever streak happened to be open"


# The interval guard, council minors N1 and N2. One guard because it is one
# typo: the value reaches the sampler from .env.prod through
# HEATMAP_SAMPLE_INTERVAL_MS, which is the delayed-action live path (D305), so
# the edit sits inert for as long as the containers happen to live and then
# fires on the next recreate, in a different session from the one that wrote
# it. Both failures below are therefore separated from their cause by an
# unbounded gap, which is what makes an unvalidated int worth four tests.


def test_a_zero_interval_is_refused_rather_than_divided_by() -> None:
    """N1. ``1000 // 0`` at construct, which crash-loops the whole product.

    ``_start_column_sampler`` builds the sampler synchronously inside ``main()``
    and nothing wraps that call, so the ZeroDivisionError takes down the product
    rather than the heatmap. A watchdog container runs here, so it takes it down
    repeatedly.
    """
    book = _StubBook([(100.0, "BUY", 5)])

    with pytest.raises(ValueError, match="HEATMAP_SAMPLE_INTERVAL_MS"):
        _sampler(book, interval_ms=0)


def test_a_negative_interval_is_refused_rather_than_clamped() -> None:
    """N1, the half that does not crash, which is the worse half.

    ``max(1, 1000 // -50)`` is 1, so a negative interval constructs, claims one
    sample a second, and rolls the store up by a divisor twenty times too
    small. Same typo as the zero and it fails silently instead.
    """
    book = _StubBook([(100.0, "BUY", 5)])

    with pytest.raises(ValueError, match="HEATMAP_SAMPLE_INTERVAL_MS"):
        _sampler(book, interval_ms=-50)


def test_an_interval_that_does_not_divide_a_second_is_refused() -> None:
    """N2. ``_pack_tier`` divides by ``period * (1000 // interval_ms)``.

    That divisor is the true sample count only when the interval divides a
    second exactly. At 300 ms it is 3 where 3.33 samples arrive, so every stored
    size overstates by up to a third and FLAG_PARTIAL never sets, because
    ``sources`` always reaches the too-small expected count. At 1500 ms it is 1
    where two thirds of a sample arrives, so sizes understate and PARTIAL sets
    on every bucket instead.

    Neither is a crash. It is a data corruption that would be found in the store
    months later, with nothing in the rows recording which interval wrote them.
    """
    book = _StubBook([(100.0, "BUY", 5)])

    for interval_ms in (7, 300, 1500, 2000):
        with pytest.raises(ValueError, match="HEATMAP_SAMPLE_INTERVAL_MS"):
            _sampler(book, interval_ms=interval_ms)


def test_every_interval_the_product_can_run_is_still_accepted() -> None:
    """The control, and it carries the divisor rather than only constructing.

    1000 is the Settings default and 50 is the POC's live tail, so a guard that
    rejected either would be caught here. The rest are the other divisors of a
    second, admitted by construction rather than by a list.
    """
    book = _StubBook([(100.0, "BUY", 5)])

    for interval_ms in (1, 10, 20, 25, 50, 100, 200, 250, 500, 1000):
        sampler = _sampler(book, interval_ms=interval_ms)
        assert sampler._samples_per_second == 1000 // interval_ms


# Slot containment, council minor N4. run()'s ``while True`` wraps nothing, so
# one exception out of sample(), live() or emit() ends the loop for good.
# Nothing restarts it: main.py attaches log_background_task_exception, which
# records the death and stops there. The precedent for containing it is
# _drain_client_queue, which already catches per send rather than letting one
# bad client end the fan-out.


async def test_one_bad_wire_slot_does_not_end_the_column_stream(caplog) -> None:
    """N4, the ``live`` half, and the shape is not hypothetical.

    Council gate N7 was a KeyError raised out of ``broadcast_heat_column``. That
    is the callable passed as ``live`` here, so before N7 was fixed a single
    departing client would have taken the column stream down for the life of the
    process and left every dashboard dark until the next deploy. KeyError and
    not some tidier exception for that reason, which also pins the catch wide
    enough to hold the failure the council was actually pointing at.
    """
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    clock = _Clock()
    delivered: list[bytes] = []
    calls = 0

    def live(frame: bytes) -> None:
        nonlocal calls
        calls += 1
        if calls == 1:
            raise KeyError("this client is already forgotten")
        delivered.append(frame)

    async def sleep(seconds: float) -> None:
        if len(clock.slept) >= 5:
            raise _StopRun
        clock.slept.append(seconds)
        clock.now += seconds

    sampler = _sampler(
        book,
        interval_ms=50,
        monotonic=clock.monotonic,
        sleep=sleep,
        epoch_ms=lambda: 1_750_000_000_000,
    )

    with caplog.at_level(logging.WARNING, logger="booksmart.heatmap.sampler"):
        with pytest.raises(_StopRun):
            await sampler.run(live=live)

    assert calls == 5, "every slot after the bad one still reached the wire"
    assert len(delivered) == 4

    # Recovery is announced once, not once per healthy slot afterwards. The
    # counter has to be cleared for that, and without this the failure to clear
    # it is the same log flood as N4's own, arriving on the way back up.
    recoveries = [r for r in caplog.records if "recovered" in r.getMessage()]
    assert len(recoveries) == 1, (
        f"four healthy slots announced recovery {len(recoveries)} times"
    )
    assert "1 failed" in recoveries[0].getMessage(), "and it carries the count"

    # And the grid did not re-anchor around the loss. The frames that survived
    # carry the instants the clock would have given them anyway, so a failed
    # slot is a hole rather than a shift, which is the same convention A-D23
    # already applies to a stall.
    first_instant = 1_750_000_000_050
    assert [decode_column(f).epoch_ms for f in delivered] == [
        first_instant + (k + 1) * 50 for k in range(1, 5)
    ]


async def test_one_bad_store_slot_does_not_end_the_column_stream() -> None:
    """N4, the ``emit`` half. A full BatchWriter queue is the live shape.

    Driven at 1000 ms, where every slot closes a tier-0 bucket, so the failure
    lands inside sample() rather than after it.

    Asserted against a control run of the same length rather than against a
    hardcoded list, because the interesting claim is about the failure and not
    about the timestamps. What it shows is stronger than survival: the two
    sequences are IDENTICAL, so the failed slot cost the store nothing at all.
    That is not luck. The raise happens inside ``_accumulate`` before the bucket
    is reset, so the following slot closes the same bucket and emits the row the
    failed one owed, still stamped with its own close.

    Note the limit of that, since it is a property of where this failure lands
    rather than a guarantee of the containment: a raise from ``live``, which is
    after sample() returns, leaves the reset already done and the row already
    banked, so nothing is owed there either.
    """

    async def drive(fail_first: bool) -> tuple[int, list[tuple[int, int]]]:
        book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
        clock = _Clock()
        seen: list[tuple[int, int]] = []
        calls = 0

        def emit(frame: bytes, ts_ms: int, tier: int) -> None:
            nonlocal calls
            calls += 1
            if fail_first and calls == 1:
                raise RuntimeError("the writer queue is full")
            seen.append((tier, ts_ms))

        async def sleep(seconds: float) -> None:
            if len(clock.slept) >= 4:
                raise _StopRun
            clock.slept.append(seconds)
            clock.now += seconds

        sampler = _sampler(
            book,
            interval_ms=1000,
            monotonic=clock.monotonic,
            sleep=sleep,
            epoch_ms=clock.epoch_ms,
        )
        with pytest.raises(_StopRun):
            await sampler.run(emit)
        return calls, seen

    clean_calls, clean = await drive(fail_first=False)
    failed_calls, survived = await drive(fail_first=True)

    # The control has to have something to lose, or the comparison below passes
    # on two empty lists.
    assert len(clean) >= 4, "the control run reached the store at all"
    assert survived == clean, "the store saw the same rows through the failure"
    assert failed_calls == clean_calls + 1, "one extra call, which is the retry"


def test_a_failing_tier_does_not_cost_the_other_tiers_their_slot() -> None:
    """Re-review codex MAJOR 1: a defect N4's own containment introduced.

    ``_accumulate`` walks the tiers in ONE loop and calls ``emit`` from inside
    it, so a tier-0 store callback that raises leaves the loop before tiers 1
    to 4 have ingested the slot at all. Before N4 that killed the sampler,
    which is worse for liveness and BETTER for the store, because a dead
    sampler writes nothing rather than writing a number that is quietly wrong.
    N4 turned a loud failure into a short row nobody can see.

    The existing arm above cannot catch this, and the reason is worth keeping:
    it records ``(tier, ts_ms)``, and that pair IS identical through the
    failure, because the retry re-emits the same bucket at the same close. What
    the slot costs is inside the frame. So this arm DECODES, and checks the
    three things that move independently of each other - the source count, the
    PARTIAL flag, and the level sum, which is divided by a fixed divisor and so
    reads low when a source is missing.
    """

    def drive(fail_first: bool) -> tuple[int, list[tuple[int, int, bool, int]]]:
        book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
        sampler = _sampler(book, interval_ms=1000)
        calls = 0
        rows: list[tuple[int, int, bool, int]] = []

        def emit(frame: bytes, ts_ms: int, tier: int) -> None:
            nonlocal calls
            calls += 1
            if fail_first and calls == 1:
                raise RuntimeError("the writer queue is full")
            if tier != 1:
                return
            column = decode_column(frame)
            rows.append(
                (
                    ts_ms,
                    column.source_count,
                    bool(column.flags & FLAG_PARTIAL),
                    sum(column.levels.values()),
                )
            )

        for now_ms in (0, 1000, 2000, 3000):
            # run()'s N4 containment, reproduced at the seam it protects. The
            # point of the finding is that the caller CANNOT tell these apart,
            # so the test must swallow it exactly as run() does.
            try:
                sampler.sample(now_ms, emit=emit)
            except RuntimeError:
                pass
        return calls, rows

    clean_calls, clean = drive(fail_first=False)
    failed_calls, failed = drive(fail_first=True)

    # The positive control states its own numbers rather than being derived by
    # loosening the failing arm, so it cannot quietly agree with the defect.
    # Four one-second slots close tier 1's first four-second bucket exactly.
    assert clean == [(4000, 4, False, 5)], "the control closed a FULL tier-1 bucket"

    assert failed == clean, "tier 1 keeps every source through tier 0's failure"
    assert failed_calls == clean_calls + 1, "one extra call, which is tier 0's retry"


def test_two_failing_tiers_surface_the_first_failure_and_not_the_last() -> None:
    """The other half of MAJOR 1's fix, and the reason it is a guard at all.

    Isolating the tiers means more than one of them can fail in a single slot,
    and only one exception can leave ``_accumulate``. It is the FIRST, so the
    traceback N4 logs names the tier that failed first rather than whichever
    happened to be last in the ladder.

    Without an arm here ``if first_failure is None`` is a condition no test can
    tell from ``first_failure = exc``, and an unpinnable guard is a guard that
    rots. The two exceptions carry different messages so the assert reads the
    identity rather than the type.
    """
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book, interval_ms=1000)

    def emit(frame: bytes, ts_ms: int, tier: int) -> None:
        # Slot 0 closes tier 0 alone, so drive to a slot where several tiers
        # close together and fail two of them. TIER_SECONDS is (1, 4, ...), so
        # now_ms = 3000 closes tier 0 and tier 1 in the same call.
        if tier in (0, 1):
            raise RuntimeError(f"tier {tier} store failed")

    for now_ms in (0, 1000, 2000):
        with pytest.raises(RuntimeError):
            sampler.sample(now_ms, emit=emit)

    with pytest.raises(RuntimeError, match="tier 0 store failed"):
        sampler.sample(3000, emit=emit)


async def test_a_slot_that_fails_every_time_logs_once_and_not_per_slot(caplog) -> None:
    """N4's second half, and it is the reason the containment carries a counter.

    A persistent failure at 50 ms is twenty tracebacks a second, forever. Docker
    rotates this log, so that does not fill a disk: it destroys every other line
    in the window, which is worse, because it takes out the evidence needed to
    diagnose the thing doing it. One traceback and then a count is what a
    diagnosis actually needs.
    """
    book = _StubBook([(100.0, "BUY", 5)], bbo=_BBO(100.0, 100.0))
    clock = _Clock()

    def live(frame: bytes) -> None:
        raise RuntimeError("the wire is gone")

    async def sleep(seconds: float) -> None:
        if len(clock.slept) >= 20:
            raise _StopRun
        clock.slept.append(seconds)
        clock.now += seconds

    sampler = _sampler(
        book,
        interval_ms=50,
        monotonic=clock.monotonic,
        sleep=sleep,
        epoch_ms=lambda: 1_750_000_000_000,
    )

    with caplog.at_level(logging.ERROR, logger="booksmart.heatmap.sampler"):
        with pytest.raises(_StopRun):
            await sampler.run(live=live)

    tracebacks = [r for r in caplog.records if r.exc_info is not None]
    assert len(tracebacks) == 1, (
        f"twenty failed slots produced {len(tracebacks)} tracebacks; a persistent "
        "failure at 50 ms would bury every other line in the log"
    )

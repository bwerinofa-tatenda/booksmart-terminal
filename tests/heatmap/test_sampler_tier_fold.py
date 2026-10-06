"""The tiers above tier 0 at a 50 ms cadence, read off the rows they emit.

At 50 ms a second holds twenty samples, so a tier-1 bucket expects eighty and a
tier-2 bucket three hundred and twenty. Every arm drives ``sample`` on the 50 ms
grid and asserts on the decoded rows alone: which sample emitted a row, its
close stamp, its source count, its PARTIAL bit, and the mean size it carries.
"""

from __future__ import annotations

import pytest

from booksmart.feeds.rithmic.order_book import SeedState
from booksmart.heatmap.column import (
    FLAG_DIVERGED,
    FLAG_PARTIAL,
    FLAG_UNCONFIRMED,
    FLAG_UNSEEDED,
    decode_column,
)
from booksmart.heatmap.sampler import ColumnSampler

_STEP_MS = 50
_PER_SECOND = 1000 // _STEP_MS


class _BBO:
    def __init__(self, bid: float, ask: float) -> None:
        self.bid = bid
        self.ask = ask


class _Book:
    """One bid level at price 100 whose size the test sets, and a settable BBO."""

    def __init__(self, size: int = 10) -> None:
        self.size = size
        self.bbo = _BBO(100.0, 100.0)
        self.seed = SeedState.SEEDED

    def get_resting_levels(self) -> list[tuple[float, str, int, float]]:
        return [(100.0, "BUY", self.size, 0.0)]

    def get_bbo(self) -> _BBO:
        return self.bbo

    def seed_state(self, now_mono: float | None = None) -> SeedState:
        return self.seed


class _Rows:
    """Collects every emission with the sample that produced it."""

    def __init__(self) -> None:
        self.now_ms = -1
        self.seen: list[tuple[int, int, int, bytes]] = []

    def emit(self, frame: bytes, ts_ms: int, tier: int) -> None:
        self.seen.append((self.now_ms, ts_ms, tier, frame))

    def tier(self, tier: int) -> list[tuple[int, int, int, bool, int | None]]:
        """(sample ms, close ms, source count, PARTIAL, size at price 100)."""
        out = []
        for now_ms, ts_ms, k, frame in self.seen:
            if k != tier:
                continue
            column = decode_column(frame)
            out.append(
                (
                    now_ms,
                    ts_ms,
                    column.source_count,
                    bool(column.flags & FLAG_PARTIAL),
                    column.levels.get((0, 100)),
                )
            )
        return out

    def frames(self, tier: int) -> list[bytes]:
        return [frame for _, _, k, frame in self.seen if k == tier]


def _sampler(book: _Book, **kwargs) -> ColumnSampler:
    return ColumnSampler(book, tick_size=1.0, interval_ms=_STEP_MS, **kwargs)


def _second(second: int, *, drop_last: int = 0) -> list[int]:
    """The sample times of one second, optionally without its last few."""
    return [second * 1000 + k * _STEP_MS for k in range(_PER_SECOND - drop_last)]


def _drive(sampler: ColumnSampler, rows: _Rows, times, emit=None) -> None:
    for now_ms in times:
        rows.now_ms = now_ms
        try:
            sampler.sample(now_ms, emit=emit or rows.emit)
        except RuntimeError:
            # run() contains a failing slot and stays on the clock; so does this.
            pass


def test_a_full_tier_one_bucket_is_the_mean_of_eighty_samples() -> None:
    book = _Book()
    sampler = _sampler(book)
    rows = _Rows()
    for second, size in enumerate((10, 30, 50, 70)):
        book.size = size
        _drive(sampler, rows, _second(second))

    assert rows.tier(1) == [(3950, 4000, 80, False, 40)], (
        "one tier-1 row, emitted by the last sample of second 3, holding all "
        f"eighty sources and the mean of 10, 30, 50, 70; got {rows.tier(1)}"
    )


def test_a_tier_two_bucket_is_the_mean_of_three_hundred_and_twenty_samples() -> None:
    book = _Book()
    sampler = _sampler(book)
    rows = _Rows()
    for second in range(16):
        book.size = 10 * (second + 1)
        _drive(sampler, rows, _second(second))

    assert rows.tier(2) == [(15950, 16000, 320, False, 85)], (
        "one tier-2 row at the close of second 15, with every source and the "
        f"mean of 10..160; got {rows.tier(2)}"
    )
    assert [row[1:4] for row in rows.tier(1)] == [
        (4000, 80, False), (8000, 80, False), (12000, 80, False), (16000, 80, False),
    ], f"four full tier-1 rows under it; got {rows.tier(1)}"


def test_a_bucket_whose_last_second_runs_short_is_emitted_by_the_next_sample() -> None:
    book = _Book()
    sampler = _sampler(book)
    rows = _Rows()
    for second in range(3):
        _drive(sampler, rows, _second(second))
    _drive(sampler, rows, _second(3, drop_last=5))
    assert rows.tier(1) == [], "nothing closes the bucket until a later sample arrives"

    _drive(sampler, rows, [4000])

    # 75 samples of size 10 over a divisor of 80 is 9, so the dip is visible.
    assert rows.tier(1) == [(4000, 4000, 75, True, 9)], (
        "the short bucket is emitted by the first sample of the next one, at "
        f"its own close, with 75 sources and PARTIAL; got {rows.tier(1)}"
    )


def test_a_bucket_missing_its_whole_last_second_is_emitted_by_the_next_sample() -> None:
    book = _Book()
    sampler = _sampler(book)
    rows = _Rows()
    for second in range(3):
        _drive(sampler, rows, _second(second))
    _drive(sampler, rows, [4000])

    assert rows.tier(1) == [(4000, 4000, 60, True, 7)], (
        "three seconds of sources, emitted by the sample at 4000 and not by "
        f"the end of that second; got {rows.tier(1)}"
    )


def test_the_next_bucket_starts_clean_after_a_short_one() -> None:
    book = _Book()
    sampler = _sampler(book)
    rows = _Rows()
    for second in range(3):
        _drive(sampler, rows, _second(second))
    _drive(sampler, rows, _second(3, drop_last=5))
    book.size = 40
    for second in range(4, 8):
        _drive(sampler, rows, _second(second))

    assert rows.tier(1)[1] == (7950, 8000, 80, False, 40), (
        "the second bucket holds its own eighty sources and none of the "
        f"first bucket's; got {rows.tier(1)}"
    )


def test_tier_one_keeps_every_source_while_tier_zero_fails_twice() -> None:
    book = _Book()
    sampler = _sampler(book)
    rows = _Rows()
    tier_zero_calls = 0

    def emit(frame: bytes, ts_ms: int, tier: int) -> None:
        nonlocal tier_zero_calls
        if tier == 0:
            tier_zero_calls += 1
            if tier_zero_calls <= 2:
                raise RuntimeError("the writer queue is full")
        rows.emit(frame, ts_ms, tier)

    for second in range(4):
        _drive(sampler, rows, _second(second), emit=emit)

    assert rows.tier(1) == [(3950, 4000, 80, False, 10)], (
        "tier 0 failed at the close of second 0 and again on its retry; tier 1 "
        f"still holds each of the eighty sources exactly once; got {rows.tier(1)}"
    )
    # Tier 0's own cost: second 0 lands on the second retry, and the sample
    # whose retry failed is missing from second 1.
    assert [row[:4] for row in rows.tier(0)] == [
        (1050, 1000, 20, False),
        (1950, 2000, 19, True),
        (2950, 3000, 20, False),
        (3950, 4000, 20, False),
    ], f"tier 0's rows through its own failure; got {rows.tier(0)}"


def test_tier_one_closes_once_and_whole_when_tier_zero_fails_at_that_close() -> None:
    book = _Book()
    sampler = _sampler(book)
    rows = _Rows()
    failed = False

    def emit(frame: bytes, ts_ms: int, tier: int) -> None:
        nonlocal failed
        if tier == 0 and ts_ms == 4000 and not failed:
            failed = True
            raise RuntimeError("the writer queue is full")
        rows.emit(frame, ts_ms, tier)

    for second in range(4):
        _drive(sampler, rows, _second(second), emit=emit)
    _drive(sampler, rows, _second(4), emit=emit)

    assert failed, "the arm reached the failure it is about"
    assert rows.tier(1) == [(3950, 4000, 80, False, 10)], (
        "tier 0's failed close of second 3 costs tier 1 nothing: one row, at "
        f"the same sample, with eighty sources; got {rows.tier(1)}"
    )


def test_tier_one_keeps_a_short_second_whose_tier_zero_row_fails_to_store() -> None:
    book = _Book()
    sampler = _sampler(book)
    rows = _Rows()
    failed = False

    def emit(frame: bytes, ts_ms: int, tier: int) -> None:
        nonlocal failed
        if tier == 0 and ts_ms == 4000 and not failed:
            failed = True
            raise RuntimeError("the writer queue is full")
        rows.emit(frame, ts_ms, tier)

    for second in range(3):
        _drive(sampler, rows, _second(second), emit=emit)
    _drive(sampler, rows, _second(3, drop_last=1), emit=emit)
    _drive(sampler, rows, [4000], emit=emit)

    assert failed, "the arm reached the failure it is about"
    assert rows.tier(1) == [(4000, 4000, 79, True, 9)], (
        "second 3 lost its last sample and tier 0 failed to store it at 4000; "
        f"tier 1 still closes with all 79 sources at that sample; got {rows.tier(1)}"
    )


def test_a_sample_repeated_after_tier_zeros_failed_close_counts_once() -> None:
    book = _Book()
    sampler = _sampler(book)
    rows = _Rows()
    failed = False

    def emit(frame: bytes, ts_ms: int, tier: int) -> None:
        nonlocal failed
        if tier == 0 and not failed:
            failed = True
            raise RuntimeError("the writer queue is full")
        rows.emit(frame, ts_ms, tier)

    _drive(sampler, rows, _second(0), emit=emit)
    # Off the grid on purpose: the closing slot of second 0 is taken again
    # while tier 0 still holds that second's unsaved row.
    _drive(sampler, rows, [950], emit=emit)
    for second in range(1, 4):
        _drive(sampler, rows, _second(second), emit=emit)

    assert rows.tier(0)[0][:4] == (950, 1000, 21, False), (
        f"tier 0 stores second 0 with the repeated sample in it; got {rows.tier(0)[:1]}"
    )
    assert rows.tier(1) == [(3950, 4000, 81, False, 10)], (
        "tier 1 counts the repeated sample once, on top of its eighty; "
        f"got {rows.tier(1)}"
    )


def test_tier_one_closes_on_time_through_a_second_of_tier_zero_failures() -> None:
    book = _Book()
    sampler = _sampler(book)
    rows = _Rows()

    def emit(frame: bytes, ts_ms: int, tier: int) -> None:
        if tier == 0 and 2950 <= rows.now_ms <= 3950:
            raise RuntimeError("the writer queue is full")
        rows.emit(frame, ts_ms, tier)

    for second in range(4):
        _drive(sampler, rows, _second(second), emit=emit)
    _drive(sampler, rows, [4000, 4050], emit=emit)

    assert rows.tier(1) == [(3950, 4000, 80, False, 10)], (
        "tier 0 could store nothing from 2950 to 3950; tier 1 still closes on "
        f"the last sample of second 3 with eighty sources; got {rows.tier(1)}"
    )


def test_a_ladder_of_two_second_buckets_files_a_short_one_under_its_own_parent() -> None:
    book = _Book()
    sampler = ColumnSampler(book, tick_size=1.0, interval_ms=1000, tiers=(2, 8))
    rows = _Rows()
    # Second 9 never arrives, so the bucket of seconds 8 and 9 is moved past.
    times = [second * 1000 for second in (*range(9), *range(10, 16))]
    _drive(sampler, rows, times)

    assert [row[:4] for row in rows.tier(1)] == [
        (7000, 8000, 8, False),
        (15000, 16000, 7, True),
    ], (
        "the short bucket belongs to the parent that closes at 16000, which "
        f"then holds seven of its eight seconds; got {rows.tier(1)}"
    )


def test_a_ladder_the_first_period_does_not_divide_is_refused() -> None:
    with pytest.raises(ValueError, match="multiple of the first"):
        ColumnSampler(_Book(), tick_size=1.0, tiers=(2, 3))


def test_a_late_tier_one_row_holds_its_own_bucket_and_nothing_after_it() -> None:
    book = _Book()
    sampler = _sampler(book)
    rows = _Rows()
    failing = True

    def emit(frame: bytes, ts_ms: int, tier: int) -> None:
        if tier == 1 and failing:
            raise RuntimeError("the writer queue is full")
        rows.emit(frame, ts_ms, tier)

    for second in range(4):
        _drive(sampler, rows, _second(second), emit=emit)
    # Second 4 arrives with a larger size and without its last sample, while
    # tier 1 still can't store the row for seconds 0 to 3.
    book.size = 50
    _drive(sampler, rows, _second(4, drop_last=1), emit=emit)
    _drive(sampler, rows, [5000], emit=emit)
    failing = False
    _drive(sampler, rows, [5050], emit=emit)

    assert rows.tier(1) == [(5050, 4000, 80, False, 10)], (
        "the row stored late is the bucket that closed at 4000, with its own "
        f"eighty sources of size 10 and none of second 4; got {rows.tier(1)}"
    )


def test_a_second_with_no_mid_does_not_erase_the_buckets_mid() -> None:
    book = _Book()
    # No carry, so a second with no BBO and an empty book has no mid at all.
    sampler = _sampler(book, mid_carry_seconds=0)
    rows = _Rows()
    for second in range(3):
        _drive(sampler, rows, _second(second))
    book.bbo = None
    book.get_resting_levels = list
    _drive(sampler, rows, _second(3))

    (frame,) = rows.frames(1)
    column = decode_column(frame)
    assert column.source_count == 80
    assert column.mid_tick == 100, (
        "the bucket keeps the last mid any source had, through a closing "
        f"second that had none; got {column.mid_tick}"
    )


def test_a_seconds_flags_seed_state_and_mid_reach_the_tier_one_row() -> None:
    book = _Book()
    flags = 0
    sampler = _sampler(book, extra_flags=lambda: flags)
    rows = _Rows()

    _drive(sampler, rows, _second(0))
    # One diverged sample in second 1.
    times = _second(1)
    _drive(sampler, rows, times[:7])
    flags = FLAG_DIVERGED
    _drive(sampler, rows, times[7:8])
    flags = 0
    _drive(sampler, rows, times[8:])
    # One unconfirmed sample in second 2.
    times = _second(2)
    book.seed = SeedState.UNCONFIRMED
    _drive(sampler, rows, times[:1])
    book.seed = SeedState.SEEDED
    _drive(sampler, rows, times[1:])
    # The mid moves in second 3, and again on its last sample.
    times = _second(3)
    book.bbo = _BBO(150.0, 150.0)
    _drive(sampler, rows, times[:-1])
    book.bbo = _BBO(200.0, 200.0)
    _drive(sampler, rows, times[-1:])

    (frame,) = rows.frames(1)
    column = decode_column(frame)
    assert column.source_count == 80
    assert column.flags & FLAG_DIVERGED, "one diverged sample marks the bucket"
    assert frame[37] == 3, (
        f"byte 37 is round(255 * 1 / 80) for one diverged source in eighty; got {frame[37]}"
    )
    assert column.flags & FLAG_UNCONFIRMED, "one unconfirmed sample marks the bucket"
    assert not column.flags & FLAG_UNSEEDED, "and it was never wholly unseeded"
    assert column.mid_tick == 200, (
        f"the bucket's mid is its LAST sample's, not an earlier one; got {column.mid_tick}"
    )

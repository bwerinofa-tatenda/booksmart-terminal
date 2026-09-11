"""Guards for the band arithmetic the measurement scripts read off a frame.

A frame's band is ``row_count * price_per_row`` ticks wide, and two scripts had
it as ``row_count``. At a quantum of 1 those agree, so the error was invisible
until D557 shipped NQ at 4, and it stays invisible in the output: the scripts
print a plausible number rather than raising. The residue histogram is worse
than wrong, because a quantised frame cannot answer the question it asks at
all.

Every expected value below is worked out by hand in the constants and named in
the arm that uses it. None is read back from the implementation.
"""

from __future__ import annotations

from booksmart.heatmap.column import decode_column, decode_header, encode_column
from scripts import heatmap_band_distance as hbd

ROWS = 8
MID = 1000

# At quantum 4 the origin snaps to the row grid: (1000 // 4 - 4) * 4 = 984, so
# the band is [984, 1016). Reading the width as ROWS alone stops it at 992.
Q4_BASE = 984
Q4_LOW_TICK = 988
Q4_UPPER_TICK = 1004

# At quantum 1 the origin is 1000 - 4 = 996 and the band is [996, 1004).
Q1_TICKS = (997, 999)


def _frame(epoch_ms: int, ticks, quantum: int) -> bytes:
    return encode_column(
        epoch_ms=epoch_ms,
        mid_tick=MID,
        levels=[(0, tick, 100) for tick in ticks],
        row_count=ROWS,
        price_per_row=quantum,
    )


def _columns(per_frame, quantum: int) -> list:
    return [
        decode_column(_frame(1000 * i, ticks, quantum))
        for i, ticks in enumerate(per_frame)
    ]


def _episode(eps, tick: int):
    for level, start, last_seen, _size, gone_at in eps:
        if level[1] == tick:
            return start, last_seen, gone_at
    raise AssertionError(f"no episode at tick {tick} in {eps}")


def test_band_top_tick_spans_the_quantum():
    """The seam both scripts read, and the only thing pinning the probe's copy.

    ``probe_column_stream`` computes its out-of-band bound inside a NATS
    callback with no seam of its own, so this arm is what holds that call site
    honest once it reads the property instead of recomputing the product.
    """
    frame = _frame(0, [Q4_UPPER_TICK], 4)
    assert decode_header(frame).band_top_tick == Q4_BASE + ROWS * 4
    assert decode_column(frame).band_top_tick == Q4_BASE + ROWS * 4


def test_band_top_tick_is_the_row_count_at_quantum_one():
    frame = _frame(0, [Q1_TICKS[0]], 1)
    assert decode_header(frame).band_top_tick == 996 + ROWS


def test_upper_band_episode_closes_when_the_level_leaves():
    """A level above ``base_tick + row_count`` is in band at quantum 4.

    Read as rows it falls outside, so the episode is never advanced and never
    closed: it reports last_seen 0 and survives to the end of the file, which
    inflates the carry histogram with a level that left at frame 2.
    """
    cols = _columns(
        [
            (Q4_LOW_TICK, Q4_UPPER_TICK),
            (Q4_LOW_TICK, Q4_UPPER_TICK),
            (Q4_LOW_TICK,),
        ],
        quantum=4,
    )
    start, last_seen, gone_at = _episode(hbd.episodes(cols), Q4_UPPER_TICK)
    assert (start, last_seen, gone_at) == (0, 1, 2)


def test_lower_band_episode_closes_when_the_level_leaves():
    """The control: a level below the wrong bound closes either way."""
    cols = _columns(
        [
            (Q4_LOW_TICK, Q4_UPPER_TICK),
            (Q4_LOW_TICK, Q4_UPPER_TICK),
            (Q4_UPPER_TICK,),
        ],
        quantum=4,
    )
    start, last_seen, gone_at = _episode(hbd.episodes(cols), Q4_LOW_TICK)
    assert (start, last_seen, gone_at) == (0, 1, 2)


def test_quantum_one_episode_is_unchanged():
    cols = _columns([Q1_TICKS, Q1_TICKS, (Q1_TICKS[0],)], quantum=1)
    start, last_seen, gone_at = _episode(hbd.episodes(cols), Q1_TICKS[1])
    assert (start, last_seen, gone_at) == (0, 1, 2)


def test_residue_histogram_is_refused_for_a_quantised_frame():
    """The origin snaps to the row grid, so every key is a multiple of the
    quantum and ``mod 4`` reads 100% in bucket 0.

    That is not a wrong number to correct, it is the question being
    unanswerable: the tick a contributing order sat on is discarded at encode
    time. The script prints the refusal rather than a plausible 100%.
    """
    cols = _columns([(Q4_LOW_TICK, Q4_UPPER_TICK)] * 2, quantum=4)
    _hists, residues, _eps, _persistent = hbd.analyse(cols, 1, 1)
    assert residues is None


def test_residue_histogram_survives_at_quantum_one():
    cols = _columns([Q1_TICKS] * 2, quantum=1)
    _hists, residues, _eps, _persistent = hbd.analyse(cols, 1, 1)
    assert residues is not None
    assert [i for i, weight in enumerate(residues[4]) if weight] == [1, 3]

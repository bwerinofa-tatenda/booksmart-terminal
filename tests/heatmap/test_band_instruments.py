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

import importlib
import sys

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


def _frame(epoch_ms: int, ticks, quantum: int, mid: int = MID) -> bytes:
    return encode_column(
        epoch_ms=epoch_ms,
        mid_tick=mid,
        levels=[(0, tick, 100) for tick in ticks],
        row_count=ROWS,
        price_per_row=quantum,
    )


def _columns(per_frame, quantum: int) -> list:
    return [
        decode_column(_frame(1000 * i, ticks, quantum))
        for i, ticks in enumerate(per_frame)
    ]


def _probe_module():
    """The probe reads sys.argv at import, so patch it around the import."""
    saved = sys.argv
    sys.argv = ["probe_column_stream", "NQZ6", "CME", "600"]
    try:
        return importlib.import_module("scripts.probe_column_stream")
    finally:
        sys.argv = saved


def _episode(eps, tick: int):
    for level, start, last_seen, _size, gone_at in eps:
        if level[1] == tick:
            return start, last_seen, gone_at
    raise AssertionError(f"no episode at tick {tick} in {eps}")


def test_band_top_tick_spans_the_quantum():
    """The seam both scripts read, and what the probe's own arm defers to."""
    frame = _frame(0, [Q4_UPPER_TICK], 4)
    assert decode_header(frame).band_top_tick == Q4_BASE + ROWS * 4
    assert decode_column(frame).band_top_tick == Q4_BASE + ROWS * 4


def test_band_top_tick_is_the_row_count_at_quantum_one():
    frame = _frame(0, [Q1_TICKS[0]], 1)
    assert decode_header(frame).band_top_tick == 996 + ROWS


def test_probe_leaves_an_upper_band_level_out_of_its_out_of_band_total():
    """The probe's own arm, reachable only since it grew a main guard.

    Before that the module ran its 600 s NATS watch at import, so nothing in
    this file could reach the bound it computes and its mutant survived.
    """
    pcs = _probe_module()
    top = Q4_BASE + ROWS * 4
    header = decode_header(_frame(0, [Q4_UPPER_TICK], 4))
    size_total, max_distance = pcs._out_of_band(
        header, {(0, Q4_UPPER_TICK): 100, (0, top): 50, (0, top + 8): 7}
    )
    assert size_total == 57
    assert max_distance == top + 8 - MID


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


def test_a_level_on_a_later_frames_band_top_does_not_close_its_episode():
    """The band is half open, and the carried level is what reaches the edge.

    A mid of 988 puts frame 1's band at [972, 1004), so the level carried from
    frame 0 sits exactly on its top tick. Reading the top as inclusive closes
    the episode there and dates the level's disappearance to a frame that
    never saw it.
    """
    cols = [
        decode_column(_frame(0, (Q4_UPPER_TICK,), 4)),
        decode_column(_frame(1000, (Q4_LOW_TICK,), 4, mid=988)),
    ]
    assert cols[1].band_top_tick == Q4_UPPER_TICK
    start, last_seen, gone_at = _episode(hbd.episodes(cols), Q4_UPPER_TICK)
    assert (start, last_seen, gone_at) == (0, 0, 2)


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


def test_residue_histogram_is_refused_for_a_file_straddling_the_deploy():
    """One quantised frame poisons the histogram, so any is the test, not all.

    A stored week spans the deploy, so a mixed file is the normal case for
    seven days rather than a corner.
    """
    cols = _columns([Q1_TICKS], quantum=1) + _columns([(Q4_UPPER_TICK,)], quantum=4)
    _hists, residues, _eps, _persistent = hbd.analyse(cols, 1, 1)
    assert residues is None


def test_residue_histogram_survives_at_quantum_one():
    cols = _columns([Q1_TICKS] * 2, quantum=1)
    _hists, residues, _eps, _persistent = hbd.analyse(cols, 1, 1)
    assert residues is not None
    assert [i for i, weight in enumerate(residues[4]) if weight] == [1, 3]

"""The clip-size statistic, in the burst placement (D358, plan 9.3).

Placement one is the refill tracker, which reads clip sizes at a resting price
level. This is placement two, inside a directional burst, and it answers a
different question with the same arithmetic: whether the volume arriving on one
side is one participant slicing a parent order, or a crowd piling in. The two
placements share `clip_profile` so they cannot drift apart.

The distinction matters because the burst statistics that exist today, volume
and prints and duration, cannot separate those two cases at all. Twenty prints
of 50 and twenty prints of assorted sizes give the same volume, the same count
and the same duration.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.core.types import Side
from booksmart.indicators.concentration import ConcentrationConfig, MetaOrderClusterer
from booksmart.indicators.concentration.metrics import clip_profile

BASE = datetime(2026, 6, 3, 12, 0, 0, tzinfo=timezone.utc)


def _ts(seconds: float) -> datetime:
    return BASE + timedelta(seconds=seconds)


def _config(**overrides: object) -> ConcentrationConfig:
    params: dict[str, object] = {
        "burst_timeout_seconds": 5.0,
        "price_tolerance_ticks": 2,
        "tick_size": 0.10,
        "window_seconds": 300.0,
        "min_window_volume": 1,
    }
    params.update(overrides)
    return ConcentrationConfig(**params)


def _feed(clus: MetaOrderClusterer, sizes: list[int], *, side: Side = Side.BUY) -> None:
    """One burst: same side, same price, one second apart, well inside timeout."""
    for index, volume in enumerate(sizes):
        clus.observe(side=side, price=3300.0, volume=volume, timestamp=_ts(index))


# -- The statistic itself -----------------------------------------------------


def test_clip_profile_reads_a_uniform_slicer_as_one_size():
    assert clip_profile([50, 50, 50, 50]) == (50, 1.0, 1)


def test_clip_profile_reads_a_mixed_crowd_as_many_sizes():
    mode, share, distinct = clip_profile([7, 13, 2, 41, 5, 88])
    assert distinct == 6
    assert share < 0.5, "six distinct sizes cannot have a majority mode"
    assert mode in {7, 13, 2, 41, 5, 88}


def test_clip_profile_is_empty_on_no_samples():
    assert clip_profile([]) == (0, 0.0, 0)


def test_clip_profile_breaks_a_tie_toward_the_larger_size():
    """Deterministic, because two placements must agree on the same input.

    Dict insertion order would otherwise decide it, which makes the answer
    depend on the arrival sequence rather than on the sizes.
    """
    assert clip_profile([10, 10, 25, 25])[0] == 25
    assert clip_profile([25, 25, 10, 10])[0] == 25


def test_clip_profile_ignores_non_positive_sizes():
    """A zero or negative print carries no clip information and must not vote."""
    assert clip_profile([50, 50, 0, -3]) == (50, 1.0, 1)
    assert clip_profile([0, 0]) == (0, 0.0, 0)


def test_clip_profile_keeps_four_decimal_places_of_share():
    """The share is a measurement, so its precision is part of the contract.

    Every other test here asserts a share of exactly 1.0 or a range, and both
    survive a coarser rounding. This one does not: a slicer running four prints
    in five is 0.8 and a slicer running five in six is 0.8333, and rounding
    either to a whole number turns both into 1.0. The column that stores this
    is NUMERIC(6, 4), the readings are what calibration will set the loading
    thresholds from, and a share pinned at 1.0 is indistinguishable from a
    genuinely uniform slicer.
    """
    assert clip_profile([50] * 5 + [7])[1] == 0.8333
    assert clip_profile([50] * 4 + [7])[1] == 0.8


# -- The burst placement ------------------------------------------------------


def test_an_open_burst_reports_its_clip_profile():
    """The upgrade this exists for: LOADING stops meaning "large trades appeared".

    Volume, prints and duration are identical between this burst and the mixed
    one below. Only the clip profile separates them.
    """
    clus = MetaOrderClusterer(_config())
    _feed(clus, [50] * 6)
    active = clus.active_meta_order(Side.BUY)
    assert active is not None
    assert active["volume"] == 300
    assert active["prints"] == 6
    assert active["modal_clip_share"] == 1.0
    assert active["mode_size"] == 50
    assert active["distinct_sizes"] == 1


def test_a_crowd_burst_reports_a_scattered_clip_profile():
    clus = MetaOrderClusterer(_config())
    _feed(clus, [70, 41, 55, 62, 34, 38])
    active = clus.active_meta_order(Side.BUY)
    assert active is not None
    assert active["volume"] == 300
    assert active["prints"] == 6
    assert active["distinct_sizes"] == 6
    assert active["modal_clip_share"] < 0.5


def test_the_completed_burst_record_keeps_the_profile():
    """A burst that has closed is what the window statistics run over.

    Without this the profile would exist only while the burst is open, which is
    exactly when the sequencing question cannot be asked yet.
    """
    clus = MetaOrderClusterer(_config())
    _feed(clus, [50] * 4)
    # Past the timeout, on the same side: closes the first burst, opens a second.
    clus.observe(side=Side.BUY, price=3300.0, volume=9, timestamp=_ts(60))
    completed = clus.completed_bursts(Side.BUY)
    assert len(completed) == 1
    assert completed[0].mode_size == 50
    assert completed[0].modal_clip_share == 1.0
    assert completed[0].distinct_sizes == 1


def test_the_clip_deque_is_bounded():
    """This runs on the live tape, so an unbounded per-burst list is a leak.

    One burst here takes 4,000 prints, which a slicing algorithm on a busy
    session reaches, and the cap has to hold without closing the burst.
    """
    clus = MetaOrderClusterer(_config(burst_timeout_seconds=100000.0))
    _feed(clus, [50] * 4000)
    active = clus.active_meta_order(Side.BUY)
    assert active is not None
    assert active["prints"] == 4000, "the cap must bound memory, not the print count"
    assert len(clus._sides[Side.BUY].open_burst.clips) <= 512


def test_reset_clears_the_profile():
    clus = MetaOrderClusterer(_config())
    _feed(clus, [50] * 4)
    clus.reset()
    assert clus.active_meta_order(Side.BUY) is None
    assert clus.completed_bursts(Side.BUY) == []

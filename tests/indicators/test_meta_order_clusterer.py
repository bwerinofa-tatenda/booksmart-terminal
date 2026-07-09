"""Tests for the float meta-order concentration clusterer."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.types import Side
from booksmart.indicators.concentration import (
    ConcentrationConfig,
    MetaOrderClusterer,
    concentration_hhi,
)
from booksmart.indicators.concentration.metrics import top_burst_share

BASE = datetime(2026, 6, 3, 12, 0, 0, tzinfo=timezone.utc)


def _ts(seconds: float) -> datetime:
    return BASE + timedelta(seconds=seconds)


def _config(**overrides: object) -> ConcentrationConfig:
    params: dict[str, object] = {
        "burst_timeout_seconds": 5.0,
        "price_tolerance_ticks": 2,
        "tick_size": 0.10,
        "window_seconds": 300.0,
        "min_window_volume": 1,  # tests exercise HHI on small volumes; floor relaxed here
    }
    params.update(overrides)
    return ConcentrationConfig(**params)


# ── Config validation ────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("burst_timeout_seconds", 0.0),
        ("burst_timeout_seconds", -1.0),
        ("window_seconds", 0.0),
        ("tick_size", 0.0),
        ("tick_size", -0.1),
        ("price_tolerance_ticks", -1),
        ("min_window_volume", 0),
    ],
)
def test_config_rejects_invalid_values(field: str, value: object) -> None:
    with pytest.raises(ValueError):
        _config(**{field: value})


def test_config_accepts_zero_tolerance_and_min_volume_one() -> None:
    cfg = _config(price_tolerance_ticks=0, min_window_volume=1)
    assert cfg.price_tolerance_ticks == 0
    assert cfg.min_window_volume == 1


def test_config_default_min_window_volume_is_meaningful_floor() -> None:
    # Default must gate HHI on a meaningful GC volume floor, not 1.
    assert ConcentrationConfig().min_window_volume == 50


# ── Pure metric helpers ──────────────────────────────────────────────────────


def test_concentration_hhi_single_dominant() -> None:
    assert concentration_hhi([100]) == pytest.approx(1.0)


def test_concentration_hhi_n_equal() -> None:
    assert concentration_hhi([10, 10, 10, 10]) == pytest.approx(0.25)
    assert concentration_hhi([5, 5]) == pytest.approx(0.5)


def test_concentration_hhi_empty_and_zero() -> None:
    assert concentration_hhi([]) == 0.0
    assert concentration_hhi([0, 0]) == 0.0


def test_top_burst_share_basic_and_empty() -> None:
    assert top_burst_share([10, 30]) == pytest.approx(0.75)
    assert top_burst_share([]) == 0.0
    assert top_burst_share([0]) == 0.0


# ── Burst open / extend ──────────────────────────────────────────────────────


def test_burst_extends_within_timeout_and_tolerance() -> None:
    clus = MetaOrderClusterer(_config())
    # Prices stay comfortably inside the 2-tick (0.20) tolerance of 2000.0.
    clus.observe(side=Side.BUY, price=2000.0, volume=5, timestamp=_ts(0))
    clus.observe(side=Side.BUY, price=2000.1, volume=7, timestamp=_ts(2))
    clus.observe(side=Side.BUY, price=2000.05, volume=3, timestamp=_ts(4))

    active = clus.active_meta_order(Side.BUY)
    assert active is not None
    assert active["volume"] == 15
    assert active["prints"] == 3
    assert active["first_price"] == pytest.approx(2000.0)
    assert active["duration_seconds"] == pytest.approx(4.0)


def test_single_open_burst_is_fully_concentrated() -> None:
    clus = MetaOrderClusterer(_config())
    clus.observe(side=Side.BUY, price=2000.0, volume=5, timestamp=_ts(0))
    clus.observe(side=Side.BUY, price=2000.0, volume=5, timestamp=_ts(1))
    assert clus.concentration(Side.BUY) == pytest.approx(1.0)
    assert clus.top_share(Side.BUY) == pytest.approx(1.0)


# ── Burst close: timeout ─────────────────────────────────────────────────────


def test_close_on_timeout_opens_new_burst() -> None:
    clus = MetaOrderClusterer(_config())
    clus.observe(side=Side.BUY, price=2000.0, volume=10, timestamp=_ts(0))
    # 6s > 5s timeout -> previous burst closes, a fresh burst opens.
    clus.observe(side=Side.BUY, price=2000.0, volume=4, timestamp=_ts(6))

    active = clus.active_meta_order(Side.BUY)
    assert active is not None
    assert active["volume"] == 4  # new burst, not 14
    assert active["prints"] == 1

    # Two bursts now in window: volumes [10, 4]; HHI = (10/14)^2 + (4/14)^2.
    expected = (10 / 14) ** 2 + (4 / 14) ** 2
    assert clus.concentration(Side.BUY) == pytest.approx(expected)
    assert clus.top_share(Side.BUY) == pytest.approx(10 / 14)


# ── Burst close: price drift ─────────────────────────────────────────────────


def test_close_on_price_drift_opens_new_burst() -> None:
    clus = MetaOrderClusterer(_config())
    clus.observe(side=Side.BUY, price=2000.0, volume=8, timestamp=_ts(0))
    # tolerance = 2 ticks * 0.10 = 0.20; 0.30 drift exceeds it -> close.
    clus.observe(side=Side.BUY, price=2000.3, volume=6, timestamp=_ts(1))

    active = clus.active_meta_order(Side.BUY)
    assert active is not None
    assert active["volume"] == 6
    assert active["first_price"] == pytest.approx(2000.3)

    expected = (8 / 14) ** 2 + (6 / 14) ** 2
    assert clus.concentration(Side.BUY) == pytest.approx(expected)


def test_price_just_inside_tolerance_extends() -> None:
    clus = MetaOrderClusterer(_config())
    clus.observe(side=Side.BUY, price=2000.0, volume=8, timestamp=_ts(0))
    # 0.15 < tolerance (0.20) -> extends the same burst.
    clus.observe(side=Side.BUY, price=2000.15, volume=6, timestamp=_ts(1))
    active = clus.active_meta_order(Side.BUY)
    assert active is not None
    assert active["volume"] == 14
    assert active["prints"] == 2


def test_wider_tolerance_extends_what_default_would_split() -> None:
    # With a 4-tick tolerance a 0.30 move stays inside the same burst.
    clus = MetaOrderClusterer(_config(price_tolerance_ticks=4))
    clus.observe(side=Side.BUY, price=2000.0, volume=8, timestamp=_ts(0))
    clus.observe(side=Side.BUY, price=2000.3, volume=6, timestamp=_ts(1))
    active = clus.active_meta_order(Side.BUY)
    assert active is not None
    assert active["volume"] == 14


# ── Burst close: opposite side ───────────────────────────────────────────────


def test_opposite_side_closes_open_burst_before_processing() -> None:
    clus = MetaOrderClusterer(_config())
    clus.observe(side=Side.BUY, price=2000.0, volume=12, timestamp=_ts(0))
    clus.observe(side=Side.BUY, price=2000.0, volume=8, timestamp=_ts(1))
    # Opposite-side SELL closes the BUY burst.
    clus.observe(side=Side.SELL, price=2000.0, volume=5, timestamp=_ts(2))

    assert clus.active_meta_order(Side.BUY) is None
    sell = clus.active_meta_order(Side.SELL)
    assert sell is not None
    assert sell["volume"] == 5

    # BUY side now holds one closed burst of volume 20 -> fully concentrated.
    assert clus.concentration(Side.BUY) == pytest.approx(1.0)


# ── Opt-in: stepwise last-price anchor ───────────────────────────────────────


def test_multistep_walk_stays_one_burst_under_last_anchor() -> None:
    # Each step is within the 2-tick (0.20) tolerance of the PREVIOUS price, but
    # the cumulative walk far exceeds it from the first price. Under "last" the
    # whole walk is one burst.
    clus = MetaOrderClusterer(_config(price_anchor="last"))
    for i in range(6):
        clus.observe(side=Side.BUY, price=2000.0 + i * 0.1, volume=5, timestamp=_ts(i))
    active = clus.active_meta_order(Side.BUY)
    assert active is not None
    assert active["prints"] == 6
    assert active["volume"] == 30
    # first_price is retained for reporting even though drift compares to last.
    assert active["first_price"] == pytest.approx(2000.0)


def test_multistep_walk_fragments_under_first_anchor() -> None:
    # Same walk under the default "first" anchor fragments once cumulative drift
    # exceeds the 0.20 tolerance from the first price (at 2000.3, the 4th print).
    clus = MetaOrderClusterer(_config(price_anchor="first"))
    for i in range(6):
        clus.observe(side=Side.BUY, price=2000.0 + i * 0.1, volume=5, timestamp=_ts(i))
    active = clus.active_meta_order(Side.BUY)
    assert active is not None
    # The open burst is no longer the whole walk -> it fragmented.
    assert active["prints"] < 6
    assert active["volume"] < 30


def test_gap_jump_still_breaks_under_last_anchor() -> None:
    # A single >2-tick (0.30 > 0.20) jump in one step still breaks the burst
    # under "last" — the anchor only tolerates a gradual walk, not a gap.
    clus = MetaOrderClusterer(_config(price_anchor="last"))
    clus.observe(side=Side.BUY, price=2000.0, volume=8, timestamp=_ts(0))
    clus.observe(side=Side.BUY, price=2000.3, volume=6, timestamp=_ts(1))
    active = clus.active_meta_order(Side.BUY)
    assert active is not None
    assert active["volume"] == 6  # fresh burst, not 14
    assert active["first_price"] == pytest.approx(2000.3)


# ── Opt-in: opposite-side tolerance ──────────────────────────────────────────


def test_opposite_prints_do_not_reset_same_side_burst_when_tolerated() -> None:
    # With close_on_opposite=False, interleaved opposite SELL prints do not close
    # the open BUY burst; both sides may hold bursts simultaneously.
    clus = MetaOrderClusterer(_config(close_on_opposite=False))
    clus.observe(side=Side.BUY, price=2000.0, volume=12, timestamp=_ts(0))
    clus.observe(side=Side.SELL, price=2000.0, volume=1, timestamp=_ts(1))
    clus.observe(side=Side.BUY, price=2000.0, volume=8, timestamp=_ts(2))
    clus.observe(side=Side.SELL, price=2000.0, volume=1, timestamp=_ts(3))
    clus.observe(side=Side.BUY, price=2000.0, volume=10, timestamp=_ts(4))

    buy = clus.active_meta_order(Side.BUY)
    assert buy is not None
    assert buy["volume"] == 30  # 12 + 8 + 10, uninterrupted
    assert buy["prints"] == 3
    sell = clus.active_meta_order(Side.SELL)
    assert sell is not None  # SELL holds its own open burst at the same time


def test_opposite_prints_reset_same_side_burst_under_default() -> None:
    # Default (close_on_opposite=True): an opposite SELL closes the BUY burst.
    clus = MetaOrderClusterer(_config(close_on_opposite=True))
    clus.observe(side=Side.BUY, price=2000.0, volume=12, timestamp=_ts(0))
    clus.observe(side=Side.SELL, price=2000.0, volume=1, timestamp=_ts(1))
    clus.observe(side=Side.BUY, price=2000.0, volume=8, timestamp=_ts(2))

    buy = clus.active_meta_order(Side.BUY)
    assert buy is not None
    assert buy["volume"] == 8  # the post-SELL burst only, not 20


# ── Dominant-side resolution (side=None) ─────────────────────────────────────


def test_concentration_none_picks_dominant_side_by_window_volume() -> None:
    clus = MetaOrderClusterer(_config())
    # BUY accumulates more total in-window volume than SELL.
    clus.observe(side=Side.BUY, price=2000.0, volume=50, timestamp=_ts(0))
    clus.observe(side=Side.SELL, price=2000.0, volume=10, timestamp=_ts(1))
    # The SELL trade closed the BUY burst (vol 50). BUY dominates by volume.
    assert clus.concentration(None) == pytest.approx(clus.concentration(Side.BUY))
    assert clus.top_share(None) == pytest.approx(clus.top_share(Side.BUY))


# ── Window pruning ───────────────────────────────────────────────────────────


def test_window_pruning_drops_old_closed_bursts() -> None:
    clus = MetaOrderClusterer(_config(burst_timeout_seconds=5.0, window_seconds=60.0))
    # Each trade is >5s after the prior -> each closes the previous burst.
    clus.observe(side=Side.BUY, price=2000.0, volume=100, timestamp=_ts(0))
    clus.observe(side=Side.BUY, price=2000.0, volume=100, timestamp=_ts(10))
    clus.observe(side=Side.BUY, price=2000.0, volume=20, timestamp=_ts(200))

    # latest_observed = 200, window 60 -> cutoff 140. Both closed bursts ended
    # at t=0 and t=10 (< 140) and are pruned; only the open burst (vol 20) is
    # left, so concentration collapses back to 1.0.
    assert clus.concentration(Side.BUY) == pytest.approx(1.0)
    active = clus.active_meta_order(Side.BUY)
    assert active is not None
    assert active["volume"] == 20


def test_open_burst_always_counts_when_extended_past_window() -> None:
    # A single open burst extended (within timeout each step) over a span far
    # longer than window_seconds must still count in full -> concentration 1.0.
    clus = MetaOrderClusterer(_config(burst_timeout_seconds=5.0, window_seconds=10.0))
    for i in range(20):
        clus.observe(side=Side.BUY, price=2000.0, volume=2, timestamp=_ts(i * 4))
    active = clus.active_meta_order(Side.BUY)
    assert active is not None
    assert active["volume"] == 40  # one burst, never closed
    assert active["prints"] == 20
    assert clus.concentration(Side.BUY) == pytest.approx(1.0)
    assert clus.top_share(Side.BUY) == pytest.approx(1.0)


def test_stale_open_burst_expires_against_query_time() -> None:
    clus = MetaOrderClusterer(_config(window_seconds=60.0))
    clus.observe(side=Side.BUY, price=2000.0, volume=100, timestamp=_ts(0))

    assert clus.concentration(Side.BUY, now=_ts(60)) == pytest.approx(1.0)
    assert clus.concentration(Side.BUY, now=_ts(61)) == 0.0
    assert clus.top_share(Side.BUY, now=_ts(61)) == 0.0


def test_observe_evicts_stale_completed_bursts_without_concentration_call() -> None:
    # observe() must time-bound the completed-burst history every trade, so the
    # deque cannot grow unbounded between concentration() calls. Each trade is
    # >5s after the prior, closing the previous burst into `completed`; once a
    # closed burst ages past window_seconds it is evicted on the next observe().
    clus = MetaOrderClusterer(_config(burst_timeout_seconds=5.0, window_seconds=30.0))
    for i in range(50):
        clus.observe(side=Side.BUY, price=2000.0, volume=10, timestamp=_ts(i * 10))

    # cutoff = latest (490) - 30 = 460. Closed bursts ended at t=0..480 step 10;
    # only those with end_timestamp >= 460 survive (t=460, 470, 480) plus the
    # open burst. Crucially this holds WITHOUT calling concentration().
    completed = clus._sides[Side.BUY].completed
    assert len(completed) == 3
    assert all(c.end_timestamp >= _ts(460) for c in completed)


# ── min_window_volume guard ──────────────────────────────────────────────────


def test_min_window_volume_guard_returns_zero() -> None:
    clus = MetaOrderClusterer(_config(min_window_volume=10))
    clus.observe(side=Side.BUY, price=2000.0, volume=4, timestamp=_ts(0))
    # In-window directional volume (4) < min_window_volume (10) -> 0.0.
    assert clus.concentration(Side.BUY) == 0.0
    assert clus.top_share(Side.BUY) == 0.0

    clus.observe(side=Side.BUY, price=2000.0, volume=8, timestamp=_ts(1))
    # Now 12 >= 10 -> real HHI (single open burst -> 1.0).
    assert clus.concentration(Side.BUY) == pytest.approx(1.0)


def test_default_floor_gates_thin_data() -> None:
    # Default config (floor 50): one tiny 2-contract trade is insufficient data,
    # so both metrics report 0.0 rather than a misleading HHI ~= 1.0.
    clus = MetaOrderClusterer(ConcentrationConfig())
    clus.observe(side=Side.BUY, price=2000.0, volume=2, timestamp=_ts(0))
    assert clus.concentration(Side.BUY) == 0.0
    assert clus.top_share(Side.BUY) == 0.0


def test_default_floor_single_large_burst_is_fully_concentrated() -> None:
    # A single large burst whose volume meets the floor is legitimately
    # concentrated: HHI ~= 1.0 (large-trade meta-order detection relies on this).
    clus = MetaOrderClusterer(ConcentrationConfig())
    clus.observe(side=Side.BUY, price=2000.0, volume=100, timestamp=_ts(0))
    assert clus.concentration(Side.BUY) == pytest.approx(1.0)
    assert clus.top_share(Side.BUY) == pytest.approx(1.0)


# ── Empty / reset behaviour ──────────────────────────────────────────────────


def test_empty_clusterer_returns_zero_and_none() -> None:
    clus = MetaOrderClusterer(_config())
    assert clus.concentration() == 0.0
    assert clus.concentration(Side.BUY) == 0.0
    assert clus.top_share(Side.SELL) == 0.0
    assert clus.active_meta_order(Side.BUY) is None


def test_reset_clears_all_state() -> None:
    clus = MetaOrderClusterer(_config())
    clus.observe(side=Side.BUY, price=2000.0, volume=9, timestamp=_ts(0))
    assert clus.active_meta_order(Side.BUY) is not None
    clus.reset()
    assert clus.active_meta_order(Side.BUY) is None
    assert clus.concentration(None) == 0.0

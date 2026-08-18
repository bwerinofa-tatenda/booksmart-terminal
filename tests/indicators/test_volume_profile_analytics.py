"""Unit tests for the pure volume-profile analytics (POC, Value Area, HVN).

All expected values are hand-computed against the deterministic spec.
"""

from __future__ import annotations

from booksmart.indicators.volume_profile.analytics import (
    compute_hvns,
    compute_lvns,
    compute_naked_pocs,
    compute_poc,
    compute_top_volume_bins,
    compute_value_area,
)
from booksmart.indicators.volume_profile.config import VolumeProfileConfig


class _Acc:
    """Minimal accumulator exposing the _BinAccumulator interface."""

    def __init__(self, buy: int, sell: int) -> None:
        self.buy_volume = buy
        self.sell_volume = sell
        self.total_volume = buy + sell

    @property
    def delta(self) -> int:
        return self.buy_volume - self.sell_volume


def _bins(spec: dict[float, tuple[int, int]]) -> dict[float, _Acc]:
    """Build {price: _Acc} from {price: (buy, sell)}."""
    return {price: _Acc(buy, sell) for price, (buy, sell) in spec.items()}


# ── Config ────────────────────────────────────────────────────────────────────


def test_config_defaults() -> None:
    cfg = VolumeProfileConfig()
    assert cfg.value_area_pct == 0.70
    assert cfg.max_hvns == 9
    assert cfg.hvn_prominence_pct == 0.25
    assert cfg.lvn_max_pct == 0.40
    assert cfg.naked_poc_lookback_sessions == 10


# ── compute_poc ─────────────────────────────────────────────────────────────


def test_poc_empty_returns_none() -> None:
    assert compute_poc({}) is None


def test_poc_single_bin() -> None:
    bins = _bins({100.0: (7, 3)})
    assert compute_poc(bins) == (100.0, 10, 4)


def test_poc_clear_winner_reports_price_volume_delta() -> None:
    bins = _bins({1.0: (5, 5), 2.0: (40, 10), 3.0: (5, 5)})
    # price 2.0: total 50, delta 30
    assert compute_poc(bins) == (2.0, 50, 30)


def test_poc_tie_breaks_to_lowest_price() -> None:
    bins = _bins({3.0: (20, 20), 1.0: (25, 15), 2.0: (10, 10)})
    # 3.0 and 1.0 both total 40 → lowest price 1.0 wins; delta = 25-15 = 10
    assert compute_poc(bins) == (1.0, 40, 10)


# ── compute_value_area ──────────────────────────────────────────────────────


def test_value_area_empty_returns_none_none() -> None:
    assert compute_value_area({}) == (None, None)


def test_value_area_all_zero_volume_returns_none_none() -> None:
    bins = _bins({1.0: (0, 0), 2.0: (0, 0)})
    assert compute_value_area(bins) == (None, None)


def test_value_area_single_bin_is_its_own_va() -> None:
    bins = _bins({5.0: (6, 4)})
    assert compute_value_area(bins) == (5.0, 5.0)


def test_value_area_contiguous_expansion_two_sided_tie_favours_upper() -> None:
    # prices 1..5, totals [10, 20, 100, 20, 10]; total=160, target=112.
    # POC=3 (vol100). below=20 above=20 -> tie favours upper: hi->4 (price4), va=120>=112.
    bins = _bins(
        {1.0: (5, 5), 2.0: (10, 10), 3.0: (50, 50), 4.0: (10, 10), 5.0: (5, 5)}
    )
    val, vah = compute_value_area(bins, 0.70)
    assert (val, vah) == (3.0, 4.0)


def test_value_area_stops_when_exactly_at_target() -> None:
    # prices 1..3, totals [30, 40, 30]; total=100, target=70.
    # POC=2 (vol40). below=above=30 tie->upper hi->3, va=70 (==target) stop.
    bins = _bins({1.0: (15, 15), 2.0: (20, 20), 3.0: (15, 15)})
    assert compute_value_area(bins, 0.70) == (2.0, 3.0)


def test_value_area_expands_lower_when_below_is_larger() -> None:
    # prices 1..3, totals [50, 60, 10]; total=120, target=84.
    # POC=2 (vol60). below=50 above=10 -> below larger: lo->1 (price1), va=110>=84.
    bins = _bins({1.0: (25, 25), 2.0: (30, 30), 3.0: (5, 5)})
    assert compute_value_area(bins, 0.70) == (1.0, 2.0)


def test_value_area_full_coverage_when_target_high() -> None:
    # target forces full span (pct=1.0 -> target == total, loop runs to edges).
    bins = _bins({1.0: (5, 5), 2.0: (30, 20), 3.0: (5, 5)})
    assert compute_value_area(bins, 1.0) == (1.0, 3.0)


# ── compute_hvns ────────────────────────────────────────────────────────────


def test_hvns_empty_returns_empty() -> None:
    assert compute_hvns({}) == []


def test_hvns_all_zero_volume_returns_empty() -> None:
    bins = _bins({1.0: (0, 0), 2.0: (0, 0)})
    assert compute_hvns(bins) == []


def test_hvns_single_bin_only_poc_returns_empty() -> None:
    # The lone bin is the POC, which is excluded -> no HVNs.
    bins = _bins({1.0: (5, 5)})
    assert compute_hvns(bins) == []


def test_hvns_unimodal_bell_shoulders_do_not_form_picket_fence() -> None:
    bins = _bins(
        {
            1.0: (50, 50),    # 100
            2.0: (400, 400),  # 800
            3.0: (475, 475),  # 950
            4.0: (500, 500),  # 1000 POC
            5.0: (450, 450),  # 900
            6.0: (400, 400),  # 800
            7.0: (50, 50),    # 100
        }
    )

    assert compute_hvns(bins, 9, min_separation=1.0) == []


def test_hvns_reports_secondary_distribution_with_same_node_shape() -> None:
    bins = _bins(
        {
            1.0: (5, 5),
            2.0: (50, 30),  # 80, delta 20
            3.0: (5, 5),
            4.0: (60, 40),  # 100 POC
            5.0: (5, 5),
            6.0: (40, 45),  # 85, delta -5
            7.0: (5, 5),
        }
    )

    result = compute_hvns(bins, 2, min_separation=1.0)

    assert result == [
        {"price": 6.0, "volume": 85, "delta": -5, "buy_volume": 40, "sell_volume": 45},
        {"price": 2.0, "volume": 80, "delta": 20, "buy_volume": 50, "sell_volume": 30},
    ]


def test_hvns_excludes_non_peak_bin_next_to_taller_neighbour() -> None:
    bins = _bins(
        {
            1.0: (5, 5),
            2.0: (50, 30),  # 80 local peak (taller than both neighbours)
            3.0: (25, 20),  # 45 shoulder, not a local peak (POC is taller)
            4.0: (60, 40),  # 100 POC
            5.0: (5, 5),
        }
    )

    result = compute_hvns(bins, 2, min_separation=1.0)

    assert result == [
        {"price": 2.0, "volume": 80, "delta": 20, "buy_volume": 50, "sell_volume": 30},
    ]


def test_hvns_plateau_merges_to_lowest_price_representative() -> None:
    bins = _bins(
        {
            1.0: (5, 5),
            2.0: (40, 40),  # plateau start
            3.0: (40, 40),  # plateau end
            4.0: (5, 5),
            5.0: (60, 40),  # 100 POC
        }
    )

    result = compute_hvns(bins, 9, min_separation=1.0)

    assert result == [
        {"price": 2.0, "volume": 80, "delta": 0, "buy_volume": 40, "sell_volume": 40},
    ]


def test_hvns_prominence_floor_excludes_24pct_and_includes_26pct() -> None:
    too_small = _bins(
        {
            1.0: (5, 5),
            2.0: (12, 12),  # 24, below 25% of POC
            3.0: (5, 5),
            4.0: (60, 40),  # 100 POC
        }
    )
    large_enough = _bins(
        {
            1.0: (5, 5),
            2.0: (13, 13),  # 26, above 25% of POC
            3.0: (5, 5),
            4.0: (60, 40),  # 100 POC
        }
    )

    assert compute_hvns(too_small, 9, min_separation=1.0) == []
    assert [h["price"] for h in compute_hvns(large_enough, 9, min_separation=1.0)] == [2.0]


def test_hvns_cap_and_separation_still_honored() -> None:
    bins = _bins(
        {
            1.0: (5, 5),
            2.0: (45, 45),  # 90
            3.0: (5, 5),
            4.0: (43, 42),  # 85, within separation of p2
            5.0: (5, 5),
            7.0: (44, 44),  # 88
            8.0: (5, 5),
            10.0: (60, 40),  # 100 POC
        }
    )

    no_sep = compute_hvns(bins, 6)
    assert [h["price"] for h in no_sep] == [2.0, 7.0, 4.0]

    declustered = compute_hvns(bins, 1, min_separation=2.0)
    assert [h["price"] for h in declustered] == [2.0]


def test_hvns_detect_on_the_bin_grid_and_decluster_on_a_wider_radius() -> None:
    """The two are different quantities and only coincided while there was one grid.

    ``grid_step`` is where a bin's neighbours are, so it has to be the bin width
    or _local_peak_nodes reads prices that are not bins. ``min_separation`` is
    how far apart two shelves must be to be two levels, which is a property of
    the instrument rather than of the histogram drawn over it. D272.

    Two bins in the fixture do the separating and each answers one question.
    **18.0** is a clean peak on any grid and sits exactly 2.0 from the POC, so it
    survives a 1.0 radius and not a 2.0 one; it is blind to ``grid_step``.
    **8.0** is a peak against its 1.0 neighbours and is not one against its 2.0
    neighbours, because 10.0 is taller; it is lost at DETECTION when the step
    widens, which no radius can undo, and it is far enough from every anchor
    that the radius never touches it. 10.0 itself is not a peak on the fine grid
    at all, since 11.0 is taller, so it only ever appears in the widened-step
    answer.
    """
    bins = _bins(
        {
            1.0: (5, 5),      # 10
            2.0: (30, 30),    # 60  peak A, far from everything
            3.0: (5, 5),
            4.0: (5, 5),
            5.0: (5, 5),
            6.0: (5, 5),
            7.0: (5, 5),
            8.0: (20, 20),    # 40  peak B, invisible on a 2.0 walk
            9.0: (5, 5),
            10.0: (25, 25),   # 50  the shoulder that hides B; not a peak itself
            11.0: (30, 25),   # 55  peak C
            12.0: (5, 5),
            13.0: (5, 5),
            14.0: (5, 5),
            15.0: (5, 5),
            16.0: (5, 5),
            17.0: (5, 5),
            18.0: (25, 20),   # 45  peak D, exactly 2.0 from the POC
            19.0: (5, 5),
            20.0: (60, 40),   # 100 POC
            21.0: (5, 5),
        }
    )

    # Radius equal to the grid, which is inert: every detected peak survives.
    assert [h["price"] for h in compute_hvns(bins, 9, min_separation=1.0, grid_step=1.0)] == [
        2.0,
        11.0,
        18.0,
        8.0,
    ]
    # Same detection, wider radius: only 18.0 falls into the POC's cluster.
    assert [h["price"] for h in compute_hvns(bins, 9, min_separation=2.0, grid_step=1.0)] == [
        2.0,
        11.0,
        8.0,
    ]
    # Detection driven by the radius instead, which is what shipped before D272.
    # B is gone at detection rather than at de-clustering, and 10.0 has taken its
    # place only to be de-clustered against C.
    assert [h["price"] for h in compute_hvns(bins, 9, min_separation=2.0)] == [2.0, 11.0]


# ── compute_lvns ────────────────────────────────────────────────────────────


def test_lvns_found_between_two_accepted_distributions() -> None:
    bins = _bins(
        {
            1.0: (5, 5),
            2.0: (50, 30),  # 80 HVN
            3.0: (6, 6),    # 12 LVN
            4.0: (60, 40),  # 100 POC
        }
    )
    hvns = compute_hvns(bins, 9, min_separation=1.0)

    assert compute_lvns(bins, hvns, grid_step=1.0) == [{"price": 3.0, "volume": 12}]


def test_lvns_none_on_unimodal_profile() -> None:
    bins = _bins(
        {
            1.0: (40, 40),
            2.0: (50, 50),
            3.0: (60, 60),
            4.0: (50, 50),
            5.0: (40, 40),
        }
    )

    assert compute_lvns(bins, compute_hvns(bins, 9, min_separation=1.0), grid_step=1.0) == []


# ── compute_top_volume_bins ──────────────────────────────────────────────────


def test_naked_pocs_later_session_touch_kills_candidacy() -> None:
    rows = [
        {
            "date": "2026-06-05",
            "poc": 2520.0,
            "session_low": 2510.0,
            "session_high": 2530.0,
        },
        {
            "date": "2026-06-04",
            "poc": 2500.0,
            "session_low": 2490.0,
            "session_high": 2505.0,
        },
        {
            "date": "2026-06-03",
            "poc": 2525.0,
            "session_low": 2518.0,
            "session_high": 2532.0,
        },
    ]

    result = compute_naked_pocs(rows)

    assert [poc["price"] for poc in result] == [2520.0, 2500.0]


def test_naked_pocs_missing_later_range_disqualifies_older_candidates() -> None:
    rows = [
        {
            "date": "2026-06-05",
            "poc": 2520.0,
            "session_low": 2510.0,
            "session_high": 2530.0,
        },
        {
            "date": "2026-06-04",
            "poc": 2500.0,
            "session_low": None,
            "session_high": None,
        },
        {
            "date": "2026-06-03",
            "poc": 2490.0,
            "session_low": 2480.0,
            "session_high": 2495.0,
        },
    ]

    result = compute_naked_pocs(rows)

    assert [poc["price"] for poc in result] == [2520.0, 2500.0]


def test_naked_pocs_newest_first_with_age_days() -> None:
    rows = [
        {
            "date": "2026-06-03",
            "poc": 2490.0,
            "session_low": 2480.0,
            "session_high": 2495.0,
        },
        {
            "date": "2026-06-05",
            "poc": 2520.0,
            "session_low": 2510.0,
            "session_high": 2530.0,
        },
        {
            "date": "2026-06-04",
            "poc": 2500.0,
            "session_low": 2485.0,
            "session_high": 2505.0,
        },
    ]

    result = compute_naked_pocs(rows)

    assert result == [
        {"price": 2520.0, "date": "2026-06-05", "age_days": 1},
        {"price": 2500.0, "date": "2026-06-04", "age_days": 2},
    ]


def test_top_volume_bins_empty_returns_empty() -> None:
    assert compute_top_volume_bins({}) == []


def test_top_volume_bins_includes_poc_no_decluster() -> None:
    # Unlike HVNs, the POC is INCLUDED and adjacent buckets are NOT de-clustered.
    # totals: p1=10 p2=80 p3=85(adjacent to POC) p4=100(POC) p5=10
    bins = _bins(
        {
            1.0: (5, 5),  # 10
            2.0: (50, 30),  # 80
            3.0: (40, 45),  # 85 (adjacent to POC, kept)
            4.0: (60, 40),  # 100 POC
            5.0: (5, 5),  # 10
        }
    )
    # Volume desc, lowest price on ties: p4(100) p3(85) p2(80) then p1/p5 (10).
    assert compute_top_volume_bins(bins, 10) == [4.0, 3.0, 2.0, 1.0, 5.0]


def test_top_volume_bins_caps_at_n_and_excludes_zero_volume() -> None:
    bins = _bins(
        {
            1.0: (50, 0),  # 50
            2.0: (40, 0),  # 40
            3.0: (30, 0),  # 30
            4.0: (0, 0),  # 0 -> excluded
        }
    )
    assert compute_top_volume_bins(bins, 2) == [1.0, 2.0]

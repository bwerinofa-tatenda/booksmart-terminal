"""Unit tests for VolumeProfileTracker.

Covers trade accumulation, grid rounding, get_state/snapshot wiring through the
pure analytics, prior-day handling, and session/rebin resets. Analytics math
itself is exercised in test_volume_profile_analytics.py; here we assert the
tracker delegates correctly and shapes the public dicts per spec.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from booksmart.core.types import Side, TradeEvent
from booksmart.indicators.volume_profile.config import VolumeProfileConfig
from booksmart.indicators.volume_profile.tracker import VolumeProfileTracker


def _trade(price: float, volume: int, side: Side) -> TradeEvent:
    return TradeEvent(
        instrument="GCM5",
        exchange_timestamp=datetime(2026, 6, 3, tzinfo=timezone.utc),
        price=price,
        volume=volume,
        side=side,
    )


def _feed_profile(tracker: VolumeProfileTracker) -> None:
    """Five-bin profile on a 2.5 grid (hand-computed expectations below).

    bin 2500.0: total 10 (5/5)
    bin 2502.5: total 80 (50/30) delta 20   <- HVN (local peak)
    bin 2505.0: total 10 (5/5)
    bin 2507.5: total 100 (60/40) delta 20  <- POC
    bin 2510.0: total 10 (5/5)
    total = 210
    """
    tracker.on_trade(_trade(2500.0, 5, Side.BUY))
    tracker.on_trade(_trade(2500.0, 5, Side.SELL))
    tracker.on_trade(_trade(2502.5, 50, Side.BUY))
    tracker.on_trade(_trade(2502.5, 30, Side.SELL))
    tracker.on_trade(_trade(2505.0, 5, Side.BUY))
    tracker.on_trade(_trade(2505.0, 5, Side.SELL))
    tracker.on_trade(_trade(2507.5, 60, Side.BUY))
    tracker.on_trade(_trade(2507.5, 40, Side.SELL))
    tracker.on_trade(_trade(2510.0, 5, Side.BUY))
    tracker.on_trade(_trade(2510.0, 5, Side.SELL))


# ── construction / config ─────────────────────────────────────────────────────


def test_init_defaults_to_for_gold_config() -> None:
    tracker = VolumeProfileTracker(bin_size=2.0)
    assert tracker.get_state()["value_area_pct"] == VolumeProfileConfig().value_area_pct


def test_init_accepts_explicit_config() -> None:
    cfg = VolumeProfileConfig(value_area_pct=0.55, max_hvns=2)
    tracker = VolumeProfileTracker(bin_size=2.5, config=cfg)
    assert tracker.get_state()["value_area_pct"] == 0.55


def test_from_heatmap_config_derives_bin_size_and_passes_vp_config() -> None:
    class _HM:
        cluster_ticks = 20
        tick_size = 0.10

    cfg = VolumeProfileConfig(value_area_pct=0.6, cluster_ticks=None)
    tracker = VolumeProfileTracker.from_heatmap_config(_HM(), cfg)
    # bin_size = 20 * 0.10 = 2.0 -> 2.53 rounds onto the 2.0 grid as 2.0.
    assert tracker._round_to_bin(2.53) == 2.0
    assert tracker.get_state()["value_area_pct"] == 0.6


def test_from_heatmap_config_without_vp_config_uses_gold() -> None:
    class _HM:
        cluster_ticks = 20
        tick_size = 0.10

    tracker = VolumeProfileTracker.from_heatmap_config(_HM())
    assert tracker.get_state()["value_area_pct"] == 0.70


def test_vp_cluster_ticks_wins_over_the_heatmap_grid() -> None:
    """The profile owns its bin width when its own config names one.

    The tick size still comes from the heatmap, because that is an instrument
    fact rather than a grid choice; only the tick COUNT is the profile's.
    """

    class _HM:
        cluster_ticks = 20
        tick_size = 0.10

    cfg = VolumeProfileConfig(cluster_ticks=10)
    tracker = VolumeProfileTracker.from_heatmap_config(_HM(), cfg)
    # The probe is a price the two grids DISAGREE about, which most prices are
    # not: 10 * 0.10 = 1.0 puts 3.4 on 3.0, while the heatmap's 20 * 0.10 = 2.0
    # puts it on 4.0. Rounding is nearest, not floor, so 3.4 / 2.0 is 1.7 and
    # rounds up.
    assert tracker._round_to_bin(3.4) == 3.0


def test_vp_falls_back_to_the_heatmap_grid_when_it_names_no_count() -> None:
    """An explicit None is the only way to ask for the borrow since D268.

    Before it, absent was the shipped state for every product and a bare
    ``VolumeProfileConfig()`` borrowed. The default is now GC's own 10, so a
    bare config OWNS its width and this test would silently stop testing the
    fallback if it kept passing one.
    """

    class _HM:
        cluster_ticks = 20
        tick_size = 0.10

    tracker = VolumeProfileTracker.from_heatmap_config(
        _HM(), VolumeProfileConfig(cluster_ticks=None)
    )
    assert tracker._round_to_bin(3.4) == 4.0
    assert tracker.owns_bin_size is False


def test_a_tracker_built_with_no_config_at_all_does_not_claim_a_width() -> None:
    """``from_heatmap_config(hm)`` borrows, and says so.

    ``__init__`` fabricates a ``VolumeProfileConfig()`` when handed none, and
    since D268 that carries GC's 10. Reading ``owns_bin_size`` off the fabricated
    default would report a choice nobody made while the width actually in force
    was the heatmap's, and the Telegram bucket write-back would then skip a
    profile that is sitting on the very grid it is changing.
    """

    class _HM:
        cluster_ticks = 20
        tick_size = 0.10

    tracker = VolumeProfileTracker.from_heatmap_config(_HM())
    assert tracker._round_to_bin(3.4) == 4.0
    assert tracker.owns_bin_size is False


def _peaks(tracker: VolumeProfileTracker) -> list[float]:
    """Prices of the published HVNs, read the way a consumer reads them."""
    return [node["price"] for node in tracker.get_state()["high_volume_nodes"]]


def _feed_four_shelves(tracker: VolumeProfileTracker) -> None:
    """The analytics fixture of the same name, fed through on_trade.

    Peaks at 2.0, 8.0, 11.0 and 18.0 with the POC at 20.0, on a 1.0 grid. 18.0
    sits exactly 2.0 from the POC, so it answers "how wide is the radius"; 8.0
    is hidden behind 10.0 on a 2.0 walk, so it answers "how wide is the
    detection step". Reasoning for each bin is in
    test_volume_profile_analytics.py, which computes the same three answers off
    the pure functions.
    """
    for price, buy, sell in (
        (1.0, 5, 5),
        (2.0, 30, 30),
        (3.0, 5, 5),
        (4.0, 5, 5),
        (5.0, 5, 5),
        (6.0, 5, 5),
        (7.0, 5, 5),
        (8.0, 20, 20),
        (9.0, 5, 5),
        (10.0, 25, 25),
        (11.0, 30, 25),
        (12.0, 5, 5),
        (13.0, 5, 5),
        (14.0, 5, 5),
        (15.0, 5, 5),
        (16.0, 5, 5),
        (17.0, 5, 5),
        (18.0, 25, 20),
        (19.0, 5, 5),
        (20.0, 60, 40),
        (21.0, 5, 5),
    ):
        tracker.on_trade(_trade(price, buy, Side.BUY))
        tracker.on_trade(_trade(price, sell, Side.SELL))


def test_hvn_separation_is_the_key_level_width_not_the_profile_bin() -> None:
    """A finer histogram must not turn one shelf into several levels. D272.

    The profile owns a $1.00 bin since D268 while the heatmap's grid, which is
    also the Telegram key-level bucket and construction's ``level_grid_ticks``,
    stays at $2.00. That coarser number is the system's existing answer to "how
    far apart are two distinct levels", so it is the one the de-clustering radius
    takes; the bin width keeps only the job it cannot delegate, which is saying
    where a peak's neighbours are.

    Measured consequence of getting this wrong, over nine sessions on the three
    products: 23 published HVNs became 51, and the ``max_hvns`` cap went from
    binding on one session to binding on four.
    """

    class _HM:
        cluster_ticks = 20
        tick_size = 0.10

    tracker = VolumeProfileTracker.from_heatmap_config(
        _HM(), VolumeProfileConfig(cluster_ticks=10, min_occupied_bins=1)
    )
    _feed_four_shelves(tracker)

    assert tracker._bin_size == 1.0
    assert _peaks(tracker) == [2.0, 11.0, 8.0]


def test_a_borrowed_grid_leaves_the_separation_equal_to_the_bin() -> None:
    """No owned width means no divergence to reconcile, so nothing moves.

    This is the arm that keeps the change from being a blanket coarsening: a
    tracker on the heatmap's own grid published these three peaks before D272 and
    publishes them after.
    """

    class _HM:
        cluster_ticks = 10
        tick_size = 0.10

    tracker = VolumeProfileTracker.from_heatmap_config(
        _HM(), VolumeProfileConfig(cluster_ticks=None, min_occupied_bins=1)
    )
    _feed_four_shelves(tracker)

    assert tracker._bin_size == 1.0
    assert tracker.owns_bin_size is False
    assert _peaks(tracker) == [2.0, 11.0, 18.0, 8.0]


def test_a_rebin_carries_the_separation_with_it_on_a_borrowed_grid() -> None:
    """A typed bucket width is the new answer to both questions at once. D272.

    set_bin_size is the Telegram key-levels write-back and is only reachable for
    a profile sitting on the heatmap's own grid, where the bin and the radius
    were equal coming in. Leaving the radius behind would hold it at the old
    bucket while the bins moved to the new one, which is the divergence this
    whole item exists to remove, arrived at from the other side.
    """

    class _HM:
        cluster_ticks = 20
        tick_size = 0.10

    tracker = VolumeProfileTracker.from_heatmap_config(
        _HM(), VolumeProfileConfig(cluster_ticks=None, min_occupied_bins=1)
    )
    assert tracker._bin_size == 2.0
    tracker.set_bin_size(1.0)
    _feed_four_shelves(tracker)

    # The radius followed to 1.0, where it is inert, so all four peaks publish.
    # Held at the old 2.0 it would reject 18.0, exactly 2.0 from the POC.
    assert _peaks(tracker) == [2.0, 11.0, 18.0, 8.0]


# ── on_trade accumulation + buy/sell split ────────────────────────────────────


def _no_floor(**overrides: object) -> VolumeProfileConfig:
    """Switch the participation floor off for the toy profiles in this file.

    These tests predate the floor and are about accumulation and analytics
    wiring, not about when a value area is publishable, and their hand-computed
    profiles are 3 to 5 bins deep. Disabling it explicitly keeps each one
    testing what its name says. The floor itself is pinned at the end of this
    file, so weakening it there would go red rather than quietly pass here.
    """
    return VolumeProfileConfig(min_occupied_bins=0, **overrides)  # type: ignore[arg-type]


def test_on_trade_accumulates_total_and_buy_sell_split() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5, config=_no_floor())
    tracker.on_trade(_trade(2500.0, 30, Side.BUY))
    tracker.on_trade(_trade(2500.0, 10, Side.SELL))
    assert tracker.get_volume_at_bin(2500.0) == 40
    state = tracker.get_state()
    assert state["poc"] == 2500.0
    assert state["poc_volume"] == 40
    assert state["poc_delta"] == 20  # 30 buy - 10 sell


def test_on_trade_tracks_session_high_low() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)
    tracker.on_trade(_trade(2501.3, 1, Side.BUY))
    tracker.on_trade(_trade(2499.1, 1, Side.SELL))
    tracker.on_trade(_trade(2503.7, 1, Side.BUY))
    assert tracker.session_high == 2503.7
    assert tracker.session_low == 2499.1


def test_seed_bar_spreads_each_side_exactly_and_remainder_to_close_bin() -> None:
    tracker = VolumeProfileTracker(bin_size=2.0)
    ts = datetime(2026, 6, 3, 10, 0, tzinfo=timezone.utc)

    tracker.seed_bar(
        low=100.0,
        high=104.0,
        close=102.0,
        buy_volume=10,
        sell_volume=8,
        timestamp=ts,
    )

    snap = tracker.snapshot(date(2026, 6, 3), "GCM5")
    assert snap is not None
    assert snap["price_buckets"] == [
        {"price": 100.0, "volume": 5, "buy_volume": 3, "sell_volume": 2},
        {"price": 102.0, "volume": 8, "buy_volume": 4, "sell_volume": 4},
        {"price": 104.0, "volume": 5, "buy_volume": 3, "sell_volume": 2},
    ]
    assert snap["total_volume"] == 18


def test_seed_bar_tracks_true_high_low_and_coverage() -> None:
    tracker = VolumeProfileTracker(bin_size=2.0)
    first = datetime(2026, 6, 3, 10, 0, tzinfo=timezone.utc)
    last = datetime(2026, 6, 3, 10, 5, tzinfo=timezone.utc)

    tracker.seed_bar(
        low=99.5,
        high=104.5,
        close=102.0,
        buy_volume=10,
        sell_volume=8,
        timestamp=last,
    )
    tracker.seed_bar(
        low=98.5,
        high=101.5,
        close=100.0,
        buy_volume=4,
        sell_volume=2,
        timestamp=first,
    )

    state = tracker.get_state()
    assert state["session_high"] == 104.5
    assert state["session_low"] == 98.5
    assert state["coverage_start"] == first.isoformat()
    assert state["coverage_end"] == last.isoformat()


def test_seed_bar_high_less_than_low_falls_back_to_close_lump() -> None:
    tracker = VolumeProfileTracker(bin_size=2.0)
    ts = datetime(2026, 6, 3, 10, 0, tzinfo=timezone.utc)

    tracker.seed_bar(
        low=104.0,
        high=100.0,
        close=102.0,
        buy_volume=5,
        sell_volume=4,
        timestamp=ts,
    )

    assert tracker.get_volume_at_bin(102.0) == 9
    state = tracker.get_state()
    assert state["session_high"] == 102.0
    assert state["session_low"] == 102.0


def test_seed_bar_wide_range_falls_back_to_close_lump() -> None:
    tracker = VolumeProfileTracker(bin_size=2.0)
    ts = datetime(2026, 6, 3, 10, 0, tzinfo=timezone.utc)

    tracker.seed_bar(
        low=100.0,
        high=151.0,
        close=120.0,
        buy_volume=3,
        sell_volume=2,
        timestamp=ts,
    )

    assert tracker.get_volume_at_bin(120.0) == 5
    assert tracker.get_state()["total_volume"] == 5


def test_seed_bar_close_non_positive_skips() -> None:
    tracker = VolumeProfileTracker(bin_size=2.0)
    ts = datetime(2026, 6, 3, 10, 0, tzinfo=timezone.utc)

    tracker.seed_bar(
        low=100.0,
        high=104.0,
        close=0.0,
        buy_volume=10,
        sell_volume=8,
        timestamp=ts,
    )

    state = tracker.get_state()
    assert state["total_volume"] == 0
    assert state["coverage_start"] is None
    assert state["coverage_end"] is None


# ── _round_to_bin grid ────────────────────────────────────────────────────────


def test_round_to_bin_snaps_to_grid() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)
    assert tracker._round_to_bin(2501.2) == 2500.0
    assert tracker._round_to_bin(2501.3) == 2502.5
    assert tracker._round_to_bin(2503.74) == 2502.5
    assert tracker._round_to_bin(2503.76) == 2505.0


def test_on_trade_groups_near_prices_into_same_bin() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)
    tracker.on_trade(_trade(2502.5, 4, Side.BUY))
    tracker.on_trade(_trade(2503.0, 6, Side.BUY))  # rounds to 2502.5
    assert tracker.get_volume_at_bin(2502.5) == 10


# ── get_state: empty ──────────────────────────────────────────────────────────


def test_get_state_empty_is_none_safe() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)
    state = tracker.get_state("GCM5")
    assert state == {
        "instrument": "GCM5",
        "total_volume": 0,
        "poc": None,
        "poc_volume": None,
        "poc_delta": None,
        "value_area_high": None,
        "value_area_low": None,
        "value_area_pct": 0.70,
        "developing_value_area_low": None,
        "developing_value_area_high": None,
        "developing_poc": None,
        "developing_coverage_minutes": None,
        "session_high": None,
        "session_low": None,
        "coverage_start": None,
        "coverage_end": None,
        "high_volume_nodes": [],
        "low_volume_nodes": [],
        "price_buckets": [],
        "prior_day": None,
        "naked_prior_pocs": [],
    }


# ── get_state: populated (POC / VA / HVN wired through) ────────────────────────


def test_get_state_populated_wires_poc_va_hvn() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5, config=_no_floor())
    _feed_profile(tracker)
    state = tracker.get_state("GCM5")

    assert state["instrument"] == "GCM5"
    assert state["total_volume"] == 210
    assert state["poc"] == 2507.5
    assert state["poc_volume"] == 100
    assert state["poc_delta"] == 20
    # value area: target 147 -> expands to [2502.5, 2510.0]
    assert state["value_area_low"] == 2502.5
    assert state["value_area_high"] == 2510.0
    assert state["session_high"] == 2510.0
    assert state["session_low"] == 2500.0
    # HVN: threshold 70, POC excluded -> only the 2502.5 local peak.
    assert state["high_volume_nodes"] == [
        {
            "price": 2502.5,
            "volume": 80,
            "delta": 20,
            "buy_volume": 50,
            "sell_volume": 30,
        }
    ]
    assert state["low_volume_nodes"] == [{"price": 2505.0, "volume": 10}]


def test_get_state_respects_config_max_hvns() -> None:
    cfg = _no_floor(max_hvns=1)
    tracker = VolumeProfileTracker(bin_size=2.5, config=cfg)
    _feed_profile(tracker)
    assert len(tracker.get_state()["high_volume_nodes"]) == 1


# ── get_top_volume_bins (confluence tagging source) ───────────────────────────


def test_get_top_volume_bins_includes_poc_and_caps_at_n() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)
    _feed_profile(tracker)
    # Volume desc, lowest price on ties; POC (2507.5) included, no de-cluster.
    assert tracker.get_top_volume_bins(3) == [2507.5, 2502.5, 2500.0]


def test_get_top_volume_bins_empty_is_empty() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)
    assert tracker.get_top_volume_bins(10) == []


# ── snapshot ──────────────────────────────────────────────────────────────────


def test_snapshot_empty_returns_none() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)
    assert tracker.snapshot(date(2026, 6, 3), "GCM5") is None


def test_snapshot_zero_volume_returns_none() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)
    tracker.on_trade(_trade(2500.0, 0, Side.BUY))  # bin exists but total_volume 0
    assert tracker.snapshot(date(2026, 6, 3), "GCM5") is None


def test_snapshot_populated_shape_and_buckets() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)
    _feed_profile(tracker)
    snap = tracker.snapshot(date(2026, 6, 3), "GCM5")

    assert snap["date"] == "2026-06-03"  # iso string
    assert snap["instrument"] == "GCM5"
    assert snap["poc"] == 2507.5
    assert snap["value_area_low"] == 2502.5
    assert snap["value_area_high"] == 2510.0
    assert snap["session_high"] == 2510.0
    assert snap["session_low"] == 2500.0
    assert snap["total_volume"] == 210
    # full bucket list, ascending by price, with buy/sell split.
    assert snap["price_buckets"] == [
        {"price": 2500.0, "volume": 10, "buy_volume": 5, "sell_volume": 5},
        {"price": 2502.5, "volume": 80, "buy_volume": 50, "sell_volume": 30},
        {"price": 2505.0, "volume": 10, "buy_volume": 5, "sell_volume": 5},
        {"price": 2507.5, "volume": 100, "buy_volume": 60, "sell_volume": 40},
        {"price": 2510.0, "volume": 10, "buy_volume": 5, "sell_volume": 5},
    ]


def test_snapshot_accepts_iso_string_date() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)
    _feed_profile(tracker)
    snap = tracker.snapshot("2026-06-03", "GCM5")
    assert snap["date"] == "2026-06-03"


# ── price_buckets on the live state (VP/DP sprint V1) ─────────────────────────


def test_get_state_price_buckets_match_the_snapshot_exactly() -> None:
    """The live frame and the persisted row must carry the SAME distribution.

    The two are built twenty lines apart in one file and are read by two
    different consumers, so this asserts identity rather than shape: if the
    live path ever grows its own comprehension, the two drift silently and
    the chart draws a profile that disagrees with the stored one.
    """
    tracker = VolumeProfileTracker(bin_size=2.5)
    tracker.on_trade(_trade(2500.0, 5, Side.BUY))
    tracker.on_trade(_trade(2502.5, 30, Side.SELL))
    tracker.on_trade(_trade(2505.0, 12, Side.BUY))

    state = tracker.get_state("GCM5")
    snap = tracker.snapshot(date(2026, 6, 3), "GCM5")

    assert state["price_buckets"] == [
        {"price": 2500.0, "volume": 5, "buy_volume": 5, "sell_volume": 0},
        {"price": 2502.5, "volume": 30, "buy_volume": 0, "sell_volume": 30},
        {"price": 2505.0, "volume": 12, "buy_volume": 12, "sell_volume": 0},
    ]
    assert state["price_buckets"] == snap["price_buckets"]


def test_get_state_publishes_price_buckets_below_the_occupied_bin_floor() -> None:
    """The participation floor gates the ESTIMATES, never the raw distribution.

    Three occupied bins is under the default floor of eight, so POC and the
    value area come back None by design. The buckets are a sum per bin, which
    is honest at any bin count, exactly as session_high and total_volume are.
    """
    tracker = VolumeProfileTracker(bin_size=2.5)
    tracker.on_trade(_trade(2500.0, 5, Side.BUY))
    tracker.on_trade(_trade(2502.5, 30, Side.SELL))
    tracker.on_trade(_trade(2505.0, 12, Side.BUY))

    state = tracker.get_state("GCM5")

    assert state["poc"] is None
    assert state["value_area_high"] is None
    assert state["value_area_low"] is None
    assert len(state["price_buckets"]) == 3
    assert sum(bucket["volume"] for bucket in state["price_buckets"]) == state["total_volume"]


def test_get_state_price_buckets_empty_when_nothing_traded() -> None:
    assert VolumeProfileTracker(bin_size=2.5).get_state("GCM5")["price_buckets"] == []


# ── set_prior_day ─────────────────────────────────────────────────────────────


def test_set_prior_day_from_snapshot_reflected_in_get_state() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)
    _feed_profile(tracker)
    prior = tracker.snapshot(date(2026, 6, 2), "GCM5")
    tracker.set_prior_day(prior)
    assert tracker.get_state()["prior_day"] == {
        "date": "2026-06-02",
        "poc": 2507.5,
        "value_area_high": 2510.0,
        "value_area_low": 2502.5,
        "session_high": 2510.0,
        "session_low": 2500.0,
    }


def test_set_prior_day_from_state_dict_has_no_date() -> None:
    src = VolumeProfileTracker(bin_size=2.5, config=_no_floor())
    _feed_profile(src)
    tracker = VolumeProfileTracker(bin_size=2.5, config=_no_floor())
    tracker.set_prior_day(src.get_state())  # state dict has no "date" key
    assert tracker.get_state()["prior_day"] == {
        "date": None,
        "poc": 2507.5,
        "value_area_high": 2510.0,
        "value_area_low": 2502.5,
        "session_high": 2510.0,
        "session_low": 2500.0,
    }


def test_set_prior_day_none_clears() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)
    tracker.set_prior_day({"date": "2026-06-02", "poc": 1.0})
    tracker.set_prior_day(None)
    assert tracker.get_state()["prior_day"] is None


# ── reset_session / set_bin_size ──────────────────────────────────────────────


def test_coverage_lifecycle_empty_trade_and_reset() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)
    assert tracker.get_state()["coverage_start"] is None
    first = _trade(2500.0, 1, Side.BUY)
    tracker.on_trade(first)

    assert tracker.get_state()["coverage_start"] == first.exchange_timestamp.isoformat()
    assert tracker.get_state()["coverage_end"] == first.exchange_timestamp.isoformat()

    tracker.reset_session()
    state = tracker.get_state()
    assert state["coverage_start"] is None
    assert state["coverage_end"] is None


def test_set_naked_pocs_newest_first_cap_three() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)
    tracker.set_naked_pocs(
        [
            {"price": 2500.0, "date": "2026-06-05", "age_days": 1},
            {"price": 2490.0, "date": "2026-06-04", "age_days": 2},
            {"price": 2480.0, "date": "2026-06-03", "age_days": 3},
            {"price": 2470.0, "date": "2026-06-02", "age_days": 4},
        ]
    )

    assert tracker.get_state()["naked_prior_pocs"] == [
        {"price": 2500.0, "date": "2026-06-05", "age_days": 1},
        {"price": 2490.0, "date": "2026-06-04", "age_days": 2},
        {"price": 2480.0, "date": "2026-06-03", "age_days": 3},
    ]


def test_naked_pocs_touched_by_live_session_range_drop_from_state() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)
    tracker.set_naked_pocs(
        [
            {"price": 2502.5, "date": "2026-06-05", "age_days": 1},
            {"price": 2490.0, "date": "2026-06-04", "age_days": 2},
        ]
    )
    tracker.on_trade(_trade(2500.0, 1, Side.BUY))
    tracker.on_trade(_trade(2505.0, 1, Side.SELL))

    assert tracker.get_state()["naked_prior_pocs"] == [
        {"price": 2490.0, "date": "2026-06-04", "age_days": 2},
    ]


def test_reset_session_clears_bins_and_range() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)
    _feed_profile(tracker)
    tracker.reset_session()
    state = tracker.get_state()
    assert state["total_volume"] == 0
    assert state["poc"] is None
    assert state["session_high"] is None
    assert state["session_low"] is None
    assert tracker.get_volume_at_bin(2507.5) == 0


def test_set_bin_size_rebins_and_clears() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)
    _feed_profile(tracker)
    tracker.set_bin_size(5.0)
    assert tracker.get_state()["total_volume"] == 0
    # new grid in effect after clear
    tracker.on_trade(_trade(2502.0, 7, Side.BUY))  # rounds to 2500.0 on 5.0 grid
    assert tracker.get_volume_at_bin(2500.0) == 7


def test_set_bin_size_no_change_is_noop() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)
    _feed_profile(tracker)
    tracker.set_bin_size(2.5)  # same size -> data preserved
    assert tracker.get_state()["total_volume"] == 210


# ── developing (rolling) value area ────────────────────────────────────────────


def _dev_config(**overrides) -> VolumeProfileConfig:
    base = {
        "developing_va_enabled": True,
        "developing_window_minutes": 120,
        "developing_slice_minutes": 30,
        "developing_min_coverage_minutes": 30,
        # Toy profiles here too: the developing band has its own coverage gate,
        # which is what these tests are about, so leave the settled one open.
        "min_occupied_bins": 0,
    }
    base.update(overrides)
    return VolumeProfileConfig(**base)


def _dev_trade(price: float, volume: int, side: Side, ts: datetime) -> TradeEvent:
    return TradeEvent(
        instrument="GCM5",
        exchange_timestamp=ts,
        price=price,
        volume=volume,
        side=side,
    )


def test_developing_disabled_keeps_no_slices() -> None:
    # Explicitly disabled since F8a (2026-08-21) turned the DEFAULT on. The
    # disabled path is still a real path and still worth pinning; it just has to
    # be asked for now rather than inherited.
    tracker = VolumeProfileTracker(
        bin_size=2.5, config=VolumeProfileConfig(developing_va_enabled=False)
    )
    base = datetime(2026, 6, 3, 12, 0, tzinfo=timezone.utc)
    tracker.on_trade(_dev_trade(2500.0, 10, Side.BUY, base))
    assert len(tracker._developing_slices) == 0


def test_developing_eviction_drops_out_of_window_slices() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5, config=_dev_config())
    base = datetime(2026, 6, 3, 12, 0, tzinfo=timezone.utc)
    # One trade 3 hours before the latest -> its slice is past the 120m window.
    tracker.on_trade(_dev_trade(2400.0, 10, Side.BUY, base))
    tracker.on_trade(_dev_trade(2500.0, 10, Side.BUY, base + timedelta(hours=3)))

    merged = tracker._developing_merged_bins()
    assert 2400.0 not in merged  # old slice evicted
    assert 2500.0 in merged


def test_developing_out_of_order_trade_lands_in_correct_slice() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5, config=_dev_config())
    base = datetime(2026, 6, 3, 12, 0, tzinfo=timezone.utc)
    # Newest first, then an earlier (still in-window) trade arrives out of order.
    tracker.on_trade(_dev_trade(2500.0, 10, Side.BUY, base + timedelta(minutes=40)))
    tracker.on_trade(_dev_trade(2490.0, 10, Side.BUY, base + timedelta(minutes=5)))

    indices = [slc.slice_index for slc in tracker._developing_slices]
    assert indices == sorted(indices)  # kept in ascending order
    assert len(tracker._developing_slices) == 2
    merged = tracker._developing_merged_bins()
    assert merged[2490.0].total_volume == 10
    assert merged[2500.0].total_volume == 10


def test_developing_out_of_order_same_slice_merges() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5, config=_dev_config())
    base = datetime(2026, 6, 3, 12, 0, tzinfo=timezone.utc)
    tracker.on_trade(_dev_trade(2500.0, 10, Side.BUY, base + timedelta(minutes=20)))
    tracker.on_trade(_dev_trade(2500.0, 5, Side.SELL, base + timedelta(minutes=2)))

    assert len(tracker._developing_slices) == 1  # same 30m slice
    merged = tracker._developing_merged_bins()
    assert merged[2500.0].total_volume == 15


def test_reset_session_preserves_developing_but_clears_bins() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5, config=_dev_config())
    base = datetime(2026, 6, 3, 12, 0, tzinfo=timezone.utc)
    tracker.on_trade(_dev_trade(2500.0, 10, Side.BUY, base))

    tracker.reset_session()

    assert tracker.get_state()["total_volume"] == 0  # session bins cleared
    assert len(tracker._developing_slices) == 1  # developing persists
    assert tracker._developing_merged_bins()[2500.0].total_volume == 10


def test_reset_session_contract_roll_clears_developing() -> None:
    # On a monthly contract roll the instrument changes, so the developing
    # window must be wiped — old-contract price levels must not leak in.
    tracker = VolumeProfileTracker(bin_size=2.5, config=_dev_config())
    base = datetime(2026, 6, 3, 12, 0, tzinfo=timezone.utc)

    # Old contract (~2400): enough coverage to populate the developing VA.
    tracker.on_trade(_dev_trade(2400.0, 100, Side.BUY, base))
    tracker.on_trade(_dev_trade(2402.5, 90, Side.BUY, base + timedelta(minutes=20)))
    tracker.on_trade(_dev_trade(2402.5, 80, Side.SELL, base + timedelta(minutes=40)))

    tracker.reset_session(clear_developing=True)

    assert len(tracker._developing_slices) == 0
    assert tracker._developing_latest_ts is None

    # New contract (~2435): the developing VA must reflect ONLY new levels.
    new = base + timedelta(minutes=50)
    tracker.on_trade(_dev_trade(2435.0, 100, Side.BUY, new))
    tracker.on_trade(_dev_trade(2437.5, 90, Side.BUY, new + timedelta(minutes=20)))
    tracker.on_trade(_dev_trade(2437.5, 80, Side.SELL, new + timedelta(minutes=40)))

    merged = tracker._developing_merged_bins()
    assert set(merged) == {2435.0, 2437.5}  # no 2400-era levels survive
    state = tracker.get_state()
    assert state["developing_value_area_low"] is not None
    assert state["developing_value_area_low"] >= 2435.0
    assert state["developing_value_area_high"] <= 2437.5
    assert state["developing_poc"] in (2435.0, 2437.5)


def test_reset_session_default_preserves_developing_across_daily_reset() -> None:
    # The daily 22:00 UTC reset on the SAME contract must preserve the rolling
    # developing window (default clear_developing=False).
    tracker = VolumeProfileTracker(bin_size=2.5, config=_dev_config())
    base = datetime(2026, 6, 3, 12, 0, tzinfo=timezone.utc)
    tracker.on_trade(_dev_trade(2500.0, 100, Side.BUY, base))
    tracker.on_trade(_dev_trade(2502.5, 90, Side.BUY, base + timedelta(minutes=20)))
    tracker.on_trade(_dev_trade(2502.5, 80, Side.SELL, base + timedelta(minutes=40)))

    state_before = tracker.get_state()
    assert state_before["developing_value_area_low"] is not None

    tracker.reset_session()  # default -> developing preserved

    assert tracker.get_state()["total_volume"] == 0  # session bins cleared
    merged = tracker._developing_merged_bins()
    assert set(merged) == {2500.0, 2502.5}  # developing window survives
    state_after = tracker.get_state()
    assert state_after["developing_value_area_low"] == state_before["developing_value_area_low"]
    assert state_after["developing_value_area_high"] == state_before["developing_value_area_high"]
    assert state_after["developing_poc"] == state_before["developing_poc"]


def test_developing_coverage_measured_from_first_trade_not_floored_slice() -> None:
    # Two trades ~2 min apart but straddling a 30m slice boundary. The floored
    # slice start would report ~31 min (spuriously passing the 30m floor); the
    # real span is ~2 min, so the developing VA must stay None.
    tracker = VolumeProfileTracker(bin_size=2.5, config=_dev_config())
    # 12:29:00 sits in the 12:00-12:30 slice; 12:31:00 in the next slice.
    first = datetime(2026, 6, 3, 12, 29, tzinfo=timezone.utc)
    second = datetime(2026, 6, 3, 12, 31, tzinfo=timezone.utc)
    tracker.on_trade(_dev_trade(2500.0, 10, Side.BUY, first))
    tracker.on_trade(_dev_trade(2502.5, 10, Side.BUY, second))

    # Two distinct slices, but only ~2 min of real coverage.
    assert len(tracker._developing_slices) == 2
    state = tracker.get_state()
    assert state["developing_value_area_low"] is None
    assert state["developing_value_area_high"] is None
    assert state["developing_poc"] is None
    assert state["developing_coverage_minutes"] is None


def test_set_bin_size_clears_developing() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5, config=_dev_config())
    base = datetime(2026, 6, 3, 12, 0, tzinfo=timezone.utc)
    tracker.on_trade(_dev_trade(2500.0, 10, Side.BUY, base))

    tracker.set_bin_size(5.0)

    assert len(tracker._developing_slices) == 0
    assert tracker._developing_latest_ts is None


def test_developing_state_keys_none_when_flag_off_even_if_populated() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5)  # default config -> disabled
    _feed_profile(tracker)
    state = tracker.get_state()
    assert state["developing_value_area_low"] is None
    assert state["developing_value_area_high"] is None
    assert state["developing_poc"] is None
    assert state["developing_coverage_minutes"] is None


def test_developing_state_none_when_coverage_below_min() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5, config=_dev_config())
    base = datetime(2026, 6, 3, 12, 0, tzinfo=timezone.utc)
    # Only ~10 minutes of coverage -> below the 30m floor.
    tracker.on_trade(_dev_trade(2500.0, 10, Side.BUY, base))
    tracker.on_trade(_dev_trade(2502.5, 10, Side.BUY, base + timedelta(minutes=10)))

    state = tracker.get_state()
    assert state["developing_value_area_low"] is None
    assert state["developing_value_area_high"] is None
    assert state["developing_poc"] is None
    assert state["developing_coverage_minutes"] is None


def test_developing_va_narrower_than_session_va_with_coverage() -> None:
    tracker = VolumeProfileTracker(bin_size=2.5, config=_dev_config())
    base = datetime(2026, 6, 3, 8, 0, tzinfo=timezone.utc)

    # Morning leg (outside the trailing window): builds a WIDE session VA.
    for price in (2400.0, 2402.5, 2405.0, 2407.5, 2410.0):
        tracker.on_trade(_dev_trade(price, 50, Side.BUY, base))

    # Recent leg (within the window, >=30 min span): a TIGHT two-area cluster.
    recent = base + timedelta(hours=3)
    tracker.on_trade(_dev_trade(2500.0, 100, Side.BUY, recent))
    tracker.on_trade(_dev_trade(2502.5, 90, Side.BUY, recent + timedelta(minutes=20)))
    tracker.on_trade(_dev_trade(2502.5, 80, Side.SELL, recent + timedelta(minutes=40)))

    state = tracker.get_state()
    s_width = state["value_area_high"] - state["value_area_low"]
    d_width = state["developing_value_area_high"] - state["developing_value_area_low"]
    assert d_width < s_width  # developing VA is narrower than the all-session VA
    assert state["developing_poc"] is not None
    # ~40 minutes of recent coverage (morning leg evicted from the window).
    assert 35.0 <= state["developing_coverage_minutes"] <= 45.0


# ── The participation floor (min_occupied_bins) ───────────────────────────────
#
# Operator ruling 2026-08-05: the producer publishes None when the profile holds
# too few occupied bins, so every consumer fails closed at once instead of each
# one guessing. Measurement, controls and the per-product calibration are in
# tasks/va-trigger-state-2026-08-05.md.


def _gc_tracker(**overrides: object) -> VolumeProfileTracker:
    """A tracker on the REAL GC grid, built the way main.py builds it.

    main.py constructs through ``from_heatmap_config``, so the bin is the
    profile's own ``cluster_ticks`` times the heatmap's ``tick_size``. Deriving
    the fixture from the two configs instead of writing 1.0 by hand means it
    moves if the grid moves: a fixture built on a grid production does not use
    certifies nothing. The floor is left at its default here for the same
    reason.
    """
    from booksmart.indicators.liquidity.config import HeatmapConfig

    return VolumeProfileTracker.from_heatmap_config(
        HeatmapConfig(), VolumeProfileConfig(**overrides)  # type: ignore[arg-type]
    )


def test_gc_fixture_grid_is_the_production_grid() -> None:
    """Guards the fixtures below: a bin count only means something at a fixed bin.

    $1.00 since D268, down from $2.00, and the floor doubled with it so the two
    still describe the same 160 ticks of range.
    """
    assert _gc_tracker()._bin_size == 1.0
    assert _gc_tracker()._config.min_occupied_bins == 16


def test_get_state_gates_the_estimates_below_the_occupied_bin_floor() -> None:
    """Three occupied bins is not a value area and must not be published as one.

    ``compute_value_area`` expands from the POC across OCCUPIED bins, so with K
    of them the boundary can take at most K distinct values. At K=3 the value
    area IS the profile, and "price outside value" degenerates into "price
    outside the session", which is the opposite trade to the one a fade intends.
    Four settled production profiles carried K of 3, 3, 5 and 5.
    """
    tracker = _gc_tracker()
    for price in (2500.0, 2502.0, 2504.0):
        tracker.on_trade(_trade(price, 50, Side.BUY))
    assert len(tracker._bins) == 3

    state = tracker.get_state()
    assert state["value_area_high"] is None
    assert state["value_area_low"] is None
    assert state["poc"] is None
    assert state["poc_volume"] is None
    assert state["poc_delta"] is None
    assert state["high_volume_nodes"] == []
    assert state["low_volume_nodes"] == []


def test_get_state_publishes_the_estimates_once_the_floor_is_met() -> None:
    """Positive control, built by ADDING real trades until the floor is cleared.

    Not by loosening the case above until the guard admits it: a control built
    that way never gets touched by mutation, so green would only mean the test
    and the bug agree. Same grid, same producer, same call, one variable moved
    (3 occupied bins to 16).
    """
    from booksmart.indicators.volume_profile.analytics import compute_value_area

    tracker = _gc_tracker()
    for i in range(16):
        tracker.on_trade(_trade(2500.0 + 2.0 * i, 50 + i, Side.BUY))
    assert len(tracker._bins) == 16

    state = tracker.get_state()
    assert state["poc"] is not None
    # The published band is the analytics' own answer, not a re-derivation here.
    val, vah = compute_value_area(tracker._bins, tracker._config.value_area_pct)
    assert (state["value_area_low"], state["value_area_high"]) == (val, vah)


def test_the_floor_gates_estimates_but_not_observations() -> None:
    """The ruled scope: a min, a max and a sum are honest at any K, so they ship.

    Pins the line so a later widening of the gate goes red here instead of
    silently blinding consumers that only ever wanted the session extremes.
    """
    tracker = _gc_tracker()
    tracker.on_trade(_trade(2500.0, 40, Side.BUY))
    tracker.on_trade(_trade(2504.0, 60, Side.SELL))

    state = tracker.get_state()
    assert state["value_area_high"] is None
    assert state["total_volume"] == 100
    assert state["session_high"] == 2504.0
    assert state["session_low"] == 2500.0
    assert state["coverage_start"] is not None
    assert state["coverage_end"] is not None


def _resolved_vp(monkeypatch, tmp_path):
    """The three product templates through the loader the runtime actually uses.

    Guards the inert-edit trap: ES and NQ resolve ``-draft.yaml`` while
    ``gc-draft.yaml`` DOES NOT EXIST, so GC's values have to live in
    ``gc-default.yaml``. A value put in the wrong file fails here instead of
    shipping silently and reading as refuted.
    """
    from booksmart.config import load_volume_profile_config
    from booksmart.products.templates import TEMPLATES_DIR, load_template

    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("VOLUME_PROFILE_MIN_OCCUPIED_BINS", raising=False)
    monkeypatch.delenv("VOLUME_PROFILE_CLUSTER_TICKS", raising=False)

    return {
        name: load_volume_profile_config(load_template(TEMPLATES_DIR / f"{name}.yaml"))
        for name in ("es-draft", "gc-default", "nq-draft")
    }


def test_each_product_template_resolves_its_own_floor(monkeypatch, tmp_path) -> None:
    """ES 20 / GC 16 / NQ 18, resolved through the loader the runtime uses.

    The floor is per product because the grid is (ES 1.00, GC 1.00, NQ 5.00),
    so one constant cannot serve all three.
    """
    resolved = _resolved_vp(monkeypatch, tmp_path)

    assert {n: c.min_occupied_bins for n, c in resolved.items()} == {
        "es-draft": 20, "gc-default": 16, "nq-draft": 18,
    }


def test_each_product_template_resolves_its_own_bin_width(monkeypatch, tmp_path) -> None:
    """ES 4 / GC 10 / NQ 20 ticks, which is the profile's OWN grid (D268).

    Not the liquidity heatmap's ``cluster_ticks``, which stays 16 / 20 / 60:
    that count is also the key-level bucket, the specialist co-location grid and
    the construction ``level_grid_ticks``, and refining the picture must not
    refine those. A value dropped into the heatmap section instead of the
    volume-profile one resolves to the wrong number here.
    """
    resolved = _resolved_vp(monkeypatch, tmp_path)

    assert {n: c.cluster_ticks for n, c in resolved.items()} == {
        "es-draft": 4, "gc-default": 10, "nq-draft": 20,
    }


def test_the_floor_binds_at_the_range_it_bound_at_before_the_refinement(
    monkeypatch, tmp_path,
) -> None:
    """The bin count moves with the width so the RANGE stays put (D268).

    Refining the grid without moving ``min_occupied_bins`` would publish the
    value area two to four times earlier in the session, which is a behaviour
    change nobody asked for. The invariant is stated in TICKS so it needs no
    tick size: ES was 16 x 5, GC 20 x 8, NQ 60 x 6, and each product's product
    is unchanged at 80 / 160 / 360.
    """
    resolved = _resolved_vp(monkeypatch, tmp_path)

    assert {
        n: c.cluster_ticks * c.min_occupied_bins for n, c in resolved.items()
    } == {"es-draft": 80, "gc-default": 160, "nq-draft": 360}


def test_the_dataclass_defaults_are_still_gcs_own_values(monkeypatch, tmp_path) -> None:
    """Both values move as a pair with ``gc-default.yaml``, which is the rule.

    ``tests/fixtures/golden_config_gc.json`` renders this config twice, once off
    the clean dataclass and once off the resolved GC template, and one fixture
    key cannot hold two answers. So a GC template value that moves takes the
    dataclass default with it (the precedent is authorized move 3, where
    ``svi.ema_enabled`` moved for exactly this reason). Pinning it here as well
    means the pairing fails on a readable assertion rather than on a byte diff
    in a file the reader is told not to regenerate.
    """
    from booksmart.config import load_volume_profile_config

    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("VOLUME_PROFILE_MIN_OCCUPIED_BINS", raising=False)
    monkeypatch.delenv("VOLUME_PROFILE_CLUSTER_TICKS", raising=False)

    defaults = load_volume_profile_config()
    gc = _resolved_vp(monkeypatch, tmp_path)["gc-default"]

    assert (defaults.cluster_ticks, defaults.min_occupied_bins) == (10, 16)
    assert defaults.cluster_ticks == gc.cluster_ticks
    assert defaults.min_occupied_bins == gc.min_occupied_bins

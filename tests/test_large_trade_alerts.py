from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.types import Side, SignalHorizon, TradeEvent, classify_horizon
from booksmart.indicators.large_trades import LargeTradeConfig, LargeTradeTracker


def _trade(
    volume: int,
    *,
    instrument: str = "GCM6",
    side: Side = Side.BUY,
    trade_id: str = "t1",
    ts: datetime | None = None,
) -> TradeEvent:
    return TradeEvent(
        instrument=instrument,
        exchange_timestamp=ts or datetime(2026, 5, 15, 9, 0, tzinfo=timezone.utc),
        price=3350.5,
        volume=volume,
        side=side,
        trade_id=trade_id,
    )


def test_no_alert_below_single_trade_threshold():
    tracker = LargeTradeTracker(LargeTradeConfig(threshold_contracts=20))

    assert tracker.on_trade(_trade(19)) is None


def test_alert_exactly_at_single_trade_threshold():
    tracker = LargeTradeTracker(LargeTradeConfig(threshold_contracts=20))

    alert = tracker.on_trade(_trade(20, side=Side.SELL, trade_id="exact"))

    assert alert is not None
    assert alert.instrument == "GCM6"
    assert alert.threshold_contracts == 20
    assert alert.trade_volume == 20
    assert alert.side == Side.SELL
    assert alert.price == 3350.5
    assert alert.trade_id == "exact"
    assert alert.signal_horizon == SignalHorizon.SESSION


def test_alert_above_single_trade_threshold():
    tracker = LargeTradeTracker(LargeTradeConfig(threshold_contracts=20))

    alert = tracker.on_trade(_trade(25))

    assert alert is not None
    assert alert.trade_volume == 25


def test_each_qualifying_single_trade_can_emit_alert():
    tracker = LargeTradeTracker(LargeTradeConfig(threshold_contracts=20))

    first = tracker.on_trade(_trade(21, trade_id="a"))
    second = tracker.on_trade(_trade(22, trade_id="b"))

    assert first is not None
    assert second is not None
    assert first.trade_id == "a"
    assert second.trade_id == "b"


def test_state_matches_an_exchange_qualified_instrument():
    """S06/B22: alerts carry the bare contract, callers pass the qualified form.

    ``ContextEngine.build_context`` calls ``get_state("GCM6:COMEX")`` while every
    alert carries ``GCM6``, so the filters returned empty on every call. That is
    not visibly broken — it looks like a quiet tape — and it made LARGE-PRINTS,
    one of five votable dimensions, abstain in 99% of findings.

    Existing coverage missed it because every test queried the same bare form it
    stored.
    """
    tracker = LargeTradeTracker(LargeTradeConfig(threshold_contracts=20))
    tracker.on_trade(_trade(25, side=Side.BUY, trade_id="a"))
    tracker.on_trade(_trade(30, side=Side.SELL, trade_id="b"))
    now = _trade(1).exchange_timestamp + timedelta(seconds=30)

    bare = tracker.get_state("GCM6", now=now)
    qualified = tracker.get_state("GCM6:COMEX", now=now)

    assert bare["recent_alerts"], "precondition: the bare form must match"
    assert qualified["recent_alerts"] == bare["recent_alerts"]
    assert qualified["last_seen_trade_volume"] == bare["last_seen_trade_volume"]
    assert qualified["last_alert_age_seconds"] == bare["last_alert_age_seconds"]

    # A different contract must still not match — normalising to the product
    # root would collapse the roll-contamination guard (S07/S26).
    other = tracker.get_state("GCV6:COMEX", now=now)
    assert other["recent_alerts"] == []
    assert other["last_seen_trade_volume"] is None


def test_state_exposes_recent_alerts_and_last_trade():
    tracker = LargeTradeTracker(LargeTradeConfig(threshold_contracts=20, recent_alert_limit=2))
    tracker.on_trade(_trade(25, side=Side.BUY, trade_id="a"))
    tracker.on_trade(_trade(30, side=Side.SELL, trade_id="b"))
    tracker.on_trade(_trade(18, side=Side.BUY, trade_id="ignored"))

    state = tracker.get_state("GCM6", now=_trade(1).exchange_timestamp + timedelta(seconds=30))

    assert state["threshold_contracts"] == 20
    assert state["last_alert_age_seconds"] == 30
    assert state["last_seen_trade_volume"] == 18
    assert state["signal_horizon"] == "SESSION"
    assert state["trades_seen"] == 3
    assert state["alerts_fired"] == 2
    assert state["followthroughs_fired"] == 0
    assert [alert["trade_id"] for alert in state["recent_alerts"]] == ["a", "b"]


def test_recent_alert_limit_is_enforced():
    tracker = LargeTradeTracker(LargeTradeConfig(threshold_contracts=20, recent_alert_limit=2))

    tracker.on_trade(_trade(21, trade_id="a"))
    tracker.on_trade(_trade(22, trade_id="b"))
    tracker.on_trade(_trade(23, trade_id="c"))

    state = tracker.get_state("GCM6", now=datetime(2026, 5, 15, 9, 0, tzinfo=timezone.utc))
    assert [alert["trade_id"] for alert in state["recent_alerts"]] == ["b", "c"]


def test_threshold_can_be_updated_at_runtime():
    tracker = LargeTradeTracker(LargeTradeConfig(threshold_contracts=20))

    tracker.set_threshold_contracts(25)

    assert tracker.threshold_contracts == 25
    assert tracker.on_trade(_trade(24)) is None
    assert tracker.on_trade(_trade(25)) is not None


def test_horizon_boundary_is_sub_one_minute_tactical():
    assert classify_horizon(59.999) == SignalHorizon.TACTICAL
    assert classify_horizon(60) == SignalHorizon.SESSION
    assert classify_horizon(1800) == SignalHorizon.SESSION
    assert classify_horizon(1800.001) == SignalHorizon.STRUCTURAL


def test_followthrough_excludes_originating_large_trade_volume():
    start = datetime(2026, 5, 15, 9, 0, tzinfo=timezone.utc)
    tracker = LargeTradeTracker(
        LargeTradeConfig(
            threshold_contracts=20,
            followthrough_1m_threshold=100,
            followthrough_5m_threshold=500,
        )
    )

    # The triggering 30-lot print opens the windows at volume_total=0; only
    # subsequent same-side prints accumulate. The 1m window fires once the
    # post-trigger volume strictly exceeds 100.
    tracker.on_trade(_trade(30, trade_id="origin", ts=start))
    tracker.on_trade(_trade(60, trade_id="small-1", ts=start + timedelta(seconds=10)))
    assert tracker.drain_followthrough_alerts() == []
    tracker.on_trade(_trade(41, trade_id="small-2", ts=start + timedelta(seconds=20)))

    alerts = tracker.drain_followthrough_alerts()
    assert len(alerts) == 1
    assert alerts[0].stage == "1m"
    assert alerts[0].volume_total == 101
    assert alerts[0].opposite_volume_total == 0
    assert alerts[0].net_volume == 101
    assert alerts[0].contributing_trades == 2
    assert alerts[0].originating_trade_id == "origin"
    assert alerts[0].signal_horizon == SignalHorizon.SESSION
    assert tracker.get_state(now=datetime(2026, 5, 15, 9, 2, tzinfo=timezone.utc))["followthroughs_fired"] == 1


def test_single_trigger_print_opens_window_at_zero_volume():
    start = datetime(2026, 5, 15, 9, 0, tzinfo=timezone.utc)
    tracker = LargeTradeTracker(
        LargeTradeConfig(
            threshold_contracts=20,
            followthrough_1m_threshold=100,
            followthrough_5m_threshold=500,
        )
    )

    # A lone 101-lot print opens the follow-through windows but does not count toward
    # them, so no alert fires and the 1m window sits at volume_total=0.
    tracker.on_trade(_trade(101, trade_id="origin", ts=start))

    assert tracker.drain_followthrough_alerts() == []
    state = tracker.get_state("GCM6", now=start + timedelta(seconds=5))
    one_minute = next(
        window
        for window in state["active_followthrough_windows"]
        if window["stage"] == "1m"
    )
    assert one_minute["volume_total"] == 0
    assert one_minute["contributing_trades"] == 0
    assert one_minute["fired"] is False


def test_later_large_trade_contributes_to_earlier_active_window():
    start = datetime(2026, 5, 15, 9, 0, tzinfo=timezone.utc)
    tracker = LargeTradeTracker(
        LargeTradeConfig(
            threshold_contracts=20,
            followthrough_1m_threshold=200,
            followthrough_5m_threshold=500,
        )
    )

    # The earlier print opens the BUY windows; a later qualifying same-side print
    # accumulates into that pre-existing window before it would open one of its own.
    tracker.on_trade(_trade(60, trade_id="origin", ts=start))
    tracker.on_trade(_trade(50, trade_id="later-large", ts=start + timedelta(seconds=15)))

    state = tracker.get_state("GCM6", now=start + timedelta(seconds=15))
    one_minute = next(
        window
        for window in state["active_followthrough_windows"]
        if window["stage"] == "1m"
    )
    assert one_minute["originating_trade_id"] == "origin"
    assert one_minute["volume_total"] == 50
    assert one_minute["contributing_trades"] == 1


def test_followthrough_triggers_five_minute_after_one_minute_window_expires():
    start = datetime(2026, 5, 15, 9, 0, tzinfo=timezone.utc)
    tracker = LargeTradeTracker(
        LargeTradeConfig(
            threshold_contracts=400,
            followthrough_1m_threshold=100,
            followthrough_5m_threshold=500,
        )
    )

    tracker.on_trade(_trade(400, trade_id="origin", ts=start))
    tracker.drain_followthrough_alerts()
    # The 1m window has expired by +70s; the still-open 5m window accumulates the
    # post-trigger volume and fires once it strictly exceeds its threshold.
    tracker.on_trade(_trade(501, trade_id="small-2", ts=start + timedelta(seconds=70)))

    alerts = tracker.drain_followthrough_alerts()
    assert len(alerts) == 1
    assert alerts[0].stage == "5m"
    assert alerts[0].volume_total == 501
    assert alerts[0].opposite_volume_total == 0
    assert alerts[0].net_volume == 501
    assert alerts[0].contributing_trades == 1


def test_followthrough_windows_are_coalesced_per_instrument_side_stage():
    start = datetime(2026, 5, 15, 9, 0, tzinfo=timezone.utc)
    tracker = LargeTradeTracker(
        LargeTradeConfig(
            threshold_contracts=20,
            followthrough_1m_threshold=200,
            followthrough_5m_threshold=500,
        )
    )

    tracker.on_trade(_trade(20, trade_id="origin", ts=start))
    tracker.on_trade(_trade(25, trade_id="second-large", ts=start + timedelta(seconds=5)))

    state = tracker.get_state("GCM6", now=start + timedelta(seconds=5))
    assert len(state["active_followthrough_windows"]) == 2
    assert {window["stage"] for window in state["active_followthrough_windows"]} == {"1m", "5m"}
    assert {window["originating_trade_id"] for window in state["active_followthrough_windows"]} == {
        "origin"
    }
    # The originating 20-lot print opens the windows at 0; only the later same-side
    # 25-lot print contributes (the trigger never counts toward its own window).
    assert {window["volume_total"] for window in state["active_followthrough_windows"]} == {25}
    assert {window["signal_horizon"] for window in state["active_followthrough_windows"]} == {"SESSION"}


def test_followthrough_fires_once_per_window_stage():
    start = datetime(2026, 5, 15, 9, 0, tzinfo=timezone.utc)
    tracker = LargeTradeTracker(
        LargeTradeConfig(
            threshold_contracts=20,
            followthrough_1m_threshold=30,
            followthrough_5m_threshold=500,
        )
    )

    tracker.on_trade(_trade(20, trade_id="origin", ts=start))
    # Post-trigger volume (31) exceeds the 1m threshold (30) and fires once.
    tracker.on_trade(_trade(31, trade_id="trigger", ts=start + timedelta(seconds=10)))
    assert [alert.stage for alert in tracker.drain_followthrough_alerts()] == ["1m"]

    tracker.on_trade(_trade(100, trade_id="more", ts=start + timedelta(seconds=20)))
    assert tracker.drain_followthrough_alerts() == []


def test_followthrough_ignores_opposite_side_and_other_instruments():
    start = datetime(2026, 5, 15, 9, 0, tzinfo=timezone.utc)
    tracker = LargeTradeTracker(
        LargeTradeConfig(
            threshold_contracts=20,
            followthrough_1m_threshold=100,
            followthrough_5m_threshold=500,
        )
    )

    tracker.on_trade(_trade(60, trade_id="origin", ts=start))
    # Same-side same-instrument follow-up adds to gross same-side volume.
    tracker.on_trade(_trade(5, trade_id="buy-follow", ts=start + timedelta(seconds=5)))
    # Opposite-side same-instrument print now SUBTRACTS toward net (it is the other
    # side of the battle, not follow-through), so net never reaches the threshold.
    tracker.on_trade(_trade(60, side=Side.SELL, trade_id="sell", ts=start + timedelta(seconds=10)))
    # Other-instrument print is still ignored entirely.
    tracker.on_trade(
        _trade(
            60,
            instrument="GCQ6",
            side=Side.BUY,
            trade_id="other-instrument",
            ts=start + timedelta(seconds=20),
        )
    )

    assert tracker.drain_followthrough_alerts() == []
    state = tracker.get_state("GCM6", now=start + timedelta(seconds=20))
    buy_1m_window = next(
        window
        for window in state["active_followthrough_windows"]
        if window["stage"] == "1m" and window["side"] == "BUY"
    )
    # Same-side gross is the 5-lot follow-up; the opposite-side 60-lot SELL lands on
    # the same GCM6 BUY window and reduces net to 5 - 60 = -55 (no fire). The
    # other-instrument print does not contribute at all.
    assert buy_1m_window["volume_total"] == 5
    assert buy_1m_window["opposite_volume_total"] == 60
    assert buy_1m_window["net_volume"] == -55
    assert buy_1m_window["contributing_trades"] == 1


def test_followthrough_balanced_churn_does_not_fire():
    start = datetime(2026, 5, 15, 9, 0, tzinfo=timezone.utc)
    tracker = LargeTradeTracker(
        LargeTradeConfig(
            threshold_contracts=20,
            followthrough_1m_threshold=100,
            followthrough_5m_threshold=500,
        )
    )

    tracker.on_trade(_trade(60, trade_id="origin", ts=start))
    # Balanced churn interleaves: the 120 opposite lands first (net -120), then the
    # 130 same-side lifts net only to 10 (< 100). Running net never crosses, so this
    # absorption pattern fires no follow-through (net is judged incrementally per trade).
    tracker.on_trade(
        _trade(120, side=Side.SELL, trade_id="sell-churn", ts=start + timedelta(seconds=5))
    )
    tracker.on_trade(_trade(130, trade_id="buy-follow", ts=start + timedelta(seconds=10)))

    assert tracker.drain_followthrough_alerts() == []
    state = tracker.get_state("GCM6", now=start + timedelta(seconds=10))
    buy_1m_window = next(
        window
        for window in state["active_followthrough_windows"]
        if window["stage"] == "1m" and window["side"] == "BUY"
    )
    assert buy_1m_window["volume_total"] == 130
    assert buy_1m_window["opposite_volume_total"] == 120
    assert buy_1m_window["net_volume"] == 10
    assert buy_1m_window["fired"] is False


def test_followthrough_opposite_cancels_toward_threshold():
    start = datetime(2026, 5, 15, 9, 0, tzinfo=timezone.utc)
    tracker = LargeTradeTracker(
        LargeTradeConfig(
            threshold_contracts=20,
            followthrough_1m_threshold=100,
            followthrough_5m_threshold=500,
        )
    )

    tracker.on_trade(_trade(60, trade_id="origin", ts=start))
    # The 70-lot opposite lands first (net -70), so when the 150 same-side gross
    # arrives net peaks at 80 (< 100) and never crosses: the opposite flow cancels
    # the fire even though gross same-side alone would clear the threshold.
    tracker.on_trade(
        _trade(70, side=Side.SELL, trade_id="sell-cancel", ts=start + timedelta(seconds=5))
    )
    tracker.on_trade(_trade(150, trade_id="buy-follow", ts=start + timedelta(seconds=10)))

    assert tracker.drain_followthrough_alerts() == []
    state = tracker.get_state("GCM6", now=start + timedelta(seconds=10))
    buy_1m_window = next(
        window
        for window in state["active_followthrough_windows"]
        if window["stage"] == "1m" and window["side"] == "BUY"
    )
    assert buy_1m_window["volume_total"] == 150
    assert buy_1m_window["opposite_volume_total"] == 70
    assert buy_1m_window["net_volume"] == 80
    assert buy_1m_window["fired"] is False


def test_pending_followthrough_alerts_are_defensively_bounded():
    tracker = LargeTradeTracker(LargeTradeConfig(threshold_contracts=20, recent_alert_limit=1))

    for i in range(8):
        start = datetime(2026, 5, 15, 9, i, tzinfo=timezone.utc)
        tracker.on_trade(_trade(60, trade_id=f"origin-{i}", ts=start))
        # Post-trigger volume (101) exceeds the 1m threshold so each iteration fires once.
        tracker.on_trade(_trade(101, trade_id=f"trigger-{i}", ts=start + timedelta(seconds=10)))
        tracker.on_trade(_trade(1, trade_id=f"expire-{i}", ts=start + timedelta(seconds=301)))

    assert len(tracker.drain_followthrough_alerts()) == 4


def test_reset_session_clears_all_state():
    tracker = LargeTradeTracker(LargeTradeConfig(threshold_contracts=20))
    start = datetime(2026, 5, 15, 9, 0, tzinfo=timezone.utc)

    tracker.on_trade(_trade(25, trade_id="big-1", ts=start))
    tracker.on_trade(_trade(5, trade_id="small-1", ts=start + timedelta(seconds=10)))
    assert tracker._alerts_fired == 1
    assert tracker._trades_seen == 2

    tracker.reset_session()

    state = tracker.get_state("GCM6", now=start + timedelta(seconds=30))
    assert state["trades_seen"] == 0
    assert state["alerts_fired"] == 0
    assert state["followthroughs_fired"] == 0
    assert state["recent_alerts"] == []
    assert state["recent_followthroughs"] == []
    assert state["active_followthrough_windows"] == []
    assert state["last_seen_trade_volume"] is None
    assert state["threshold_contracts"] == 20


@pytest.mark.parametrize(
    "kwargs",
    [
        {"threshold_contracts": 0},
        {"threshold_contracts": -1},
        {"recent_alert_limit": 0},
        {"recent_alert_limit": -1},
        {"followthrough_1m_threshold": 0},
        {"followthrough_5m_threshold": 0},
        {"followthrough_1m_window_seconds": 0},
        {"followthrough_5m_window_seconds": 0},
    ],
)
def test_invalid_config_values_fail_fast(kwargs):
    with pytest.raises(ValueError):
        LargeTradeConfig(**kwargs)


# ── #120 / D130: the 5 m bar must be MEASURED, not the 1 m bar × 5 ────────────

# Resolved through the PROFILE, the way main.py resolves it. An earlier config fix
# shipped inert by landing in ``{product}-default.yaml`` while the ES/NQ runtime
# reads ``-draft.yaml`` — see test_es_nq_products.py::
# test_options_poll_phase_offset_separates_es_and_nq. So start where the process does.
_RUNTIME_PROFILES = {
    "GC": "config/profiles/gc.yaml",
    "ES": "config/profiles/es-draft.yaml",
    "NQ": "config/profiles/nq-draft.yaml",
}


def _runtime_large_trades(product: str):
    from booksmart.products.profiles import load_profile
    from booksmart.products.templates import load_template

    profile = load_profile(_RUNTIME_PROFILES[product])
    section = load_template(profile.instance.template).large_trades
    assert section is not None, f"{product} template has no large_trades section"
    return section


@pytest.mark.parametrize("product", ["GC", "NQ"])
def test_followthrough_5m_bar_is_measured_not_5x_the_1m_bar(product):
    """The 5 m stage gates ``net_volume`` (``tracker.py:36-37``) — signed, so opposing
    flow CANCELS and it grows SUB-linearly in window length: measured growth of max
    running net from 60 s to 300 s was GC 1.36x, NQ 1.71x, ES 1.17x, below even the
    sqrt(5) = 2.24 a driftless random walk predicts. Every product nonetheless set the
    5 m bar at exactly the window ratio x the 1 m bar — linear — which made the stage
    unreachable rather than selective: 0 of 1,046 real alert-anchored 300 s windows
    over 10 days cleared it on any product (D130).

    Pinned here: ``1 m bar < 5 m bar < 5 x 1 m bar``. Both bounds are structural.
    Below the 1 m bar, the 5 m stage fires on strictly more than the stage feeding it
    and says nothing. At or above linear scaling it is, by construction, harder to
    clear in 5 minutes than the 1 m stage is in 1 minute, because the quantity cannot
    grow that fast — which is the defect.

    Deliberately NOT tighter. The 1 m bar is not a percentile of its own distribution,
    it is a value that empirically fires ~10x/10 d, so the 5m:1m ratio cannot validate
    the calibration and any tighter bound here would be a number invented to fit. The
    calibration is a FIRE RATE: the shipped 250 / 550 are the measured p99s of the
    alert-anchored 300 s distribution (~10 fires/10 d, matching the 1 m stage). The
    absolute GC value is pinned by ``tests/fixtures/golden_config_gc.json``.
    """
    lt = _runtime_large_trades(product)
    one_m, five_m = lt.followthrough_1m_threshold, lt.followthrough_5m_threshold
    assert one_m and five_m, f"{product} must set both follow-through thresholds"

    window_ratio = lt.followthrough_5m_window_seconds / lt.followthrough_1m_window_seconds

    assert five_m > one_m, (
        f"{product}: the 5 m bar ({five_m}) must exceed the 1 m bar ({one_m}) — "
        "below it the 5 m stage fires on strictly more than the 1 m stage and says nothing."
    )
    assert five_m < window_ratio * one_m, (
        f"{product}: 5 m bar {five_m} is at or above {window_ratio:.0f}x the 1 m bar "
        f"({one_m}), i.e. scaled by window length. Net volume cannot grow that fast, so "
        "the stage becomes unreachable — and an unreachable stage is a false negative "
        "every single time, not a quiet one (D130)."
    )


def test_es_5m_bar_is_the_documented_uncalibrated_exemption():
    """ES is deliberately NOT ratified. Its bar is still window-scaled and still
    unreachable (threshold 4000 vs 2026 highest observed), but no replacement is
    settable: the replay predicted 0 ES fires where production recorded 2, so ES's
    persisted tick data is incomplete (~68-74 % feed uptime, #68) and any percentile
    drawn from it is drawn from a hole. Holding a known-wrong value beats inventing
    a number — but the exemption must not go quiet, so it is pinned here.
    """
    lt = _runtime_large_trades("ES")
    window_ratio = lt.followthrough_5m_window_seconds / lt.followthrough_1m_window_seconds

    assert lt.followthrough_5m_threshold == window_ratio * lt.followthrough_1m_threshold, (
        "ES's 5 m bar is no longer window-scaled. If ES has been recalibrated against "
        "complete tick data (#68), that is the goal — DELETE this test and add 'ES' to "
        "the parametrize list of test_followthrough_5m_bar_is_measured_not_5x_the_1m_bar."
    )

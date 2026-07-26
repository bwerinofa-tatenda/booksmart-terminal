"""Unit tests for the measurement-only price-path observer (Plan 4 §1.11).

Pins: segment-cross activation (both directions), inclusive activation, exact
MFE/MAE values, stop-first tie, every terminal reason (STOP_HIT,
TARGET_LADDER_COMPLETE, INVALIDATION, REVERSED, HORIZON_60M, ENTRY_NOT_TOUCHED),
pre_entry_stop classification, target crosses, rehydration, and None/malformed
totality. The sampler is PURE: no DB / feed / event usage anywhere here.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.signals.path_metrics import (
    STATE_ACTIVE,
    STATE_PENDING,
    STATE_TERMINAL,
    TERMINAL_ENTRY_NOT_TOUCHED,
    TERMINAL_HORIZON,
    TERMINAL_INVALIDATION,
    TERMINAL_REVERSED,
    TERMINAL_STOP_HIT,
    TERMINAL_TARGET_LADDER_COMPLETE,
    SignalPathSampler,
)

T0 = datetime(2026, 7, 13, 14, 0, 0, tzinfo=timezone.utc)


def _at(seconds: float) -> datetime:
    return T0 + timedelta(seconds=seconds)


def _long_path(sampler: SignalPathSampler, **overrides) -> dict:
    kw = {
        "signal_type": "LONG",
        "entry_price": 100.5,
        "entry_zone_low": 100.0,
        "entry_zone_high": 101.0,
        "emission_price": 100.4,
        "emitted_at": T0,
        "stop": 98.0,
        "targets": [103.0, 105.0],
    }
    kw.update(overrides)
    return sampler.initialize(**kw)


# ── construction / planned metrics ───────────────────────────────────────────


def test_initialize_planned_metrics_and_pending_state():
    s = SignalPathSampler(0.5)
    path = _long_path(s)
    assert path["state"] == STATE_PENDING
    assert path["version"] == 1
    # planned risk = |entry - stop| = |100.5 - 98.0| = 2.5 pts = 5 ticks.
    assert path["planned_risk_points"] == 2.5
    assert path["planned_risk_ticks"] == 5.0
    # T1 reward = |103 - 100.5| = 2.5 pts = 5 ticks.
    assert path["t1_reward_points"] == 2.5
    assert path["t1_reward_ticks"] == 5.0
    # No activation yet ⇒ MFE/MAE unmeasured.
    assert path["activation_at"] is None
    assert path["mfe_points"] is None and path["mae_points"] is None
    # One cross slot per target, all uncrossed.
    assert [c["planned_price"] for c in path["target_crosses"]] == [103.0, 105.0]
    assert all(c["first_cross_at"] is None for c in path["target_crosses"])


def test_initialize_rejects_non_directional_and_bad_zone():
    s = SignalPathSampler(0.5)
    assert s.initialize(
        signal_type="NO_SIGNAL", entry_price=1, entry_zone_low=1, entry_zone_high=2,
        emission_price=1, emitted_at=T0, stop=0, targets=[3],
    ) is None
    assert s.initialize(
        signal_type="LONG", entry_price=1, entry_zone_low=None, entry_zone_high=2,
        emission_price=1, emitted_at=T0, stop=0, targets=[3],
    ) is None


def test_initialize_normalizes_reversed_bounds():
    s = SignalPathSampler(0.5)
    path = _long_path(s, entry_zone_low=101.0, entry_zone_high=100.0)
    assert path["entry_zone_low"] == 100.0
    assert path["entry_zone_high"] == 101.0


# ── activation ───────────────────────────────────────────────────────────────


def test_inclusive_activation_uses_current_price():
    s = SignalPathSampler(0.5)
    path = _long_path(s)
    out = s.observe(path, 100.5, _at(1), signal_type="LONG", stop=98.0)
    assert out.activated is True and out.persist_now is True
    assert path["state"] == STATE_ACTIVE
    assert path["activation_price"] == 100.5
    assert path["min_price"] == 100.5 and path["max_price"] == 100.5


def test_segment_cross_activation_long_uses_lower_boundary():
    s = SignalPathSampler(0.5)
    path = _long_path(s)
    # Prior below the zone (no touch, no activation).
    s.observe(path, 99.0, _at(1), signal_type="LONG", stop=98.0)
    assert path["state"] == STATE_PENDING
    # Jump up through the zone → activation at the LOWER edge (first crossed).
    out = s.observe(path, 102.0, _at(2), signal_type="LONG", stop=98.0)
    assert out.activated is True
    assert path["activation_price"] == 100.0
    # Current print (102) is the max; MFE = 102 - 100 = 2.0.
    assert path["mfe_points"] == 2.0


def test_segment_cross_activation_short_uses_upper_boundary():
    s = SignalPathSampler(0.5)
    path = s.initialize(
        signal_type="SHORT", entry_price=100.5, entry_zone_low=100.0,
        entry_zone_high=101.0, emission_price=101.0, emitted_at=T0,
        stop=103.0, targets=[97.0, 95.0],
    )
    s.observe(path, 102.0, _at(1), signal_type="SHORT", stop=103.0)  # above, pending
    assert path["state"] == STATE_PENDING
    out = s.observe(path, 99.0, _at(2), signal_type="SHORT", stop=103.0)
    assert out.activated is True
    assert path["activation_price"] == 101.0  # upper edge crossed first moving down
    # SHORT MFE = activation - min = 101 - 99 = 2.0.
    assert path["mfe_points"] == 2.0


def test_no_activation_when_segment_does_not_span_zone():
    s = SignalPathSampler(0.5)
    path = _long_path(s)
    s.observe(path, 102.0, _at(1), signal_type="LONG", stop=98.0)  # above zone
    out = s.observe(path, 101.5, _at(2), signal_type="LONG", stop=98.0)  # still above
    assert out.activated is False
    assert path["state"] == STATE_PENDING


# ── exact MFE / MAE ──────────────────────────────────────────────────────────


def test_long_exact_mfe_mae():
    s = SignalPathSampler(0.5)
    path = _long_path(s)
    s.observe(path, 100.5, _at(1), signal_type="LONG", stop=98.0)  # activate @100.5
    s.observe(path, 102.0, _at(2), signal_type="LONG", stop=98.0)  # max 102
    s.observe(path, 99.0, _at(3), signal_type="LONG", stop=98.0)   # min 99
    assert path["mfe_points"] == 1.5  # 102 - 100.5
    assert path["mae_points"] == 1.5  # 100.5 - 99
    assert path["mfe_ticks"] == 3.0
    assert path["mae_ticks"] == 3.0


def test_short_exact_mfe_mae():
    s = SignalPathSampler(0.5)
    path = s.initialize(
        signal_type="SHORT", entry_price=100.5, entry_zone_low=100.0,
        entry_zone_high=101.0, emission_price=100.5, emitted_at=T0,
        stop=103.0, targets=[97.0],
    )
    s.observe(path, 100.5, _at(1), signal_type="SHORT", stop=103.0)  # activate @100.5
    s.observe(path, 99.0, _at(2), signal_type="SHORT", stop=103.0)   # min 99
    s.observe(path, 101.5, _at(3), signal_type="SHORT", stop=103.0)  # max 101.5
    assert path["mfe_points"] == 1.5  # 100.5 - 99
    assert path["mae_points"] == 1.0  # 101.5 - 100.5


# ── terminals ────────────────────────────────────────────────────────────────


def test_target_crosses_and_ladder_complete():
    s = SignalPathSampler(0.5)
    path = _long_path(s)
    s.observe(path, 100.5, _at(1), signal_type="LONG", stop=98.0)   # activate
    out = s.observe(path, 103.0, _at(2), signal_type="LONG", stop=98.0)  # T1 cross
    assert out.persist_now is True and out.terminal is None
    assert path["target_crosses"][0]["first_cross_at"] == _at(2).isoformat()
    assert path["target_crosses"][0]["first_cross_price"] == 103.0
    assert path["state"] == STATE_ACTIVE  # T2 not yet reached
    out = s.observe(path, 105.0, _at(3), signal_type="LONG", stop=98.0)  # final target
    assert out.terminal == TERMINAL_TARGET_LADDER_COMPLETE
    assert path["state"] == STATE_TERMINAL
    assert path["terminal_reason"] == TERMINAL_TARGET_LADDER_COMPLETE
    assert path["terminal_price"] == 105.0


def test_stop_hit_after_activation():
    s = SignalPathSampler(0.5)
    path = _long_path(s)
    s.observe(path, 100.5, _at(1), signal_type="LONG", stop=98.0)
    out = s.observe(path, 98.0, _at(2), signal_type="LONG", stop=98.0)  # tie on stop
    assert out.terminal == TERMINAL_STOP_HIT
    assert path["state"] == STATE_TERMINAL
    assert path["activation_at"] is not None  # activated ⇒ not pre-entry
    assert path["terminal_price"] == 98.0


def test_stop_hit_wins_tie_over_horizon():
    # STOP_HIT is precedence #1: on a print that is BOTH at the stop AND past the
    # measurement horizon, the stop wins (matches production's same-print stop
    # precedence) — the terminal is STOP_HIT, not HORIZON_60M.
    s = SignalPathSampler(0.5, horizon_seconds=10)
    path = _long_path(s)
    s.observe(path, 100.5, _at(1), signal_type="LONG", stop=98.0)  # activate @ t=1
    out = s.observe(path, 98.0, _at(11), signal_type="LONG", stop=98.0)  # stop AND horizon
    assert out.terminal == TERMINAL_STOP_HIT
    assert path["terminal_reason"] == TERMINAL_STOP_HIT


def test_pre_entry_stop_never_infers_a_fill():
    # Price never touches the entry zone yet reaches the stop while PENDING:
    # STOP_HIT terminal, activation/MFE/MAE stay null (classified pre_entry_stop).
    s = SignalPathSampler(0.5)
    path = s.initialize(
        signal_type="SHORT", entry_price=100.5, entry_zone_low=100.0,
        entry_zone_high=101.0, emission_price=100.5, emitted_at=T0,
        stop=103.0, targets=[97.0],
    )
    s.observe(path, 101.5, _at(1), signal_type="SHORT", stop=103.0)  # above zone, pending
    out = s.observe(path, 103.0, _at(2), signal_type="SHORT", stop=103.0)  # stop, no touch
    assert out.terminal == TERMINAL_STOP_HIT
    assert path["state"] == STATE_TERMINAL
    assert path["activation_at"] is None
    assert path["activation_price"] is None
    assert path["mfe_points"] is None and path["mae_points"] is None


def test_horizon_terminal_after_activation():
    s = SignalPathSampler(0.5, horizon_seconds=10)
    path = _long_path(s)
    s.observe(path, 100.5, _at(1), signal_type="LONG", stop=98.0)  # activate @ t=1
    out = s.observe(path, 100.6, _at(1 + 10), signal_type="LONG", stop=98.0)
    assert out.terminal == TERMINAL_HORIZON
    assert path["terminal_reason"] == TERMINAL_HORIZON


def test_horizon_first_sample_past_boundary_not_folded():
    # The print that TRIGGERS HORIZON is OUTSIDE the measurement window (§1.10):
    # it terminalises but is not folded into extrema / MFE / MAE, which freeze at
    # the last in-window sample (here: activation itself). Pre-fix this folded
    # 110.0 in and reported MFE 9.5.
    s = SignalPathSampler(0.5, horizon_seconds=10)
    path = _long_path(s)
    s.observe(path, 100.5, _at(1), signal_type="LONG", stop=98.0)  # activate @ 100.5
    out = s.observe(path, 110.0, _at(1 + 89), signal_type="LONG", stop=98.0)  # 89s late
    assert out.terminal == TERMINAL_HORIZON
    assert path["mfe_points"] == 0.0        # frozen at activation, NOT 9.5
    assert path["max_price"] == 100.5       # 110.0 excluded from extrema
    assert path["terminal_price"] == 110.0  # terminal_price may record the print


def test_horizon_in_window_sample_measured_then_boundary_frozen():
    # A sample strictly inside the window IS measured; the subsequent boundary
    # sample terminalises HORIZON without extending the frozen extrema. Targets
    # are set far away so the in-window move does not complete the ladder.
    s = SignalPathSampler(0.5, horizon_seconds=10)
    path = _long_path(s, targets=[500.0])
    s.observe(path, 100.5, _at(1), signal_type="LONG", stop=98.0)       # activate @ 100.5
    s.observe(path, 110.0, _at(1 + 9), signal_type="LONG", stop=98.0)   # in-window (elapsed 9)
    assert path["mfe_points"] == 9.5   # 110 - 100.5 counted
    out = s.observe(path, 120.0, _at(1 + 10), signal_type="LONG", stop=98.0)  # boundary
    assert out.terminal == TERMINAL_HORIZON
    assert path["mfe_points"] == 9.5   # frozen — 120.0 NOT folded
    assert path["max_price"] == 110.0


def test_entry_not_touched_terminal_while_pending():
    s = SignalPathSampler(0.5, activation_timeout_seconds=10)
    path = _long_path(s)
    s.observe(path, 102.0, _at(1), signal_type="LONG", stop=98.0)  # above zone, pending
    out = s.observe(path, 101.5, _at(11), signal_type="LONG", stop=98.0)  # 10s elapsed, no touch
    assert out.terminal == TERMINAL_ENTRY_NOT_TOUCHED
    assert path["state"] == STATE_TERMINAL
    assert path["activation_at"] is None
    # Same boundary discipline: the timeout-triggering print is never measured.
    assert path["min_price"] is None and path["max_price"] is None
    assert path["mfe_points"] is None and path["mae_points"] is None


def test_lifecycle_terminal_reversed_uses_last_sample_price():
    s = SignalPathSampler(0.5)
    path = _long_path(s)
    s.observe(path, 100.5, _at(1), signal_type="LONG", stop=98.0)
    s.observe(path, 102.0, _at(2), signal_type="LONG", stop=98.0)
    out = s.observe_terminal(path, "REVERSED", _at(3))  # no price supplied
    assert out.terminal == TERMINAL_REVERSED
    assert path["state"] == STATE_TERMINAL
    assert path["terminal_price"] == 102.0  # last sampled price


def test_lifecycle_terminal_invalidation():
    s = SignalPathSampler(0.5)
    path = _long_path(s)
    s.observe(path, 100.5, _at(1), signal_type="LONG", stop=98.0)
    out = s.observe_terminal(path, "INVALIDATION", _at(2), price=100.7)
    assert out.terminal == TERMINAL_INVALIDATION
    assert path["terminal_reason"] == TERMINAL_INVALIDATION
    assert path["terminal_price"] == 100.7


def test_lifecycle_terminal_ignores_unknown_reason_and_terminal_path():
    s = SignalPathSampler(0.5)
    path = _long_path(s)
    # Unknown reason is a no-op.
    out = s.observe_terminal(path, "STOP_HIT", _at(1))
    assert out.terminal is None and path["state"] == STATE_PENDING
    # Already-terminal path is a no-op.
    s.observe(path, 100.5, _at(1), signal_type="LONG", stop=98.0)
    s.observe(path, 98.0, _at(2), signal_type="LONG", stop=98.0)  # STOP_HIT terminal
    out = s.observe_terminal(path, "REVERSED", _at(3))
    assert out.terminal is None
    assert path["terminal_reason"] == TERMINAL_STOP_HIT


# ── rehydration ──────────────────────────────────────────────────────────────


def test_rehydration_resumes_non_terminal_path():
    s1 = SignalPathSampler(0.5)
    path = _long_path(s1)
    s1.observe(path, 100.5, _at(1), signal_type="LONG", stop=98.0)  # activate
    s1.observe(path, 102.0, _at(2), signal_type="LONG", stop=98.0)  # max 102
    # A fresh sampler (post-restart) continues the SAME payload path.
    s2 = SignalPathSampler(0.5)
    s2.observe(path, 103.0, _at(3), signal_type="LONG", stop=98.0)
    assert path["target_crosses"][0]["first_cross_at"] == _at(3).isoformat()
    assert path["mfe_points"] == 2.5  # 103 - 100.5
    assert path["sample_count"] == 3


def test_rehydration_terminal_path_is_noop():
    s1 = SignalPathSampler(0.5)
    path = _long_path(s1)
    s1.observe(path, 100.5, _at(1), signal_type="LONG", stop=98.0)
    s1.observe(path, 98.0, _at(2), signal_type="LONG", stop=98.0)  # terminal
    before = dict(path)
    s2 = SignalPathSampler(0.5)
    out = s2.observe(path, 105.0, _at(3), signal_type="LONG", stop=98.0)
    assert out.terminal is None and out.dirty is False
    assert path["terminal_reason"] == before["terminal_reason"]
    assert path["sample_count"] == before["sample_count"]


# ── totality ─────────────────────────────────────────────────────────────────


def test_observe_none_and_malformed_are_noops():
    s = SignalPathSampler(0.5)
    assert s.observe(None, 100.0, T0, signal_type="LONG", stop=98.0).dirty is False
    assert s.observe({}, 100.0, T0, signal_type="LONG", stop=98.0) is not None  # no raise
    path = _long_path(s)
    # Non-numeric price / bad timestamp are ignored.
    assert s.observe(path, "x", T0, signal_type="LONG", stop=98.0).dirty is False
    assert s.observe(path, 100.5, None, signal_type="LONG", stop=98.0).dirty is False
    assert s.observe(path, 100.5, T0, signal_type="FLAT", stop=98.0).dirty is False
    # Bool is not a valid price (guards against True==1 coercion).
    assert s.observe(path, True, T0, signal_type="LONG", stop=98.0).dirty is False


def test_observe_terminal_none_path_is_noop():
    s = SignalPathSampler(0.5)
    assert s.observe_terminal(None, "REVERSED", T0).terminal is None


def test_missing_stop_still_samples_without_terminal():
    s = SignalPathSampler(0.5)
    path = _long_path(s, stop=None)
    s.observe(path, 100.5, _at(1), signal_type="LONG", stop=None)
    out = s.observe(path, 90.0, _at(2), signal_type="LONG", stop=None)
    assert out.terminal is None  # no stop ⇒ no STOP_HIT
    assert path["state"] == STATE_ACTIVE

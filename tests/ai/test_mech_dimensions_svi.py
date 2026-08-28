"""Phase 2 — mechanical ``svi`` classifier.

Assertions are resolved through the PRODUCTION path wherever a production path
exists:

* every STATE case drives ``SVITracker._classify_regime`` — the function that
  actually populates ``ctx["svi"]["flow_regime"]`` — and asserts the classifier
  reproduces ITS verdict, so a test can never agree with a hand-written label
  the tracker would not have produced;
* the stale-clock threshold is exercised relative to the imported production
  constant, and pinned NOT to be the value under test;
* every non-DEFER state is asserted to carry a ``bias``, because a populated
  STATE with ``bias=None`` is the failure mode that silently reproduces
  "WAIT on every cycle".
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.ai.context_engine import _SVI_STALL_SECONDS
from booksmart.ai.mech_dimensions import classify_svi
from booksmart.ai.specialists.contract import DEFER_STATE, STATE_ENUMS
from booksmart.ai.specialists.fusion import _bias_sign
from booksmart.indicators.svi.config import SVIConfig
from booksmart.indicators.svi.tracker import FLOW_REGIMES, SVITracker

NOW = datetime(2026, 8, 4, 12, 0, 0, tzinfo=timezone.utc)
CFG = SVIConfig()


def _metrics(**over):
    """A metrics dict shaped like the one ``_classify_regime`` consumes."""
    base = {
        "buckets_completed": 40,
        "signed_pressure_short": 0.0,
        "weighted_short": 0.0,
        "signed_pressure_long": 0.0,
        "snr": 0.0,
        "sign_flip_rate": 0.0,
        "persistence_lag1": 0.0,
        "pressure_price_divergence": False,
    }
    base.update(over)
    return base


# The seven metric shapes, one per STATE. Each is fed to the PRODUCTION
# classifier below; the test fails if production disagrees with the label here,
# so these are inputs under test, not an oracle.
_SHAPES: dict[str, dict] = {
    "TRENDING_LONG": _metrics(
        signed_pressure_short=0.30, weighted_short=0.30,
        signed_pressure_long=0.30, snr=0.90,
    ),
    "TRENDING_SHORT": _metrics(
        signed_pressure_short=-0.30, weighted_short=-0.30,
        signed_pressure_long=-0.30, snr=-0.90,
    ),
    # Directional but sub-trend: clears neutral_threshold, misses the SNR gate.
    "DRIFT_LONG": _metrics(
        signed_pressure_short=0.08, weighted_short=0.08,
        signed_pressure_long=0.08, snr=0.05,
    ),
    "DRIFT_SHORT": _metrics(
        signed_pressure_short=-0.08, weighted_short=-0.08,
        signed_pressure_long=-0.08, snr=-0.05,
    ),
    "ABSORBING": _metrics(
        pressure_price_divergence=True,
        signed_pressure_short=0.20, weighted_short=0.20,
        signed_pressure_long=0.20, snr=0.20,
    ),
    "CHOPPY": _metrics(sign_flip_rate=0.95),
    "NEUTRAL": _metrics(),
}


def _svi_state(**over) -> dict:
    """A ``ctx["svi"]`` row shaped like ``SVITracker.get_current_state``."""
    row = {
        "flow_regime": "NEUTRAL",
        "buckets_completed": 40,
        "bucket_duration_seconds": 30.0,
        "last_update_timestamp": (NOW - timedelta(seconds=30)).isoformat(),
    }
    row.update(over)
    return row


def _ctx(svi_row) -> dict:
    return {"instrument": "GCZ6", "svi": svi_row}


# ── every STATE in the enum, resolved through the production classifier ──────


@pytest.mark.parametrize("expected", sorted(STATE_ENUMS["svi"]))
def test_every_state_matches_the_production_tracker_verdict(expected):
    """The classifier reproduces ``SVITracker._classify_regime``'s own label.

    The metric shape is fed to the real tracker classifier FIRST. If production
    would not emit ``expected`` for that shape the test fails there — the
    classifier assertion below can never pass on a label production cannot
    produce.
    """
    produced = SVITracker._classify_regime(_SHAPES[expected], CFG)
    assert produced == expected, (
        f"production _classify_regime emitted {produced!r}, not {expected!r} — "
        "the metric shape, not the classifier, is wrong"
    )

    f = classify_svi(_ctx(_svi_state(flow_regime=produced)), None, NOW)

    assert f is not None
    assert f.specialist_key == "svi"
    assert f.state == expected
    assert f.state in STATE_ENUMS["svi"]
    assert f.degraded is False
    assert f.failure_class is None
    # The panel card renders one_line. KEY EVIDENCE still comes from the
    # (key, STATE) template table and never from this (operator, 2026-08-28).
    assert f.one_line
    # svi's contract emits no PRIMARY_LEVEL.
    assert f.primary_level is None
    assert f.primary_level_role is None


# ── the bias invariant — the highest-value assertion in this file ────────────


@pytest.mark.parametrize("state", sorted(STATE_ENUMS["svi"]))
def test_bias_is_populated_for_every_non_defer_state(state):
    """No non-DEFER Finding may leave ``bias`` None.

    ``fusion._bias_sign`` is the production reader; a None bias scores 0 there,
    which is how a correct-STATE classifier reproduces "conviction WAIT on every
    cycle".
    """
    f = classify_svi(_ctx(_svi_state(flow_regime=state)), None, NOW)
    assert f is not None
    assert f.bias is not None, f"{state} left bias unset — it would cast no vote"
    assert f.bias in {"LONG", "SHORT", "NEUTRAL"}


@pytest.mark.parametrize(
    ("state", "expected_sign"),
    [
        ("TRENDING_LONG", 1),
        ("DRIFT_LONG", 1),
        ("TRENDING_SHORT", -1),
        ("DRIFT_SHORT", -1),
        ("ABSORBING", 0),
        ("CHOPPY", 0),
        ("NEUTRAL", 0),
    ],
)
def test_bias_sign_through_the_production_fusion_reader(state, expected_sign):
    """Resolve the bias through ``fusion._bias_sign``, the code that votes."""
    f = classify_svi(_ctx(_svi_state(flow_regime=state)), None, NOW)
    assert _bias_sign(f) == expected_sign


def test_directional_states_are_exactly_the_continuation_gate_members():
    """LONG bias must line up with ``_select_regime``'s CONTINUATION_UP gate.

    ``mech_directive.py:822-835`` admits only {TRENDING_LONG, DRIFT_LONG}. A
    classifier that emitted LONG on some other state would advertise a vote the
    regime cascade can never act on.
    """
    long_states = {
        s
        for s in STATE_ENUMS["svi"]
        if classify_svi(_ctx(_svi_state(flow_regime=s)), None, NOW).bias == "LONG"
    }
    assert long_states == {"TRENDING_LONG", "DRIFT_LONG"}


# ── DEFER paths ──────────────────────────────────────────────────────────────


def test_warming_up_defers_and_is_not_in_the_enum():
    """WARMING_UP is a tracker regime but NOT a STATE — it must never leak."""
    assert "WARMING_UP" in FLOW_REGIMES
    assert "WARMING_UP" not in STATE_ENUMS["svi"]

    f = classify_svi(_ctx(_svi_state(flow_regime="WARMING_UP")), None, NOW)

    assert f is not None
    assert f.degraded is True
    assert f.state == DEFER_STATE["svi"]
    assert f.failure_class == "warmup"
    assert _bias_sign(f) == 0


def test_unmapped_regime_defers_rather_than_guessing():
    f = classify_svi(_ctx(_svi_state(flow_regime="SOMETHING_NEW")), None, NOW)
    assert f.degraded is True
    assert f.state == DEFER_STATE["svi"]
    assert f.failure_class == "unmapped_regime"


def test_missing_flow_regime_defers():
    row = _svi_state()
    del row["flow_regime"]
    f = classify_svi(_ctx(row), None, NOW)
    assert f.degraded is True
    assert f.failure_class == "unmapped_regime"


def test_absent_svi_key_returns_none_not_a_finding():
    """Absence is not a DEFER: the dimension simply has no own-input."""
    assert classify_svi({"instrument": "GCZ6"}, None, NOW) is None
    assert classify_svi({"svi": None}, None, NOW) is None
    assert classify_svi({"svi": "not-a-dict"}, None, NOW) is None
    assert classify_svi(None, None, NOW) is None


# ── stale clock ──────────────────────────────────────────────────────────────


def test_freshness_meta_stale_defers_even_with_a_confident_regime():
    """The production freshness verdict wins over the label on ctx."""
    ctx = _ctx(_svi_state(flow_regime="TRENDING_LONG"))
    ctx["_freshness_meta"] = {"svi": {"freshness": "stale", "warmup": "complete"}}

    f = classify_svi(ctx, None, NOW)

    assert f.degraded is True
    assert f.failure_class == "stale_clock"


def test_freshness_meta_live_votes():
    ctx = _ctx(_svi_state(flow_regime="TRENDING_LONG"))
    ctx["_freshness_meta"] = {"svi": {"freshness": "live", "warmup": "complete"}}
    f = classify_svi(ctx, None, NOW)
    assert f.degraded is False
    assert f.state == "TRENDING_LONG"


def test_warmup_incomplete_alone_does_not_defer():
    """The hardcoded ``buckets >= 20`` gate is deliberately NOT inherited.

    Recovering the ``buckets in [5, 20)`` band is the whole availability gain
    mechanizing ``svi`` buys (feasibility audit §2). A classifier that copied
    the runtime's warmup arm would buy nothing.
    """
    ctx = _ctx(_svi_state(flow_regime="DRIFT_LONG", buckets_completed=8))
    ctx["_freshness_meta"] = {"svi": {"freshness": "live", "warmup": "incomplete"}}

    f = classify_svi(ctx, None, NOW)

    assert f.degraded is False
    assert f.state == "DRIFT_LONG"
    assert f.bias == "LONG"


def test_stall_threshold_is_the_production_constant_not_a_local_literal():
    """Pin: the classifier must move when the PRODUCTION constant moves.

    ``_SVI_STALL_SECONDS`` is NOT the value under test — the test derives its
    two probes from it, so hardcoding a different ceiling inside the classifier
    fails here instead of passing on a coincidence.
    """
    assert _SVI_STALL_SECONDS == 1800  # documents today's value; not asserted logic

    at_ceiling = _ctx(_svi_state(
        flow_regime="TRENDING_LONG",
        bucket_duration_seconds=float(_SVI_STALL_SECONDS),
    ))
    over_ceiling = _ctx(_svi_state(
        flow_regime="TRENDING_LONG",
        bucket_duration_seconds=float(_SVI_STALL_SECONDS) + 1.0,
    ))

    assert classify_svi(at_ceiling, None, NOW).degraded is False
    over = classify_svi(over_ceiling, None, NOW)
    assert over.degraded is True
    assert over.failure_class == "stale_clock"


def test_update_age_arm_defers_on_a_frozen_clock():
    """A short last-closed bucket cannot see an in-progress stall; age can."""
    ctx = _ctx(_svi_state(
        flow_regime="TRENDING_LONG",
        bucket_duration_seconds=30.0,
        last_update_timestamp=(
            NOW - timedelta(seconds=_SVI_STALL_SECONDS + 60)
        ).isoformat(),
    ))
    f = classify_svi(ctx, None, NOW)
    assert f.degraded is True
    assert f.failure_class == "stale_clock"


def test_unparseable_update_timestamp_does_not_defer_on_its_own():
    """None age is "no opinion", matching ``_svi_update_age_seconds``."""
    ctx = _ctx(_svi_state(
        flow_regime="TRENDING_LONG", last_update_timestamp="not-a-timestamp"
    ))
    assert classify_svi(ctx, None, NOW).degraded is False


def test_now_omitted_skips_the_age_arm_but_keeps_the_bucket_arm():
    fresh = _ctx(_svi_state(flow_regime="TRENDING_LONG"))
    assert classify_svi(fresh, None, None).degraded is False

    stalled = _ctx(_svi_state(
        flow_regime="TRENDING_LONG",
        bucket_duration_seconds=float(_SVI_STALL_SECONDS) + 1.0,
    ))
    assert classify_svi(stalled, None, None).degraded is True


# ── purity / shape ───────────────────────────────────────────────────────────


def test_classifier_does_not_mutate_the_context():
    ctx = _ctx(_svi_state(flow_regime="TRENDING_LONG"))
    ctx["_freshness_meta"] = {"svi": {"freshness": "live"}}
    import copy

    before = copy.deepcopy(ctx)
    classify_svi(ctx, None, NOW)
    assert ctx == before


def test_ladder_is_not_read():
    """``svi`` reads no ladder window; a hostile ladder must change nothing."""
    ctx = _ctx(_svi_state(flow_regime="DRIFT_SHORT"))
    a = classify_svi(ctx, None, NOW)
    b = classify_svi(ctx, {"15m": {"range_points": 999.0}}, NOW)
    assert a == b

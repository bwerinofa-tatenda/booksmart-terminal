"""Phase 2 — mechanical ``options`` classifier.

Every STATE case is resolved through ``OptionsEngine._compute_hedging_pressure``
— the function that actually populates ``ctx["hedging_pressure"]`` — so a test
can never assert on a ``regime``/``wall_gravity`` pair the engine would not
produce. The synthetic-ctx tests exist only for the field shapes the engine
cannot be made to emit (a missing key, an out-of-enum label).

Three things this file is built around:

* **REVERSAL is unreachable by design** (the spec collapses REVERSAL and BALANCE
  into one condition, ``options.md:68-69``). That is pinned exhaustively, not
  anecdotally.
* **``DEFER_STATE["options"]`` IS "BALANCE"**, so an assertion on ``state`` alone
  proves nothing — every DEFER assertion here carries ``degraded`` and a distinct
  ``failure_class`` alongside it.
* Every non-DEFER finding carries a ``bias``; the vote is read from ``bias``, not
  ``state``.
"""

from __future__ import annotations

import copy
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.ai.context_engine import ContextEngine
from booksmart.ai.mech_dimensions import _HEDGING_BIAS, classify_options
from booksmart.ai.specialists.contract import DEFER_STATE, STATE_ENUMS
from booksmart.ai.specialists.fusion import _bias_sign
from booksmart.core.types import HedgingDirection, HedgingRegime
from booksmart.options.engine import OptionsEngine

NOW = datetime(2026, 8, 4, 12, 0, 0, tzinfo=timezone.utc)

# ``_compute_hedging_pressure`` touches only ``self._oi_shift_score`` (a
# staticmethod), so an uninitialised instance runs the REAL computation without
# dragging in a feed, a config or an event bus.
ENGINE = object.__new__(OptionsEngine)


def _hedging(**over) -> dict:
    """Run the PRODUCTION hedging computation over a snapshot.

    Defaults neutralise every non-wall term (``zero_gamma`` absent, ``pc_ratio``
    1.0, no OI shift) so ``score`` is ``0.35 * wall_gravity`` and the direction
    ladder is exercised by the wall geometry alone.
    """
    snapshot = {
        "spot_price": 3400.0,
        "total_gex": -1_000_000.0,
        "gross_gex": 4_000_000.0,
        "call_wall_strike": 3450.0,
        "put_wall_strike": 3350.0,
        "zero_gamma": None,
        "pc_ratio": 1.0,
        "oi_coverage": 0.9,
        "gex_basis": "oi",
    }
    snapshot.update(over)
    return ENGINE._compute_hedging_pressure(snapshot)


def _ctx(hedging: dict, *, spot: float | None = 3400.0) -> dict:
    """A ctx carrying the options own-payload set that this key reads."""
    ctx: dict = {"instrument": "GCZ6", "hedging_pressure": hedging}
    if spot is not None:
        ctx["options"] = {"spot_price": spot}
    return ctx


def _raw(regime, gravity, direction="NEUTRAL", **over) -> dict:
    """A hand-built ``hedging_pressure`` row, for shapes the engine cannot emit."""
    row = {
        "regime": regime,
        "wall_gravity": gravity,
        "direction": direction,
        "call_wall_strike": 3450.0,
        "put_wall_strike": 3350.0,
    }
    row.update(over)
    return row


# ── the vocabulary is the producer's own ─────────────────────────────────────


def test_bias_map_covers_the_production_direction_enum_exactly():
    """A new ``HedgingDirection`` member must fail here, not DEFER silently."""
    assert set(_HEDGING_BIAS) == {d.value for d in HedgingDirection}


def test_regime_vocabulary_is_the_production_enum():
    assert {r.value for r in HedgingRegime} == {"MEAN_REVERSION", "MOMENTUM"}


# ── CONTINUATION — a cleared wall in a short-gamma book ──────────────────────


@pytest.mark.parametrize(
    ("spot", "expected_gravity", "expected_bias"),
    [(3460.0, 1.0, "LONG"), (3340.0, -1.0, "SHORT")],
)
def test_cleared_wall_in_momentum_is_continuation(spot, expected_gravity, expected_bias):
    """Resolved through the engine: MOMENTUM + ``abs(wall_gravity) == 1``."""
    hedging = _hedging(spot_price=spot, total_gex=-1_000_000.0)

    assert hedging["regime"] == "MOMENTUM", "the snapshot, not the classifier, is wrong"
    assert hedging["wall_gravity"] == expected_gravity

    f = classify_options(_ctx(hedging, spot=spot), None, NOW)

    assert f is not None
    assert f.specialist_key == "options"
    assert f.state == "CONTINUATION"
    assert f.state in STATE_ENUMS["options"]
    assert f.degraded is False
    assert f.failure_class is None
    assert f.bias == expected_bias
    # The contract emits no PRIMARY_LEVEL; the walls reach the directive as
    # inputs.call_wall / put_wall instead.
    assert f.primary_level is None
    assert f.primary_level_role is None
    assert f.one_line is None


def test_momentum_wall_gravity_is_a_three_valued_cleared_wall_indicator():
    """Production pin: in MOMENTUM the engine emits ONLY -1.0 / 0.0 / +1.0.

    ``engine.py:825-829`` is a sentinel, not a tilt — which is why the classifier
    tests equality with 1.0 rather than a magnitude band.
    """
    seen = {
        _hedging(spot_price=spot, total_gex=-1_000_000.0)["wall_gravity"]
        for spot in (3300.0, 3340.0, 3350.0, 3400.0, 3450.0, 3460.0, 3500.0)
    }
    assert seen == {-1.0, 0.0, 1.0}


@pytest.mark.parametrize("gravity", [-0.999, -0.75, -0.5, 0.5, 0.75, 0.999])
def test_a_partial_wall_gravity_is_not_a_cleared_wall(gravity):
    """A sub-unit magnitude is a magnet TILT, never a cleared wall.

    Pinned separately from the production sweep above so a classifier that
    loosened the test to a magnitude band (``>= 0.5``) fails here rather than
    passing because production happens never to hand it such a value.
    """
    f = classify_options(_ctx(_raw("MOMENTUM", gravity, "BULLISH")), None, NOW)
    assert f.state == "BALANCE"
    assert f.degraded is False


def test_momentum_between_walls_is_balance_not_continuation():
    hedging = _hedging(spot_price=3400.0, total_gex=-1_000_000.0)

    assert hedging["regime"] == "MOMENTUM"
    assert hedging["wall_gravity"] == 0.0

    f = classify_options(_ctx(hedging), None, NOW)

    assert f.state == "BALANCE"
    assert f.degraded is False


# ── the regime conjunct is load-bearing ──────────────────────────────────────


def test_mean_reversion_pinned_to_the_put_wall_is_not_continuation():
    """``abs(wall_gravity) == 1`` alone does NOT mean a wall was cleared.

    The MEAN_REVERSION in-band tilt ``(call_dist - put_dist) / total_dist``
    (``engine.py:817-822``) saturates at +1.0 when spot sits exactly ON the put
    wall, because ``put_dist`` is 0. The engine is asked for that value here, so
    the case is real and not a hand-typed hypothetical. A classifier that keyed
    CONTINUATION off ``wall_gravity`` alone would publish a cleared-wall read for
    a long-gamma book pinned to its floor.
    """
    hedging = _hedging(spot_price=3350.0, total_gex=1_000_000.0)

    assert hedging["regime"] == "MEAN_REVERSION"
    assert hedging["wall_gravity"] == 1.0

    f = classify_options(_ctx(hedging, spot=3350.0), None, NOW)

    assert f.state == "BALANCE"
    assert f.degraded is False
    assert f.bias == "LONG"


def test_mean_reversion_at_the_call_wall_is_not_continuation():
    hedging = _hedging(spot_price=3450.0, total_gex=1_000_000.0)

    assert hedging["regime"] == "MEAN_REVERSION"
    assert hedging["wall_gravity"] == -1.0

    f = classify_options(_ctx(hedging, spot=3450.0), None, NOW)
    assert f.state == "BALANCE"
    assert f.degraded is False


@pytest.mark.parametrize("spot", [3360.0, 3400.0, 3440.0])
def test_mean_reversion_in_band_is_balance(spot):
    hedging = _hedging(spot_price=spot, total_gex=1_000_000.0)
    assert hedging["regime"] == "MEAN_REVERSION"

    f = classify_options(_ctx(hedging, spot=spot), None, NOW)
    assert f.state == "BALANCE"
    assert f.degraded is False


def test_flat_net_gex_is_mean_reversion_and_never_continuation():
    """``total_gex == 0`` is MEAN_REVERSION by the engine's own comment."""
    hedging = _hedging(spot_price=3460.0, total_gex=0.0)
    assert hedging["regime"] == "MEAN_REVERSION"

    f = classify_options(_ctx(hedging, spot=3460.0), None, NOW)
    assert f.state == "BALANCE"


# ── REVERSAL is unreachable, exhaustively ────────────────────────────────────


def test_reversal_is_in_the_enum_so_the_next_test_is_not_vacuous():
    assert "REVERSAL" in STATE_ENUMS["options"]


@pytest.mark.parametrize("regime", sorted(r.value for r in HedgingRegime))
@pytest.mark.parametrize("gravity", [-1.0, -0.5, -0.001, 0.0, 0.001, 0.5, 1.0])
@pytest.mark.parametrize("direction", sorted(d.value for d in HedgingDirection))
def test_reversal_is_never_emitted(regime, gravity, direction):
    """Sweep the whole field space the classifier reads. REVERSAL is invented."""
    f = classify_options(_ctx(_raw(regime, gravity, direction)), None, NOW)
    assert f is not None
    assert f.state != "REVERSAL"
    assert f.state in {"CONTINUATION", "BALANCE"}


def test_reversal_never_survives_the_production_computation_either():
    states = set()
    for total_gex in (-2_000_000.0, 0.0, 2_000_000.0):
        for spot in (3300.0, 3350.0, 3400.0, 3450.0, 3500.0):
            hedging = _hedging(spot_price=spot, total_gex=total_gex)
            states.add(classify_options(_ctx(hedging, spot=spot), None, NOW).state)
    assert states == {"CONTINUATION", "BALANCE"}


# ── the bias invariant ───────────────────────────────────────────────────────


@pytest.mark.parametrize("direction", sorted(d.value for d in HedgingDirection))
@pytest.mark.parametrize("regime", sorted(r.value for r in HedgingRegime))
@pytest.mark.parametrize("gravity", [-1.0, 0.0, 1.0])
def test_bias_is_populated_for_every_non_defer_state(direction, regime, gravity):
    """A populated STATE with ``bias=None`` casts no vote — the sprint's own bug."""
    f = classify_options(_ctx(_raw(regime, gravity, direction)), None, NOW)
    assert f.degraded is False
    assert f.bias is not None, f"{regime}/{direction} left bias unset"
    assert f.bias in {"LONG", "SHORT", "NEUTRAL"}


@pytest.mark.parametrize(
    ("direction", "expected_sign"),
    [
        ("STRONG_BULLISH", 1),
        ("BULLISH", 1),
        ("NEUTRAL", 0),
        ("BEARISH", -1),
        ("STRONG_BEARISH", -1),
    ],
)
def test_bias_sign_through_the_production_fusion_reader(direction, expected_sign):
    """``fusion._bias_sign`` is the code that actually votes."""
    f = classify_options(_ctx(_raw("MOMENTUM", 0.0, direction)), None, NOW)
    assert _bias_sign(f) == expected_sign


def test_bias_comes_from_direction_not_from_the_state():
    """A CONTINUATION state does not imply a directional bias, and vice versa."""
    neutral_continuation = classify_options(
        _ctx(_raw("MOMENTUM", 1.0, "NEUTRAL")), None, NOW
    )
    assert neutral_continuation.state == "CONTINUATION"
    assert neutral_continuation.bias == "NEUTRAL"

    directional_balance = classify_options(
        _ctx(_raw("MEAN_REVERSION", 0.2, "STRONG_BEARISH")), None, NOW
    )
    assert directional_balance.state == "BALANCE"
    assert directional_balance.bias == "SHORT"


def test_the_engine_direction_ladder_reaches_the_vote():
    """Resolve the whole chain: snapshot -> engine direction -> bias -> vote."""
    hedging = _hedging(spot_price=3460.0, total_gex=-1_000_000.0)
    assert hedging["direction"] == "BULLISH"
    assert _bias_sign(classify_options(_ctx(hedging, spot=3460.0), None, NOW)) == 1


# ── DEFER paths — each with its own failure_class ────────────────────────────


@pytest.mark.parametrize(
    ("hedging", "expected_class"),
    [
        (_raw(None, 0.0, "NEUTRAL"), "hedging_regime_unavailable"),
        (_raw("SOMETHING_NEW", 0.0, "NEUTRAL"), "hedging_regime_unavailable"),
        (_raw("MOMENTUM", 0.0, "SIDEWAYS"), "unmapped_hedging_direction"),
        (_raw("MOMENTUM", 0.0, None), "unmapped_hedging_direction"),
        (_raw("MOMENTUM", 0.0, "NEUTRAL", call_wall_strike=0.0),
         "wall_geometry_unavailable"),
        (_raw("MOMENTUM", 0.0, "NEUTRAL", put_wall_strike=0.0),
         "wall_geometry_unavailable"),
        (_raw("MOMENTUM", 0.0, "NEUTRAL", call_wall_strike=None),
         "wall_geometry_unavailable"),
        (_raw("MOMENTUM", 0.0, "NEUTRAL", wall_gravity=None),
         "wall_gravity_unavailable"),
        (_raw("MOMENTUM", 0.0, "NEUTRAL", wall_gravity="0.0"),
         "wall_gravity_unavailable"),
        (_raw("MOMENTUM", 0.0, "NEUTRAL", wall_gravity=True),
         "wall_gravity_unavailable"),
    ],
)
def test_defer_paths_are_degraded_and_individually_labelled(hedging, expected_class):
    f = classify_options(_ctx(hedging), None, NOW)
    assert f is not None
    assert f.degraded is True
    assert f.failure_class == expected_class
    assert f.state == DEFER_STATE["options"]
    assert _bias_sign(f) == 0


def test_a_missing_regime_key_defers():
    hedging = _raw("MOMENTUM", 0.0, "BULLISH")
    del hedging["regime"]
    f = classify_options(_ctx(hedging), None, NOW)
    assert f.degraded is True
    assert f.failure_class == "hedging_regime_unavailable"


def test_a_missing_wall_gravity_key_defers():
    hedging = _raw("MOMENTUM", 0.0, "BULLISH")
    del hedging["wall_gravity"]
    f = classify_options(_ctx(hedging), None, NOW)
    assert f.degraded is True
    assert f.failure_class == "wall_gravity_unavailable"


def test_a_present_non_positive_spot_defers_on_the_geometry():
    """``engine.py:815`` gates on ``spot > 0`` too; a forced 0.0 is not balance."""
    hedging = _raw("MEAN_REVERSION", 0.0, "NEUTRAL")
    f = classify_options(_ctx(hedging, spot=0.0), None, NOW)
    assert f.degraded is True
    assert f.failure_class == "wall_geometry_unavailable"


def test_an_absent_options_snapshot_does_not_defer():
    """The snapshot is optional context, not the gate — the gate is hedging_pressure."""
    f = classify_options(_ctx(_raw("MEAN_REVERSION", 0.2, "BULLISH"), spot=None), None, NOW)
    assert f.degraded is False
    assert f.state == "BALANCE"
    assert f.bias == "LONG"


def test_absent_hedging_pressure_returns_none_not_a_finding():
    """Absence of the own-input gate is not a DEFER — the key simply has no input."""
    assert classify_options({"instrument": "GCZ6"}, None, NOW) is None
    assert classify_options({"hedging_pressure": None}, None, NOW) is None
    assert classify_options({"hedging_pressure": []}, None, NOW) is None
    assert classify_options(None, None, NOW) is None


# ── the DEFER aliasing trap ──────────────────────────────────────────────────


def test_defer_balance_and_computed_balance_are_only_told_apart_by_degraded():
    """``DEFER_STATE["options"] == "BALANCE"``, so ``state`` cannot carry the reason.

    Both findings below publish the SAME state and the SAME NEUTRAL vote. A test
    that asserted only ``state == DEFER_STATE["options"]`` would pass on either,
    which is exactly how a mutant that deleted the DEFER branch could survive.
    """
    computed = classify_options(_ctx(_raw("MEAN_REVERSION", 0.2, "NEUTRAL")), None, NOW)
    deferred = classify_options(_ctx(_raw("UNKNOWN_REGIME", 0.2, "NEUTRAL")), None, NOW)

    assert computed.state == deferred.state == DEFER_STATE["options"] == "BALANCE"
    assert _bias_sign(computed) == _bias_sign(deferred) == 0

    assert computed.degraded is False and deferred.degraded is True
    assert computed.failure_class is None
    assert deferred.failure_class == "hedging_regime_unavailable"


# ── purity / shape ───────────────────────────────────────────────────────────


def test_classifier_does_not_mutate_the_context():
    ctx = _ctx(_hedging(spot_price=3460.0))
    before = copy.deepcopy(ctx)
    classify_options(ctx, None, NOW)
    assert ctx == before


def test_ladder_and_now_are_not_read():
    ctx = _ctx(_hedging(spot_price=3460.0))
    assert classify_options(ctx, None, NOW) == classify_options(
        ctx, {"15m": {"range_points": 999.0}}, None
    )


def test_no_state_outside_the_enum_is_ever_emitted():
    for regime in (None, "MOMENTUM", "MEAN_REVERSION", "junk"):
        for gravity in (None, -1.0, 0.0, 1.0, "x"):
            for direction in (None, "BULLISH", "BEARISH", "NEUTRAL", "junk"):
                f = classify_options(_ctx(_raw(regime, gravity, direction)), None, NOW)
                assert f.state in STATE_ENUMS["options"]


# ── staleness — T20 second half ──────────────────────────────────────────────
#
# A payload restored by ``hydrate_latest`` is complete and internally consistent,
# so every arm above passes and the classifier votes at weight 1.0 on a read that
# can be most of a day old. Measured 2026-08-14 over 30 days of
# ``public.hedging_pressure``, time-weighted: a restart at a uniformly random
# moment hydrates a payload graded stale-but-accepted 29.8 % of the time on ES,
# 26.3 % on GC and 60.4 % on NQ, the last because NDX options are RTH-only and
# leave a 17.7 h p95 hole that still falls under ``HYDRATE_MAX_AGE``.
#
# The threshold is ``coverage_complete``, which is the line the producer already
# calls "stale beyond 2x horizon" (``context_engine.py:717``). It is NOT
# ``freshness != "live"``: that would fire past 30 minutes, below the p50 write
# gap on all three products, and would be a bound tighter than the system's own.


def _ctx_graded(hedging: dict, *, age_seconds: float) -> dict:
    """A RESTORED-shape ctx graded by the PRODUCTION freshness computation.

    The meta is never hand-built here. Writing the dict this file wants to read
    is how a control comes to agree with the bug instead of with the producer,
    so the grade is taken from ``_compute_freshness_meta`` itself.

    Everything is stamped in ``NOW``'s frame, the same clock the classifier is
    given. An earlier draft stamped the timestamp off the real wall clock while
    passing ``NOW``, which made the age negative and silently disabled the
    fallback; the clause isolation then looked clean for the wrong reason.
    """
    hp = dict(hedging)
    hp["timestamp"] = (NOW - timedelta(seconds=age_seconds)).isoformat()
    ctx: dict = {"instrument": "GCZ6", "hedging_pressure": hp}
    engine = object.__new__(ContextEngine)
    ctx["_freshness_meta"] = engine._compute_freshness_meta(ctx, NOW)
    return ctx


def _ctx_inherited_stale(hedging: dict, *, snapshot_age: float) -> dict:
    """A LIVE payload beside a stale snapshot, graded by the producer.

    This is the case only the meta clause can catch, and it is a real one: the
    options pipeline is still running, so the hedging payload carries no
    ``timestamp`` of its own and the fallback has nothing to age, but the
    snapshot it was derived from has gone stale and ``_compute_freshness_meta``
    passes that grade down (``context_engine.py:729-733``). Before this gate
    existed that state voted at weight 1.0 exactly like a restored one.
    """
    assert "timestamp" not in hedging, "a live payload must carry no timestamp"
    snap_time = (NOW - timedelta(seconds=snapshot_age)).isoformat()
    ctx: dict = {
        "instrument": "GCZ6",
        "hedging_pressure": dict(hedging),
        "options": {"spot_price": 3460.0, "timestamp": snap_time},
    }
    engine = object.__new__(ContextEngine)
    ctx["_freshness_meta"] = engine._compute_freshness_meta(ctx, NOW)
    return ctx


def test_a_stale_hedging_payload_defers_instead_of_voting():
    """The T20 second half: a 12.8 h restored read must not vote at weight 1.0."""
    hedging = _hedging(spot_price=3460.0, total_gex=-1_000_000.0)
    assert hedging["regime"] == "MOMENTUM", "the snapshot, not the classifier, is wrong"

    ctx = _ctx_graded(hedging, age_seconds=46_000)
    assert ctx["_freshness_meta"]["hedging_pressure"]["coverage_complete"] is False

    f = classify_options(ctx, None, NOW)

    assert f.degraded is True
    assert f.failure_class == "hedging_data_stale"
    assert f.state == DEFER_STATE["options"]
    # DEFER_STATE["options"] IS "BALANCE", so state alone proves nothing; the
    # vote is what this row exists to stop.
    assert _bias_sign(f) == 0


def test_a_fresh_payload_is_still_classified_normally():
    """Control, built from the same producer: 900 s is inside the horizon.

    Without this an over-broad gate that deferred on every graded payload would
    pass the test above and silence the dimension outright.
    """
    hedging = _hedging(spot_price=3460.0, total_gex=-1_000_000.0)

    ctx = _ctx_graded(hedging, age_seconds=900)
    assert ctx["_freshness_meta"]["hedging_pressure"]["coverage_complete"] is True

    f = classify_options(ctx, None, NOW)

    assert f.state == "CONTINUATION"
    assert f.degraded is False
    assert f.failure_class is None
    assert f.bias == "LONG"


def test_staleness_is_recomputed_when_the_freshness_meta_is_absent():
    """The fallback clause, pinned separately from the meta clause.

    ``_compute_freshness_meta`` always runs in production, so this is the path
    that protects against the gate silently disappearing if it ever stops. It
    mirrors ``_svi_stale_class``: same constant, same helper, so the two cannot
    drift.
    """
    hedging = _hedging(spot_price=3460.0, total_gex=-1_000_000.0)
    hp = dict(hedging)
    hp["timestamp"] = (NOW - timedelta(seconds=46_000)).isoformat()
    ctx = {"instrument": "GCZ6", "hedging_pressure": hp}
    assert "_freshness_meta" not in ctx

    f = classify_options(ctx, None, NOW)

    assert f.degraded is True
    assert f.failure_class == "hedging_data_stale"


def test_a_live_payload_carries_no_timestamp_so_the_fallback_stays_inert():
    """Why the fallback cannot degrade the normal path.

    ``_compute_hedging_pressure`` emits no ``timestamp``; only
    ``hydrate_latest`` adds one (``engine.py:1232``). So on the live path there
    is nothing for the fallback to age, and it cannot invent staleness.
    """
    assert "timestamp" not in _hedging(spot_price=3460.0, total_gex=-1_000_000.0)

    f = classify_options(_ctx(_hedging(spot_price=3460.0)), None, NOW)
    assert f.degraded is False


def test_a_live_payload_beside_a_stale_snapshot_defers_on_the_inherited_grade():
    """The meta clause alone, on a state the fallback structurally cannot see.

    The pipeline is still running, so the payload carries no ``timestamp`` and
    there is nothing to age; but the snapshot it was derived from has gone
    stale and the producer passes that grade down. Only the meta read catches
    it, which is what makes this row the mutation kill for the first clause:
    the two ``_ctx_graded`` rows above are caught by either clause and so pin
    neither one on its own.

    It is also the case that motivates the gate beyond restarts. A stalled
    options poll with a live pipeline is not a hydrate at all, and before this
    it voted at weight 1.0 on a chain of walls half a day old.
    """
    hedging = _hedging(spot_price=3460.0, total_gex=-1_000_000.0)
    ctx = _ctx_inherited_stale(hedging, snapshot_age=46_000)

    hp_meta = ctx["_freshness_meta"]["hedging_pressure"]
    assert hp_meta["coverage_complete"] is False
    assert "data_age_seconds" not in hp_meta, "inherited, not aged from its own stamp"
    assert "timestamp" not in ctx["hedging_pressure"], "the fallback has nothing to read"

    f = classify_options(ctx, None, NOW)

    assert f.degraded is True
    assert f.failure_class == "hedging_data_stale"
    assert _bias_sign(f) == 0


def test_a_live_payload_beside_a_fresh_snapshot_is_still_classified_normally():
    """Control for the row above, so the inherited grade is read, not assumed."""
    hedging = _hedging(spot_price=3460.0, total_gex=-1_000_000.0)
    ctx = _ctx_inherited_stale(hedging, snapshot_age=900)

    assert ctx["_freshness_meta"]["hedging_pressure"]["coverage_complete"] is True

    f = classify_options(ctx, None, NOW)

    assert f.state == "CONTINUATION"
    assert f.degraded is False


def test_staleness_outranks_the_other_defer_causes():
    """A stale payload reports staleness, not whichever arm also happens to fail.

    Matches ``classify_svi``, which tests the clock before reading the label.
    Without the ordering the operator sees ``hedging_regime_unavailable`` on a
    payload whose real problem is that it is twelve hours old.
    """
    ctx = _ctx_graded(_raw("UNKNOWN_REGIME", 0.2, "NEUTRAL"), age_seconds=46_000)

    f = classify_options(ctx, None, NOW)

    assert f.failure_class == "hedging_data_stale"

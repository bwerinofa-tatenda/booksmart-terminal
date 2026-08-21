"""Phase 2 — mechanical ``volume_profile`` classifier.

This is the one dimension that emits NO confident Finding, so the tests are
mostly proofs of a negative and of the *cost* of that negative:

* the flag state — ``developing_va_enabled``, off on the dataclass and, since
  F8a on 2026-08-21, on in all three shipped templates — is resolved through the
  REAL ``VolumeProfileTracker`` fed real ``TradeEvent``s under the REAL shipped
  product configs, never asserted from a hand-written dict. The DEFER survived
  that reversal, because what blocks a confident Finding here is the missing
  RULE, not the missing input;
* the decision-path cost is measured through the production readers themselves
  (``mech_directive._fstate`` / ``._flevel``, R8's own predicate, and
  ``fusion.fuse_panel``), comparing the degraded Finding against the confident
  BALANCE it replaces. Those tests are what license the ruling; a claim that "R8
  behaves identically" is worthless unless R8 is the thing asked;
* ``DEFER_STATE["volume_profile"]`` is "BALANCE", which is also what a computed
  read would carry, so no assertion here rests on ``state`` alone.
"""

from __future__ import annotations

import copy
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
import yaml

from booksmart.ai.mech_dimensions import classify_volume_profile
from booksmart.ai.mech_directive import _flevel, _frole, _fstate
from booksmart.ai.specialists.contract import DEFER_STATE, STATE_ENUMS, Finding
from booksmart.ai.specialists.fusion import _bias_sign, fuse_panel, fuse_shared_level
from booksmart.core.types import Side, TradeEvent
from booksmart.indicators.volume_profile.config import VolumeProfileConfig
from booksmart.indicators.volume_profile.tracker import VolumeProfileTracker
from booksmart.products.templates import template_path_by_product

NOW = datetime(2026, 8, 4, 12, 0, 0, tzinfo=timezone.utc)

TEMPLATE_DIR = Path(__file__).resolve().parents[2] / "config" / "templates"
# The template each product actually runs on, read from the profiles rather than
# globbed by filename. A glob for ``*-default.yaml`` used to answer this, and it
# was wrong for ES and NQ, which run their ``-draft`` files.
RUNTIME_TEMPLATES = sorted(template_path_by_product().values())


def _tracker_state(config: VolumeProfileConfig, *, hours: float = 6.0) -> dict:
    """Drive the REAL tracker for ``hours`` of two-sided tape and read its state.

    The walk covers 21 distinct prices on a $1.00 bin, which has to stay clear of
    ``min_occupied_bins``: at 11 it was clear of the floor of 8 and went under
    D268's 16, which withholds the settled band and makes every assertion below
    read as a developing-window finding rather than a participation one.
    """
    tracker = VolumeProfileTracker(bin_size=1.0, config=config)
    start = NOW - timedelta(hours=hours)
    steps = int(hours * 60)
    for minute in range(steps):
        ts = start + timedelta(minutes=minute)
        price = 3400.0 + (minute % 21) - 10
        tracker.on_trade(
            TradeEvent(
                instrument="GCZ6",
                exchange_timestamp=ts,
                price=price,
                volume=50,
                side=Side.BUY if minute % 2 else Side.SELL,
            )
        )
    return tracker.get_state("GCZ6")


def _ctx(vp: dict | None = None) -> dict:
    return {"instrument": "GCZ6", "volume_profile": _tracker_state(VolumeProfileConfig())
            if vp is None else vp}


# ── the blocking fact, resolved through production ───────────────────────────


def test_the_shipped_default_enables_the_developing_window():
    """F8a. The dataclass default moved with GC's template, not against it.

    This was ``is False`` until 2026-08-21. It could not stay: the dataclass IS
    GC's config (see ``min_occupied_bins`` and ``cluster_ticks`` in
    ``volume_profile/config.py``, both pinned equal to gc-default.yaml), and
    ``tests/fixtures/golden_config_gc.json`` renders the clean default and the
    GC-template resolution into ONE key. One key cannot hold two answers, so a
    GC production value changes in both places or in neither.
    """
    assert VolumeProfileConfig().developing_va_enabled is True


@pytest.mark.parametrize("template", RUNTIME_TEMPLATES, ids=lambda p: p.stem)
def test_every_shipped_product_template_enables_it(template):
    """F8a. All three shipped products turn the developing window ON.

    This assertion was ``is False`` until 2026-08-21 and pinned T16/D202, the
    2026-08-12 scope ruling that left the window computed nowhere. The operator
    reversed that ruling and asked for it on all three products, so the guard
    is inverted rather than deleted: the fact it protects is still a fact worth
    a test, only the value moved.

    Kept separate from the dataclass test above even though both now assert
    True, because they pin different things: ES and NQ carry their own templates
    and are NOT covered by the golden fixture's byte-equivalence pairing, so a
    later change to GC's default cannot silently answer for them.
    """
    section = yaml.safe_load(template.read_text(encoding="utf-8"))["volume_profile"]
    assert section["developing_va_enabled"] is True, template.name


def test_the_runtime_templates_cover_all_three_products():
    """Guards the test above from silently checking nothing."""
    assert {p.stem for p in RUNTIME_TEMPLATES} == {
        "gc-default", "es-draft", "nq-draft"
    }


def test_the_real_tracker_returns_an_all_none_developing_window():
    """With the flag OFF, a full session of real trades yields None on every
    developing field.

    Resolved through ``VolumeProfileTracker.get_state``, the function that
    actually populates ``ctx["volume_profile"]``, rather than a hand-written
    fixture. The flag is now passed explicitly: F8a turned the default on, and
    this test is about what the flag gates, not about what the default is.
    """
    state = _tracker_state(replace(VolumeProfileConfig(), developing_va_enabled=False))

    assert state["value_area_low"] is not None, "the session VA IS populated"
    assert state["value_area_high"] is not None
    assert state["poc"] is not None

    for field in (
        "developing_value_area_low",
        "developing_value_area_high",
        "developing_poc",
        "developing_coverage_minutes",
    ):
        assert state[field] is None, field


def test_the_developing_window_is_reachable_when_the_flag_is_on():
    """Pin that the field being None is the FLAG, not an empty-data artefact.

    Without this, the test above would pass on a tracker that never computed a
    developing VA under any configuration, and the DEFER would be attributed to
    the wrong cause.
    """
    state = _tracker_state(replace(VolumeProfileConfig(), developing_va_enabled=True))
    assert state["developing_value_area_low"] is not None
    assert state["developing_poc"] is not None


# ── the classifier always defers ─────────────────────────────────────────────


def test_a_live_session_profile_still_defers():
    """The F8a non-interference pin: the window is ON and the DEFER survives.

    ``_ctx()`` drives the real tracker under the real default, which since F8a
    computes the developing window, so the classifier takes its SECOND branch
    and the ``failure_class`` moves to ``developing_va_unimplemented``. What
    blocks a confident Finding here is the missing RULE, not the missing input,
    and F8b is what supplies the rule.
    """
    f = classify_volume_profile(_ctx(), None, NOW)

    assert f is not None
    assert f.specialist_key == "volume_profile"
    assert f.degraded is True
    assert f.failure_class == "developing_va_unimplemented"
    assert f.state == DEFER_STATE["volume_profile"]
    assert f.bias == "NEUTRAL"
    assert _bias_sign(f) == 0
    assert f.primary_level is None
    assert f.primary_level_role is None


def test_a_disabled_window_defers_with_the_other_failure_class():
    """The classifier's FIRST branch, which F8a moved production off.

    Added with F8a because moving the two assertions above onto
    ``developing_va_unimplemented`` left this branch with no test asserting its
    ``failure_class`` at all. It is still reachable: any caller passing a
    disabled config, and it is the shape a cold window presents before it has
    ``developing_min_coverage_minutes`` of tape. Both branches DEFER with the
    same state and the same bias, so ``failure_class`` is the only thing that
    tells them apart.
    """
    off = _tracker_state(replace(VolumeProfileConfig(), developing_va_enabled=False))
    f = classify_volume_profile(_ctx(off), None, NOW)

    assert f is not None
    assert f.degraded is True
    assert f.failure_class == "developing_va_disabled"
    assert f.state == DEFER_STATE["volume_profile"]
    assert f.bias == "NEUTRAL"


def test_no_non_degraded_finding_is_ever_produced():
    """The un-emittable-output pin for this dimension.

    Sweeps a session profile that is deep inside value, far outside value, and
    sitting on an excursion — every shape that would tempt a proxy.
    """
    session = _tracker_state(VolumeProfileConfig())
    shapes = [
        session,
        {**session, "excursion_started_at": (NOW - timedelta(hours=3)).isoformat()},
        {**session, "value_area_low": 3300.0, "value_area_high": 3310.0},
        {**session, "poc": None, "value_area_low": None, "value_area_high": None},
        {},
        {"poc": 3400.0},
    ]
    for vp in shapes:
        for price in (3200.0, 3400.0, 3600.0):
            f = classify_volume_profile(
                {"volume_profile": vp, "current_price": price}, None, NOW
            )
            assert f.degraded is True, vp
            assert f.failure_class is not None
            assert f.state in STATE_ENUMS["volume_profile"]


def test_bias_is_populated_for_every_non_defer_state():
    """Holds VACUOUSLY here — and the test says so rather than looking green.

    There is no non-DEFER path, so there is no state to check. What is asserted
    instead is the two things that make the vacuity safe: the set of non-degraded
    findings is empty, and the degraded finding still carries a NEUTRAL bias (a
    ``bias=None`` finding would break ``_bias_sign``'s contract even while
    scoring 0).
    """
    session = _tracker_state(VolumeProfileConfig())
    developing = _tracker_state(
        replace(VolumeProfileConfig(), developing_va_enabled=True)
    )
    findings = [
        classify_volume_profile({"volume_profile": vp}, None, NOW)
        for vp in (session, developing, {}, {"poc": 3400.0})
    ]

    assert [f for f in findings if not f.degraded] == []
    for f in findings:
        assert f.bias == "NEUTRAL"
        assert _bias_sign(f) == 0


def test_excursion_duration_is_not_used_as_an_acceptance_proxy():
    """An hours-long excursion must not manufacture CONTINUATION.

    An invented CONTINUATION SUPPRESSES R8's WAIT (``mech_directive.py:590-599``)
    on a live directional call, which is strictly worse than a missing label.
    """
    session = _tracker_state(VolumeProfileConfig())
    for hours in (0, 1, 4, 12):
        vp = {**session,
              "excursion_started_at": (NOW - timedelta(hours=hours)).isoformat()}
        f = classify_volume_profile({"volume_profile": vp}, None, NOW)
        assert _fstate(f) is None
        assert f.state != "CONTINUATION"


def test_a_populated_developing_window_defers_with_a_different_reason():
    """The failure_class must not blame a flag that is evidently on."""
    vp = _tracker_state(replace(VolumeProfileConfig(), developing_va_enabled=True))
    assert vp["developing_poc"] is not None

    f = classify_volume_profile({"volume_profile": vp}, None, NOW)

    assert f.degraded is True
    assert f.failure_class == "developing_va_unimplemented"
    assert f.failure_class != "developing_va_disabled"


@pytest.mark.parametrize(
    "field",
    ["developing_value_area_low", "developing_value_area_high", "developing_poc"],
)
def test_any_single_populated_developing_field_changes_the_reason(field):
    vp = {**_tracker_state(VolumeProfileConfig()), field: 3400.0}
    f = classify_volume_profile({"volume_profile": vp}, None, NOW)
    assert f.failure_class == "developing_va_unimplemented"


def test_absent_volume_profile_key_returns_none_not_a_finding():
    assert classify_volume_profile({"instrument": "GCZ6"}, None, NOW) is None
    assert classify_volume_profile({"volume_profile": None}, None, NOW) is None
    assert classify_volume_profile({"volume_profile": []}, None, NOW) is None
    assert classify_volume_profile(None, None, NOW) is None


# ── the DEFER aliasing trap ──────────────────────────────────────────────────


def _confident_balance(primary_level=None) -> Finding:
    """The confident BALANCE this classifier deliberately does NOT emit."""
    return Finding(
        specialist_key="volume_profile",
        bias="NEUTRAL",
        state="BALANCE",
        trajectory=None,
        confidence=None,
        one_line=None,
        report=None,
        primary_level=primary_level,
        primary_level_role=None,
        degraded=False,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=None,
        raw="",
    )


def test_the_defer_state_is_indistinguishable_from_a_computed_balance():
    """``state`` alone proves nothing here — only ``degraded`` carries the reason."""
    deferred = classify_volume_profile(_ctx(), None, NOW)
    computed = _confident_balance()

    assert deferred.state == computed.state == DEFER_STATE["volume_profile"] == "BALANCE"
    assert deferred.bias == computed.bias == "NEUTRAL"

    assert deferred.degraded is True and computed.degraded is False
    assert deferred.failure_class == "developing_va_unimplemented"
    assert computed.failure_class is None


# ── the cost of deferring, measured through the production readers ───────────


def test_r8_fires_identically_on_the_defer_and_on_a_confident_balance():
    """R8's own predicate, transcribed from ``mech_directive.py:597``.

    R8 is the ONLY reader of ``_fstate(vp)`` — pinned by the next test — and it
    tests ``!= "CONTINUATION"``, which ``None`` satisfies exactly as "BALANCE"
    does. This is the whole licence for emitting no confident BALANCE.
    """
    deferred = classify_volume_profile(_ctx(), None, NOW)
    computed = _confident_balance()

    assert (_fstate(deferred) != "CONTINUATION") is (_fstate(computed) != "CONTINUATION")
    assert _fstate(deferred) is None
    assert _fstate(computed) == "BALANCE"


def test_r8_is_the_only_rule_that_reads_the_volume_profile_state():
    """Pin the premise: a second ``_fstate(vp)`` reader would invalidate the ruling."""
    import inspect

    from booksmart.ai import mech_directive

    src = inspect.getsource(mech_directive)
    assert src.count("_fstate(vp)") == 1, "a new vp STATE reader appeared"
    assert src.count("_flevel(vp)") == 1


def test_the_level_readers_return_the_same_thing_either_way():
    """Invalidation selection (``:717``) reads ``_flevel(vp)``.

    The contract's PRIMARY_LEVEL is the developing POC / VA edge, also None
    today, so a confident BALANCE would publish no level either.
    """
    deferred = classify_volume_profile(_ctx(), None, NOW)
    computed = _confident_balance()
    assert _flevel(deferred) == _flevel(computed) is None
    assert _frole(deferred) == _frole(computed) is None


def test_the_fusion_tally_is_unchanged_by_deferring():
    """``fuse_panel`` cannot see this finding at all since A4.

    Before A4 the guard was that ``fuse_panel`` skips every zero-vote dimension,
    so a deferred VP and a confident BALANCE tallied the same. A4 removed
    volume_profile from the counted set outright, which makes the same equality
    hold for a stronger reason: neither finding reaches the ledger. The equality
    assertions are kept because they are what the ruling was licensed on, and the
    per-dimension assertions are replaced by the absence they became.
    """
    liq = Finding(
        specialist_key="liquidity",
        bias="LONG",
        state="ABSORPTION_WALL",
        trajectory=None,
        confidence=None,
        one_line=None,
        report=None,
        primary_level=3400.0,
        primary_level_role="SUPPORT",
        degraded=False,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=None,
        raw="",
    )

    class _Panel:
        def __init__(self, findings):
            self.findings = findings
            self.panel_id = "p1"

    deferred = classify_volume_profile(_ctx(), None, NOW)
    with_defer = fuse_panel(_Panel({"volume_profile": deferred, "liquidity": liq}))
    with_balance = fuse_panel(
        _Panel({"volume_profile": _confident_balance(), "liquidity": liq})
    )

    assert with_defer.alignment_score == with_balance.alignment_score
    assert with_defer.dimensions_aligned == with_balance.dimensions_aligned
    assert with_defer.long_alignment_score == with_balance.long_alignment_score
    assert "VOLUME-PROFILE" not in with_defer.dim_votes
    assert "VOLUME-PROFILE" not in with_balance.dim_votes
    # Liquidity alone, at its own full weight, in both panels.
    assert with_defer.alignment_score == 1.0
    assert with_defer.dim_votes["BOOK-LIQUIDITY"].weight == 1.0


def test_the_co_location_weight_is_unchanged_by_deferring():
    """The 1.5 VP↔book bonus needs a PRIMARY_LEVEL, which neither finding has."""
    liq = Finding(
        specialist_key="liquidity",
        bias="LONG",
        state="ABSORPTION_WALL",
        trajectory=None,
        confidence=None,
        one_line=None,
        report=None,
        primary_level=3400.0,
        primary_level_role="SUPPORT",
        degraded=False,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=None,
        raw="",
    )
    deferred = classify_volume_profile(_ctx(), None, NOW)
    assert fuse_shared_level(deferred, liq) == fuse_shared_level(
        _confident_balance(), liq
    ) == 1.0


# ── purity ───────────────────────────────────────────────────────────────────


def test_classifier_does_not_mutate_the_context():
    ctx = _ctx()
    before = copy.deepcopy(ctx)
    classify_volume_profile(ctx, None, NOW)
    assert ctx == before


def test_ladder_and_now_are_not_read():
    ctx = _ctx()
    assert classify_volume_profile(ctx, None, NOW) == classify_volume_profile(
        ctx, {"15m": {"range_points": 999.0}}, None
    )

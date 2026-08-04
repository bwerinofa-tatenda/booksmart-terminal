"""Value-area excursion fade candidate source — spec pins (sprint 1, raw condition).

Design authority is ``docs/value-area-trigger-spec.md``; every expected value here
is worked out by hand from the spec's own numbers (§1's condition table, §3.2's
field contract, Q1/Q2b/Q4/Q6 rulings) and from the LOCKED ES product row, never
re-derived from the module under test.

Seam: ``build_construction_menu`` -> ``assess_construction``. Nothing here calls a
private helper, and the ctx dicts are the shapes ``context_engine`` publishes.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.signals import construction as C

NOW = datetime(2026, 8, 3, 15, 0, 0, tzinfo=timezone.utc)

# Hand-picked ES geometry. Value area [5290.0, 5300.0]; a poke to 5302.0 is
# 8 ticks (0.25 each) beyond VAH — deeper than the 1-tick topology slop, which
# is the case Q1 says the VA boundary cannot anchor.
VAH = 5300.0
VAL = 5290.0
POC = 5295.0
POKE_ABOVE = 5302.0
POKE_BELOW = 5288.0
# The high the excursion actually reached before price retraced to POKE_ABOVE.
# Deliberately NOT equal to any live price used below, so the shipped anchor
# (live reference) and Q1's ruled anchor (excursion extreme) are distinguishable.
EXCURSION_EXTREME_ABOVE = 5308.0

# Deliberately not a round offset and deliberately not ``NOW``: nothing that
# re-computes a timestamp from the clock can reproduce this string.
ONSET_FRESH = (NOW - timedelta(seconds=600, microseconds=123456)).isoformat()
ONSET_STALE = (NOW - timedelta(seconds=700)).isoformat()


def _es() -> C.ConstructionParams:
    """The ES params exactly as production builds them (locked-table factory)."""
    return C.construction_params_for_product(
        "ES", tick=0.25, level_grid_ticks=16, min_t1_ticks=10,
        front_run_ticks=1, strong_front_run_ticks=2, block_min_size=2000,
    )


def _ctx(
    *,
    live: float,
    vah: float | None = VAH,
    val: float | None = VAL,
    onset: object = ONSET_FRESH,
    onset_key: bool = True,
    session_high: float | None = None,
    session_low: float | None = None,
    extra: dict | None = None,
) -> dict:
    vp: dict = {
        "instrument": "ESU6",
        "poc": POC,
        "value_area_high": vah,
        "value_area_low": val,
        "session_high": (
            session_high
            if session_high is not None
            else max(live, vah if vah is not None else live)
        ),
        "session_low": (
            session_low
            if session_low is not None
            else min(live, val if val is not None else live)
        ),
        "high_volume_nodes": [],
        "low_volume_nodes": [],
    }
    if onset_key:
        vp["excursion_started_at"] = onset
    ctx = {"delta": {"last_price": live}, "volume_profile": vp}
    if extra:
        ctx.update(extra)
    return ctx


def _fade(menu: C.ConstructionMenu) -> list:
    return [c for c in menu.candidates if c.scenario == "VALUE_EXCURSION_FADE"]


# ── anchor topology — SHIPPED behaviour, and it DIVERGES from Q1 ─────────────
#
# Spec §6 Q1 (CLOSED, RULED 2026-07-30) and §3.2's ``stop_reference`` row rule
# that ``anchor_price`` and ``stop_reference`` are the EXCURSION EXTREME (poke
# high for a SHORT), "so required_stop lands beyond the poke, not beyond the
# boundary". The shipped source anchors ``live_reference`` instead, because no
# excursion-extreme quantity exists anywhere on ctx: the VP tracker publishes
# only ``session_high``/``session_low`` (session-scoped, cleared at
# ``reset_session`` — ``volume_profile/tracker.py:143,160``), which is a
# different quantity, and manufacturing the right one needs a producer-side
# change in ``context_engine.py``. That is this sheet's stop-on-gap condition,
# so the divergence is RECORDED here rather than closed by assumption.
#
# The tests below therefore pin what the code DOES, and pin it against a fixture
# where the live price and the excursion extreme are deliberately DIFFERENT
# numbers — so that a Q1-faithful implementation would turn them red instead of
# passing unnoticed.


def test_deep_excursion_anchors_the_live_price_and_passes_entry_topology() -> None:
    """SHIPPED: the anchor is the live reference, and a deeper-than-slop poke clears H5.

    Retraced poke: the excursion reached 5308.0 and price is now back at 5302.0,
    still 8 ticks (0.25 each) beyond VAH — deeper than the 1-tick topology slop,
    which is the case the boundary anchor cannot serve. A SHORT proposed at the
    live price clears ``H5_ENTRY_TOPOLOGY`` because SHORT requires
    entry <= anchor + 1 tick.

    NOT a Q1 pin: Q1 rules the anchor to be 5308.0 here. See the block comment
    above — the assertion against 5308.0 is what keeps that divergence visible.
    """
    ctx = _ctx(live=POKE_ABOVE, session_high=EXCURSION_EXTREME_ABOVE)
    menu = C.build_construction_menu(ctx, NOW, _es())
    assert menu.status == "MENU_OK"
    cand = _fade(menu)[0]

    assert cand.anchor_price == 5302.0          # the live reference, by hand
    assert cand.anchor_price == ctx["delta"]["last_price"]
    assert cand.anchor_price != VAH             # not the boundary
    assert cand.anchor_price != EXCURSION_EXTREME_ABOVE  # and NOT Q1's extreme
    assert cand.stop_reference == cand.anchor_price
    assert (cand.anchor_price - VAH) / 0.25 == 8.0  # deeper than 1 tick of slop

    signal = {"signal_type": "SHORT", "entry_price": 5302.0,
              "stop_loss": 5302.25, "targets": []}
    a = C.assess_construction(signal, menu, 5302.0, _es(), require_declaration=False)
    assert a.recipe_status == "PASS"
    assert a.selected_anchor == 5302.0


def test_short_entry_above_its_anchor_fails_topology() -> None:
    """H5's generic topology rule: a SHORT entry more than one tick above its anchor.

    Two ticks above the anchor, so it fails whatever the anchor is. This is the
    control that H5 is live on this path at all; it constrains nothing about
    where the anchor comes from.
    """
    menu = C.build_construction_menu(_ctx(live=POKE_ABOVE), NOW, _es())
    cand = _fade(menu)[0]
    signal = {"signal_type": "SHORT", "entry_price": cand.anchor_price + 0.50,
              "stop_loss": 5303.0, "targets": []}
    a = C.assess_construction(signal, menu, cand.anchor_price + 0.50, _es(),
                              require_declaration=False)
    assert a.recipe_status == "H5_ENTRY_TOPOLOGY"


# ── freshness (Q2b) ──────────────────────────────────────────────────────────


def test_freshness_window_is_the_locked_660s_from_the_production_params() -> None:
    """Spec §3.2: -5s .. 660s. Resolved through the production params factory."""
    params = _es()
    assert params.event_freshness_s == 660.0
    assert params.future_skew_s == 5.0


def test_stale_onset_yields_no_candidate() -> None:
    # 700s old: 40s past the spec's 660s ceiling, worked out by hand.
    menu = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, onset=ONSET_STALE), NOW, _es()
    )
    assert menu.status == "MENU_OK"
    assert _fade(menu) == []


def test_fresh_onset_candidate_timestamp_is_the_ctx_onset_verbatim() -> None:
    """Q2b: the candidate is stamped with the excursion onset, never with ``now``."""
    ctx = _ctx(live=POKE_ABOVE, onset=ONSET_FRESH)
    menu = C.build_construction_menu(ctx, NOW, _es())
    cand = _fade(menu)[0]

    assert cand.timestamp == ONSET_FRESH
    assert cand.timestamp == ctx["volume_profile"]["excursion_started_at"]
    assert cand.timestamp != NOW.isoformat()
    assert cand.age_seconds == pytest.approx(600.123456)


# ── fail closed (Q6 / D1) ────────────────────────────────────────────────────


def _with_level_reaction(ctx: dict) -> dict:
    """Add an unrelated, healthy S1 candidate so 'rest of the menu' is checkable."""
    ctx["level_reaction"] = {
        "tracked": [],
        "last_confirmation": {
            "scenario": "S1_CONFIRMED", "price": 5301.5, "role": "support",
            "tier": "A", "timestamp": (NOW - timedelta(seconds=60)).isoformat(),
            "confidence": 0.80, "source_tags": None, "zone_width_ticks": 5,
            "last_scenario_evidence": {},
        },
    }
    return ctx


@pytest.mark.parametrize(
    "ctx",
    [
        pytest.param(_with_level_reaction(_ctx(live=POKE_ABOVE, vah=None)), id="vah_null"),
        pytest.param(_with_level_reaction(_ctx(live=POKE_BELOW, val=None)), id="val_null"),
        pytest.param(
            _with_level_reaction(_ctx(live=POKE_ABOVE, onset_key=False)), id="onset_absent"
        ),
        pytest.param(
            _with_level_reaction(_ctx(live=POKE_ABOVE, onset=None)), id="onset_null"
        ),
    ],
)
def test_fail_closed_inputs_drop_the_candidate_without_touching_the_menu(ctx) -> None:
    menu = C.build_construction_menu(ctx, NOW, _es())

    assert menu.status == "MENU_OK"           # no exception, no swallow
    assert _fade(menu) == []                  # fail closed
    # The rest of the menu is untouched: the S1 LONG is still offered.
    others = [c for c in menu.candidates if c.scenario == "S1_CONFIRMED"]
    assert len(others) == 1
    assert others[0].direction == "LONG"


# ── direction (§3.2) ─────────────────────────────────────────────────────────


def test_vah_excursion_is_short_with_empty_role() -> None:
    """§1: price > VAH proposes SHORT. Direction is set directly; role stays ''.

    ``_direction_from_role`` understands only support/resistance and returns
    None for '' — routing through it silently drops the candidate.
    """
    menu = C.build_construction_menu(_ctx(live=POKE_ABOVE), NOW, _es())
    cand = _fade(menu)[0]

    assert cand.direction == "SHORT"
    assert cand.role == ""
    assert cand.source_tags == ("vah",)
    assert cand.recipe_id == C.RECIPE_VP_EDGE
    assert cand.scenario == "VALUE_EXCURSION_FADE"
    assert cand.scenario != "VALUE_REJECT_CONFIRMED"
    assert cand.origin == "volume_profile"
    assert cand.tier is None
    assert cand.story_label == "VALUE_EDGE"
    assert cand.break_extreme_price is None
    assert cand.data_unavailable is False
    # §3.2: a scalar, never a constant. depth 2.0 / width 10.0, by hand.
    assert cand.confidence == pytest.approx(0.2)


def test_val_excursion_is_long_with_empty_role() -> None:
    menu = C.build_construction_menu(_ctx(live=POKE_BELOW), NOW, _es())
    cand = _fade(menu)[0]

    assert cand.direction == "LONG"
    assert cand.role == ""
    assert cand.source_tags == ("val",)
    assert cand.confidence == pytest.approx(0.2)


def test_inside_value_proposes_nothing() -> None:
    menu = C.build_construction_menu(_ctx(live=5295.0), NOW, _es())
    assert menu.status == "MENU_OK"
    assert _fade(menu) == []


# ── serialization (Q4) ───────────────────────────────────────────────────────


def test_assessment_json_carries_the_candidate_origin() -> None:
    menu = C.build_construction_menu(_ctx(live=POKE_ABOVE), NOW, _es())
    signal = {"signal_type": "SHORT", "entry_price": 5302.0,
              "stop_loss": 5302.25, "targets": []}
    payload = C.assess_construction(
        signal, menu, 5302.0, _es(), require_declaration=False
    ).to_json()

    assert payload["selected_origin"] == "volume_profile"
    # The origin is what separates this source from the R6 VALUE_REJECT revival,
    # which shares the recipe id (Q3).
    assert payload["selected_recipe_id"] == C.RECIPE_VP_EDGE
    assert payload["selected_scenario"] == "VALUE_EXCURSION_FADE"


def test_origin_key_is_additive_and_defaults_for_legacy_assessments() -> None:
    """A legacy assessment built without the new field still serialises.

    ``construction.py``'s own totality fallback constructs the dataclass with
    two keyword arguments and no origin; historical rows carry no such key, and
    the only stored-payload reader in the tree is ``.get()``-based.
    """
    legacy = C.ConstructionAssessment(
        menu_status="MENU_OK", recipe_status="H5_NO_RECIPE"
    )
    payload = legacy.to_json()
    assert payload["selected_origin"] is None

    # Additive: every key the pre-change shape carried is still there, and the
    # new key is the only difference.
    pre_change_keys = {
        "menu_status", "recipe_status", "selected_recipe_id", "selected_direction",
        "selected_anchor", "selected_scenario", "selected_story", "stop_status",
        "stop_boundary", "void_status", "stop_hunt_status", "target_status",
        "t1_status", "story_magnet_status", "story_magnet_price", "target_count",
        "risk_ticks", "low_stop_too_wide", "target_matches", "declaration",
        "declaration_present", "p3", "p4",
    }
    assert pre_change_keys <= set(payload)
    assert set(payload) - pre_change_keys == {"selected_origin"}


# ── totality (§3.2 landmine) ─────────────────────────────────────────────────


def test_zero_width_value_area_does_not_blank_the_menu() -> None:
    """A razor-thin post-reset value area must not reach the :1253-1257 swallow.

    VAH == VAL makes the depth/width confidence a division by zero; the swallow
    turns any raise into MENU_DATA_UNAVAILABLE — the exact empty-menu symptom
    this source exists to remove.
    """
    menu = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, vah=5300.0, val=5300.0), NOW, _es()
    )
    assert menu.status == "MENU_OK"
    assert menu.status != "MENU_DATA_UNAVAILABLE"
    cand = _fade(menu)[0]
    assert cand.confidence == 1.0


@pytest.mark.parametrize(
    "onset",
    [
        pytest.param(1754233200.0, id="float_stamp"),
        pytest.param(NOW, id="datetime_stamp"),
        pytest.param("not-a-timestamp", id="unparseable"),
        pytest.param({"at": ONSET_FRESH}, id="dict_stamp"),
    ],
)
def test_malformed_onset_stamps_never_blank_the_menu(onset) -> None:
    menu = C.build_construction_menu(_ctx(live=POKE_ABOVE, onset=onset), NOW, _es())
    assert menu.status == "MENU_OK"
    assert _fade(menu) == []


@pytest.mark.parametrize(
    "vp",
    [
        pytest.param({"value_area_high": "5300.0", "value_area_low": "5290.0",
                      "excursion_started_at": ONSET_FRESH}, id="string_boundaries"),
        pytest.param({"value_area_high": True, "value_area_low": False,
                      "excursion_started_at": ONSET_FRESH}, id="bool_boundaries"),
        pytest.param({"excursion_started_at": ONSET_FRESH}, id="no_boundaries"),
        pytest.param({}, id="empty_vp"),
    ],
)
def test_degenerate_volume_profile_never_blanks_the_menu(vp) -> None:
    ctx = {"delta": {"last_price": POKE_ABOVE}, "volume_profile": vp}
    menu = C.build_construction_menu(ctx, NOW, _es())
    assert menu.status == "MENU_OK"
    assert _fade(menu) == []

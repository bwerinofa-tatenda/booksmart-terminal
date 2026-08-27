"""Unit tests for the pure archetype-construction module (Plan 4, Commit 1).

Covers the §1.3 test matrix: all six recipes + qualifier boundaries, ambiguous /
UNKNOWN / stale exclusions, global+tracked collection and dedupe, anti-confirmation
selection, story precedence, S3 missing-extreme unavailability, the canonical
catalogue (A/B placement, options freshness/front-run, raw-rank fallback), void
geometry (pass/fail/skip), the stop-hunt truth table, the locked product table +
mismatch rejection, and P3/P4 boundary vectors.

Every construction input is a plain dict — the module is pure and total; nothing
here drives a live monitor.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.products.templates import TEMPLATES_DIR, load_template
from booksmart.signals import construction as C

NOW = datetime(2026, 7, 17, 12, 0, 0, tzinfo=timezone.utc)


def _ts(age: float = 60.0) -> str:
    return (NOW - timedelta(seconds=age)).isoformat()


def _gc() -> C.ConstructionParams:
    return C.construction_params_for_product(
        "GC", tick=0.10, level_grid_ticks=20, min_t1_ticks=30,
        front_run_ticks=2, strong_front_run_ticks=3, block_min_size=20,
    )


def _lc_ctx(scenario, price, role, tier, conf, *, evidence=None, tags=None,
            live=4000.0, age=60.0) -> dict:
    return {
        "delta": {"last_price": live},
        "level_reaction": {
            "tracked": [],
            "last_confirmation": {
                "scenario": scenario, "price": price, "role": role, "tier": tier,
                "timestamp": _ts(age), "confidence": conf,
                "source_tags": tags, "zone_width_ticks": 5,
                "last_scenario_evidence": evidence or {},
            },
        },
    }


def _abs_ctx(outcome, price, role, *, persistence=0.60, baseline_age=30.0,
             age=60.0, live=4000.0) -> dict:
    return {
        "delta": {"last_price": live},
        "absorption_at_levels": [{
            "level_outcome": outcome, "level_role": role, "level_price_zone": price,
            "level_persistence_pct": persistence, "baseline_age_seconds": baseline_age,
            "timestamp": _ts(age),
        }],
    }


def _menu(ctx) -> C.ConstructionMenu:
    return C.build_construction_menu(ctx, NOW, _gc())


def _ids(menu) -> list[str]:
    return sorted(c.recipe_id for c in menu.candidates)


# ── 1. all six recipe IDs, both directions ───────────────────────────────────


def test_all_six_recipes_both_directions() -> None:
    cases = [
        # scenario, role, tier, conf, evidence/tags, expected recipe, direction
        (_lc_ctx("S1_CONFIRMED", 3999.0, "support", "A", 0.80),
         C.RECIPE_S1, "LONG"),
        (_lc_ctx("S1_CONFIRMED", 4001.0, "resistance", "A", 0.80),
         C.RECIPE_S1, "SHORT"),
        (_lc_ctx("S3_CONFIRMED", 3999.0, "support", "A", 0.85,
                 evidence={"break_extreme_price": 3997.0}),
         C.RECIPE_S3, "LONG"),
        (_lc_ctx("S3_CONFIRMED", 4001.0, "resistance", "A", 0.85,
                 evidence={"break_extreme_price": 4003.0}),
         C.RECIPE_S3, "SHORT"),
        (_lc_ctx("VALUE_REJECT_CONFIRMED", 3999.0, "support", "C", 0.60, tags=["val"]),
         C.RECIPE_VP_EDGE, "LONG"),
        (_lc_ctx("VALUE_REJECT_CONFIRMED", 4001.0, "resistance", "C", 0.60, tags=["vah"]),
         C.RECIPE_VP_EDGE, "SHORT"),
        (_lc_ctx("S2_CONFIRMED", 4001.0, "resistance", "A", 0.75,
                 evidence={"path": "eaten"}),
         C.RECIPE_S2, "LONG"),
        (_lc_ctx("S2_CONFIRMED", 3999.0, "support", "A", 0.75,
                 evidence={"path": "pulled"}),
         C.RECIPE_S2, "SHORT"),
        (_abs_ctx("HELD", 3999.0, "support"),
         C.RECIPE_ABSORPTION_HELD, "LONG"),
        (_abs_ctx("HELD", 4001.0, "resistance"),
         C.RECIPE_ABSORPTION_HELD, "SHORT"),
        (_abs_ctx("BROKEN", 4001.0, "resistance"),
         C.RECIPE_ABSORPTION_BROKEN, "LONG"),
        (_abs_ctx("BROKEN", 3999.0, "support"),
         C.RECIPE_ABSORPTION_BROKEN, "SHORT"),
    ]
    for ctx, recipe, direction in cases:
        menu = _menu(ctx)
        assert menu.status == "MENU_OK"
        assert len(menu.candidates) == 1, (recipe, direction)
        cand = menu.candidates[0]
        assert cand.recipe_id == recipe
        assert cand.direction == direction


def test_s3_stop_reference_is_break_extreme_not_anchor() -> None:
    menu = _menu(_lc_ctx("S3_CONFIRMED", 3999.0, "support", "A", 0.85,
                         evidence={"break_extreme_price": 3997.0}))
    cand = menu.candidates[0]
    assert cand.break_extreme_price == 3997.0
    assert cand.stop_reference == 3997.0  # NOT the anchor 3999.0


def test_s3_entry_reference_is_the_anchor_not_the_break_extreme() -> None:
    """The companion the test above never had, and it was load-bearing.

    ``_finalize_candidate`` defaults ``entry_reference`` to the ANCHOR when a
    producer does not name one, and only the value-area fade names one. For an
    S3 that default is the only thing separating entry from stop, because the S3
    is the other place where ``stop_reference != anchor``.

    ``_menu_suggestions`` filters target magnets from ``entry_reference``, so
    defaulting to ``stop_reference`` instead would offer a LONG a target BELOW
    its own entry. Measured with the default mutated to ``stop_reference``:

        anchor 3999.0, break extreme 3997.0, a Tier-C magnet at 3998.0
        shipped   entry_ref 3999.0  suggestions (4010.0,)
        mutated   entry_ref 3997.0  suggestions (3998.0, 4010.0)

    That mutation survived the whole suite until this test existed; found by the
    2026-08-05 council on the value-area-fade sprint, which introduced the
    default when it split ``entry_reference`` off the anchor.
    """
    ctx = _lc_ctx("S3_CONFIRMED", 3999.0, "support", "A", 0.85,
                  evidence={"break_extreme_price": 3997.0})
    ctx["heatmap_targets_ranked"] = [
        {"tier": "C", "price_zone": 3998.0, "sources": ["behind the entry"]},
        {"tier": "C", "price_zone": 4010.0, "sources": ["beyond the entry"]},
    ]
    cand = _menu(ctx).candidates[0]

    assert cand.stop_reference == 3997.0      # as the test above
    assert cand.entry_reference == 3999.0     # ... and the entry is NOT that
    # By hand: 3998.0 is below a LONG entered at 3999.0, so it is not a target.
    assert 3998.0 not in cand.target_suggestions
    assert cand.target_suggestions == (4010.0,)



def test_qualifier_boundaries() -> None:
    assert _menu(_lc_ctx("S1_CONFIRMED", 3999.0, "support", "A", 0.79)).candidates == ()
    assert _menu(_lc_ctx("S1_CONFIRMED", 3999.0, "support", "A", 0.80)).candidates
    assert _menu(_lc_ctx("S1_CONFIRMED", 3999.0, "support", "B", 0.80)).candidates == ()
    assert _menu(_lc_ctx("S3_CONFIRMED", 3999.0, "support", "A", 0.84,
                         evidence={"break_extreme_price": 3997.0})).candidates == ()
    assert _menu(_lc_ctx("S3_CONFIRMED", 3999.0, "support", "A", 0.85,
                         evidence={"break_extreme_price": 3997.0})).candidates
    assert _menu(_lc_ctx("S2_CONFIRMED", 4001.0, "resistance", "A", 0.74,
                         evidence={"path": "eaten"})).candidates == ()
    assert _menu(_lc_ctx("VALUE_REJECT_CONFIRMED", 3999.0, "support", "C", 0.59,
                         tags=["val"])).candidates == ()
    assert _menu(_lc_ctx("VALUE_REJECT_CONFIRMED", 3999.0, "support", "C", 0.60,
                         tags=["poc"])).candidates == ()  # wrong tag


def test_stale_event_excluded() -> None:
    # Older than 660s, or more than 5s in the future -> not fresh.
    assert _menu(_lc_ctx("S1_CONFIRMED", 3999.0, "support", "A", 0.80, age=700.0)).candidates == ()
    assert _menu(_lc_ctx("S1_CONFIRMED", 3999.0, "support", "A", 0.80, age=-10.0)).candidates == ()
    assert _menu(_lc_ctx("S1_CONFIRMED", 3999.0, "support", "A", 0.80, age=0.0)).candidates


# ── 2. ambiguous S2, absorption UNKNOWN / stale / low-persistence excluded ────


def test_ambiguous_s2_excluded() -> None:
    assert _menu(_lc_ctx("S2_CONFIRMED", 4001.0, "resistance", "A", 0.50,
                         evidence={"path": "ambiguous"})).candidates == ()


def test_absorption_unknown_stale_lowpersistence_excluded() -> None:
    assert _menu(_abs_ctx("UNKNOWN", 3999.0, "support")).candidates == ()
    assert _menu(_abs_ctx("HELD", 3999.0, "support", baseline_age=91.0)).candidates == ()
    assert _menu(_abs_ctx("HELD", 3999.0, "support", persistence=0.49)).candidates == ()
    # boundary: exactly 0.50 persistence and 90s baseline qualifies.
    assert _menu(_abs_ctx("HELD", 3999.0, "support", persistence=0.50, baseline_age=90.0)).candidates


# ── 3. collection + dedupe; overwrite cannot hide a tracked S1 ────────────────


def test_global_and_tracked_dedupe() -> None:
    ts = _ts(60.0)
    ctx = {
        "delta": {"last_price": 4000.0},
        "level_reaction": {
            "last_confirmation": {
                "scenario": "S1_CONFIRMED", "price": 3999.0, "role": "support",
                "tier": "A", "timestamp": ts, "confidence": 0.8,
                "source_tags": None, "zone_width_ticks": 5, "last_scenario_evidence": {},
            },
            "tracked": [{
                "last_scenario": "S1_CONFIRMED", "price": 3999.0, "role": "support",
                "tier": "A", "confidence": 0.8, "last_scenario_ts": ts,
                "source_tags": None, "zone_width_ticks": 5, "last_scenario_evidence": {},
            }],
        },
    }
    menu = _menu(ctx)
    assert len(menu.candidates) == 1  # deduped on (scenario, anchor, timestamp)


def test_terminal_overwrite_cannot_hide_tracked_s1() -> None:
    # The global last_confirmation is a non-recipe S4, but a tracked level still
    # carries an S1 — the tracked S1 must be collected.
    ctx = {
        "delta": {"last_price": 4000.0},
        "level_reaction": {
            "last_confirmation": {
                "scenario": "S4_BALANCE", "price": 4050.0, "role": "support",
                "tier": "A", "timestamp": _ts(30.0), "confidence": 0.6,
                "source_tags": None, "zone_width_ticks": 5, "last_scenario_evidence": {},
            },
            "tracked": [{
                "last_scenario": "S1_CONFIRMED", "price": 3999.0, "role": "support",
                "tier": "A", "confidence": 0.8, "last_scenario_ts": _ts(60.0),
                "source_tags": None, "zone_width_ticks": 5, "last_scenario_evidence": {},
            }],
        },
    }
    menu = _menu(ctx)
    assert [c.recipe_id for c in menu.candidates] == [C.RECIPE_S1]


# ── 4. independent selection: nearer opposite is not skipped ─────────────────


def test_nearer_opposite_selected_not_convenient_same_side() -> None:
    ctx = {
        "delta": {"last_price": 4000.0},
        "level_reaction": {"last_confirmation": None, "tracked": [
            {"last_scenario": "S1_CONFIRMED", "price": 4000.5, "role": "resistance",
             "tier": "A", "confidence": 0.8, "last_scenario_ts": _ts(60.0),
             "source_tags": None, "zone_width_ticks": 5, "last_scenario_evidence": {}},
            {"last_scenario": "S1_CONFIRMED", "price": 3999.0, "role": "support",
             "tier": "A", "confidence": 0.8, "last_scenario_ts": _ts(60.0),
             "source_tags": None, "zone_width_ticks": 5, "last_scenario_evidence": {}},
        ]},
    }
    menu = _menu(ctx)
    # Both offered (one per direction).
    assert {c.direction for c in menu.offered} == {"LONG", "SHORT"}
    # Proposed LONG @4000: the NEAREST offered anchor (4000.5, a SHORT) is selected,
    # so H5 fails on direction rather than grabbing the convenient LONG @3999.
    signal = {"signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3998.5, "targets": []}
    a = C.assess_construction(signal, menu, 4000.0, _gc(), require_declaration=False)
    assert a.recipe_status == "H5_RECIPE_DIRECTION"
    assert a.selected_direction == "SHORT"


def test_same_side_nearest_passes_direction() -> None:
    # Positive control: when the nearest offered anchor IS the proposed side.
    ctx = {
        "delta": {"last_price": 4000.0},
        "level_reaction": {"last_confirmation": None, "tracked": [
            {"last_scenario": "S1_CONFIRMED", "price": 3999.5, "role": "support",
             "tier": "A", "confidence": 0.8, "last_scenario_ts": _ts(60.0),
             "source_tags": None, "zone_width_ticks": 5, "last_scenario_evidence": {}},
        ]},
    }
    menu = _menu(ctx)
    signal = {"signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3999.0, "targets": []}
    a = C.assess_construction(signal, menu, 4000.0, _gc(), require_declaration=False)
    assert a.recipe_status == "PASS"
    assert a.selected_recipe_id == C.RECIPE_S1


# ── 5. POC / VA-edge / generic story precedence ──────────────────────────────


def test_story_precedence() -> None:
    # own value tag -> VALUE_EDGE
    m = _menu(_lc_ctx("S1_CONFIRMED", 3999.0, "support", "A", 0.80, tags=["val"]))
    assert m.candidates[0].story_label == "VALUE_EDGE"
    # own POC tag (no value tag) -> POC
    m = _menu(_lc_ctx("S1_CONFIRMED", 3999.0, "support", "A", 0.80, tags=["poc"]))
    assert m.candidates[0].story_label == "POC"
    # no tags, no nearby ranked row -> DEFENDED_LEVEL
    m = _menu(_lc_ctx("S1_CONFIRMED", 3999.0, "support", "A", 0.80))
    assert m.candidates[0].story_label == "DEFENDED_LEVEL"
    # no tags, but a ranked row within one tick carries a value tag -> VALUE_EDGE
    ctx = _lc_ctx("S1_CONFIRMED", 3999.0, "support", "A", 0.80)
    ctx["heatmap_targets_ranked"] = [
        {"price_zone": 3999.05, "tier": "C", "sources": ["vah"], "above_price": False},
    ]
    assert _menu(ctx).candidates[0].story_label == "VALUE_EDGE"


# ── 6. S3 missing extreme -> unavailable, never anchor fallback ───────────────


@pytest.mark.parametrize("evidence", [{}, {"break_extreme_price": None},
                                      {"break_extreme_price": "n/a"}])
def test_s3_missing_extreme_is_retained_but_data_unavailable(evidence) -> None:
    # §1.4 retains ALL normalized candidates in telemetry; §1.5 says an S3 lacking
    # the observed extreme is reported (H5_RECIPE_DATA_UNAVAILABLE), not silently
    # dropped -- a dropped S3 is invisible AND makes the mandated code unproducible.
    menu = _menu(_lc_ctx("S3_CONFIRMED", 3999.0, "support", "A", 0.85, evidence=evidence))
    assert len(menu.candidates) == 1
    cand = menu.candidates[0]
    assert cand.recipe_id == C.RECIPE_S3
    assert cand.data_unavailable is True
    assert cand.break_extreme_price is None
    # Never an anchor fallback: no required stop is published for it at all.
    assert cand.required_stop is None
    # It is still offered, so the §1.4 selection can choose it.
    assert cand in menu.offered


def test_s3_missing_extreme_reports_data_unavailable_not_no_recipe() -> None:
    menu = _menu(_lc_ctx("S3_CONFIRMED", 3999.0, "support", "A", 0.85, evidence={}))
    signal = {"signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3998.7,
              "targets": [{"price": 4004.8, "tier": "A"}]}
    a = C.assess_construction(signal, menu, 4000.0, _gc(), require_declaration=False)
    assert a.recipe_status == "H5_RECIPE_DATA_UNAVAILABLE"
    assert a.selected_recipe_id == C.RECIPE_S3  # visible, not swallowed
    # "Do not fall back to the level and falsely claim the stop is beyond the trap":
    # the stop rows refuse to score off the anchor.
    assert a.stop_status == "SKIPPED"
    assert a.stop_boundary is None
    assert a.void_status == "SKIPPED"


def test_data_unavailable_s3_is_not_substituted_by_lower_priority_event() -> None:
    # §1.4: selection is (entry_distance, timestamp desc, priority) over the offered
    # set, and "no fallback to a more convenient same-side event is allowed". The
    # nearer data-unavailable S3 must NOT hand the slot to the farther valid S1.
    ctx = {
        "delta": {"last_price": 4000.0},
        "level_reaction": {"last_confirmation": None, "tracked": [
            {"last_scenario": "S3_CONFIRMED", "price": 3999.5, "role": "support",
             "tier": "A", "confidence": 0.85, "last_scenario_ts": _ts(60.0),
             "source_tags": None, "zone_width_ticks": 5, "last_scenario_evidence": {}},
            {"last_scenario": "S1_CONFIRMED", "price": 3999.0, "role": "support",
             "tier": "A", "confidence": 0.8, "last_scenario_ts": _ts(60.0),
             "source_tags": None, "zone_width_ticks": 5, "last_scenario_evidence": {}},
        ]},
    }
    menu = _menu(ctx)
    signal = {"signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3998.7, "targets": []}
    a = C.assess_construction(signal, menu, 4000.0, _gc(), require_declaration=False)
    assert a.recipe_status == "H5_RECIPE_DATA_UNAVAILABLE"
    assert a.selected_recipe_id == C.RECIPE_S3


def test_s3_with_extreme_is_unaffected() -> None:
    # Positive control: a complete S3 still constructs normally.
    menu = _menu(_lc_ctx("S3_CONFIRMED", 3999.0, "support", "A", 0.85,
                         evidence={"break_extreme_price": 3997.0}))
    cand = menu.candidates[0]
    assert cand.data_unavailable is False
    assert cand.stop_reference == 3997.0
    assert cand.required_stop == pytest.approx(3997.0 - 0.2)


# ── 7. canonical catalogue / dedupe / placement / options / raw-rank ─────────


def _catalogue(ctx):
    return C._build_catalogue(ctx, _gc())


def test_ab_canonical_price_is_placement() -> None:
    ctx = {"heatmap_targets_ranked": [
        {"price_zone": 4005.0, "placement_price": 4004.8, "above_price": True,
         "tier": "A", "confluence": True, "qualifies_t1": True, "sources": ["resting"]},
    ]}
    cat = _catalogue(ctx)
    assert len(cat) == 1
    m = cat[0]
    assert m.price == 4004.8  # placement, not the raw price_zone 4005
    assert m.raw_price == 4005.0
    assert m.tier == "A" and m.confluence is True


def test_ab_without_placement_cannot_masquerade() -> None:
    ctx = {"heatmap_targets_ranked": [
        {"price_zone": 4005.0, "placement_price": None, "above_price": True,
         "tier": "A", "sources": ["resting"]},
    ]}
    assert _catalogue(ctx) == ()


def test_catalogue_options_freshness_and_front_run() -> None:
    base = {
        "options": {"call_wall_strike": 4020.0, "put_wall_strike": 3980.0},
    }
    # coverage incomplete -> no wall magnets.
    stale = dict(base, _freshness_meta={"options": {"coverage_complete": False}})
    assert all(m.origin != "options" for m in _catalogue(stale))
    # coverage complete -> front-run walls (call = strike - 2t; put = strike + 2t).
    fresh = dict(base, _freshness_meta={"options": {"coverage_complete": True}})
    walls = {m.source: m for m in _catalogue(fresh) if m.origin == "options"}
    assert walls["call_wall"].price == pytest.approx(4020.0 - 0.2)
    assert walls["put_wall"].price == pytest.approx(3980.0 + 0.2)


def test_vp_structure_row_does_not_double_enter_the_catalogue() -> None:
    """D268 broke the coincidence the 1-tick dedupe used to rely on.

    ``compute_targets`` publishes every VP structure a second time as a tier-C
    ``level_type == "structure"`` row, at the price ROUNDED TO THE HEATMAP BIN
    (``clustering._structure_dict`` off ``_round_to_bin``). Until D268 the two
    grids were one grid, so that rounded price WAS the VP's own price and the
    pair collapsed inside ``_usable_magnets``. The profile is now 2x to 4x
    finer, so the rounding displaces the row by up to half a heatmap bin: 1.00
    on GC, 2.00 on ES, 7.50 on NQ, against a tolerance of one tick.

    What that costs is a GATE, not a cosmetic duplicate. ``H9_TARGET_UNSOURCED``
    gets two chances to source the same target off one piece of evidence, and
    ``H9_DUPLICATE_MAGNET`` cannot see it because that check is on object
    identity. Live through ``_recipe_stops``, which has no construction-mode
    gate.
    """
    ctx = {
        "heatmap_targets_ranked": [
            # The heatmap's restatement of the POC below, rounded onto the 20-tick
            # GC grid: structure only, no resting volume behind it.
            {"price_zone": 4006.0, "above_price": True, "tier": "C",
             "level_type": "structure", "sources": ["poc"],
             "avg_volume": 0, "max_volume": 0},
        ],
        "volume_profile": {"poc": 4005.3, "high_volume_nodes": [], "low_volume_nodes": []},
    }
    cat = _catalogue(ctx)
    assert [m.origin for m in cat] == ["vp"]
    assert cat[0].price == pytest.approx(4005.3)  # the profile's own price, not the bin's


def test_vp_structure_skip_spares_rows_that_are_not_the_profile_twice() -> None:
    """The six rows the skip must NOT take, each for its own reason.

    Historical hi/lo candidates reach the same structure tail through
    ``extra_candidates`` and carry tags the VP block never re-emits, so nothing
    else in the catalogue stands for them. A CONFLUENCE row is a real resting
    level that a VP tag landed on, so it carries book evidence the VP magnet
    does not. And a tier A or B row has a matched block and a placement price,
    which is different evidence again.

    The fourth arm is a confluence row whose tags are ALL VP tags, and it is
    here because ``level_type`` is the only thing that saves it. Today
    ``clustering`` cannot build one: a confluence row is always a resting level
    that got tagged (``clustering.py:541`` seeds ``sources`` as ``["resting"]``,
    and the rescued branch at ``:793-798`` starts from a qualified resting
    level), so ``resting`` is always in the list and the tag check alone would
    reject it. This arm pins the documented contract rather than the current
    coincidence, and the direction is why: if that ever stops holding, the tag
    check alone would delete a real book level from the catalogue silently,
    where the ``level_type`` guard merely keeps a row.

    The fifth arm is a MIXED structure row, and it is what makes the test
    ``all`` rather than ``any``. ``clustering.py:751-758`` appends the
    historical hi/lo candidates to the same ``candidates`` list as the VP tags
    and buckets them all through one ``_round_to_bin``, so a single bin holding
    ``{"poc", "hist_high"}`` is ordinary rather than contrived, and D268's
    coarser heatmap bin makes that collision more likely than it was. Block 2
    re-emits the ``poc`` half and nothing re-emits the ``hist_high`` half, so
    the row stays: a partial duplicate costs less than losing the level.

    The sixth arm names no evidence at all, and it is here for the vacuous
    truth: ``all([])`` is True, so a skip written without the emptiness guard
    would delete every tagless structure row rather than none of them. That is
    the deleting direction again, and it is the shape a later reader is most
    likely to simplify away as redundant.
    """
    ctx = {
        "heatmap_targets_ranked": [
            {"price_zone": 4006.0, "above_price": True, "tier": "C",
             "level_type": "structure", "sources": ["hist_high"]},
            {"price_zone": 4007.0, "above_price": True, "tier": "C",
             "level_type": "confluence", "sources": ["poc", "resting"]},
            {"price_zone": 4008.0, "placement_price": 4007.8, "above_price": True,
             "tier": "B", "level_type": "structure", "sources": ["poc"]},
            {"price_zone": 4009.0, "above_price": True, "tier": "C",
             "level_type": "confluence", "sources": ["vah"]},
            {"price_zone": 4010.0, "above_price": True, "tier": "C",
             "level_type": "structure", "sources": ["hist_high", "poc"]},
            {"price_zone": 4011.0, "above_price": True, "tier": "C",
             "level_type": "structure"},
        ],
        "volume_profile": {"poc": 4005.3, "high_volume_nodes": [], "low_volume_nodes": []},
    }
    prices = sorted(m.price for m in _catalogue(ctx))
    assert prices == pytest.approx(
        [4005.3, 4006.0, 4007.0, 4007.8, 4009.0, 4010.0, 4011.0]
    )


def test_usable_dedupe_prefers_higher_tier() -> None:
    ctx = {
        "heatmap_targets_ranked": [
            {"price_zone": 4005.0, "placement_price": 4005.0, "above_price": True,
             "tier": "A", "confluence": False, "qualifies_t1": True, "sources": ["resting"]},
        ],
        "volume_profile": {"poc": 4005.02, "high_volume_nodes": [], "low_volume_nodes": []},
    }
    cat = _catalogue(ctx)
    usable = C._usable_magnets(cat, entry=4000.0, direction="LONG", params=_gc())
    # A@4005.0 and C@4005.02 collapse within one tick -> the A survives.
    assert len(usable) == 1
    assert usable[0].tier == "A"


def test_target_not_front_run_and_unsourced() -> None:
    p = _gc()
    menu = C.ConstructionMenu(
        status="MENU_OK", live_reference=4000.0,
        catalogue=(
            C.CanonicalMagnet(price=4004.8, tier="A", source="ranked", confluence=False,
                              qualifies_t1=True, source_tags=("resting",),
                              raw_price=4005.0, placement_price=4004.8, origin="ranked"),
        ),
    )
    # Target at the RAW block price (4005) not the placement (4004.8) -> not front-run.
    status, _ = C._assess_targets(
        [{"price": 4005.0, "tier": None}], entry=4000.0, direction="LONG", menu=menu, params=p)
    assert status == "H9_TARGET_NOT_FRONT_RUN"
    # Target nowhere near a magnet -> unsourced.
    status, _ = C._assess_targets(
        [{"price": 4050.0, "tier": None}], entry=4000.0, direction="LONG", menu=menu, params=p)
    assert status == "H9_TARGET_UNSOURCED"
    # Target at placement -> sourced, front-run OK.
    status, matches = C._assess_targets(
        [{"price": 4004.8, "tier": "A"}], entry=4000.0, direction="LONG", menu=menu, params=p)
    assert status == "PASS"
    assert matches[0]["matched_tier"] == "A"


def test_duplicate_magnet_and_ranking_unavailable() -> None:
    p = _gc()
    menu = C.ConstructionMenu(
        status="MENU_OK", live_reference=4000.0,
        catalogue=(
            C.CanonicalMagnet(price=4010.0, tier="C", source="poc", confluence=False,
                              qualifies_t1=None, source_tags=None, raw_price=4010.0,
                              placement_price=None, origin="vp"),
        ),
    )
    # Two targets resolve to the single POC magnet.
    status, _ = C._assess_targets(
        [{"price": 4010.0, "tier": None}, {"price": 4010.02, "tier": None}],
        entry=4000.0, direction="LONG", menu=menu, params=p)
    assert status == "H9_DUPLICATE_MAGNET"
    # A/B-annotated target with no ranked placement metadata nearby.
    status, _ = C._assess_targets(
        [{"price": 4030.0, "tier": "A"}], entry=4000.0, direction="LONG", menu=menu, params=p)
    assert status == "H9_RANKING_UNAVAILABLE"


# ── 8. void geometry: pass / fail / skip ─────────────────────────────────────


def test_void_pass_fail_skip() -> None:
    p = _gc()
    peaks = (3990.0, 4010.0)
    lvns = (4000.0,)
    # LONG anchor 4001, stop clears below lower_peak - buffer (3990 - 0.2 = 3989.8).
    status, _ = C._assess_void(4001.0, 3989.5, "LONG", peaks, lvns, p)
    assert status == "PASS"
    # stop lands inside the void -> FAIL.
    status, _ = C._assess_void(4001.0, 3995.0, "LONG", peaks, lvns, p)
    assert status == "H7_STOP_INSIDE_VOID"
    status, _ = C._assess_void(4001.0, 3989.5, "LONG", peaks, (), p)
    assert status == "NO_VOID"
    # LVN on the segment but only one peak -> geometry unavailable -> SKIP.
    status, _ = C._assess_void(4001.0, 3995.0, "LONG", (4010.0,), lvns, p)
    assert status == "SKIPPED_NO_VOID_GEOMETRY"


def test_void_short_direction() -> None:
    p = _gc()
    peaks = (3990.0, 4010.0)
    lvns = (4000.0,)
    # SHORT anchor 3999, stop must be at/above upper_peak + buffer (4010 + 0.2).
    status, _ = C._assess_void(3999.0, 4010.5, "SHORT", peaks, lvns, p)
    assert status == "PASS"
    status, _ = C._assess_void(3999.0, 4005.0, "SHORT", peaks, lvns, p)
    assert status == "H7_STOP_INSIDE_VOID"


# ── 9. stop-hunt truth table ─────────────────────────────────────────────────


def _hunt_menu(keys, blocks):
    return C.ConstructionMenu(
        status="MENU_OK", live_reference=4000.0,
        stop_hunt_keys=tuple(keys), cob_blocks=tuple(blocks),
    )


def test_stop_hunt_truth_table() -> None:
    p = _gc()
    key = (3999.6, 0.60)          # stop-side, persistent, within 5t of entry 4000
    block = (3995.6, "BID", 50, 120.0, False)  # beyond stop 3996, within 5t, BID
    # Both conditions -> HUNT.
    assert C._assess_stop_hunt(4000.0, 3996.0, "LONG", _hunt_menu([key], [block]), p) \
        == "H8_STOP_HUNT_MAGNET"
    # Only the heatmap key (no block) -> PASS.
    assert C._assess_stop_hunt(4000.0, 3996.0, "LONG", _hunt_menu([key], []), p) == "PASS"
    # Only the block (no key) -> PASS.
    assert C._assess_stop_hunt(4000.0, 3996.0, "LONG", _hunt_menu([], [block]), p) == "PASS"
    # Block between entry and stop (not beyond the stop) -> defense -> PASS.
    defense = (3997.0, "BID", 50, 120.0, False)
    assert C._assess_stop_hunt(4000.0, 3996.0, "LONG", _hunt_menu([key], [defense]), p) == "PASS"
    # Unverified block -> ignored.
    unverified = (3995.6, "BID", 50, 120.0, True)
    assert C._assess_stop_hunt(4000.0, 3996.0, "LONG", _hunt_menu([key], [unverified]), p) == "PASS"
    # Wrong side (ASK for a LONG) -> ignored.
    wrong = (3995.6, "ASK", 50, 120.0, False)
    assert C._assess_stop_hunt(4000.0, 3996.0, "LONG", _hunt_menu([key], [wrong]), p) == "PASS"
    # Too small / too young -> ignored.
    small = (3995.6, "BID", 19, 120.0, False)
    assert C._assess_stop_hunt(4000.0, 3996.0, "LONG", _hunt_menu([key], [small]), p) == "PASS"
    young = (3995.6, "BID", 50, 30.0, False)
    assert C._assess_stop_hunt(4000.0, 3996.0, "LONG", _hunt_menu([key], [young]), p) == "PASS"


# ── 10. exact GC/ES/NQ table + mismatch rejection ────────────────────────────


def test_product_table_exact() -> None:
    gc = C.construction_params_for_product(
        "GC", tick=0.10, level_grid_ticks=20, min_t1_ticks=30,
        front_run_ticks=2, strong_front_run_ticks=3, block_min_size=20)
    assert (gc.tick, gc.entry_anchor_max_ticks, gc.min_t1_ticks, gc.block_min_size) == \
        (0.10, 20, 30, 20)
    es = C.construction_params_for_product(
        "ES", tick=0.25, level_grid_ticks=16, min_t1_ticks=10,
        front_run_ticks=1, strong_front_run_ticks=2, block_min_size=2000)
    assert (es.tick, es.entry_live_tolerance_ticks, es.block_min_size) == (0.25, 2, 2000)
    nq = C.construction_params_for_product(
        "NQ", tick=0.25, level_grid_ticks=60, min_t1_ticks=75,
        front_run_ticks=4, strong_front_run_ticks=6, block_min_size=50)
    assert (nq.tick, nq.min_t1_ticks, nq.block_min_size) == (0.25, 75, 50)


def test_product_table_mismatch_rejected() -> None:
    with pytest.raises(C.ConstructionConfigError):
        C.construction_params_for_product(
            "GC", tick=0.25, level_grid_ticks=20, min_t1_ticks=30,
            front_run_ticks=2, strong_front_run_ticks=3, block_min_size=20)
    with pytest.raises(C.ConstructionConfigError):
        C.construction_params_for_product(
            "ES", tick=0.25, level_grid_ticks=16, min_t1_ticks=10,
            front_run_ticks=1, strong_front_run_ticks=2, block_min_size=20)  # wrong block
    with pytest.raises(C.ConstructionConfigError):
        C.construction_params_for_product(
            "XX", tick=0.10, level_grid_ticks=20, min_t1_ticks=30,
            front_run_ticks=2, strong_front_run_ticks=3, block_min_size=20)


def test_es_block_min_size_agrees_with_its_template() -> None:
    # The guard above compares the running template against this table and raises on any
    # disagreement, so drift between the two is a startup crash on the next restart
    # rather than a red test. Nothing else pinned the four sites together (D455).
    locked = C.LOCKED_PRODUCT_PARAMS["ES"]["block_min_size"]
    assert locked == 300
    tmpl = load_template(TEMPLATES_DIR / "es-draft.yaml")
    assert tmpl.heatmap is not None and tmpl.cob is not None and tmpl.tier is not None
    sites = (tmpl.heatmap.block_min_size, tmpl.cob.block_min_size, tmpl.tier.block_min_size)
    assert sites == (locked, locked, locked)


# ── 11. P3 / P4 boundary vectors ─────────────────────────────────────────────


def _long_menu() -> C.ConstructionMenu:
    ctx = {
        "delta": {"last_price": 4000.0},
        "level_reaction": {"last_confirmation": None, "tracked": [
            {"last_scenario": "S1_CONFIRMED", "price": 3999.0, "role": "support",
             "tier": "A", "confidence": 0.8, "last_scenario_ts": _ts(60.0),
             "source_tags": None, "zone_width_ticks": 5, "last_scenario_evidence": {}},
        ]},
        "heatmap_targets_ranked": [
            {"price_zone": 4005.0, "placement_price": 4004.8, "above_price": True,
             "role": "resistance", "tier": "A", "confluence": False,
             "qualifies_t1": True, "sources": ["resting"]},
        ],
        "volume_profile": {"poc": 4010.0, "high_volume_nodes": [], "low_volume_nodes": []},
    }
    return _menu(ctx)


def test_happy_path_all_pass() -> None:
    menu = _long_menu()
    signal = {
        "signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3998.7,
        "targets": [{"price": 4004.8, "tier": "A"}, {"price": 4010.0, "tier": "C"}],
    }
    a = C.assess_construction(signal, menu, 4000.0, _gc(), require_declaration=False)
    assert a.recipe_status == "PASS"
    assert a.stop_status == "PASS"
    assert a.void_status == "NO_VOID"
    assert a.stop_hunt_status == "PASS"
    assert a.target_status == "PASS"
    assert a.t1_status == "PASS"
    assert a.story_magnet_status == "PASS"  # DEFENDED_LEVEL: no mandatory magnet
    assert a.p3 == 0.0
    assert a.p4 == 0.0


def test_p3_boundary_vectors() -> None:
    menu = _long_menu()
    p = _gc()
    base = {"signal_type": "LONG", "entry_price": 4000.0,
            "targets": [{"price": 4004.8, "tier": "A"}]}
    # boundary = 3999 - 0.2 = 3998.8; within 2t slack -> 0.0
    a = C.assess_construction(dict(base, stop_loss=3998.7), menu, 4000.0, p, require_declaration=False)
    assert a.stop_status == "PASS" and a.p3 == 0.0
    # farther than 2t slack -> -0.5
    a = C.assess_construction(dict(base, stop_loss=3998.3), menu, 4000.0, p, require_declaration=False)
    assert a.stop_status == "PASS" and a.p3 == -0.5
    # stop on the wrong side of the anchor boundary -> H6 fail -> P3 -1.0
    a = C.assess_construction(dict(base, stop_loss=3999.5), menu, 4000.0, p, require_declaration=False)
    assert a.stop_status == "H6_STOP_NOT_BEHIND_ANCHOR" and a.p3 == -1.0


def test_p3_not_assessable_when_no_recipe_selected() -> None:
    # §1.9 P3_NOT_ASSESSABLE ruling (2026-07-17): an H5 failure is fully recorded by
    # its own gate row; folding it into the stop-quality penalty double-counts one
    # cause. No recipe selected -> P3 is NOT_ASSESSABLE (None), NOT -1.0.
    menu = C.ConstructionMenu(status="MENU_OK", live_reference=4000.0)  # no offered candidates
    signal = {"signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3998.0, "targets": []}
    a = C.assess_construction(signal, menu, 4000.0, _gc(), require_declaration=False)
    assert a.recipe_status == "H5_NO_RECIPE"
    assert a.selected_recipe_id is None
    assert a.stop_status == "SKIPPED" and a.void_status == "SKIPPED"
    assert a.p3 is None
    assert a.to_json()["p3"] is None


def test_p3_not_assessable_for_data_unavailable_s3() -> None:
    # A data-unavailable S3 (no observed break_extreme) is selected and H5-gated as
    # H5_RECIPE_DATA_UNAVAILABLE; H6/H7 SKIP because the stop rows refuse to score off
    # the anchor. Stop quality is unmeasurable -> P3 is None (null in JSON), NOT the
    # -1.0 that would double-count the already-recorded H5 failure.
    menu = _menu(_lc_ctx("S3_CONFIRMED", 3999.0, "support", "A", 0.85, evidence={}))
    signal = {"signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3998.7,
              "targets": [{"price": 4004.8, "tier": "A"}]}
    a = C.assess_construction(signal, menu, 4000.0, _gc(), require_declaration=False)
    assert a.recipe_status == "H5_RECIPE_DATA_UNAVAILABLE"
    assert a.selected_recipe_id == C.RECIPE_S3
    assert a.stop_status == "SKIPPED" and a.void_status == "SKIPPED"
    assert a.p3 is None
    assert a.to_json()["p3"] is None
    assert '"p3": null' in json.dumps(a.to_json())


def test_p4_tier_and_omission_vectors() -> None:
    p = _gc()
    # T1 tier C base -0.50, no A/B magnets -> -0.50
    menu = C.ConstructionMenu(
        status="MENU_OK", live_reference=4000.0,
        catalogue=(
            C.CanonicalMagnet(price=4010.0, tier="C", source="poc", confluence=False,
                              qualifies_t1=None, source_tags=None, raw_price=4010.0,
                              placement_price=None, origin="vp"),
        ),
    )
    signal = {"signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3999.0,
              "targets": [{"price": 4010.0, "tier": "C"}]}
    a = C.assess_construction(signal, menu, 4000.0, p, require_declaration=False)
    assert a.p4 == pytest.approx(-0.50)

    # T1 tier A base 0, but an A magnet in path is omitted -> -0.50
    menu2 = C.ConstructionMenu(
        status="MENU_OK", live_reference=4000.0,
        catalogue=(
            C.CanonicalMagnet(price=4004.8, tier="A", source="ranked", confluence=False,
                              qualifies_t1=True, source_tags=None, raw_price=4005.0,
                              placement_price=4004.8, origin="ranked"),
            C.CanonicalMagnet(price=4008.0, tier="A", source="ranked", confluence=False,
                              qualifies_t1=True, source_tags=None, raw_price=4008.2,
                              placement_price=4008.0, origin="ranked"),
        ),
    )
    signal2 = {"signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3999.0,
               "targets": [{"price": 4004.8, "tier": "A"}, {"price": 4010.0, "tier": "C"}]}
    a = C.assess_construction(signal2, menu2, 4000.0, p, require_declaration=False)
    # base 0 (A) + omitted A @4008 in [entry, farthest 4010] -> -0.50
    assert a.p4 == pytest.approx(-0.50)


def test_p4_declared_tier_contradiction() -> None:
    p = _gc()
    menu = C.ConstructionMenu(
        status="MENU_OK", live_reference=4000.0,
        catalogue=(
            C.CanonicalMagnet(price=4004.8, tier="A", source="ranked", confluence=False,
                              qualifies_t1=True, source_tags=None, raw_price=4005.0,
                              placement_price=4004.8, origin="ranked"),
        ),
    )
    # Declared tier B contradicts the canonical A -> -0.25 on top of base 0.
    signal = {"signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3999.0,
              "targets": [{"price": 4004.8, "tier": "B"}]}
    a = C.assess_construction(signal, menu, 4000.0, p, require_declaration=False)
    assert a.p4 == pytest.approx(-0.25)


# ── declaration parsing (enforce H5) ─────────────────────────────────────────


def test_declaration_required_and_matched() -> None:
    menu = _long_menu()
    p = _gc()
    raw = "Construction Recipe: S1_DEFENDED_REVERSAL @ 3999.0\nEntry Zone: 4000"
    signal = {"signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3998.7,
              "targets": [{"price": 4004.8, "tier": "A"}], "raw_response": raw}
    a = C.assess_construction(signal, menu, 4000.0, p, require_declaration=True)
    assert a.declaration == {"recipe_id": "S1_DEFENDED_REVERSAL", "anchor": 3999.0}
    assert a.recipe_status == "PASS"

    # Missing declaration under enforce -> H5_DECLARATION_MISMATCH.
    signal_nodecl = dict(signal, raw_response="Entry Zone: 4000")
    a = C.assess_construction(signal_nodecl, menu, 4000.0, p, require_declaration=True)
    assert a.recipe_status == "H5_DECLARATION_MISMATCH"

    signal_wrong = dict(signal, raw_response="Construction Recipe: S3_TRAP_REVERSAL @ 3999.0")
    a = C.assess_construction(signal_wrong, menu, 4000.0, p, require_declaration=True)
    assert a.recipe_status == "H5_DECLARATION_MISMATCH"


def test_entry_not_live_and_topology() -> None:
    menu = _long_menu()
    p = _gc()
    base = {"signal_type": "LONG", "stop_loss": 3998.7, "targets": [{"price": 4004.8, "tier": "A"}]}
    # entry far from live (> 5t) -> H5_ENTRY_NOT_LIVE
    a = C.assess_construction(dict(base, entry_price=4000.0), menu, 4001.0, p, require_declaration=False)
    assert a.recipe_status == "H5_ENTRY_NOT_LIVE"
    # LONG entry below the anchor (wrong side) -> H5_ENTRY_TOPOLOGY
    a = C.assess_construction(dict(base, entry_price=3998.0), menu, 3998.0, p, require_declaration=False)
    assert a.recipe_status == "H5_ENTRY_TOPOLOGY"


# ── §1.10 full product table (every field, all three products) ───────────────


_EXPECTED_PRODUCT_TABLE = {
    "GC": {"tick": 0.10, "entry_anchor_max_ticks": 20, "entry_live_tolerance_ticks": 5,
               "low_risk_cap_ticks": 5, "stop_buffer_ticks": 2, "stop_slack_ticks": 2,
               "stop_hunt_entry_ticks": 5, "stop_hunt_beyond_ticks": 5, "min_t1_ticks": 30,
               "front_run_ticks": 2, "strong_front_run_ticks": 3, "block_min_size": 20},
    "ES": {"tick": 0.25, "entry_anchor_max_ticks": 16, "entry_live_tolerance_ticks": 2,
               "low_risk_cap_ticks": 2, "stop_buffer_ticks": 1, "stop_slack_ticks": 1,
               "stop_hunt_entry_ticks": 2, "stop_hunt_beyond_ticks": 2, "min_t1_ticks": 10,
               "front_run_ticks": 1, "strong_front_run_ticks": 2, "block_min_size": 2000},
    "NQ": {"tick": 0.25, "entry_anchor_max_ticks": 60, "entry_live_tolerance_ticks": 12,
               "low_risk_cap_ticks": 12, "stop_buffer_ticks": 4, "stop_slack_ticks": 4,
               "stop_hunt_entry_ticks": 12, "stop_hunt_beyond_ticks": 12, "min_t1_ticks": 75,
               "front_run_ticks": 4, "strong_front_run_ticks": 6, "block_min_size": 50},
}

# §1.10 "Common": one set of values shared by every product.
_EXPECTED_COMMON = {
    "event_freshness_s": 660.0, "future_skew_s": 5.0, "absorption_persistence_min": 0.50,
    "baseline_max_age_s": 90.0, "block_min_age_s": 60.0, "topology_slop_ticks": 1,
    "target_match_ticks": 1, "menu_max_per_direction": 3, "rendered_suggestions_max": 5,
}


@pytest.mark.parametrize("product", ["GC", "ES", "NQ"])
def test_locked_product_table_every_field(product) -> None:
    expected = _EXPECTED_PRODUCT_TABLE[product]
    # The module constant itself is the locked table.
    assert C.LOCKED_PRODUCT_PARAMS[product] == expected
    params = C.construction_params_for_product(
        product,
        tick=expected["tick"],
        level_grid_ticks=expected["entry_anchor_max_ticks"],
        min_t1_ticks=expected["min_t1_ticks"],
        front_run_ticks=expected["front_run_ticks"],
        strong_front_run_ticks=expected["strong_front_run_ticks"],
        block_min_size=expected["block_min_size"],
    )
    assert params.product == product
    for field, value in expected.items():
        assert getattr(params, field) == value, f"{product}.{field}"
    for field, value in _EXPECTED_COMMON.items():
        assert getattr(params, field) == value, f"{product}.{field} (common)"


def test_locked_product_table_has_exactly_three_products() -> None:
    assert sorted(C.LOCKED_PRODUCT_PARAMS) == ["ES", "GC", "NQ"]


# ── §1.4 freshness edges (660s inclusive, 5s future inclusive) ───────────────


def test_freshness_edges_are_inclusive() -> None:
    def fresh(age: float) -> bool:
        return bool(_menu(_lc_ctx("S1_CONFIRMED", 3999.0, "support", "A", 0.80,
                                  age=age)).candidates)

    assert fresh(660.0) is True       # 660s exactly -> still fresh
    assert fresh(660.1) is False      # just past the window
    assert fresh(-5.0) is True        # 5s into the future -> still valid
    assert fresh(-5.1) is False       # more than 5s ahead -> invalid


# ── §1.4 offered cap: 3 per direction, opposite direction never pruned ───────


def _tracked(scenario, price, role, *, conf=0.8, age=60.0, evidence=None):
    return {"last_scenario": scenario, "price": price, "role": role, "tier": "A",
            "confidence": conf, "last_scenario_ts": _ts(age), "source_tags": None,
            "zone_width_ticks": 5, "last_scenario_evidence": evidence or {}}


def test_offered_cap_three_per_direction_opposite_survives() -> None:
    # Four LONG events crowd the live reference; one SHORT sits far away. The cap is
    # applied PER DIRECTION, so same-direction volume must not prune the SHORT.
    ctx = {
        "delta": {"last_price": 4000.0},
        "level_reaction": {"last_confirmation": None, "tracked": [
            _tracked("S1_CONFIRMED", 3999.9, "support"),
            _tracked("S1_CONFIRMED", 3999.8, "support"),
            _tracked("S1_CONFIRMED", 3999.7, "support"),
            _tracked("S1_CONFIRMED", 3999.0, "support"),
            _tracked("S1_CONFIRMED", 4005.0, "resistance"),
        ]},
    }
    menu = _menu(ctx)
    assert len(menu.candidates) == 5  # telemetry retains ALL normalized candidates
    longs = sorted(c.anchor_price for c in menu.offered if c.direction == "LONG")
    shorts = [c.anchor_price for c in menu.offered if c.direction == "SHORT"]
    assert longs == [3999.7, 3999.8, 3999.9]  # three nearest to the live reference
    assert 3999.0 not in longs                # the fourth LONG is capped out
    assert shorts == [4005.0]                 # farthest of all, yet still offered


# ── §1.5 slot-five mandatory forcing in the prompt suggestions ───────────────


def _mag(price, source, *, tier="C", origin="vp"):
    return C.CanonicalMagnet(price=price, tier=tier, source=source, confluence=False,
                             qualifies_t1=None, source_tags=None, raw_price=price,
                             placement_price=None, origin=origin)


# Magnets must sit more than one tick apart or the canonical dedupe collapses them.
def _spread(n, start=3999.5, step=0.3):
    return tuple(_mag(round(start + step * i, 2), "ranked", origin="ranked")
                 for i in range(n))


def test_menu_suggestions_force_mandatory_into_slot_five() -> None:
    p = _gc()
    # Six nearer non-POC magnets would fill all five slots; the mandatory VP-edge POC
    # sits farther out and must displace slot five, then the list is re-sorted.
    catalogue = _spread(6) + (_mag(4005.0, "poc"),)
    out = C._menu_suggestions(C.RECIPE_VP_EDGE, "LONG", 3999.0, "VALUE_EDGE", catalogue, p)
    assert len(out) == 5                       # never more than five rendered
    assert 4005.0 in out                       # the mandatory POC is forced in
    assert 4000.7 not in out                   # the sixth-nearest is displaced
    assert list(out) == sorted(out)            # re-sorted nearest-first for a LONG


def test_menu_suggestions_without_mandatory_take_five_nearest() -> None:
    p = _gc()
    catalogue = _spread(7)
    out = C._menu_suggestions(C.RECIPE_S2, "LONG", 3999.0, "DEFENDED_LEVEL", catalogue, p)
    assert len(out) == 5
    assert list(out) == sorted(out)
    assert list(out) == [3999.5, 3999.8, 4000.1, 4000.4, 4000.7]


# ── §1.4 live-reference precedence chain ─────────────────────────────────────


def _nq() -> C.ConstructionParams:
    return C.construction_params_for_product(
        "NQ", tick=0.25, level_grid_ticks=60, min_t1_ticks=75,
        front_run_ticks=4, strong_front_run_ticks=6, block_min_size=50,
    )


def test_live_reference_prefers_delta_last_price() -> None:
    ctx = {"delta": {"last_price": 4000.0},
           "large_trades": {"last_seen_trade_price": 3990.0}}
    assert _menu(ctx).live_reference == 4000.0


@pytest.mark.parametrize("delta", [{}, {"last_price": 0.0}, {"last_price": -5.0},
                                   {"last_price": None}])
def test_live_reference_falls_back_to_large_trades(delta) -> None:
    # Only a POSITIVE delta price wins; otherwise the large-trades tape is next.
    ctx = {"delta": delta, "large_trades": {"last_seen_trade_price": 3990.0}}
    assert _menu(ctx).live_reference == 3990.0


def test_live_reference_reconstructs_heatmap_key_using_params_tick() -> None:
    # above_price -> price_zone - distance_ticks*tick, using params.tick (never the
    # GC-only helper fallback): the same rows resolve differently for GC vs NQ.
    ctx = {"heatmap_key_levels": [
        {"price_zone": 4005.0, "distance_ticks": 50, "above_price": True},
    ]}
    assert C.build_construction_menu(ctx, NOW, _gc()).live_reference == pytest.approx(4000.0)
    assert C.build_construction_menu(ctx, NOW, _nq()).live_reference == pytest.approx(3992.5)


def test_live_reference_heatmap_key_below_price_adds_distance() -> None:
    ctx = {"heatmap_key_levels": [
        {"price_zone": 3995.0, "distance_ticks": 50, "above_price": False},
    ]}
    assert C.build_construction_menu(ctx, NOW, _gc()).live_reference == pytest.approx(4000.0)


def test_live_reference_picks_nearest_heatmap_key() -> None:
    ctx = {"heatmap_key_levels": [
        {"price_zone": 4005.0, "distance_ticks": 50, "above_price": True},
        {"price_zone": 4001.0, "distance_ticks": 10, "above_price": True},
    ]}
    assert C.build_construction_menu(ctx, NOW, _gc()).live_reference == pytest.approx(4000.0)


def test_no_positive_reference_yields_menu_data_unavailable() -> None:
    # A perfectly good S1 exists, but with no live reference the menu offers nothing.
    ctx = {
        "level_reaction": {"last_confirmation": None,
                           "tracked": [_tracked("S1_CONFIRMED", 3999.0, "support")]},
    }
    menu = _menu(ctx)
    assert menu.status == "MENU_DATA_UNAVAILABLE"
    assert menu.live_reference is None
    assert menu.offered == ()
    assert menu.candidates == ()
    a = C.assess_construction(
        {"signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3999.0, "targets": []},
        menu, 4000.0, _gc(), require_declaration=False)
    assert a.recipe_status == "H5_RECIPE_DATA_UNAVAILABLE"


# ── §1.8 H11 story-magnet omission ───────────────────────────────────────────


def _value_edge_ctx() -> dict:
    # S1 tagged `val` -> VALUE_EDGE story -> the directional POC is mandatory.
    return {
        "delta": {"last_price": 4000.0},
        "level_reaction": {"last_confirmation": None, "tracked": [
            dict(_tracked("S1_CONFIRMED", 3999.0, "support"), source_tags=["val"]),
        ]},
        "heatmap_targets_ranked": [
            {"price_zone": 4005.0, "placement_price": 4004.8, "above_price": True,
             "tier": "A", "confluence": False, "qualifies_t1": True, "sources": ["resting"]},
        ],
        "volume_profile": {"poc": 4010.0, "session_high": 4015.0,
                           "high_volume_nodes": [], "low_volume_nodes": []},
    }


def test_h11_story_magnet_omitted_when_in_path_poc_missing() -> None:
    menu = _menu(_value_edge_ctx())
    assert menu.candidates[0].story_label == "VALUE_EDGE"
    # Ladder runs past the POC (to 4015) but never cites it -> omitted.
    signal = {"signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3998.7,
              "targets": [{"price": 4004.8, "tier": "A"}, {"price": 4015.0, "tier": "C"}]}
    a = C.assess_construction(signal, menu, 4000.0, _gc(), require_declaration=False)
    assert a.story_magnet_status == "H11_STORY_MAGNET_OMITTED"
    assert a.story_magnet_price == 4010.0


def test_h11_passes_when_story_magnet_cited() -> None:
    menu = _menu(_value_edge_ctx())
    signal = {"signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3998.7,
              "targets": [{"price": 4004.8, "tier": "A"}, {"price": 4010.0, "tier": "C"},
                          {"price": 4015.0, "tier": "C"}]}
    a = C.assess_construction(signal, menu, 4000.0, _gc(), require_declaration=False)
    assert a.story_magnet_status == "PASS"


def test_h11_skips_story_magnet_beyond_farthest_target() -> None:
    # §1.5 bounds the mandate by the farthest proposed target.
    menu = _menu(_value_edge_ctx())
    signal = {"signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3998.7,
              "targets": [{"price": 4004.8, "tier": "A"}]}
    a = C.assess_construction(signal, menu, 4000.0, _gc(), require_declaration=False)
    assert a.story_magnet_status == "PASS"  # POC @4010 is past the ladder -> not mandatory


# ── §1.9 P3 through-void extension + floor ───────────────────────────────────


def _void_menu() -> C.ConstructionMenu:
    # S1 @3999 (LONG); peaks {3995 (HVN), 4000.5 (POC)} bound the LVN @3996.
    return _menu({
        "delta": {"last_price": 4000.0},
        "level_reaction": {"last_confirmation": None,
                           "tracked": [_tracked("S1_CONFIRMED", 3999.0, "support")]},
        "volume_profile": {"poc": 4000.5, "high_volume_nodes": [{"price": 3995.0}],
                           "low_volume_nodes": [{"price": 3996.0}]},
    })


def test_p3_required_extends_through_intersected_void() -> None:
    p = _gc()
    menu = _void_menu()
    base = {"signal_type": "LONG", "entry_price": 4000.0, "targets": []}
    # The basic boundary is 3999 - 2t = 3998.8, but the segment crosses the void, so
    # `required` extends out to lower_peak - buffer = 3994.8. A stop AT the extended
    # requirement scores 0.0 — under the un-extended boundary it would be -0.5.
    a = C.assess_construction(dict(base, stop_loss=3994.8), menu, 4000.0, p,
                              require_declaration=False)
    assert a.stop_status == "PASS"
    assert a.void_status == "PASS"
    assert a.p3 == 0.0
    # Farther out than the extended requirement by more than the 2t slack -> -0.5.
    a = C.assess_construction(dict(base, stop_loss=3994.5), menu, 4000.0, p,
                              require_declaration=False)
    assert a.stop_status == "PASS"
    assert a.void_status == "PASS"
    assert a.p3 == -0.5


def test_p3_floor_is_minus_one_for_invalid_stop_rows() -> None:
    p = _gc()
    menu = _void_menu()
    base = {"signal_type": "LONG", "entry_price": 4000.0, "targets": []}
    # H7 alone -> -1.0
    a = C.assess_construction(dict(base, stop_loss=3998.0), menu, 4000.0, p,
                              require_declaration=False)
    assert a.void_status == "H7_STOP_INSIDE_VOID"
    assert a.p3 == -1.0
    # H6 and H7 together -> still exactly -1.0 (never below the floor).
    a = C.assess_construction(dict(base, stop_loss=3999.5), menu, 4000.0, p,
                              require_declaration=False)
    assert a.stop_status == "H6_STOP_NOT_BEHIND_ANCHOR"
    assert a.p3 == -1.0


# ── §1.9 P4 B-omission and floor ─────────────────────────────────────────────


def test_p4_b_omitted_with_no_a_omitted() -> None:
    p = _gc()
    menu = C.ConstructionMenu(
        status="MENU_OK", live_reference=4000.0,
        catalogue=(
            C.CanonicalMagnet(price=4004.8, tier="A", source="ranked", confluence=False,
                              qualifies_t1=True, source_tags=None, raw_price=4005.0,
                              placement_price=4004.8, origin="ranked"),
            C.CanonicalMagnet(price=4008.0, tier="B", source="ranked", confluence=False,
                              qualifies_t1=True, source_tags=None, raw_price=4008.0,
                              placement_price=4008.0, origin="ranked"),
            _mag(4010.0, "poc"),
        ),
    )
    # T1 is the A (base 0); the A is cited so no A is omitted; the in-path B @4008 is
    # omitted -> exactly -0.25 (the `elif` arm, not -0.50).
    signal = {"signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3999.0,
              "targets": [{"price": 4004.8, "tier": "A"}, {"price": 4010.0, "tier": "C"}]}
    a = C.assess_construction(signal, menu, 4000.0, p, require_declaration=False)
    assert a.p4 == pytest.approx(-0.25)


def test_p4_floor_is_minus_one() -> None:
    p = _gc()
    menu = C.ConstructionMenu(
        status="MENU_OK", live_reference=4000.0,
        catalogue=(
            C.CanonicalMagnet(price=4004.8, tier="A", source="ranked", confluence=False,
                              qualifies_t1=True, source_tags=None, raw_price=4005.0,
                              placement_price=4004.8, origin="ranked"),
            _mag(4010.0, "poc"),
        ),
    )
    # T1 C (-0.50) + omitted in-path A (-0.50) + declared-tier contradiction (-0.25)
    # = -1.25, floored to -1.0.
    signal = {"signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3999.0,
              "targets": [{"price": 4010.0, "tier": "A"}]}
    a = C.assess_construction(signal, menu, 4000.0, p, require_declaration=False)
    assert a.p4 == -1.0


# ── regression: F1 void interval intersection ────────────────────────────────


def test_void_interval_intersects_segment_even_when_lvn_point_outside() -> None:
    # §1.7 evaluates "every known interval intersected by the segment from anchor to
    # proposed stop". The LVN point @3996 lies BELOW the 3998->4000 segment, but the
    # interval it bounds (3995, 4000.5) straddles that segment, so the stop must
    # clear it. Filtering on the LVN point instead returned a false NO_VOID.
    p = _gc()
    status, intervals = C._assess_void(4000.0, 3998.0, "LONG", (3995.0, 4000.5), (3996.0,), p)
    assert status == "H7_STOP_INSIDE_VOID"
    assert intervals == [(3995.0, 4000.5)]


def test_void_interval_intersection_p3_is_minus_one() -> None:
    # The same vector through the full assessment: -1.0, not the -0.5 the false
    # NO_VOID produced.
    menu = _void_menu()
    signal = {"signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3998.0,
              "targets": []}
    a = C.assess_construction(signal, menu, 4000.0, _gc(), require_declaration=False)
    assert a.stop_status == "PASS"          # stop IS behind the anchor boundary...
    assert a.void_status == "H7_STOP_INSIDE_VOID"  # ...but parks inside the void
    assert a.p3 == -1.0


def test_void_not_reached_by_segment_does_not_fire() -> None:
    # Guard against over-firing: a void wholly below the stop is never crossed by the
    # anchor->stop segment, so it is not an intersected interval.
    p = _gc()
    status, intervals = C._assess_void(4000.0, 3998.0, "LONG", (3980.0, 3990.0), (3985.0,), p)
    assert status == "NO_VOID"
    assert intervals == []


def test_void_mixed_geometry_boundable_cleared_passes() -> None:
    # RECORDED TENSION (review finding 8, behavior deliberately unchanged): a cleared
    # known interval coexisting with an unboundable on-segment LVN returns PASS.
    p = _gc()
    # Peaks bound 3996 only; the LVN @3999.5 has no upper peak -> unboundable.
    status, _ = C._assess_void(4000.0, 3994.5, "LONG", (3995.0, 3997.0),
                               (3996.0, 3999.5), p)
    assert status == "PASS"


# ── regression: F2 duplicate magnet identity ─────────────────────────────────


def test_duplicate_magnet_detected_by_identity_not_target_price() -> None:
    # §1.8 H9: "two targets resolve to one magnet". Both targets sit within the 1-tick
    # match band of the single POC @4010 while being 1.6 ticks apart from EACH OTHER,
    # so a target-price proximity test misses the duplicate entirely.
    p = _gc()
    menu = C.ConstructionMenu(
        status="MENU_OK", live_reference=4000.0, catalogue=(_mag(4010.0, "poc"),),
    )
    targets = [{"price": 4009.92, "tier": None}, {"price": 4010.08, "tier": None}]
    assert abs(4010.08 - 4009.92) > p.target_match_ticks * p.tick  # not price-adjacent
    status, matches = C._assess_targets(targets, entry=4000.0, direction="LONG",
                                        menu=menu, params=p)
    assert status == "H9_DUPLICATE_MAGNET"
    assert [m["matched_source"] for m in matches] == ["poc", "poc"]


def test_distinct_magnets_are_not_duplicates() -> None:
    # Control: two targets resolving to two different magnets must still PASS.
    p = _gc()
    menu = C.ConstructionMenu(
        status="MENU_OK", live_reference=4000.0,
        catalogue=(_mag(4010.0, "poc"), _mag(4015.0, "session_high")),
    )
    status, _ = C._assess_targets(
        [{"price": 4010.0, "tier": None}, {"price": 4015.0, "tier": None}],
        entry=4000.0, direction="LONG", menu=menu, params=p)
    assert status == "PASS"


# ── regression: F4 POC mandate is not masked by a nearer failing POC ─────────


def test_vp_edge_poc_mandate_not_masked_by_nearer_failing_poc() -> None:
    # §1.5: "POC is mandatory when it lies in direction, meets T1 floor, and is not
    # beyond the farthest proposed target." A developing POC 5t away fails the 30t
    # floor; testing only the NEAREST POC dropped the mandate and hid the session POC
    # 35t away, which satisfies all three conditions.
    p = _gc()
    usable = [_mag(4000.5, "developing_poc"), _mag(4003.5, "poc")]
    m = C._mandatory_story_magnet(C.RECIPE_VP_EDGE, "LONG", 4000.0, "VALUE_EDGE",
                                  usable, p, farthest_signed=None)
    assert m is not None and m.price == 4003.5


def test_vp_edge_poc_mandate_picks_nearest_satisfying_poc() -> None:
    p = _gc()
    usable = [_mag(4000.5, "developing_poc"), _mag(4003.5, "poc"),
              _mag(4008.0, "prior_poc")]
    m = C._mandatory_story_magnet(C.RECIPE_VP_EDGE, "LONG", 4000.0, "VALUE_EDGE",
                                  usable, p, farthest_signed=None)
    assert m.price == 4003.5  # nearest of the two that SATISFY, not the nearest POC


def test_vp_edge_poc_mandate_absent_when_no_poc_satisfies() -> None:
    p = _gc()
    usable = [_mag(4000.5, "developing_poc"), _mag(4001.0, "poc")]  # 5t and 10t: both < 30t
    assert C._mandatory_story_magnet(C.RECIPE_VP_EDGE, "LONG", 4000.0, "VALUE_EDGE",
                                     usable, p, farthest_signed=None) is None


def test_vp_edge_poc_mandate_respects_farthest_target_bound() -> None:
    p = _gc()
    usable = [_mag(4000.5, "developing_poc"), _mag(4003.5, "poc")]
    # Ladder stops at 2.0 -> the qualifying POC @4003.5 is beyond it -> not mandatory.
    assert C._mandatory_story_magnet(C.RECIPE_VP_EDGE, "LONG", 4000.0, "VALUE_EDGE",
                                     usable, p, farthest_signed=2.0) is None


# ── regression: F6 declaration is anchored to its own line ───────────────────


def test_declaration_parses_on_its_own_line() -> None:
    assert C.parse_construction_declaration(
        "Construction Recipe: S1_DEFENDED_REVERSAL @ 3999.0\nEntry Zone: 4000"
    ) == {"recipe_id": "S1_DEFENDED_REVERSAL", "anchor": 3999.0}
    # Indented is still its own line.
    assert C.parse_construction_declaration(
        "Trigger: bounce\n   Construction Recipe: S1_DEFENDED_REVERSAL @ 3999.0\n"
    ) == {"recipe_id": "S1_DEFENDED_REVERSAL", "anchor": 3999.0}


def test_menu_echo_does_not_parse_as_declaration() -> None:
    # §1.12: the declaration regex is anchored to its line. An echo of the enforce
    # menu block must never be mistaken for the model's choice.
    raw = (
        '<construction_recipes mode="enforce">\n'
        '  S1_DEFENDED_REVERSAL dir:LONG story:POC anchor:3999.0\n'
        '  event:S1_CONFIRMED age:60s conf:0.8\n'
        '  stop:<=3998.8 targets:4004.8,4010.0\n'
        '</construction_recipes>\n'
        'NO SIGNAL: GATE_3\n'
    )
    assert C.parse_construction_declaration(raw) is None


@pytest.mark.parametrize("raw", [
    "I would pick Construction Recipe: S1_DEFENDED_REVERSAL @ 3999.0 if forced.",
    'Instruction was "Construction Recipe: S1_DEFENDED_REVERSAL @ 3999.0" but I decline.',
    "> Construction Recipe: S1_DEFENDED_REVERSAL @ 3999.0",
])
def test_mid_line_and_quoted_mentions_do_not_parse(raw) -> None:
    assert C.parse_construction_declaration(raw) is None


def test_enforce_rejects_prose_only_declaration() -> None:
    # End to end: a prose mention is not a declaration, so enforce H5 still fails.
    menu = _long_menu()
    signal = {"signal_type": "LONG", "entry_price": 4000.0, "stop_loss": 3998.7,
              "targets": [{"price": 4004.8, "tier": "A"}],
              "raw_response": "My pick is Construction Recipe: S1_DEFENDED_REVERSAL @ 3999.0."}
    a = C.assess_construction(signal, menu, 4000.0, _gc(), require_declaration=True)
    assert a.declaration is None
    assert a.declaration_present is False
    assert a.recipe_status == "H5_DECLARATION_MISMATCH"


def test_totality_on_malformed_inputs() -> None:
    p = _gc()
    # None / junk never raises.
    assert C.build_construction_menu(None, NOW, p).status == "MENU_DATA_UNAVAILABLE"
    assert C.build_construction_menu({"level_reaction": 5, "cob_blocks": "x"}, NOW, p).status \
        in ("MENU_OK", "MENU_DATA_UNAVAILABLE")
    menu = C.ConstructionMenu(status="MENU_DATA_UNAVAILABLE", live_reference=None)
    a = C.assess_construction({}, menu, None, p, require_declaration=False)
    assert a.recipe_status == "H5_RECIPE_DATA_UNAVAILABLE"
    assert a.to_json()["menu_status"] == "MENU_DATA_UNAVAILABLE"

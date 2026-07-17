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

from datetime import datetime, timedelta, timezone

import pytest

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


# ── qualifier boundaries ─────────────────────────────────────────────────────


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


def test_s3_missing_extreme_not_a_recipe() -> None:
    # No break_extreme_price -> S3 does not qualify (and never uses the anchor).
    menu = _menu(_lc_ctx("S3_CONFIRMED", 3999.0, "support", "A", 0.85, evidence={}))
    assert menu.candidates == ()
    # Non-numeric extreme also excluded.
    menu = _menu(_lc_ctx("S3_CONFIRMED", 3999.0, "support", "A", 0.85,
                         evidence={"break_extreme_price": None}))
    assert menu.candidates == ()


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
    # No LVNs -> NO_VOID.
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

    # Wrong id -> mismatch.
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

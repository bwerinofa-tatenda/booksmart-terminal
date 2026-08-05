"""Measure the value-area fade's effect on ``offered`` and on H5 selection.

Not a test and not imported by the product. Kept in the repo because the numbers it
produces are an input to the 2026-08-05 council ruling, and a measurement nobody can
re-run is not evidence. Run it from the repo root:

    python tasks/fuzz_eviction.py

Two arms over ONE corpus:

  prefix  the module with the retrace-floor guard removed, loaded from a patched copy
  fixed   the module as committed

Within each arm every context is built twice, once with the fade source live and once
with the three excursion keys stripped, so the difference between those two menus IS the
fade's own effect. That is the "additive" claim the build sheet made, measured.

The absolute rates are corpus artifacts: the generator draws retrace from a discrete set
weighted toward the small values the guard removes. The ratios between the two arms are
the trustworthy part, since both see the identical corpus.
"""
from __future__ import annotations

import importlib.util
import random
import sys
import tempfile
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))

SOURCE = REPO / "src" / "booksmart" / "signals" / "construction.py"
GUARD = "    if retrace < params.entry_live_tolerance_ticks * params.tick - 1e-9:\n        return\n"

NOW = datetime(2026, 8, 3, 15, 0, 0, tzinfo=timezone.utc)
VAH, VAL, POC = 5300.0, 5290.0, 5295.0
TICK = 0.25
N = 12_000


def _load(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _prefix_copy() -> str:
    text = SOURCE.read_text(encoding="utf-8").replace("\r\n", "\n")
    assert GUARD in text, "guard block not found; this harness is out of date"
    out = Path(tempfile.gettempdir()) / "construction_prefix_arm.py"
    out.write_text(text.replace(GUARD, ""), encoding="utf-8", newline="\n")
    return str(out)


def _ts(age_s: float) -> str:
    return (NOW - timedelta(seconds=age_s)).isoformat()


def _make_ctx(rng: random.Random) -> tuple[dict, dict]:
    """Return (ctx_with_fade, signal). The no-fade twin is derived by key stripping."""
    # Live price: 60% outside the value area, so a fade is possible more often than not.
    if rng.random() < 0.6:
        side = rng.choice(("above", "below"))
        offset = rng.randint(1, 40) * TICK
        live = (VAH + offset) if side == "above" else (VAL - offset)
    else:
        live = round(rng.uniform(VAL, VAH) / TICK) * TICK
        side = None

    # Retrace off the extreme, deliberately oversampling the zone the guard removes.
    retrace_ticks = rng.choice([0, 0, 1, 1, 2, 3, 4, 6, 8, 12, 16, 20, 24, 30])
    if side == "above":
        extreme = live + retrace_ticks * TICK
    elif side == "below":
        extreme = live - retrace_ticks * TICK
    else:
        extreme = live

    vp = {
        "instrument": "ESU6",
        "poc": POC,
        "value_area_high": VAH,
        "value_area_low": VAL,
        "session_high": max(live, extreme, VAH),
        "session_low": min(live, extreme, VAL),
        "high_volume_nodes": [],
        "low_volume_nodes": [],
        "excursion_started_at": _ts(rng.uniform(0.0, 700.0)),
        "excursion_extreme": extreme,
        "excursion_side": side,
        # A settled six-hour profile. Held CONSTANT across the corpus on purpose:
        # this harness measures the retrace floor, and the maturity gates
        # (2026-08-05) are held open so they cannot confound it. Without these
        # keys the gate fails closed and BOTH arms measure zero, which is what
        # the harness did between 14ecd44 and this edit.
        "coverage_start": _ts(6 * 3600.0),
        "coverage_end": _ts(1.0),
    }

    tracked = []
    for _ in range(rng.randint(0, 3)):
        tracked.append({
            "last_scenario": rng.choice(
                ["S1_CONFIRMED", "S2_CONFIRMED", "S3_CONFIRMED", "VALUE_REJECT_CONFIRMED"]
            ),
            "price": round((live + rng.randint(-30, 30) * TICK) / TICK) * TICK,
            "last_scenario_ts": _ts(rng.uniform(0.0, 700.0)),
            "confidence": round(rng.uniform(0.55, 0.99), 2),
            "role": rng.choice(["support", "resistance"]),
            "tier": rng.choice(["A", "A", "A", "B"]),
            "source_tags": rng.choice([["vah"], ["val"], ["poc"], []]),
            "last_scenario_evidence": {
                "path": rng.choice(["eaten", "pulled", "other"]),
                "break_extreme_price": round((live + rng.randint(-8, 8) * TICK) / TICK) * TICK,
            },
        })
    level_reaction = {"tracked": tracked}
    if rng.random() < 0.5:
        level_reaction["last_confirmation"] = {
            "scenario": rng.choice(["S1_CONFIRMED", "S3_CONFIRMED", "VALUE_REJECT_CONFIRMED"]),
            "price": round((live + rng.randint(-20, 20) * TICK) / TICK) * TICK,
            "timestamp": _ts(rng.uniform(0.0, 700.0)),
            "confidence": round(rng.uniform(0.55, 0.99), 2),
            "role": rng.choice(["support", "resistance"]),
            "tier": rng.choice(["A", "A", "B"]),
            "source_tags": rng.choice([["vah"], ["val"], []]),
            "last_scenario_evidence": {
                "path": rng.choice(["eaten", "pulled"]),
                "break_extreme_price": round((live + rng.randint(-8, 8) * TICK) / TICK) * TICK,
            },
        }

    absorption = []
    for _ in range(rng.randint(0, 3)):
        absorption.append({
            "level_outcome": rng.choice(["HELD", "BROKEN"]),
            "level_role": rng.choice(["support", "resistance"]),
            "level_price_zone": round((live + rng.randint(-30, 30) * TICK) / TICK) * TICK,
            "level_persistence_pct": round(rng.uniform(0.30, 1.0), 2),
            "baseline_age_seconds": round(rng.uniform(0.0, 120.0), 1),
            "timestamp": _ts(rng.uniform(0.0, 700.0)),
        })

    targets = []
    for _ in range(rng.randint(3, 6)):
        zone = round((live + rng.randint(-40, 40) * TICK) / TICK) * TICK
        tier = rng.choice(["A", "A", "B", "C"])
        targets.append({
            "tier": tier,
            "price_zone": zone,
            "placement_price": zone if tier in ("A", "B") else None,
            "sources": rng.choice([["vah"], ["val"], ["poc"], ["heatmap"], []]),
            "confluence": rng.randint(1, 4),
            "qualifies_t1": rng.random() < 0.7,
        })

    ctx = {
        "delta": {"last_price": live},
        "volume_profile": vp,
        "level_reaction": level_reaction,
        "absorption_at_levels": absorption,
        "heatmap_targets_ranked": targets,
    }

    direction = rng.choice(["LONG", "SHORT"])
    risk = rng.randint(4, 40) * TICK
    signal = {
        "signal_type": direction,
        "entry_price": live,
        "stop_loss": live - risk if direction == "LONG" else live + risk,
        "targets": [live + rng.randint(5, 60) * TICK for _ in range(rng.randint(0, 3))],
    }
    return ctx, signal


def _strip_fade(ctx: dict) -> dict:
    twin = {k: (dict(v) if isinstance(v, dict) else v) for k, v in ctx.items()}
    vp = dict(twin["volume_profile"])
    for key in ("excursion_started_at", "excursion_extreme", "excursion_side"):
        vp.pop(key, None)
    twin["volume_profile"] = vp
    return twin


def _ident(c) -> tuple:
    return (c.scenario, round(c.anchor_price, 6), str(c.timestamp), c.direction)


def run(arm: str, mod) -> dict:
    params = mod.construction_params_for_product(
        "ES", tick=TICK, level_grid_ticks=16, min_t1_ticks=10,
        front_run_ticks=1, strong_front_run_ticks=2, block_min_size=2000,
    )
    rng = random.Random(20260805)
    stats: Counter = Counter()
    displaced: Counter = Counter()
    selection_to: Counter = Counter()
    selection_from: Counter = Counter()

    for _ in range(N):
        ctx, signal = _make_ctx(rng)
        with_fade = mod.build_construction_menu(ctx, NOW, params)
        without = mod.build_construction_menu(_strip_fade(ctx), NOW, params)
        stats["contexts"] += 1

        if [c for c in with_fade.candidates if c.scenario == "VALUE_EXCURSION_FADE"]:
            stats["fade_candidate"] += 1
        if [c for c in with_fade.offered if c.scenario == "VALUE_EXCURSION_FADE"]:
            stats["fade_offered"] += 1

        lost = {_ident(c) for c in without.offered} - {_ident(c) for c in with_fade.offered}
        if lost:
            stats["eviction_contexts"] += 1
            stats["evicted_candidates"] += len(lost)
            for scenario, _anchor, _stamp, _direction in lost:
                displaced[scenario] += 1

        live = ctx["delta"]["last_price"]
        sel_a = mod.assess_construction(signal, with_fade, live, params, require_declaration=False)
        sel_b = mod.assess_construction(signal, without, live, params, require_declaration=False)
        # Identity is (recipe_id, scenario, origin), NOT recipe_id alone: the fade
        # and VALUE_REJECT_CONFIRMED both resolve to RECIPE_VP_EDGE, so comparing
        # the recipe id hides every swap between them. Found by the 2026-08-05
        # council; on this corpus it hid 212 of 2,441 selection changes.
        ident_a = (sel_a.selected_recipe_id, sel_a.selected_scenario, sel_a.selected_origin)
        ident_b = (sel_b.selected_recipe_id, sel_b.selected_scenario, sel_b.selected_origin)
        if ident_a != ident_b:
            stats["selection_changes"] += 1
            selection_to[sel_a.selected_scenario or "NONE"] += 1
            selection_from[sel_b.selected_scenario or "NONE"] += 1
            # The 2026-08-05 review: "changed away from a real recipe" is the
            # LOOSE ceiling, and quoting it alone hides the one class in which
            # the fade strictly subtracts. Three tighter counters, all inside a
            # real displacement (the pick without the fade was not NONE).
            if sel_b.selected_scenario is not None:
                stats["displaced_any"] += 1
                if (sel_a.recipe_status == "PASS"
                        and sel_a.selected_scenario == "VALUE_EXCURSION_FADE"):
                    stats["displaced_and_fade_passes"] += 1
                if sel_b.recipe_status == "PASS" and sel_a.recipe_status != "PASS":
                    stats["fade_replaces_a_passing_pick"] += 1
                if sel_b.recipe_status == "PASS" and sel_a.recipe_status == "PASS":
                    stats["both_pass_swapped"] += 1
        if sel_a.recipe_status == "PASS" and sel_a.selected_scenario == "VALUE_EXCURSION_FADE":
            stats["fade_selected"] += 1

    return {
        "arm": arm, "stats": stats, "displaced": displaced,
        "to": selection_to, "from": selection_from,
    }


def report(r: dict) -> None:
    s = r["stats"]
    n = s["contexts"]
    print(f"--- arm: {r['arm']} ({n} contexts) ---")
    for key in ("fade_candidate", "fade_offered", "fade_selected",
                "eviction_contexts", "evicted_candidates", "selection_changes",
                "displaced_any", "displaced_and_fade_passes",
                "fade_replaces_a_passing_pick", "both_pass_swapped"):
        print(f"  {key:20s} {s[key]:6d}  {100.0 * s[key] / n:6.2f}%")
    print(f"  displaced by the fade: {dict(r['displaced'])}")
    print(f"  selection changed TO:   {dict(r['to'])}")
    print(f"  selection changed FROM: {dict(r['from'])}")
    print()


if __name__ == "__main__":
    report(run("prefix (guard removed)", _load("construction_prefix", _prefix_copy())))
    report(run("fixed (committed guard)", _load("construction_fixed", str(SOURCE))))

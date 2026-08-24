"""Deterministic archetype construction and placement assessment (Plan 4).

A directional micro signal is *construction-valid* only when code can point to one
fresh machine event, derive its direction WITHOUT consulting the proposed side,
place the stop beyond that event's invalidation geometry, and match every target
to a live canonical magnet. This module owns that determination as a pure, total
input adapter for the Plan-1 emission decision — it never decides emit/block.

Two public entry points (both never raise; malformed/None shapes become explicit
unavailable/skip statuses):

    build_construction_menu(ctx, now, params) -> ConstructionMenu
    assess_construction(signal, menu, live_price, params, *, require_declaration)
        -> ConstructionAssessment

``ConstructionAssessment`` carries primitive statuses (the H5-H11 predicate
outcomes), canonical recipe/stop/target evidence, and the two placement penalty
values (P3/P4). Plan 1's ``decide_emission`` (Commit 2) maps those primitives to
gate rows and JSON; ONLY ``decide_emission`` decides.

Purity contract (Plan 4 §1.1): no orchestrator/main/config imports, no I/O, no
DB, no clock reads (``now``/``live_price`` are passed in), and no mutation of any
caller dict. ``LOCKED_PRODUCT_PARAMS`` is a module constant, not configuration;
``construction_params_for_product`` validates the runtime ProductSpec/HeatmapConfig
against it and RAISES ``ConstructionConfigError`` on any mismatch or unknown
product (the deliberate startup guard — distinct from the build/assess totality).
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)

# ── Scenario / recipe vocabulary ─────────────────────────────────────────────

_S1 = "S1_CONFIRMED"
_S2 = "S2_CONFIRMED"
_S3 = "S3_CONFIRMED"
_VALUE_REJECT = "VALUE_REJECT_CONFIRMED"
# Value-area fade: a NEW literal, never _VALUE_REJECT: scenario plus origin are
# what keep the two VP_EDGE sources apart in telemetry (spec Q3/Q4).
_VALUE_EXCURSION_FADE = "VALUE_EXCURSION_FADE"

RECIPE_S3 = "S3_TRAP_REVERSAL"
RECIPE_S1 = "S1_DEFENDED_REVERSAL"
RECIPE_VP_EDGE = "VP_EDGE_REJECT_ROTATION"
RECIPE_ABSORPTION_HELD = "ABSORPTION_HELD_REVERSAL"
RECIPE_S2 = "S2_BREAK_ACCEPT_CONTINUATION"
RECIPE_ABSORPTION_BROKEN = "ABSORPTION_BROKEN_CONTINUATION"

# Selection priority (S3, S1, S2, VALUE_REJECT, HELD, BROKEN).
_RECIPE_PRIORITY: dict[str, int] = {
    RECIPE_S3: 0,
    RECIPE_S1: 1,
    RECIPE_S2: 2,
    RECIPE_VP_EDGE: 3,
    RECIPE_ABSORPTION_HELD: 4,
    RECIPE_ABSORPTION_BROKEN: 5,
}

# Reversal recipes read support -> LONG / resistance -> SHORT; continuation
# recipes read resistance -> LONG / support -> SHORT.
_REVERSAL_RECIPES = frozenset({RECIPE_S3, RECIPE_S1, RECIPE_VP_EDGE, RECIPE_ABSORPTION_HELD})
_CONTINUATION_RECIPES = frozenset({RECIPE_S2, RECIPE_ABSORPTION_BROKEN})

_VALUE_EDGE_TAGS = frozenset({"vah", "val", "prior_vah", "prior_val"})
_POC_TAGS = frozenset({"poc", "prior_poc"})

# Canonical magnet kinds derived from the source label (story-magnet detection).
_POC_SOURCES = frozenset({"poc", "developing_poc", "prior_poc", "naked_poc"})
_VAH_SOURCES = frozenset({"vah", "developing_vah", "prior_vah"})
_VAL_SOURCES = frozenset({"val", "developing_val", "prior_val"})

# ── Locked product parameters (Plan 4 §1.10) ─────────────────────────────────

LOCKED_PRODUCT_PARAMS: dict[str, dict] = {
    "GC": {
        "tick": 0.10,
        "entry_anchor_max_ticks": 20,
        "entry_live_tolerance_ticks": 5,
        "low_risk_cap_ticks": 5,
        "stop_buffer_ticks": 2,
        "stop_slack_ticks": 2,
        "stop_hunt_entry_ticks": 5,
        "stop_hunt_beyond_ticks": 5,
        "min_t1_ticks": 30,
        "front_run_ticks": 2,
        "strong_front_run_ticks": 3,
        "block_min_size": 20,
    },
    "ES": {
        "tick": 0.25,
        "entry_anchor_max_ticks": 16,
        "entry_live_tolerance_ticks": 2,
        "low_risk_cap_ticks": 2,
        "stop_buffer_ticks": 1,
        "stop_slack_ticks": 1,
        "stop_hunt_entry_ticks": 2,
        "stop_hunt_beyond_ticks": 2,
        "min_t1_ticks": 10,
        "front_run_ticks": 1,
        "strong_front_run_ticks": 2,
        "block_min_size": 2000,
    },
    "NQ": {
        "tick": 0.25,
        "entry_anchor_max_ticks": 60,
        "entry_live_tolerance_ticks": 12,
        "low_risk_cap_ticks": 12,
        "stop_buffer_ticks": 4,
        "stop_slack_ticks": 4,
        "stop_hunt_entry_ticks": 12,
        "stop_hunt_beyond_ticks": 12,
        "min_t1_ticks": 75,
        "front_run_ticks": 4,
        "strong_front_run_ticks": 6,
        "block_min_size": 50,
    },
}


class ConstructionConfigError(Exception):
    """Raised by ``construction_params_for_product`` on a product-table mismatch.

    This is the deliberate startup configuration guard (§1.10 "Any mismatch or
    unknown product raises a startup configuration error; never use GC defaults")
    — distinct from the totality of ``build_construction_menu`` / ``assess_construction``.
    """


@dataclass(frozen=True)
class ConstructionParams:
    """Locked construction parameters for one product.

    Product-specific fields mirror ``LOCKED_PRODUCT_PARAMS``; the shared timing /
    threshold fields carry the §1.10 "Common" values. The ``cob_*`` fields bind
    the verified ``ctx["cob_blocks"]`` payload key names H8 reads (Plan 4 §1.8
    "H8 field binding" preflight — the COB rows name it ``far_unverified``, NOT
    the ranked-target rows' ``block_far_unverified``).
    """

    product: str
    tick: float
    entry_anchor_max_ticks: int
    entry_live_tolerance_ticks: int
    low_risk_cap_ticks: int
    stop_buffer_ticks: int
    stop_slack_ticks: int
    stop_hunt_entry_ticks: int
    stop_hunt_beyond_ticks: int
    min_t1_ticks: int
    front_run_ticks: int
    strong_front_run_ticks: int
    block_min_size: int

    # Common (§1.10).
    event_freshness_s: float = 660.0
    future_skew_s: float = 5.0
    absorption_persistence_min: float = 0.50
    baseline_max_age_s: float = 90.0
    block_min_age_s: float = 60.0
    topology_slop_ticks: int = 1
    target_match_ticks: int = 1
    menu_max_per_direction: int = 3
    rendered_suggestions_max: int = 5

    # H8 COB-row field bindings (verified against cob.cob_blocks_as_dicts).
    cob_price_key: str = "price"
    cob_side_key: str = "side"
    cob_size_key: str = "size"
    cob_age_key: str = "age_s"
    cob_far_unverified_key: str = "far_unverified"
    cob_bid_label: str = "BID"
    cob_ask_label: str = "ASK"


def construction_params_for_product(
    product: str,
    *,
    tick: float,
    level_grid_ticks: int,
    min_t1_ticks: int,
    front_run_ticks: int,
    strong_front_run_ticks: int,
    block_min_size: int,
) -> ConstructionParams:
    """Return the locked ``ConstructionParams`` for ``product``.

    Validates the active ProductSpec ``tick`` and HeatmapConfig grid / T1 /
    front-run / block fields against ``LOCKED_PRODUCT_PARAMS`` (§1.10). Raises
    ``ConstructionConfigError`` on an unknown product or ANY field mismatch — the
    caller must never fall back to GC defaults.
    """
    locked = LOCKED_PRODUCT_PARAMS.get(product)
    if locked is None:
        raise ConstructionConfigError(
            f"Plan4 construction: unknown product {product!r} "
            f"(expected one of {sorted(LOCKED_PRODUCT_PARAMS)})"
        )
    mismatches: list[str] = []
    if abs(float(tick) - locked["tick"]) > 1e-9:
        mismatches.append(f"tick {tick!r} != {locked['tick']!r}")
    if int(level_grid_ticks) != locked["entry_anchor_max_ticks"]:
        mismatches.append(
            f"level_grid_ticks {level_grid_ticks!r} != {locked['entry_anchor_max_ticks']!r}"
        )
    if int(min_t1_ticks) != locked["min_t1_ticks"]:
        mismatches.append(f"min_t1_ticks {min_t1_ticks!r} != {locked['min_t1_ticks']!r}")
    if int(front_run_ticks) != locked["front_run_ticks"]:
        mismatches.append(f"front_run_ticks {front_run_ticks!r} != {locked['front_run_ticks']!r}")
    if int(strong_front_run_ticks) != locked["strong_front_run_ticks"]:
        mismatches.append(
            f"strong_front_run_ticks {strong_front_run_ticks!r} != "
            f"{locked['strong_front_run_ticks']!r}"
        )
    if int(block_min_size) != locked["block_min_size"]:
        mismatches.append(f"block_min_size {block_min_size!r} != {locked['block_min_size']!r}")
    if mismatches:
        raise ConstructionConfigError(
            f"Plan4 construction: {product} runtime config does not match the locked "
            f"table: {'; '.join(mismatches)}"
        )
    return ConstructionParams(product=product, **locked)


# ── Frozen result dataclasses ────────────────────────────────────────────────


@dataclass(frozen=True)
class MachineRecipeCandidate:
    """One normalized machine-event recipe candidate.

    Three price references, three jobs, none inferred from another:
    ``anchor_price`` is what ``_select_recipe`` measures reach and topology
    against, ``stop_reference`` is what the stop must clear, and
    ``entry_reference`` is where the trade lives: the origin §1.5 filters
    target magnets from and the origin of §1.7's void segment. Every producer
    but the value-area fade sets it to the anchor, which is what it always
    implicitly was; Q1 ruled the fade's anchor to the excursion extreme, and for
    a SHORT that sits ABOVE the live price, so the two stopped coinciding and
    the field stopped being able to carry both meanings.

    ``data_unavailable`` marks an otherwise-qualifying candidate whose recipe data
    is incomplete — today only a Tier-A S3 at confidence >= 0.85 that carries no
    numeric ``break_extreme_price`` (§1.5: "If S3 lacks the new extreme in shadow,
    report H5_RECIPE_DATA_UNAVAILABLE; in enforce it fails. Do not fall back to the
    level and falsely claim the stop is beyond the trap."). Such a candidate is
    retained in telemetry and stays selectable (§1.4 "retain all normalized
    candidates"), but H6/H7/P3 refuse to score a stop from its anchor and H5
    reports ``H5_RECIPE_DATA_UNAVAILABLE``.
    """

    recipe_id: str
    scenario: str
    direction: str  # "LONG" / "SHORT"
    anchor_price: float
    timestamp: str
    age_seconds: float
    confidence: float
    role: str
    tier: str | None
    source_tags: tuple[str, ...] | None
    break_extreme_price: float | None
    stop_reference: float
    entry_reference: float
    story_label: str  # VALUE_EDGE / POC / DEFENDED_LEVEL
    priority: int
    origin: str  # last_confirmation / tracked / absorption
    # None exactly when ``data_unavailable``: there is no honest required stop to
    # publish, and an anchor-derived number here would be the §1.5 fallback that
    # falsely claims the stop is beyond the trap once a menu renders it.
    required_stop: float | None
    target_suggestions: tuple[float, ...] = ()
    data_unavailable: bool = False


@dataclass(frozen=True)
class CanonicalMagnet:
    """One canonical target magnet with code-owned placement metadata."""

    price: float  # canonical price (placement for A/B, front-run for walls, else raw)
    tier: str | None
    source: str
    confluence: bool
    qualifies_t1: bool | None
    source_tags: tuple[str, ...] | None
    raw_price: float | None
    placement_price: float | None
    origin: str  # ranked / vp / options


@dataclass(frozen=True)
class ConstructionMenu:
    """Deterministic construction menu built from fresh machine events."""

    status: str  # MENU_OK / MENU_DATA_UNAVAILABLE
    live_reference: float | None
    candidates: tuple[MachineRecipeCandidate, ...] = ()
    offered: tuple[MachineRecipeCandidate, ...] = ()
    catalogue: tuple[CanonicalMagnet, ...] = ()
    void_peaks: tuple[float, ...] = ()
    void_lvns: tuple[float, ...] = ()
    stop_hunt_keys: tuple[tuple[float, float], ...] = ()  # (price_zone, persistence_pct)
    cob_blocks: tuple[tuple, ...] = ()  # (price, side, size, age_s, far_unverified)


@dataclass(frozen=True)
class ConstructionAssessment:
    """Primitive H5-H11 statuses + placement penalties for the Plan-1 decision."""

    menu_status: str
    recipe_status: str  # PASS / H5_*
    selected_recipe_id: str | None = None
    selected_direction: str | None = None
    selected_anchor: float | None = None
    selected_scenario: str | None = None
    selected_story: str | None = None
    selected_origin: str | None = None  # Q4: the per-source discriminator
    stop_status: str = "SKIPPED"  # PASS / H6_STOP_NOT_BEHIND_ANCHOR / SKIPPED
    stop_boundary: float | None = None
    void_status: str = "SKIPPED"  # NO_VOID / PASS / SKIPPED_NO_VOID_GEOMETRY / H7_STOP_INSIDE_VOID
    stop_hunt_status: str = "SKIPPED"  # PASS / H8_STOP_HUNT_MAGNET / SKIPPED
    target_status: str = "SKIPPED"  # PASS / H9_*
    t1_status: str = "SKIPPED"  # PASS / H10_T1_TOO_NEAR
    story_magnet_status: str = "SKIPPED"  # PASS / H11_STORY_MAGNET_OMITTED
    story_magnet_price: float | None = None
    target_count: int = 0
    risk_ticks: float | None = None
    low_stop_too_wide: bool = False
    target_matches: tuple[dict, ...] = ()
    declaration: dict | None = None
    declaration_present: bool = False
    p3: float | None = 0.0  # None == NOT_ASSESSABLE (§1.9 ruling); serializes to null
    p4: float = 0.0

    def to_json(self) -> dict:
        return {
            "menu_status": self.menu_status,
            "recipe_status": self.recipe_status,
            "selected_recipe_id": self.selected_recipe_id,
            "selected_direction": self.selected_direction,
            "selected_anchor": self.selected_anchor,
            "selected_scenario": self.selected_scenario,
            "selected_story": self.selected_story,
            "selected_origin": self.selected_origin,
            "stop_status": self.stop_status,
            "stop_boundary": self.stop_boundary,
            "void_status": self.void_status,
            "stop_hunt_status": self.stop_hunt_status,
            "target_status": self.target_status,
            "t1_status": self.t1_status,
            "story_magnet_status": self.story_magnet_status,
            "story_magnet_price": self.story_magnet_price,
            "target_count": self.target_count,
            "risk_ticks": self.risk_ticks,
            "low_stop_too_wide": self.low_stop_too_wide,
            "target_matches": [dict(m) for m in self.target_matches],
            "declaration": dict(self.declaration) if self.declaration is not None else None,
            "declaration_present": self.declaration_present,
            "p3": self.p3,
            "p4": self.p4,
        }


# ── Small numeric / parsing helpers ──────────────────────────────────────────


def _as_float(value) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        f = float(value)
        if f != f or f in (float("inf"), float("-inf")):  # NaN / inf guard
            return None
        return f
    return None


def _away(direction: str, price: float, n_ticks: float, tick: float) -> float:
    """Move ``n_ticks`` away from entry: below for LONG, above for SHORT."""
    return price - n_ticks * tick if direction == "LONG" else price + n_ticks * tick


def _signed_distance(direction: str, price: float, entry: float) -> float:
    """Signed path distance from entry toward the trade direction."""
    return (price - entry) if direction == "LONG" else (entry - price)


def _parse_age_seconds(ts, now: datetime) -> float | None:
    """Age in seconds of an ISO timestamp relative to ``now``; None if unparseable."""
    if not isinstance(ts, str) or not ts:
        return None
    try:
        parsed = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except (ValueError, TypeError):
        return None
    try:
        if parsed.tzinfo is None and now.tzinfo is not None:
            parsed = parsed.replace(tzinfo=now.tzinfo)
        elif parsed.tzinfo is not None and now.tzinfo is None:
            parsed = parsed.replace(tzinfo=None)
        return (now - parsed).total_seconds()
    except (ValueError, TypeError):
        return None


def _fresh(age_seconds: float | None, params: ConstructionParams) -> bool:
    if age_seconds is None:
        return False
    return -params.future_skew_s <= age_seconds <= params.event_freshness_s


# §1.12: "Parse declaration only in the construction adapter with regex anchored to
# that line." The declaration is emitted on its OWN line immediately before Entry
# Zone, so the pattern is caret-anchored under re.MULTILINE: a menu echo, quoted
# prose, or a mid-line mention inside a sentence can never parse as a declaration.
_DECLARATION_RE = re.compile(
    r"^[ \t]*Construction\s+Recipe:\s*(?P<id>[A-Z0-9_]+)\s*@\s*(?P<price>[-+]?\d+(?:\.\d+)?)",
    re.MULTILINE,
)


def parse_construction_declaration(raw: str | None) -> dict | None:
    """Parse the enforce-only ``Construction Recipe: ID @ price`` declaration line."""
    if not isinstance(raw, str) or not raw:
        return None
    match = _DECLARATION_RE.search(raw)
    if match is None:
        return None
    price = _as_float_str(match.group("price"))
    if price is None:
        return None
    return {"recipe_id": match.group("id"), "anchor": price}


def _as_float_str(raw: str) -> float | None:
    try:
        return float(raw)
    except (ValueError, TypeError):
        return None


# ── Menu: live reference (§1.4) ──────────────────────────────────────────────


def _resolve_live_reference(ctx: dict, params: ConstructionParams) -> float | None:
    """Product-safe live reference: delta.last_price -> large_trades -> heatmap key.

    Never the GC-only helper fallback — the heatmap reconstruction uses
    ``params.tick`` (§1.4).
    """
    delta = ctx.get("delta") or {}
    last_price = _as_float(delta.get("last_price"))
    if last_price is not None and last_price > 0:
        return last_price

    lt = ctx.get("large_trades") or {}
    trade_price = _as_float(lt.get("last_seen_trade_price"))
    if trade_price is not None and trade_price > 0:
        return trade_price

    nearest = None
    nearest_dist = None
    for lv in ctx.get("heatmap_key_levels") or []:
        if not isinstance(lv, dict):
            continue
        dist = _as_float(lv.get("distance_ticks"))
        zone = _as_float(lv.get("price_zone"))
        if dist is None or zone is None:
            continue
        if nearest_dist is None or dist < nearest_dist:
            nearest_dist = dist
            nearest = lv
    if nearest is not None and nearest_dist is not None:
        zone = _as_float(nearest.get("price_zone"))
        if zone is not None:
            if nearest.get("above_price"):
                reference = zone - nearest_dist * params.tick
            else:
                reference = zone + nearest_dist * params.tick
            if reference > 0:
                return reference
    return None


# ── Menu: candidate collection + qualification (§1.4) ────────────────────────


def _tags_lower(source_tags) -> tuple[str, ...]:
    if not source_tags:
        return ()
    return tuple(str(t).lower() for t in source_tags)


def _story_label(anchor: float, source_tags, ranked_rows: list, params: ConstructionParams) -> str:
    """VALUE_EDGE / POC / DEFENDED_LEVEL from own tags or the nearest ranked row."""
    tags = set(_tags_lower(source_tags))
    if tags & _VALUE_EDGE_TAGS:
        return "VALUE_EDGE"
    if tags & _POC_TAGS:
        return "POC"
    # Fall back to the nearest ranked row within one tick.
    best_tags: set[str] = set()
    best_dist = None
    tol = params.target_match_ticks * params.tick
    for row in ranked_rows:
        if not isinstance(row, dict):
            continue
        zone = _as_float(row.get("price_zone"))
        if zone is None or abs(zone - anchor) > tol + 1e-9:
            continue
        dist = abs(zone - anchor)
        if best_dist is None or dist < best_dist:
            best_dist = dist
            best_tags = set(_tags_lower(row.get("sources")))
    if best_tags & _VALUE_EDGE_TAGS:
        return "VALUE_EDGE"
    if best_tags & _POC_TAGS:
        return "POC"
    return "DEFENDED_LEVEL"


def _direction_from_role(role: str, reversal: bool) -> str | None:
    role = (role or "").lower()
    if role == "support":
        return "LONG" if reversal else "SHORT"
    if role == "resistance":
        return "SHORT" if reversal else "LONG"
    return None


def _reaction_recipe(scenario: str, evidence: dict, tier, confidence, source_tags,
                     params: ConstructionParams) -> tuple[str, str] | None:
    """Return (recipe_id, family) if the scenario qualifies, else None.

    family in {"reversal", "continuation"}; qualifiers per §1.4.

    S3's §1.4 ``break_extreme_price`` qualifier is NOT applied here: an S3 that is
    Tier-A at confidence >= 0.85 but carries no numeric extreme is still a
    normalized candidate, flagged ``data_unavailable`` by the caller, so that §1.5's
    mandated ``H5_RECIPE_DATA_UNAVAILABLE`` is producible and the S3 stays visible
    in telemetry instead of being silently dropped.
    """
    tier = tier if isinstance(tier, str) else None
    conf = _as_float(confidence)
    if conf is None:
        return None
    if scenario == _S1:
        if tier == "A" and conf >= 0.80:
            return (RECIPE_S1, "reversal")
        return None
    if scenario == _S3:
        if tier == "A" and conf >= 0.85:
            return (RECIPE_S3, "reversal")
        return None
    if scenario == _S2:
        path = evidence.get("path") if isinstance(evidence, dict) else None
        if tier == "A" and conf >= 0.75 and path in ("eaten", "pulled"):
            return (RECIPE_S2, "continuation")
        return None
    if scenario == _VALUE_REJECT:
        tags = set(_tags_lower(source_tags))
        if conf >= 0.60 and (tags & {"vah", "val"}):
            return (RECIPE_VP_EDGE, "reversal")
        return None
    return None


def _collect_candidates(
    ctx: dict,
    now: datetime,
    params: ConstructionParams,
    live_reference: float,
    catalogue: tuple[CanonicalMagnet, ...],
) -> list[MachineRecipeCandidate]:
    reaction = ctx.get("level_reaction")
    ranked_rows = ctx.get("heatmap_targets_ranked") or []
    seen: set[tuple] = set()
    out: list[MachineRecipeCandidate] = []

    def _add_reaction(scenario, anchor, ts, confidence, role, tier, source_tags, evidence):
        anchor_f = _as_float(anchor)
        if anchor_f is None or not isinstance(scenario, str):
            return
        recipe = _reaction_recipe(scenario, evidence or {}, tier, confidence, source_tags, params)
        if recipe is None:
            return
        recipe_id, family = recipe
        age = _parse_age_seconds(ts, now)
        if not _fresh(age, params):
            return
        direction = _direction_from_role(role, family == "reversal")
        if direction is None:
            return
        key = (scenario, round(anchor_f, 6), ts)
        if key in seen:
            return
        seen.add(key)
        extreme = (
            _as_float(evidence.get("break_extreme_price"))
            if isinstance(evidence, dict) else None
        )
        # §1.5: an S3 without the observed new extreme is data-unavailable. The
        # anchor is NOT a stop reference for it — the flag makes H6/H7/P3 refuse to
        # score, so nothing ever claims the stop is beyond an unobserved trap.
        data_unavailable = recipe_id == RECIPE_S3 and extreme is None
        stop_reference = extreme if (recipe_id == RECIPE_S3 and extreme is not None) else anchor_f
        candidate = _finalize_candidate(
            recipe_id=recipe_id,
            scenario=scenario,
            direction=direction,
            anchor=anchor_f,
            ts=str(ts),
            age=float(age),
            confidence=float(_as_float(confidence) or 0.0),
            role=str(role or ""),
            tier=tier if isinstance(tier, str) else None,
            source_tags=source_tags,
            break_extreme_price=extreme,
            stop_reference=float(stop_reference),
            origin="tracked" if scenario != "" else "tracked",
            ranked_rows=ranked_rows,
            catalogue=catalogue,
            params=params,
            data_unavailable=data_unavailable,
        )
        out.append(candidate)

    if isinstance(reaction, dict):
        lc = reaction.get("last_confirmation")
        if isinstance(lc, dict):
            _add_reaction(
                lc.get("scenario"), lc.get("price"), lc.get("timestamp"),
                lc.get("confidence"), lc.get("role"), lc.get("tier"),
                lc.get("source_tags"), lc.get("last_scenario_evidence"),
            )
            # Retag origin for the global confirmation.
            if out and out[-1].origin == "tracked":
                out[-1] = _replace_origin(out[-1], "last_confirmation")
        for row in reaction.get("tracked") or []:
            if not isinstance(row, dict):
                continue
            _add_reaction(
                row.get("last_scenario"), row.get("price"), row.get("last_scenario_ts"),
                row.get("confidence"), row.get("role"), row.get("tier"),
                row.get("source_tags"), row.get("last_scenario_evidence"),
            )

    for ab in ctx.get("absorption_at_levels") or []:
        if not isinstance(ab, dict):
            continue
        outcome = ab.get("level_outcome")
        if outcome not in ("HELD", "BROKEN"):
            continue
        role = ab.get("level_role")
        anchor = _as_float(ab.get("level_price_zone"))
        persistence = _as_float(ab.get("level_persistence_pct"))
        baseline_age = _as_float(ab.get("baseline_age_seconds"))
        ts = ab.get("timestamp")
        if anchor is None or persistence is None or baseline_age is None:
            continue
        if persistence < params.absorption_persistence_min:
            continue
        if baseline_age > params.baseline_max_age_s:
            continue
        age = _parse_age_seconds(ts, now)
        if not _fresh(age, params):
            continue
        reversal = outcome == "HELD"
        direction = _direction_from_role(role, reversal)
        if direction is None:
            continue
        recipe_id = RECIPE_ABSORPTION_HELD if reversal else RECIPE_ABSORPTION_BROKEN
        key = (f"ABSORPTION_{outcome}", round(anchor, 6), str(ts))
        if key in seen:
            continue
        seen.add(key)
        out.append(
            _finalize_candidate(
                recipe_id=recipe_id,
                scenario=f"ABSORPTION_{outcome}",
                direction=direction,
                anchor=anchor,
                ts=str(ts),
                age=float(age),
                confidence=float(persistence),
                role=str(role or ""),
                tier=None,
                source_tags=None,
                break_extreme_price=None,
                stop_reference=anchor,
                origin="absorption",
                ranked_rows=ranked_rows,
                catalogue=catalogue,
                params=params,
            )
        )

    _collect_value_edge_candidates(
        ctx, now, params, live_reference, catalogue, ranked_rows, seen, out,
    )
    return out


def _collect_value_edge_candidates(
    ctx: dict,
    now: datetime,
    params: ConstructionParams,
    live_reference: float,
    catalogue: tuple[CanonicalMagnet, ...],
    ranked_rows: list,
    seen: set[tuple],
    out: list[MachineRecipeCandidate],
) -> None:
    """Value-area excursion fade (value-area-trigger spec §1): price outside the
    settled value area proposes the fade back into it: SHORT above VAH, LONG
    below VAL, direction set directly (never via ``_direction_from_role``).

    Settled fields only and fail closed on any null (Q6). The candidate timestamp
    is the producer-side excursion onset stamp (``excursion_started_at``, D1), so
    ``_fresh`` still guards a *state*: absent / null / unparseable ⇒ no candidate,
    which also covers every pre-deploy replay slot.

    Q1: ``anchor_price`` and ``stop_reference`` are the excursion extreme, not
    the live reference, so ``required_stop`` lands beyond the poke rather than a
    tick beyond the entry. The extreme is the producer's ``excursion_extreme``
    (D1's second key) and gets the onset's fail-closed treatment: absent or null
    proposes nothing.

    The extreme must ALSO be somewhere price has left. The producer stamps it at
    the reference price itself on onset and on every sample that extends the run,
    and there the Q1 stop collapses back to one ``stop_buffer_ticks`` off the
    entry, so a retrace shorter than ``entry_live_tolerance_ticks`` (H5's
    same-place quantum, ES 2 / GC 5 / NQ 12) proposes nothing. Signed, so a
    carried extreme the live reference has already passed declines rather than
    reading as a healthy retrace. That floor subsumes the separate "is the
    extreme still beyond its own boundary" check this function used to carry: the
    direction already requires the live reference to be outside value, so an
    anchor a full tolerance further out cannot be inside it. A settled VA moving
    underneath a carried extreme still proposes nothing, by the floor.

    The BOUNDARY must also come from a profile that has been accumulating, and
    that takes two floors, because there are two different ways to have no
    boundary. The daily reset clears the volume profile's bins
    (``main.py:3949``), so for the first minutes of every session VAH and VAL are
    computed from a handful of prints and sit a few ticks apart around the
    current price. Measured on the real tracker through the real engine: six
    prints produced a 1.00-wide value area, and the price that had just traded
    through it read as a below-side excursion at confidence 1.0.

    Floor 1, elapsed. The settled profile must span at least one
    ``event_freshness_s`` window, reused rather than calibrated for the same
    reason the retrace floor reuses ``entry_live_tolerance_ticks``. The SPAN is
    the quantity, not the age of ``coverage_end``: a profile that stopped taking
    prints ten minutes ago is a dark tick feed, which this source deliberately
    still serves, not an unsettled boundary.

    Floor 2, width, AND WHAT IT DOES NOT DO. Elapsed time is not accumulation:
    the 2026-08-05 review probed three prints 700 seconds apart through this
    function and got the same confidence-1.0 fade on a 0.50-wide value area, so
    floor 1 alone does not close the defect it was written for. The value area
    must therefore ALSO be at least ``entry_anchor_max_ticks * tick`` wide
    (ES 4.00, GC 2.00, NQ 15.00).

    That floor USED to be exactly one volume-profile bin, by a structural
    identity rather than a coincidence of magnitude:
    ``construction_params_for_product`` raises unless
    ``level_grid_ticks == entry_anchor_max_ticks`` (``:207``), ``main.py:3006``
    passes ``level_grid_ticks=heatmap_config.cluster_ticks``, and the profile was
    built on that same count. D267 gave the profile its own count and D268 set
    it, so the floor is now FOUR bins on ES, two on GC and three on NQ.

    Read which side moved, because it decides whether anything loosened. The
    floor's absolute value is unchanged: it derives from the construction grid,
    which D268 left alone deliberately, since that same count is also the
    key-level bucket width and the specialist co-location grid. The profile got
    finer underneath a floor that stayed put, so a band that failed this floor
    before still fails it. What is no longer true is the READING: "at least one
    bin" is now "at least four bins" on ES, and the lower bound of TWO occupied
    bins that the identity used to give for free is gone. The producer's
    ``min_occupied_bins`` gate is what supplies the participation bound now, and
    it is the one to reason from.

    It removes the single-bin case (the zero-width band a session reset leaves
    behind) and NOT the general case. Measured at the ES bin of the day, 4.00:
    three one-lot prints landing in two adjacent bins clear BOTH floors and
    reach ``AIOrchestrator._recipe_stops`` with a live ``required_stop``. An
    earlier version of this docstring said the width floor "catches a band that
    has had no participation". That is false. Width measures DISPERSION, and
    because ``compute_value_area`` expands over the sorted bin list rather than
    over contiguous prices, a sparse gappy profile is WIDE precisely because it
    is sparse: two prints 195 points apart give NQ a 195-wide value area on two
    contracts.

    The quantity that actually closes this is participation, per value area, and
    it was decided as occupied-bin count in
    ``tasks/va-trigger-state-2026-08-05.md``. ``total_volume`` was rejected for
    it because it does not separate the cases: a two-bin band can carry 8,000
    contracts and be a genuinely tight balance area worth fading. It lives at the
    PRODUCER as ``VolumeProfileConfig.min_occupied_bins`` (``tracker.py:282``),
    which withholds ``poc``, ``vah`` and ``val`` below the floor while leaving
    ``session_high``, ``session_low`` and ``total_volume`` honest, so a sparse
    band reaches this function as no band at all rather than as a band to
    decline. Per product, and it has to be: ES 20, GC 16, NQ 18 after D268.

    Both floors fail closed, and both are consumer-side. What reaches
    ``_build_catalogue``'s Tier-C magnets, the Telegram key-levels formatter and
    the prompt builder is therefore whatever the producer published, and since
    the participation gate landed that is nothing at all below the floor:
    ``developing_min_coverage_minutes`` (30) gates the developing value area at
    ``tracker.py:410`` and ``min_occupied_bins`` gates the settled one.

    Known consequence: the fade cannot fire in the first eleven minutes of a
    session, nor until the new value area has opened to the product's anchor
    reach. The paths that clear the profile are the daily reset
    (``main.py:3949``) and the contract roll (``main.py:2081``). The
    Telegram-triggered bin resize is NO LONGER one of them for any shipped
    product: since D267 ``heatmap.set_cluster_ticks`` skips a profile that owns
    its bin width, and since D268 all three templates name one. It stays live for
    a profile that borrows the heatmap grid, which no template now does. A
    RECONNECT is not one of them either: ``reset_market_runtime_state`` never
    touches the volume profile, and an earlier version of this docstring wrongly
    said it did.

    Known consequence, measured not assumed: that floor sits ABOVE the deepest
    retrace whose recipe stop still fits ``low_risk_cap_ticks`` (retrace + buffer
    <= cap, so ES 1 / GC 3 / NQ 8 ticks), so a LOW-tier fade can no longer be
    stopped in-cap off its own invalidation geometry: ``plan_trade_geometry``
    prefers an in-cap structural stop where one exists, and records
    ``cap_exceeded`` where none does. The only retraces at which the recipe stop
    ever served that cap were the degenerate ones this floor removes.

    Known consequence, measured not assumed: ``_select_recipe`` filters on
    ``|entry - anchor| <= entry_anchor_max_ticks * tick`` (ES 16, GC 20, NQ 60)
    BEFORE the topology rule Q1 was reasoned from, so an excursion that has
    retraced further than that reach from its own extreme yields
    ``H5_NO_RECIPE``: the fade is offered but unselectable. Pinned in
    ``test_retrace_beyond_the_anchor_reach_cannot_be_selected``.
    """
    vp = ctx.get("volume_profile")
    if not isinstance(vp, dict):
        return
    vah = _as_float(vp.get("value_area_high"))
    val = _as_float(vp.get("value_area_low"))
    if vah is None or val is None:
        return
    # The boundary must come from a profile that has been accumulating. The
    # daily reset clears the bins (``main.py:3949``), so for the first minutes of
    # every session VAH and VAL are computed from a handful of prints and sit a
    # few ticks apart AROUND the current price, and the next tick out reads as an
    # excursion at full confidence. Fail closed on an absent, unparseable or
    # inverted span (Q6), and measure the SPAN rather than the age of
    # ``coverage_end``: a profile that stopped taking prints ten minutes ago is a
    # dark tick feed, not an unsettled boundary.
    started = _parse_age_seconds(vp.get("coverage_start"), now)
    ended = _parse_age_seconds(vp.get("coverage_end"), now)
    if started is None or ended is None or started - ended < params.event_freshness_s:
        return
    # Elapsed span is not accumulation: three prints 700s apart clear the floor
    # above and still draw a 0.50-wide value area at confidence 1.0. The band
    # must also be at least one anchor reach wide, which is the distance this
    # recipe itself treats as one excursion. Inverted spans go negative here and
    # decline, which is the Q6 answer for them.
    if vah - val < params.entry_anchor_max_ticks * params.tick - 1e-9:
        return
    if live_reference > vah:
        direction, tag, depth = "SHORT", "vah", live_reference - vah
    elif live_reference < val:
        direction, tag, depth = "LONG", "val", val - live_reference
    else:
        return
    onset = vp.get("excursion_started_at")
    age = _parse_age_seconds(onset, now)
    if not _fresh(age, params):
        return
    anchor = _as_float(vp.get("excursion_extreme"))
    if anchor is None:
        return
    # Provenance first: the extreme must have been produced by a run on THIS
    # candidate's side. A boundary test alone cannot establish that: carry the
    # state through a dark-tick slot while the settled VA jumps past the carried
    # extreme and an above-side poke high satisfies "below VAL" for a LONG.
    if vp.get("excursion_side") != ("above" if direction == "SHORT" else "below"):
        return
    # The extreme must be somewhere price has LEFT. The producer sets it to the
    # reference price itself at onset and on every sample that extends the run
    # (``context_engine.py:443``/``:445``), where a stop one buffer beyond it is
    # a stop one buffer beyond the entry. Signed, so a carried extreme the live
    # reference has already passed (both tick sources dark, the heatmap leg
    # resolving past it) declines rather than reading as a healthy retrace.
    retrace = anchor - live_reference if direction == "SHORT" else live_reference - anchor
    if retrace < params.entry_live_tolerance_ticks * params.tick - 1e-9:
        return
    key = (_VALUE_EXCURSION_FADE, round(anchor, 6), onset)
    if key in seen:
        return
    seen.add(key)
    # Excursion depth as a fraction of value-area width, clamped [0, 1] (§3.2:
    # a scalar, never a constant). The width floor above declines anything under
    # one anchor reach, so ``width <= 0`` is unreachable from here; the branch
    # stays only so this stays total if that floor ever moves. It used to be the
    # live path: a one-bin value area after a session reset made every excursion
    # fully deep, which is how a three-print boundary reached confidence 1.0.
    # Measured at the LIVE reference, not the Q1 anchor: Q1 rules where the
    # recipe is anchored and stopped, and "how far outside value is price now"
    # is a live quantity.
    width = vah - val
    confidence = 1.0 if width <= 0 else min(depth / width, 1.0)
    out.append(
        _finalize_candidate(
            recipe_id=RECIPE_VP_EDGE,
            scenario=_VALUE_EXCURSION_FADE,
            direction=direction,
            anchor=anchor,
            ts=onset,
            age=float(age),
            confidence=confidence,
            role="",
            tier=None,
            source_tags=(tag,),
            break_extreme_price=None,
            stop_reference=anchor,
            entry_reference=live_reference,
            origin="volume_profile",
            ranked_rows=ranked_rows,
            catalogue=catalogue,
            params=params,
        )
    )


def _replace_origin(candidate: MachineRecipeCandidate, origin: str) -> MachineRecipeCandidate:
    data = candidate.__dict__.copy()
    data["origin"] = origin
    return MachineRecipeCandidate(**data)


def _finalize_candidate(
    *,
    recipe_id, scenario, direction, anchor, ts, age, confidence, role, tier,
    source_tags, break_extreme_price, stop_reference, origin, ranked_rows,
    catalogue, params: ConstructionParams, data_unavailable: bool = False,
    entry_reference: float | None = None,
) -> MachineRecipeCandidate:
    # Defaults to the anchor, which is what every producer whose anchor is its
    # live location was already passing here. Only a producer whose anchor is
    # deliberately somewhere else needs to name it.
    entry_ref = anchor if entry_reference is None else entry_reference
    story = _story_label(anchor, source_tags, ranked_rows, params)
    required_stop = (
        None if data_unavailable
        else _away(direction, stop_reference, params.stop_buffer_ticks, params.tick)
    )
    suggestions = _menu_suggestions(
        recipe_id, direction, entry_ref, story, catalogue, params,
    )
    return MachineRecipeCandidate(
        recipe_id=recipe_id,
        scenario=scenario,
        direction=direction,
        anchor_price=anchor,
        timestamp=ts,
        age_seconds=age,
        confidence=confidence,
        role=role,
        tier=tier,
        source_tags=tuple(str(t) for t in source_tags) if source_tags else None,
        break_extreme_price=break_extreme_price,
        stop_reference=stop_reference,
        entry_reference=entry_ref,
        story_label=story,
        priority=_RECIPE_PRIORITY[recipe_id],
        origin=origin,
        required_stop=required_stop,
        target_suggestions=suggestions,
        data_unavailable=data_unavailable,
    )


# ── Canonical target catalogue (§1.6) ────────────────────────────────────────


def _magnet_kind(source: str) -> str | None:
    if source in _POC_SOURCES:
        return "POC"
    if source in _VAH_SOURCES:
        return "VAH"
    if source in _VAL_SOURCES:
        return "VAL"
    return None


# Every tag `clustering.compute_targets` can put on a structure-only row that block 2
# below re-emits from the profile itself. Kept as a literal set rather than derived,
# because the two lists are in different modules and a tag appearing on one side only is
# exactly the case this has to notice: an unlisted tag falls through to the safe branch
# and the row is kept, which is the pre-D268 behaviour.
_VP_STRUCTURE_TAGS = frozenset(
    {
        "poc", "vah", "val", "hvn", "naked_poc",
        "session_high", "session_low",
        "prior_poc", "prior_vah", "prior_val", "prior_high", "prior_low",
    }
)


def _is_vp_restatement(row: dict, tags: tuple[str, ...] | None) -> bool:
    """Is this ranked row the volume profile said a second time, on a coarser grid?

    `clustering._structure_dict` publishes a bare structure row for every VP tag that
    has no resting level under it, at the price ROUNDED ONTO THE HEATMAP BIN. Block 2
    of the catalogue then publishes the same structures at the profile's own prices.
    Until D268 the two grids were one grid, so those were the same price and
    `_usable_magnets` collapsed the pair at one tick. The profile is now 2x to 4x finer,
    so the rounded row sits up to half a heatmap bin away (1.00 GC, 2.00 ES, 7.50 NQ)
    and the pair survives as two magnets standing for one piece of evidence, which lets
    `H9_TARGET_UNSOURCED` source a target twice over.

    Two rows are deliberately not restatements and this returns False for both. A
    `confluence` row is a real resting level that a VP tag landed on, so it carries book
    evidence the VP magnet does not. And a row whose tags are not ALL VP tags stands for
    something block 2 never emits (a historical high or low, through `extra_candidates`),
    so dropping it would lose the level outright.

    Tier is NOT checked here, because the only caller is already inside the tier-C
    branch. A tier A or B row is exempt for a reason of its own, that it has a matched
    block and a placement price, and that exemption lives in the caller's dispatch where
    a mutation can find it.
    """
    if row.get("level_type") != "structure":
        return False
    return bool(tags) and all(t in _VP_STRUCTURE_TAGS for t in tags)


def _fresh_wall_strikes(ctx: dict) -> tuple[tuple[float, str], ...]:
    """The gamma walls a ranked level may be annotated against, with their tags.

    Deliberately the same gate block 3 uses to build the wall magnets themselves:
    a stale or partial chain must not be able to mark a book level through a side
    door that the walls are barred from walking through.
    """
    options = ctx.get("options")
    if not isinstance(options, dict) or not _options_fresh(ctx):
        return ()
    walls: list[tuple[float, str]] = []
    for key, tag in (("call_wall_strike", "call_wall"), ("put_wall_strike", "put_wall")):
        strike = _as_float(options.get(key))
        if strike is not None and strike > 0:
            walls.append((strike, tag))
    return tuple(walls)


def _wall_at_row(
    centre: float,
    row: dict,
    walls: tuple[tuple[float, str], ...],
    params: ConstructionParams,
) -> str | None:
    """Which wall, if any, sits inside this ranked row's OWN bin (OPT.2).

    Half the row's bin width, NOT ``target_match_ticks``. That parameter is a
    single tick where a grid bin is twenty of them on GC, so matching on it would
    put a wall inside the tolerance about one time in twenty and ship an
    annotation that is correct and invisible. Same half-bin rule the grid itself
    matches a far stack on.

    A row carrying no width of its own falls back to the product's grid width,
    which is what ``level_grid_ticks`` is validated equal to at ``:207``.
    """
    if not walls:
        return None
    width = row.get("zone_width_ticks")
    if not isinstance(width, (int, float)) or width <= 0:
        width = params.entry_anchor_max_ticks
    half = width * params.tick / 2
    for strike, tag in walls:
        if abs(strike - centre) <= half + 1e-9:
            return tag
    return None


def _build_catalogue(ctx: dict, params: ConstructionParams) -> tuple[CanonicalMagnet, ...]:
    magnets: list[CanonicalMagnet] = []
    walls = _fresh_wall_strikes(ctx)

    # 1. Ranked heatmap rows: A/B canonical price = placement_price (required);
    #    C canonical price = price_zone.
    for row in ctx.get("heatmap_targets_ranked") or []:
        if not isinstance(row, dict):
            continue
        tier = row.get("tier")
        zone = _as_float(row.get("price_zone"))
        placement = _as_float(row.get("placement_price"))
        tags = tuple(str(t) for t in (row.get("sources") or [])) or None
        if tier in ("A", "B"):
            if placement is None:
                # Raw/unranked A/B row cannot masquerade as A/B (§1.6).
                continue
            price = placement
        elif tier == "C":
            if zone is None:
                continue
            # Skipped BEFORE the magnet is built, not deduped after: the two prices are
            # further apart than any tolerance the dedupe can carry without collapsing
            # genuinely distinct levels.
            if _is_vp_restatement(row, tags):
                continue
            price = zone
        else:
            continue
        # OPT.2 route 1: a level standing where the gamma is gets the annotation
        # HERE, on the magnet, and nowhere else. `heatmap_targets_ranked` is the
        # liquidity specialist's own payload and ("liquidity", "OPT") is a
        # declared gap cell in the cross-indicator matrix, so writing the wall
        # back into the row would pass every gate in the repo while breaking the
        # exact contract the gap cell exists to hold.
        #
        # Appended AFTER `_is_vp_restatement` has run, never before: that guard
        # asks whether the tags are ALL volume-profile tags, so a wall tag put in
        # front of it would flip a skipped row into a kept one and quietly add a
        # magnet standing for evidence that is already in the catalogue.
        #
        # `confluence` and not merely the tag, because nothing reads a magnet's
        # `source_tags` and a tag alone would be inert. Confluence is the second
        # key in both magnet sorts, so it is what stops a defended level at the
        # put wall and one in open space scoring identically.
        wall_tag = _wall_at_row(zone if zone is not None else price, row, walls, params)
        if wall_tag is not None:
            tags = (tags or ()) + (wall_tag,)
        magnets.append(
            CanonicalMagnet(
                price=price,
                tier=tier,
                source="ranked",
                confluence=bool(row.get("confluence")) or wall_tag is not None,
                qualifies_t1=(bool(row.get("qualifies_t1")) if "qualifies_t1" in row else None),
                source_tags=tags,
                raw_price=zone,
                placement_price=placement,
                origin="ranked",
            )
        )

    # 2. Volume-profile Tier-C structure magnets.
    vp = ctx.get("volume_profile") or {}
    for source, value in (
        ("poc", vp.get("poc")),
        ("developing_poc", vp.get("developing_poc")),
        ("vah", vp.get("value_area_high")),
        ("val", vp.get("value_area_low")),
        ("developing_vah", vp.get("developing_value_area_high")),
        ("developing_val", vp.get("developing_value_area_low")),
        ("session_high", vp.get("session_high")),
        ("session_low", vp.get("session_low")),
    ):
        price = _as_float(value)
        if price is not None:
            magnets.append(_vp_magnet(price, source))
    for hvn in vp.get("high_volume_nodes") or []:
        price = _as_float(hvn.get("price")) if isinstance(hvn, dict) else None
        if price is not None:
            magnets.append(_vp_magnet(price, "hvn"))
    prior = vp.get("prior_day")
    if isinstance(prior, dict):
        for source, key in (
            ("prior_poc", "poc"),
            ("prior_vah", "value_area_high"),
            ("prior_val", "value_area_low"),
            ("prior_high", "session_high"),
            ("prior_low", "session_low"),
        ):
            price = _as_float(prior.get(key))
            if price is not None:
                magnets.append(_vp_magnet(price, source))
    for poc in vp.get("naked_prior_pocs") or []:
        price = _as_float(poc.get("price")) if isinstance(poc, dict) else None
        if price is not None:
            magnets.append(_vp_magnet(price, "naked_poc"))

    # 3. Fresh options walls (Tier C), only when coverage is complete. Same
    #    `walls` the annotation above read, so the level marked as standing at a
    #    wall and the wall magnet it stands at cannot come from different sets.
    for strike, tag in walls:
        magnets.append(_wall_magnet(strike, tag, params, is_call=(tag == "call_wall")))

    return tuple(magnets)


def _vp_magnet(price: float, source: str) -> CanonicalMagnet:
    return CanonicalMagnet(
        price=price,
        tier="C",
        source=source,
        confluence=False,
        qualifies_t1=None,
        source_tags=None,
        raw_price=price,
        placement_price=None,
        origin="vp",
    )


def _wall_magnet(strike: float, source: str, params: ConstructionParams, *, is_call: bool) -> CanonicalMagnet:
    # LONG call-wall target = wall minus normal front-run ticks; SHORT put-wall
    # target = wall plus normal front-run ticks (§1.6).
    if is_call:
        price = strike - params.front_run_ticks * params.tick
    else:
        price = strike + params.front_run_ticks * params.tick
    return CanonicalMagnet(
        price=price,
        tier="C",
        source=source,
        confluence=False,
        qualifies_t1=None,
        source_tags=None,
        raw_price=strike,
        placement_price=price,
        origin="options",
    )


def _options_fresh(ctx: dict) -> bool:
    meta = ctx.get("_freshness_meta")
    if not isinstance(meta, dict):
        return False
    opts = meta.get("options")
    return isinstance(opts, dict) and opts.get("coverage_complete") is True


_TIER_RANK = {"A": 0, "B": 1, "C": 2, None: 3}
_ORIGIN_RANK = {"ranked": 0, "vp": 1, "options": 2}


def _usable_magnets(
    catalogue: tuple[CanonicalMagnet, ...],
    entry: float,
    direction: str,
    params: ConstructionParams,
) -> list[CanonicalMagnet]:
    """Direction-filter strictly beyond entry, then dedupe within one tick.

    Dedupe preference: A > B > C, then confluence True, then source order
    (ranked, vp, options). Returns the surviving magnets sorted by signed path
    distance ascending (nearest first).
    """
    beyond = [m for m in catalogue if _signed_distance(direction, m.price, entry) > 1e-9]
    ordered = sorted(
        beyond,
        key=lambda m: (
            _TIER_RANK.get(m.tier, 3),
            0 if m.confluence else 1,
            _ORIGIN_RANK.get(m.origin, 3),
            _signed_distance(direction, m.price, entry),
        ),
    )
    tol = params.target_match_ticks * params.tick
    kept: list[CanonicalMagnet] = []
    for m in ordered:
        if any(abs(m.price - k.price) <= tol + 1e-9 for k in kept):
            continue
        kept.append(m)
    kept.sort(key=lambda m: _signed_distance(direction, m.price, entry))
    return kept


# ── Menu suggestions (§1.5) ──────────────────────────────────────────────────


def _mandatory_story_magnet(
    recipe_id: str,
    direction: str,
    entry: float,
    story: str,
    usable: list[CanonicalMagnet],
    params: ConstructionParams,
    farthest_signed: float | None,
) -> CanonicalMagnet | None:
    """The recipe's mandatory story magnet, or None when none is required.

    ``farthest_signed`` bounds the path for the post-parse recompute; when None
    (menu-time provisional) only the near bound (>1 tick) and the VP-edge T1
    floor apply.
    """
    def in_path(m: CanonicalMagnet) -> bool:
        d = _signed_distance(direction, m.price, entry)
        if d <= 1 * params.tick:
            return False
        if farthest_signed is not None and d > farthest_signed + 1e-9:
            return False
        return True

    poc = _first(m for m in usable if _magnet_kind(m.source) == "POC" and in_path(m))
    same_dir_edge_kind = "VAH" if direction == "LONG" else "VAL"
    va_edge = _first(
        m for m in usable if _magnet_kind(m.source) == same_dir_edge_kind and in_path(m)
    )
    first_value = _first(
        m for m in usable if _magnet_kind(m.source) in ("POC", "VAH", "VAL") and in_path(m)
    )

    if recipe_id == RECIPE_VP_EDGE:
        # §1.5: "POC is mandatory when it lies in direction, meets T1 floor, and is
        # not beyond the farthest proposed target." The mandate attaches to ANY POC
        # satisfying all three, so a nearer POC that fails the T1 floor must not
        # mask a farther qualifying one — scan nearest-first for the first POC that
        # SATISFIES, rather than testing only the nearest.
        return _first(
            m for m in usable
            if _magnet_kind(m.source) == "POC"
            and in_path(m)
            and (abs(m.price - entry) / params.tick if params.tick else 0.0)
            >= params.min_t1_ticks
        )
    if recipe_id in (RECIPE_S3, RECIPE_S1):
        if story == "VALUE_EDGE":
            return poc
        if story == "POC":
            return va_edge
        return None  # DEFENDED_LEVEL: no extra mandatory magnet
    if recipe_id == RECIPE_ABSORPTION_HELD:
        return first_value
    return None  # continuation recipes


def _first(iterable):
    for item in iterable:
        return item
    return None


def _menu_suggestions(
    recipe_id: str,
    direction: str,
    entry: float,
    story: str,
    catalogue: tuple[CanonicalMagnet, ...],
    params: ConstructionParams,
) -> tuple[float, ...]:
    """Up to five nearest positive-distance magnets from the entry, with the
    mandatory story magnet forced into slot five when eligible (§1.5).

    The origin is the candidate's ``entry_reference``, matching §1.5's "strictly
    beyond entry" and the post-parse recompute in ``_assess_targets``, which
    filters from the DECLARED entry. Sourcing it from the anchor instead offers
    a fade magnets between the live price and its poke extreme, which is behind
    the entry it would be traded from.
    """
    usable = _usable_magnets(catalogue, entry, direction, params)
    prices = [m.price for m in usable[: params.rendered_suggestions_max]]
    mandatory = _mandatory_story_magnet(
        recipe_id, direction, entry, story, usable, params, farthest_signed=None,
    )
    if mandatory is not None and mandatory.price not in prices:
        if len(prices) >= params.rendered_suggestions_max:
            prices[-1] = mandatory.price
        else:
            prices.append(mandatory.price)
        prices = sorted(set(prices), key=lambda p: _signed_distance(direction, p, entry))
    return tuple(prices)


# ── Void geometry (§1.7) ─────────────────────────────────────────────────────


def _void_geometry(ctx: dict) -> tuple[tuple[float, ...], tuple[float, ...]]:
    """Return (sorted accepted peaks {POC + HVN}, sorted LVN point prices)."""
    vp = ctx.get("volume_profile") or {}
    peaks: list[float] = []
    poc = _as_float(vp.get("poc"))
    if poc is not None:
        peaks.append(poc)
    for hvn in vp.get("high_volume_nodes") or []:
        price = _as_float(hvn.get("price")) if isinstance(hvn, dict) else None
        if price is not None:
            peaks.append(price)
    lvns: list[float] = []
    for lvn in vp.get("low_volume_nodes") or []:
        price = _as_float(lvn.get("price")) if isinstance(lvn, dict) else None
        if price is not None:
            lvns.append(price)
    return tuple(sorted(peaks)), tuple(sorted(lvns))


def _bounded_void(lvn: float, peaks: tuple[float, ...]) -> tuple[float, float] | None:
    """Immediately adjacent lower/upper peaks bounding ``lvn``, or None."""
    lower = None
    upper = None
    for p in peaks:
        if p < lvn:
            lower = p
        elif p > lvn and upper is None:
            upper = p
    if lower is None or upper is None:
        return None
    return (lower, upper)


def _assess_void(
    entry: float,
    stop: float,
    direction: str,
    peaks: tuple[float, ...],
    lvns: tuple[float, ...],
    params: ConstructionParams,
) -> tuple[str, list[tuple[float, float]]]:
    """(void_status, intersected_boundable_intervals) for the entry->stop segment.

    §1.7 evaluates "every known interval intersected by the segment from anchor to
    proposed stop", written when the anchor WAS where the trade lives; the origin
    here is the candidate's ``entry_reference``, which is that same number for
    every recipe but the Q1-anchored fade. The unit of intersection is the
    INTERVAL (the valley bounded by its adjacent peaks), not the LVN point: a
    void whose LVN sits outside the
    segment still straddles it whenever its bounding peaks do, and the stop must
    clear it. An LVN with no bounding peak pair has no interval, so its only
    geometry is its own point — it can merely SKIP, never pass or fail.
    """
    if not lvns:
        return ("NO_VOID", [])
    lo, hi = (entry, stop) if entry <= stop else (stop, entry)
    intersected: list[tuple[float, float]] = []
    unboundable_on_segment = False
    for p in lvns:
        interval = _bounded_void(p, peaks)
        if interval is None:
            if lo - 1e-9 <= p <= hi + 1e-9:
                unboundable_on_segment = True
            continue
        lower, upper = interval
        if lower <= hi + 1e-9 and upper >= lo - 1e-9:
            intersected.append(interval)
    if not intersected:
        if unboundable_on_segment:
            return ("SKIPPED_NO_VOID_GEOMETRY", [])
        return ("NO_VOID", [])
    buffer = params.stop_buffer_ticks * params.tick
    for lower, upper in intersected:
        if direction == "LONG":
            if stop > (lower - buffer) + 1e-9:  # stop not at/below lower_peak - buffer
                return ("H7_STOP_INSIDE_VOID", intersected)
        else:
            if stop < (upper + buffer) - 1e-9:  # stop not at/above upper_peak + buffer
                return ("H7_STOP_INSIDE_VOID", intersected)
    return ("PASS", intersected)


# ── Stop-hunt (§1.8 H8) ──────────────────────────────────────────────────────


def _assess_stop_hunt(
    entry: float,
    stop: float,
    direction: str,
    menu: ConstructionMenu,
    params: ConstructionParams,
) -> str:
    """H8: FAIL only when BOTH a stop-side persistent heatmap magnet near entry
    AND a role-coherent verified COB block strictly beyond the stop exist."""
    entry_reach = params.stop_hunt_entry_ticks * params.tick
    part_a = False
    for price_zone, persistence in menu.stop_hunt_keys:
        if persistence < params.absorption_persistence_min:
            continue
        stop_side = (price_zone < entry) if direction == "LONG" else (price_zone > entry)
        if not stop_side:
            continue
        if abs(price_zone - entry) <= entry_reach + 1e-9:
            part_a = True
            break
    if not part_a:
        return "PASS"

    beyond_reach = params.stop_hunt_beyond_ticks * params.tick
    want_side = params.cob_bid_label if direction == "LONG" else params.cob_ask_label
    for price, side, size, age_s, far_unverified in menu.cob_blocks:
        if far_unverified is not False:
            continue
        if age_s is None or age_s < params.block_min_age_s:
            continue
        if size is None or size < params.block_min_size:
            continue
        if side != want_side:
            continue
        beyond_stop = (price < stop) if direction == "LONG" else (price > stop)
        if not beyond_stop:  # a block between entry and stop is defense, not a hunt
            continue
        if abs(price - stop) <= beyond_reach + 1e-9:
            return "H8_STOP_HUNT_MAGNET"
    return "PASS"


# ── Target sourcing (§1.6 / §1.8 H9) ─────────────────────────────────────────


def _best_match(target_price: float, usable: list[CanonicalMagnet], params: ConstructionParams):
    tol = params.target_match_ticks * params.tick
    matches = [m for m in usable if abs(m.price - target_price) <= tol + 1e-9]
    if not matches:
        return None
    return sorted(
        matches,
        key=lambda m: (
            _TIER_RANK.get(m.tier, 3),
            0 if m.confluence else 1,
            _ORIGIN_RANK.get(m.origin, 3),
            abs(m.price - target_price),
        ),
    )[0]


def _raw_ab_or_wall_near(target_price: float, catalogue, params: ConstructionParams) -> bool:
    """True when a target sits at an A/B block's raw price or a wall strike but
    not its front-run placement — i.e., it should have been front-run."""
    tol = params.target_match_ticks * params.tick
    for m in catalogue:
        raw = m.raw_price
        if raw is None or m.placement_price is None:
            continue
        if abs(raw - m.placement_price) <= tol + 1e-9:
            continue  # no meaningful front-run offset
        if abs(raw - target_price) <= tol + 1e-9 and abs(m.placement_price - target_price) > tol + 1e-9:
            return True
    return False


def _assess_targets(
    signal_targets: list,
    entry: float,
    direction: str,
    menu: ConstructionMenu,
    params: ConstructionParams,
) -> tuple[str, list[dict]]:
    usable = _usable_magnets(menu.catalogue, entry, direction, params)
    tol = params.target_match_ticks * params.tick
    matches: list[dict] = []
    # §1.8 H9: "two targets resolve to one magnet" -> H9_DUPLICATE_MAGNET. The test
    # is magnet IDENTITY, not target-price proximity: two targets can sit more than
    # a match-tick apart from each other and still resolve to the same magnet.
    # ``_usable_magnets`` has already deduped the catalogue, so each surviving
    # magnet is a distinct instance and ``is`` identifies it exactly.
    used_magnets: list[CanonicalMagnet] = []
    status = "PASS"
    duplicate = False
    unsourced = False
    not_front_run = False
    ranking_unavailable = False

    for idx, t in enumerate(signal_targets):
        if not isinstance(t, dict):
            continue
        price = _as_float(t.get("price"))
        declared_tier = t.get("tier")
        record = {
            "index": idx,
            "price": price,
            "declared_tier": declared_tier,
            "matched": False,
            "matched_source": None,
            "matched_tier": None,
            "matched_raw_price": None,
            "matched_placement_price": None,
            "matched_qualifies_t1": None,
        }
        if price is None:
            unsourced = True
            matches.append(record)
            continue
        magnet = _best_match(price, usable, params)
        if magnet is None:
            if _raw_ab_or_wall_near(price, menu.catalogue, params):
                not_front_run = True
            elif declared_tier in ("A", "B"):
                # An A/B-annotated target with no ranked placement metadata nearby.
                ranking_unavailable = True
            else:
                unsourced = True
            matches.append(record)
            continue
        record.update(
            matched=True,
            matched_source=magnet.source,
            matched_tier=magnet.tier,
            matched_raw_price=magnet.raw_price,
            matched_placement_price=magnet.placement_price,
            matched_qualifies_t1=magnet.qualifies_t1,
        )
        # A/B target must sit at the placement (front-run) price.
        if magnet.tier in ("A", "B") and magnet.placement_price is not None:
            if abs(price - magnet.placement_price) > tol + 1e-9:
                not_front_run = True
        # An A/B-annotated target whose match lacks placement metadata.
        if declared_tier in ("A", "B") and magnet.placement_price is None:
            ranking_unavailable = True
        if any(magnet is used for used in used_magnets):
            duplicate = True
        used_magnets.append(magnet)
        matches.append(record)

    if unsourced:
        status = "H9_TARGET_UNSOURCED"
    elif not_front_run:
        status = "H9_TARGET_NOT_FRONT_RUN"
    elif duplicate:
        status = "H9_DUPLICATE_MAGNET"
    elif ranking_unavailable:
        status = "H9_RANKING_UNAVAILABLE"
    return status, matches


# ── Public API ───────────────────────────────────────────────────────────────


def build_construction_menu(
    ctx: dict, now: datetime, params: ConstructionParams
) -> ConstructionMenu:
    """Build the deterministic construction menu from fresh machine events.

    Never raises; a missing live reference yields ``MENU_DATA_UNAVAILABLE`` with
    no offered candidates.
    """
    try:
        return _build_construction_menu(ctx, now, params)
    except Exception:  # pragma: no cover - totality guard
        logger.debug("build_construction_menu failed", exc_info=True)
        return ConstructionMenu(status="MENU_DATA_UNAVAILABLE", live_reference=None)


def _build_construction_menu(
    ctx: dict, now: datetime, params: ConstructionParams
) -> ConstructionMenu:
    if not isinstance(ctx, dict):
        return ConstructionMenu(status="MENU_DATA_UNAVAILABLE", live_reference=None)
    live_reference = _resolve_live_reference(ctx, params)
    peaks, lvns = _void_geometry(ctx)
    stop_hunt_keys = _stop_hunt_keys(ctx)
    cob_blocks = _cob_blocks(ctx, params)
    catalogue = _build_catalogue(ctx, params)
    if live_reference is None:
        return ConstructionMenu(
            status="MENU_DATA_UNAVAILABLE",
            live_reference=None,
            catalogue=catalogue,
            void_peaks=peaks,
            void_lvns=lvns,
            stop_hunt_keys=stop_hunt_keys,
            cob_blocks=cob_blocks,
        )

    candidates = _collect_candidates(ctx, now, params, live_reference, catalogue)

    # Offer at most three per derived direction; the cap is applied per direction
    # so an opposite-direction event is never pruned by same-direction volume.
    offered: list[MachineRecipeCandidate] = []
    for direction in ("LONG", "SHORT"):
        same = [c for c in candidates if c.direction == direction]
        same.sort(
            key=lambda c: (
                abs(c.anchor_price - live_reference),
                c.age_seconds,
                c.priority,
            )
        )
        offered.extend(same[: params.menu_max_per_direction])

    return ConstructionMenu(
        status="MENU_OK",
        live_reference=live_reference,
        candidates=tuple(candidates),
        offered=tuple(offered),
        catalogue=catalogue,
        void_peaks=peaks,
        void_lvns=lvns,
        stop_hunt_keys=stop_hunt_keys,
        cob_blocks=cob_blocks,
    )


def locked_construction_params(product: str) -> ConstructionParams | None:
    """Build ``ConstructionParams`` straight from ``LOCKED_PRODUCT_PARAMS``.

    Unlike :func:`construction_params_for_product` this validates nothing
    against the runtime ProductSpec/HeatmapConfig: it is the locked table and
    nothing else. It exists so mechanical price geometry (Phase 3) can obtain
    the product's tick / buffer / cap / min-T1 values WITHOUT being coupled to
    whether ``features.archetype_construction`` happens to be legacy: a stop is
    required on every directional signal, in every mode. Returns ``None`` for an
    unknown product rather than falling back to GC.
    """
    locked = LOCKED_PRODUCT_PARAMS.get(product)
    if locked is None:
        return None
    return ConstructionParams(product=product, **locked)


def structural_levels(ctx: dict, params: ConstructionParams) -> tuple[float, ...]:
    """Canonical structural price levels available to anchor a stop. Never raises.

    Sourced from the same catalogue the construction menu targets off
    (:func:`_build_catalogue`): ranked heatmap rows, volume-profile POC / value
    edges / session + prior-day extremes / HVNs / naked POCs, and fresh options
    walls. The RAW level is returned, not the front-run-adjusted placement
    price: a placement is pulled *toward* entry so a target stalls in front of
    the wall, which is exactly the wrong side for a stop.
    """
    try:
        out: list[float] = []
        for magnet in _build_catalogue(ctx if isinstance(ctx, dict) else {}, params):
            level = _as_float(magnet.raw_price)
            if level is None:
                level = _as_float(magnet.price)
            if level is not None and level > 0:
                out.append(level)
        return tuple(out)
    except Exception:  # pragma: no cover - totality guard
        logger.debug("structural_levels failed", exc_info=True)
        return ()


def _stop_hunt_keys(ctx: dict) -> tuple[tuple[float, float], ...]:
    keys: list[tuple[float, float]] = []
    for lv in ctx.get("heatmap_key_levels") or []:
        if not isinstance(lv, dict):
            continue
        zone = _as_float(lv.get("price_zone"))
        persistence = _as_float(lv.get("persistence_pct"))
        if zone is None or persistence is None:
            continue
        keys.append((zone, persistence))
    return tuple(keys)


def _cob_blocks(ctx: dict, params: ConstructionParams) -> tuple[tuple, ...]:
    blocks: list[tuple] = []
    for b in ctx.get("cob_blocks") or []:
        if not isinstance(b, dict):
            continue
        price = _as_float(b.get(params.cob_price_key))
        if price is None:
            continue
        blocks.append(
            (
                price,
                b.get(params.cob_side_key),
                _as_float(b.get(params.cob_size_key)),
                _as_float(b.get(params.cob_age_key)),
                b.get(params.cob_far_unverified_key),
            )
        )
    return tuple(blocks)


def assess_construction(
    signal: dict,
    menu: ConstructionMenu,
    live_price: float | None,
    params: ConstructionParams,
    *,
    require_declaration: bool,
) -> ConstructionAssessment:
    """Assess a parsed signal against the menu; never raises.

    Produces the H5-H11 primitive statuses and the P3/P4 penalties. This is an
    input adapter — it decides nothing.
    """
    try:
        return _assess_construction(signal, menu, live_price, params, require_declaration)
    except Exception:  # pragma: no cover - totality guard
        logger.debug("assess_construction failed", exc_info=True)
        return ConstructionAssessment(
            menu_status=getattr(menu, "status", "MENU_DATA_UNAVAILABLE"),
            recipe_status="H5_NO_RECIPE",
        )


def _assess_construction(
    signal: dict,
    menu: ConstructionMenu,
    live_price: float | None,
    params: ConstructionParams,
    require_declaration: bool,
) -> ConstructionAssessment:
    signal = signal if isinstance(signal, dict) else {}
    side = signal.get("signal_type")
    direction = side if side in ("LONG", "SHORT") else None
    entry = _as_float(signal.get("entry_price"))
    stop = _as_float(signal.get("stop_loss"))
    targets = signal.get("targets") if isinstance(signal.get("targets"), list) else []
    live = _as_float(live_price)

    declaration = parse_construction_declaration(signal.get("raw_response"))

    # ── H5: recipe selection ────────────────────────────────────────────────
    recipe_status, selected = _select_recipe(
        menu, direction, entry, live, declaration, require_declaration, params,
    )

    target_count = len(targets)
    risk_ticks = None
    if entry is not None and stop is not None and params.tick:
        risk_ticks = abs(entry - stop) / params.tick
    low_stop_too_wide = bool(risk_ticks is not None and risk_ticks > params.low_risk_cap_ticks)

    assessment_kwargs: dict = {
        "menu_status": menu.status,
        "recipe_status": recipe_status,
        "target_count": target_count,
        "risk_ticks": risk_ticks,
        "low_stop_too_wide": low_stop_too_wide,
        "declaration": declaration,
        "declaration_present": declaration is not None,
    }
    if selected is not None:
        assessment_kwargs.update(
            selected_recipe_id=selected.recipe_id,
            selected_direction=selected.direction,
            selected_anchor=selected.anchor_price,
            selected_scenario=selected.scenario,
            selected_story=selected.story_label,
            selected_origin=selected.origin,
        )

    # ── H6 stop anchor ──────────────────────────────────────────────────────
    # A data-unavailable recipe has no trustworthy stop reference (§1.5: "Do not
    # fall back to the level and falsely claim the stop is beyond the trap"), so
    # H6/H7 stay SKIPPED rather than scoring a boundary off the anchor.
    stop_assessable = selected is not None and stop is not None and not selected.data_unavailable
    stop_status = "SKIPPED"
    stop_boundary = None
    if stop_assessable:
        stop_boundary = _away(
            selected.direction, selected.stop_reference, params.stop_buffer_ticks, params.tick
        )
        if selected.direction == "LONG":
            fail = stop > stop_boundary + 1e-9
        else:
            fail = stop < stop_boundary - 1e-9
        stop_status = "H6_STOP_NOT_BEHIND_ANCHOR" if fail else "PASS"

    # ── H7 void ─────────────────────────────────────────────────────────────
    # From the candidate's entry reference, not its anchor: §1.7's segment is the
    # stretch price covers on its way to the stop. The two are the same number
    # for every recipe whose anchor is where the trade lives.
    void_status = "SKIPPED"
    if stop_assessable:
        void_status, _ = _assess_void(
            selected.entry_reference, stop, selected.direction,
            menu.void_peaks, menu.void_lvns, params,
        )

    # ── H8 stop-hunt ────────────────────────────────────────────────────────
    stop_hunt_status = "SKIPPED"
    if direction is not None and entry is not None and stop is not None:
        stop_hunt_status = _assess_stop_hunt(entry, stop, direction, menu, params)

    # ── H9 targets ──────────────────────────────────────────────────────────
    target_status = "SKIPPED"
    target_matches: list[dict] = []
    if direction is not None and entry is not None:
        target_status, target_matches = _assess_targets(
            targets, entry, direction, menu, params,
        )

    # ── H10 T1 ──────────────────────────────────────────────────────────────
    t1_status = "SKIPPED"
    if direction is not None and entry is not None and targets:
        t1_status = _assess_t1(targets, entry, target_matches, params)

    # ── H11 story magnet (tier-based ladder counts are Commit 2) ────────────
    story_magnet_status = "SKIPPED"
    story_magnet_price = None
    if selected is not None and entry is not None:
        story_magnet_status, story_magnet_price = _assess_story_magnet(
            selected, entry, targets, target_matches, menu, params,
        )

    # ── P3 / P4 penalties ───────────────────────────────────────────────────
    p3 = _p3(selected, stop, stop_status, void_status, menu, params)
    p4 = _p4(direction, entry, targets, target_matches, menu, params)

    return ConstructionAssessment(
        stop_status=stop_status,
        stop_boundary=stop_boundary,
        void_status=void_status,
        stop_hunt_status=stop_hunt_status,
        target_status=target_status,
        t1_status=t1_status,
        story_magnet_status=story_magnet_status,
        story_magnet_price=story_magnet_price,
        target_matches=tuple(target_matches),
        p3=p3,
        p4=p4,
        **assessment_kwargs,
    )


def _select_recipe(
    menu: ConstructionMenu,
    direction: str | None,
    entry: float | None,
    live: float | None,
    declaration: dict | None,
    require_declaration: bool,
    params: ConstructionParams,
):
    if menu.status == "MENU_DATA_UNAVAILABLE":
        return "H5_RECIPE_DATA_UNAVAILABLE", None
    if entry is None:
        return "H5_NO_RECIPE", None
    grid_reach = params.entry_anchor_max_ticks * params.tick
    eligible = [
        c for c in menu.offered
        if abs(entry - c.anchor_price) <= grid_reach + 1e-9
    ]
    if not eligible:
        return "H5_NO_RECIPE", None
    eligible.sort(
        key=lambda c: (
            abs(entry - c.anchor_price) / params.tick if params.tick else 0.0,
            c.age_seconds,
            c.priority,
        )
    )
    selected = eligible[0]

    # §1.5: the selected recipe's own data is incomplete (S3 with no observed
    # extreme). No substitution of a lower-priority "more convenient" event is
    # permitted (§1.4), so this reports rather than re-selects.
    if selected.data_unavailable:
        return "H5_RECIPE_DATA_UNAVAILABLE", selected

    if direction is None or selected.direction != direction:
        return "H5_RECIPE_DIRECTION", selected

    slop = params.topology_slop_ticks * params.tick
    if abs(entry - selected.anchor_price) > grid_reach + 1e-9:
        return "H5_ENTRY_TOPOLOGY", selected
    if selected.direction == "LONG":
        if entry < selected.anchor_price - slop - 1e-9:
            return "H5_ENTRY_TOPOLOGY", selected
    else:
        if entry > selected.anchor_price + slop + 1e-9:
            return "H5_ENTRY_TOPOLOGY", selected

    tolerance = params.entry_live_tolerance_ticks * params.tick
    if live is None or abs(entry - live) > tolerance + 1e-9:
        return "H5_ENTRY_NOT_LIVE", selected

    if require_declaration:
        if declaration is None:
            return "H5_DECLARATION_MISMATCH", selected
        if declaration.get("recipe_id") != selected.recipe_id:
            return "H5_DECLARATION_MISMATCH", selected
        declared_anchor = _as_float(declaration.get("anchor"))
        if declared_anchor is None or abs(declared_anchor - selected.anchor_price) > params.tick + 1e-9:
            return "H5_DECLARATION_MISMATCH", selected

    return "PASS", selected


def _assess_t1(targets, entry, target_matches, params: ConstructionParams) -> str:
    t1 = targets[0] if targets else None
    if not isinstance(t1, dict):
        return "H10_T1_TOO_NEAR"
    price = _as_float(t1.get("price"))
    if price is None or not params.tick:
        return "H10_T1_TOO_NEAR"
    if abs(price - entry) / params.tick < params.min_t1_ticks:
        return "H10_T1_TOO_NEAR"
    first = target_matches[0] if target_matches else None
    if isinstance(first, dict) and first.get("matched_tier") in ("A", "B"):
        # An A/B T1 row must additionally carry qualifies_t1 is True (§1.8 H10).
        if first.get("matched_qualifies_t1") is not True:
            return "H10_T1_TOO_NEAR"
    return "PASS"


def _assess_story_magnet(
    selected: MachineRecipeCandidate,
    entry: float,
    targets: list,
    target_matches: list[dict],
    menu: ConstructionMenu,
    params: ConstructionParams,
) -> tuple[str, float | None]:
    usable = _usable_magnets(menu.catalogue, entry, selected.direction, params)
    farthest_signed = _farthest_target_signed(targets, entry, selected.direction, params)
    mandatory = _mandatory_story_magnet(
        selected.recipe_id, selected.direction, entry, selected.story_label,
        usable, params, farthest_signed,
    )
    if mandatory is None:
        return "PASS", None
    tol = params.target_match_ticks * params.tick
    covered = any(
        _as_float(t.get("price")) is not None
        and abs(_as_float(t.get("price")) - mandatory.price) <= tol + 1e-9
        for t in targets if isinstance(t, dict)
    )
    if covered:
        return "PASS", mandatory.price
    return "H11_STORY_MAGNET_OMITTED", mandatory.price


def _farthest_target_signed(targets, entry, direction, params: ConstructionParams) -> float | None:
    signed = []
    for t in targets:
        if not isinstance(t, dict):
            continue
        price = _as_float(t.get("price"))
        if price is None:
            continue
        signed.append(_signed_distance(direction, price, entry))
    positive = [d for d in signed if d > 1e-9]
    return max(positive) if positive else None


def _p3(
    selected: MachineRecipeCandidate | None,
    stop: float | None,
    stop_status: str,
    void_status: str,
    menu: ConstructionMenu,
    params: ConstructionParams,
) -> float | None:
    # §1.9 P3_NOT_ASSESSABLE (operator ruling 2026-07-17, closes Commit-1 review
    # F7): -1.0 applies ONLY to an ASSESSED-and-invalid stop — an H6 FAIL
    # (H6_STOP_NOT_BEHIND_ANCHOR) or H7_STOP_INSIDE_VOID.
    if stop_status == "H6_STOP_NOT_BEHIND_ANCHOR" or void_status == "H7_STOP_INSIDE_VOID":
        return -1.0
    # Unmeasurable stop quality is NOT_ASSESSABLE — return None (never 0.0 or -1.0)
    # so the §1.2 counterfactual_net simply carries no P3 term. This covers: no
    # recipe selected (any H5 failure — selected is None, or a data-unavailable
    # recipe whose stop rows SKIP), no numeric stop, and H6/H7 SKIPPED (both hold
    # the literal "SKIPPED" exactly when the stop is not assessable). Note
    # SKIPPED_NO_VOID_GEOMETRY is NOT this case: with H6 PASS the basic boundary is
    # known, so the stop is still graded below.
    if selected is None or stop is None or stop_status == "SKIPPED" or void_status == "SKIPPED":
        return None
    # ``required`` = the basic boundary extended outward through every known
    # intersected void interval.
    required = _away(selected.direction, selected.stop_reference, params.stop_buffer_ticks, params.tick)
    # Recorded rather than tested. Two families reach here with
    # ``entry_reference != stop_reference``: the Q1 fade (entry live, stop the
    # excursion extreme) and S3 (entry the anchor, stop ``break_extreme_price``).
    # Scanning from ``entry_reference`` rather than from ``stop_reference``
    # lengthens the scanned segment, so the question is whether the extra length
    # can move ``max``. It cannot whenever the stop is beyond its own reference,
    # and the guard above already forces that: this line is reached only with
    # ``stop_status == "PASS"``, since H6 FAIL returned -1.0 and SKIPPED returned
    # None. PASS means ``stop`` is at least one buffer beyond ``stop_reference``,
    # so for a SHORT every added interval has ``upper < stop_reference`` and
    # therefore ``upper + buffer <= required`` already; mirrored for a LONG.
    #
    # That premise is the load-bearing one. An earlier version of this comment
    # argued from "the added intervals sit inside the retrace", which is not true
    # in general (an added interval can straddle below the live reference), and
    # claimed no test could pin the choice, which is false: the 2026-08-05 review
    # built an S3 context that diverges (-0.5 against 0.0). It is unreachable in
    # production only because ``level_reaction`` seeds ``break_extreme_price`` at
    # the BREAK_TEST transition (``level_reaction.py:1040``) and extends it
    # monotonically outward (``:715-718``) while ``role`` is never refreshed, and
    # ``construction.py:604`` does NOT validate that side. Break that producer
    # invariant and this argument goes silently wrong with no test failing.
    _, intervals = _assess_void(
        selected.entry_reference, stop, selected.direction,
        menu.void_peaks, menu.void_lvns, params,
    )
    buffer = params.stop_buffer_ticks * params.tick
    for lower, upper in intervals:
        if selected.direction == "LONG":
            required = min(required, lower - buffer)
        else:
            required = max(required, upper + buffer)
    if selected.direction == "LONG":
        outward_ticks = (required - stop) / params.tick if params.tick else 0.0
    else:
        outward_ticks = (stop - required) / params.tick if params.tick else 0.0
    if outward_ticks <= params.stop_slack_ticks + 1e-9:
        return 0.0
    return -0.5


def _p4(
    direction: str | None,
    entry: float | None,
    targets: list,
    target_matches: list[dict],
    menu: ConstructionMenu,
    params: ConstructionParams,
) -> float:
    if direction is None or entry is None or not target_matches:
        return 0.0
    t1 = target_matches[0]
    t1_tier = t1.get("matched_tier")
    penalty = {"A": 0.0, "B": -0.25, "C": -0.50}.get(t1_tier, -0.50)

    usable = _usable_magnets(menu.catalogue, entry, direction, params)
    farthest_signed = _farthest_target_signed(targets, entry, direction, params)
    tol = params.target_match_ticks * params.tick

    def in_path(m: CanonicalMagnet) -> bool:
        d = _signed_distance(direction, m.price, entry)
        if d <= 1e-9:
            return False
        if farthest_signed is not None and d > farthest_signed + 1e-9:
            return False
        return True

    def omitted(m: CanonicalMagnet) -> bool:
        return not any(
            _as_float(t.get("price")) is not None
            and abs(_as_float(t.get("price")) - m.price) <= tol + 1e-9
            for t in targets if isinstance(t, dict)
        )

    a_omitted = any(m.tier == "A" and in_path(m) and omitted(m) for m in usable)
    b_omitted = any(m.tier == "B" and in_path(m) and omitted(m) for m in usable)
    if a_omitted:
        penalty += -0.50
    elif b_omitted:
        penalty += -0.25

    contradiction = any(
        m.get("declared_tier") in ("A", "B", "C")
        and m.get("matched_tier") is not None
        and m.get("declared_tier") != m.get("matched_tier")
        for m in target_matches
    )
    if contradiction:
        penalty += -0.25

    return max(-1.0, penalty)

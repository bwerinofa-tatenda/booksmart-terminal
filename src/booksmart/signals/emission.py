"""Pure emission decision: deterministic hard gates plus a score.

PURE and TOTAL by contract. It imports nothing from ``booksmart.ai``,
``booksmart.main`` or config, does no I/O and no datetime, and never raises for
any combination of None or empty inputs: every Optional degrades to the
specified 0.0 / SKIPPED / fallback. A crash here would drop a signal that would
otherwise emit, and would break shadow inertness. The caller owns the
dict-to-float adapter and stamps ``mode``.

The gate table (H1-H4, B1), the score components, and the floor, tier and clamp
values are normative in tasks/emission-gates-score-build-sheet.md §1.2 to §1.4,
which governs; TRANSITION_ALIGN is §1.5 of tasks/regime-transitions-build-sheet.md.
Components fixed at 0.0 here are rows those sheets reserve for a later plan.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .construction import ConstructionAssessment

# Geometry keeps 1e-6 ticks of slack (geometry._EPS); H4 keeps the same, so a
# stop geometry built at exactly min_t1_ticks is not refused here (D603).
_EPS_TICKS = 1e-6


@dataclass(frozen=True)
class EmissionInputs:
    sig_type: str                      # "LONG" | "SHORT" (never NO_SIGNAL here)
    entry: float | None
    stop: float | None
    targets: list[float]               # extracted T-prices in order; adapter owns dict->float
    declared_confidence: str           # "HIGH"|"MEDIUM"|"LOW"
    confidence_explicit: bool
    live_price: float | None
    tick_size: float
    entry_distance_pts: float
    brief_bias: str | None
    brief_conviction: str | None
    brief_dimensions_aligned: int | None
    brief_malformed: bool
    alt_biases: list[str]              # Alt.bias values ([] when parsed_brief is None)
    flipped_to_bias: str | None        # = bias_status.new_bias when status == FLIPPED, else None
    bias_status: str                   # HOLDS|FLIPPED|INVALIDATED_AMBIGUOUS
    veto_reason: str | None
    panel_aligned: int | None          # dims for sig_type; None when panel absent
    panel_opposed: int | None
    # Plan 2: populated by the orchestrator from the most recent unexpired
    # ALIGNED PRICE ONSET/REVERSAL (None when none armed).
    aligned_onset_direction: str | None = None
    # The product's minimum-T1 distance in ticks, from the same locked
    # ConstructionParams geometry builds the ladder from. 0 disables the check.
    min_t1_ticks: int = 0
    # legacy | shadow | enforce, gating whether the H5-H11 rows and the P3/P4
    # penalties are disabled, observational or folded into this one decision. The
    # matrix is tasks/archetype-construction-build-sheet.md §1.3; None => legacy.
    construction_mode: str = "legacy"
    construction: "ConstructionAssessment | None" = None
    # The latest closed 15m candle's state for H12; None when the reader is silent.
    candles_15m_state: str | None = None


# The EmissionInputs fields worth storing beside the decision (D504 item 2).
# Entry, stop and targets are here because a GATED attempt writes no signal row,
# so nothing else records the geometry that was rejected (D548, D545). The
# construction object is already on the decision, so it is not copied.
_SNAPSHOT_FIELDS = (
    "entry",
    "stop",
    "targets",
    "panel_aligned",
    "panel_opposed",
    "brief_bias",
    "brief_conviction",
    "brief_dimensions_aligned",
    "brief_malformed",
    "alt_biases",
    "bias_status",
    "flipped_to_bias",
    "veto_reason",
    "aligned_onset_direction",
    "construction_mode",
    "candles_15m_state",
)


def snapshot_inputs(inputs: "EmissionInputs") -> dict[str, object]:
    """The JSON-scalar inputs a stored decision needs to be explained later."""
    return {name: getattr(inputs, name) for name in _SNAPSHOT_FIELDS}


@dataclass(frozen=True)
class EmissionParams:
    w_dim: float = 1.0
    brief_support_main: float = 2.0
    # Keyed on the BRIEF's conviction vocabulary, STRONG/MODERATE/WEAK, NOT on the
    # SIGNAL's HIGH/MEDIUM/LOW that ``declared_conf`` below uses. Two adjacent
    # fields, two vocabularies: S42 (bug-register-2026-07-24.md) is what that hid.
    conv_mult: dict[str, float] = field(
        default_factory=lambda: {"STRONG": 1.0, "MODERATE": 0.75, "WEAK": 0.5}
    )
    brief_support_flipped: float = 1.5
    brief_support_alt: float = 0.5
    brief_ambiguous: float = -1.0
    brief_oppose: float = -3.0
    declared_conf: dict[str, float] = field(
        default_factory=lambda: {"HIGH": 1.0, "MEDIUM": 0.5, "LOW": 0.25}
    )
    veto_base: float = -1.5
    veto_corrob_mult: dict[int, float] = field(
        default_factory=lambda: {0: 0.33, 1: 1.0, 2: 2.0}
    )
    rr_soft: float = -0.5
    rr_bad: float = -1.5
    rr_soft_threshold: float = 0.6
    rr_ok_threshold: float = 1.0
    # 2.0 -> 2.5, operator band ruling 2026-07-25 (S42b), shipped WITH the conv_mult
    # rekey above and only because of it: 2.5 holds the historical EMIT count flat,
    # so activating the multiplier does not also raise emission volume. A/B in S42.
    floor: float = 2.5
    tier_medium: float = 4.0
    tier_high: float = 6.5
    clamp_low_max_aligned: int = 1
    clamp_medium_max_aligned: int = 3
    b1_min_opposed: int = 3
    b1_max_aligned: int = 1


@dataclass(frozen=True)
class EmissionDecision:
    emit: bool
    final_tier: str                    # tier the signal would carry
    net: float
    gates: dict[str, str]              # gate id -> "PASS"|"FAIL"|"SKIPPED_NO_PLAN"
    components: dict[str, float]       # component id -> value (reserved rows present at 0.0)
    primary_reason: str | None         # first failure code or SCORE_BELOW_FLOOR; None when emit
    mode: str = ""                     # stamped by caller
    # Construction telemetry, populated only in shadow/enforce. The counterfactual
    # scalars describe the decision AS IF construction enforced, so in enforce they
    # equal the behavioral ones (§1.3 of the construction sheet). All None = legacy.
    construction: dict | None = None
    counterfactual_net: float | None = None
    counterfactual_tier: str | None = None
    construction_would_block: bool | None = None
    construction_primary_reason: str | None = None
    # The EmissionInputs scalars this decision was taken on (D504 item 2), so a
    # stored row says which panel and brief produced it. None on any caller that
    # does not snapshot, which keeps the legacy payload byte-identical.
    inputs: dict[str, object] | None = None

    def to_json(self) -> dict:
        out = {
            "emit": self.emit,
            "final_tier": self.final_tier,
            "net": self.net,
            "gates": dict(self.gates),
            "components": dict(self.components),
            "primary_reason": self.primary_reason,
            "mode": self.mode,
        }
        # Construction telemetry rides the decision JSON only when active; legacy
        # keeps the byte-identical 7-key payload (H5–H11 SKIPPED_DISABLED rows and
        # P3/P4=0 live INSIDE the existing gates/components registries).
        if self.construction is not None:
            out["construction"] = self.construction
            out["counterfactual_net"] = self.counterfactual_net
            out["counterfactual_tier"] = self.counterfactual_tier
            out["construction_would_block"] = self.construction_would_block
            out["construction_primary_reason"] = self.construction_primary_reason
        if self.inputs is not None:
            out["inputs"] = self.inputs
        return out


_TIER_ORDER = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}
# Primary-reason order. The behavioral one omits H5-H11, which are recorded but
# never block outside enforce; the enforce one interleaves them (§1.8) and also
# drives the counterfactual reason, which is computed in every mode.
_GATE_ORDER = ("H1", "H2", "H3", "H4", "H12", "B1")
_ENFORCE_GATE_ORDER = ("H1", "H2", "H3", "H4", "H5", "H6", "H7", "H8", "H9", "H10", "H11", "H12", "B1")
_CONSTRUCTION_GATES = ("H5", "H6", "H7", "H8", "H9", "H10", "H11")
# H12: the closed 15m state that denies each side (operator ruling 2026-09-22).
_H12_OPPOSING = {"LONG": "SELLERS_IN_CONTROL", "SHORT": "BUYERS_IN_CONTROL"}


def _opposite(sig_type: str) -> str:
    return "SHORT" if sig_type == "LONG" else "LONG"


def _min_tier(a: str, b: str) -> str:
    return a if _TIER_ORDER[a] <= _TIER_ORDER[b] else b


def _tier_for_net(net: float, p: EmissionParams) -> str:
    if net >= p.tier_high:
        return "HIGH"
    if net >= p.tier_medium:
        return "MEDIUM"
    return "LOW"


def _clamp_cap(aligned: int, p: EmissionParams) -> str:
    if aligned <= p.clamp_low_max_aligned:
        return "LOW"
    if aligned <= p.clamp_medium_max_aligned:
        return "MEDIUM"
    return "HIGH"


def _geometry_fails(
    sig_type: str,
    entry: float,
    stop: float,
    targets: list[float],
    tick: float,
    min_t1_ticks: int,
) -> str | None:
    """The H4 failure code, or ``None`` when the geometry is sound."""
    t1 = targets[0]
    if sig_type == "SHORT":
        directional_ok = stop > entry > t1
    else:  # LONG
        directional_ok = stop < entry < t1
    if not directional_ok:
        return "H4_GEOMETRY"
    risk = abs(entry - stop)
    if risk < tick:
        return "H4_GEOMETRY"
    # Fires when geometry._target_prices took its max against this same
    # expression rather than 1R, so every rung is labelled NR while sitting far
    # further out (D548). A min_t1_ticks of 0 disables it: risk is an abs.
    if risk < (min_t1_ticks - _EPS_TICKS) * tick:
        return "H4_RISK_UNDER_MIN_T1"
    # targets after T1 must be (non-strictly) monotone in the trade direction
    for prev, cur in zip(targets, targets[1:], strict=False):
        if sig_type == "SHORT" and cur > prev:
            return "H4_GEOMETRY"
        if sig_type == "LONG" and cur < prev:
            return "H4_GEOMETRY"
    return None


def _h11_row(assessment: "ConstructionAssessment", counterfactual_tier: str) -> tuple[str, str | None]:
    """H11 RECIPE_LADDER (§1.8): mandatory story magnet + tier-dependent counts.

    The mandatory-story-magnet sub-predicate is precomputed by the pure adapter
    (``story_magnet_status``); the tier-dependent target-count / LOW-cap checks are
    evaluated HERE because they depend on the counterfactual/enforced final tier.
    Sub-predicates are checked in reason-code order (story, too-few, LOW-stop-wide).
    """
    if assessment.story_magnet_status == "H11_STORY_MAGNET_OMITTED":
        return "FAIL", "H11_STORY_MAGNET_OMITTED"
    target_count = assessment.target_count
    if counterfactual_tier == "LOW":
        if target_count < 2:
            return "FAIL", "H11_TOO_FEW_TARGETS"
        if assessment.low_stop_too_wide:
            return "FAIL", "H11_LOW_STOP_TOO_WIDE"
    else:  # MEDIUM / HIGH
        if target_count < 3:
            return "FAIL", "H11_TOO_FEW_TARGETS"
    return "PASS", None


def _construction_gate_rows(
    assessment: "ConstructionAssessment", counterfactual_tier: str
) -> tuple[dict[str, str], dict[str, str]]:
    """Map the pure adapter's H5–H11 primitive statuses onto Plan-1 gate cells.

    Returns ``(gates, reasons)``: cell values are ``PASS``/``FAIL``/a preserved SKIP
    token; ``reasons`` carries the failure code for FAILing rows only. Only called
    when construction is active AND H1 passed (H1-fail forces SKIPPED_NO_PLAN;
    legacy forces SKIPPED_DISABLED, both handled by the caller).
    """
    gates: dict[str, str] = {}
    reasons: dict[str, str] = {}

    # H5 ARCHETYPE_RECIPE — any non-PASS recipe_status is an H5_* failure code.
    if assessment.recipe_status == "PASS":
        gates["H5"] = "PASS"
    else:
        gates["H5"] = "FAIL"
        reasons["H5"] = assessment.recipe_status

    # H6 STOP_ANCHOR
    stop_status = assessment.stop_status
    if stop_status == "PASS":
        gates["H6"] = "PASS"
    elif stop_status == "H6_STOP_NOT_BEHIND_ANCHOR":
        gates["H6"] = "FAIL"
        reasons["H6"] = stop_status
    else:  # "SKIPPED"
        gates["H6"] = "SKIPPED"

    # H7 STOP_VOID — NO_VOID/PASS both clear; unavailable geometry SKIPS (§1.7).
    void_status = assessment.void_status
    if void_status == "H7_STOP_INSIDE_VOID":
        gates["H7"] = "FAIL"
        reasons["H7"] = void_status
    elif void_status in ("NO_VOID", "PASS"):
        gates["H7"] = "PASS"
    else:  # "SKIPPED_NO_VOID_GEOMETRY" / "SKIPPED"
        gates["H7"] = void_status

    stop_hunt = assessment.stop_hunt_status
    if stop_hunt == "PASS":
        gates["H8"] = "PASS"
    elif stop_hunt == "H8_STOP_HUNT_MAGNET":
        gates["H8"] = "FAIL"
        reasons["H8"] = stop_hunt
    else:  # "SKIPPED"
        gates["H8"] = "SKIPPED"

    # H9 TARGET_SOURCED — any H9_* code is a failure.
    target_status = assessment.target_status
    if target_status == "PASS":
        gates["H9"] = "PASS"
    elif target_status == "SKIPPED":
        gates["H9"] = "SKIPPED"
    else:
        gates["H9"] = "FAIL"
        reasons["H9"] = target_status

    # H10 T1_QUALIFIED
    t1_status = assessment.t1_status
    if t1_status == "PASS":
        gates["H10"] = "PASS"
    elif t1_status == "H10_T1_TOO_NEAR":
        gates["H10"] = "FAIL"
        reasons["H10"] = t1_status
    else:  # "SKIPPED"
        gates["H10"] = "SKIPPED"

    # H11 RECIPE_LADDER — story magnet (precomputed) + tier-dependent counts.
    h11_cell, h11_reason = _h11_row(assessment, counterfactual_tier)
    gates["H11"] = h11_cell
    if h11_reason is not None:
        reasons["H11"] = h11_reason

    return gates, reasons


def decide_emission(inputs: EmissionInputs, params: EmissionParams) -> EmissionDecision:
    """Pure, total emission decision. Never raises for any None/empty inputs."""
    sig = inputs.sig_type
    opp = _opposite(sig)

    # --- effective dimension counts (panel present vs None fallback) ---
    if inputs.panel_aligned is not None and inputs.panel_opposed is not None:
        panel_present = True
        aligned = int(inputs.panel_aligned)
        opposed = int(inputs.panel_opposed)
        e1 = params.w_dim * (aligned - opposed)
    else:
        panel_present = False
        dims = inputs.brief_dimensions_aligned or 0
        if inputs.brief_bias is not None and inputs.brief_bias == sig:
            e1 = float(dims)
        elif inputs.brief_bias is not None and inputs.brief_bias == opp:
            e1 = -float(dims)
        else:
            e1 = 0.0
        # opposed treated as 0; aligned = signed count floored at 0 (clamp/B1)
        aligned = max(0, int(e1))
        opposed = 0

    veto_fired = inputs.veto_reason is not None

    # --- hard gates ---
    gates: dict[str, str] = {}
    reasons: dict[str, str] = {}

    h1_fail = inputs.entry is None or inputs.stop is None or len(inputs.targets) == 0
    if h1_fail:
        gates["H1"] = "FAIL"
        reasons["H1"] = "H1_PLAN_INCOMPLETE"
    else:
        gates["H1"] = "PASS"

    if h1_fail:
        gates["H2"] = "SKIPPED_NO_PLAN"
        gates["H3"] = "SKIPPED_NO_PLAN"
        gates["H4"] = "SKIPPED_NO_PLAN"
    else:
        entry = inputs.entry
        stop = inputs.stop
        live = inputs.live_price

        # H2 STOP_SANITY
        if live is None:
            gates["H2"] = "FAIL"
            reasons["H2"] = "H2_NO_LIVE_PRICE"
        elif sig == "SHORT" and stop <= live:
            gates["H2"] = "FAIL"
            reasons["H2"] = "H2_STOP_BREACHED"
        elif sig == "LONG" and stop >= live:
            gates["H2"] = "FAIL"
            reasons["H2"] = "H2_STOP_BREACHED"
        else:
            gates["H2"] = "PASS"

        # H3 ENTRY_SANITY
        if live is not None and abs(entry - live) > inputs.entry_distance_pts:
            gates["H3"] = "FAIL"
            reasons["H3"] = "H3_ENTRY_FAR"
        else:
            gates["H3"] = "PASS"

        h4_reason = _geometry_fails(
            sig, entry, stop, inputs.targets, inputs.tick_size, inputs.min_t1_ticks
        )
        if h4_reason is not None:
            gates["H4"] = "FAIL"
            reasons["H4"] = h4_reason
        else:
            gates["H4"] = "PASS"

    # H12 CANDLE_OPPOSES — always evaluated (needs no plan; a None state cannot fire)
    opposing_state = _H12_OPPOSING.get(sig)
    if opposing_state is not None and inputs.candles_15m_state == opposing_state:
        gates["H12"] = "FAIL"
        reasons["H12"] = "H12_CANDLE_OPPOSES"
    else:
        gates["H12"] = "PASS"

    # B1 CORROBORATED_OPPOSITION — always evaluated (panel None => cannot fire)
    if (
        veto_fired
        and panel_present
        and opposed >= params.b1_min_opposed
        and aligned <= params.b1_max_aligned
    ):
        gates["B1"] = "FAIL"
        reasons["B1"] = "B1_CORROBORATED_OPPOSITION"
    else:
        gates["B1"] = "PASS"

    # --- score components ---
    conv_mult = params.conv_mult.get(inputs.brief_conviction or "", 0.5)

    # E3 BRIEF_SUPPORT — first match wins, in order
    if inputs.brief_bias is not None and inputs.brief_bias == sig:
        e3 = params.brief_support_main * conv_mult
    elif inputs.bias_status == "FLIPPED" and inputs.flipped_to_bias == sig:
        e3 = params.brief_support_flipped
    elif sig in inputs.alt_biases:
        e3 = params.brief_support_alt
    elif inputs.bias_status == "INVALIDATED_AMBIGUOUS" or inputs.brief_malformed:
        e3 = params.brief_ambiguous
    elif inputs.brief_bias is not None and inputs.brief_bias == opp:
        e3 = params.brief_oppose
    else:
        e3 = 0.0

    # E4 DECLARED_CONF — pre-veto declared tier
    if inputs.confidence_explicit:
        e4 = params.declared_conf.get((inputs.declared_confidence or "").upper(), 0.0)
    else:
        e4 = 0.0

    # P1 VETO_OPPOSITION
    if not veto_fired:
        p1 = 0.0
    elif not panel_present:
        p1 = params.veto_base * 1.0
    elif opposed >= params.b1_min_opposed:
        p1 = params.veto_base * params.veto_corrob_mult[2]
    else:
        p1 = params.veto_base * params.veto_corrob_mult.get(opposed, 1.0)

    # P2 RISK_REWARD — SKIP (0.0) when no plan or zero denominator
    if h1_fail or abs(inputs.entry - inputs.stop) < inputs.tick_size:
        p2 = 0.0
    else:
        r = abs(inputs.entry - inputs.targets[0]) / abs(inputs.entry - inputs.stop)
        if r >= params.rr_ok_threshold:
            p2 = 0.0
        elif r >= params.rr_soft_threshold:
            p2 = params.rr_soft
        else:
            p2 = params.rr_bad

    # TRANSITION_ALIGN (Plan 2 §1.5). Deliberately small: a transition is
    # flip-influence and never an auto-signal, so the +/-1.0 rides on top of E1 and
    # E3, which carry the real evidence weight.
    if inputs.aligned_onset_direction == inputs.sig_type:
        transition_align = 1.0
    elif inputs.aligned_onset_direction == _opposite(inputs.sig_type):
        transition_align = -1.0
    else:  # None, no event, or expiry
        transition_align = 0.0

    base_net = e1 + e3 + e4 + p1 + p2 + transition_align

    # --- Plan 4 construction gates (H5-H11) + penalties (P3/P4) ---------------
    # Only enforce folds the result into the behavioral net/tier/emit; shadow
    # records the counterfactual and leaves behavior on the base decision (§1.3).
    assessment = inputs.construction
    construction_active = assessment is not None and inputs.construction_mode in ("shadow", "enforce")
    enforce_construction = construction_active and inputs.construction_mode == "enforce"

    if construction_active:
        p3 = assessment.p3            # float, or None == NOT_ASSESSABLE (§1.9)
        p4 = assessment.p4
        # §1.2/§1.9: a None P3 is ABSENT from the sum (never coerced to 0.0/-1.0).
        p3_term = 0.0 if p3 is None else p3
        counterfactual_net = base_net + p3_term + p4
        counterfactual_tier = _min_tier(
            _tier_for_net(counterfactual_net, params), _clamp_cap(aligned, params)
        )
        if h1_fail:
            for gid in _CONSTRUCTION_GATES:
                gates[gid] = "SKIPPED_NO_PLAN"
        else:
            cons_gates, cons_reasons = _construction_gate_rows(assessment, counterfactual_tier)
            gates.update(cons_gates)
            reasons.update(cons_reasons)
    else:
        p3 = 0.0
        p4 = 0.0
        counterfactual_net = None
        counterfactual_tier = None
        for gid in _CONSTRUCTION_GATES:
            gates[gid] = "SKIPPED_DISABLED"

    components = {
        "E1": e1,
        "E3": e3,
        "E4": e4,
        "P1": p1,
        "P2": p2,
        "TRANSITION_ALIGN": transition_align,
        # reserved rows (Plan 3) — always 0.0 until their sheets land
        "FRESH_FLOW": 0.0,
        "UOA_CONFIRM": 0.0,
        # Plan 4 placement penalties (penalty-only, <= 0). P3 may be None
        # (NOT_ASSESSABLE) — it serializes to null and never enters any net.
        "P3": p3,
        "P4": p4,
    }

    # Behavioral net/tier: enforce folds P3/P4 in, legacy/shadow do not.
    net = counterfactual_net if enforce_construction else base_net

    final_tier = _min_tier(_tier_for_net(net, params), _clamp_cap(aligned, params))

    # --- primary reason + emit --- (enforce interleaves H5–H11 per §1.8) ------
    order = _ENFORCE_GATE_ORDER if enforce_construction else _GATE_ORDER
    primary_reason: str | None = None
    for gid in order:
        if gates.get(gid) == "FAIL":
            primary_reason = reasons[gid]
            break
    if primary_reason is None and net < params.floor:
        primary_reason = "SCORE_BELOW_FLOOR"

    emit = primary_reason is None

    # Counterfactual: the decision AS IF construction enforced (recorded in every
    # active mode; equals the behavioral decision when enforce_construction).
    if construction_active:
        construction_primary_reason: str | None = None
        for gid in _ENFORCE_GATE_ORDER:
            if gates.get(gid) == "FAIL":
                construction_primary_reason = reasons[gid]
                break
        if construction_primary_reason is None and counterfactual_net < params.floor:
            construction_primary_reason = "SCORE_BELOW_FLOOR"
        construction_json = assessment.to_json()
        construction_would_block = construction_primary_reason is not None
    else:
        construction_primary_reason = None
        construction_json = None
        construction_would_block = None

    return EmissionDecision(
        emit=emit,
        final_tier=final_tier,
        net=net,
        gates=gates,
        components=components,
        primary_reason=primary_reason,
        construction=construction_json,
        counterfactual_net=counterfactual_net,
        counterfactual_tier=counterfactual_tier,
        construction_would_block=construction_would_block,
        construction_primary_reason=construction_primary_reason,
    )

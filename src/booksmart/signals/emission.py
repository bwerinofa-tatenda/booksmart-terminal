"""Pure emission-decision module (Plan 1/4: deterministic gates + score).

This module is PURE and TOTAL: it imports nothing from ``booksmart.ai`` /
``booksmart.main`` / config, performs no I/O, no datetime, and NEVER raises for
any combination of ``None``/empty inputs. A crash here would drop a signal that
would otherwise emit and violate shadow inertness, so every Optional degrades to
the specified ``0.0``/``SKIPPED``/fallback. The caller (Commit B) owns the
dict->float adapter and stamps ``mode``.

Locked design — verbatim from the build sheet (tasks/emission-gates-score-build-sheet.md):

HARD GATES (§1.2) — table order H1, H2, H3, H4, B1; primary blocked reason =
first failing row in table order; ALL failures recorded. H2/H3/H4 record
``SKIPPED_NO_PLAN`` when H1 fails; B1 is always evaluated.

    | id | name        | predicate (gate FAILS when...)                                   | reason code             |
    |----|-------------|------------------------------------------------------------------|-------------------------|
    | H1 | PLAN_COMPLETE | entry is None or stop is None or len(targets) == 0             | H1_PLAN_INCOMPLETE      |
    | H2 | STOP_SANITY | live is None -> H2_NO_LIVE_PRICE; else SHORT and stop <= live ->  | H2_STOP_BREACHED /      |
    |    |             | fail; LONG and stop >= live -> fail                              | H2_NO_LIVE_PRICE        |
    | H3 | ENTRY_SANITY | live is not None and abs(entry - live) > Y                       | H3_ENTRY_FAR            |
    | H4 | GEOMETRY    | SHORT: NOT (stop > entry > T1); LONG: NOT (stop < entry < T1); or | H4_GEOMETRY             |
    |    |             | abs(entry - stop) < tick; or targets after T1 not (non-strictly) |                         |
    |    |             | monotone in the trade direction (ties allowed)                   |                         |
    | B1 | CORROBORATED_OPPOSITION | veto_fired AND opposed_dims >= 3 AND aligned_dims <= 1 | B1_CORROBORATED_OPPOSITION |
    |    |             | (panel None -> B1 CANNOT fire)                                   |                         |

SCORE COMPONENTS (§1.3) — net = E1 + E3 + E4 + P1 + P2 + TRANSITION_ALIGN
(remaining reserved rows 0.0):

    | id | value                                                                              | range   |
    |----|------------------------------------------------------------------------------------|---------|
    | E1 | panel present: 1.0 * (aligned - opposed). Panel None: +brief_dims if brief_bias ==  | -6..+6  |
    |    | sig_type, -brief_dims if opposite, 0.0 if bias None; opposed=0, aligned = that      |         |
    |    | signed count floored at 0 (for clamp/B1)                                            |         |
    | E3 | first match: brief bias == sig_type -> +2.0*conv_mult; FLIPPED & new_bias==sig_type | -3..+2  |
    |    | -> +1.5; Alt.bias == sig_type -> +0.5; INVALIDATED_AMBIGUOUS or malformed -> -1.0;  |         |
    |    | brief bias == opposite -> -3.0; brief bias None OR parsed_brief None -> 0.0         |         |
    | E4 | declared_confidence (PRE-veto) if confidence_explicit: HIGH +1.0 / MEDIUM +0.5 /    | 0..+1   |
    |    | LOW +0.25; not explicit -> 0.0                                                      |         |
    | P1 | veto_fired: -1.5 * mult, mult = {opposed 0:0.33, 1:1.0, 2:2.0}; opposed >= 3 ->      | -3..0   |
    |    | 2.0; panel None -> 1.0. Not fired -> 0.0                                            |         |
    | P2 | R = abs(entry-T1)/abs(entry-stop) when H1 passed AND abs(entry-stop) >= tick, else   | -1.5..0 |
    |    | 0.0 SKIP. R >= 1.0 -> 0.0; 0.6 <= R < 1.0 -> -0.5; R < 0.6 -> -1.5                   |         |

    conv_mult = {"STRONG": 1.0, "MODERATE": 0.75, "WEAK": 0.5}.get(brief_conviction, 0.5)

FLOOR / TIERS / CLAMP (§1.4):

    EMIT iff (no hard gate failed) AND (net >= 2.5)   # 2.0 -> 2.5 with S42; see EmissionParams.floor
    tier(net): net >= 6.5 -> HIGH; net >= 4.0 -> MEDIUM; else LOW
    clamp by aligned_dims (signal-direction): <= 1 -> cap LOW; 2..3 -> cap MEDIUM; >= 4 -> uncapped
    final_tier = min(tier(net), cap)   # order LOW < MEDIUM < HIGH

TRANSITION_ALIGN (Plan 2, §1.5 of tasks/regime-transitions-build-sheet.md) is
LIVE: +1.0 when ``aligned_onset_direction == sig_type``, -1.0 when opposite,
0.0 otherwise (including None). Reserved rows (Plans 3-4): FRESH_FLOW and
UOA_CONFIRM are always 0.0; the STALE_PRICE gate is reserved and not activated
here.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .construction import ConstructionAssessment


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
    # Plan 4 construction (Commit 2). ``construction_mode`` gates whether the
    # H5–H11 gate rows and the P3/P4 penalties are DISABLED (``legacy`` — rows
    # serialize ``SKIPPED_DISABLED``, P3/P4 = 0), OBSERVATIONAL (``shadow`` — true
    # rows + counterfactual recorded, but behavioral net/tier/emit ignore them),
    # or ENFORCED (``enforce`` — folded into the ONE Plan-1 decision). The
    # assessment is the pure construction adapter's output (primitive H5–H11
    # statuses + P3/P4). ``None`` ⇒ construction not wired ⇒ treated as legacy.
    construction_mode: str = "legacy"
    construction: "ConstructionAssessment | None" = None


@dataclass(frozen=True)
class EmissionParams:
    w_dim: float = 1.0
    brief_support_main: float = 2.0
    # E3's multiplier is keyed on the BRIEF's conviction, whose vocabulary is
    # STRONG/MODERATE/WEAK/WAIT — the §1.4 tier table in skills/*/market_macro.md,
    # emitted by ai/mech_directive.py and passed through verbatim by
    # signals/bias_tracker.py (`parsed.conviction = conviction.upper()`).
    # It was keyed HIGH/MEDIUM/LOW until 2026-07-25 (S42), which intersects that
    # vocabulary NOWHERE, so the `.get(..., 0.5)` default fired on every cycle and
    # a STRONG brief scored exactly like a WEAK one. Do NOT "align" this with
    # ``declared_conf`` below: that one is keyed on the SIGNAL's declared
    # confidence, which genuinely is HIGH/MEDIUM/LOW — validated at
    # `orchestrator.py:3140` (`declared not in ("HIGH","MEDIUM","LOW")`). Do not
    # cite `signal_attempts.confidence` as evidence here: in enforce mode that
    # column is the CODE-owned output tier, not the declared input, and reaching
    # for it is the same look-alike-column mistake this comment warns about. Two
    # adjacent fields, two different vocabularies — that is what hid the bug.
    # WAIT is deliberately absent, and the reason is narrower than it looks. The
    # mech synthesizer does not pair WAIT with a directional bias TODAY, but that
    # is not self-evident and is NOT proved by "WAIT ⇒ n == 0 ⇒ BALANCE": `n` is
    # computed AFTER regime/bias selection (`mech_directive.py:531`), so a
    # directional regime with n == 0 would yield (LONG, WAIT) directly. It holds
    # only via a lemma in ANOTHER module — `fusion.py` side tallies are sums of
    # weights ∈ {1.0, 1.5}, so any non-zero side score is ≥ 1.0 and floor() ≥ 1.
    # Add one fractional dimension weight there and this quietly becomes false.
    # It is in no case a system invariant — `parse_brief_directive` does no
    # cross-field validation, so an
    # LLM-authored directive CAN emit `conviction: WAIT` with `bias: LONG`. Such a
    # brief lands on the 0.5 default, which is numerically identical to WEAK, so
    # it is inert by design rather than by impossibility. Do not "harden" this by
    # adding WAIT: the default already gives the intended value.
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
    # 2.0 -> 2.5, operator ruling 2026-07-25 (§A.4 band approval), shipped WITH the
    # S42 conv_mult rekey and only because of it. Rationale: the rekey activates a
    # score dimension that had been inert since the module was written, and the
    # 2.0 floor was empirically validated by the Commit-C replay running with
    # conv_mult pinned at its 0.5 default. Measured A/B over 248 persisted signals,
    # multiplier swapped and nothing else: EMIT 82 -> 106 (+29%), 24 BLOCK->EMIT
    # flips. 2.5 holds the historical EMIT count flat (83). This deliberately
    # DECOUPLES two decisions the rekey alone would have coupled: "conviction
    # should affect the score" (yes — STRONG and WEAK scored identically before)
    # and "emit 29% more signals" (a separate call, not asked for, not evidenced —
    # the only outcome data on the newly-admitted cohort is 2 STOP_HIT / 1
    # TARGET_HIT, n=3). Raising emission volume later is now an explicit band
    # change with its own evidence, not a side effect of a bug fix.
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
    # Plan 4 construction telemetry — populated only when construction is active
    # (shadow/enforce). ``construction`` is the nested ConstructionAssessment
    # JSON (recipe identity/provenance/target matches). The counterfactual scalars
    # describe the decision AS IF construction enforced: in shadow they are
    # recorded alongside the behavioral (base) net/tier/emit; in enforce they equal
    # the behavioral values (§1.3). All None ⇒ construction legacy/absent.
    construction: dict | None = None
    counterfactual_net: float | None = None
    counterfactual_tier: str | None = None
    construction_would_block: bool | None = None
    construction_primary_reason: str | None = None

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
        return out


_TIER_ORDER = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}
# Behavioral primary-reason order when construction is legacy/shadow (H5–H11 are
# recorded but never block). The enforce order interleaves the construction gates
# per §1.8 (H1,H2,H3,H4,H5–H11,B1); it also drives the always-computed
# counterfactual primary reason.
_GATE_ORDER = ("H1", "H2", "H3", "H4", "B1")
_ENFORCE_GATE_ORDER = ("H1", "H2", "H3", "H4", "H5", "H6", "H7", "H8", "H9", "H10", "H11", "B1")
_CONSTRUCTION_GATES = ("H5", "H6", "H7", "H8", "H9", "H10", "H11")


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
) -> bool:
    t1 = targets[0]
    if sig_type == "SHORT":
        directional_ok = stop > entry > t1
    else:  # LONG
        directional_ok = stop < entry < t1
    if not directional_ok:
        return True
    if abs(entry - stop) < tick:
        return True
    # targets after T1 must be (non-strictly) monotone in the trade direction
    for prev, cur in zip(targets, targets[1:], strict=False):
        if sig_type == "SHORT" and cur > prev:
            return True
        if sig_type == "LONG" and cur < prev:
            return True
    return False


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

    # H8 STOP_HUNT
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

        # H4 GEOMETRY
        if _geometry_fails(sig, entry, stop, inputs.targets, inputs.tick_size):
            gates["H4"] = "FAIL"
            reasons["H4"] = "H4_GEOMETRY"
        else:
            gates["H4"] = "PASS"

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

    # TRANSITION_ALIGN (Plan 2 §1.5 — the reserved row goes live): ±1.0 from a
    # confirmed ALIGNED onset/reversal direction supplied by the orchestrator
    # adapter (most-recent unexpired qualifying event, or None). Deliberately
    # small — a transition is flip-influence, never an auto-signal; the ±1.0
    # rides on top of E1/E3 which carry the real evidence weight.
    if inputs.aligned_onset_direction == inputs.sig_type:
        transition_align = 1.0
    elif inputs.aligned_onset_direction == _opposite(inputs.sig_type):
        transition_align = -1.0
    else:  # None, no event, or expiry
        transition_align = 0.0

    base_net = e1 + e3 + e4 + p1 + p2 + transition_align

    # --- Plan 4 construction gates (H5–H11) + penalties (P3/P4) ---------------
    # ``construction`` is active only in shadow/enforce with a live assessment;
    # otherwise (legacy or unwired) H5–H11 serialize SKIPPED_DISABLED and P3/P4=0
    # (§1.3). Only ``enforce`` folds the construction result into the behavioral
    # net/tier/emit; shadow records the counterfactual but leaves behavior on the
    # base decision.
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

    # --- tier + clamp ---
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

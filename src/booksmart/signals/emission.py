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

    conv_mult = {"HIGH": 1.0, "MEDIUM": 0.75, "LOW": 0.5}.get(brief_conviction, 0.5)

FLOOR / TIERS / CLAMP (§1.4):

    EMIT iff (no hard gate failed) AND (net >= 2.0)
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


@dataclass(frozen=True)
class EmissionParams:
    w_dim: float = 1.0
    brief_support_main: float = 2.0
    conv_mult: dict[str, float] = field(
        default_factory=lambda: {"HIGH": 1.0, "MEDIUM": 0.75, "LOW": 0.5}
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
    floor: float = 2.0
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

    def to_json(self) -> dict:
        return {
            "emit": self.emit,
            "final_tier": self.final_tier,
            "net": self.net,
            "gates": dict(self.gates),
            "components": dict(self.components),
            "primary_reason": self.primary_reason,
            "mode": self.mode,
        }


_TIER_ORDER = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}
_GATE_ORDER = ("H1", "H2", "H3", "H4", "B1")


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
    for prev, cur in zip(targets, targets[1:]):
        if sig_type == "SHORT" and cur > prev:
            return True
        if sig_type == "LONG" and cur < prev:
            return True
    return False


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

    components = {
        "E1": e1,
        "E3": e3,
        "E4": e4,
        "P1": p1,
        "P2": p2,
        "TRANSITION_ALIGN": transition_align,
        # reserved rows (Plans 3-4) — always 0.0 until their sheets land
        "FRESH_FLOW": 0.0,
        "UOA_CONFIRM": 0.0,
    }

    net = e1 + e3 + e4 + p1 + p2 + transition_align

    # --- tier + clamp ---
    final_tier = _min_tier(_tier_for_net(net, params), _clamp_cap(aligned, params))

    # --- primary reason + emit ---
    primary_reason: str | None = None
    for gid in _GATE_ORDER:
        if gates[gid] == "FAIL":
            primary_reason = reasons[gid]
            break
    if primary_reason is None and net < params.floor:
        primary_reason = "SCORE_BELOW_FLOOR"

    emit = primary_reason is None

    return EmissionDecision(
        emit=emit,
        final_tier=final_tier,
        net=net,
        gates=gates,
        components=components,
        primary_reason=primary_reason,
    )

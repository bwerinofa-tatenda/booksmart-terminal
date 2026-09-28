"""Mechanical directive synthesizer: PURE and TOTAL.

Replaces the BRAIN brief LLM call on the specialist-fused bias cycle. From
``SynthInputs``, ``SynthParams`` and the incoming ``SqueezeCarry | None``,
``synthesize_directive`` produces a ``MechDirective`` carrying every
``<brief_directive>`` field, the templated digest and the directive block.

Any None or missing input degrades per the tables and NEVER raises, and the
rendered block round-trips through
``booksmart.signals.bias_tracker.parse_brief_directive`` with malformed=False.
This module imports NOTHING from ``booksmart.ai.orchestrator`` (gate-enforced).

Design authority is tasks/mech-directive-build-sheet.md §1.1 to §1.8, which
makes every decision here; the doctrine it mechanizes is skills/gc/market_macro.md.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, time

from booksmart.ai.specialists.contract import DEFER_STATE, Finding

# ── Ladder price-regime labels that count as a directional PRIOR TREND (§1.2). ──
_TREND_LABELS = frozenset({"DRIFT_UP", "TRENDING_UP", "DRIFT_DOWN", "TRENDING_DOWN"})
_TREND_DOWN = frozenset({"DRIFT_DOWN", "TRENDING_DOWN"})
_TREND_UP = frozenset({"DRIFT_UP", "TRENDING_UP"})

# The six specialist keys the synthesizer reads (fusion collapses svi + delta).
_EVIDENCE_ORDER = (
    "svi",
    "cumulative_delta",
    "liquidity",
    "options",
    "large_trades",
    "volume_profile",
)
# §1.8 DIM-KEY labels. The sheet's map covers only the four non-flow dims; the
# "FLOW-SVI" / "FLOW-DELTA" pair naming the collapsed flow duo is
# implementer-chosen and awaits a planning blessing. No behaviour either way.
_EVIDENCE_LABEL = {
    "svi": "FLOW-SVI",
    "cumulative_delta": "FLOW-DELTA",
    "liquidity": "BOOK-LIQUIDITY",
    "options": "OPTIONS/GAMMA",
    "large_trades": "LARGE-PRINTS",
    "volume_profile": "VOLUME-PROFILE",
    "candles": "CANDLES",
}

# M3, operator ruling 2026-07-25 option A: these tables replace the raw specialist
# prose that used to splice into KEY EVIDENCE. Keyed on the CONTRACT enum, and
# {bias}/{traj} interpolate; both reasons are M3 notes 1 and 2 in work-inventory.
_BIAS_WORD = {"LONG": "long", "SHORT": "short", "NEUTRAL": "neutral"}
_TRAJ_WORD = {
    "STRENGTHENING": "strengthening",
    "FADING": "fading",
    "REVERSED": "reversed",
    "STABLE": "steady",
    "CHOPPY": "choppy",
}

_EVIDENCE_SENTENCE: dict[tuple[str, str], str] = {
    # svi — direction lives in the STATE for the four trend/drift members.
    ("svi", "TRENDING_LONG"): "Signed volume imbalance is trending long; pressure is {traj}.",
    ("svi", "TRENDING_SHORT"): "Signed volume imbalance is trending short; pressure is {traj}.",
    ("svi", "DRIFT_LONG"): "Signed volume imbalance shows a modest long drift; pressure is {traj}.",
    ("svi", "DRIFT_SHORT"): (
        "Signed volume imbalance shows a modest short drift; pressure is {traj}."
    ),
    ("svi", "ABSORBING"): (
        "Signed volume imbalance is being absorbed: aggression is meeting resting size."
    ),
    ("svi", "CHOPPY"): (
        "Signed volume imbalance is choppy with no coherent direction; bias reads {bias}."
    ),
    ("svi", "NEUTRAL"): "Signed volume imbalance is neutral, with weak and lagging pressure.",
    ("cumulative_delta", "TRENDING"): (
        "Cumulative delta is trending {bias} and the move is {traj}."
    ),
    ("cumulative_delta", "DIVERGENT"): (
        "Cumulative delta is diverging from price and aggression is not being rewarded; "
        "bias reads {bias}."
    ),
    ("cumulative_delta", "UNREWARDED"): (
        "Cumulative delta shows aggression without reward; bias reads {bias} and is {traj}."
    ),
    ("cumulative_delta", "BALANCED"): (
        "Cumulative delta is balanced, with no sustained aggressive flow on either side."
    ),
    # liquidity — BREAKOUT and CONTINUATION are direction-agnostic in the enum.
    ("liquidity", "CONTINUATION"): (
        "Resting liquidity supports continuation; the book leans {bias} and is {traj}."
    ),
    ("liquidity", "ABSORPTION_WALL"): (
        "A persistent wall is absorbing aggression; the book leans {bias}."
    ),
    ("liquidity", "BREAKOUT"): (
        "Stacking and pulling point to a break; the book leans {bias} and is {traj}."
    ),
    ("liquidity", "TWO_SIDED"): (
        "The book is two-sided: balanced stacking, with no tested wall or absorption event."
    ),
    ("volume_profile", "CONTINUATION"): (
        "Value is migrating with price and acceptance favours continuation; bias reads {bias}."
    ),
    ("volume_profile", "REVERSAL"): (
        "Price is probing outside value without volume and the extension is failing; "
        "bias reads {bias}."
    ),
    ("volume_profile", "BALANCE"): (
        "Price is inside a balanced profile near the POC, with no directional edge."
    ),
    ("large_trades", "CONTINUATION"): (
        "Large prints are showing follow-through; bias reads {bias} and is {traj}."
    ),
    ("large_trades", "ABSORBED"): (
        "Large prints surfaced but failed to follow through, so the aggression was absorbed."
    ),
    ("large_trades", "CLIMAX"): (
        "Large-print activity has spiked to a climax, carrying exhaustion risk; "
        "bias reads {bias}."
    ),
    ("large_trades", "TWO_SIDED"): (
        "Large prints are two-sided, with no net follow-through either way."
    ),
    ("large_trades", "NEUTRAL"): (
        "No qualifying large prints, so this dimension carries no directional signal."
    ),
    # options: deliberately NOT phrased as a gamma sign. This STATE enum is the
    # CONTINUATION/REVERSAL/BALANCE triple volume_profile uses and does not carry
    # one; live samples line up but the contract does not (M3 note 4).
    ("options", "CONTINUATION"): (
        "Options positioning favours continuation of the move; bias reads {bias}."
    ),
    ("options", "REVERSAL"): (
        "Options positioning favours mean reversion back toward the magnet; "
        "bias reads {bias}."
    ),
    ("options", "BALANCE"): (
        "Options positioning is balanced, with no directional edge."
    ),
    # candles is not in _EVIDENCE_ORDER: _build_digest renders it once, after the
    # capped dimension loop, so it never takes one of the five slots.
    ("candles", "BUYERS_HOLD_BOTH"): (
        "The last closed 4h candle and the last closed 30m candle both closed with "
        "buyers holding the move."
    ),
    ("candles", "SELLERS_HOLD_BOTH"): (
        "The last closed 4h candle and the last closed 30m candle both closed with "
        "sellers holding the move."
    ),
    ("candles", "CORRECTION_AGAINST_BUYERS"): (
        "The last closed 4h candle closed with buyers holding it and the last closed 30m "
        "candle closed against it, which reads as a correction inside a buyers' move."
    ),
    ("candles", "CORRECTION_AGAINST_SELLERS"): (
        "The last closed 4h candle closed with sellers holding it and the last closed 30m "
        "candle closed against it, which reads as a correction inside a sellers' move."
    ),
    ("candles", "PAUSE_UNDER_BUYERS"): (
        "The last closed 4h candle closed with buyers holding it and the last closed 30m "
        "candle closed with neither side holding it."
    ),
    ("candles", "PAUSE_UNDER_SELLERS"): (
        "The last closed 4h candle closed with sellers holding it and the last closed 30m "
        "candle closed with neither side holding it."
    ),
    ("candles", "BUYERS_STEPPING_IN"): (
        "The last closed 4h candle closed with neither side holding it and the last closed "
        "30m candle closed with buyers holding it."
    ),
    ("candles", "SELLERS_STEPPING_IN"): (
        "The last closed 4h candle closed with neither side holding it and the last closed "
        "30m candle closed with sellers holding it."
    ),
    ("candles", "NO_CONTROL"): (
        "Neither the last closed 4h candle nor the last closed 30m candle closed with a "
        "side holding the move."
    ),
}


def _evidence_sentence(key: str, f: Finding) -> str:
    """Render one dimension's KEY EVIDENCE line from that dimension's own fields.

    ``key`` is a member of ``_EVIDENCE_ORDER`` or ``candles``.
    A non-degraded ``Finding`` is guaranteed to carry bias/state/trajectory and an
    in-enum STATE (``parse_finding`` returns None otherwise, and the runtime turns
    that into a degraded DEFER), so the lookup below always hits in practice —
    ``tests/ai/test_mech_evidence.py`` pins full enum coverage. The fallback exists
    only because this is the live enforce path and the module's totality contract
    says it NEVER raises: an unmapped STATE degrades to the key's own neutral
    sentence rather than aborting the whole brief.
    """
    template = _EVIDENCE_SENTENCE.get((key, f.state or ""))
    if template is None:
        template = _EVIDENCE_SENTENCE[(key, DEFER_STATE[key])]
    return template.format(
        bias=_BIAS_WORD.get(f.bias or "", "neutral"),
        traj=_TRAJ_WORD.get(f.trajectory or "", "steady"),
    )

# §1.8 — the SIX exact PRIMARY HYPOTHESIS sentence templates (module constants;
# the implementer authors NO prose — these are transcribed from the build sheet).
_PRIMARY_SENTENCE = {
    "CONTINUATION_UP": (
        "Initiative buying continues to arrive and the book is yielding; expect "
        "continuation higher while {invalidation} does not fire."
    ),
    "CONTINUATION_DOWN": (
        "Initiative selling continues to arrive and the book is yielding; expect "
        "continuation lower while {invalidation} does not fire."
    ),
    "REVERSAL_TOP": (
        "Buying is exhausted against the prior uptrend and sellers have taken "
        "control; expect a reversal lower while {invalidation} does not fire."
    ),
    "REVERSAL_BOTTOM": (
        "Selling is exhausted against the prior downtrend and buyers have taken "
        "control; expect a reversal higher while {invalidation} does not fire."
    ),
    "BALANCE": (
        "Directional evidence is unresolved and {trend}; stand aside until "
        "{invalidation} fires."
    ),
    "COILING": (
        "Volatility is compressed inside value without directional control; stand "
        "aside until {invalidation} fires."
    ),
}

PRIMARY_REGIMES: tuple[str, ...] = tuple(_PRIMARY_SENTENCE)

# The price-trend half of the BALANCE sentence (ruling 3, D504). Keyed on the
# closed set the caller derives: the four _TREND_LABELS plus None, no default.
_TREND_CLAUSE = {
    None: "price carries no labelled trend",
    "DRIFT_UP": "price is drifting up",
    "TRENDING_UP": "price is trending up",
    "DRIFT_DOWN": "price is drifting down",
    "TRENDING_DOWN": "price is trending down",
}

_CONFIDENCE_LABEL = {
    "STRONG": "High",
    "MODERATE": "Medium",
    "WEAK": "Low",
    "WAIT": "Stand-aside",
}


# ── Inputs ────────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class AbsorptionEvent:
    """One absorption-at-levels event (liquidity-owned ctx payload).

    ``role`` is support/resistance (case-insensitive); ``outcome`` is HELD/BROKEN.
    """

    side: str | None = None
    price: float | None = None
    role: str | None = None
    age_seconds: float | None = None
    outcome: str | None = None


@dataclass(frozen=True)
class SweepEvent:
    """One absorption sweep event (age + price)."""

    age_seconds: float | None = None
    price: float | None = None


@dataclass(frozen=True)
class CalendarNext:
    """The next scheduled calendar event (name / minutes_until / impact)."""

    name: str | None = None
    minutes_until: float | None = None
    impact: str | None = None


@dataclass(frozen=True)
class LargestBlockFacts:
    """The DTE>=1 block holding the most open interest, whole or not at all."""

    expiration: date
    oi_share: float
    matches_rule: bool

    def __post_init__(self) -> None:
        for name in ("expiration", "oi_share", "matches_rule"):
            if getattr(self, name) is None:
                raise ValueError(f"LargestBlockFacts.{name} is None")


@dataclass(frozen=True)
class CalendarFacts:
    """Calendar and expiration facts for one cycle (mech-calendar plan step 8).

    A None fact is unknown, never zero, and the reason field beside it says why.
    The cash close and the index-options close are different facts.
    """

    product_id: str | None
    holiday_semantics: str  # full_closure / early_close / unknown / none_scheduled
    holiday_unavailable_reason: str | None
    weekday: str
    session: str
    as_of_et: time
    cash_close_et: time | None
    clock_unavailable_reason: str | None
    index_options_close_et: time | None
    index_options_close_unavailable_reason: str | None
    front_expiration: date | None
    front_root: str | None
    front_dte: int | None
    front_settles_utc: datetime | None
    front_unavailable_reason: str | None
    front_volume_ratio: float | None
    front_rank: int | None
    baseline_sessions: int | None
    baseline_unavailable_reason: str | None
    front_abs_gex_vol_ratio: float | None
    gamma_ratio_unavailable_reason: str | None
    largest: LargestBlockFacts | None
    largest_unavailable_reason: str | None
    next_monthly_termination_dte: int | None
    next_monthly_termination_unavailable_reason: str | None


@dataclass(frozen=True)
class SynthInputs:
    """The distilled panel/fusion/ctx/ladder state feeding synthesis (§1.1).

    Every field is LOCKED by the build sheet. The module never touches ctx
    directly — the Commit-B adapter binds ctx keys into these concepts. All
    optional concepts are None when absent (totality contract).
    """

    # From fusion
    dominant_side: str  # LONG / SHORT / TIE / NONE
    long_dims: int
    short_dims: int
    flow_agreement: str  # COHERENT / INTERNAL_DISAGREE / INCONCLUSIVE / WARMING / STALE_CLOCK / EMERGING
    flow_direction: str  # LONG / SHORT / NEUTRAL
    flow_quality: str

    # From findings (per key, None when absent/degraded)
    findings: dict[str, Finding | None] = field(default_factory=dict)

    # From ctx
    price: float | None = None
    vah: float | None = None
    val: float | None = None
    poc: float | None = None
    svi_pressure_price_divergence: bool = False
    delta_divergent_timeframes: tuple[str, ...] = ()
    absorption_events: tuple[AbsorptionEvent, ...] = ()
    sweep_events: tuple[SweepEvent, ...] = ()
    options_regime: str | None = None  # MOMENTUM / MEAN_REVERSION / None
    call_wall: float | None = None
    put_wall: float | None = None
    value_reject_active: bool = False
    calendar_next: CalendarNext | None = None
    calendar_facts: CalendarFacts | None = None

    # From ladder
    trend_1h: str | None = None
    trend_30m: str | None = None
    vol_30m: str | None = None


@dataclass(frozen=True)
class SynthParams:
    """Per-product constants (§1.1)."""

    tick_size: float
    level_grid: float


@dataclass(frozen=True)
class SqueezeCarry:
    """The standing squeeze watch carried in from ``BiasStatusTracker`` (§1.7).

    ``direction`` is the currently-armed LONG / SHORT direction. ``None`` carry
    (nothing armed) is represented by passing ``carry=None`` to synthesis.
    """

    direction: str


# ── Output ────────────────────────────────────────────────────────────────────


@dataclass
class MechDirective:
    """The synthesized directive — every ``<brief_directive>`` field + digest.

    ``directive_block`` is the exact text rendered by ``render_directive_block``;
    ``digest_text`` is the sectioned human brief. ``rules_fired`` records every
    fired-or-suspended conflict rule.
    """

    regime: str
    bias: str
    conviction: str
    primary_p: float
    dimensions_aligned: int
    invalidation: str
    squeeze_watch: str
    alt1_bias: str
    alt1_p: float
    alt1_activation: str
    alt2_bias: str
    alt2_p: float
    alt2_activation: str
    rules_fired: list[str]
    digest_text: str
    directive_block: str


# ── Finding accessors (degraded / absent → None) ─────────────────────────────


def _fstate(f: Finding | None) -> str | None:
    if f is None or f.degraded:
        return None
    return f.state


def _flevel(f: Finding | None) -> float | None:
    if f is None or f.degraded:
        return None
    return f.primary_level


def _frole(f: Finding | None) -> str | None:
    if f is None or f.degraded or f.primary_level_role is None:
        return None
    return f.primary_level_role.upper()


def _round_tick(x: float, tick: float) -> float:
    if tick <= 0:
        return x
    return round(x / tick) * tick


def _fmt_price(x: float, tick: float) -> str:
    return f"{_round_tick(x, tick):.2f}"


def _round05(x: float) -> float:
    return round(round(x / 0.05) * 0.05, 2)


# ── Synthesis ────────────────────────────────────────────────────────────────


def synthesize_directive(
    inputs: SynthInputs,
    params: SynthParams,
    carry: SqueezeCarry | None,
) -> MechDirective:
    """Synthesize the mechanical directive (§1.2–§1.8). PURE and TOTAL."""
    findings = inputs.findings or {}
    # Totality contract (A.1): a None event list degrades to empty — never raises
    # at the R1/R2/R7 iteration sites (same idiom as ``inputs.findings or {}``).
    absorption_events = inputs.absorption_events or ()
    sweep_events = inputs.sweep_events or ()
    svi = findings.get("svi")
    delta = findings.get("cumulative_delta")
    liq = findings.get("liquidity")
    # No `options` local: alone among the six dimensions it reaches synthesis
    # PRE-DERIVED as `inputs.options_regime`, which is what the archetype-D gate
    # and R5 read, so `findings["options"]` carries nothing the rules need.
    large = findings.get("large_trades")
    vp = findings.get("volume_profile")

    price = inputs.price
    vah = inputs.vah
    val = inputs.val
    poc = inputs.poc
    grid = params.level_grid
    tick = params.tick_size
    near = 3 * grid

    dominant = inputs.dominant_side
    flow_long = inputs.flow_direction == "LONG" and inputs.flow_agreement == "COHERENT"
    flow_short = inputs.flow_direction == "SHORT" and inputs.flow_agreement == "COHERENT"
    archetype_d = (
        carry is not None
        and carry.direction == inputs.flow_direction
        and inputs.options_regime == "MOMENTUM"
    )

    # ── Reversal gate (§1.2 / §1.3) — computed BEFORE R1–R8. ──────────────────
    rev_count = 0
    if _fstate(svi) == "ABSORBING":
        rev_count += 1
    if _fstate(delta) == "DIVERGENT":
        rev_count += 1
    if _fstate(large) in {"ABSORBED", "CLIMAX"}:
        rev_count += 1
    if _fstate(liq) == "ABSORPTION_WALL":
        rev_count += 1

    if inputs.trend_1h in _TREND_LABELS:
        pt = inputs.trend_1h
    elif inputs.trend_30m in _TREND_LABELS:
        pt = inputs.trend_30m
    else:
        pt = None

    pt_opposes = (dominant == "LONG" and pt in _TREND_DOWN) or (
        dominant == "SHORT" and pt in _TREND_UP
    )

    # F1 lets a lone directional flow leg make ``dominant_side`` directional, which
    # is the precondition of the reversal gate that SUSPENDS R3 and R8. Both halves
    # of the guard are load-bearing. Blocker A1-5 and the three rejected shapes: D258.
    flow_carriers = sum(
        1
        for f in (svi, delta)
        if f is not None and not f.degraded and f.bias in {"LONG", "SHORT"}
    )
    dom_dims = inputs.long_dims if dominant == "LONG" else inputs.short_dims
    opp_dims = inputs.short_dims if dominant == "LONG" else inputs.long_dims
    lone_leg_carries_dominant = (
        inputs.flow_agreement == "COHERENT"
        and inputs.flow_direction == dominant
        and flow_carriers < 2
        and dom_dims - 1 <= opp_dims
    )

    reversal_candidate = (
        dominant in {"LONG", "SHORT"}
        and rev_count >= 1
        and pt_opposes
        and not lone_leg_carries_dominant
    )

    def _dims_for_side(side: str) -> int:
        if side == "LONG":
            return inputs.long_dims
        if side == "SHORT":
            return inputs.short_dims
        return 0

    # ── R1–R8 raw conditions (§1.2). ─────────────────────────────────────────
    # R1 flow-vs-absorption (highest priority).
    r1 = False
    if price is not None:
        if flow_long:
            for e in absorption_events:
                if (
                    e.outcome == "HELD"
                    and (e.role or "").upper() == "RESISTANCE"
                    and e.price is not None
                    and e.age_seconds is not None
                    and e.age_seconds <= 1800
                    and price < e.price <= price + near
                ):
                    r1 = True
                    break
        if not r1 and flow_short:
            for e in absorption_events:
                if (
                    e.outcome == "HELD"
                    and (e.role or "").upper() == "SUPPORT"
                    and e.price is not None
                    and e.age_seconds is not None
                    and e.age_seconds <= 1800
                    and price - near <= e.price < price
                ):
                    r1 = True
                    break

    # R2 flow-vs-book-defense (ABSORPTION_WALL finding), UNLESS eaten.
    r2_base = False
    liq_level = _flevel(liq)
    liq_role = _frole(liq)
    if price is not None and liq_level is not None and _fstate(liq) == "ABSORPTION_WALL":
        wall_hit = False
        if flow_long and liq_role == "RESISTANCE" and price < liq_level <= price + near:
            wall_hit = True
        elif flow_short and liq_role == "SUPPORT" and price - near <= liq_level < price:
            wall_hit = True
        if wall_hit:
            eaten = False
            for e in absorption_events:
                if (
                    e.outcome == "BROKEN"
                    and e.price is not None
                    and abs(e.price - liq_level) <= grid
                    and e.age_seconds is not None
                    and e.age_seconds <= 900
                ):
                    eaten = True
                    break
            if not eaten:
                for s in sweep_events:
                    if (
                        s.price is not None
                        and abs(s.price - liq_level) <= grid
                        and s.age_seconds is not None
                        and s.age_seconds <= 900
                    ):
                        eaten = True
                        break
            r2_base = not eaten

    # R3 price-delta / pressure divergence.
    r3_raw = (
        inputs.svi_pressure_price_divergence
        or _fstate(svi) == "ABSORBING"
        or _fstate(delta) == "DIVERGENT"
    )

    # R4 internal flow disagreement.
    r4_base = (
        inputs.flow_agreement == "INTERNAL_DISAGREE"
        and _dims_for_side(dominant) < 2
    )

    # R5 options fade — flow points AWAY from the nearer wall.
    r5 = False
    if inputs.options_regime == "MEAN_REVERSION" and price is not None:
        cw, pw = inputs.call_wall, inputs.put_wall
        nearer = None
        if cw is None and pw is not None:
            nearer = "put"
        elif pw is None and cw is not None:
            nearer = "call"
        elif cw is not None and pw is not None:
            # Equidistant-wall tie: at the exact midpoint there is no nearer
            # wall, so R5's premise is undefined and it fires for NEITHER
            # direction (R5_TIE_RESOLUTION in the sheet, operator 2026-07-17).
            d_put, d_call = abs(pw - price), abs(cw - price)
            if d_put < d_call:
                nearer = "put"
            elif d_call < d_put:
                nearer = "call"
        if inputs.flow_direction == "LONG" and nearer == "put":
            r5 = True
        elif inputs.flow_direction == "SHORT" and nearer == "call":
            r5 = True

    # R6 chop / no-trend. Clause 1 measures chop directly and is NOT exempted;
    # clause 2 infers it from position, whose own premise a labelled trend
    # falsifies, so F2 stands only that arm down (fix-plan-2026-08-20, D326).
    r6 = _fstate(svi) == "CHOPPY"
    if (
        not r6
        and pt is None
        and vah is not None
        and val is not None
        and price is not None
        and poc is not None
        and val <= price <= vah
        and abs(price - poc) <= 0.25 * (vah - val)
    ):
        r6 = True

    # R7 sweep into emptiness.
    r7 = (
        any(
            s.age_seconds is not None and s.age_seconds <= 600
            for s in sweep_events
        )
        and _fstate(large) in {"NEUTRAL", "TWO_SIDED", "ABSORBED", None}
        and _fstate(liq) == "BREAKOUT"
    )

    # R8 overextension from value.
    r8_raw = False
    if (
        vah is not None
        and val is not None
        and price is not None
        and (price > vah + (vah - val) or price < val - (vah - val))
        and _fstate(vp) != "CONTINUATION"
    ):
        r8_raw = True

    # F7: the CONTINUATION escape above is dead, so R8 refused every trend that
    # carries out of value. The trend supplies the escape instead, PAIRED to the
    # side price left value on. r8_raw is left raw for the suspension below. D332.
    r8_trend_carries = r8_raw and (
        (price > vah and pt in _TREND_UP) or (price < val and pt in _TREND_DOWN)
    )

    # ── Assemble fired rules + WAIT-class outcome (§1.2). ─────────────────────
    fired: list[tuple[str, str]] = []
    wait_class = False

    if r1:
        wait_class = True
        fired.append(("R1", "flow absorbed at HELD level near price — WAIT"))

    if r2_base:
        if archetype_d:
            fired.append(("R2", "suspended (archetype D — consumed wall is squeeze fuel)"))
        else:
            wait_class = True
            fired.append(("R2", "stacked book defense above/below price — WAIT"))

    if r3_raw and not reversal_candidate:
        wait_class = True
        fired.append(("R3", "price/delta or pressure divergence — WAIT, reversal risk"))

    if r4_base:
        if archetype_d:
            fired.append(("R4", "suspended (archetype D — squeeze runs without fresh initiative)"))
        else:
            wait_class = True
            fired.append(("R4", "internal flow disagreement, no dim carries to >=2 — WAIT"))

    if r5:
        fired.append(("R5", "options MEAN_REVERSION, flow fades nearer wall — downgrade one tier"))

    if r6:
        wait_class = True
        fired.append(("R6", "chop / rotation inside value — BALANCE, WAIT"))

    if r7:
        fired.append(("R7", "sweep into emptiness, no book confirmation — cap WEAK, block continuation"))

    if r8_raw and not reversal_candidate and not r8_trend_carries:
        wait_class = True
        fired.append(("R8", "overextension from value — WAIT, fade-to-value"))

    if r8_trend_carries and not reversal_candidate:
        fired.append(("R8", "suspended (price trend carries the excursion)"))

    if reversal_candidate and (r3_raw or r8_raw):
        fired.append(("R3/R8", "suspended (reversal candidate)"))

    # ── Regime selection (§1.3). ─────────────────────────────────────────────
    if wait_class:
        regime = "BALANCE"
    else:
        regime = _select_regime(
            reversal_candidate=reversal_candidate,
            dominant=dominant,
            pt=pt,
            rev_count=rev_count,
            flow_agreement=inputs.flow_agreement,
            svi_state=_fstate(svi),
            r3_raw=r3_raw,
            r7=r7,
            vol_30m=inputs.vol_30m,
            vah=vah,
            val=val,
            price=price,
        )

    if regime in {"CONTINUATION_UP", "REVERSAL_BOTTOM"}:
        bias = "LONG"
    elif regime in {"CONTINUATION_DOWN", "REVERSAL_TOP"}:
        bias = "SHORT"
    else:
        bias = "NEUTRAL"

    # ── Conviction (§1.4) + R5/R7 modifiers. ─────────────────────────────────
    n = _dims_for_side(bias) if bias in {"LONG", "SHORT"} else 0
    if wait_class or n == 0:
        conviction = "WAIT"
    elif n >= 3:
        conviction = "STRONG"
    elif n == 2:
        conviction = "MODERATE"
    else:
        conviction = "WEAK"

    if r5:
        conviction = {
            "STRONG": "MODERATE",
            "MODERATE": "WEAK",
            "WEAK": "WEAK",
            "WAIT": "WAIT",
        }[conviction]
    if r7:
        conviction = {
            "STRONG": "WEAK",
            "MODERATE": "WEAK",
            "WEAK": "WEAK",
            "WAIT": "WAIT",
        }[conviction]

    # R3b (D610): keeps the continuation and its side, one tier down; stays out of p -= 0.05.
    if inputs.delta_divergent_timeframes and regime in {"CONTINUATION_UP", "CONTINUATION_DOWN"}:
        conviction = {
            "STRONG": "MODERATE",
            "MODERATE": "WEAK",
            "WEAK": "WEAK",
            "WAIT": "WAIT",
        }[conviction]
        tfs = ", ".join(inputs.delta_divergent_timeframes)
        fired.append(("R3b", f"delta and price disagree on {tfs} — downgrade one tier"))

    # ── primary_p (§1.5). ────────────────────────────────────────────────────
    base_p = {"STRONG": 0.65, "MODERATE": 0.55, "WEAK": 0.40, "WAIT": 0.30}[conviction]
    p = base_p
    if inputs.flow_agreement == "COHERENT":
        p += 0.05
    if n >= 4:
        p += 0.05
    if r5 or r7:
        p -= 0.05
    p = min(0.75, max(0.30, p))
    primary_p = _round05(p)

    # ── Invalidation + activations (§1.6). ───────────────────────────────────
    invalidation = _select_invalidation(
        regime=regime,
        dominant=dominant,
        price=price,
        vah=vah,
        val=val,
        liq_level=liq_level,
        liq_role=liq_role,
        vp_level=_flevel(vp),
        tick=tick,
    )

    # ── Alternatives (§1.5 + §1.6). ──────────────────────────────────────────
    if bias == "LONG":
        alt1_bias = "SHORT"
    elif bias == "SHORT":
        alt1_bias = "LONG"
    else:  # NEUTRAL primary → alt1 = breakout in dominant lean (else LONG)
        alt1_bias = dominant if dominant in {"LONG", "SHORT"} else "LONG"

    if bias in {"LONG", "SHORT"}:
        alt2_bias = "NEUTRAL"
    else:  # NEUTRAL primary → alt2 = breakout opposite to alt1
        alt2_bias = "SHORT" if alt1_bias == "LONG" else "LONG"

    rem = round(0.95 - primary_p, 2)
    alt1_p = _round05(rem * 0.6)
    alt2_p = round(rem - alt1_p, 2)

    # alt1 activation == the primary invalidation token (consistency by construction).
    alt1_activation = invalidation
    alt2_activation = _alt2_activation(
        alt2_bias=alt2_bias, vah=vah, val=val, price=price, grid=grid, tick=tick
    )

    rules_fired = [f"{rid} {note}" for rid, note in fired]

    # ── squeeze_watch (§1.7). ────────────────────────────────────────────────
    squeeze_watch = _squeeze_watch(
        pt=pt,
        large_state=_fstate(large),
        svi_state=_fstate(svi),
        carry=carry,
    )

    digest_text = _build_digest(
        regime=regime,
        conviction=conviction,
        primary_p=primary_p,
        invalidation=invalidation,
        price_trend=pt,
        alt1_bias=alt1_bias,
        alt1_p=alt1_p,
        alt1_activation=alt1_activation,
        alt2_bias=alt2_bias,
        alt2_p=alt2_p,
        alt2_activation=alt2_activation,
        findings=findings,
        fired=fired,
        vah=vah,
        val=val,
        poc=poc,
        call_wall=inputs.call_wall,
        put_wall=inputs.put_wall,
        calendar_next=inputs.calendar_next,
        calendar_facts=inputs.calendar_facts,
    )

    directive = MechDirective(
        regime=regime,
        bias=bias,
        conviction=conviction,
        primary_p=primary_p,
        dimensions_aligned=n,
        invalidation=invalidation,
        squeeze_watch=squeeze_watch,
        alt1_bias=alt1_bias,
        alt1_p=alt1_p,
        alt1_activation=alt1_activation,
        alt2_bias=alt2_bias,
        alt2_p=alt2_p,
        alt2_activation=alt2_activation,
        rules_fired=rules_fired,
        digest_text=digest_text,
        directive_block="",
    )
    directive.directive_block = render_directive_block(directive)
    return directive


def _select_regime(
    *,
    reversal_candidate: bool,
    dominant: str,
    pt: str | None,
    rev_count: int,
    flow_agreement: str,
    svi_state: str | None,
    r3_raw: bool,
    r7: bool,
    vol_30m: str | None,
    vah: float | None,
    val: float | None,
    price: float | None,
) -> str:
    """§1.3 selection cascade — evaluated only when NO WAIT-class rule fired."""
    # 1. reversal (checked before continuation).
    if reversal_candidate:
        if dominant == "SHORT" and pt in _TREND_UP and rev_count >= 1:
            return "REVERSAL_TOP"
        if dominant == "LONG" and pt in _TREND_DOWN and rev_count >= 1:
            return "REVERSAL_BOTTOM"

    # 2. continuation (R7 blocks CONTINUATION_* per §1.2 R7). The trend terms are
    # the price vote and F2 added them; refusing falls through to BALANCE rather
    # than flipping side. Non-opposition, not agreement: fix-plan-2026-08-20, D326.
    if not r7:
        if (
            dominant == "LONG"
            and flow_agreement == "COHERENT"
            and svi_state in {"TRENDING_LONG", "DRIFT_LONG"}
            and not r3_raw
            and pt not in _TREND_DOWN
        ):
            return "CONTINUATION_UP"
        if (
            dominant == "SHORT"
            and flow_agreement == "COHERENT"
            and svi_state in {"TRENDING_SHORT", "DRIFT_SHORT"}
            and not r3_raw
            and pt not in _TREND_UP
        ):
            return "CONTINUATION_DOWN"

    # 3. coiling.
    if (
        vol_30m == "QUIET"
        and vah is not None
        and val is not None
        and price is not None
        and val <= price <= vah
        and svi_state in {"NEUTRAL", "DRIFT_LONG", "DRIFT_SHORT"}
    ):
        return "COILING"

    # 4. balance.
    return "BALANCE"


def _select_invalidation(
    *,
    regime: str,
    dominant: str,
    price: float | None,
    vah: float | None,
    val: float | None,
    liq_level: float | None,
    liq_role: str | None,
    vp_level: float | None,
    tick: float,
) -> str:
    """§1.6 priority-ordered invalidation selection — first row whose inputs exist."""
    if regime == "CONTINUATION_UP":
        if (
            liq_level is not None
            and liq_role == "SUPPORT"
            and price is not None
            and liq_level < price
        ):
            return f"ABSORPTION_BROKEN@{_fmt_price(liq_level, tick)}#support"
        if val is not None:
            return f"PRICE_CLOSE:BELOW@{_fmt_price(val, tick)}"
        return "DELTA_FLIP:SHORT"

    if regime == "CONTINUATION_DOWN":
        if (
            liq_level is not None
            and liq_role == "RESISTANCE"
            and price is not None
            and liq_level > price
        ):
            return f"ABSORPTION_BROKEN@{_fmt_price(liq_level, tick)}#resistance"
        if vah is not None:
            return f"PRICE_CLOSE:ABOVE@{_fmt_price(vah, tick)}"
        return "DELTA_FLIP:LONG"

    if regime == "REVERSAL_TOP":
        above = [
            lvl
            for lvl in (liq_level, vp_level)
            if lvl is not None and price is not None and lvl > price
        ]
        if above:
            return f"PRICE_CLOSE:ABOVE@{_fmt_price(max(above), tick)}"
        return "SVI_REGIME:TRENDING_LONG"

    if regime == "REVERSAL_BOTTOM":
        below = [
            lvl
            for lvl in (liq_level, vp_level)
            if lvl is not None and price is not None and lvl < price
        ]
        if below:
            return f"PRICE_CLOSE:BELOW@{_fmt_price(min(below), tick)}"
        return "SVI_REGIME:TRENDING_SHORT"

    # BALANCE / COILING — VALUE_ACCEPT in the lean direction (@VAH/@VAL documentary alias).
    if dominant == "SHORT":
        return "VALUE_ACCEPT:BELOW@VAL"
    return "VALUE_ACCEPT:ABOVE@VAH"


def _alt2_activation(
    *,
    alt2_bias: str,
    vah: float | None,
    val: float | None,
    price: float | None,
    grid: float,
    tick: float,
) -> str:
    """§1.6 alt2 activation token."""
    if alt2_bias == "NEUTRAL":
        return "SVI_REGIME:CHOPPY"
    if alt2_bias == "LONG":
        if vah is not None:
            return "VALUE_ACCEPT:ABOVE@VAH"
        if price is not None:
            return f"PRICE_CLOSE:ABOVE@{_fmt_price(price + 2 * grid, tick)}"
        return "VALUE_ACCEPT:ABOVE@VAH"
    # SHORT breakout
    if val is not None:
        return "VALUE_ACCEPT:BELOW@VAL"
    if price is not None:
        return f"PRICE_CLOSE:BELOW@{_fmt_price(price - 2 * grid, tick)}"
    return "VALUE_ACCEPT:BELOW@VAL"


def _squeeze_watch(
    *,
    pt: str | None,
    large_state: str | None,
    svi_state: str | None,
    carry: SqueezeCarry | None,
) -> str:
    """§1.7 — arm / supersede / carry / NONE.

    Arm LONG when prior trend is down AND (large ABSORBED/CLIMAX OR svi ABSORBING);
    SHORT mirror. A new arm supersedes the opposite carry; else carry the incoming
    value forward unchanged (re-state — an omitted squeeze_watch silently disarms);
    NONE when nothing is armed and no carry.
    """
    exhaustion = large_state in {"ABSORBED", "CLIMAX"} or svi_state == "ABSORBING"
    if pt in _TREND_DOWN and exhaustion:
        return "LONG"
    if pt in _TREND_UP and exhaustion:
        return "SHORT"
    if carry is not None and carry.direction in {"LONG", "SHORT"}:
        return carry.direction
    return "NONE"


def _build_digest(
    *,
    regime: str,
    conviction: str,
    primary_p: float,
    invalidation: str,
    price_trend: str | None,
    alt1_bias: str,
    alt1_p: float,
    alt1_activation: str,
    alt2_bias: str,
    alt2_p: float,
    alt2_activation: str,
    findings: dict[str, Finding | None],
    fired: list[tuple[str, str]],
    vah: float | None,
    val: float | None,
    poc: float | None,
    call_wall: float | None,
    put_wall: float | None,
    calendar_next: CalendarNext | None,
    calendar_facts: CalendarFacts | None,
) -> str:
    """§1.8 — five templated sections, six with CALENDAR FACTS. No prose beyond these constants.

    Accurate as of M3. It was NOT before: until then the KEY EVIDENCE dimension
    lines spliced ``findings[key].one_line`` — raw specialist LLM prose — into an
    otherwise mechanical digest, and this docstring was a known lie. Every string
    the digest can now emit is a module constant.
    """
    sentence = _PRIMARY_SENTENCE[regime].format(
        invalidation=invalidation, trend=_TREND_CLAUSE[price_trend]
    )
    primary = (
        "## PRIMARY HYPOTHESIS\n"
        f"{sentence} Confidence: {_CONFIDENCE_LABEL[conviction]}"
    )
    # Ruling 5: a WAIT probability is a template constant, not a measured
    # stand-aside rate, so it is not published. primary_p stays on the object.
    if conviction != "WAIT":
        primary += f" · Probability: {primary_p:.2f}"

    alternatives = "## ALTERNATIVE HYPOTHESES\n" + "\n".join(
        f"- {b} — P: {p:.2f} — Activates on: {a}"
        for b, p, a in (
            (alt1_bias, alt1_p, alt1_activation),
            (alt2_bias, alt2_p, alt2_activation),
        )
    )

    evidence_lines: list[str] = []
    for key in _EVIDENCE_ORDER:
        f = findings.get(key)
        # No `and f.one_line` guard any more (M3): the line is rendered from the
        # finding's typed fields, so a specialist whose ONE_LINE regex missed is
        # no longer silently dropped out of KEY EVIDENCE entirely.
        if f is not None and not f.degraded:
            evidence_lines.append(f"- [{_EVIDENCE_LABEL[key]}] {_evidence_sentence(key, f)}")
        if len(evidence_lines) >= 5:
            break
    candles = findings.get("candles")
    if candles is not None and not candles.degraded:
        evidence_lines.append(
            f"- [{_EVIDENCE_LABEL['candles']}] {_evidence_sentence('candles', candles)}"
        )
    for rid, note in fired:
        evidence_lines.append(f"- [CONFLICT {rid}] {note}")
    evidence = "## KEY EVIDENCE" + ("\n" + "\n".join(evidence_lines) if evidence_lines else "")

    level_lines: list[str] = []
    for key in _EVIDENCE_ORDER:
        f = findings.get(key)
        if f is not None and not f.degraded and f.primary_level is not None:
            role = f.primary_level_role or "level"
            level_lines.append(f"- {f.primary_level:.1f} ({key}, {role})")
    if vah is not None:
        level_lines.append(f"- {vah:.1f} (VAH)")
    if poc is not None:
        level_lines.append(f"- {poc:.1f} (POC)")
    if val is not None:
        level_lines.append(f"- {val:.1f} (VAL)")
    if call_wall is not None:
        level_lines.append(f"- {call_wall:.1f} (call_wall)")
    if put_wall is not None:
        level_lines.append(f"- {put_wall:.1f} (put_wall)")
    levels = "## KEY LEVELS & TRIGGERS" + (
        "\n" + "\n".join(level_lines) if level_lines else ""
    )

    action = "## ACTION WINDOW\nNext scheduled read in ~60 min."
    # Totality contract: emit the CAUTION line only on a complete, imminent read —
    # a nameless entry is a degraded calendar read, so omit the line. minutes_until
    # renders raw per the §1.8 "{minutes_until}" template (no int() truncation).
    if (
        calendar_next is not None
        and calendar_next.minutes_until is not None
        and calendar_next.minutes_until <= 60
        and calendar_next.name is not None
    ):
        action += (
            f"\nCAUTION: {calendar_next.name} ({calendar_next.impact}) in "
            f"{calendar_next.minutes_until} min — expect volatility, stand "
            "down into the print."
        )

    sections = [primary, alternatives, evidence, levels]
    if calendar_facts is not None:
        sections.append(_calendar_section(calendar_facts))
    return "\n\n".join([*sections, action])


# Provisional wording (mech-calendar plan step 9); the operator ratifies it before any deploy.
_GC_FRIDAY_PRIOR = (
    "GC FRIDAY: 09:30 to 10:30 ET has run about 20 percent above its own normal and "
    "14:00 to 16:00 ET about 15 percent below, on 17 Fridays; a weakly held prior on "
    "activity, not a permission or a prohibition"
)
_GC_FRIDAY_PRIOR_ENDS_ET = time(14, 0)


def _unknown(reason: str | None) -> str:
    return f"unknown ({reason})" if reason else "unknown"


def _expiry_line(facts: CalendarFacts) -> str:
    """Render EXPIRY; every None fact reads as unknown with its reason, never as a number."""
    if facts.front_expiration is None:
        return f"EXPIRY: front block {_unknown(facts.front_unavailable_reason)}"
    settles = (
        f"settles {facts.front_settles_utc:%H:%M} UTC"
        if facts.front_settles_utc is not None
        else "settlement time unknown"
    )
    if (
        facts.front_volume_ratio is not None
        and facts.front_rank is not None
        and facts.baseline_sessions is not None
    ):
        volume = (
            f"traded volume {facts.front_volume_ratio:.2f} times its "
            f"{facts.baseline_sessions}-session norm by this time of day "
            f"(rank {facts.front_rank} of {facts.baseline_sessions + 1})"
        )
    else:
        volume = f"traded volume {_unknown(facts.baseline_unavailable_reason)}"
    if facts.front_abs_gex_vol_ratio is not None:
        gamma = f"volume-weighted gamma {facts.front_abs_gex_vol_ratio:.2f} times its norm (provisional)"
    else:
        gamma = f"volume-weighted gamma {_unknown(facts.gamma_ratio_unavailable_reason)}"
    return (
        f"EXPIRY: front block {facts.front_expiration.isoformat()} "
        f"({facts.front_dte} DTE) {settles}; {volume}; {gamma}"
    )


def _calendar_section(facts: CalendarFacts) -> str:
    """Render CALENDAR FACTS: EXPIRY always, BLOCK and GC FRIDAY only when their facts hold."""
    lines = [_expiry_line(facts)]
    largest = facts.largest
    if largest is not None and largest.matches_rule:
        lines.append(
            f"BLOCK: largest listed block {largest.expiration.isoformat()}, "
            f"{largest.oi_share * 100:.0f} percent of open interest in blocks expiring after today"
        )
    if (
        facts.product_id == "GC"
        and facts.weekday == "FRIDAY"
        and facts.session == "NEW_YORK"
        and facts.as_of_et < _GC_FRIDAY_PRIOR_ENDS_ET
        and facts.holiday_semantics == "none_scheduled"
    ):
        lines.append(_GC_FRIDAY_PRIOR)
    return "## CALENDAR FACTS\n" + "\n".join(lines)


def render_directive_block(d: MechDirective) -> str:
    """Render the exact ``<brief_directive>`` block (schema market_macro.md:227-238).

    The SINGLE renderer — tests round-trip its output through
    ``parse_brief_directive``.
    """
    return "\n".join(
        [
            "<brief_directive>",
            f"regime: {d.regime}",
            f"bias: {d.bias}",
            f"conviction: {d.conviction}",
            f"primary_p: {d.primary_p:.2f}",
            f"dimensions_aligned: {d.dimensions_aligned}",
            f"invalidation: {d.invalidation}",
            f"squeeze_watch: {d.squeeze_watch}",
            "alternatives:",
            f"- bias: {d.alt1_bias} ; p: {d.alt1_p:.2f} ; activation: {d.alt1_activation}",
            f"- bias: {d.alt2_bias} ; p: {d.alt2_p:.2f} ; activation: {d.alt2_activation}",
            "</brief_directive>",
        ]
    )

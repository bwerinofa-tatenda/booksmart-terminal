"""Mechanical dimension classifiers: Phase 2 of the mechanization sprint (D1).

Deterministic replacements for the six LLM specialists' STATE and bias, each
returning the existing ``Finding`` so nothing downstream changes shape. Pure:
no I/O, DB, network, LLM or hardcoded product threshold. LIVE, not shadow,
since Phase 4a wired it (``docs/mech-sprint-decision-log.md`` section 1).

The trap when adding one: the VOTE is ``finding.bias``, not ``finding.state``,
so a correct STATE with ``bias=None`` casts no vote and conviction is WAIT
every cycle (CORRECTION 2026-08-04 in
``docs/mech-sprint-implementation-plan.md``). Every key's ``DEFER_STATE`` is
also a real state, so only ``degraded`` separates them (A3, T23 in
``docs/work-inventory.md``). Two STATEs are unreachable by design:
``docs/mech-dimension-feasibility.md`` sections 6 and 7.
"""

from __future__ import annotations

import logging
import re
from datetime import datetime
from typing import Any

from booksmart.ai import prompt_builder
from booksmart.ai.context_engine import (
    _SVI_STALL_SECONDS,
    ContextEngine,
    _svi_update_age_seconds,
)
from booksmart.ai.specialists.contract import DEFER_STATE, Finding
from booksmart.core.types import HedgingDirection, HedgingRegime
from booksmart.indicators.candles.model import lean_of
from booksmart.indicators.delta.reward import axis_r_verdict
from booksmart.options.engine import OptionsEngine

__all__ = [
    "classify_candles",
    "classify_cumulative_delta",
    "classify_large_trades",
    "classify_liquidity",
    "classify_options",
    "classify_svi",
    "classify_volume_profile",
]


# ── Finding builders ─────────────────────────────────────────────────────────

# One sentence per DEFER failure class: the card renders ``one_line``, so a DEFER
# carrying none is a blank row rather than a stated reason. An unmapped class gets
# a generated sentence. Ruling: tasks/specialist-panel-fixes-2026-08-28.md.
_DEFER_LINE: dict[str, str] = {
    "stale_clock": "The SVI volume clock is not advancing, so its label is stale.",
    "warmup": "SVI has too few completed volume buckets for a directional read.",
    "unmapped_regime": "The SVI tracker returned a regime this classifier cannot map.",
    "reward_check_unavailable": "No timeframe carried the data a reward check needs.",
    "book_regime_unknown": "No book event fired and the heatmap reports no regime.",
    "hedging_data_stale": "The hedging-pressure read is outside its coverage horizon.",
    "hedging_regime_unavailable": "Hedging pressure reports no usable gamma regime.",
    "unmapped_hedging_direction": "Hedging pressure returned an unmapped direction.",
    "wall_geometry_unavailable": "Both walls are not located, so wall gravity is unmeasured.",
    "wall_gravity_unavailable": "Hedging pressure carries no wall gravity.",
    "alert_fields_missing": "The latest large print carries no usable side or price.",
    "absorption_at_levels_absent": "A large print is live with nothing to judge it against.",
    "absorption_level_unmatched": "The latest large print sits at no tracked book level.",
    "broken_without_followthrough": "The print broke its level but no follow-through fired.",
    "absorption_outcome_unknown": "The book verdict at the print's level is unreliable.",
    "developing_va_disabled": "The developing value area is switched off for this product.",
    "developing_va_unimplemented": "No mechanical rule is implemented for volume profile yet.",
    "candles_stale": "The candle read is older than two hours, so it is not used this cycle.",
    "candles_incomplete": (
        "The candle read is missing a closed 4h or 30m candle, so it names no relation "
        "this cycle."
    ),
    "classifier_error": "This dimension's classifier raised, so it has no read this cycle.",
    "no_own_input": "This dimension received none of its own inputs this cycle.",
}


def _mech_finding(
    key: str,
    state: str,
    bias: str,
    *,
    one_line: str,
    primary_level: float | None = None,
    primary_level_role: str | None = None,
) -> Finding:
    """A determined, non-degraded mechanical Finding.

    ``bias`` and ``one_line`` are both REQUIRED, for the same reason: the panel
    reads each directly, so an omitted one is silent rather than wrong.
    ``one_line`` states the predicate that fired, never advice. ``trajectory``
    stays unset because ctx carries no deterministic one. ``## KEY EVIDENCE`` is
    unaffected: it renders from a template table, not from this sentence.
    """
    return Finding(
        specialist_key=key,
        bias=bias,
        state=state,
        trajectory=None,
        confidence=None,
        one_line=one_line,
        report=None,
        primary_level=primary_level,
        primary_level_role=primary_level_role,
        degraded=False,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=None,
        raw="",
    )


def _defer(key: str, failure_class: str) -> Finding:
    """The typed DEFER finding for an undeterminable state.

    Mirrors ``specialists.runtime._defer_finding`` — NEUTRAL bias, the key's
    ``DEFER_STATE``, ``degraded=True`` — without importing the LLM runtime this
    module exists to replace (Phase 6 deletes it). The ``one_line`` fallback
    mirrors it too: an unmapped class degrades to a sentence naming itself, never
    to a blank card.
    """
    return Finding(
        specialist_key=key,
        bias="NEUTRAL",
        state=DEFER_STATE[key],
        trajectory=None,
        confidence=None,
        one_line=_DEFER_LINE.get(failure_class, f"No read this cycle ({failure_class})."),
        report=None,
        primary_level=None,
        primary_level_role=None,
        degraded=True,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=failure_class,
        raw="",
    )


# ── svi ──────────────────────────────────────────────────────────────────────
# Identity map on ``ctx["svi"]["flow_regime"]``; ``SVITracker._classify_regime`` has
# already chosen. Single point of failure: ``_select_regime`` gates ``CONTINUATION_*``.

_SVI_BIAS: dict[str, str] = {
    "TRENDING_LONG": "LONG",
    "DRIFT_LONG": "LONG",
    "TRENDING_SHORT": "SHORT",
    "DRIFT_SHORT": "SHORT",
    "ABSORBING": "NEUTRAL",
    "CHOPPY": "NEUTRAL",
    "NEUTRAL": "NEUTRAL",
}

# The predicate ``SVITracker._classify_regime`` actually applied, in words. Keyed
# on the regime rather than the bias, so the three NEUTRAL-bias members stay
# distinct: absorption, chop and a quiet band are different reads.
_SVI_LINE: dict[str, str] = {
    "TRENDING_LONG": "Buy pressure clears the trending gate with signal-to-noise aligned.",
    "DRIFT_LONG": "Buy pressure leans long without clearing the trending gate.",
    "TRENDING_SHORT": "Sell pressure clears the trending gate with signal-to-noise aligned.",
    "DRIFT_SHORT": "Sell pressure leans short without clearing the trending gate.",
    "ABSORBING": "Pressure is one-sided and price is not following it.",
    "CHOPPY": "Pressure is inside the neutral band and flips sign bucket to bucket.",
    "NEUTRAL": "Pressure sits inside the neutral band with no chop evidence.",
}


def _svi_stale_class(ctx: dict, svi: dict, now: datetime | None) -> str | None:
    """``"stale_clock"`` when the SVI volume clock is not advancing, else None.

    The ONE arm of the runtime's SVI gate (``specialists/runtime.py``) a mechanical
    classifier must keep: a stalled volume clock is a DATA-QUALITY fact and
    ``flow_regime`` will not say so, since ``ctx["svi"]`` can be arbitrarily stale
    and still carry a confident label.

    The gate's OTHER arm, ``warmup == "incomplete"``, is deliberately NOT applied:
    it duplicates the tracker's own availability tiering at a coarser threshold,
    and dropping it recovers the ``buckets in [5, 20)`` band the runtime was
    forcing degraded, and nothing in ``[0, 5)``. T11, ``docs/work-inventory.md``.

    Reads the production ``_compute_freshness_meta`` result when present, else
    recomputes it from the same constant and helper so the two cannot drift.
    """
    meta = ctx.get("_freshness_meta")
    if isinstance(meta, dict):
        svi_meta = meta.get("svi")
        if isinstance(svi_meta, dict):
            freshness = svi_meta.get("freshness")
            if freshness is not None:
                return None if freshness == "live" else "stale_clock"

    bucket_dur = svi.get("bucket_duration_seconds")
    if not isinstance(bucket_dur, (int, float)):
        bucket_dur = 0.0
    age_s = _svi_update_age_seconds(svi, now) if now is not None else None
    clock_healthy = bucket_dur <= _SVI_STALL_SECONDS and (
        age_s is None or age_s <= _SVI_STALL_SECONDS
    )
    return None if clock_healthy else "stale_clock"


def classify_svi(
    ctx: dict[str, Any],
    ladder: dict[str, Any] | None = None,
    now: datetime | None = None,
) -> Finding | None:
    """Mechanical ``svi`` Finding, or None when the own-input ctx key is absent.

    STATE  — identity on ``ctx["svi"]["flow_regime"]`` (all 7 enum members).
    bias   — LONG for {TRENDING_LONG, DRIFT_LONG}, SHORT for the mirrors,
             NEUTRAL for {ABSORBING, CHOPPY, NEUTRAL}. Direction lives in the
             STATE for the four trend/drift members; the other three are
             genuinely non-directional reads, not abstentions.
    level  — none. The ``svi`` contract emits no PRIMARY_LEVEL
             (``skills/specialists/svi.md:154-167``).

    DEFER (degraded, STATE=NEUTRAL) on a stalled volume clock, on WARMING_UP
    (not a member of the enum), and on any unmapped tracker label. ``ladder`` is
    unused — ``svi`` reads none of it; the parameter is kept for signature
    uniformity across the six classifiers.
    """
    if not isinstance(ctx, dict):
        return None
    svi = ctx.get("svi")
    if not isinstance(svi, dict):
        return None

    stale = _svi_stale_class(ctx, svi, now)
    if stale is not None:
        return _defer("svi", stale)

    regime = svi.get("flow_regime")
    bias = _SVI_BIAS.get(regime) if isinstance(regime, str) else None
    if bias is None:
        # WARMING_UP (tracker.py:478 — not a STATE_ENUMS member), a missing
        # label, or a tracker regime this map does not know. Never guess.
        return _defer("svi", "warmup" if regime == "WARMING_UP" else "unmapped_regime")

    return _mech_finding("svi", regime, bias, one_line=_SVI_LINE[regime])


# ── cumulative_delta ─────────────────────────────────────────────────────────
# Reward floors are per-product and inherited by calling ``axis_r_verdict``. The
# per-TF collapse to one STATE is new design: ``docs/mech-dimension-feasibility.md`` 3.

_REWARD_VERDICT_RE = re.compile(
    r"(\S+?)=(REWARDED|UNREWARDED|DIVERGENT)(?:\((BUY|SELL)\))?"
)


def _reward_verdicts(timeframes: dict) -> dict[str, str]:
    """``{timeframe: REWARDED|UNREWARDED|DIVERGENT}`` via the production renderer.

    Parses ``PromptBuilder._format_reward_check``'s own output. Going through the
    renderer — rather than re-implementing its predicate — is what keeps the
    classifier on the product-scoped floors and immune to a floor-table change.
    """
    line = prompt_builder.PromptBuilder._format_reward_check(timeframes)
    if not line:
        return {}
    return {m.group(1): m.group(2) for m in _REWARD_VERDICT_RE.finditer(line)}


def _has_below_floor_timeframe(timeframes: dict) -> bool:
    """True when some TF is a COMPLETE read whose only failure is the delta floor.

    That is exactly ``axis_r_verdict``'s ``below_floor`` on a row it could read
    at all: the predicate returns None for every incomplete read, so a non-None
    verdict carrying the flag isolates the one skip cause that means "genuinely
    small two-sided flow" rather than "no data". This used to re-walk the skip
    ladder by hand and the docstring said it "mirrors" the renderer, which is a
    standing invitation to drift; it reads the predicate now.
    """
    for name, tf in timeframes.items():
        if not isinstance(tf, dict):
            continue
        v = axis_r_verdict(name, tf)
        if v is not None and v.below_floor:
            return True
    return False


def _majority_delta_bias(timeframes: dict, driving: list[str]) -> str:
    """Majority sign of ``delta`` across the timeframes that drove the STATE.

    Deviation from the feasibility audit, stated openly: the audit's rule is
    "the sign of the highest-weight qualifying TF's delta", but no timeframe
    WEIGHT exists anywhere in the codebase, so implementing it literally would
    mean inventing an ordering. Reading "highest weight" as "longest window"
    would hand the bias to 4h/8h, which the spec explicitly warns is corrupted
    right after a session boundary (``cumulative_delta.md:84-86``: a still-large
    4h/8h delta after the boundary is EXPECTED — "never read that gap as a
    signal"). Majority-of-driving-timeframes uses only data already on ctx and
    treats every qualifying window alike. A tie is NEUTRAL, never a coin flip.
    """
    signs = []
    for name in driving:
        row = timeframes.get(name)
        delta = row.get("delta") if isinstance(row, dict) else None
        # Defensive only, knowingly unkillable by mutation: a driving timeframe
        # always has a numeric ``delta`` above a floor of >= 200. Kept because the
        # live path's totality contract forbids raising (``mech_directive`` docstring).
        if isinstance(delta, (int, float)) and delta != 0:
            signs.append(1 if delta > 0 else -1)
    longs = signs.count(1)
    shorts = signs.count(-1)
    if longs > shorts:
        return "LONG"
    if shorts > longs:
        return "SHORT"
    if signs:
        _logger.info("panel.delta_tie longs=%d shorts=%d", longs, shorts)
    return "NEUTRAL"


def classify_cumulative_delta(
    ctx: dict[str, Any],
    ladder: dict[str, Any] | None = None,
    now: datetime | None = None,
) -> Finding | None:
    """Mechanical ``cumulative_delta`` Finding, or None when ``ctx["delta"]`` is absent.

    STATE  — DIVERGENT / TRENDING / UNREWARDED / BALANCED per the collapse rule
             above.
    bias   — majority ``delta`` sign of the driving timeframes for TRENDING and
             UNREWARDED; NEUTRAL for BALANCED and for DIVERGENT. The DIVERGENT
             choice is deliberate and is ruled in
             ``docs/mech-dimension-feasibility.md`` 3: the spec offers "eases
             toward NEUTRAL or flips" and flipping would assert a reversal
             direction off one unrewarded window.
    level  — none. The contract emits no PRIMARY_LEVEL and the spec forbids this
             dimension from naming levels.

    ``ladder`` and ``now`` are unused; kept for signature uniformity.
    """
    if not isinstance(ctx, dict):
        return None
    delta = ctx.get("delta")
    if not isinstance(delta, dict):
        return None
    timeframes = delta.get("timeframes")
    if not isinstance(timeframes, dict) or not timeframes:
        return None

    verdicts = _reward_verdicts(timeframes)

    if not verdicts:
        if _has_below_floor_timeframe(timeframes):
            return _mech_finding(
                "cumulative_delta",
                "BALANCED",
                "NEUTRAL",
                one_line="No timeframe's delta cleared its reward floor.",
            )
        # Returns / fill / delta unavailable — NOT balance. Defer.
        return _defer("cumulative_delta", "reward_check_unavailable")

    divergent = sorted(tf for tf, kind in verdicts.items() if kind == "DIVERGENT")
    if divergent:
        return _mech_finding(
            "cumulative_delta",
            "DIVERGENT",
            "NEUTRAL",
            one_line=f"Delta and price disagree on {', '.join(divergent)}.",
        )

    rewarded = [tf for tf, kind in verdicts.items() if kind == "REWARDED"]
    unrewarded = [tf for tf, kind in verdicts.items() if kind == "UNREWARDED"]
    if len(rewarded) > len(unrewarded):
        state, driving = "TRENDING", rewarded
        line = f"Delta was rewarded on {len(rewarded)} of {len(verdicts)} timeframes."
    else:
        state, driving = "UNREWARDED", unrewarded
        line = (
            f"Delta pushed without reward on {len(unrewarded)} "
            f"of {len(verdicts)} timeframes."
        )

    return _mech_finding(
        "cumulative_delta",
        state,
        _majority_delta_bias(timeframes, driving),
        one_line=line,
    )


# ── liquidity ────────────────────────────────────────────────────────────────
# Inputs are categorical producer labels. Precedence, bias, the depth-ratio ban and
# why NEUTRAL stays OUT of the dict below: ``docs/mech-dimension-feasibility.md`` 4.
_IMPLICATION_BIAS = {"BULLISH": "LONG", "BEARISH": "SHORT"}


def _dicts(value: Any) -> list[dict]:
    return [v for v in value if isinstance(v, dict)] if isinstance(value, list) else []


def _event_ts(entry: dict) -> str:
    """Sort key for producer timestamps (ISO-8601 strings sort chronologically).

    Ordering only. Both liquidity event lists arrive PRE-WINDOWED, since
    ``context_engine`` calls ``get_recent`` / ``get_recent_sweeps`` with their
    30-minute default. Do not add a second freshness window on top: it would be a
    threshold with no source.
    """
    ts = entry.get("timestamp")
    return ts if isinstance(ts, str) else ""


def _role_upper(entry: dict, *keys: str) -> str | None:
    """SUPPORT / RESISTANCE from a producer's lower-case ``role`` field."""
    for key in keys:
        role = entry.get(key)
        if isinstance(role, str) and role.upper() in {"SUPPORT", "RESISTANCE"}:
            return role.upper()
    return None


def _same_level(zone: float, price: Any, key_levels: list[dict]) -> bool:
    """Whether ``price`` names the same book level as ``zone``.

    Both ``absorption_at_levels.level_price_zone`` and
    ``level_reaction.tracked[*].price`` are bin centres off the same clustering
    grid, so exact equality is the common case. The bucket test is the fallback
    for a tracked level whose price was not snapped to the same centre; it uses
    the heatmap's OWN ``bucket_start``/``bucket_end``, the same idiom
    ``dynamics.py:281-285`` uses to attach a marker price to a key level, rather
    than a tolerance invented here.
    """
    if not isinstance(price, (int, float)):
        return False
    if price == zone:
        return True
    for level in key_levels:
        if level.get("price_zone") != zone:
            continue
        start = level.get("bucket_start")
        end = level.get("bucket_end")
        if isinstance(start, (int, float)) and isinstance(end, (int, float)):
            return start <= price <= end
    return False


def _absorption_wall(
    at_levels: list[dict], key_levels: list[dict], reactions: list[dict]
) -> dict | None:
    """The driving HELD entry of a repeatedly-defended level, or None.

    "Repeatedly" is required, not decorative: the spec's iceberg doctrine is
    "REFILL/repetition, not size — never infer an iceberg from a single large
    block" (``skills/specialists/liquidity.md`` doctrine 3), and
    ``skills/specialists/liquidity.md:156`` defines the STATE as "a
    repeatedly-HELD wall". Repetition is established by EITHER a second HELD
    absorption at the same zone OR the level-reaction monitor's own repetition
    verdict (``S1_CONFIRMED`` / ``test_count >= 2``), so the STATE does not
    become unreachable when the monitor is not wired in.

    Any BROKEN outcome at the same zone disqualifies it — a wall that gave way
    is not a wall.
    """
    held: dict[float, list[dict]] = {}
    broken: set[float] = set()
    for entry in at_levels:
        zone = entry.get("level_price_zone")
        if not isinstance(zone, (int, float)):
            continue
        outcome = entry.get("level_outcome")
        if outcome == "HELD":
            held.setdefault(zone, []).append(entry)
        elif outcome == "BROKEN":
            broken.add(zone)

    best: dict | None = None
    for zone, entries in held.items():
        if zone in broken:
            continue
        repeated = len(entries) >= 2 or any(
            (r.get("scenario") == "S1_CONFIRMED" or _int(r.get("test_count")) >= 2)
            and _same_level(zone, r.get("price"), key_levels)
            for r in reactions
        )
        if not repeated:
            continue
        candidate = max(entries, key=_event_ts)
        if best is None or _event_ts(candidate) > _event_ts(best):
            best = candidate
    return best


def _int(value: Any) -> int:
    return value if isinstance(value, int) and not isinstance(value, bool) else 0


def _realized_break(at_levels: list[dict], sweeps: list[dict]) -> dict | None:
    """The driving realized-break event, or None.

    A ``level_outcome == "BROKEN"`` row qualifies ONLY with ``level_swept``: the
    spec is explicit that BROKEN can also fire from depletion
    (``current_vol < 0.5 x baseline``) with ``level_swept`` false, and that "is
    weakening, not a clean sweep (read level_swept)"
    (``skills/specialists/liquidity.md`` absorption-at-levels doctrine).

    A sweep row qualifies only with ``one_sided``, which is the same test
    ``_eval_sweep`` applies to this same list: a sweep is one-sided flow
    overwhelming a level, and mixed two-way flow at a busy level is churn
    whatever the detector labelled it. A missing field is unproven, not proven.
    No live row is refused by this today, because the detector emits only
    one-sided sweeps; it bites on stored rows from before that gate.
    """
    candidates = [
        e for e in at_levels
        if e.get("level_outcome") == "BROKEN" and e.get("level_swept")
    ]
    candidates.extend(e for e in sweeps if e.get("one_sided") is True)
    if not candidates:
        return None
    return max(candidates, key=_event_ts)


def _break_bias(event: dict) -> str:
    """Direction of a realized break.

    A broken RESISTANCE is a break upward, a broken SUPPORT a break downward.
    Falls back to the aggressor ``side`` for a bare SweepEvent, which carries no
    level role.
    """
    role = _role_upper(event, "level_role")
    if role == "RESISTANCE":
        return "LONG"
    if role == "SUPPORT":
        return "SHORT"
    side = event.get("side")
    if side == "BUY":
        return "LONG"
    if side == "SELL":
        return "SHORT"
    return "NEUTRAL"


# The one pulling state a prospective break must not be built on: F16's ABSORPTION
# is a level that HELD, so its sign inverts against doctrine 4's fading-wall read.
# Named as the one bad state, not a whitelist: tasks/f16-five-state-2026-08-13.md.
_PULL_HELD_INSTEAD_OF_BREAKING = "ABSORPTION"


def _prospective_break(dynamics: dict) -> tuple[bool, dict | None, str]:
    """``(is_breakout, driving_pull, bias)`` for the prospective-break read.

    Doctrine 4: a wall building fast at a key level is committed defence, one
    fading BEFORE a test is defence stepping aside. Both markers must be AT a key
    level and their ``implication`` must agree; one-sided noise is not a read.

    Since F16 the producer also emits NEUTRAL for a far stack and a far pull, and
    the membership test below drops those, so a breakout is declared only off
    markers near price. It also drops ABSORPTION explicitly, since that one is
    directional and would otherwise qualify with an INVERTED sign. Both, and the
    accepted drop in R7 firing rate: ``tasks/f16-five-state-2026-08-13.md``.

    ``regime == "BREAKOUT_IMMINENT"`` alone also selects the STATE but carries no
    direction: reading direction off book skew is what the spec forbids.
    """
    pulls = [e for e in _dicts(dynamics.get("active_pulling")) if e.get("at_key_level")]
    stacks = [
        e for e in _dicts(dynamics.get("active_stacking")) if e.get("at_key_level")
    ]
    for pull in sorted(pulls, key=_event_ts, reverse=True):
        if pull.get("marker_state") == _PULL_HELD_INSTEAD_OF_BREAKING:
            continue
        implication = pull.get("implication")
        if implication not in _IMPLICATION_BIAS:
            continue
        if any(s.get("implication") == implication for s in stacks):
            return True, pull, _IMPLICATION_BIAS[implication]
    if dynamics.get("regime") == "BREAKOUT_IMMINENT":
        return True, None, "NEUTRAL"
    return False, None, "NEUTRAL"


def classify_liquidity(
    ctx: dict[str, Any],
    ladder: dict[str, Any] | None = None,
    now: datetime | None = None,
) -> Finding | None:
    """Mechanical ``liquidity`` Finding, or None when the whole book payload is absent.

    STATE  — ABSORPTION_WALL / CONTINUATION / BREAKOUT / TWO_SIDED, in precedence.
    bias   — from the DRIVING LEVEL's role, never a depth ratio: SUPPORT LONG,
             RESISTANCE SHORT, a break inverts that, a prospective break takes the
             producer's ``implication``, TWO_SIDED and regime-only BREAKOUT NEUTRAL.
    level  — published for the three event states; R2, invalidation selection and
             the VP co-location weight all read it, so it is load-bearing.

    TWO_SIDED is the residual AND the DEFER member, but goes out NON-degraded
    because it asserts "balanced stacking" rather than ignorance. A degraded DEFER
    goes out instead when no event fired and the dynamics regime is UNKNOWN.

    ``ladder`` and ``now`` are unused; kept for signature uniformity.
    """
    if not isinstance(ctx, dict):
        return None

    key_levels = _dicts(ctx.get("heatmap_key_levels"))
    dynamics = ctx.get("heatmap_dynamics")
    dynamics = dynamics if isinstance(dynamics, dict) else {}
    at_levels = _dicts(ctx.get("absorption_at_levels"))
    sweeps = _dicts(ctx.get("absorption_sweeps"))
    reaction = ctx.get("level_reaction")
    reactions = _dicts(reaction.get("tracked")) if isinstance(reaction, dict) else []

    if not (key_levels or dynamics or at_levels or sweeps):
        # No book payload at all — the dimension has no own-input this cycle.
        return None

    wall = _absorption_wall(at_levels, key_levels, reactions)
    if wall is not None:
        role = _role_upper(wall, "level_role")
        zone = wall.get("level_price_zone")
        role_text = role.lower() if role else "the level"
        return _mech_finding(
            "liquidity",
            "ABSORPTION_WALL",
            "LONG" if role == "SUPPORT" else "SHORT" if role == "RESISTANCE" else "NEUTRAL",
            one_line=f"Repeated absorption has held {role_text} at {zone:g}.",
            primary_level=zone,
            primary_level_role=role,
        )

    broke = _realized_break(at_levels, sweeps)
    if broke is not None:
        level = broke.get("level_price_zone")
        if not isinstance(level, (int, float)):
            level = broke.get("price_level")
        at = f" at {level:g}" if isinstance(level, (int, float)) else ""
        return _mech_finding(
            "liquidity",
            "CONTINUATION",
            _break_bias(broke),
            one_line=f"A tracked level{at} gave way to one-sided flow.",
            primary_level=level if isinstance(level, (int, float)) else None,
            primary_level_role=_role_upper(broke, "level_role"),
        )

    breakout, pull, bias = _prospective_break(dynamics)
    if breakout:
        level = pull.get("price") if pull is not None else None
        # A pulling marker's ``side`` is the BOOK side of the level relative to
        # mid (``dynamics.py:276``): the ask side is resistance, the bid side
        # support. Never read from bid/ask depth totals.
        side = pull.get("side") if pull is not None else None
        role = "RESISTANCE" if side == "SELL" else "SUPPORT" if side == "BUY" else None
        where = f"{level:g}" if isinstance(level, (int, float)) else "a key level"
        return _mech_finding(
            "liquidity",
            "BREAKOUT",
            bias,
            one_line=(
                "The book regime reads a break as imminent."
                if pull is None
                else f"Defence is fading at {where} with stacking on the same side."
            ),
            primary_level=level if isinstance(level, (int, float)) else None,
            primary_level_role=role,
        )

    regime = dynamics.get("regime")
    if not isinstance(regime, str) or regime == "UNKNOWN":
        return _defer("liquidity", "book_regime_unknown")

    return _mech_finding(
        "liquidity",
        "TWO_SIDED",
        "NEUTRAL",
        one_line="No book event fired and stacking is balanced on both sides.",
    )


# ── options ──────────────────────────────────────────────────────────────────
# Both inputs are deterministic ``OptionsEngine`` outputs. REVERSAL is never emitted,
# and the two guards below are load-bearing: ``docs/mech-dimension-feasibility.md`` 7.

_HEDGING_BIAS: dict[str, str] = {
    HedgingDirection.STRONG_BULLISH.value: "LONG",
    HedgingDirection.BULLISH.value: "LONG",
    HedgingDirection.NEUTRAL.value: "NEUTRAL",
    HedgingDirection.BEARISH.value: "SHORT",
    HedgingDirection.STRONG_BEARISH.value: "SHORT",
}


def _wall_geometry_measured(hedging: dict, ctx: dict) -> bool:
    """Whether ``wall_gravity`` was computed from a real geometry.

    Mirrors ``engine.py:815``'s three-arm guard. ``spot_price`` is absent from the
    hedging payload, so its arm is read from the options snapshot — a member of
    this key's OWN payload set (``registry.OWN_PAYLOAD_KEYS["options"]``), not a
    cross-input. A snapshot that is absent entirely asserts nothing either way, so
    only a PRESENT non-positive spot fails the arm.
    """
    call_wall = hedging.get("call_wall_strike")
    put_wall = hedging.get("put_wall_strike")
    if not isinstance(call_wall, (int, float)) or call_wall <= 0:
        return False
    if not isinstance(put_wall, (int, float)) or put_wall <= 0:
        return False

    snapshot = ctx.get("options")
    if isinstance(snapshot, dict) and "spot_price" in snapshot:
        spot = snapshot.get("spot_price")
        if not isinstance(spot, (int, float)) or spot <= 0:
            return False
    return True


def _hedging_stale(ctx: dict, hedging: dict, now: datetime | None) -> bool:
    """Whether the hedging payload is outside the pipeline's own coverage horizon.

    A payload restored by ``hydrate_latest`` is complete and internally consistent,
    so every other arm of ``classify_options`` passes and the dimension votes at
    full weight on a read ``HYDRATE_MAX_AGE`` lets be 24 h old. That happens on 48.3%
    of NQ recoveries against 6.9% ES and 3.4% GC, and sizes this guard: ledger 3.10.

    The test is ``coverage_complete``, NOT ``freshness != "live"``. Elsewhere here a
    freshness gate is declined because the window is already applied upstream; this
    one has a source, since ``_compute_freshness_meta`` grades the payload on both
    paths, and a literal ``== "live"`` test would fire past 30 minutes, below the
    p50 write gap on every product. Reads that production grade when present, else
    recomputes it from the same constant. Only a restored payload carries its own
    ``timestamp``, so on the live path the fallback cannot invent staleness.
    """
    meta = ctx.get("_freshness_meta")
    if isinstance(meta, dict):
        hp_meta = meta.get("hedging_pressure")
        if isinstance(hp_meta, dict):
            complete = hp_meta.get("coverage_complete")
            if complete is not None:
                return not complete

    if now is None:
        return False
    age_s = ContextEngine._iso_age_seconds(hedging.get("timestamp"), now)
    if age_s is None:
        return False
    return age_s >= 2 * OptionsEngine.PIPELINE_INTERVAL_SEC


def classify_options(
    ctx: dict[str, Any],
    ladder: dict[str, Any] | None = None,
    now: datetime | None = None,
) -> Finding | None:
    """Mechanical ``options`` Finding, or None when ``ctx["hedging_pressure"]`` is absent.

    STATE  — CONTINUATION when the book is MOMENTUM (short gamma) AND spot has
             CLEARED a wall (``abs(wall_gravity) == 1.0``), BALANCE otherwise.
             REVERSAL is unreachable by design; see the section comment.
    bias   — ``hedging_pressure.direction`` through ``_HEDGING_BIAS``, the whole enum.
             The one vote already fully deterministic before this sprint.
    level  — none, and the walls reach the directive independently anyway.

    DEFER (degraded, STATE=BALANCE) on a payload outside the coverage horizon, an
    unknown regime, an unusable wall geometry, a missing ``wall_gravity`` and an
    unmapped direction, each with its own ``failure_class``, since DEFER ALIASES BALANCE.

    ``ladder`` is unused; kept for signature uniformity.
    """
    if not isinstance(ctx, dict):
        return None
    hedging = ctx.get("hedging_pressure")
    if not isinstance(hedging, dict):
        return None

    # First, like ``classify_svi``'s clock test: a stale read's problem is its
    # age, not whichever other arm also happens to fail on it.
    if _hedging_stale(ctx, hedging, now):
        return _defer("options", "hedging_data_stale")

    regime = hedging.get("regime")
    if regime not in {r.value for r in HedgingRegime}:
        return _defer("options", "hedging_regime_unavailable")

    bias = _HEDGING_BIAS.get(hedging.get("direction"))
    if bias is None:
        return _defer("options", "unmapped_hedging_direction")

    if not _wall_geometry_measured(hedging, ctx):
        return _defer("options", "wall_geometry_unavailable")

    gravity = hedging.get("wall_gravity")
    if not isinstance(gravity, (int, float)) or isinstance(gravity, bool):
        return _defer("options", "wall_gravity_unavailable")

    cleared = regime == HedgingRegime.MOMENTUM.value and abs(gravity) == 1.0
    return _mech_finding(
        "options",
        "CONTINUATION" if cleared else "BALANCE",
        bias,
        one_line=(
            "Dealers are short gamma and spot has cleared a wall."
            if cleared
            else f"Spot sits inside the walls with hedging regime {regime}."
        ),
    )


# ── large_trades ─────────────────────────────────────────────────────────────
# A print alone is a FOOTPRINT, adjudicated against ``absorption_at_levels``. No
# CLIMAX, the precedence, the DEFER/NEUTRAL split: docs/mech-dimension-feasibility.md 6.

_SIDE_BIAS = {"BUY": "LONG", "SELL": "SHORT"}
# ABSORBED inverts: the print drove into a level that HELD, so the aggressor is
# the LOSING side (``large_trades.md:79-81``).
_ABSORBED_BIAS = {"BUY": "SHORT", "SELL": "LONG"}
# The level role that OPPOSES an aggressor — a buyer is opposed by resistance, a
# seller by support. Both outcome states require it: a BUY print "absorbed" by a
# support level below it was never contested by that level.
_OPPOSING_ROLE = {"BUY": "RESISTANCE", "SELL": "SUPPORT"}


def _alert_ts(entry: dict) -> str:
    """Sort key for ``recent_alerts`` (``alert_timestamp``, ISO-8601)."""
    ts = entry.get("alert_timestamp")
    return ts if isinstance(ts, str) else ""


def _followthrough_fired(alert: dict, followthroughs: list[dict]) -> bool:
    """Whether a follow-through window fired for THIS print.

    Joined on ``originating_trade_id`` (``tracker.py:297``), the tracker's own
    back-reference to the alert's ``trade_id`` — an exact identity join, not a
    time or side heuristic. ``trade_id`` defaults to ``""``
    (``large_trades/types.py:17``), so a print without one can never match.
    """
    trade_id = alert.get("trade_id")
    if not trade_id:
        return False
    return any(ft.get("originating_trade_id") == trade_id for ft in followthroughs)


def _absorption_at_print(
    alert: dict, at_levels: list[dict], key_levels: list[dict]
) -> list[dict]:
    """``absorption_at_levels`` rows describing the level this print drove into.

    Joined on price through the heatmap's OWN bucket geometry (``_same_level``,
    shared with the ``liquidity`` classifier) or on an exact match against the
    absorption event's own ``price_level``. No proximity tolerance is invented
    here — the bucket IS the producer's tolerance.
    """
    price = alert.get("price")
    if not isinstance(price, (int, float)):
        return []
    matched = []
    for entry in at_levels:
        zone = entry.get("level_price_zone")
        if isinstance(zone, (int, float)) and _same_level(zone, price, key_levels):
            matched.append(entry)
        elif entry.get("price_level") == price:
            matched.append(entry)
    return matched


def classify_large_trades(
    ctx: dict[str, Any],
    ladder: dict[str, Any] | None = None,
    now: datetime | None = None,
) -> Finding | None:
    """Mechanical ``large_trades`` Finding, or None when ``ctx["large_trades"]`` is absent.

    STATE  — CONTINUATION / ABSORBED / TWO_SIDED / NEUTRAL, in that precedence
             (see the module comment above). **CLIMAX is unreachable by design.**
    bias   — the aggressor ``side`` of the driving print for CONTINUATION,
             **INVERTED** for ABSORBED; NEUTRAL for TWO_SIDED and NEUTRAL.
    level  — none. The contract emits no PRIMARY_LEVEL and the spec forbids this
             dimension from locating one (``skills/specialists/large_trades.md:152-164``).

    DEFER (degraded, STATE=NEUTRAL) when a live print exists but the input to adjudicate
    it does not, each with its own ``failure_class``, since DEFER ALIASES NEUTRAL.

    ``ladder`` and ``now`` are unused; kept for signature uniformity. The alert window
    is already applied by the tracker (``tracker.py:154-159``).
    """
    if not isinstance(ctx, dict):
        return None
    large = ctx.get("large_trades")
    if not isinstance(large, dict):
        return None

    alerts = _dicts(large.get("recent_alerts"))
    if not alerts:
        # Nothing to adjudicate — the only genuine NEUTRAL measurement.
        return _mech_finding(
            "large_trades",
            "NEUTRAL",
            "NEUTRAL",
            one_line="No large prints in the alert window.",
        )

    followthroughs = _dicts(large.get("recent_followthroughs"))
    latest = max(alerts, key=_alert_ts)
    side = latest.get("side")
    if side not in _SIDE_BIAS or not isinstance(latest.get("price"), (int, float)):
        return _defer("large_trades", "alert_fields_missing")

    at_levels = _dicts(ctx.get("absorption_at_levels"))
    key_levels = _dicts(ctx.get("heatmap_key_levels"))
    opposing = [
        entry
        for entry in _absorption_at_print(latest, at_levels, key_levels)
        if _role_upper(entry, "level_role") == _OPPOSING_ROLE[side]
    ]
    driving = max(opposing, key=_event_ts) if opposing else None
    outcome = driving.get("level_outcome") if driving is not None else None

    if outcome == "BROKEN" and _followthrough_fired(latest, followthroughs):
        return _mech_finding(
            "large_trades",
            "CONTINUATION",
            _SIDE_BIAS[side],
            one_line="The largest print broke its level and follow-through fired.",
        )
    if outcome == "HELD":
        return _mech_finding(
            "large_trades",
            "ABSORBED",
            _ABSORBED_BIAS[side],
            one_line="The largest print drove into an opposing level that held.",
        )

    sides = {a.get("side") for a in alerts}
    if {"BUY", "SELL"} <= sides and not any(
        _followthrough_fired(a, followthroughs) for a in alerts
    ):
        return _mech_finding(
            "large_trades",
            "TWO_SIDED",
            "NEUTRAL",
            one_line="Large prints on both sides with no follow-through.",
        )

    # A live print whose outcome could not be adjudicated. Never NEUTRAL.
    if not at_levels:
        return _defer("large_trades", "absorption_at_levels_absent")
    if driving is None:
        return _defer("large_trades", "absorption_level_unmatched")
    if outcome == "BROKEN":
        return _defer("large_trades", "broken_without_followthrough")
    # The producer's own UNKNOWN ("the book verdict is unreliable",
    # ``heatmap.py:515-518``), or a row with no verdict at all.
    return _defer("large_trades", "absorption_outcome_unknown")


# ── volume_profile ───────────────────────────────────────────────────────────

_DEVELOPING_VA_FIELDS = (
    "developing_value_area_low",
    "developing_value_area_high",
    "developing_poc",
)


def classify_volume_profile(
    ctx: dict[str, Any],
    ladder: dict[str, Any] | None = None,
    now: datetime | None = None,
) -> Finding | None:
    """Always-degraded ``volume_profile`` Finding, or None when the ctx key is absent.

    STATE  — always ``DEFER_STATE["volume_profile"]`` with ``degraded=True``.
    bias   — NEUTRAL, from ``_defer``. There is no non-DEFER path, so the
             "every non-DEFER finding carries a bias" invariant holds vacuously
             and is pinned by test as such.
    level  — none.

    Since F8a (D339) the DEFER means a missing RULE rather than a missing input,
    which is what ``developing_va_unimplemented`` says; F8b implements it. The
    discriminators, why no proxy is offered and what the DEFER costs are in
    ``docs/mech-dimension-feasibility.md:267-287``, and D332 is the rule it reaches.

    ``ladder`` and ``now`` are unused; kept for signature uniformity.
    """
    if not isinstance(ctx, dict):
        return None
    vp = ctx.get("volume_profile")
    if not isinstance(vp, dict):
        return None

    if all(vp.get(field) is None for field in _DEVELOPING_VA_FIELDS):
        return _defer("volume_profile", "developing_va_disabled")
    # The window is live. The states are computable but no rule is implemented
    # here — say THAT, rather than blaming a flag that is evidently on.
    return _defer("volume_profile", "developing_va_unimplemented")


# candles: STATE is the reader's relation of the last closed 4h candle to the 30m one.

_CANDLES_STALE_SECONDS = 7200  # the daily break plus one 30m candle, with margin.

_CANDLES_LINE: dict[str, str] = {
    "BUYERS_HOLD_BOTH": (
        "The last closed 4h candle and the last closed 30m candle both closed with "
        "buyers holding the move."
    ),
    "SELLERS_HOLD_BOTH": (
        "The last closed 4h candle and the last closed 30m candle both closed with "
        "sellers holding the move."
    ),
    "CORRECTION_AGAINST_BUYERS": (
        "The last closed 4h candle closed with buyers holding it and the last closed 30m "
        "candle closed against it, which reads as a correction inside a buyers' move."
    ),
    "CORRECTION_AGAINST_SELLERS": (
        "The last closed 4h candle closed with sellers holding it and the last closed 30m "
        "candle closed against it, which reads as a correction inside a sellers' move."
    ),
    "PAUSE_UNDER_BUYERS": (
        "The last closed 4h candle closed with buyers holding it and the last closed 30m "
        "candle closed with neither side holding it."
    ),
    "PAUSE_UNDER_SELLERS": (
        "The last closed 4h candle closed with sellers holding it and the last closed 30m "
        "candle closed with neither side holding it."
    ),
    "BUYERS_STEPPING_IN": (
        "The last closed 4h candle closed with neither side holding it and the last closed "
        "30m candle closed with buyers holding it."
    ),
    "SELLERS_STEPPING_IN": (
        "The last closed 4h candle closed with neither side holding it and the last closed "
        "30m candle closed with sellers holding it."
    ),
    "NO_CONTROL": (
        "Neither the last closed 4h candle nor the last closed 30m candle closed with a "
        "side holding the move."
    ),
}


def classify_candles(
    ctx: dict[str, Any],
    ladder: dict[str, Any] | None = None,
    now: datetime | None = None,
) -> Finding | None:
    """``candles`` Finding from the reader's payload, or None with no payload.

    STATE is the payload's ``relation``. bias is the lean of the latest closed
    30m candle. ``ladder`` is unused; kept for signature uniformity.
    """
    if not isinstance(ctx, dict):
        return None
    payload = ctx.get("candles")
    if not isinstance(payload, dict) or not payload:
        return None

    as_of = payload.get("as_of_epoch")
    if now is not None and isinstance(as_of, (int, float)):
        if now.timestamp() - as_of > _CANDLES_STALE_SECONDS:
            return _defer("candles", "candles_stale")

    relation = payload.get("relation")
    line = _CANDLES_LINE.get(relation) if isinstance(relation, str) else None
    if line is None:
        return _defer("candles", "candles_incomplete")

    timeframes = payload.get("timeframes")
    cell = timeframes.get("30m") if isinstance(timeframes, dict) else None
    state_30m = cell.get("state") if isinstance(cell, dict) else None
    bias = {"UP": "LONG", "DOWN": "SHORT"}.get(lean_of(state_30m or ""), "NEUTRAL")
    return _mech_finding("candles", relation, bias, one_line=line)


# ── Whole-panel classification ───────────────────────────────────────────────

# Every classifier, keyed by the specialist key it replaces. Uniform ``(ctx, ladder,
# now)`` signature; None means the dimension had no own-input this cycle.
CLASSIFIERS: dict[str, Any] = {
    "svi": classify_svi,
    "cumulative_delta": classify_cumulative_delta,
    "liquidity": classify_liquidity,
    "volume_profile": classify_volume_profile,
    "large_trades": classify_large_trades,
    "options": classify_options,
    "candles": classify_candles,
}

_logger = logging.getLogger(__name__)


def _run_classifiers(
    ctx: dict[str, Any],
    ladder: dict[str, Any] | None,
    now: datetime | None,
) -> tuple[dict[str, Finding], set[str]]:
    """Run every classifier; return ``(findings, keys_that_raised)``. TOTAL.

    The raised set is what separates "this market gave me nothing to read" from
    "my code is broken" — indistinguishable in the findings dict, where both are
    simply absent.
    """
    out: dict[str, Finding] = {}
    raised: set[str] = set()
    for key, fn in CLASSIFIERS.items():
        try:
            finding = fn(ctx, ladder, now)
        except Exception:  # pragma: no cover — defensive; never breaks the cycle
            _logger.warning("mech classifier %s raised; dropping", key, exc_info=True)
            raised.add(key)
            continue
        if finding is not None:
            out[key] = finding
    return out, raised


def classify_all(
    ctx: dict[str, Any],
    ladder: dict[str, Any] | None = None,
    now: datetime | None = None,
) -> dict[str, Finding]:
    """Run every classifier over ``ctx``, omitting the ones with no input. TOTAL.

    A classifier that raises is DROPPED rather than propagated — the mechanical
    path is never allowed to break the cycle, and a dropped key degrades exactly
    like a dimension with no own-input.
    """
    return _run_classifiers(ctx, ladder, now)[0]


def classify_panel_findings(
    ctx: dict[str, Any],
    ladder: dict[str, Any] | None = None,
    now: datetime | None = None,
) -> dict[str, Finding]:
    """``classify_all`` widened to the PANEL contract: always every key in ``CLASSIFIERS``.

    ``SpecialistPanel.findings`` must carry every key — a key with no call is a
    typed DEFER, never absent (``runtime.SpecialistPanel``) — because fusion and
    persistence both count over it. ``classify_all``'s omissions are correct for
    the DIRECTIVE, where ``_fstate`` reads absent and degraded identically, but
    they would silently shrink a panel. The two contracts differ, so they get
    two functions rather than one that is subtly wrong in one of its callers.

    A key that RAISED is filled as ``classifier_error``, not ``no_own_input`` (council
    F19). Both are DEFERs and fuse identically, so the difference can only surface in
    the persisted ``failure_class``, and the sprint is judged on those rows. Collapsed
    into ``no_own_input``, a classifier crashing every cycle reads as a market that
    never carried the input, which makes the defect invisible for as long as it lasts.
    """
    findings, raised = _run_classifiers(ctx, ladder, now)
    for key in CLASSIFIERS:
        if key not in findings:
            findings[key] = _defer(
                key, "classifier_error" if key in raised else "no_own_input"
            )
    return findings

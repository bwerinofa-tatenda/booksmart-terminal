"""Mechanical dimension classifiers — Phase 2 of the mechanization sprint (D1).

Deterministic replacements for the six LLM specialists' STATE/bias assignment.
Each ``classify_<key>(ctx, ladder, now)`` returns the EXISTING
:class:`~booksmart.ai.specialists.contract.Finding` so nothing downstream changes
shape.

**SHADOW ONLY.** Nothing in ``src/`` calls this module. Wiring into
``mech_directive`` / ``fusion`` / the orchestrator is a later phase, gated on the
per-dimension parity measurement (plan Decision E).

**Pure.** No I/O, no DB, no network, no LLM. Every function reads only what it is
handed.

Two invariants that the plan's 🔴 CORRECTION 2026-08-04 makes load-bearing:

* **Every non-DEFER Finding carries a ``bias``.** The dimension's VOTE is
  ``finding.bias``, not ``finding.state`` (``specialists/fusion.py:88-96``,
  ``:363``). A Finding with a correct STATE and ``bias=None`` contributes no
  vote, so ``dimensions_aligned == 0`` and conviction is WAIT on every cycle
  (``mech_directive.py:670-673``) — the exact symptom the sprint exists to
  remove.
* **A state that cannot be determined returns the key's ``DEFER_STATE``**,
  degraded, never a guess. ``_fstate()`` (``mech_directive.py:362-366``) maps a
  degraded Finding to ``None``, which every rule treats as "absent" — a missing
  label is safe, a wrong one silently drives a live directional call.

``one_line`` is deliberately left unset on non-degraded findings: ``## KEY
EVIDENCE`` is rendered by ``_evidence_sentence(key, f)``
(``mech_directive.py:179-197``) from the ``_EVIDENCE_SENTENCE`` template table
keyed on ``(specialist_key, STATE)`` — it never reads specialist prose. Verified
against source; ``tests/ai/test_mech_evidence.py`` already pins full enum
coverage of that table.

``trajectory`` is likewise left unset. Its only consumers are that same evidence
template (``_TRAJ_WORD.get(f.trajectory or "", "steady")``, so ``None`` renders
identically to ``STABLE``) and the fusion leg XML. There is no deterministic
trajectory field on ctx, and asserting one would be invention.

No product-specific numeric threshold is hardcoded here. ``svi`` consumes a label
the tracker already produced under its own product config; ``cumulative_delta``
reads the reward floors through ``prompt_builder``, whose dicts
``products.templates.configure_reward_floors`` rewrites in place per product;
``liquidity`` uses only categorical producer outputs.
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from booksmart.ai import prompt_builder
from booksmart.ai.context_engine import _SVI_STALL_SECONDS, _svi_update_age_seconds
from booksmart.ai.specialists.contract import DEFER_STATE, Finding

__all__ = ["classify_cumulative_delta", "classify_svi"]


# ── Finding builders ─────────────────────────────────────────────────────────


def _mech_finding(
    key: str,
    state: str,
    bias: str,
    *,
    primary_level: float | None = None,
    primary_level_role: str | None = None,
) -> Finding:
    """A determined, non-degraded mechanical Finding.

    ``bias`` is REQUIRED (not defaulted) so a classifier cannot silently omit the
    field the vote is read from.
    """
    return Finding(
        specialist_key=key,
        bias=bias,
        state=state,
        trajectory=None,
        confidence=None,
        one_line=None,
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
    module exists to replace (Phase 6 deletes it).
    """
    return Finding(
        specialist_key=key,
        bias="NEUTRAL",
        state=DEFER_STATE[key],
        trajectory=None,
        confidence=None,
        one_line=None,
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
#
# The `svi` STATE enum IS `ctx["svi"]["flow_regime"]`. `FLOW_REGIMES`
# (`indicators/svi/tracker.py:24-32`) is exactly `STATE_ENUMS["svi"]` plus
# `WARMING_UP`, and `SVITracker._classify_regime` (`tracker.py:471-537`) already
# selects among them deterministically, behind the publish-time confirmation
# hysteresis (`indicators/svi/config.py:55-59`). This classifier is an identity
# map, not a re-derivation.
#
# `svi` is the single point of failure for every directional regime:
# `_select_regime` requires `svi_state in {TRENDING_LONG, DRIFT_LONG}` before any
# `CONTINUATION_*` can be selected (`mech_directive.py:822-835`).

_SVI_BIAS: dict[str, str] = {
    "TRENDING_LONG": "LONG",
    "DRIFT_LONG": "LONG",
    "TRENDING_SHORT": "SHORT",
    "DRIFT_SHORT": "SHORT",
    "ABSORBING": "NEUTRAL",
    "CHOPPY": "NEUTRAL",
    "NEUTRAL": "NEUTRAL",
}


def _svi_stale_class(ctx: dict, svi: dict, now: datetime | None) -> str | None:
    """``"stale_clock"`` when the SVI volume clock is not advancing, else None.

    This is the ONE arm of the runtime's SVI gate
    (``specialists/runtime.py:558-585``) that a mechanical classifier must keep:
    a stalled volume clock is a DATA-QUALITY fact, and ``flow_regime`` will not
    say so — ``ctx["svi"]`` can be arbitrarily stale and still carry a confident
    label.

    The gate's OTHER arm — ``warmup == "incomplete"``, the hardcoded
    ``buckets >= 20`` at ``context_engine.py:543`` — is deliberately NOT applied.
    It duplicates, at a coarser threshold, the tracker's own availability tiering
    (``indicators/svi/tracker.py:477-480``: ``WARMING_UP`` below
    ``directional_min_buckets``, CHOPPY/TRENDING_* below ``warm_up_buckets``,
    ABSORBING below ``snr_window``), which is already baked into the published
    ``flow_regime``. Dropping it recovers the ``buckets in [5, 20)`` band where
    the tracker publishes a legitimate NEUTRAL/DRIFT_* but the runtime forces the
    whole Finding degraded. It recovers nothing in ``[0, 5)`` — the tracker emits
    WARMING_UP there and this classifier defers on it.

    Reads ``ctx["_freshness_meta"]["svi"]["freshness"]`` — the production
    computation (``context_engine._compute_freshness_meta``) — when present. When
    the meta is absent the SAME judgement is recomputed from the SAME production
    constant and helper, so the two paths cannot drift.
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

    return _mech_finding("svi", regime, bias)


# ── cumulative_delta ─────────────────────────────────────────────────────────
#
# The spec's axis-R verdict is ALREADY implemented deterministically:
# ``PromptBuilder._format_reward_check`` (``prompt_builder.py:2011-2063``) emits
# REWARDED / UNREWARDED(side) / DIVERGENT(side) per timeframe against the per-TF
# floors at ``prompt_builder.py:224-227`` — floors that
# ``products.templates.configure_reward_floors`` (``templates.py:404-416``)
# clears and re-populates PER PRODUCT. This classifier calls that production
# function rather than re-deriving the verdicts, so the per-product floors are
# inherited and cannot drift.
#
# What does NOT exist anywhere today is the per-TF -> single-STATE collapse; the
# LLM was doing it. The rule below is therefore NEW DESIGN and is defended on its
# own merits, not on LLM parity:
#
#   1. DIVERGENT dominates. It is the reversal-gate counter
#      (``mech_directive.py:439``) and the strongest single statement the axis
#      can make — aggression met price moving the other way.
#   2. Otherwise the majority of qualifying timeframes: more REWARDED than
#      UNREWARDED => TRENDING, else UNREWARDED. A TIE resolves to UNREWARDED,
#      the weaker claim ("aggressors right, price hasn't paid yet").
#   3. No qualifying verdict at all is split two ways, because the spec forbids
#      conflating them (``skills/specialists/cumulative_delta.md:92-94``:
#      "Never treat returns_points = n/a as flat-zero"): at least one timeframe
#      that was a COMPLETE read and failed only the delta floor => genuinely
#      small two-sided flow => BALANCED; anything else (no returns, no fill, no
#      delta) => DEFER. Conflating them would manufacture a false BALANCED on
#      every stale-bar window.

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

    Mirrors ``_format_reward_check``'s skip ladder exactly, reading the SAME
    module-level floor dicts (which ``configure_reward_floors`` mutates in
    place), and isolates the one skip cause that means "genuinely small
    two-sided flow" rather than "no data".
    """
    for name, tf in timeframes.items():
        if not isinstance(tf, dict):
            continue
        floor = prompt_builder.REWARD_DELTA_FLOOR.get(name)
        returns_floor = prompt_builder.REWARD_RETURNS_FLOOR_POINTS.get(name)
        if floor is None or returns_floor is None:
            continue
        fill = tf.get("window_fill_pct")
        if fill is None or fill < 0.5:
            continue
        if tf.get("returns_points") is None:
            continue
        delta = tf.get("delta")
        if delta is None:
            continue
        if abs(delta) < floor:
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
        # Defensive only, and knowingly unkillable by mutation: a driving
        # timeframe always has a numeric ``delta`` with ``abs(delta) >= floor``
        # (every floor is >= 200), so neither the type nor the zero branch is
        # reachable from ``classify_cumulative_delta``. They stay because this
        # module lands on the live emission path, where the totality contract
        # (``mech_directive`` module docstring) forbids raising.
        if isinstance(delta, (int, float)) and delta != 0:
            signs.append(1 if delta > 0 else -1)
    longs = signs.count(1)
    shorts = signs.count(-1)
    if longs > shorts:
        return "LONG"
    if shorts > longs:
        return "SHORT"
    return "NEUTRAL"


def classify_cumulative_delta(
    ctx: dict[str, Any],
    ladder: dict[str, Any] | None = None,
    now: datetime | None = None,
) -> Finding | None:
    """Mechanical ``cumulative_delta`` Finding, or None when ``ctx["delta"]`` is absent.

    STATE  — DIVERGENT / TRENDING / UNREWARDED / BALANCED per the collapse rule
             documented above.
    bias   — majority ``delta`` sign of the driving timeframes for TRENDING and
             UNREWARDED; NEUTRAL for BALANCED; and NEUTRAL for DIVERGENT.

             The DIVERGENT ruling is deliberate. The spec says the actionable
             bias "eases toward NEUTRAL or flips" when delta has diverged
             (``skills/specialists/cumulative_delta.md:101-105``) — it does not
             say which, and choosing "flips" would assert a reversal direction
             off a single unrewarded window. It costs nothing in the decision
             path: DIVERGENT's job there is to raise ``rev_count``
             (``mech_directive.py:439``), which reads ``state``, not ``bias``.
             The cost it DOES carry is that a present-NEUTRAL delta leg collapses
             the flow vote to INCONCLUSIVE (``fusion.py:238-257``) — which is the
             honest reading of "svi says trend, delta says the trend is not being
             paid".
    level  — none. The contract emits no PRIMARY_LEVEL and the spec forbids this
             dimension from naming levels (``cumulative_delta.md:49-51``).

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
            return _mech_finding("cumulative_delta", "BALANCED", "NEUTRAL")
        # Returns / fill / delta unavailable — NOT balance. Defer.
        return _defer("cumulative_delta", "reward_check_unavailable")

    if "DIVERGENT" in verdicts.values():
        return _mech_finding("cumulative_delta", "DIVERGENT", "NEUTRAL")

    rewarded = [tf for tf, kind in verdicts.items() if kind == "REWARDED"]
    unrewarded = [tf for tf, kind in verdicts.items() if kind == "UNREWARDED"]
    if len(rewarded) > len(unrewarded):
        state, driving = "TRENDING", rewarded
    else:
        state, driving = "UNREWARDED", unrewarded

    return _mech_finding(
        "cumulative_delta", state, _majority_delta_bias(timeframes, driving)
    )

"""Mechanical dimension classifiers ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â Phase 2 of the mechanization sprint (D1).

Deterministic replacements for the six LLM specialists' STATE/bias assignment.
Each ``classify_<key>(ctx, ladder, now)`` returns the EXISTING
:class:`~booksmart.ai.specialists.contract.Finding` so nothing downstream changes
shape.

**SHADOW ONLY.** Nothing in ``src/`` calls this module. Wiring into
``mech_directive`` / ``fusion`` / the orchestrator is a later phase, gated on the
per-dimension parity measurement (plan Decision E).

**Pure.** No I/O, no DB, no network, no LLM. Every function reads only what it is
handed.

Two invariants that the plan's ÃƒÂ°Ã…Â¸Ã¢â‚¬ÂÃ‚Â´ CORRECTION 2026-08-04 makes load-bearing:

* **Every non-DEFER Finding carries a ``bias``.** The dimension's VOTE is
  ``finding.bias``, not ``finding.state`` (``specialists/fusion.py:88-96``,
  ``:363``). A Finding with a correct STATE and ``bias=None`` contributes no
  vote, so ``dimensions_aligned == 0`` and conviction is WAIT on every cycle
  (``mech_directive.py:670-673``) ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â the exact symptom the sprint exists to
  remove.
* **A state that cannot be determined returns the key's ``DEFER_STATE``**,
  degraded, never a guess. ``_fstate()`` (``mech_directive.py:362-366``) maps a
  degraded Finding to ``None``, which every rule treats as "absent" ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â a missing
  label is safe, a wrong one silently drives a live directional call.

``one_line`` is deliberately left unset on non-degraded findings: ``## KEY
EVIDENCE`` is rendered by ``_evidence_sentence(key, f)``
(``mech_directive.py:179-197``) from the ``_EVIDENCE_SENTENCE`` template table
keyed on ``(specialist_key, STATE)`` ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â it never reads specialist prose. Verified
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
``liquidity`` uses only categorical producer outputs; ``options`` reads the
engine's own regime/direction labels plus its Ãƒâ€šÃ‚Â±1.0 cleared-wall sentinel, taking
the wall strikes from the payload rather than any table; ``large_trades`` reads
no size threshold at all, which is precisely why CLIMAX is out of scope.

Two STATEs are UNREACHABLE by design, each pinned by its own test. ``options``
never emits REVERSAL: the spec collapses REVERSAL and BALANCE into a single
condition and no field in ``src/`` separates them. ``large_trades`` never emits
CLIMAX: it is a claim about a session size distribution that never reaches
``ctx``. Both omissions are conservative and their cost is bounded ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â see the
per-key comments below and ``docs/mech-dimension-feasibility.md`` Ãƒâ€šÃ‚Â§6-Ãƒâ€šÃ‚Â§7.

``volume_profile`` goes further: it emits NO confident Finding at all. Its
vote-bearing inputs ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â the developing value area ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â are not computed in production
(``developing_va_enabled=False``), and the spec says in as many words that the
session-VA fallback "manufactures false Balance". It therefore always DEFERS,
which the ``volume_profile`` comment shows is behaviourally identical to a
NEUTRAL BALANCE everywhere the decision path reads it.

Every one of the six keys has a ``DEFER_STATE`` that is ALSO a legitimate
computed state (``svi`` NEUTRAL, ``cumulative_delta`` BALANCED, ``liquidity``
TWO_SIDED, ``volume_profile`` BALANCE, ``large_trades`` NEUTRAL, ``options``
BALANCE). ``state`` alone can therefore never distinguish "I could not answer"
from "I measured balance" ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â only ``degraded`` can, which is why every DEFER path
here also carries a distinct, descriptive ``failure_class``.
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
from booksmart.options.engine import OptionsEngine

__all__ = [
    "classify_cumulative_delta",
    "classify_large_trades",
    "classify_liquidity",
    "classify_options",
    "classify_svi",
    "classify_volume_profile",
]


# ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ Finding builders ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬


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

    Mirrors ``specialists.runtime._defer_finding`` ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â NEUTRAL bias, the key's
    ``DEFER_STATE``, ``degraded=True`` ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â without importing the LLM runtime this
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


# ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ svi ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬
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
    say so ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â ``ctx["svi"]`` can be arbitrarily stale and still carry a confident
    label.

    The gate's OTHER arm ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â ``warmup == "incomplete"``, graded in
    ``context_engine._compute_freshness_meta`` against the tracker's published
    ``warm_up_buckets`` (a bare ``>= 20`` until T11) ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â is deliberately NOT applied.
    It duplicates, at a coarser threshold, the tracker's own availability tiering
    (``indicators/svi/tracker.py:477-480``: ``WARMING_UP`` below
    ``directional_min_buckets``, CHOPPY/TRENDING_* below ``warm_up_buckets``,
    ABSORBING below ``snr_window``), which is already baked into the published
    ``flow_regime``. Dropping it recovers the ``buckets in [5, 20)`` band where
    the tracker publishes a legitimate NEUTRAL/DRIFT_* but the runtime forces the
    whole Finding degraded. It recovers nothing in ``[0, 5)`` ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â the tracker emits
    WARMING_UP there and this classifier defers on it.

    Reads ``ctx["_freshness_meta"]["svi"]["freshness"]`` ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â the production
    computation (``context_engine._compute_freshness_meta``) ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â when present. When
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

    STATE  ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â identity on ``ctx["svi"]["flow_regime"]`` (all 7 enum members).
    bias   ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â LONG for {TRENDING_LONG, DRIFT_LONG}, SHORT for the mirrors,
             NEUTRAL for {ABSORBING, CHOPPY, NEUTRAL}. Direction lives in the
             STATE for the four trend/drift members; the other three are
             genuinely non-directional reads, not abstentions.
    level  ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â none. The ``svi`` contract emits no PRIMARY_LEVEL
             (``skills/specialists/svi.md:154-167``).

    DEFER (degraded, STATE=NEUTRAL) on a stalled volume clock, on WARMING_UP
    (not a member of the enum), and on any unmapped tracker label. ``ladder`` is
    unused ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â ``svi`` reads none of it; the parameter is kept for signature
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
        # WARMING_UP (tracker.py:478 ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â not a STATE_ENUMS member), a missing
        # label, or a tracker regime this map does not know. Never guess.
        return _defer("svi", "warmup" if regime == "WARMING_UP" else "unmapped_regime")

    return _mech_finding("svi", regime, bias)


# ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ cumulative_delta ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬
#
# The spec's axis-R verdict is ALREADY implemented deterministically:
# ``PromptBuilder._format_reward_check`` (``prompt_builder.py:2011-2063``) emits
# REWARDED / UNREWARDED(side) / DIVERGENT(side) per timeframe against the per-TF
# floors at ``prompt_builder.py:224-227`` ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â floors that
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
#      can make ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â aggression met price moving the other way.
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
    renderer ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â rather than re-implementing its predicate ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â is what keeps the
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
    4h/8h delta after the boundary is EXPECTED ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â "never read that gap as a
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

    STATE  ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â DIVERGENT / TRENDING / UNREWARDED / BALANCED per the collapse rule
             documented above.
    bias   ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â majority ``delta`` sign of the driving timeframes for TRENDING and
             UNREWARDED; NEUTRAL for BALANCED; and NEUTRAL for DIVERGENT.

             The DIVERGENT ruling is deliberate. The spec says the actionable
             bias "eases toward NEUTRAL or flips" when delta has diverged
             (``skills/specialists/cumulative_delta.md:101-105``) ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â it does not
             say which, and choosing "flips" would assert a reversal direction
             off a single unrewarded window. It costs nothing in the decision
             path: DIVERGENT's job there is to raise ``rev_count``
             (``mech_directive.py:439``), which reads ``state``, not ``bias``.
             The cost it DOES carry is that a present-NEUTRAL delta leg collapses
             the flow vote to INCONCLUSIVE (``fusion.py:238-257``) ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â which is the
             honest reading of "svi says trend, delta says the trend is not being
             paid".
    level  ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â none. The contract emits no PRIMARY_LEVEL and the spec forbids this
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
        # Returns / fill / delta unavailable ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â NOT balance. Defer.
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


# ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ liquidity ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬
#
# Every input is a categorical label some producer already computed
# deterministically ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â no threshold is re-derived here:
#   * ``absorption_at_levels[*].level_outcome`` in {HELD, BROKEN, UNKNOWN}
#     (``indicators/liquidity/heatmap.py:604-610``);
#   * ``absorption_sweeps`` ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â SweepEvents, ``outcome`` always "BROKEN"
#     (``indicators/absorption/detector.py:663-684``);
#   * ``heatmap_dynamics.regime`` in {RANGE, UPTREND, DOWNTREND,
#     BREAKOUT_IMMINENT, TRANSITIONAL, UNKNOWN} (``dynamics.py:453-473``);
#   * ``heatmap_dynamics.active_stacking/active_pulling[*].implication`` in
#     {BULLISH, BEARISH, NEUTRAL} ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â F16's five states, ruled 2026-08-13
#     (``dynamics.py._classify_marker_state``). NEUTRAL is new and it is a
#     substantial share of events: the producer emits a direction for roughly
#     60% of markers where it used to emit one for 100%. Everything below that
#     reads ``implication`` gates on ``_IMPLICATION_BIAS``, whose domain is
#     {BULLISH, BEARISH}, so NEUTRAL abstains rather than defaulting to a side;
#     that abstention is deliberate and is the accepted conservatism of F16, not
#     an oversight. The companion ``marker_state`` says WHICH of the five, and
#     nothing in this module reads it yet;

#   * ``level_reaction.tracked[*].scenario`` / ``test_count``
#     (``level_reaction.py:1148-1178``).
#
# Both event lists arrive PRE-WINDOWED: ``context_engine.py:137-138`` calls
# ``get_recent`` / ``get_recent_sweeps`` with their 30-minute default. This
# classifier deliberately does NOT apply a second freshness window ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â it would be
# a threshold with no source ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â it only orders by timestamp to pick the driving
# event.
#
# STATE precedence, and why:
#   1. ABSORPTION_WALL ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â repeated defence at one level. First because it is the
#      only liquidity STATE the decision path reads twice: the reversal-gate
#      counter (``mech_directive.py:443``) and R2's wall geometry (``:500``).
#   2. CONTINUATION ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â a REALIZED break (a level has actually given way).
#   3. BREAKOUT ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â a PROSPECTIVE break (the book says one is imminent).
#      Realized-vs-prospective is the whole boundary between 2 and 3; its only
#      authority is the evidence prose at ``mech_directive.py:119-127``
#      ("Resting liquidity supports continuation" vs "Stacking and pulling point
#      to a break"). Getting it backwards is not cosmetic ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â R7
#      (``mech_directive.py:580-588``) fires ONLY on BREAKOUT and caps conviction
#      at WEAK (``:688-694``).
#   4. TWO_SIDED ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â the residual, and the key's DEFER member.
#
# The spec's prohibition on deriving direction from ``resting_depth_ratio``
# (``skills/specialists/liquidity.md`` doctrine 8, "regime is book-skew, not
# price") is carried in: no bias is ever read from a depth ratio, and a bare
# BREAKOUT_IMMINENT regime with no stacking/pulling geometry publishes bias
# NEUTRAL rather than inventing a side.

# NEUTRAL is deliberately absent, not missing. Membership of this dict is the
# test every caller applies, so leaving NEUTRAL out is what makes a far stack or
# a far pull abstain instead of taking a side. Adding it would give F16's two
# abstaining states a direction, which is exactly what the ruling removed.
_IMPLICATION_BIAS = {"BULLISH": "LONG", "BEARISH": "SHORT"}


def _dicts(value: Any) -> list[dict]:
    return [v for v in value if isinstance(v, dict)] if isinstance(value, list) else []


def _event_ts(entry: dict) -> str:
    """Sort key for producer timestamps (ISO-8601 strings sort chronologically)."""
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
    "REFILL/repetition, not size ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â never infer an iceberg from a single large
    block" (``skills/specialists/liquidity.md`` doctrine 3), and
    ``skills/specialists/liquidity.md:156`` defines the STATE as "a
    repeatedly-HELD wall". Repetition is established by EITHER a second HELD
    absorption at the same zone OR the level-reaction monitor's own repetition
    verdict (``S1_CONFIRMED`` / ``test_count >= 2``), so the STATE does not
    become unreachable when the monitor is not wired in.

    Any BROKEN outcome at the same zone disqualifies it ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â a wall that gave way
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
    """
    candidates = [
        e for e in at_levels
        if e.get("level_outcome") == "BROKEN" and e.get("level_swept")
    ]
    candidates.extend(sweeps)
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


# The one pulling state a prospective break must not be built on. F16's
# ``ABSORPTION`` is size that left WITH trades against it: the level was paid for
# and price is still here. Doctrine 4's breakout read is the opposite
# fingerprint, a wall fading BEFORE a test. The two are not merely different,
# their signs are inverses, so admitting this one does not blur the read, it
# contradicts it ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â ``_break_bias`` above rules a broken SUPPORT SHORT, while an
# absorbed support publishes BULLISH.
#
# Named as the one bad state rather than a whitelist of good ones, because a
# marker carrying NO state was written by the four-way sign flip, where every
# pull carried today's ``PULL_UNFILLED`` sign and none of them inverted. Such a
# row is a correct reading and belongs in the scan.
_PULL_HELD_INSTEAD_OF_BREAKING = "ABSORPTION"


def _prospective_break(dynamics: dict) -> tuple[bool, dict | None, str]:
    """``(is_breakout, driving_pull, bias)`` for the prospective-break read.

    Doctrine 4: "Stacking reinforces, pulling abandons. A wall building fast at a
    key level = committed defence. A wall fading *before* a test = defence
    stepping aside -> breakout imminent." Both markers are required to be AT a
    key level, which is the doctrine's own wording, and their producer-assigned
    ``implication`` must agree ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â one-sided marker noise is not a breakout read.

    Since F16 the producer also emits NEUTRAL, for a far stack and a far pull.
    The membership test below drops those, so a breakout is now declared only
    off markers near price, which is doctrine 6 ("do not act on it until price
    approaches") reaching the directive path for the first time. Fewer BREAKOUT
    declarations means R7 (``mech_directive.py:580-588``) fires less often. That
    conservatism was accepted with the ruling; it is a consequence, not a bug.

    F16 also added a pulling state whose sign is deliberately INVERTED, and that
    one is dropped explicitly rather than by the NEUTRAL test, because it is
    directional and would otherwise qualify. See
    ``_PULL_HELD_INSTEAD_OF_BREAKING`` above. The invariant it protects: a
    prospective break of a role must publish the same direction ``_break_bias``
    gives a realized break of that role, or this module contradicts itself across
    two functions and R2 (``mech_directive.py:498-528``) reads a role out of a
    finding whose bias disputes it.

    Nothing routes an absorbed level to ``ABSORPTION_WALL`` instead, and that is
    left alone on purpose: that state's evidence bar is the absorption
    indicator's own events plus a level-reaction repetition
    (``_absorption_wall``, which takes no ``dynamics``), and admitting a marker
    there would lower it. Feeding it is a design question, not this fix.

    ``regime == "BREAKOUT_IMMINENT"`` alone also selects the STATE, but carries
    NO direction: it is a book-skew label and the spec forbids reading direction
    off book skew.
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

    STATE  ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â ABSORPTION_WALL / CONTINUATION / BREAKOUT / TWO_SIDED, in that
             precedence (see the module comment above).
    bias   ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â from the DRIVING LEVEL's role, never from a depth ratio: a defended
             SUPPORT is LONG and a defended RESISTANCE SHORT; a break inverts
             that; a prospective break takes the producer's ``implication``.
             TWO_SIDED is NEUTRAL, and so is a regime-only BREAKOUT.
    level  ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â ``primary_level`` / ``primary_level_role`` are published for the
             three event states. They are load-bearing: R2 reads them
             (``mech_directive.py:498-528``), so does invalidation selection
             (``:709-719``) and the VP co-location weight
             (``fusion.py:293-319``).

    TWO_SIDED is both the residual and the key's DEFER member
    (``contract.py:117``), but it is returned NON-degraded ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â it is a computed
    verdict, not an admission of ignorance. It is therefore NOT the catch-all:
    its evidence line asserts "balanced stacking, with no tested wall or
    absorption event" (``mech_directive.py:128-130``), and "balanced stacking" is
    a claim about ``heatmap_dynamics``. When no event state fired AND the
    dynamics regime is absent or the tracker's pre-warm / post-reset ``UNKNOWN``
    (``dynamics.py:539``), nothing about the book was measured, so the classifier
    returns a degraded DEFER instead of asserting balance.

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
        # No book payload at all ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â the dimension has no own-input this cycle.
        return None

    wall = _absorption_wall(at_levels, key_levels, reactions)
    if wall is not None:
        role = _role_upper(wall, "level_role")
        return _mech_finding(
            "liquidity",
            "ABSORPTION_WALL",
            "LONG" if role == "SUPPORT" else "SHORT" if role == "RESISTANCE" else "NEUTRAL",
            primary_level=wall.get("level_price_zone"),
            primary_level_role=role,
        )

    broke = _realized_break(at_levels, sweeps)
    if broke is not None:
        level = broke.get("level_price_zone")
        if not isinstance(level, (int, float)):
            level = broke.get("price_level")
        return _mech_finding(
            "liquidity",
            "CONTINUATION",
            _break_bias(broke),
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
        return _mech_finding(
            "liquidity",
            "BREAKOUT",
            bias,
            primary_level=level if isinstance(level, (int, float)) else None,
            primary_level_role=role,
        )

    regime = dynamics.get("regime")
    if not isinstance(regime, str) or regime == "UNKNOWN":
        return _defer("liquidity", "book_regime_unknown")

    return _mech_finding("liquidity", "TWO_SIDED", "NEUTRAL")


# ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ options ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬
#
# Both inputs are already deterministic outputs of
# ``OptionsEngine._compute_hedging_pressure`` (``options/engine.py:771-923``):
#
#   * ``regime`` ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â MEAN_REVERSION when ``total_gex >= 0``, else MOMENTUM
#     (``engine.py:801-807``); the ``HedgingRegime`` enum is the whole vocabulary.
#   * ``wall_gravity`` ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â regime-CONDITIONED. In MOMENTUM it is exactly the
#     cleared-wall indicator: ``+1.0`` above the call wall, ``-1.0`` below the put
#     wall, ``0.0`` between (``engine.py:825-829``). In MEAN_REVERSION it is the
#     in-band magnet tilt ``(call_dist - put_dist) / total_dist``
#     (``engine.py:817-822``).
#
# **REVERSAL is never emitted.** The spec collapses two labels into ONE condition
# ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â ``skills/specialists/options.md:68-69``: "REVERSAL / BALANCE: in
# MEAN_REVERSION (GEX>0), spot is in-band between walls; the nearer wall is a
# magnet/fade-point". No field, threshold or rule anywhere in ``src/`` separates
# them, so any split would be invented. The whole MEAN_REVERSION branch emits
# BALANCE (feasibility audit Ãƒâ€šÃ‚Â§7).
#
# The cost is one sentence of evidence prose and NOTHING in the decision path:
# ``mech_directive`` never reads the options STATE. It has no ``options`` local
# (``mech_directive.py:409-413``) ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â options reaches synthesis pre-derived as
# ``inputs.options_regime``, straight off ``ctx['hedging_pressure']['regime']``
# (``mech_inputs.py:74``, ``:197``). The VOTE, meanwhile, is 100% mechanical
# today: it is ``hedging_pressure.direction``, itself a threshold ladder over the
# weighted composite (``engine.py:857-870``).
#
# Two guards that are load-bearing, not decorative:
#
# 1. **``regime == MOMENTUM`` is required for CONTINUATION**, not implied by
#    ``abs(wall_gravity) == 1.0``. The MEAN_REVERSION in-band formula ALSO reaches
#    Ãƒâ€šÃ‚Â±1.0 ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â exactly when spot sits ON one of the walls, so the other distance is 0
#    and the ratio saturates. Dropping the regime conjunct would publish
#    CONTINUATION for a long-gamma book pinned to its put wall.
# 2. **A forced ``wall_gravity`` of 0.0 is not a measurement.** ``engine.py:815``
#    gates the entire computation on ``call_wall > 0 and put_wall > 0 and
#    spot > 0``; failing ANY arm falls through to ``wall_gravity = 0.0``
#    (``:830-831``), which is byte-identical to a genuine "spot between walls".
#    The classifier reproduces that guard rather than reading the zero as balance:
#    the two wall arms from ``hedging_pressure`` itself, and the spot arm from
#    ``ctx["options"]["spot_price"]`` when the snapshot is present. Snapshot and
#    hedging payload are assigned together from one pipeline run
#    (``engine.py:190-191``, ``:1233-1234``), so they cannot describe different
#    spots. This is the DEFER-vs-computed-BALANCE disambiguation for this key:
#    ``DEFER_STATE["options"]`` IS "BALANCE", so ``state`` alone can never carry
#    it ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â only ``degraded`` and ``failure_class`` can.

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
    hedging payload, so its arm is read from the options snapshot ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â a member of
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

    A payload restored by ``OptionsEngine.hydrate_latest`` is complete and
    internally consistent, so every other arm of ``classify_options`` passes and
    the dimension votes at weight 1.0 on a read that ``HYDRATE_MAX_AGE`` lets be
    up to 24 h old. Measured 2026-08-14 over 30 days of
    ``public.hedging_pressure``, time-weighted: a restart landing at a uniformly
    random moment restores a payload past this horizon 29.8 % of the time on ES,
    26.3 % on GC and 60.4 % on NQ, the last because NDX options are RTH-only and
    leave a 17.7 h p95 write gap that still falls under the 24 h cut.

    The test is ``coverage_complete``, NOT ``freshness != "live"``. The two
    sites in this module that decline a freshness gate (``:453-457``,
    ``:1029-1031``) decline because their window is already applied upstream and
    a second one "would be a threshold with no source". That reasoning points
    the other way here: the source exists, because ``_compute_freshness_meta``
    already grades this payload on both the snapshot and the restored path
    (``context_engine.py:730-751``), and ``coverage_complete`` is the line it
    itself calls "stale beyond 2x horizon" (``:717``). Copying
    ``_svi_stale_class``'s literal ``== "live"`` test instead would fire past 30
    minutes, which is below the p50 write gap on all three products and tighter
    than anything the system claims.

    Reads the production grade when present; recomputes the SAME judgement from
    the SAME production constant when it is absent, so the two cannot drift.
    Only a restored payload carries its own ``timestamp``
    (``options/engine.py:1232``), so on the live path the fallback is inert and
    cannot invent staleness.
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

    STATE  ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â CONTINUATION when the book is MOMENTUM (short gamma) AND spot has
             CLEARED a wall (``abs(wall_gravity) == 1.0``); BALANCE otherwise.
             **REVERSAL is unreachable by design** ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â see the module comment.
    bias   ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â ``hedging_pressure.direction`` through ``_HEDGING_BIAS``, which covers
             the whole ``HedgingDirection`` enum. This is the one dimension whose
             vote was already fully deterministic before this sprint.
    level  ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â none. The contract emits no PRIMARY_LEVEL
             (``skills/specialists/options.md:151-165``) and the walls already
             reach the directive independently as ``inputs.call_wall`` /
             ``put_wall`` (``mech_inputs.py:198-203``).

    DEFER (degraded, STATE=BALANCE) on a payload outside the pipeline's coverage
    horizon, an unknown regime, an unusable wall geometry, a missing
    ``wall_gravity`` and an unmapped direction ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â each with its own
    ``failure_class``, because the DEFER state ALIASES the computed one here.

    ``ladder`` is unused; kept for signature uniformity. ``now`` is read only by
    the staleness fallback in ``_hedging_stale``, and only for a payload that
    carries its own ``timestamp``, which on the live path none does.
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
    return _mech_finding("options", "CONTINUATION" if cleared else "BALANCE", bias)


# ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ large_trades ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬
#
# The own input is ``ctx["large_trades"]`` (``tracker.py:145-192``):
# ``recent_alerts[]`` (threshold-crossing prints, capped at the last 10),
# ``recent_followthroughs[]`` and the counters. The print alone is a FOOTPRINT ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â
# ``skills/specialists/large_trades.md`` is emphatic that "aggressor ``side`` is a
# FOOTPRINT, never a direction" and that WHERE the print landed and whether it
# HELD or BROKE "must come from heatmap/absorption ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â never invent it". So the
# outcome states are adjudicated against ``absorption_at_levels``, this key's
# sanctioned CORROBORATE cross-input ("absorption-at-levels HELD vs BROKEN",
# ``registry.py:184-186``), with ``heatmap_key_levels`` (its CONTEXTUALIZE
# cross-input) supplying the bucket geometry for the price join.
#
# **CLIMAX is never emitted.** "Climactic" is a claim about a session size
# DISTRIBUTION and no distribution reaches ``ctx``: ``recent_alerts`` is 10
# already-threshold-crossing prints ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â a truncated tail, not a sample ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â and
# ``threshold_contracts`` is an ABSOLUTE per-product number the tracker does not
# self-normalize (``large_trades.md:122-125``), so any percentile off it would be
# uncalibrated across GC/ES/NQ. Recovering it needs a persisted session baseline,
# i.e. I/O, which Phase 2 forbids. The loss is bounded and conservative:
# ``rev_count`` still rises from ABSORBED at the SAME key
# (``mech_directive.py:441``), and ``_squeeze_watch`` tests
# ``{ABSORBED, CLIMAX} or svi ABSORBING`` as ONE disjunction
# (``mech_directive.py:955``), so the archetype-D carry stays armed.
#
# STATE precedence, and why:
#   1. CONTINUATION ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â a fired follow-through AND the opposing level BROKE. The
#      spec makes the fired follow-through mandatory ("Trigger-grade ONLY with a
#      fired follow-through"); a broken level without one is volume that did not
#      continue.
#   2. ABSORBED ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â the opposing level HELD. Ranked above TWO_SIDED because it is
#      the more specific read of the SAME latest print and it is the arm that
#      feeds the reversal gate.
#   3. TWO_SIDED ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â both aggressor sides among the recent prints and no
#      follow-through fired for any of them. Needs no absorption input, so it
#      still fires on the many cycles where the book cross-reference is absent.
#   4. NEUTRAL ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â no qualifying print at all.
#
# **The DEFER/NEUTRAL split is the amendment to feasibility audit Ãƒâ€šÃ‚Â§6.** The audit
# says ABSORBED "collapses into NEUTRAL" when ``absorption_at_levels`` is absent.
# It must not: ``DEFER_STATE["large_trades"]`` IS "NEUTRAL", and its evidence line
# asserts "No qualifying large prints, so this dimension carries no directional
# signal" (``mech_directive.py:156-158``) ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â a MEASUREMENT. Publishing it while the
# input needed to adjudicate a live print was missing states something false and
# is indistinguishable, on ``state`` alone, from the genuine reading. So NEUTRAL
# is emitted ONLY for an empty ``recent_alerts`` (nothing to adjudicate ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â a real
# measurement), and an unadjudicable print DEFERS with its own ``failure_class``.

_SIDE_BIAS = {"BUY": "LONG", "SELL": "SHORT"}
# ABSORBED inverts: the print drove into a level that HELD, so the aggressor is
# the LOSING side (``large_trades.md:79-81``).
_ABSORBED_BIAS = {"BUY": "SHORT", "SELL": "LONG"}
# The level role that OPPOSES an aggressor ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â a buyer is opposed by resistance, a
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
    back-reference to the alert's ``trade_id`` ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â an exact identity join, not a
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
    here ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â the bucket IS the producer's tolerance.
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

    STATE  ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â CONTINUATION / ABSORBED / TWO_SIDED / NEUTRAL, in that precedence
             (see the module comment above). **CLIMAX is unreachable by design.**
    bias   ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â the aggressor ``side`` of the driving print for CONTINUATION,
             **INVERTED** for ABSORBED; NEUTRAL for TWO_SIDED and NEUTRAL.
    level  ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â none. The contract emits no PRIMARY_LEVEL
             (``skills/specialists/large_trades.md:152-164``), and the spec
             forbids this dimension from locating a level at all.

    DEFER (degraded, STATE=NEUTRAL) whenever a live print exists but the input
    needed to adjudicate its outcome does not ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â each cause carrying its own
    ``failure_class``, because the DEFER state ALIASES the computed one here.

    ``ladder`` and ``now`` are unused; kept for signature uniformity. The alert
    window is already applied by the tracker (``tracker.py:154-159``), so no
    second freshness threshold is invented here.
    """
    if not isinstance(ctx, dict):
        return None
    large = ctx.get("large_trades")
    if not isinstance(large, dict):
        return None

    alerts = _dicts(large.get("recent_alerts"))
    if not alerts:
        # Nothing to adjudicate ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â the only genuine NEUTRAL measurement.
        return _mech_finding("large_trades", "NEUTRAL", "NEUTRAL")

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
        return _mech_finding("large_trades", "CONTINUATION", _SIDE_BIAS[side])
    if outcome == "HELD":
        return _mech_finding("large_trades", "ABSORBED", _ABSORBED_BIAS[side])

    sides = {a.get("side") for a in alerts}
    if {"BUY", "SELL"} <= sides and not any(
        _followthrough_fired(a, followthroughs) for a in alerts
    ):
        return _mech_finding("large_trades", "TWO_SIDED", "NEUTRAL")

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


# ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ volume_profile ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬
#
# **This dimension emits DEFER and nothing else.** It is the one key whose
# vote-bearing inputs are not computed in production at all.
#
# ``developing_va_enabled`` defaults to False (``volume_profile/config.py:22``)
# and gates both the accumulation (``tracker.py:320``) and the read
# (``tracker.py:407``), so ``developing_value_area_low/high``, ``developing_poc``
# and ``developing_coverage_minutes`` are None on EVERY ``get_state``. Verified
# three ways on 2026-08-04, not assumed: the dataclass default; ``false`` in every
# shipped product template (``config/templates/{gc,es,nq}-default.yaml``); and no
# ``VOLUME_PROFILE_*`` variable in the environment of any of the three running
# product containers, so the ``VOLUME_PROFILE_DEVELOPING_VA_ENABLED`` override is
# unset for all of them.
#
# The spec's doctrine is unambiguous and is the reason no BALANCE is emitted
# instead (``skills/specialists/volume_profile.md:59-66``): the live vote must be
# read off the DEVELOPING value area, and the session VA is CONTEXT only ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â "The
# session VA widens through the day, so by the afternoon nearly every move falls
# 'inside value' ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â that manufactures false Balance." A confident BALANCE off the
# session VA is exactly the manufactured claim the spec names.
#
# ``excursion_started_at`` (``context_engine.py:380-430``) is deliberately NOT
# used as an acceptance proxy. It is uncalibrated and has no spec basis, and it
# feeds the very rule it would corrupt: R8 fires only when
# ``_fstate(vp) != "CONTINUATION"``, so an invented CONTINUATION would SUPPRESS a
# WAIT on a live directional call.
#
# **What deferring costs, checked at source rather than assumed:**
#   * ``_fstate(vp)`` has exactly ONE call site ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â R8, ``mech_directive.py:597``,
#     testing ``!= "CONTINUATION"``. ``None`` (degraded) satisfies it identically
#     to ``"BALANCE"``, so R8 fires on precisely the same cycles.
#   * ``_flevel(vp)`` (``:717``, invalidation selection) returns None either way:
#     the contract's PRIMARY_LEVEL is the developing POC / developing VA edge
#     (``volume_profile.md:102-103``), also None today, and publishing the SESSION
#     poc instead would move the VPÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Âbook co-location weight
#     (``fusion.py:293-319``) onto a level the spec calls context, not a vote.
#   * In fusion the vote would be NEUTRAL either way, and ``fuse_panel`` skips
#     every ``dv.vote == 0`` dimension before tallying (``fusion.py:390-393``), so
#     ``alignment_score`` / ``dimensions_aligned`` are unchanged.
#   The one observable difference is the ``present=`` attribute on the VP row of
#   the rendered panel XML ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â prompt text, never a decision.
#
# When the flag IS enabled the three states become computable (feasibility audit
# Ãƒâ€šÃ‚Â§5) but this phase implements no rule for them, so the DEFER carries a DIFFERENT
# ``failure_class`` rather than a hardcoded "disabled" that would then be a lie.
# ``DEFER_STATE["volume_profile"]`` is "BALANCE" ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â the same label a computed read
# would carry ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â so ``degraded`` and ``failure_class`` are the only disambiguators.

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

    STATE  ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â always ``DEFER_STATE["volume_profile"]`` with ``degraded=True``.
    bias   ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â NEUTRAL, from ``_defer``. There is no non-DEFER path, so the
             "every non-DEFER finding carries a bias" invariant holds vacuously
             and is pinned by test as such.
    level  ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â none.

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
    # here ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â say THAT, rather than blaming a flag that is evidently on.
    return _defer("volume_profile", "developing_va_unimplemented")


# ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ Whole-panel classification ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬

# Every classifier, keyed by the specialist key it replaces. Uniform
# ``(ctx, ladder, now)`` signature; each returns a ``Finding`` or None, where
# None means "this dimension had no own-input this cycle".
CLASSIFIERS: dict[str, Any] = {
    "svi": classify_svi,
    "cumulative_delta": classify_cumulative_delta,
    "liquidity": classify_liquidity,
    "volume_profile": classify_volume_profile,
    "large_trades": classify_large_trades,
    "options": classify_options,
}

_logger = logging.getLogger(__name__)


def _run_classifiers(
    ctx: dict[str, Any],
    ladder: dict[str, Any] | None,
    now: datetime | None,
) -> tuple[dict[str, Finding], set[str]]:
    """Run every classifier; return ``(findings, keys_that_raised)``. TOTAL.

    The raised set is what separates "this market gave me nothing to read" from
    "my code is broken" ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â indistinguishable in the findings dict, where both are
    simply absent.
    """
    out: dict[str, Finding] = {}
    raised: set[str] = set()
    for key, fn in CLASSIFIERS.items():
        try:
            finding = fn(ctx, ladder, now)
        except Exception:  # pragma: no cover ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â defensive; never breaks the cycle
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

    A classifier that raises is DROPPED rather than propagated ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â the mechanical
    path is never allowed to break the cycle, and a dropped key degrades exactly
    like a dimension with no own-input.
    """
    return _run_classifiers(ctx, ladder, now)[0]


def classify_panel_findings(
    ctx: dict[str, Any],
    ladder: dict[str, Any] | None = None,
    now: datetime | None = None,
) -> dict[str, Finding]:
    """``classify_all`` widened to the PANEL contract: always all six keys.

    ``SpecialistPanel.findings`` must carry every key ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â a key with no call is a
    typed DEFER, never absent (``runtime.SpecialistPanel``) ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â because fusion and
    persistence both count over it. ``classify_all``'s omissions are correct for
    the DIRECTIVE, where ``_fstate`` reads absent and degraded identically, but
    they would silently shrink a panel. The two contracts differ, so they get
    two functions rather than one that is subtly wrong in one of its callers.

    A key that RAISED is filled as ``classifier_error``, not ``no_own_input``
    (council F19). Both are DEFERs and fuse identically, so the only place the
    difference can ever surface is the persisted ``failure_class`` ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â and the
    sprint is judged on those rows. Collapsed into ``no_own_input``, a classifier
    crashing on every cycle reads as a market that never carried the input, which
    is the one reading that makes the defect invisible for as long as it lasts.
    """
    findings, raised = _run_classifiers(ctx, ladder, now)
    for key in CLASSIFIERS:
        if key not in findings:
            findings[key] = _defer(
                key, "classifier_error" if key in raised else "no_own_input"
            )
    return findings

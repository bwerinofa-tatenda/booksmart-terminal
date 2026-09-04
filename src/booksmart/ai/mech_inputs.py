"""Distiller: ctx / fusion / panel / ladder → ``SynthInputs`` (Plan 3 Commit B).

The pure synthesizer (``booksmart.ai.mech_directive``) never touches ``ctx``.
``build_synth_inputs`` is the single adapter that binds the §1.1 concepts to the
verbatim live-context key paths recorded in ``KEYMAP`` below and hands the
synthesizer a fully-distilled ``SynthInputs``.

Findings come from the panel it is HANDED and from nowhere else. Phase 4a used
to classify a second set here and swap them in, which left the distiller taking
its findings from one source and ``dominant_side`` / the dimension counts / the
flow vote — the fusion of those same six keys — from another. Council #4: the
swap belongs at the panel, before ``fuse_panel``, so one source answers for the
whole directive. ``compare_findings`` stays here (it is the same comparison) but
the cycle now calls it, with the two panels it actually built, and persists the
result rather than only printing it.

TOTALITY CONTRACT (mirrors the synthesizer): any missing / malformed input
degrades to ``None`` (or an empty event tuple) — an empty ``ctx`` yields a
``SynthInputs`` of Nones and NEVER raises. Every concept resolves to a real
source key (see ``KEYMAP``); the only degradation-to-constant is
``value_reject_active`` (see the KEYMAP note — the detector-active fact is
orchestrator-owned, not carried in ``ctx``, and the synthesizer never emits a
VALUE_REJECT token, so it is inert).

Key-path evidence (verified 2026-07-16 against branch ``symbol-agnostic``):
  * volume_profile VAH/VAL/POC — ``volume_profile_tracker.get_state`` keys
    ``value_area_high`` / ``value_area_low`` / ``poc`` (tracker.py:194-196;
    read the same way by bias_tracker._eval_value_accept:593-601).
  * svi divergence — ``ctx['svi']['pressure_price_divergence']``
    (bias_tracker.py:487).
  * absorption events — ``ctx['absorption_at_levels']`` (liquidity-owned payload,
    registry.py:262); per-entry ``level_outcome`` (BOOK verdict HELD/BROKEN,
    Decision D3 — bias_tracker._eval_absorption:550), ``level_price_zone`` /
    ``price_level`` (:554-556), ``level_role`` (:560), ``side``, ``timestamp``.
  * sweep events — ``ctx['absorption_sweeps']`` (registry.py:261); per-entry
    ``price_level`` (bias_tracker._eval_sweep:577), ``timestamp``
    (detector.get_recent_sweeps:666-667).
  * options regime + walls — ``ctx['hedging_pressure']`` keys ``regime`` /
    ``call_wall_strike`` / ``put_wall_strike`` (options/engine.py:890-905),
    fallback ``ctx['options']`` (engine.py:307-310).
  * calendar — the NEAREST ``ctx['calendar'][*]`` entry by numeric
    ``minutes_until`` (feed order is unsorted document order), keys
    ``event_name`` / ``minutes_until`` / ``impact`` (prompt_builder.py:1886-1887).
  * price — ``current_price_from_context`` canonical helper (bias_tracker.py:388).
  * ladder — ``DeltaTracker.get_regime_ladder`` per-window ``price_regime`` /
    ``vol_regime`` (tracker.py:455-461).
"""

from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass
from datetime import datetime, timezone

from booksmart.ai import mech_dimensions
from booksmart.ai.mech_directive import (
    AbsorptionEvent,
    CalendarNext,
    SweepEvent,
    SynthInputs,
)
from booksmart.signals.bias_tracker import current_price_from_context

logger = logging.getLogger(__name__)

# §1.1 concept → verified live-context key path (the B.1 preflight record).
KEYMAP: dict[str, str] = {
    "dominant_side": "fusion.dominant_side",
    "long_dims": "fusion.long_dimensions_aligned",
    "short_dims": "fusion.short_dimensions_aligned",
    "flow_agreement": "fusion.flow_vote.agreement",
    "flow_direction": "fusion.flow_vote.direction",
    # Distilled and CARRIED but never read by any rule R1-R8 (council F17) —
    # ``flow_agreement`` and ``flow_direction`` are what the rules vote on. Left
    # in because it is the flow leg's own quality label and the natural input for
    # a future rule; recorded here so a reader does not assume the synthesizer
    # weighs the flow's quality when it does not.
    "flow_quality": "fusion.flow_vote.quality (CARRIED, UNREAD)",
    "findings": "panel.findings[key]",
    "price": "current_price_from_context(ctx)",
    "vah": "ctx['volume_profile']['value_area_high']",
    "val": "ctx['volume_profile']['value_area_low']",
    "poc": "ctx['volume_profile']['poc']",
    "svi_pressure_price_divergence": "ctx['svi']['pressure_price_divergence']",
    "absorption_events": (
        "ctx['absorption_at_levels'][*]: side / (level_price_zone|price_level) / "
        "level_role / timestamp / level_outcome"
    ),
    "sweep_events": "ctx['absorption_sweeps'][*]: price_level / timestamp",
    "options_regime": "ctx['hedging_pressure']['regime']",
    "call_wall": "ctx['hedging_pressure']['call_wall_strike'] (fallback ctx['options'])",
    "put_wall": "ctx['hedging_pressure']['put_wall_strike'] (fallback ctx['options'])",
    # value_reject_active is NOT a ctx concept: the detector-active fact is the
    # orchestrator's _value_reject_detector_active flag (config AI_VALUE_REJECT_ENABLED),
    # not passed to this distiller (the B.1 signature is locked to ctx/fusion/panel/
    # ladder/product). The synthesizer never emits a VALUE_REJECT token, so this is
    # inert — degrade to False (never arms a token that could not fire; §1.6).
    "value_reject_active": "CONST False (orchestrator-owned flag; synthesizer never emits VALUE_REJECT)",
    "calendar_next": "min(ctx['calendar'][*] by minutes_until): event_name / minutes_until / impact",
    "trend_1h": "ladder['1h']['price_regime']",
    "trend_30m": "ladder['30m']['price_regime']",
    "vol_30m": "ladder['30m']['vol_regime']",
}


def _as_float(x: object) -> float | None:
    try:
        return float(x)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None


def _pos_float(x: object) -> float | None:
    """Positive float or None — a 0.0 / absent wall reads as absent, not $0."""
    f = _as_float(x)
    return f if f is not None and f > 0 else None


def _age_seconds(ts: object, now: datetime) -> float | None:
    """Seconds between an ISO-8601 timestamp and ``now`` (None when unparseable)."""
    if not isinstance(ts, str) or not ts:
        return None
    try:
        dt = datetime.fromisoformat(ts)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return (now - dt).total_seconds()


def _section(ctx: dict, key: str) -> dict:
    """A ctx section read, degrading a malformed-TYPED value to ``{}`` (totality).

    Widens the ``ctx.get(key) or {}`` idiom so a section stored as a non-dict
    (string / int / list) degrades exactly like an absent key — never an
    ``AttributeError`` on the subsequent ``.get``.
    """
    v = ctx.get(key)
    return v if isinstance(v, dict) else {}


def _events(ctx: dict, key: str) -> tuple:
    """A ctx event-container read, degrading any non-list/tuple to ``()`` (totality).

    A container stored as a dict / string / scalar is not an event list — degrade
    to empty rather than iterating dict keys or string characters.
    """
    v = ctx.get(key)
    return tuple(v) if isinstance(v, (list, tuple)) else ()


@dataclass(frozen=True)
class FindingsParity:
    """The per-key (state, degraded) diff between the LLM and mech findings.

    ``degraded`` is part of the compared pair, never ``state`` alone: every key's
    DEFER state is ALSO a legitimate computed state (``contract.py:113-120`` —
    cumulative_delta BALANCED, svi NEUTRAL, liquidity TWO_SIDED…), so two sides
    can print the same STATE while one of them is saying "I could not answer".
    Scoring state alone manufactures agreement.
    """

    agree: int
    total: int
    text: str


def compare_findings(llm: dict, mech: dict) -> FindingsParity:
    """Score the two findings sets against each other. Pure — no logging, no I/O.

    Computed on every cycle that HAS both sets, whichever one is in force — this
    is the no-shadow ruling's "verification concurrent with live", so the
    comparison must not be conditional on the switch it is meant to inform.

    It must not be conditional on the switch in the other direction either.
    Called from inside the distiller it compared ``panel.findings`` against a
    freshly classified set — and once Phase 5 built the panel mechanically that
    was mech against mech, printed under an ``llm|mech`` header (council #10).
    The caller now supplies both sides explicitly and skips the comparison when
    there is no LLM panel to compare against.
    """

    def _pair(f) -> str:
        if f is None:
            return "-"
        return f"{f.state}{'*' if f.degraded else ''}"

    parts = []
    agree = 0
    for key in mech_dimensions.CLASSIFIERS:
        a, b = llm.get(key), mech.get(key)
        same = _pair(a) == _pair(b)
        agree += same
        parts.append(f"{key}={_pair(a)}|{_pair(b)}{'' if same else ' X'}")
    return FindingsParity(
        agree=agree, total=len(mech_dimensions.CLASSIFIERS), text="  ".join(parts)
    )


def log_findings_parity(parity: FindingsParity) -> None:
    """Print the parity line. The MEASUREMENT is ``compare_findings`` (council F9).

    The level check guards only the print. It used to guard the comparison too,
    which made ``LOG_LEVEL=WARNING`` delete the sprint's headline measurement —
    and the log line was the only copy, so nothing downstream could notice.
    """
    if not logger.isEnabledFor(logging.INFO):
        return
    logger.info(
        "mech-findings parity %d/%d (llm|mech, * = degraded): %s",
        parity.agree,
        parity.total,
        parity.text,
    )


def build_synth_inputs(
    ctx, fusion, panel, ladder, product, *, now: datetime | None = None
) -> SynthInputs:
    """Distil live state into ``SynthInputs`` (§1.1). TOTAL — never raises.

    ``product`` is part of the locked B.1 signature; the per-product constants it
    carries (``tick_size`` / ``level_grid``) flow through ``SynthParams`` built at
    the call site, not through ``SynthInputs``, so it is not read here.

    ``findings`` are the panel's, and ``fusion`` is that same panel fused — one
    source for the whole directive. The Phase 4a swap used to happen HERE, which
    made it partial: ``rules_fired`` voted on one set of six findings while
    ``dominant_side``, the dimension counts and the flow vote (the fusion of
    those six) still came from the other. Since conviction is derived from the
    dimension counts, a "mechanical" directive could carry an LLM-decided tier.
    The swap now happens at the panel, before ``fuse_panel`` (council #4).

    ``now`` is the CYCLE's clock, passed in so the classifiers, the event ages
    distilled here and the panel all age against one instant (council #21).
    Defaults to the wall clock for direct callers.
    """
    del product  # locked-signature arg; constants flow via SynthParams (see docstring)

    ctx = ctx or {}
    ladder = ladder if isinstance(ladder, dict) else {}
    if now is None:
        now = datetime.now(timezone.utc)

    flow_vote = fusion.flow_vote

    findings = dict(getattr(panel, "findings", None) or {})

    # ── ctx: value area + POC ───────────────────────────────────────────────────
    vp = _section(ctx, "volume_profile")
    vah = _as_float(vp.get("value_area_high"))
    val = _as_float(vp.get("value_area_low"))
    poc = _as_float(vp.get("poc"))

    # ── ctx: svi divergence flag ────────────────────────────────────────────────
    svi = _section(ctx, "svi")
    svi_div = bool(svi.get("pressure_price_divergence"))

    # ── ctx: absorption-at-levels events (liquidity-owned) ──────────────────────
    absorption_events = tuple(
        AbsorptionEvent(
            side=e.get("side"),
            price=(
                _as_float(e.get("level_price_zone"))
                if _as_float(e.get("level_price_zone")) is not None
                else _as_float(e.get("price_level"))
            ),
            role=e.get("level_role"),
            age_seconds=_age_seconds(e.get("timestamp"), now),
            outcome=e.get("level_outcome"),
        )
        for e in _events(ctx, "absorption_at_levels")
        if isinstance(e, dict)
    )

    # ── ctx: absorption sweeps ──────────────────────────────────────────────────
    sweep_events = tuple(
        SweepEvent(
            age_seconds=_age_seconds(s.get("timestamp"), now),
            price=_as_float(s.get("price_level")),
        )
        for s in _events(ctx, "absorption_sweeps")
        if isinstance(s, dict)
    )

    # ── ctx: options regime + walls (hedging_pressure, fallback options) ────────
    hp = _section(ctx, "hedging_pressure")
    opt = _section(ctx, "options")
    options_regime = hp.get("regime")
    call_wall = _pos_float(hp.get("call_wall_strike"))
    if call_wall is None:
        call_wall = _pos_float(opt.get("call_wall_strike"))
    put_wall = _pos_float(hp.get("put_wall_strike"))
    if put_wall is None:
        put_wall = _pos_float(opt.get("put_wall_strike"))

    # ── ctx: calendar (NEAREST event by minutes_until, not feed order) ──────────
    # The FF-XML news-owner path preserves unsorted document order, so select the
    # entry with the smallest numeric minutes_until rather than binding index [0];
    # when no entry carries a numeric minutes_until, degrade to None.
    calendar_next = None
    nearest = None
    nearest_minutes = None
    for e in _events(ctx, "calendar"):
        if not isinstance(e, dict):
            continue
        m = _as_float(e.get("minutes_until"))
        if m is None:
            continue
        if nearest_minutes is None or m < nearest_minutes:
            nearest_minutes = m
            nearest = e
    if nearest is not None:
        calendar_next = CalendarNext(
            name=nearest.get("event_name"),
            minutes_until=nearest_minutes,
            impact=nearest.get("impact"),
        )

    def _ladder(window: str, field: str) -> str | None:
        row = ladder.get(window)
        return row.get(field) if isinstance(row, dict) else None

    return SynthInputs(
        dominant_side=fusion.dominant_side,
        long_dims=fusion.long_dimensions_aligned,
        short_dims=fusion.short_dimensions_aligned,
        flow_agreement=flow_vote.agreement,
        flow_direction=flow_vote.direction,
        flow_quality=flow_vote.quality,
        findings=findings,
        price=current_price_from_context(ctx),
        vah=vah,
        val=val,
        poc=poc,
        svi_pressure_price_divergence=svi_div,
        absorption_events=absorption_events,
        sweep_events=sweep_events,
        options_regime=options_regime,
        call_wall=call_wall,
        put_wall=put_wall,
        value_reject_active=False,
        calendar_next=calendar_next,
        trend_1h=_ladder("1h", "price_regime"),
        trend_30m=_ladder("30m", "price_regime"),
        vol_30m=_ladder("30m", "vol_regime"),
    )


def synth_inputs_json(inputs: SynthInputs) -> str | None:
    """The stored snapshot of what a directive was synthesized from (D504 item 2).

    Returns None rather than raising: the snapshot is a research artifact and the
    bias cycle must not fail for it.
    """
    try:
        return json.dumps(asdict(inputs), default=str)
    except Exception:
        logger.warning("synth-inputs snapshot failed (row stores NULL)", exc_info=True)
        return None

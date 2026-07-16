"""Distiller: ctx / fusion / panel / ladder → ``SynthInputs`` (Plan 3 Commit B).

The pure synthesizer (``booksmart.ai.mech_directive``) never touches ``ctx``.
``build_synth_inputs`` is the single adapter that binds the §1.1 concepts to the
verbatim live-context key paths recorded in ``KEYMAP`` below and hands the
synthesizer a fully-distilled ``SynthInputs``.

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
  * calendar — ``ctx['calendar'][0]`` keys ``event_name`` / ``minutes_until`` /
    ``impact`` (prompt_builder.py:1886-1887).
  * price — ``current_price_from_context`` canonical helper (bias_tracker.py:388).
  * ladder — ``DeltaTracker.get_regime_ladder`` per-window ``price_regime`` /
    ``vol_regime`` (tracker.py:455-461).
"""

from __future__ import annotations

from datetime import datetime, timezone

from booksmart.ai.mech_directive import (
    AbsorptionEvent,
    CalendarNext,
    SweepEvent,
    SynthInputs,
)
from booksmart.signals.bias_tracker import current_price_from_context

# §1.1 concept → verified live-context key path (the B.1 preflight record).
KEYMAP: dict[str, str] = {
    # fusion
    "dominant_side": "fusion.dominant_side",
    "long_dims": "fusion.long_dimensions_aligned",
    "short_dims": "fusion.short_dimensions_aligned",
    "flow_agreement": "fusion.flow_vote.agreement",
    "flow_direction": "fusion.flow_vote.direction",
    "flow_quality": "fusion.flow_vote.quality",
    # findings
    "findings": "panel.findings[key]",
    # ctx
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
    "calendar_next": "ctx['calendar'][0]: event_name / minutes_until / impact",
    # ladder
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


def build_synth_inputs(ctx, fusion, panel, ladder, product) -> SynthInputs:
    """Distil live state into ``SynthInputs`` (§1.1). TOTAL — never raises.

    ``product`` is part of the locked B.1 signature; the per-product constants it
    carries (``tick_size`` / ``level_grid``) flow through ``SynthParams`` built at
    the call site, not through ``SynthInputs``, so it is not read here.
    """
    del product  # locked-signature arg; constants flow via SynthParams (see docstring)

    ctx = ctx or {}
    ladder = ladder if isinstance(ladder, dict) else {}
    now = datetime.now(timezone.utc)

    # ── fusion ────────────────────────────────────────────────────────────────
    flow_vote = fusion.flow_vote

    # ── findings ──────────────────────────────────────────────────────────────
    findings = dict(getattr(panel, "findings", None) or {})

    # ── ctx: value area + POC ───────────────────────────────────────────────────
    vp = ctx.get("volume_profile") or {}
    vah = _as_float(vp.get("value_area_high"))
    val = _as_float(vp.get("value_area_low"))
    poc = _as_float(vp.get("poc"))

    # ── ctx: svi divergence flag ────────────────────────────────────────────────
    svi = ctx.get("svi") or {}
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
        for e in (ctx.get("absorption_at_levels") or [])
        if isinstance(e, dict)
    )

    # ── ctx: absorption sweeps ──────────────────────────────────────────────────
    sweep_events = tuple(
        SweepEvent(
            age_seconds=_age_seconds(s.get("timestamp"), now),
            price=_as_float(s.get("price_level")),
        )
        for s in (ctx.get("absorption_sweeps") or [])
        if isinstance(s, dict)
    )

    # ── ctx: options regime + walls (hedging_pressure, fallback options) ────────
    hp = ctx.get("hedging_pressure") or {}
    opt = ctx.get("options") or {}
    options_regime = hp.get("regime")
    call_wall = _pos_float(hp.get("call_wall_strike"))
    if call_wall is None:
        call_wall = _pos_float(opt.get("call_wall_strike"))
    put_wall = _pos_float(hp.get("put_wall_strike"))
    if put_wall is None:
        put_wall = _pos_float(opt.get("put_wall_strike"))

    # ── ctx: calendar (next event only) ─────────────────────────────────────────
    calendar = ctx.get("calendar") or []
    calendar_next = None
    if calendar and isinstance(calendar[0], dict):
        c0 = calendar[0]
        calendar_next = CalendarNext(
            name=c0.get("event_name"),
            minutes_until=_as_float(c0.get("minutes_until")),
            impact=c0.get("impact"),
        )

    # ── ladder ──────────────────────────────────────────────────────────────────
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

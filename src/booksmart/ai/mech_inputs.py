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
  * calendar facts — ``ctx['options']['expiration_ledger']`` in memory or after a
    JSONB round trip (options/engine.py); holidays from ``core.market_holidays``;
    the closes and the monthly option termination rule from ``product``.
  * price — ``current_price_from_context`` canonical helper (bias_tracker.py:388).
  * ladder — ``DeltaTracker.get_regime_ladder`` per-window ``price_regime`` /
    ``vol_regime`` (tracker.py:455-461).
"""

from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass
from datetime import date, datetime, time, timezone

from booksmart.ai import mech_dimensions
from booksmart.ai.mech_directive import (
    AbsorptionEvent,
    CalendarFacts,
    CalendarNext,
    LargestBlockFacts,
    SweepEvent,
    SynthInputs,
)
from booksmart.core.contract_calendar import MONTH_CODE_TO_NUM
from booksmart.core.market_holidays import (
    CALENDAR_HORIZON_END,
    HolidaySemantics,
    resolve_holiday,
    validate_coverage,
)
from booksmart.core.market_hours import ET_TZ
from booksmart.indicators.delta.reward import divergent_timeframes
from booksmart.killzones.scheduler import KillzoneScheduler
from booksmart.options.expiration_ledger import (
    CHAIN_VOLUME_ZERO,
    FRONT_VOLUME_ZERO,
    GAMMA_MEDIAN_NOT_POSITIVE,
    SETTLED,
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
    "delta_divergent_timeframes": "ctx['delta']['timeframes'] via reward.divergent_timeframes, 5m to 1h",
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
    "calendar_facts": (
        "ctx['options']['expiration_ledger']: front / largest / reasons; core.market_holidays; "
        "product.product_id / product.market_hours.cash_session / "
        "product.options.session_close_et / product.calendar; the cycle clock in ET"
    ),
    "trend_1h": "ladder['1h']['price_regime']",
    "trend_30m": "ladder['30m']['price_regime']",
    "vol_30m": "ladder['30m']['vol_regime']",
}

# 4h and 8h survive the daily CME reset, so a gap there is expected and not a
# divergence (skills/specialists/cumulative_delta.md:84-86, D610).
_DIVERGENCE_WINDOWS = ("5m", "10m", "15m", "30m", "1h")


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


_WEEKDAYS = ("MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY")
_LEDGER_MISSING = "expiration_ledger_missing"
_FRONT_STALE = "front_context_stale"


def _as_int(x: object) -> int | None:
    return x if isinstance(x, int) and not isinstance(x, bool) else None


def _as_date(x: object) -> date | None:
    """A date from a date, a datetime, or the ISO string a JSONB round trip leaves."""
    if isinstance(x, datetime):
        return x.date()
    if isinstance(x, date):
        return x
    try:
        return date.fromisoformat(x[:10]) if isinstance(x, str) else None
    except ValueError:
        return None


def _as_datetime(x: object) -> datetime | None:
    if isinstance(x, datetime):
        return x
    try:
        return datetime.fromisoformat(x) if isinstance(x, str) else None
    except ValueError:
        return None


def _holiday(day: date) -> tuple[str, str | None, str | None]:
    """(semantics, holiday reason, clock reason) for one ET date, step 8 call (a)."""
    if not validate_coverage(day, day).covered:
        return "unknown", "calendar_horizon_exceeded", "calendar_horizon_exceeded"
    info = resolve_holiday(day)
    if info.semantics is HolidaySemantics.FULL_CLOSURE:
        return "full_closure", None, "full_closure"
    if info.semantics is HolidaySemantics.EARLY_CLOSE:
        return "early_close", None, "early_close_time_unknown"
    if info.name is not None:
        return "unknown", "holiday_semantics_unknown", "holiday_semantics_unknown"
    # Inside the horizon the generator and the early-close rules are the whole sourced set.
    return "none_scheduled", None, "weekend" if day.weekday() >= 5 else None


def _clock_fact(
    value: time | None, missing: str, clock_reason: str | None
) -> tuple[time | None, str | None]:
    """A close time on an ordinary weekday, else None with the reason."""
    if value is None:
        return None, missing
    if clock_reason is not None:
        return None, clock_reason
    return value, None


def _termination_dte(calendar: object, today: date) -> tuple[int | None, str | None]:
    """Days to the next monthly option termination, step 8 call (i)."""
    rule = getattr(calendar, "calculate_option_expiry", None)
    if rule is None:
        return None, "no_monthly_option_termination_rule"
    upcoming = min(
        day
        for year in (today.year, today.year + 1)
        for code in MONTH_CODE_TO_NUM
        if (day := rule(code, year)) >= today
    )
    if upcoming > CALENDAR_HORIZON_END:
        return None, "calendar_horizon_exceeded"
    return (upcoming - today).days, None


def _largest(ledger: dict) -> tuple[LargestBlockFacts | None, str | None]:
    """The whole largest-block group, or None with the reason (step 8 blocker 6)."""
    raw = ledger.get("largest")
    if not isinstance(raw, dict):
        reason = ledger.get("open_interest_unavailable_reason")
        return None, reason or "no_dte1_block_with_open_interest"
    share = _as_float(raw.get("oi_share"))
    if share is None:
        return None, "largest_oi_share_unavailable"
    expiration = _as_date(raw.get("expiration_date"))
    matches = raw.get("matches_rule")
    if expiration is None or not isinstance(matches, bool):
        return None, "largest_block_malformed"
    return LargestBlockFacts(expiration, share, matches), None


def _calendar_facts(opt: dict, product: object, now: datetime) -> CalendarFacts:
    """Calendar and expiration facts for this cycle (mech-calendar plan step 8)."""
    et = now.astimezone(ET_TZ)
    today = now.astimezone(timezone.utc).date()
    semantics, holiday_reason, clock_reason = _holiday(et.date())
    cash = getattr(getattr(product, "market_hours", None), "cash_session", None)
    cash_close, cash_reason = _clock_fact(cash[1] if cash else None, "no_cash_session", clock_reason)
    index_close, index_reason = _clock_fact(
        getattr(getattr(product, "options", None), "session_close_et", None),
        "no_index_options",
        clock_reason,
    )
    termination_dte, termination_reason = _termination_dte(getattr(product, "calendar", None), today)

    ledger = opt.get("expiration_ledger")
    ledger_reason = None if isinstance(ledger, dict) else _LEDGER_MISSING
    ledger = ledger if isinstance(ledger, dict) else {}
    front_expiration = _as_date(ledger.get("front_expiration"))
    front_root = ledger.get("front_root")
    front = ledger.get("front")
    if not isinstance(front, dict):
        missing = ledger_reason or "front_context_missing"
        front = {"baseline_unavailable_reason": missing, "gamma_ratio_unavailable_reason": missing}
    front_reason = None if front_expiration else ledger_reason or "no_front_expiration"
    as_of = _as_datetime(front.get("as_of"))
    largest, largest_reason = (None, ledger_reason) if ledger_reason else _largest(ledger)
    if as_of is not None and as_of.astimezone(timezone.utc).date() != today:
        # Polled on an earlier session date, so every block fact in it has aged out.
        front_expiration, front_root, front_reason = None, None, _FRONT_STALE
        front = {
            "baseline_unavailable_reason": _FRONT_STALE,
            "gamma_ratio_unavailable_reason": _FRONT_STALE,
        }
        largest, largest_reason = None, _FRONT_STALE
    settles_utc = _as_datetime(front.get("settles_utc"))
    if settles_utc is None:
        # No settle stamp (CBOE): an index option has settled by its ET date's cash close.
        settled = bool(cash) and front_expiration == et.date() and et.time() >= cash[1]
    else:
        settled = now >= settles_utc
    if settled and front.get("gamma_ratio_unavailable_reason") in (
        None,
        GAMMA_MEDIAN_NOT_POSITIVE,
        CHAIN_VOLUME_ZERO,
        FRONT_VOLUME_ZERO,
    ):
        # A settle at the read clock replaces the poll's ratio or a reason ranked below it.
        front = {**front, "abs_gex_vol_ratio": None, "gamma_ratio_unavailable_reason": SETTLED}

    return CalendarFacts(
        product_id=getattr(product, "product_id", None),
        holiday_semantics=semantics,
        holiday_unavailable_reason=holiday_reason,
        weekday=_WEEKDAYS[et.weekday()],
        session=KillzoneScheduler().get_current_session(at=now),
        as_of_et=et.time(),
        cash_close_et=cash_close,
        clock_unavailable_reason=cash_reason,
        index_options_close_et=index_close,
        index_options_close_unavailable_reason=index_reason,
        front_expiration=front_expiration,
        front_root=front_root,
        front_dte=(front_expiration - today).days if front_expiration else None,
        front_settles_utc=settles_utc,
        front_unavailable_reason=front_reason,
        front_volume_ratio=_as_float(front.get("volume_ratio")),
        front_rank=_as_int(front.get("rank")),
        baseline_sessions=_as_int(front.get("baseline_sessions")),
        baseline_unavailable_reason=front.get("baseline_unavailable_reason"),
        front_abs_gex_vol_ratio=_as_float(front.get("abs_gex_vol_ratio")),
        gamma_ratio_unavailable_reason=front.get("gamma_ratio_unavailable_reason"),
        largest=largest,
        largest_unavailable_reason=largest_reason,
        next_monthly_termination_dte=termination_dte,
        next_monthly_termination_unavailable_reason=termination_reason,
    )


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

    ``product`` supplies the closes and the monthly option termination rule for
    ``calendar_facts``, read through ``getattr`` so a bare product stays total;
    ``tick_size`` / ``level_grid`` still flow through ``SynthParams``.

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

    # ── ctx: below-floor delta divergence, 5m to 1h (D610) ──────────────────────
    delta_tfs = _section(ctx, "delta").get("timeframes")
    delta_divergent = divergent_timeframes(
        delta_tfs if isinstance(delta_tfs, dict) else {}, _DIVERGENCE_WINDOWS
    )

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

    calendar_facts = _calendar_facts(opt, product, now)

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
        delta_divergent_timeframes=delta_divergent,
        absorption_events=absorption_events,
        sweep_events=sweep_events,
        options_regime=options_regime,
        call_wall=call_wall,
        put_wall=put_wall,
        value_reject_active=False,
        calendar_next=calendar_next,
        calendar_facts=calendar_facts,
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

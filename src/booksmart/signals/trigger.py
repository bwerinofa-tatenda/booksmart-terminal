"""Code-derived signal trigger extraction.

Inspects the context dict built by :class:`~booksmart.ai.context_engine.ContextEngine`
at signal-generation time and returns a short structured string that names the
primary condition(s) that made the signal fire (or came closest to firing).

Priority order
--------------
1. **Recent threshold-crossing events** — detected from the current context
   snapshot (SVI regime flip into a trending state, absorption BROKEN at a
   key level, fresh buy/sell program, large-trade alert, iceberg flag).
2. **Indicator extremity ranking** — when no qualifying event is found, the
   most extreme single-indicator reading is returned as the trigger.

Output format::

    "SVI_REGIME:TRENDING_LONG + ABSORPTION_BROKEN:3310.5"
    "PROGRAM_FRESH:BUY_8min + SVI_PRESSURE:LONG=0.32"
    "LARGE_TRADE:BUY:50 + PULLING_AT_LEVEL:3310.5"

Returns ``None`` when the context is too sparse to derive anything meaningful
(e.g. all indicators are None / empty).
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

logger = logging.getLogger(__name__)

_PROGRAM_FRESH_MINUTES = 10
_SVI_PRESSURE_EXTREME_THRESHOLD = 0.25
_ABSORPTION_RECENT_SECONDS = 300
_LEVEL_REACTION_RECENT_SECONDS = 300

# Terminal level-reaction scenarios that map to a Contract-2 trigger token.
_LEVEL_REACTION_TOKENS = {
    "S1_CONFIRMED": "S1_REVERSAL",
    "S3_CONFIRMED": "S3_TRAP",
    "S2_CONFIRMED": "S2_BREAK",
    "VALUE_REJECT_CONFIRMED": "VALUE_REJECT",
}

# Event tokens that outrank a standing SQUEEZE_SETUP annotation: the level-reaction
# (S1/S2/S3) tokens, ABSORPTION_BROKEN, and a promoted ABSORPTION_HELD. SQUEEZE_SETUP
# is inserted directly after the last of these (index 0 when none is present).
# Realizable contract: ``events`` is append-ordered by check, not globally ranked —
# SVI renders above ABSORPTION_BROKEN/S* by pre-existing order, so when such an event
# co-exists, SQUEEZE_SETUP (placed after it) also renders below SVI. With no
# outranking event present, SQUEEZE_SETUP renders above the SVI/PROGRAM triggers.
_SQUEEZE_OUTRANKED_BY = (
    "S1_REVERSAL",
    "S2_BREAK",
    "S3_TRAP",
    "VALUE_REJECT",
    "ABSORPTION_BROKEN",
    "ABSORPTION_HELD",
)


def extract_trigger(ctx: dict[str, Any], squeeze_watch: str | None = None) -> str | None:
    """Derive a structured trigger string from a context dict.

    Parameters
    ----------
    ctx:
        The context dict produced by ``ContextEngine.build_context()``.
    squeeze_watch:
        The standing SQUEEZE watch direction (``"LONG"``/``"SHORT"``) carried by
        the bias state, or ``None``/``"NONE"`` when no watch is armed. When armed
        it contributes a ``SQUEEZE_SETUP:{LONG|SHORT}`` annotation trigger ranked
        below the level-reaction (S1/S2/S3) and absorption (BROKEN/HELD) tokens and
        above the PROGRAM/SVI triggers when no such event is present (a standing
        setup state — fresh events win; see ``_insert_squeeze_setup`` for the
        realizable ordering vs SVI).

    Returns
    -------
    str | None
        A short structured trigger string, or ``None`` if not determinable.
    """
    if not ctx:
        return None

    events: list[str] = []
    extremes: list[tuple[float, str]] = []

    _check_svi(ctx, events, extremes)
    _check_absorption(ctx, events, extremes)
    _check_level_reaction(ctx, events)
    _check_program(ctx, events, extremes)
    _check_large_trades(ctx, events)
    _check_dynamics(ctx, events, extremes)

    _insert_squeeze_setup(squeeze_watch, events, extremes)

    if events:
        return " + ".join(events[:3])

    if extremes:
        extremes.sort(key=lambda x: -x[0])
        return " + ".join(label for _, label in extremes[:2])

    return None


# ---------------------------------------------------------------------------
# Per-indicator checks
# ---------------------------------------------------------------------------


def _check_svi(
    ctx: dict,
    events: list[str],
    extremes: list[tuple[float, str]],
) -> None:
    svi = ctx.get("svi")
    if not svi:
        return

    regime = svi.get("flow_regime", "")
    if regime in ("TRENDING_LONG", "TRENDING_SHORT"):
        events.append(f"SVI_REGIME:{regime}")
    elif regime == "ABSORBING":
        events.append(f"SVI_REGIME:{regime}")

    pressure = svi.get("signed_pressure_long")
    if pressure is not None:
        mag = abs(float(pressure))
        if mag >= _SVI_PRESSURE_EXTREME_THRESHOLD:
            direction = "LONG" if float(pressure) > 0 else "SHORT"
            extremes.append((mag, f"SVI_PRESSURE:{direction}={pressure:.2f}"))


def _check_absorption(
    ctx: dict,
    events: list[str],
    extremes: list[tuple[float, str]],
) -> None:
    raw = ctx.get("absorption_at_levels")
    if not raw:
        return
    rows = raw if isinstance(raw, list) else [raw]

    now = datetime.now(timezone.utc)

    for event in rows:
        if not isinstance(event, dict):
            continue

        # The BOOK verdict (level_outcome) drives the trigger — it is the
        # baseline HELD/BROKEN state of the level since the burst, not the
        # event's own outcome (always HELD by construction). Decision D3.
        outcome = str(event.get("level_outcome", "")).upper()
        # Label price prefers the key-level zone, falling back to the raw
        # absorption price (matches bias_tracker semantics).
        price = event.get("level_price_zone")
        if price is None:
            price = event.get("price_level")

        if outcome == "BROKEN":
            age_seconds = _absorption_age_seconds(event.get("timestamp"), now)
            if age_seconds is not None and age_seconds <= _ABSORPTION_RECENT_SECONDS:
                label = f"ABSORPTION_BROKEN:{price}" if price is not None else "ABSORPTION_BROKEN"
                events.append(label)
        elif outcome == "HELD":
            persistence = event.get("level_persistence_pct")
            if persistence is not None:
                try:
                    score = float(persistence)
                except (TypeError, ValueError):
                    continue
                extremes.append((score, f"ABSORPTION_HELD:{price or 'level'}"))


def _absorption_age_seconds(ts_raw: Any, now: datetime) -> float | None:
    """Age in seconds of an ISO ``timestamp`` (None when missing/unparseable)."""
    if ts_raw is None:
        return None
    try:
        if isinstance(ts_raw, str):
            ts = datetime.fromisoformat(ts_raw)
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
        else:
            ts = ts_raw
        return (now - ts).total_seconds()
    except (ValueError, TypeError):
        return None


def _check_level_reaction(ctx: dict, events: list[str]) -> None:
    """Emit a scenario trigger token from a fresh level-reaction confirmation.

    Reads ``level_reaction.last_confirmation`` (the terminal S* transition the
    monitor recorded) and, when its scenario maps to a Contract-2 token and the
    confirmation is recent (<= 300s), appends ``TYPE@PRICE`` (e.g.
    ``S1_REVERSAL@3310.5``). Absent / stale / unmapped confirmations add nothing.
    """
    reaction = ctx.get("level_reaction")
    if not isinstance(reaction, dict):
        return
    confirmation = reaction.get("last_confirmation")
    if not isinstance(confirmation, dict):
        return

    token_type = _LEVEL_REACTION_TOKENS.get(str(confirmation.get("scenario", "")))
    if token_type is None:
        return

    now = datetime.now(timezone.utc)
    age_seconds = _absorption_age_seconds(confirmation.get("timestamp"), now)
    if age_seconds is None or age_seconds > _LEVEL_REACTION_RECENT_SECONDS:
        return

    price = confirmation.get("price")
    events.append(f"{token_type}@{price}" if price is not None else token_type)


def _check_program(
    ctx: dict,
    events: list[str],
    extremes: list[tuple[float, str]],
) -> None:
    program = ctx.get("program")
    if not program:
        return

    regime = program.get("regime", "")
    if regime == "BUY_PROGRAM":
        direction = "BUY"
    elif regime == "SELL_PROGRAM":
        direction = "SELL"
    else:
        direction = ""

    age_minutes_raw = None
    duration_s = program.get("duration_seconds")
    if duration_s is not None:
        try:
            age_minutes_raw = float(duration_s) / 60.0
        except (TypeError, ValueError):
            pass

    if direction and age_minutes_raw is not None:
        try:
            age_minutes = float(age_minutes_raw)
        except (TypeError, ValueError):
            age_minutes = None

        if age_minutes is not None:
            if age_minutes <= _PROGRAM_FRESH_MINUTES:
                events.append(f"PROGRAM_FRESH:{direction.upper()}_{int(age_minutes)}min")
            else:
                extremes.append(
                    (max(0.0, 1.0 - age_minutes / 60.0),
                     f"PROGRAM_ACTIVE:{direction.upper()}_{int(age_minutes)}min")
                )
    elif direction:
        extremes.append((0.3, f"PROGRAM:{direction.upper()}"))


def _check_large_trades(ctx: dict, events: list[str]) -> None:
    lt = ctx.get("large_trades")
    if not lt:
        return

    recent = lt.get("recent_alerts") or []
    if recent:
        # recent_alerts is append-ordered oldest->newest; the newest is the tail.
        latest = recent[-1] if isinstance(recent, list) else None
        if isinstance(latest, dict):
            side = latest.get("side", "")
            size = latest.get("trade_volume") or latest.get("size")
            label = f"LARGE_TRADE:{side.upper()}:{size}" if size else f"LARGE_TRADE:{side.upper()}"
            events.append(label)



def _check_dynamics(
    ctx: dict,
    events: list[str],
    extremes: list[tuple[float, str]],
) -> None:
    dynamics = ctx.get("heatmap_dynamics")
    if not isinstance(dynamics, dict):
        return

    stacking = dynamics.get("active_stacking") or []
    pulling = dynamics.get("active_pulling") or []

    for event in stacking:
        if isinstance(event, dict) and event.get("at_key_level"):
            price = event.get("price")
            events.append(f"STACKING_AT_LEVEL:{price or 'level'}")
            break

    for event in pulling:
        if isinstance(event, dict) and event.get("at_key_level"):
            price = event.get("price")
            events.append(f"PULLING_AT_LEVEL:{price or 'level'}")
            break


def _insert_squeeze_setup(
    squeeze_watch: str | None,
    events: list[str],
    extremes: list[tuple[float, str]],
) -> None:
    """Insert a ``SQUEEZE_SETUP:{LONG|SHORT}`` token at its ranked position.

    A standing SQUEEZE watch is a setup state, not a fresh event, so fresh
    events win: the token is inserted directly after the last outranking
    token in ``events`` (index 0 when none is present). Absent / ``"NONE"`` /
    unknown direction adds nothing.

    ABSORPTION_HELD lives in the ``extremes`` pool, which only renders when
    ``events`` is empty — an armed watch must not be the reason a HELD level
    goes unrecorded (HELD outranks SQUEEZE_SETUP; it is archetype D's trap
    evidence). When ``events`` is empty and a HELD extreme exists, the
    top-scored HELD is promoted into ``events`` ahead of the squeeze token.
    With other fresh events present, HELD stays pool-suppressed exactly as
    it was before the squeeze feature existed.
    """
    direction = str(squeeze_watch or "").upper()
    if direction not in ("LONG", "SHORT"):
        return

    if not events:
        held = [e for e in extremes if e[1].startswith("ABSORPTION_HELD")]
        if held:
            held.sort(key=lambda x: -x[0])
            events.append(held[0][1])

    insert_at = 0
    for idx, token in enumerate(events):
        if any(token.startswith(prefix) for prefix in _SQUEEZE_OUTRANKED_BY):
            insert_at = idx + 1

    events.insert(insert_at, f"SQUEEZE_SETUP:{direction}")

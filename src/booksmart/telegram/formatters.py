from __future__ import annotations

import logging
import re
from datetime import datetime, timezone
from typing import Any

from ..core.timezone import format_local
from ..core.types import (
    AbsorptionEvent,
    FlowAbsorptionEvent,
    HedgingPressureUpdate,
    LevelReactionEvent,
    LiquidityMarkerEvent,
    SignalUpdated,
    SVIAlert,
    SVIUpdate,
    SweepEvent,
    TradeEvent,
)
from ..indicators.delta.price_regime import PRICE_REGIME_THRESHOLDS
from ..indicators.large_trades.types import LargeTradeAlert, LargeTradeFollowThroughAlert
from ..indicators.liquidity.cob import CobSnapshot
from .rendering import (
    TelegramMessage,
    bold,
    escape_html,
    field,
    italic,
    link,
    message,
    preformatted,
    render_table,
)

logger = logging.getLogger(__name__)

_DELTA_TIMEFRAME_ORDER = ("5m", "10m", "15m", "30m", "1h", "4h", "8h")



def _resolve_instrument_label(payload: dict[str, Any], field_name: str = "instrument") -> str:
    """Return the instrument label from a signal/state payload.

    Falls back to the active-instrument singleton's current symbol when the
    field is missing or empty. Replaces the legacy hardcoded ``"GC"`` default
    so the label always reflects the live contract (e.g. ``"GCM6"``).
    """
    value = payload.get(field_name)
    if value:
        # Strip exchange suffix if present (e.g. "GCM6:COMEX" → "GCM6") so
        # display strings remain compact.
        return str(value).split(":", 1)[0]

    # Field missing — consult the provider singleton. Imported lazily to
    # keep this formatter module free of heavy startup imports.
    try:
        from ..core.active_instrument import get_active_instrument_provider

        return get_active_instrument_provider().get_symbol()
    except Exception:
        logger.warning(
            "formatters.instrument_label_unresolved: payload missing %s "
            "and provider lookup failed",
            field_name,
        )
        return "UNKNOWN"


def _coerce_datetime(value: datetime | str | None) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None



def _format_time(value: datetime | str | None) -> str:
    dt = _coerce_datetime(value)
    if dt is None:
        return "N/A"
    return format_local(dt, "%H:%M")


def _parse_calendar_event_datetime(event: dict[str, Any]) -> datetime | None:
    date_str = str(event.get("event_date") or "").strip()
    time_str = str(event.get("event_time") or "").strip()
    if not date_str:
        return None

    if time_str:
        try:
            return datetime.fromisoformat(f"{date_str}T{time_str}").replace(tzinfo=timezone.utc)
        except ValueError:
            pass

    try:
        return datetime.fromisoformat(date_str).replace(tzinfo=timezone.utc)
    except ValueError:
        return None



def _price_decimals(tick_size: float | None = None) -> int:
    if tick_size is None or tick_size <= 0:
        return 2
    text = f"{tick_size:.8f}".rstrip("0")
    if "." not in text:
        return 0
    return len(text.split(".", 1)[1])



def _format_price(value: float | None, tick_size: float | None = None) -> str:
    if value is None:
        return "N/A"
    decimals = _price_decimals(tick_size)
    return f"${value:,.{decimals}f}"



def _format_signed_int(value: int | float) -> str:
    number = int(round(value))
    return f"{number:+,}"


def _format_signed_decimal(value: object, decimals: int) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        number = 0.0
    return f"{number:+.{decimals}f}"


def _format_seconds(seconds: float) -> str:
    """Render a duration in seconds as a compact human-readable string.

    Examples: ``"45s"``, ``"2.5m"``, ``"1.3h"``. Negative or zero values
    return ``"0s"`` so downstream consumers always see a stable shape.
    """
    if seconds is None or seconds <= 0:
        return "0s"
    if seconds < 60:
        return f"{seconds:.0f}s" if seconds >= 10 else f"{seconds:.1f}s"
    if seconds < 3600:
        return f"{seconds / 60.0:.1f}m"
    return f"{seconds / 3600.0:.1f}h"



def _enum_value(value: Any) -> str:
    return getattr(value, "value", value) if value is not None else "N/A"



def _clean_label(value: Any) -> str:
    return str(_enum_value(value)).replace("_", " ")


def _html_message(lines: list[str]) -> TelegramMessage:
    return message("\n".join(line for line in lines if line is not None))



def _format_cob_age(age_seconds: float) -> str:
    if age_seconds < 60:
        return "now"
    if age_seconds < 3600:
        return f"{int(age_seconds // 60)}m"
    return f"{int(age_seconds // 3600)}h"


def format_liquidity_cob(snapshot: CobSnapshot, tick_size: float) -> TelegramMessage:
    title = bold("LIQUIDITY COB")

    if not snapshot.rows and not snapshot.blocks:
        return _html_message([title, field("Status", "Order book empty")])

    mid_field = field("Mid", _format_price(snapshot.mid, tick_size))
    lines = [title, mid_field, ""]

    if snapshot.rows:
        ladder_rows = [
            [
                _format_price(row.bin_price, tick_size),
                str(row.bid) if row.bid > 0 else "-",
                str(row.ask) if row.ask > 0 else "-",
                _format_cob_age(row.newest_age_s),
            ]
            for row in snapshot.rows
        ]
        lines.append(
            preformatted(
                render_table(
                    ["Price", "Bid", "Ask", "Age"],
                    ladder_rows,
                    alignments=["right", "right", "right", "right"],
                )
            )
        )
        lines.append("")

    lines.append(bold(f"LARGE RESTING BLOCKS (>={snapshot.block_min_size})"))
    if not snapshot.blocks:
        lines.append(
            escape_html(
                f"None >= {snapshot.block_min_size} within $"
                + str(int(snapshot.block_window_dollars))
            )
        )
    else:
        has_far_unverified = any(block.far_unverified for block in snapshot.blocks)
        block_rows = [
            [
                _format_price(block.price, tick_size),
                block.side,
                str(block.size),
                _format_cob_age(block.age_s)
                + ("?" if block.far_unverified else ""),
            ]
            for block in snapshot.blocks
        ]
        lines.append(
            preformatted(
                render_table(
                    ["Price", "Side", "Size", "Age"],
                    block_rows,
                    alignments=["right", "left", "right", "right"],
                )
            )
        )
        if has_far_unverified:
            lines.append(escape_html("? = beyond $50 unverified"))

    return _html_message(lines)


_KEY_LEVEL_SRC_CODES = {
    "poc": "POC",
    "vah": "VAH",
    "val": "VAL",
    "hvn": "HVN",
    "prior_poc": "pPOC",
    "prior_vah": "pVAH",
    "prior_val": "pVAL",
    "prior_high": "pHI",
    "prior_low": "pLO",
    "session_high": "sHI",
    "session_low": "sLO",
    "naked_poc": "nPOC",
}

# Historical hi/lo families carry a dated detail after the first ``:`` — the
# family prefix is decoded here, the detail rendered verbatim as ``code(detail)``.
_HILO_FAM_CODES = {
    "sghi": "sgHI",
    "sglo": "sgLO",
    "dhi": "dHI",
    "dlo": "dLO",
    "whi": "wHI",
    "wlo": "wLO",
    "mhi": "mHI",
    "mlo": "mLO",
}

# Selection priority within a side: confluence first, then resting, then
# structure-only (tie-broken by score desc).
_KEY_LEVEL_TYPE_RANK = {"confluence": 0, "resting": 1, "structure": 2}


def _key_level_src_code(src: str) -> str | None:
    """Map a single source tag to its display code, or ``None`` if unknown.

    Historical hi/lo tags are ``fam:detail``; the family is decoded and the
    dated detail kept verbatim (``dHI(0610)``). Flat tags use the static table.
    """
    if ":" in src:
        fam, detail = src.split(":", 1)
        code = _HILO_FAM_CODES.get(fam)
        return f"{code}({detail})" if code else None
    return _KEY_LEVEL_SRC_CODES.get(src)


def _key_level_src_label(level: dict[str, Any]) -> str:
    codes = [
        code
        for src in (level.get("sources") or [])
        if (code := _key_level_src_code(src)) is not None
    ]
    if level.get("block_flag"):
        codes.append("BLK")
    return "+".join(codes) if codes else "-"


def _key_level_sort_key(level: dict[str, Any]) -> tuple[int, float]:
    rank = _KEY_LEVEL_TYPE_RANK.get(level.get("level_type", "resting"), 1)
    try:
        score = float(level.get("score", 0.0) or 0.0)
    except (TypeError, ValueError):
        score = 0.0
    return (rank, -score)


def _key_level_hilo_label(level: dict[str, Any]) -> str | None:
    """Compact ``fam(detail)`` label for a level's hi/lo source tags, or ``None``."""
    parts: list[str] = []
    for src in level.get("sources") or []:
        if ":" not in src:
            continue
        fam, detail = src.split(":", 1)
        code = _HILO_FAM_CODES.get(fam)
        if code is not None:
            parts.append(f"{code}({detail})")
    return "+".join(parts) if parts else None


def _key_level_hilo_lines(
    key_levels: list[dict[str, Any]], tick_size: float
) -> list[str]:
    """Optional compact HI/LO block — one line per level carrying a hi/lo tag.

    Empty list when no level references a historical hi/lo, so the block is
    omitted entirely (byte-identical to the prior layout).
    """
    rows: list[list[str]] = []
    for level in sorted(
        key_levels, key=lambda lv: float(lv.get("price_zone", 0.0) or 0.0), reverse=True
    ):
        label = _key_level_hilo_label(level)
        if label is None:
            continue
        price = _format_price(float(level.get("price_zone", 0.0) or 0.0), tick_size)
        side = "R" if level.get("above_price") else "S"
        rows.append([price, side, label])
    if not rows:
        return []
    return [
        bold("HISTORICAL HI/LO"),
        preformatted(
            render_table(
                ["Price", "Side", "Ref"],
                rows,
                alignments=["right", "left", "left"],
            )
        ),
    ]


def _key_level_side_table(levels: list[dict[str, Any]], tick_size: float) -> str:
    rows: list[list[str]] = []
    for level in sorted(levels, key=lambda lv: float(lv.get("price_zone", 0.0) or 0.0), reverse=True):
        price = _format_price(float(level.get("price_zone", 0.0) or 0.0), tick_size)
        rest_raw = int(level.get("resting_volume", 0) or 0)
        rest = f"{rest_raw:,}" if rest_raw > 0 else "-"
        newest = level.get("newest_age_s")
        age = _format_cob_age(newest) if newest is not None else "-"
        rows.append([price, _key_level_src_label(level), rest, age])
    return preformatted(
        render_table(
            ["Price", "Src", "Rest", "Age"],
            rows,
            alignments=["right", "left", "right", "right"],
        )
    )


def format_key_levels_snapshot(
    key_levels: list[dict[str, Any]],
    tick_size: float,
    max_levels: int = 5,
    mid_price: float | None = None,
    volume_profile: dict[str, Any] | None = None,
) -> TelegramMessage:
    if tick_size <= 0:
        return _html_message([bold("KEY LEVELS SNAPSHOT"), field("Status", "Invalid tick size")])

    if not key_levels:
        return _html_message([bold("KEY LEVELS SNAPSHOT"), field("Status", "No key levels available")])

    limit = max(1, int(max_levels))
    resistances = sorted(
        (lv for lv in key_levels if lv.get("above_price")), key=_key_level_sort_key
    )[:limit]
    supports = sorted(
        (lv for lv in key_levels if not lv.get("above_price")), key=_key_level_sort_key
    )[:limit]

    lines: list[str] = [bold("KEY LEVELS SNAPSHOT")]
    if mid_price is not None:
        lines.append(field("Mid", _format_price(float(mid_price), tick_size)))
    lines.append(bold("RESISTANCE"))
    if resistances:
        lines.append(_key_level_side_table(resistances, tick_size))
    else:
        lines.append(escape_html("None"))
    lines.append(bold("SUPPORT"))
    if supports:
        lines.append(_key_level_side_table(supports, tick_size))
    else:
        lines.append(escape_html("None"))
    lines.extend(_key_level_hilo_lines(key_levels, tick_size))
    lines.extend(_volume_profile_footer_lines(volume_profile, tick_size))

    return _html_message(lines)


def _volume_profile_footer_lines(
    volume_profile: dict[str, Any] | None,
    tick_size: float,
) -> list[str]:
    if not volume_profile:
        return []

    decimals = _price_decimals(tick_size)
    lines: list[str] = []
    lvns = volume_profile.get("low_volume_nodes") or []
    thin_values = [
        f"{float(node.get('price', 0.0) or 0.0):,.{decimals}f}"
        for node in lvns
        if node.get("price") is not None
    ]
    if thin_values:
        thin = " | ".join(thin_values)
        lines.append(escape_html(f"Thin zones: {thin}"))

    naked_pocs = volume_profile.get("naked_prior_pocs") or []
    if naked_pocs:
        untested = " | ".join(
            _format_untested_poc(poc, decimals)
            for poc in naked_pocs
            if poc.get("price") is not None
        )
        if untested:
            lines.append(escape_html(f"Untested POCs: {untested}"))
    return lines


def _format_untested_poc(poc: dict[str, Any], decimals: int) -> str:
    price = f"{float(poc.get('price', 0.0) or 0.0):,.{decimals}f}"
    age_days = poc.get("age_days")
    if age_days is None:
        return price
    return f"{price} ({age_days}d)"


def format_svi_alert(event: SVIAlert) -> TelegramMessage:
    lines = [
        bold(f"SVI ALERT - {event.instrument}"),
        field("Regime", event.flow_regime),
        field("Previous", event.previous_regime),
        field("Signed pressure", f"{event.signed_pressure_short:+.3f}"),
        field("Persistence lag1", f"{event.persistence_lag1:+.3f}"),
    ]
    lines.extend(
        [
            field("Time", f"{_format_time(event.timestamp)} CAT"),
            bold("Message"),
            preformatted(event.message),
        ]
    )
    return _html_message(lines)


def format_svi_snapshot(event: SVIUpdate) -> TelegramMessage:
    window_s = float(getattr(event, "window_seconds", 0.0) or 0.0)
    rows = [
        ["Regime", event.flow_regime],
        ["Buckets", f"{event.buckets_completed}"],
        ["Bucket volume", f"{event.bucket_volume:,}"],
        ["Signed imbalance", f"{event.signed_imbalance:+.3f}"],
        # Fast/slow, not short/long: the two are the same statistic over a
        # shorter and a longer bucket lookback, and this snapshot prints
        # "Regime: DRIFT_SHORT" four rows above them.
        ["Pressure fast", f"{event.signed_pressure_short:+.3f}"],
        ["Pressure slow", f"{event.signed_pressure_long:+.3f}"],
        ["Cum signed volume", _format_signed_int(event.cum_signed_volume)],
        ["Persistence lag1", f"{event.persistence_lag1:+.3f}"],
        ["Run length", f"{event.run_length}"],
        ["Sign flip rate", f"{event.sign_flip_rate:.0%}"],
        ["Lead corr", f"{event.lead_corr_k:+.3f}"],
        ["Divergence", str(event.pressure_price_divergence)],
        ["Duration", f"{event.bucket_duration_seconds:.1f}s"],
    ]
    if event.signed_pressure_ema is not None:
        rows.insert(6, ["Pressure EMA", f"{event.signed_pressure_ema:+.3f}"])
    if window_s > 0:
        rows.append(["Window", _format_seconds(window_s)])
    return _html_message(
        [
            bold(f"SVI SNAPSHOT - {event.instrument}"),
            field("Time", f"{_format_time(event.timestamp)} CAT"),
            preformatted(
                render_table(
                    ["Metric", "Value"],
                    rows,
                    alignments=["left", "right"],
                )
            ),
        ]
    )


def _format_targets(targets: Any) -> list[list[str]]:
    if not isinstance(targets, list) or not targets:
        return []
    values: list[list[str]] = []
    for index, target in enumerate(targets, start=1):
        achieved: Any = None
        if isinstance(target, dict):
            price = target.get("price")
            label = target.get("label") or f"T{index}"
            achieved = target.get("achieved_r")
        else:
            price = target
            label = f"T{index}"
        if price is None:
            continue
        level = str(label)
        if isinstance(achieved, (int, float)):
            # A floor-lifted T1 sits far off the 1R its label implies, and the
            # price alone does not say so (D548).
            level = f"{level} ({achieved:g}R)"
        values.append([level, _format_price(float(price))])
    return values



# One named site, so DE-14 retires this with a deletion rather than a sweep.
EPISODE_NEWLY_LIVE_RIDER = (
    "NEWLY LIVE - a bias reading, not a trade instruction. No entry, stop or "
    "target is computed for it, and it has no live track record yet."
)


def format_signal(signal: dict[str, Any]) -> TelegramMessage:
    signal_type = signal.get("signal_type", "UNKNOWN")
    instrument = _resolve_instrument_label(signal)
    confidence = signal.get("confidence", "LOW")
    is_low = str(confidence).upper() == "LOW"
    is_episode = bool(signal.get("episode_emission"))

    # Old persisted payloads may lack the counter id — keep the legacy header.
    # LOW is the exploratory tier: a distinct header prefix + an explicit
    # half-size note so operators never read it as a primary signal.
    signal_id = signal.get("id")
    # A reversal-against-position emission (P5) gets an unmistakable prefix so the
    # operator reads it as opposing a live trade (decision support), taking
    # precedence over the LOW/primary tier prefix.
    if signal.get("reversal_against_position"):
        prefix = f"REVERSAL {signal_type} SIGNAL"
    elif is_episode:
        # DE-14: a thread list previews the header alone, so the pattern name
        # goes in it. EPISODE leads so this cannot read as a graded signal.
        pattern = str(signal.get("episode_type") or "").replace("_", " ").strip()
        if signal.get("confirming_side") not in (None, signal_type):
            # A confirmation from the other side is a faded break (D565).
            pattern = f"{pattern} FADE".strip()
        prefix = f"EPISODE {pattern}" if pattern else "EPISODE"
    else:
        prefix = "LOW SIGNAL" if is_low else "SIGNAL"
    # Direction glyph, not a topic badge: the point is telling long from short at
    # a glance in a list of signals. Anything that is not LONG/SHORT gets the
    # neutral marker rather than defaulting to one of the two directions — an
    # UNKNOWN signal_type reaching here (old persisted payloads do) must not read
    # as a long.
    direction = {"LONG": "🟢", "SHORT": "🔴"}.get(str(signal_type).upper(), "⚪")
    if signal_id:
        header = f"{direction} " + bold(f"{prefix} {signal_id} - {signal_type} {instrument}")
    else:
        header = f"{direction} " + bold(f"{prefix} - {signal_type} {instrument}")

    # An emission's `confidence` is LOW so the row stores at the weakest tier,
    # which is a storage decision rather than a reading of this signal. The
    # label is `Gate score` and not `Conviction` for the reason in D494.
    lines = [
        header,
        field("Gate score", f"{float(signal.get('conviction') or 0.0):.2f}")
        if is_episode
        else field("Confidence", confidence),
        field("Time", f"{_format_time(signal.get('timestamp'))} CAT"),
    ]
    if is_episode:
        level_price = signal.get("level_price")
        if level_price is not None:
            lines.append(field("Level", _format_price(float(level_price))))
        lines.append(bold(EPISODE_NEWLY_LIVE_RIDER))
    elif is_low:
        lines.append(
            bold(
                "EXPLORATORY - half size; stop at the trigger's invalidation; "
                "no averaging in"
            )
        )

    rows: list[list[str]] = []
    entry_price = signal.get("entry_price")
    stop_loss = signal.get("stop_loss")
    if entry_price is not None:
        rows.append(["Entry", _format_price(float(entry_price))])
    if stop_loss is not None:
        rows.append(["Stop", _format_price(float(stop_loss))])
    rows.extend(_format_targets(signal.get("targets")))
    if rows:
        lines.append(preformatted(render_table(["Level", "Price"], rows, alignments=["left", "right"])))

    reasoning = signal.get("bias_reasoning") or signal.get("raw_response") or "No details"
    lines.append(bold("Reasoning"))
    lines.append(preformatted(str(reasoning).strip()))

    status = signal.get("status")
    if status and status != "ACTIVE":
        lines.append(field("Status", status))

    return _html_message(lines)



def format_signal_update(event: SignalUpdated) -> TelegramMessage:
    # Events persisted before instrument/signal_type were carried keep the id-only header.
    if event.signal_type and event.instrument:
        header = "🔄 " + bold(f"SIGNAL UPDATE - {event.signal_id} {event.signal_type} {event.instrument}")
    else:
        header = "🔄 " + bold(f"SIGNAL UPDATE - {event.signal_id}")
    lines = [
        header,
        field("Update", _clean_label(event.update_type)),
    ]
    if event.target_index is not None:
        lines.append(field("Target", f"T{event.target_index + 1}"))
    lines.append(field("Time", f"{_format_time(event.timestamp)} CAT"))
    return _html_message(lines)


def _format_level_reaction_evidence(evidence: Any) -> list[str]:
    """Render up to three evidence items as compact ``key: value`` field lines."""
    if not isinstance(evidence, dict) or not evidence:
        return []
    lines: list[str] = []
    for key, value in list(evidence.items())[:3]:
        label = str(key).replace("_", " ")
        if isinstance(value, float):
            rendered = f"{value:.2f}"
        elif isinstance(value, bool):
            rendered = "yes" if value else "no"
        else:
            rendered = str(value)
        lines.append(field(label, rendered))
    return lines


def format_level_reaction(event: LevelReactionEvent) -> TelegramMessage:
    """Render a level-reaction state transition for the key-levels thread."""
    lines = [
        bold("LEVEL REACTION"),
        field("Price", _format_price(event.price)),
        field("Role", _clean_label(event.role)),
        field("Tier", str(event.tier)),
        field("State", f"{_clean_label(event.previous_state)} -> {_clean_label(event.state)}"),
    ]
    if event.scenario:
        lines.append(field("Scenario", _clean_label(event.scenario)))
    lines.append(field("Confidence", f"{float(event.confidence):.2f}"))
    lines.extend(_format_level_reaction_evidence(event.evidence))
    lines.append(field("Time", f"{_format_time(event.timestamp)} CAT"))
    return _html_message(lines)



def _normalize_delta_returns_mode(mode: object) -> str:
    value = getattr(mode, "value", mode)
    normalized = str(value or "both").lower()
    if normalized in {"points", "pct", "both"}:
        return normalized
    return "both"


def _format_delta_returns(frame: dict[str, Any], mode: object) -> str:
    normalized_mode = _normalize_delta_returns_mode(mode)
    # Returns unavailable (no bar coverage) is propagated as an explicit None by
    # the tracker; render "n/a pts" rather than a misleading +0.00, in every mode.
    # A frame missing the key entirely (partial/empty fixture) keeps the 0.0
    # default below — the tracker always emits the key, so only real "unavailable"
    # values reach the None branch.
    if "returns_points" in frame and frame["returns_points"] is None:
        return "n/a pts"
    returns_points = _format_signed_decimal(frame.get("returns_points", 0.0), 2)
    returns_pct = _format_signed_decimal(frame.get("returns_pct", 0.0), 2)
    if normalized_mode == "points":
        return f"{returns_points} pts"
    if normalized_mode == "pct":
        return f"{returns_pct}%"
    return f"{returns_points} pts / {returns_pct}%"


def format_delta_snapshot(state: dict[str, Any], *, returns_mode: object = "both") -> TelegramMessage:
    instrument = _resolve_instrument_label(state)
    timeframes = state.get("timeframes", {})
    rows: list[list[str]] = []
    for name in _DELTA_TIMEFRAME_ORDER:
        frame = timeframes.get(name, {})
        delta = int(frame.get("delta", 0) or 0)
        rows.append(
            [
                name,
                _format_signed_int(delta),
                _format_delta_returns(frame, returns_mode),
            ]
        )
    header_lines = [bold(f"DELTA SNAPSHOT - {instrument}")]
    header_lines.append(
        field("Session CVD", _format_signed_int(state.get("session_cvd", 0) or 0))
    )
    header_lines.append(
        preformatted(
            render_table(
                ["Timeframe", "Delta", "Returns"],
                rows,
                alignments=["left", "right", "right"],
            )
        )
    )
    return _html_message(header_lines)





def format_liquidity_marker_event(event: LiquidityMarkerEvent) -> TelegramMessage:
    size_bucket = str(getattr(event, "size_bucket", "") or "").upper()
    at_key_text = "no"
    if event.at_key_level:
        if event.bucket_start is not None and event.bucket_end is not None:
            at_key_text = f"yes ({_format_price(event.bucket_start)}-{_format_price(event.bucket_end)})"
        else:
            at_key_text = "yes"

    lines = [
        bold(f"LIQUIDITY MARKER - {event.instrument}"),
        field("Time", f"{_format_time(event.timestamp)} CAT"),
        field("Price", _format_price(event.price_level)),
        field("Impact", _format_signed_int(event.volume_delta)),
        field("Orders", f"{event.order_count}"),
    ]
    window_seconds = getattr(event, "window_seconds", None)
    if window_seconds is not None:
        lines.append(field("Window", f"{float(window_seconds):.0f}s"))
    lines.extend(
        [
            field("Before", f"{event.volume_before:,}"),
            field("After", f"{event.volume_after:,}"),
            field("At key level", at_key_text),
        ]
    )
    if size_bucket:
        lines.append(field("Magnitude", size_bucket))
    lines.append(field("Dominant", event.dominant))
    if event.implication:
        lines.append(field("Implication", event.implication))
    # F16's reading, printed because "Implication: NEUTRAL" on its own tells a
    # reader nothing. Two states publish NEUTRAL and they are opposite kinds of
    # event: a far stack naming a target, a far pull carrying nothing. Absent on
    # an event written by the four-way sign flip, which prints as it did before.
    if getattr(event, "marker_state", ""):
        lines.append(field("Reading", event.marker_state))
    return _html_message(lines)


def _scale_gex(value: float) -> str:
    """Render a GEX dollar value sign-prefixed and K/M-scaled (e.g. ``+41.2M``)."""
    magnitude = abs(value)
    if magnitude >= 1_000_000:
        return f"{value / 1_000_000:+.1f}M"
    if magnitude >= 1_000:
        return f"{value / 1_000:+.1f}K"
    return f"{value:+.0f}"


def _format_data_age(timestamp: datetime | str | None) -> str:
    """Human age of the source snapshot (now - timestamp), naive coerced to UTC."""
    dt = _coerce_datetime(timestamp)
    if dt is None:
        return "n/a"
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    age_s = max(0.0, (datetime.now(timezone.utc) - dt).total_seconds())
    if age_s < 60:
        return f"{int(age_s)}s"
    if age_s < 3600:
        return f"{int(age_s // 60)}m"
    return f"{age_s / 3600:.1f}h"


def _render_gex_ladder(ladder: dict[str, Any]) -> str | None:
    """Render the OI/mixed GEX ladder as a plain-ASCII preformatted block.

    Above-spot strikes (descending) then a ``-- spot N --`` divider then
    below-spot strikes. Returns None when both sides are empty.
    """
    above = ladder.get("above") or []
    below = ladder.get("below") or []
    if not above and not below:
        return None
    basis = "OI" if ladder.get("basis") == "oi" else "MIXED"
    spot = ladder.get("spot")
    rows = [f"GEX LADDER ({basis})"]
    for entry in above:
        rows.append(f"{entry['strike']:.0f}  {_scale_gex(entry['net_gex'])}")
    rows.append(f"-- spot {spot:.2f} --" if spot is not None else "-- spot --")
    for entry in below:
        rows.append(f"{entry['strike']:.0f}  {_scale_gex(entry['net_gex'])}")
    return "\n".join(rows)


def format_hedging_pressure(
    event: HedgingPressureUpdate,
    title: str = "HEDGING PRESSURE",
    ladder: dict[str, Any] | None = None,
    gex_basis: str | None = None,
    dealer_flow: dict[str, Any] | None = None,
) -> TelegramMessage:
    pc_str = f"{event.pc_trend_score:+.2f}" if event.pc_trend_score is not None else "n/a"
    lines = [
        bold(f"{title} - {event.symbol}"),
        field("Direction", _clean_label(event.direction)),
        field("Score", f"{event.score:+.2f}"),
        field("Regime", _clean_label(event.regime)),
        field("Intensity", f"{event.regime_intensity:.2f}"),
        field(
            "Components",
            f"gex {event.gex_regime_score:+.2f} | wall {event.wall_gravity:+.2f} | "
            f"zg {event.zero_gamma_score:+.2f} | pc {pc_str}",
        ),
    ]
    # WP7c dealer-flow digest line (CBOE analytics path only): rendered ONLY when
    # the payload carries the additive greek-exposure fields, so GC hedging
    # messages are byte-identical. Style mirrors the Components line; net vanna /
    # charm reuse the K/M GEX scaler, zero_delta the standard price format.
    if dealer_flow is not None and "net_vanna" in dealer_flow:
        zero_delta = dealer_flow.get("zero_delta")
        zd_str = _format_price(zero_delta) if zero_delta is not None else "n/a"
        lines.append(
            field(
                "Dealer flows",
                f"zΔ {zd_str} | vanna {_scale_gex(dealer_flow.get('net_vanna', 0.0))} | "
                f"charm {_scale_gex(dealer_flow.get('net_charm', 0.0))}",
            )
        )
    if event.call_wall_strike > 0 or event.put_wall_strike > 0:
        lines.append(field("Call wall", _format_price(event.call_wall_strike)))
        lines.append(field("Put wall", _format_price(event.put_wall_strike)))
    if event.narrative:
        lines.append(bold("Narrative"))
        lines.append(preformatted(event.narrative.strip()))
    if ladder:
        ladder_block = _render_gex_ladder(ladder)
        if ladder_block:
            lines.append(preformatted(ladder_block))
    if gex_basis == "volume_fallback":
        lines.append(field("GEX basis", "volume fallback (low OI)"))
    lines.append(field("Data age", _format_data_age(event.timestamp)))
    lines.append(field("Time", f"{_format_time(event.timestamp)} CAT"))
    return _html_message(lines)


def format_hedging_pressure_0dte(
    bucket: dict[str, Any], symbol: str, timestamp: datetime | str | None
) -> TelegramMessage:
    """Render the 0DTE hedging-pressure bucket for its dedicated thread.

    The bucket is the ``buckets["0dte"]`` entry from the options engine
    (``{"snapshot", "hedging", "quote_count"}``); ``symbol``/``timestamp`` come
    from the latest hedging event. Reuses ``format_hedging_pressure`` via the
    ``title`` label so the body stays single-sourced.
    """
    hedging = bucket.get("hedging", {})
    event = HedgingPressureUpdate(
        symbol=symbol,
        timestamp=_coerce_datetime(timestamp) or datetime.now(timezone.utc),
        score=hedging.get("score", 0.0),
        direction=hedging.get("direction", ""),
        regime=hedging.get("regime", ""),
        regime_intensity=hedging.get("regime_intensity", 0.0),
        call_wall_strike=hedging.get("call_wall_strike", 0.0),
        put_wall_strike=hedging.get("put_wall_strike", 0.0),
        narrative=hedging.get("narrative", ""),
        gex_regime_score=hedging.get("gex_regime_score", 0.0),
        wall_gravity=hedging.get("wall_gravity", 0.0),
        zero_gamma_score=hedging.get("zero_gamma_score", 0.0),
        pc_trend_score=hedging.get("pc_trend_score", 0.0),
    )
    snapshot = bucket.get("snapshot", {})
    ladder = snapshot.get("gex_ladder")
    gex_basis = snapshot.get("gex_basis")
    # WP7c: the 0dte bucket snapshot carries dealer-flow on the CBOE path (absent
    # on GC), so the digest line is rendered only for ES/NQ.
    dealer_flow = snapshot if "net_vanna" in snapshot else None
    return format_hedging_pressure(
        event,
        title="HEDGING PRESSURE 0DTE",
        ladder=ladder,
        gex_basis=gex_basis,
        dealer_flow=dealer_flow,
    )



def format_large_trade(event: TradeEvent) -> TelegramMessage:
    return _html_message(
        [
            bold(f"LARGE TRADE - {event.instrument}"),
            field("Size", f"{event.volume:,} contracts"),
            field("Side", _enum_value(event.side)),
            field("Price", _format_price(event.price)),
            field("Time", f"{_format_time(event.exchange_timestamp)} CAT"),
        ]
    )


def format_large_trade_alert(alert: LargeTradeAlert) -> TelegramMessage:
    return _html_message(
        [
            bold(f"LARGE TRADE ALERT - {alert.instrument}"),
            field("Threshold", f"{alert.threshold_contracts:,} contracts"),
            field("Trade size", f"{alert.trade_volume:,} contracts"),
            field("Side", _enum_value(alert.side)),
            field("Price", _format_price(alert.price)),
            field("Trade ID", alert.trade_id or "-"),
            field("Time", f"{_format_time(alert.alert_timestamp)} CAT"),
        ]
    )


def format_large_trade_followthrough(alert: LargeTradeFollowThroughAlert) -> TelegramMessage:
    return _html_message(
        [
            bold(f"LARGE TRADE FOLLOW-THROUGH - {alert.instrument}"),
            field("Stage", alert.stage),
            field("Side", _enum_value(alert.side)),
            field("Net directional", f"{alert.net_volume:,} contracts"),
            field("Volume", f"{alert.volume_total:,} contracts"),
            field("Opposite", f"{alert.opposite_volume_total:,} contracts"),
            field("Threshold", f"{alert.threshold:,} contracts"),
            field("Contributing trades", f"{alert.contributing_trades:,}"),
            field("Origin trade ID", alert.originating_trade_id or "-"),
            field("Window", f"{_format_time(alert.window_start)}-{_format_time(alert.window_end)} CAT"),
            field("Triggered", f"{_format_time(alert.triggered_at)} CAT"),
        ]
    )



def format_absorption(event: AbsorptionEvent) -> TelegramMessage:
    window_s = round(event.time_window_ms / 1000)
    lines = [
        bold(f"ABSORPTION - {event.instrument}"),
        field("Price", _format_price(event.price_level)),
        field("Aggressor", _enum_value(event.aggressor_side)),
        field("Outcome", event.outcome),
        field("Displacement", f"{event.displacement_ticks:+.1f} ticks"),
        field("Peak move", f"{event.peak_displacement_ticks:+.1f} ticks"),
        field("Volume", f"{event.volume:,}"),
        field("Trades", f"{event.aggressor_trades:,}"),
        field("Window", f"{window_s}s"),
        field("Method", event.detection_method),
    ]
    if event.refill_ratio is not None:
        lines.append(field("Refill", f"{event.refill_ratio:.2f}x"))
    if event.price_impact is not None:
        lines.append(field("Price impact", f"{event.price_impact:+.2f}"))
    lines.append(field("Time", f"{_format_time(event.timestamp)} CAT"))
    return _html_message(lines)


def format_flow_absorption(event: FlowAbsorptionEvent) -> TelegramMessage:
    """Render a flow-absorption event (high one-sided flow price did not reward).

    Two variants share the body: FLOW_DELTA describes the aggressor side via the
    signed window delta (and its threshold); LARGE_TRADE_FT describes it via the
    follow-through contract total. Both close with the directional-return line and
    a single factual interpretation.
    """
    side = _enum_value(event.side)
    lines = [
        bold(f"ABSORPTION (FLOW) - {event.instrument}"),
        field("Method", f"{event.detection_method} {event.timeframe}"),
    ]
    if event.detection_method == "LARGE_TRADE_FT":
        lines.append(field("Flow", f"{side} follow-through {event.ft_volume_total:,} contracts"))
    else:
        lines.append(
            field(
                "Flow",
                f"{side} flow, {event.timeframe} delta {event.delta:+,} "
                f"(threshold {event.delta_threshold:,})",
            )
        )
    lines.append(
        field(
            "Returns",
            f"{event.timeframe} return {event.directional_return_points:+.2f} pts vs floor "
            f"{event.returns_floor_points:.2f} - not rewarded",
        )
    )
    lines.append(field("Time", f"{_format_time(event.timestamp)} CAT"))
    lines.append(f"Aggressive {side} flow absorbed without price progress.")
    return _html_message(lines)


def format_sweep(event: SweepEvent) -> TelegramMessage:
    window_s = round(event.time_window_ms / 1000)
    lines = [
        bold(f"SWEEP - {event.instrument}"),
        field("Price", _format_price(event.price_level)),
        field("Aggressor", _enum_value(event.side)),
        field("Outcome", event.outcome),
        field("Displacement", f"{event.displacement_ticks:+.1f} ticks"),
        field("Volume", f"{event.volume:,}"),
        field("Trades", f"{event.aggressor_trades:,}"),
        field("Window", f"{window_s}s"),
        field("Method", event.detection_method),
    ]
    if event.price_impact is not None:
        lines.append(field("Price impact", f"{event.price_impact:+.2f}"))
    lines.append(field("Time", f"{_format_time(event.timestamp)} CAT"))
    return _html_message(lines)


_BRIEF_FALLBACK_PATTERN = re.compile(
    r"Primary (?P<primary_provider>.+?) \((?P<primary_model>.+?)\) unavailable "
    r"after (?P<attempts>\d+) attempts\. "
    r"Switched to (?P<fallback_provider>.+?) \((?P<fallback_model>.+?)\)\.",
    re.IGNORECASE,
)
_BRIEF_MARKDOWN_HEADING_PATTERN = re.compile(r"^\s{0,3}#{1,6}\s+(.+?)\s*$")
_BRIEF_PREFIX_PATTERN = re.compile(r"^\d{2}/\d{2}/\d{2}:\s+\S+")
_BRIEF_CONFIDENCE_PATTERN = re.compile(
    r"^Confidence:\s*(?P<confidence>.+?)(?:\s*·\s*Probability:\s*(?P<probability>.+))?$",
    re.IGNORECASE,
)


def _safe_percentage(value: object) -> str:
    try:
        return f"{float(value):.0%}"
    except (TypeError, ValueError):
        return "N/A"


def format_uoa_alert(alert: Any) -> TelegramMessage:
    underlying = getattr(alert, "underlying", "UNKNOWN")
    headline = getattr(alert, "headline", "No headline")
    details = getattr(alert, "details", "")
    directional_bias = getattr(alert, "directional_bias", "N/A")
    conviction = _safe_percentage(getattr(alert, "conviction_weight", None))
    timestamp = getattr(alert, "timestamp", None)

    lines = [
        bold(f"UOA ALERT - {underlying}"),
        field("Headline", headline),
        field("Bias", directional_bias),
        field("Conviction", conviction),
    ]
    if timestamp is not None:
        lines.append(field("Time", f"{_format_time(timestamp)} CAT"))
    if details:
        lines.append(bold("Details"))
        lines.append(preformatted(details))
    return _html_message(lines)


def _compact_blank_lines(lines: list[str]) -> list[str]:
    compact: list[str] = []
    for line in lines:
        if line == "" and (not compact or compact[-1] == ""):
            continue
        compact.append(line)
    while compact and compact[-1] == "":
        compact.pop()
    return compact


def _strip_brief_title(content: str, title: str) -> str:
    lines = content.strip().splitlines()
    if lines and lines[0].strip().upper() == title.strip().upper():
        return "\n".join(lines[1:]).strip()
    return content.strip()


def _format_brief_body(content: str, *, title: str) -> str:
    formatted: list[str] = []
    raw = _strip_brief_title(content, title)
    for raw_line in raw.splitlines():
        stripped = raw_line.strip()
        if not stripped:
            formatted.append("")
            continue

        heading = _BRIEF_MARKDOWN_HEADING_PATTERN.match(stripped)
        if heading is not None:
            formatted.append(bold(heading.group(1).strip()))
            continue

        confidence = _BRIEF_CONFIDENCE_PATTERN.match(stripped)
        if confidence is not None:
            probability = confidence.group("probability")
            if probability is None:
                formatted.append(field("Confidence", confidence.group("confidence").strip()))
            else:
                formatted.append(
                    f"{bold('Confidence')}: {escape_html(confidence.group('confidence').strip())}"
                    f" · {bold('Probability')}: {escape_html(probability.strip())}"
                )
            continue

        if _BRIEF_PREFIX_PATTERN.match(stripped):
            formatted.append(bold(stripped))
            continue

        if stripped.startswith("- "):
            formatted.append(f"- {escape_html(stripped[2:].strip())}")
            continue

        formatted.append(escape_html(stripped))

    return "\n".join(_compact_blank_lines(formatted)).strip()


def format_brief_message(content: str, *, title: str = "GOLD MARKET BRIEF") -> TelegramMessage:
    body = _format_brief_body(content, title=title)
    # Built once so both branches carry the glyph. The second return is the
    # ordinary path — a brief that actually has content — so glyphing only the
    # first would badge empty briefs and leave every real one bare.
    header = "📝 " + bold(title)
    if not body:
        return _html_message([header, field("Status", "No brief content")])
    return _html_message([header, "", body])


def format_brief_fallback_alert(alert_text: str) -> TelegramMessage:
    raw = str(alert_text or "").strip()
    if not raw:
        return _html_message(["⚠️ " + bold("MARKET BRIEF ALERT"), field("Status", "Fallback provider used")])

    match = _BRIEF_FALLBACK_PATTERN.search(" ".join(raw.split()))
    if match is None:
        # The producer prefixes its own "<TYPE> ALERT" heading (orchestrator.py),
        # so echoing ``raw`` verbatim under the bold title printed it twice. Only
        # visible since this formatter was wired (2026-07-26) — and only on the
        # branch that fires precisely when the wording has drifted, i.e. the one
        # nobody is looking at.
        return _html_message(
            [
                "⚠️ " + bold("MARKET BRIEF ALERT"),
                preformatted(_strip_brief_title(raw, "MARKET BRIEF ALERT")),
            ]
        )

    return _html_message(
        [
            "⚠️ " + bold("MARKET BRIEF ALERT"),
            field(
                "Primary",
                f"{match.group('primary_provider')} ({match.group('primary_model')})",
            ),
            field("Attempts", match.group("attempts")),
            field(
                "Fallback",
                f"{match.group('fallback_provider')} ({match.group('fallback_model')})",
            ),
        ]
    )


def format_armed_setup_advisory(payload: dict[str, Any]) -> TelegramMessage:
    """Render the NON-EXECUTABLE ARMED_SETUP advisory (P1) for the briefs thread.

    This is NOT a trade signal — it announces that a ``DirectionalWatch`` armed and
    maps the brief's alternatives to their activation triggers so the operator can
    watch for the setup. It deliberately carries no entry / stop / target field.
    ``payload`` is the dict produced by ``AIOrchestrator._build_armed_setup_payload``.
    """
    direction = str(payload.get("direction") or "").upper() or "?"
    lines = [
        "🎯 " + bold(f"ARMED SETUP — WATCHING {direction}"),
        italic("Not a trade signal — watching for activation"),
    ]

    source_trigger = str(payload.get("source_trigger") or "").strip()
    if source_trigger:
        lines.append(field("Armed by", source_trigger))

    primary_bias = str(payload.get("primary_bias") or "").strip()
    primary_p = payload.get("primary_p")
    if primary_bias or isinstance(primary_p, (int, float)):
        primary_label = primary_bias or "?"
        if isinstance(primary_p, (int, float)):
            primary_label = f"{primary_label} p={primary_p:.2f}"
        lines.append(field("Primary", primary_label))

    conditional_lines = []
    for alt in payload.get("alternatives") or []:
        activation = str(alt.get("activation") or "?").strip() or "?"
        bias = str(alt.get("bias") or "?").strip() or "?"
        p = alt.get("p")
        conditional = f"- IF {escape_html(activation)} → flips {escape_html(bias)}"
        if isinstance(p, (int, float)):
            conditional += f" p={p:.2f}"
        conditional_lines.append(conditional)
    if conditional_lines:
        lines.append("")
        lines.append(bold("If / then"))
        lines.extend(conditional_lines)

    invalidation = str(payload.get("invalidation") or "").strip()
    if invalidation:
        lines.append("")
        lines.append(f"{bold('Thesis dies IF')} {escape_html(invalidation)}")

    return _html_message(lines)


def _regime_direction_label(new_label: str) -> str:
    """New-label direction: ``*_UP`` → LONG side, ``*_DOWN`` → SHORT side."""
    if str(new_label).endswith("_UP"):
        return "LONG side"
    if str(new_label).endswith("_DOWN"):
        return "SHORT side"
    return "?"


def format_regime_watch_advisory(evt_payload: dict[str, Any]) -> TelegramMessage:
    """Render a regime-transition Watching advisory (Plan 2 §1.7).

    NOT a trade signal — every rendering carries "NOT A SIGNAL". Covers exactly
    the kinds admitted by the §1.7 send matrix: ONSET / REVERSAL (shared HTML
    conjunction layout), ESCALATION and VOL_SHIFT (exact one-liners). FADE and
    FLAP_RESOLVE are rejected by the send matrix before formatting.

    Noted §1.7 gap (2026-07-16, implementer): the sheet's template shows
    ``Flow: {flow_regime}`` / ``Brief: {bias or alt}`` strings, but neither the
    §1.2 event nor the §1.4 conjunction record (booleans + grade, pinned by
    Commit A tests) carries them — so the Flow/Brief checks render ✓/✗ only.
    Vol keeps its string (the event carries ``vol_regime``). Council item.
    """
    kind = str(evt_payload.get("kind") or "")
    window = str(evt_payload.get("window") or "?")
    new_label = str(evt_payload.get("new_label") or "")
    direction_word = "LONG" if new_label.endswith("_UP") else (
        "SHORT" if new_label.endswith("_DOWN") else "?"
    )

    # §1.7 gives ESCALATION/VOL_SHIFT "one line exactly" texts, but the sheet's
    # post-plan invariant says EVERY advisory carries "NOT A SIGNAL" — an
    # internal contradiction (council finding 3). The safety invariant wins:
    # the exact sheet line stays verbatim as line 1, the disclaimer follows.
    if kind == "ESCALATION":
        return _html_message(
            [
                f"TREND CONFIRMED ({window}) {direction_word} — late-entry caution",
                italic("NOT A SIGNAL"),
            ]
        )
    if kind == "VOL_SHIFT":
        # Only ELEVATED→EXPANDED reaches the formatter (send matrix).
        return _html_message(
            [
                f"VOL EXPANDED ({window}) — expect displacement",
                italic("NOT A SIGNAL"),
            ]
        )

    # ONSET / REVERSAL — shared conjunction layout.
    conjunction = evt_payload.get("conjunction") or {}
    grade = str(conjunction.get("grade") or "")
    header_word = "REGIME WATCH" if kind == "ONSET" else "REGIME REVERSAL"
    framing = (
        "conditions aligned; watching for a setup"
        if grade == "ALIGNED"
        else "attention: displacement starting"
    )
    previous_label = str(evt_payload.get("previous_label") or "?")
    magnitude = evt_payload.get("magnitude")
    drift_rung = PRICE_REGIME_THRESHOLDS[window]["drift"]
    magnitude_text = (
        f"{magnitude:+.1f} pts" if isinstance(magnitude, (int, float)) else "n/a"
    )

    def _mark(flag_key: str) -> str:
        return "✓" if conjunction.get(flag_key) else "✗"

    vol_regime = str(evt_payload.get("vol_regime") or "?")
    lines = [
        bold(
            f"⚡ {header_word} — {_regime_direction_label(new_label)} ({window})"
        ),
        italic(f"NOT A SIGNAL — {framing}"),
        (
            f"Price: {escape_html(previous_label)} → {escape_html(new_label)}"
            f" ({magnitude_text} vs {drift_rung:g} rung)"
        ),
        (
            f"Vol: {escape_html(vol_regime)} {_mark('C1_VOL')}   "
            f"Flow: {_mark('C3_FLOW')}   Brief: {_mark('C4_BRIEF')}"
        ),
        f"Held {int(evt_payload.get('confirmed_minutes') or 0)} min before confirming.",
    ]
    return _html_message(lines)


def _macro_event_card(event: dict[str, Any], *, include_actual: bool, index: int | None = None) -> list[str]:
    event_dt = _parse_calendar_event_datetime(event)
    when = format_local(event_dt, "%a %d %b %H:%M") if event_dt is not None else "TBD"
    name = str(event.get("event_name") or "Unnamed event").strip()
    # S41: the calendar scope is USD/EUR/GBP/JPY, and Forex Factory titles the
    # Fed's, the ECB's, the BoE's and the BoJ's events IDENTICALLY — "Monetary
    # Policy Statement", "Press Conference", "Policy Rate". Without the country
    # the card cannot say whose decision it is.
    country = str(event.get("country") or "-").strip() or "-"
    forecast = str(event.get("forecast") or "-").strip() or "-"
    previous = str(event.get("previous") or "-").strip() or "-"
    actual = str(event.get("actual") or "-").strip() or "-"
    event_label = f"{index}. {name}" if index is not None else name
    lines = [
        field("Event", event_label),
        field("Country", country),
        field("Date", f"{when} CAT"),
        field("Forecast", forecast),
        field("Previous", previous),
    ]
    if include_actual:
        lines.append(field("Actual", actual))
    return lines


def format_weekly_macro_releases(
    events: list[dict[str, Any]],
    max_items: int = 10,
) -> TelegramMessage:
    if not events:
        return _html_message(
            [
                "🗓️ " + bold("MACRO RELEASES (THIS WEEK)"),
                # No "USD": S41 widened the calendar to USD/EUR/GBP/JPY, so
                # neither line can claim the events it is describing are US.
                field("Status", "No high-impact releases scheduled."),
            ]
        )

    sorted_events = sorted(
        events,
        key=lambda ev: (
            str(ev.get("event_date") or ""),
            str(ev.get("event_time") or ""),
            str(ev.get("event_name") or ""),
        ),
    )
    selected = sorted_events[:max(1, max_items)]
    dropped = len(sorted_events) - len(selected)

    lines = [
        "🗓️ " + bold("MACRO RELEASES (THIS WEEK)"),
        field("Upcoming high-impact events", len(selected)),
    ]
    for index, event in enumerate(selected, start=1):
        lines.append("")
        lines.extend(_macro_event_card(event, include_actual=False, index=index))
    if dropped > 0:
        # The list is date-sorted, so the truncation always eats the END of the
        # week. S41 roughly doubled the weekly High count, which is what turned
        # a cap that used to be slack into one that silently drops Thursday and
        # Friday. Say so rather than let the post look complete.
        lines.append("")
        lines.append(italic(f"+{dropped} more later this week (not shown)"))
    return _html_message(lines)


def format_macro_release_update(event: dict[str, Any]) -> TelegramMessage:
    return _html_message(
        [
            "🗓️ " + bold("MACRO RELEASE UPDATE"),
            "",
            *_macro_event_card(event, include_actual=True),
        ]
    )


def format_breaking_news_digest(
    news_items: list[dict[str, Any]],
    max_items: int = 8,
) -> TelegramMessage:
    if not news_items:
        return _html_message(["📰 " + bold("BREAKING NEWS"), field("Status", "No headlines captured.")])

    selected = news_items[:max(1, max_items)]
    lines = ["📰 " + bold("BREAKING NEWS"), field("Latest headlines", len(selected))]

    for index, item in enumerate(selected, start=1):
        published = f"{_format_time(item.get('date'))} CAT"
        title = str(item.get("title") or "Untitled story").strip()
        url = str(item.get("url") or "").strip()
        title_text = link(title, url) if url else escape_html(title)
        lines.append("")
        lines.append(f"{index}. {title_text}")
        lines.append(field("Published", published))

    return _html_message(lines)


def format_monitoring_started(now: datetime, feed_mode: str) -> TelegramMessage:
    return _html_message(
        [
            "▶️ " + bold("BOOKSMART STARTED"),
            field("Time", f"{_format_time(now)} CAT"),
            field("Feed mode", feed_mode),
        ]
    )


def format_monitoring_stopped(now: datetime) -> TelegramMessage:
    return _html_message(
        [
            "⏹️ " + bold("BOOKSMART STOPPING"),
            field("Time", f"{_format_time(now)} CAT"),
        ]
    )


def format_monitoring_alert(
    severity: str, alert_message: str, *, instrument: str | None = None
) -> TelegramMessage:
    upper = str(severity).upper()
    # Severity glyph, so a CRITICAL is distinguishable from an INFO in the
    # notification preview without reading the word. An unrecognised severity
    # falls back to the warning glyph rather than the calm one: an alert nobody
    # anticipated should not look quieter than one that was.
    glyph = {"INFO": "ℹ️", "WARNING": "⚠️", "CRITICAL": "⛔"}.get(upper, "⚠️")
    # The critical topic merges all three products, so an untagged alert
    # cannot say which container is in trouble.
    header = f"MONITORING ALERT - {upper}"
    if instrument:
        header = f"{instrument} {header}"
    return _html_message(
        [
            f"{glyph} " + bold(header),
            preformatted(alert_message),
        ]
    )


def format_monitoring_heartbeat(
    now: datetime,
    *,
    feed_status: str,
    memory_mb: float,
    db_status: str,
    bridge_state: str | None = None,
    bridge_heartbeat_rtt_ms: float | None = None,
) -> TelegramMessage:
    rows: list[list[str]] = [["Feed", feed_status]]
    if bridge_state is not None:
        rows.append(["Bridge", bridge_state.upper()])
    if bridge_heartbeat_rtt_ms is not None:
        rows.append(["Bridge RTT", f"{bridge_heartbeat_rtt_ms:.0f}ms"])
    rows.extend(
        [
            ["Memory", f"{memory_mb:.0f} MB"],
            ["DB", db_status],
        ]
    )
    return _html_message(
        [
            "✅ " + bold("BOOKSMART ALIVE"),
            field("Time", f"{_format_time(now)} CAT"),
            preformatted(render_table(["Metric", "Value"], rows, alignments=["left", "right"])),
        ]
    )


def format_watchdog_dead_man_alert(
    now: datetime,
    *,
    stale_seconds: float,
    last_seen: str,
) -> TelegramMessage:
    return _html_message(
        [
            # The inline text this replaced led with a 🚨; the marker is kept
            # because dropping it was never part of wiring the formatter up, but
            # the glyph is ⚠️ by operator ruling (2026-07-26) — the revolving
            # light was too cartoonish for the desk. U+FE0F is required: bare
            # U+26A0 renders as a monochrome text glyph on most clients, and the
            # ruling was specifically for the yellow triangle.
            # Outside the ``<b>`` rather than inside it so the bold span stays
            # exactly "DEAD MAN TRIGGERED".
            f"⚠️ {bold('DEAD MAN TRIGGERED')}",
            field("Time", f"{_format_time(now)} CAT"),
            preformatted(
                render_table(
                    ["Metric", "Value"],
                    [
                        ["Heartbeat stale", f"{stale_seconds:.0f}s"],
                        ["Last seen", last_seen],
                    ],
                    alignments=["left", "right"],
                )
            ),
        ]
    )


def format_large_trade_input_invalid() -> TelegramMessage:
    return _html_message(
        [
            bold("LARGE TRADE FILTER"),
            field("Status", "Unchanged"),
            field("Accepted", "Positive whole number of contracts"),
            field("Example", "25"),
        ]
    )


def format_large_trade_input_updated(value: int) -> TelegramMessage:
    return _html_message(
        [
            bold("LARGE TRADE FILTER"),
            field("Status", f"Set to {value} contracts"),
        ]
    )


def format_key_levels_top_n_updated(top_n: int) -> TelegramMessage:
    return _html_message(
        [
            bold("KEY LEVEL SNAPSHOT DEPTH"),
            field("Status", f"Set to top {top_n} levels per side"),
        ]
    )


def format_key_levels_input_invalid() -> TelegramMessage:
    return _html_message(
        [
            bold("KEY LEVEL SETTINGS"),
            field("Status", "Unchanged"),
            field("Accepted", "'top N' or positive width in dollars/ticks"),
            field("Examples", "top 7, 2.5, $2.5, 25 ticks"),
        ]
    )


def format_key_levels_update_failed() -> TelegramMessage:
    return _html_message(
        [
            bold("KEY LEVEL BIN WIDTH"),
            field("Status", "Update failed"),
            field("Action", "Try again"),
        ]
    )


def format_key_levels_width_updated(width: float, ticks: int) -> TelegramMessage:
    return _html_message(
        [
            bold("KEY LEVEL BIN WIDTH"),
            field("Status", f"Set to ${width:.2f} ({ticks} ticks)"),
        ]
    )


def format_signal_stats(summary: dict[str, Any]) -> TelegramMessage:
    """Format a signal-attempts summary dict for Telegram.

    Expects the shape returned by :func:`booksmart.signals.attempts.summarize`:
    ``{total, since, until, outcomes, suppressed_duplicates,
    failed_gates, veto_reasons}``.

    Renders four blocks: header (window + total), outcome counts with %,
    top failed gates (NO_SIGNAL attribution), top veto reasons.
    """
    total = int(summary.get("total", 0) or 0)
    since = _format_window_endpoint(summary.get("since"))
    until = _format_window_endpoint(summary.get("until"))
    window = summary.get("window") or f"{since} → {until}"

    outcomes = summary.get("outcomes") or {}
    suppressed_duplicates = int(summary.get("suppressed_duplicates", 0) or 0)
    failed_gates = summary.get("failed_gates") or {}
    veto_reasons = summary.get("veto_reasons") or {}

    lines: list[str] = [
        "📈 " + bold("SIGNAL STATS"),
        field("Window", window),
        field("Total attempts", f"{total:,}"),
    ]

    if total == 0:
        lines.append(field("Status", "No attempts recorded in window"))
        _append_lifecycle_block(lines, summary.get("lifecycle"))
        return _html_message(lines)

    # Outcome breakdown table — preserves canonical order.
    # Any outcome absent from this tuple is silently dropped from the table while
    # still counting toward `total`, so the percentages stop summing to 100.
    # SKIPPED added 2026-08-04 alongside the outcome itself, for that reason.
    # (GATED is a pre-existing omission — flagged, not fixed here.)
    outcome_order = ("EMITTED", "NO_SIGNAL", "VETOED", "PIPELINE_ERROR", "SKIPPED")
    outcome_rows: list[list[str]] = []
    for name in outcome_order:
        count = int(outcomes.get(name, 0) or 0)
        pct = (count / total * 100.0) if total else 0.0
        outcome_rows.append([name, f"{count:,}", f"{pct:5.1f}%"])
    if suppressed_duplicates:
        pct = suppressed_duplicates / total * 100.0
        outcome_rows.append(
            ["SUPPRESSED_DUP", f"{suppressed_duplicates:,}", f"{pct:5.1f}%"]
        )
    lines.append("")
    lines.append(bold("Outcomes"))
    lines.append(
        preformatted(
            render_table(
                ["Outcome", "Count", "Share"],
                outcome_rows,
                alignments=["left", "right", "right"],
            )
        )
    )

    if failed_gates:
        # Sort gates by count desc; show top 6 to keep mobile-friendly.
        ranked = sorted(
            failed_gates.items(), key=lambda kv: (-int(kv[1] or 0), kv[0])
        )[:6]
        gate_rows = [[gate, f"{int(count):,}"] for gate, count in ranked]
        lines.append("")
        lines.append(bold("Failed gates (NO_SIGNAL)"))
        lines.append(
            preformatted(
                render_table(
                    ["Gate", "Count"], gate_rows, alignments=["left", "right"]
                )
            )
        )

    if veto_reasons:
        ranked_v = sorted(
            veto_reasons.items(), key=lambda kv: (-int(kv[1] or 0), kv[0])
        )[:6]
        veto_rows = [[reason, f"{int(count):,}"] for reason, count in ranked_v]
        lines.append("")
        lines.append(bold("Veto reasons"))
        lines.append(
            preformatted(
                render_table(
                    ["Reason", "Count"], veto_rows, alignments=["left", "right"]
                )
            )
        )

    _append_lifecycle_block(lines, summary.get("lifecycle"))

    return _html_message(lines)


def _append_lifecycle_block(lines: list[str], lifecycle: dict[str, Any] | None) -> None:
    """Render the signal-lifecycle outcomes block (omitted when empty).

    Sourced from :func:`booksmart.signals.outcomes.summarize_signal_events`:
    per-``update_type`` transition counts plus mean time-to-first-target per
    confidence tier where computable.
    """
    if not lifecycle:
        return
    counts = lifecycle.get("update_type_counts") or {}
    if not counts:
        return

    # Canonical transition order; only rows that occurred are shown.
    order = ("CONFIRMATION", "INVALIDATION", "TARGET_HIT", "STOP_HIT", "REVERSED")
    count_rows = [
        [name, f"{int(counts[name]):,}"] for name in order if counts.get(name)
    ]
    lines.append("")
    lines.append(bold("Outcomes (lifecycle)"))
    lines.append(
        preformatted(
            render_table(
                ["Transition", "Count"], count_rows, alignments=["left", "right"]
            )
        )
    )

    ttft = lifecycle.get("mean_time_to_first_target_by_tier") or {}
    if ttft:
        ttft_rows = [
            [tier, f"{seconds / 60.0:.1f}m"]
            for tier, seconds in sorted(ttft.items())
        ]
        lines.append(bold("Mean time to first target"))
        lines.append(
            preformatted(
                render_table(
                    ["Tier", "Mean"], ttft_rows, alignments=["left", "right"]
                )
            )
        )


def format_signal_stats_invalid_window() -> TelegramMessage:
    return _html_message(
        [
            "⚠️ " + bold("SIGNAL STATS"),
            field(
                "Status",
                "Invalid window. Use /signal_stats [Nh|Nd] (e.g. /signal_stats 6h)",
            ),
        ]
    )


def _format_window_endpoint(value: object) -> str:
    """Render an ISO timestamp (or anything coercible) as ``HH:MM CAT`` text.

    Falls back to the raw string when parsing fails so the operator still sees
    something useful in the Telegram message.
    """
    if value is None:
        return "—"
    if isinstance(value, datetime):
        return f"{format_local(value, '%Y-%m-%d %H:%M')} CAT"
    text = str(value).strip()
    if not text:
        return "—"
    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return text
    return f"{format_local(dt, '%Y-%m-%d %H:%M')} CAT"


def format_market_closed(reason_type: str, name: str, next_open: str | None) -> TelegramMessage:
    reason_label = f"{name} (CME Holiday)" if reason_type == "holiday" else name
    lines = [
        "🔕 " + bold("MARKET CLOSED"),
        "",
        field("Reason", reason_label),
    ]
    if next_open:
        lines.append(field("Reopens", next_open))
    lines.append("")
    lines.append("No signals or data updates until the market reopens.")
    return message("\n".join(lines))


def format_market_open(product_label: str) -> TelegramMessage:
    lines = [
        "🔔 " + bold("MARKET OPEN"),
        "",
        f"{product_label} futures trading has resumed. Feeds reconnecting.",
    ]
    return message("\n".join(lines))

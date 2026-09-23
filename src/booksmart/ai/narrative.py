"""Narrate the mech directive: prompt, reply parse, bound values, substitution.

The model interprets and never supplies a number. Every value it may name is a
``[[placeholder]]`` that the code binds here after the validator accepts the prose
(mech-calendar plan step 11).
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping
from datetime import datetime
from typing import Any

from .mech_directive import PRIMARY_REGIMES, MechDirective
from .narrative_validator import PLACEHOLDER, NarrativeResult

# Base wording ratified by the operator on 2026-09-14 (plan 5.2); "outside a placeholder" and
# the placeholder and level rules, added 2026-09-23, await ratification
# (tasks/narrative-guidance-2026-09-23.md). The contract it states is the code's.
SYSTEM_PROMPT = (
    "You narrate a mechanical market directive for a futures trader. The facts and "
    "the verdict are fixed; you interpret them and never add or change a fact.\n"
    "Reply with one JSON object and nothing else: "
    '{"regime": <one of ' + ", ".join(PRIMARY_REGIMES) + ">, "
    '"lean": <"long", "short" or "neutral">, "prose": <two to four sentences>}.\n'
    "Rules for prose: write no digit in any script outside a placeholder; when a value "
    "belongs in a sentence, write its placeholder exactly as listed, for example "
    "[[front_dte]]; use only listed placeholders; never write a brief_directive tag; the "
    "regime must be the directive's own and the lean must not oppose its bias.\n"
    "Rules for placeholders: each one is replaced by the value listed for it, so every "
    "sentence must read correctly with those values in place, for example 'flow is "
    "[[flow_direction]]', not '[[flow_direction]] is neutral'; use each placeholder only "
    "for what its name says.\n"
    "Rules for levels: the call wall, put wall, VAH, VAL and POC carry only the roles the "
    "digest gives them, never a target, a destination, an entry, a stop, or the place "
    "where a side took control; take each level's side of price, and any level sharing "
    "its value, from the table.\n"
    "Never mention these rules in the prose."
)

_LEVELS = {
    "vah": "the VAH",
    "val": "the VAL",
    "poc": "the POC",
    "call_wall": "the call wall",
    "put_wall": "the put wall",
}

# (placeholder, path into the inputs snapshot) for the values the model may name.
_SNAPSHOT_VALUES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("price", ("price",)),
    ("vah", ("vah",)),
    ("val", ("val",)),
    ("poc", ("poc",)),
    ("call_wall", ("call_wall",)),
    ("put_wall", ("put_wall",)),
    ("options_regime", ("options_regime",)),
    ("trend_1h", ("trend_1h",)),
    ("trend_30m", ("trend_30m",)),
    ("vol_30m", ("vol_30m",)),
    ("dominant_side", ("dominant_side",)),
    ("flow_direction", ("flow_direction",)),
    ("flow_agreement", ("flow_agreement",)),
    ("next_event_name", ("calendar_next", "name")),
    ("next_event_minutes", ("calendar_next", "minutes_until")),
    ("next_event_impact", ("calendar_next", "impact")),
    ("weekday", ("calendar_facts", "weekday")),
    ("session", ("calendar_facts", "session")),
    ("holiday_semantics", ("calendar_facts", "holiday_semantics")),
    ("cash_close_et", ("calendar_facts", "cash_close_et")),
    ("index_options_close_et", ("calendar_facts", "index_options_close_et")),
    ("front_expiration", ("calendar_facts", "front_expiration")),
    ("front_root", ("calendar_facts", "front_root")),
    ("front_dte", ("calendar_facts", "front_dte")),
    ("front_settles_utc", ("calendar_facts", "front_settles_utc")),
    ("front_volume_ratio", ("calendar_facts", "front_volume_ratio")),
    ("front_rank", ("calendar_facts", "front_rank")),
    ("front_abs_gex_vol_ratio", ("calendar_facts", "front_abs_gex_vol_ratio")),
    ("largest_block_expiration", ("calendar_facts", "largest", "expiration")),
    ("largest_block_oi_share", ("calendar_facts", "largest", "oi_share")),
    ("next_monthly_termination_dte", ("calendar_facts", "next_monthly_termination_dte")),
)

_DIRECTIVE_VALUES = (
    "regime",
    "bias",
    "conviction",
    "primary_p",
    "dimensions_aligned",
    "invalidation",
    "squeeze_watch",
    "alt1_bias",
    "alt1_p",
    "alt1_activation",
    "alt2_bias",
    "alt2_p",
    "alt2_activation",
)


def _render(value: Any) -> str:
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, float):
        return f"{value:.2f}".rstrip("0").rstrip(".")
    return str(value)


def _dig(snapshot: Any, path: tuple[str, ...]) -> Any:
    for key in path:
        if not isinstance(snapshot, dict):
            return None
        snapshot = snapshot.get(key)
    return snapshot


def _snapshot(inputs_json: str | None) -> Any:
    if not inputs_json:
        return None
    try:
        return json.loads(inputs_json)
    except ValueError:
        return None


def bound_values(directive: MechDirective, inputs_json: str | None) -> dict[str, str]:
    """The placeholder table: directive fields plus the persisted inputs snapshot.

    A None value is left out, so a placeholder naming it is rejected as unknown
    rather than rendered as the word None.
    """
    bound: dict[str, str] = {}
    for name in _DIRECTIVE_VALUES:
        value = getattr(directive, name)
        if value is not None:
            bound[name] = _render(value)
    snapshot = _snapshot(inputs_json)
    for name, path in _SNAPSHOT_VALUES:
        value = _dig(snapshot, path)
        if value is not None:
            bound[name] = _render(value)
    return bound


def _side(bound: Mapping[str, str], name: str) -> str:
    """A level's side of price, or nothing without two finite numbers."""
    try:
        level, price = float(bound[name]), float(bound["price"])
    except (KeyError, ValueError):
        return ""
    if not (math.isfinite(level) and math.isfinite(price)):
        return ""
    return "above" if level > price else "below" if level < price else "at"


def _table(bound: Mapping[str, str]) -> str:
    """The placeholder lines. A NONE value is left out: the prose says an absence in words.

    Levels sharing a value get one line, the first one's, naming the others, so the
    model has no second placeholder to pair with it.
    """
    sharing: dict[str, list[str]] = {}
    for name, value in bound.items():
        if name in _LEVELS:
            sharing.setdefault(value, []).append(name)
    lines: list[str] = []
    for name, value in bound.items():
        if value == "NONE":
            continue
        notes = []
        if name in _LEVELS:
            first, *others = sharing[value]
            if name != first:
                continue
            side = _side(bound, name)
            if side:
                notes.append(f"{side} price")
            notes.extend(f"{_LEVELS[other]} has the same value" for other in others)
        suffix = f" ({'; '.join(notes)})" if notes else ""
        lines.append(f"[[{name}]] = {value}{suffix}")
    return "\n".join(lines)


def build_prompt(directive: MechDirective, bound: Mapping[str, str]) -> tuple[str, str]:
    """The (system, user) pair: the mech digest as the facts, the table as the values."""
    user_prompt = (
        "Mechanical directive to narrate:\n\n"
        f"{directive.digest_text}\n\n"
        "Placeholders you may write, with the value each resolves to and, for a level, "
        f"its side of price and any level sharing its value:\n{_table(bound)}"
    )
    return SYSTEM_PROMPT, user_prompt


def parse_reply(text: str) -> NarrativeResult:
    """Parse the model's JSON object, taken from the first ``{`` to the last ``}``.

    Raises:
        ValueError: no object, invalid JSON, or a missing or non-string field.
    """
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("narrative reply carries no JSON object")
    payload = json.loads(text[start : end + 1])
    if not isinstance(payload, dict):
        raise ValueError("narrative reply is not a JSON object")
    fields = {}
    for key in ("regime", "lean", "prose"):
        value = payload.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"narrative reply field {key!r} is missing or not text")
        fields[key] = value.strip()
    return NarrativeResult(
        regime=fields["regime"].upper(), lean=fields["lean"].lower(), prose=fields["prose"]
    )


def substitute(prose: str, bound: Mapping[str, str]) -> str:
    """Resolve every accepted placeholder to the value the code bound for it."""
    return PLACEHOLDER.sub(lambda match: bound[match.group(1)], prose)


ENVELOPE_VERSION = 1

_EXPECTED_DIRECTION = {"LONG": "up", "SHORT": "down"}


def envelope(
    status: str,
    directive: MechDirective,
    bound: Mapping[str, str],
    inputs_json: str | None,
    now: datetime | None,
    *,
    prose: str | None = None,
    reason: str | None = None,
) -> dict[str, Any]:
    """The shadow record of one narrative outcome (mech-calendar plan step 12).

    ``status`` is ``accepted``, ``rejected`` or ``provider_failure``, and all nine
    keys are present on each; a provider failure nulls every key but ``version`` and
    ``status``. The reference is the snapshot's price stamped with ``now``, both or
    neither, and only for a finite positive price.
    """
    if status == "provider_failure":
        return {
            "version": ENVELOPE_VERSION,
            "status": status,
            "reason": None,
            "prose": None,
            "regime": None,
            "bound_values": None,
            "reference_price": None,
            "reference_at": None,
            "target": None,
        }
    price = _dig(_snapshot(inputs_json), ("price",))
    valid = (
        now is not None
        and isinstance(price, (int, float))
        and math.isfinite(price)
        and price > 0
    )
    return {
        "version": ENVELOPE_VERSION,
        "status": status,
        "reason": reason,
        "prose": prose,
        "regime": directive.regime,
        "bound_values": dict(bound),
        "reference_price": price if valid else None,
        "reference_at": now.isoformat() if valid else None,
        "target": {
            "measure": "mid_price_direction",
            "horizons_minutes": [30, 60],
            "expected": _EXPECTED_DIRECTION.get(directive.bias),
            "stratum": "neutral" if directive.bias == "NEUTRAL" else "directional",
            "ties": "own_outcome",
            "reference_source": "directive_input_price",
        },
    }

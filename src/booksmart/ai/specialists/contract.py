"""Uniform specialist output contract — the SINGLE parser shared by the eval
harness (``scripts/specialist_scenarios.py``) and the runtime.

This module owns:
  * the contract regexes + ``parse_specialist`` (promoted out of the eval script,
    which re-imports them so there is exactly ONE parser, no duplication);
  * the ``Finding`` model — a frozen dataclass extended with ``primary_level`` /
    ``primary_level_role`` (the 0.5 shared-level contract extension, required by
    the fusion 1.5-weight math);
  * ``STATE_ENUMS`` — the per-key STATE vocabulary, transcribed from each spec's
    output contract;
  * ``parse_finding(key, text) -> Finding | None`` — None on empty/degenerate
    output; an out-of-enum STATE for the key is treated as degenerate.

The legacy ``parse_specialist`` shape (``dict`` with ``well_formed``) is kept
byte-compatible for the eval harness; ``parse_finding`` is the typed runtime API.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# ── Contract regexes (promoted verbatim from scripts/specialist_scenarios.py) ──
_SPECIALIST_LABEL_RE = re.compile(r"^\s*SPECIALIST\s*:\s*([A-Za-z_]+)", re.IGNORECASE | re.MULTILINE)
_BIAS_RE = re.compile(r"CURRENT_BIAS\s*:\s*(LONG|SHORT|NEUTRAL)", re.IGNORECASE)
_STATE_RE = re.compile(r"\bSTATE\s*:\s*([A-Z_]+)", re.IGNORECASE)
_TRAJ_RE = re.compile(
    r"TRAJECTORY\s*:\s*(STRENGTHENING|FADING|REVERSED|STABLE|CHOPPY)", re.IGNORECASE
)
_CONF_RE = re.compile(r"CONFIDENCE\s*:\s*([01]?\.\d+|[01](?:\.0+)?)", re.IGNORECASE)
_REPORT_RE = re.compile(r"===\s*REPORT\s*===(.+)", re.IGNORECASE | re.DOTALL)
_ONE_LINE_RE = re.compile(r"ONE_LINE\s*:\s*(.+)", re.IGNORECASE)

# Contract EXTENSION (0.4 / 0.5) — optional shared-level fields. PRIMARY_LEVEL is a
# float (price); PRIMARY_LEVEL_ROLE is SUPPORT|RESISTANCE. Either may be absent or
# literal ``null``/``none``/``n/a`` ⇒ parsed as None. Required by the VP↔book 1.5
# co-location weight (fusion); harmless when a key never emits them.
_PRIMARY_LEVEL_RE = re.compile(
    r"PRIMARY_LEVEL\s*:\s*(null|none|n/?a|[-+]?\d+(?:\.\d+)?)", re.IGNORECASE
)
_PRIMARY_LEVEL_ROLE_RE = re.compile(
    r"PRIMARY_LEVEL_ROLE\s*:\s*(SUPPORT|RESISTANCE|null|none|n/?a)", re.IGNORECASE
)

# Exported so tests/tools can introspect the contract surface.
CONTRACT_REGEXES: dict[str, re.Pattern[str]] = {
    "bias": _BIAS_RE,
    "state": _STATE_RE,
    "trajectory": _TRAJ_RE,
    "confidence": _CONF_RE,
    "report": _REPORT_RE,
    "one_line": _ONE_LINE_RE,
    "primary_level": _PRIMARY_LEVEL_RE,
    "primary_level_role": _PRIMARY_LEVEL_ROLE_RE,
}

_NULL_TOKENS = {"null", "none", "na", "n/a"}


def parse_specialist(text: str) -> dict:
    """Extract the structured header fields + the free-form report body.

    Legacy dict shape kept byte-compatible with the eval harness: keys
    ``bias/state/trajectory/confidence/report/well_formed``. ``well_formed`` is
    True iff bias, state and trajectory are all present.
    """
    out = {"bias": None, "state": None, "trajectory": None,
           "confidence": None, "report": None, "well_formed": False}
    bm = _BIAS_RE.search(text)
    sm = _STATE_RE.search(text)
    tm = _TRAJ_RE.search(text)
    cm = _CONF_RE.search(text)
    rm = _REPORT_RE.search(text)
    if bm:
        out["bias"] = bm.group(1).upper()
    if sm:
        out["state"] = sm.group(1).upper()
    if tm:
        out["trajectory"] = tm.group(1).upper()
    if cm:
        try:
            out["confidence"] = float(cm.group(1))
        except ValueError:
            pass
    if rm:
        out["report"] = rm.group(1).strip()
    out["well_formed"] = all(out[k] is not None for k in ("bias", "state", "trajectory"))
    return out


# ── STATE enums (one per specialist key; transcribed from each spec contract) ──
# liquidity owns the absorption sub-stream → its enum is the liquidity contract's
# CONTINUATION/ABSORPTION_WALL/BREAKOUT/TWO_SIDED. There is no standalone
# absorption key.
STATE_ENUMS: dict[str, frozenset[str]] = {
    "svi": frozenset(
        {"TRENDING_LONG", "TRENDING_SHORT", "DRIFT_LONG", "DRIFT_SHORT",
         "ABSORBING", "CHOPPY", "NEUTRAL"}
    ),
    "cumulative_delta": frozenset({"TRENDING", "DIVERGENT", "UNREWARDED", "BALANCED"}),
    "liquidity": frozenset({"CONTINUATION", "ABSORPTION_WALL", "BREAKOUT", "TWO_SIDED"}),
    "volume_profile": frozenset({"CONTINUATION", "REVERSAL", "BALANCE"}),
    "large_trades": frozenset(
        {"CONTINUATION", "ABSORBED", "CLIMAX", "TWO_SIDED", "NEUTRAL"}
    ),
    "options": frozenset({"CONTINUATION", "REVERSAL", "BALANCE"}),
    "candles": frozenset(
        {
            "BUYERS_HOLD_BOTH",
            "SELLERS_HOLD_BOTH",
            "CORRECTION_AGAINST_BUYERS",
            "CORRECTION_AGAINST_SELLERS",
            "PAUSE_UNDER_BUYERS",
            "PAUSE_UNDER_SELLERS",
            "BUYERS_STEPPING_IN",
            "SELLERS_STEPPING_IN",
            "NO_CONTROL",
        }
    ),
}

# Each key's NEUTRAL-equivalent STATE — the balanced / no-edge / warming member of
# its own enum, used to synthesise a typed DEFER finding when the guard fires
# (empty / loop / parse / timeout). Every value is a member of the key's STATE_ENUM.
DEFER_STATE: dict[str, str] = {
    "svi": "NEUTRAL",
    "cumulative_delta": "BALANCED",
    "liquidity": "TWO_SIDED",
    "volume_profile": "BALANCE",
    "large_trades": "NEUTRAL",
    "options": "BALANCE",
    "candles": "NO_CONTROL",
}


@dataclass(frozen=True)
class Finding:
    """A single specialist's parsed, validated session opinion.

    ``degraded`` marks a DEFER/insufficient-evidence finding (empty output,
    reasoning loop, parse failure, timeout, or out-of-enum STATE). ``raw`` keeps
    the verbatim model output for persistence/audit.
    """

    specialist_key: str
    bias: str | None
    state: str | None
    trajectory: str | None
    confidence: float | None
    one_line: str | None
    report: str | None
    primary_level: float | None
    primary_level_role: str | None
    degraded: bool
    missing_cross_inputs: tuple[str, ...]
    retry_count: int
    failure_class: str | None
    raw: str


def _parse_primary_level(text: str) -> float | None:
    m = _PRIMARY_LEVEL_RE.search(text)
    if not m:
        return None
    tok = m.group(1).strip().lower()
    if tok.replace("/", "") in _NULL_TOKENS:
        return None
    try:
        return float(tok)
    except ValueError:
        return None


def _parse_primary_level_role(text: str) -> str | None:
    m = _PRIMARY_LEVEL_ROLE_RE.search(text)
    if not m:
        return None
    tok = m.group(1).strip().upper()
    if tok.replace("/", "") in {t.upper() for t in _NULL_TOKENS}:
        return None
    return tok


def parse_finding(key: str, text: str) -> Finding | None:
    """Parse + validate one specialist's output into a typed ``Finding``.

    Returns ``None`` when the output is empty/whitespace OR degenerate — the
    contract triple (bias/state/trajectory) is incomplete, OR the STATE is not in
    the key's enum. A None return is the caller's signal to synthesise a typed
    DEFER finding (the empty/degenerate guard lives in the runtime, not here).
    """
    if key not in STATE_ENUMS:
        raise KeyError(f"unknown specialist key: {key!r}")
    if not text or not text.strip():
        return None

    # Identity guard: when the response carries a SPECIALIST: label, it MUST name
    # the requested key. Several keys share overlapping STATE enums (e.g.
    # volume_profile / options both emit CONTINUATION / REVERSAL / BALANCE), so a
    # misrouted VP response could otherwise be silently accepted as options. A
    # mismatched emitted label ⇒ degenerate (None). An ABSENT label is tolerated —
    # the STATE-enum check below remains the backstop and not every contract sample
    # emits the label.
    label_m = _SPECIALIST_LABEL_RE.search(text)
    if label_m is not None and label_m.group(1).strip().lower() != key.lower():
        return None

    p = parse_specialist(text)
    if not p["well_formed"]:
        return None

    state = p["state"]
    if state not in STATE_ENUMS[key]:
        # Out-of-enum STATE ⇒ degenerate (the model emitted a token this key
        # cannot legitimately produce).
        return None

    one_m = _ONE_LINE_RE.search(text)
    one_line = one_m.group(1).strip() if one_m else None

    return Finding(
        specialist_key=key,
        bias=p["bias"],
        state=state,
        trajectory=p["trajectory"],
        confidence=p["confidence"],
        one_line=one_line,
        report=p["report"],
        primary_level=_parse_primary_level(text),
        primary_level_role=_parse_primary_level_role(text),
        degraded=False,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=None,
        raw=text,
    )

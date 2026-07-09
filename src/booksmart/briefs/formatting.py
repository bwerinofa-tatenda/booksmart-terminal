"""Formatting and metadata helpers for market briefs."""

from __future__ import annotations

import re
from datetime import date, datetime, timezone

# Matches the machine-readable Contract-1 header the canonical brief emits
# before its five markdown sections. Mirrors
# ``signals.bias_tracker._DIRECTIVE_BLOCK_RE`` (DOTALL + IGNORECASE) so the
# block the signal pipeline parses is the same block the digest strips.
_DIRECTIVE_BLOCK_RE = re.compile(
    r"<brief_directive>.*?</brief_directive>\s*",
    flags=re.DOTALL | re.IGNORECASE,
)


def resolve_brief_session(
    label: str | None,
    *,
    default_session: str | None = None,
) -> str | None:
    """Resolve the canonical session for a brief label.

    ``WEEKLY`` maps to ``NEW_YORK``; every other label (``DAILY`` / ``ON_DEMAND``
    / ``MANUAL`` / missing) falls back to *default_session*.
    """
    if not label:
        return default_session
    if label.strip().upper() == "WEEKLY":
        return "NEW_YORK"
    return default_session


def prepend_market_brief_prefix(
    content: str,
    *,
    generated_at: datetime,
    label: str,
    is_catch_up: bool = False,
    is_refresh: bool = False,
) -> str:
    """Prepend ``DD/MM/YY: LABEL`` to a market brief body.

    ``is_catch_up`` marks briefs recovered after a missed run; ``is_refresh``
    marks mid-cycle canonical regenerations (bias flip / staleness). The
    catch-up marker wins when both are set.
    """
    normalized_label = label.strip().upper() or "UNKNOWN"
    date_label = generated_at.astimezone(timezone.utc).strftime("%d/%m/%y")
    base_prefix = f"{date_label}: {normalized_label}"
    if is_catch_up:
        prefix = f"CATCH-UP - {base_prefix}"
    elif is_refresh:
        prefix = f"REFRESH - {base_prefix}"
    else:
        prefix = base_prefix
    return _prepend_prefix(content, prefix)


def prepend_weekly_brief_prefix(content: str, *, week_start: date, week_end: date) -> str:
    """Prepend ``WEEKLY BRIEF: DD/MM/YY - DD/MM/YY`` to a weekly brief body."""
    prefix = f"WEEKLY BRIEF: {week_start.strftime('%d/%m/%y')} - {week_end.strftime('%d/%m/%y')}"
    return _prepend_prefix(content, prefix)


def compress_brief_to_digest(canonical_text: str) -> str:
    """Compress the canonical long-form brief into the human Telegram digest.

    Deterministic and pure: removes the machine-readable
    ``<brief_directive>...</brief_directive>`` header (Contract 1) — including
    any whitespace it leaves behind — and returns the remaining five-section
    markdown unchanged. The directive stays only in the orchestrator cache for
    the signal pipeline; the digest is the human artifact.
    """
    if not canonical_text:
        return ""
    return _DIRECTIVE_BLOCK_RE.sub("", canonical_text).strip()


def _prepend_prefix(content: str, prefix: str) -> str:
    body = content.strip()
    if not body:
        return prefix
    if body.startswith(prefix):
        return body
    return f"{prefix}\n\n{body}"

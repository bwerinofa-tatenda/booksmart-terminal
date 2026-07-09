"""Replay runner — re-invoke the signal stage against historical context.

Reconstructs the prompt from a saved context dict, sends it through a
provider, and parses the response using the same parser as the live
orchestrator.  **Read-only** — never writes to SQLite.

Default mode uses ``StubReplayProvider`` (no network).  Set env var
``RUN_REPLAY_LIVE=1`` to use a real provider.
"""

from __future__ import annotations

import os
import re
import time
from typing import Any, Protocol

from booksmart.ai.prompt_builder import PromptBuilder


# ---------------------------------------------------------------------------
# Regex copies from orchestrator — kept in sync via tests
# ---------------------------------------------------------------------------

_SIGNAL_TYPE_RE = re.compile(
    r"^\s*SIGNAL\s+TYPE\s*:\s*(LONG|SHORT|NO\s+SIGNAL)\b",
    flags=re.IGNORECASE | re.MULTILINE,
)
_CONFIDENCE_RE = re.compile(
    r"^\s*CONFIDENCE\s*:\s*(HIGH|MEDIUM|LOW)\b",
    flags=re.IGNORECASE | re.MULTILINE,
)
_FAILED_GATE_RE = re.compile(
    r"^\s*NO\s+SIGNAL\s*:\s*"
    r"(GATE_(?:1|2|3|4b|4|5|6|7|8)|PERSISTENCE|GATE_UNKNOWN)"
    r"(\s*\+\s*(?:GATE_(?:1|2|3|4b|4|5|6|7|8)|PERSISTENCE))*"
    r"\s*[—\-:]\s*",
    flags=re.IGNORECASE | re.MULTILINE,
)


# ---------------------------------------------------------------------------
# Provider protocol + stub
# ---------------------------------------------------------------------------

class ReplayProvider(Protocol):
    """Minimal interface for a provider usable by the replay runner."""

    def generate(self, system: str, user: str) -> str: ...


class StubReplayProvider:
    """Deterministic stub that returns a canned NO_SIGNAL response.

    Pass ``responses`` to override per-index behaviour.
    """

    def __init__(self, responses: list[str] | None = None) -> None:
        self._responses = responses or []
        self._call_count = 0

    def generate(self, system: str, user: str) -> str:
        idx = self._call_count
        self._call_count += 1
        if idx < len(self._responses):
            return self._responses[idx]
        return (
            "SIGNAL TYPE: NO SIGNAL\n"
            "CONFIDENCE: LOW\n"
            "NO SIGNAL: GATE_3 — insufficient confirming frameworks\n"
        )


# ---------------------------------------------------------------------------
# Core replay logic
# ---------------------------------------------------------------------------

def _parse_replay_response(text: str) -> dict[str, Any]:
    """Parse a replayed AI response into outcome fields.

    Mirrors ``AIOrchestrator._parse_signal_response`` logic.
    """
    signal_type = "NO_SIGNAL"
    confidence = "LOW"
    failed_gate: str | None = None

    type_match = _SIGNAL_TYPE_RE.search(text)
    if type_match is not None:
        signal_type = type_match.group(1).upper().replace(" ", "_")

    conf_match = _CONFIDENCE_RE.search(text)
    if conf_match is not None:
        confidence = conf_match.group(1).upper()

    if signal_type == "NO_SIGNAL":
        gate_match = _FAILED_GATE_RE.search(text)
        if gate_match is not None:
            prefix = gate_match.group(0)
            tokens = re.findall(
                r"GATE_(?:1|2|3|4b|4|5|6|7|8)|PERSISTENCE|GATE_UNKNOWN",
                prefix,
                flags=re.IGNORECASE,
            )
            normalised = []
            for t in tokens:
                upper = t.upper()
                normalised.append("GATE_4b" if upper == "GATE_4B" else upper)
            if normalised:
                failed_gate = "+".join(normalised)

    return {
        "replay_signal_type": signal_type,
        "replay_confidence": confidence,
        "replay_failed_gate": failed_gate,
        "replay_outcome": "NO_SIGNAL" if signal_type == "NO_SIGNAL" else "EMITTED",
        "replay_raw": text,
    }


def replay_one(
    attempt: dict[str, Any],
    prompt_builder: PromptBuilder,
    provider: ReplayProvider,
) -> dict[str, Any]:
    """Replay a single attempt and return merged original + replay fields."""
    context = attempt.get("context") or {}

    macro_brief = context.get("macro_brief", "")
    uoa_context = context.get("uoa_context", "")

    system, user = prompt_builder.build_signal_prompt(
        context, macro_brief=macro_brief, uoa_context=uoa_context
    )

    t0 = time.monotonic()
    raw_response = provider.generate(system, user)
    latency_ms = int((time.monotonic() - t0) * 1000)

    parsed = _parse_replay_response(raw_response)
    parsed["replay_latency_ms"] = latency_ms

    return {
        "id": attempt.get("id"),
        "instrument": attempt.get("instrument"),
        "killzone": attempt.get("killzone"),
        "original_outcome": attempt.get("outcome"),
        "original_failed_gate": attempt.get("failed_gate"),
        **parsed,
    }


def is_live_mode() -> bool:
    """Check whether live replay is enabled via environment variable."""
    return os.environ.get("RUN_REPLAY_LIVE", "").strip() in ("1", "true", "yes")

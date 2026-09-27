"""Validate a model narrative against the mech directive before any substitution.

Values and state claims are checked mechanically; contradiction only where a lean is declared.
Interpretation is not enforceable at all, ever, and nothing here pretends to check it.
"""

import re
from collections.abc import Mapping
from dataclasses import dataclass

from booksmart.ai.mech_directive import MechDirective

_DIRECTIVE_DELIMITER = re.compile(r"<\s*/?\s*brief_directive", re.IGNORECASE)
PLACEHOLDER = re.compile(r"\[\[([^\[\]]*)\]\]")


@dataclass(frozen=True)
class NarrativeResult:
    regime: str
    lean: str
    prose: str


@dataclass(frozen=True)
class Verdict:
    accepted: bool
    reason: str = ""


def validate(result: NarrativeResult, directive: MechDirective, bound: Mapping[str, str]) -> Verdict:
    """Accept or reject ``result`` without modifying it; the first failing check names the reason."""
    prose = result.prose
    if _DIRECTIVE_DELIMITER.search(prose):
        return Verdict(False, "directive_delimiter")
    # The gate is on digits the MODEL wrote. A bound token's own name may carry one
    # (alt2_activation, trend_30m), so the tokens come out before the scan (D586).
    if any(ch.isnumeric() for ch in PLACEHOLDER.sub("", prose)):
        return Verdict(False, "numeral")
    for name in PLACEHOLDER.findall(prose):
        if name not in bound:
            return Verdict(False, f"unknown_placeholder:{name}")
    if result.regime != directive.regime:
        return Verdict(False, "regime_mismatch")
    if result.lean not in ("neutral", directive.bias.lower()):
        return Verdict(False, "lean_contradicts_bias")
    return Verdict(True)

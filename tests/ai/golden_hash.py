"""Failure messages for the two prompt byte-identity gates.

Neither gate stores golden TEXT, only a hash and a length. The renders embed
files this repository already tracks under `skills/` and `config/templates/`, so
a stored copy would be a derived duplicate of them and a diff is deliberately not
available. What a failure can still say is which surface moved, by how far, and
where the re-pin procedure lives.

Pinned by tests/ai/test_golden_hash.py.
"""

from __future__ import annotations

import hashlib
from typing import NamedTuple

PROVENANCE = "docs/prompt-hash-provenance.md"

_SHORT_CIRCUIT = (
    "Compute the hashes that did NOT move by hand: a failing assert "
    "short-circuits the one below it, so a second surface that moved is "
    "hiding inside this failure."
)


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class Golden(NamedTuple):
    """A pinned render: its SHA-256 over UTF-8, and its length in characters."""

    sha: str
    chars: int


def _size_of(rendered: str, pin: Golden) -> str:
    delta = len(rendered) - pin.chars
    if delta == 0:
        return f"{len(rendered)} chars, same length"
    return f"{len(rendered)} chars, {delta:+d}"


def assert_golden(rendered: str, pin: Golden, subject: str) -> None:
    """Pin `rendered` against `pin`, naming `subject` and the move on failure."""
    actual = sha(rendered)

    if actual == pin.sha:
        if len(rendered) != pin.chars:
            raise AssertionError(
                f"{subject}: the pin is inconsistent with itself. Its hash matches "
                f"this render and its length does not ({pin.chars} pinned against "
                f"{len(rendered)} rendered), so the last re-pin updated one and not "
                f"the other. Fix the length: it is what the next real failure "
                f"reports, and it would report it wrongly.\n"
                f"Record: {PROVENANCE}."
            )
        return

    raise AssertionError(
        f"{subject} moved.\n"
        f"  expected  {pin.sha}  {pin.chars} chars\n"
        f"  actual    {actual}  {_size_of(rendered, pin)}\n"
        f"Re-pin the constant, then append a dated entry to {PROVENANCE} saying "
        f"which hashes moved, which did not, and why that split is the check that "
        f"the commit did what it claims.\n"
        f"{_SHORT_CIRCUIT}"
    )

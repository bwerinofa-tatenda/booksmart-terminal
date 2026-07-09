"""Phase 0.2 — the 7-key roster + label-collision guard.

Absorption is merged into liquidity (no standalone key). Asserts the roster is
exactly 7 keys, every key emits a UNIQUE ``SPECIALIST:`` contract label (the
absorption↔liquidity collision is structurally impossible), and the liquidity
prompt body carries the absorption sub-stream.
"""

from __future__ import annotations

from booksmart.ai.specialists import (
    SPECIALISTS,
    load_specialist_prompt,
    specialist_label,
)

_EXPECTED = {
    "svi",
    "cumulative_delta",
    "buysell_program",
    "liquidity",
    "volume_profile",
    "large_trades",
    "options",
}


def test_exactly_seven_keys():
    assert len(SPECIALISTS) == 7
    assert set(SPECIALISTS) == _EXPECTED
    assert len(set(SPECIALISTS)) == 7  # no dup keys


def test_no_standalone_absorption_key():
    assert "absorption" not in SPECIALISTS


def test_labels_are_unique():
    labels = [specialist_label(k) for k in SPECIALISTS]
    assert len(set(labels)) == len(labels), f"label collision: {labels}"


def test_each_prompt_emits_its_own_label_uniquely():
    """No two keys' shipped prompts emit the same ``SPECIALIST:`` line."""
    emitted: dict[str, str] = {}
    for key in SPECIALISTS:
        text = load_specialist_prompt(key)
        line = f"SPECIALIST: {specialist_label(key)}"
        assert line in text, f"{key}: prompt missing its own label line {line!r}"
        assert key not in emitted
        emitted[key] = specialist_label(key)
    assert len(set(emitted.values())) == 7


def test_liquidity_owns_absorption_substream():
    text = load_specialist_prompt("liquidity")
    assert "SPECIALIST: liquidity" in text
    assert "ABSORPTION-AT-LEVELS SUB-STREAM" in text

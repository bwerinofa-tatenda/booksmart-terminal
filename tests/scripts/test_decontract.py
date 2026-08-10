"""Tests for scripts/decontract.py, the manual contraction expander.

The script rewrites reader-facing prose in place, so the failure that costs most is a silent
wrong rewrite rather than a crash. Every case below is a way the expansion can be wrong while
still producing plausible English:

- a possessive expanded as a verb ("the trader's stop" becoming "the trader is stop"),
- an ambiguous form guessed at instead of reported,
- the wrong occurrence rewritten when one line carries the same surface form twice with
  different verdicts,
- a contraction inside code treated as prose.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "decontract.py"
_spec = importlib.util.spec_from_file_location("decontract", _SCRIPT)
decontract = importlib.util.module_from_spec(_spec)
sys.modules["decontract"] = decontract
_spec.loader.exec_module(decontract)


def expand(text, skip=frozenset()):
    return decontract.apply_hits(text, decontract.find_hits(text), skip)


def test_possessives_are_never_expanded():
    text = "The trader's stop and the firm's floor and Alpha's page.\n"
    assert expand(text) == text


def test_regular_and_irregular_forms_expand():
    text = "It doesn't hold, you won't pass, and it can't be sized.\n"
    assert expand(text) == "It does not hold, you will not pass, and it cannot be sized.\n"


def test_leading_capital_survives():
    assert expand("Don't stop.\n") == "Do not stop.\n"
    assert expand("That's the floor.\n") == "That is the floor.\n"
    # The irregulars are the only forms that route through _match_case.
    assert expand("Won't pass. Can't size.\n") == "Will not pass. Cannot size.\n"


def test_apostrophe_d_is_reported_not_guessed():
    text = "You'd have breached and they'd already sized.\n"
    assert expand(text) == text
    kinds = {h[2] for h in decontract.find_hits(text)}
    assert kinds == {"AMBIGUOUS"}


def test_apostrophe_s_before_a_participle_is_reported_not_guessed():
    """'it's been' is 'it has been'. Expanding it to 'it is been' is the whole risk."""
    text = "It's been quiet.\n"
    assert expand(text) == text


def test_same_surface_twice_on_one_line_rewrites_the_right_one():
    """The ambiguous 'it's' must survive while the plain one beside it expands."""
    out = expand("Quiet: it's been dull and it's cold.\n")
    assert out == "Quiet: it's been dull and it is cold.\n"


def test_code_spans_and_fences_are_left_alone():
    text = "Run `it's` now.\n\n```\nit doesn't matter\n```\n\nIt doesn't matter.\n"
    out = expand(text)
    assert "`it's`" in out
    assert "it doesn't matter\n```" in out
    assert out.endswith("It does not matter.\n")


def test_except_numbers_skip_that_hit_only():
    text = "Both: it's here and it's there.\n"
    assert expand(text, skip={1}) == "Both: it's here and it is there.\n"
    assert expand(text, skip={2}) == "Both: it is here and it's there.\n"


def test_hits_are_ordered_by_line_then_column():
    """--except takes hit numbers, so the numbering must follow the page, not the regex order.

    The forms below are found by three different patterns, so a sort on the line alone leaves
    them in the order the patterns happened to run.
    """
    hits = decontract.find_hits("It's here, you're sized, and it doesn't hold.\n")
    assert [h[3] for h in hits] == ["It's", "you're", "doesn't"]

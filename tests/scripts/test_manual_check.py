"""Tests for the number-word scanner in scripts/manual_check.py.

Figure drift is the only mechanical guard the manual revision has against a voice sweep
inventing, altering or dropping a figure. Half of that guard is a digit diff and the other
half is this word list, because "two fifths of the daily limit" carries no digits at all.

The failure that costs most is therefore silence: a word the manual uses that the scanner
does not know is a figure the guard cannot see move. Every case below is a token taken from
the manual's own text.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "manual_check.py"
_spec = importlib.util.spec_from_file_location("manual_check", _SCRIPT)
manual_check = importlib.util.module_from_spec(_spec)
sys.modules["manual_check"] = manual_check
_spec.loader.exec_module(manual_check)


def scan(text):
    return [m.lower() for m in manual_check.WORD.findall(text)]


def test_the_manuals_core_sizing_fraction_is_scanned():
    """Chapter 7's rule. Both halves must be visible or the guard cannot see the rule change."""
    assert scan("Size the opener at two fifths of it.") == ["two", "fifths"]


@pytest.mark.parametrize(
    "word",
    "halves quarters thirds fifths sixths sevenths eighths tenths hundredths thirtieths".split(),
)
def test_plural_fractions_are_scanned(word):
    """Every one of these appears in the manual; 'fifths' appears seventy five times."""
    assert scan(f"about three {word} of the limit") == ["three", word]


@pytest.mark.parametrize(
    "word",
    ("third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth "
     "thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth "
     "twentieth thirtieth hundredth").split(),
)
def test_the_ordinal_sequence_has_no_holes(word):
    """A hole in the sequence is the defect itself: 'sixth' and 'eighth' were known, 'seventh'
    was not, and chapter 7's losing-run table has a row reading 'about a seventh'."""
    assert scan(f"about a {word}") == [word]


@pytest.mark.parametrize("word", ["twice", "double", "dozen"])
def test_multiplier_words_are_scanned(word):
    """Chapter 2 turns on 'exactly twice the daily limit'."""
    assert scan(f"it is {word} the daily limit") == [word]


def test_first_and_second_stay_out():
    """Excluded deliberately, not by oversight. Both are overwhelmingly used as sequence
    markers rather than counts, and including them would put noise in every chapter's diff,
    which is how a guard stops being read."""
    assert scan("The first thing to do, and the second, is to wait a second.") == []


def test_word_boundaries_hold():
    """A number word inside a longer word is not a figure."""
    assert scan("Someone acting on their own behalf is not a tenderly held tenth.") == ["tenth"]


def test_the_third_party_scan_catches_a_real_reference():
    """The reason the scan exists. The manual addresses a reader, so a sentence that
    reaches past the reader to the person who built the system does not belong in it."""
    hits = manual_check.prohibitions("Ask the operator which figure the dashboard shows.")
    assert any(h.startswith("THIRD PARTY") for h in hits)


def test_a_book_title_is_not_a_third_party_reference():
    """Chapters 14 and B2 take their epigraph from Reminiscences of a Stock Operator, so
    the word appears in an attribution line. A citation is not an instruction to go and
    ask somebody, and a gate that cries wolf on two chapters stops being read on all of
    them."""
    text = "> Edwin Lefevre, *Reminiscences of a Stock Operator* (1923)\n"
    assert not any(h.startswith("THIRD PARTY") for h in manual_check.prohibitions(text))


def test_the_title_exemption_does_not_swallow_the_surrounding_text():
    """The exemption is for the title, not for any line that happens to contain it."""
    text = "> Edwin Lefevre, *Reminiscences of a Stock Operator* (1923)\nAsk the operator.\n"
    assert any(h.startswith("THIRD PARTY") for h in manual_check.prohibitions(text))

"""The failure message of the prompt byte-identity gates is itself a contract.

A gate that fails with two hex strings tells the reader that something moved and
never what, which is the failure `assert_golden` exists to fix. So the message is
pinned here rather than left to whoever next reads a red build.

No golden TEXT is stored by either gate, only a hash and a length, so a diff is
not available and is not what these arms ask for. What they ask for is the four
things a reader needs before opening a file: which surface moved, the two hashes,
how far it moved, and where to re-pin it.
"""

from __future__ import annotations

import pytest

from ai.golden_hash import Golden, assert_golden, sha

_TEXT = "the rendered system prompt, whatever it happens to be today"
_PIN = Golden(sha(_TEXT), len(_TEXT))


def _message(rendered: str, pin: Golden = _PIN, subject: str = "BRIEF_SYS") -> str:
    with pytest.raises(AssertionError) as excinfo:
        assert_golden(rendered, pin, subject)
    return str(excinfo.value)


def test_an_unmoved_render_passes_and_returns_nothing():
    assert assert_golden(_TEXT, _PIN, "BRIEF_SYS") is None


def test_a_moved_render_raises_and_names_the_surface():
    message = _message(_TEXT + " plus a word")
    assert "BRIEF_SYS" in message, (
        f"the message names no surface, so a reader cannot tell which of the four "
        f"pinned renders moved: {message!r}"
    )


def test_the_message_carries_both_hashes_in_full():
    moved = _TEXT + " plus a word"
    message = _message(moved)

    assert _PIN.sha in message, "the expected hash is missing, so the pin cannot be located"
    assert sha(moved) in message, (
        "the actual hash is missing, so the reader cannot re-pin without "
        "recomputing it by hand"
    )


def test_the_message_reports_the_size_move_with_a_sign():
    grown = _message(_TEXT + "1234")
    assert "+4" in grown, f"a render that grew by 4 does not say so: {grown!r}"

    shrunk = _message(_TEXT[:-10])
    assert "-10" in shrunk, f"a render that shrank by 10 does not say so: {shrunk!r}"


def test_a_move_that_keeps_the_length_says_so_rather_than_reporting_zero():
    """The one case where a length delta actively misleads.

    A substitution of equal length moves the bytes and not the count, and `+0`
    reads as "nothing changed" to someone skimming a red build.
    """
    swapped = _TEXT.replace("today", "toady")
    message = _message(swapped)

    assert len(swapped) == len(_TEXT), "the arm's own premise: this edit changes no length"
    assert "same length" in message, (
        f"an equal-length move reports a delta a reader will misread as no move: {message!r}"
    )


def test_the_message_points_at_the_provenance_record():
    message = _message(_TEXT + " plus a word")
    assert "docs/prompt-hash-provenance.md" in message, (
        "the re-pin procedure is unreachable from the failure, so the reader "
        "guesses at which constant to overwrite"
    )


def test_the_message_warns_that_a_neighbouring_hash_may_be_hiding():
    """The short-circuit trap the provenance file opens with.

    Four asserts run in sequence, so the first failure hides the rest, and a
    surface that moved when it should not have is invisible until the re-pin.
    """
    message = _message(_TEXT + " plus a word")
    assert "by hand" in message, (
        f"nothing warns the reader that the asserts below this one never ran: {message!r}"
    )


def test_a_pin_whose_length_contradicts_its_hash_is_refused():
    """A re-pin that updates the sha and forgets the chars is otherwise silent.

    It passes here and prints a wrong delta at the next real failure, which is
    the one moment the number is read.
    """
    stale = Golden(_PIN.sha, _PIN.chars + 99)

    with pytest.raises(AssertionError, match="pin is inconsistent"):
        assert_golden(_TEXT, stale, "BRIEF_SYS")

"""`_construction_gate_rows` on its failure and skip paths.

Measured 2026-08-20 under full-suite branch coverage: 9 dark of 24 arms. Every H6, H8 and
H10 path other than PASS was unobserved by the whole repo, along with H7's FAIL arm and
H9's SKIPPED arm. The function is pure and sits on the live emission path, mapping the
construction adapter's primitive statuses onto the Plan-1 gate cells that `decide_emission`
then scores, so a wrong cell is a wrong emission decision.

EVERY EXPECTATION BELOW COMES FROM THE BUILD SHEET, NOT FROM THE FUNCTION

`tasks/archetype-construction-build-sheet.md` lines 276-281 are the gate table, and line
267 is the H7 rule. Deriving the expectations from the implementation instead would encode
whatever it does today as correct, which is the specific failure
`scripts/report_dark_branches.py` records from its 2026-07-26 run.

The two conventions that are easy to get backwards, both from the function's contract in
its own docstring ("cell values are PASS/FAIL/a preserved SKIP token; reasons carries the
failure code for FAILing rows only"):

  - H7 PRESERVES its skip token, so an unavailable-geometry row reads
    `SKIPPED_NO_VOID_GEOMETRY` in the cell. Build sheet line 267 is explicit that this is
    "not an invented PASS or FAIL". H6, H8 and H10 write the bare literal "SKIPPED".
  - `NO_VOID` is a PASS. There being no low-volume nodes at all is the clean case, not an
    absence to skip.
"""

from __future__ import annotations

import pytest

from booksmart.signals.construction import ConstructionAssessment
from booksmart.signals.emission import _construction_gate_rows

# Build sheet line 279: four distinct H9 codes, all of them failures.
_H9_CODES = (
    "H9_TARGET_UNSOURCED",
    "H9_TARGET_NOT_FRONT_RUN",
    "H9_DUPLICATE_MAGNET",
    "H9_RANKING_UNAVAILABLE",
)


def _assessment(**over) -> ConstructionAssessment:
    """An all-PASS assessment, so each test moves exactly one status."""
    base = {
        "menu_status": "PASS",
        "recipe_status": "PASS",
        "selected_recipe_id": "S3_TRAP_REVERSAL",
        "selected_direction": "LONG",
        "selected_anchor": 100.0,
        "stop_status": "PASS",
        "stop_boundary": 94.8,
        "void_status": "NO_VOID",
        "stop_hunt_status": "PASS",
        "target_status": "PASS",
        "t1_status": "PASS",
        "story_magnet_status": "PASS",
        # target_count 3 clears the ladder at every tier (build sheet line 281), so H11
        # stays PASS and cannot contaminate the row under test.
        "target_count": 3,
        "risk_ticks": 50.0,
        "low_stop_too_wide": False,
    }
    base.update(over)
    return ConstructionAssessment(**base)


def _rows(**over):
    return _construction_gate_rows(_assessment(**over), "MEDIUM")


def test_all_pass_baseline():
    """The positive control, and it is written to be falsifiable.

    It names every gate the function is required to emit rather than asserting that the
    ones it happens to emit are PASS, so a gate silently dropped from the mapping fails
    here instead of passing by absence.
    """
    gates, reasons = _rows()
    assert set(gates) == {"H5", "H6", "H7", "H8", "H9", "H10", "H11"}
    assert set(gates.values()) == {"PASS"}
    assert reasons == {}


# ── H6 STOP_ANCHOR (build sheet line 276) ────────────────────────────────────


def test_h6_fail_is_reported_with_its_code():
    gates, reasons = _rows(stop_status="H6_STOP_NOT_BEHIND_ANCHOR")
    assert gates["H6"] == "FAIL"
    assert reasons["H6"] == "H6_STOP_NOT_BEHIND_ANCHOR"


def test_h6_skipped_carries_no_reason():
    gates, reasons = _rows(stop_status="SKIPPED")
    assert gates["H6"] == "SKIPPED"
    assert "H6" not in reasons


# ── H7 STOP_VOID (build sheet lines 267, 277) ────────────────────────────────


def test_h7_inside_void_fails():
    gates, reasons = _rows(void_status="H7_STOP_INSIDE_VOID")
    assert gates["H7"] == "FAIL"
    assert reasons["H7"] == "H7_STOP_INSIDE_VOID"


@pytest.mark.parametrize("clean", ["NO_VOID", "PASS"])
def test_h7_no_void_and_pass_both_clear(clean):
    """Line 267: no LVNs at all is a PASS, not a skip."""
    gates, reasons = _rows(void_status=clean)
    assert gates["H7"] == "PASS"
    assert "H7" not in reasons


@pytest.mark.parametrize("skip", ["SKIPPED_NO_VOID_GEOMETRY", "SKIPPED"])
def test_h7_preserves_its_skip_token(skip):
    """Line 267 forbids inventing a PASS or FAIL when geometry is unavailable."""
    gates, reasons = _rows(void_status=skip)
    assert gates["H7"] == skip
    assert "H7" not in reasons


# ── H8 STOP_HUNT (build sheet line 278) ──────────────────────────────────────


def test_h8_magnet_fails():
    gates, reasons = _rows(stop_hunt_status="H8_STOP_HUNT_MAGNET")
    assert gates["H8"] == "FAIL"
    assert reasons["H8"] == "H8_STOP_HUNT_MAGNET"


def test_h8_skipped_carries_no_reason():
    gates, reasons = _rows(stop_hunt_status="SKIPPED")
    assert gates["H8"] == "SKIPPED"
    assert "H8" not in reasons


# ── H9 TARGET_SOURCED (build sheet line 279) ─────────────────────────────────


@pytest.mark.parametrize("code", _H9_CODES)
def test_h9_every_documented_code_fails(code):
    gates, reasons = _rows(target_status=code)
    assert gates["H9"] == "FAIL"
    assert reasons["H9"] == code


def test_h9_skipped_is_not_a_failure():
    gates, reasons = _rows(target_status="SKIPPED")
    assert gates["H9"] == "SKIPPED"
    assert "H9" not in reasons


# ── H10 T1_QUALIFIED (build sheet line 280) ──────────────────────────────────


def test_h10_too_near_fails():
    gates, reasons = _rows(t1_status="H10_T1_TOO_NEAR")
    assert gates["H10"] == "FAIL"
    assert reasons["H10"] == "H10_T1_TOO_NEAR"


def test_h10_skipped_carries_no_reason():
    gates, reasons = _rows(t1_status="SKIPPED")
    assert gates["H10"] == "SKIPPED"
    assert "H10" not in reasons


# ── Cross-cutting contract ───────────────────────────────────────────────────


def test_reasons_are_exactly_the_failing_rows():
    """The docstring contract, asserted as an identity over a multi-failure row.

    Checking both directions at once is what makes this load-bearing: a reason written for
    a SKIPPED row and a reason missing from a FAIL row are different bugs, and a
    one-directional assertion catches only one of them.
    """
    gates, reasons = _rows(
        stop_status="H6_STOP_NOT_BEHIND_ANCHOR",
        void_status="SKIPPED_NO_VOID_GEOMETRY",
        stop_hunt_status="H8_STOP_HUNT_MAGNET",
        target_status="SKIPPED",
        t1_status="H10_T1_TOO_NEAR",
    )
    assert set(reasons) == {gate for gate, cell in gates.items() if cell == "FAIL"}
    assert set(reasons) == {"H6", "H8", "H10"}


def test_one_failing_gate_does_not_disturb_the_others():
    """Each row is independent; a FAIL must not cascade into its neighbours."""
    gates, _ = _rows(stop_hunt_status="H8_STOP_HUNT_MAGNET")
    assert gates["H8"] == "FAIL"
    assert [gates[g] for g in ("H5", "H6", "H7", "H9", "H10", "H11")] == ["PASS"] * 6

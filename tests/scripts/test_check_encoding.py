"""Pin the mojibake gate that 1ab935cc and 63370a2 both needed and neither had.

Twice now a tracked source file has been read as cp1252 and written back as
UTF-8, replacing every non-ASCII character with a multi-character run. 63370a2
did it to mech_dimensions.py through a PowerShell mutation harness; 1ab935cc did
it to monitoring/service.py, destroying 25 em dashes, 439 box-drawing rules and
3 arrows over 37 lines, three of which are Telegram alert templates.

Every gate in place was blind to both. The damage falls in comments, docstrings
and strings nothing asserts on, so the suite stays green, ruff stays clean and
the pre-commit hook passes. The lesson written after the first incident says to
grep for one signature, A-tilde followed by f-hook, and that signature does not
occur in the second incident at all: it is the artifact of a DOUBLE round trip,
while 1ab935cc was a single one. Measured, 0 occurrences against 463 real ones.
A rule failed twice and its own check was blind to the recurrence, so this is a
gate rather than another rule.

The detector tests the mechanism rather than a signature: text that is valid
UTF-8, re-encodes cleanly to cp1252, and whose result is ALSO valid UTF-8 and
differs. A lone cp1252 byte is not a valid UTF-8 sequence, so real prose almost
never satisfies all three. Measured across 1,864 tracked files: 6 flagged, all
of them genuine, and 0 false positives.

No mojibake is written literally anywhere in this file. Every corrupt example is
built at runtime by _corrupt, which performs the real transformation. The clean
characters below are literal because they are what a clean file looks like and
the detector must pass them, but a literal mojibake example would make this file
trip the detector it is testing, which is why the recorded lesson's signature is
described in words above rather than quoted.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, _SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


check_encoding = _load("check_encoding")

EM_DASH = "—"
BOX_RULE = "─"
ARROW = "→"
EMOJI_WARN = "⚠️"
E_ACUTE = "é"
UNDEFINED_MIX = "ƒˆ‰ mixed"


def _corrupt(text: str) -> str:
    """Reproduce the failure exactly: UTF-8 bytes misread as cp1252."""
    return text.encode("utf-8").decode("cp1252")


class TestDetector:
    def test_catches_the_em_dash_form(self):
        line = _corrupt(f"# a comment {EM_DASH} with a dash")
        assert check_encoding.mojibake_lines(line) == [(1, line)]

    def test_catches_the_box_drawing_form(self):
        """The form the recorded lesson's signature is blind to, and the larger
        casualty in 1ab935cc at 439 characters against 25."""
        line = _corrupt("# " + BOX_RULE * 40)
        assert check_encoding.mojibake_lines(line) == [(1, line)]

    def test_catches_the_arrow_form(self):
        line = _corrupt(f"# state {ARROW} next")
        assert check_encoding.mojibake_lines(line) == [(1, line)]

    def test_reports_the_right_line_numbers(self):
        text = "\n".join(
            [
                "clean ascii",
                _corrupt(f"bad {EM_DASH} one"),
                "more clean ascii",
                _corrupt(f"bad {BOX_RULE} two"),
            ]
        )
        assert [n for n, _ in check_encoding.mojibake_lines(text)] == [2, 4]


class TestNoFalsePositives:
    def test_ascii_is_clean(self):
        assert check_encoding.mojibake_lines("def f(x):\n    return x + 1\n") == []

    def test_real_em_dash_is_clean(self):
        assert check_encoding.mojibake_lines(f"# a real dash {EM_DASH} here") == []

    def test_real_box_drawing_is_clean(self):
        assert check_encoding.mojibake_lines("# " + BOX_RULE * 40) == []

    def test_emoji_is_clean(self):
        """AGENTS.md and the task files carry these by operator ruling, so a gate
        that flags them is a gate nobody can commit through."""
        assert check_encoding.mojibake_lines(f"{EMOJI_WARN} a warning line") == []

    def test_accented_latin_is_clean(self):
        assert check_encoding.mojibake_lines(f"# caf{E_ACUTE} au lait") == []

    def test_undecodable_bytes_do_not_crash(self):
        """cp1252 leaves 0x81, 0x8d, 0x8f, 0x90 and 0x9d undefined, so the
        re-encode raises on some real text. That is a clean line, not an error."""
        assert check_encoding.mojibake_lines(UNDEFINED_MIX) == []


class TestPerLineScoping:
    def test_emoji_elsewhere_does_not_mask_mojibake(self):
        """The reason the detector runs per line rather than per file. A single
        character outside cp1252 makes a whole-file re-encode raise, which would
        return CLEAN for a file that is half corrupt. Real source and the task
        documents both mix the two."""
        text = "\n".join(
            [
                f"{EMOJI_WARN} a warning the whole-file check would choke on",
                _corrupt(f"# corrupted {EM_DASH} line"),
            ]
        )
        assert [n for n, _ in check_encoding.mojibake_lines(text)] == [2]


class TestBom:
    def test_gained_bom_is_flagged(self):
        assert check_encoding.gained_bom(b"\xef\xbb\xbfx = 1", b"x = 1") is True

    def test_preexisting_bom_is_not_flagged(self):
        """Two files under src/ and docker_autoheal.ps1 carry one legitimately.
        The signature is the TRANSITION, not the presence."""
        assert check_encoding.gained_bom(b"\xef\xbb\xbfx = 2", b"\xef\xbb\xbfx = 1") is False

    def test_no_bom_either_side_is_not_flagged(self):
        assert check_encoding.gained_bom(b"x = 2", b"x = 1") is False

    def test_new_file_with_bom_is_flagged(self):
        """head is None for an added file."""
        assert check_encoding.gained_bom(b"\xef\xbb\xbfx = 1", None) is True


class TestForwardOnly:
    """Six tracked files already carry mojibake and are not this gate's to fix.
    Scoping to ADDED lines is what keeps them committable, the same principle as
    scripts/vale_changed.py."""

    DIFF = "\n".join(
        [
            "diff --git a/src/x.py b/src/x.py",
            "--- a/src/x.py",
            "+++ b/src/x.py",
            "@@ -10,0 +11,2 @@",
            "+added one",
            "+added two",
            "@@ -20 +22 @@",
            "-removed line",
            "+added three",
        ]
    )

    def test_extracts_added_lines_with_numbers(self):
        got = check_encoding.added_lines_by_file(self.DIFF)
        assert got == {"src/x.py": [(11, "added one"), (12, "added two"), (22, "added three")]}

    def test_ignores_removed_lines(self):
        got = check_encoding.added_lines_by_file(self.DIFF)
        assert all("removed" not in line for _, line in got["src/x.py"])

    def test_preexisting_mojibake_on_an_untouched_line_is_not_reported(self):
        diff = "\n".join(
            [
                "diff --git a/src/y.py b/src/y.py",
                "--- a/src/y.py",
                "+++ b/src/y.py",
                "@@ -5,0 +6 @@",
                "+a clean added line",
            ]
        )
        added = check_encoding.added_lines_by_file(diff)
        findings = [
            (n, line) for n, line in added["src/y.py"] if check_encoding.mojibake_lines(line)
        ]
        assert findings == []

    def test_mojibake_on_an_added_line_is_reported(self):
        bad = _corrupt(f"# new {EM_DASH} line")
        diff = "\n".join(
            [
                "diff --git a/src/z.py b/src/z.py",
                "--- a/src/z.py",
                "+++ b/src/z.py",
                "@@ -5,0 +6 @@",
                f"+{bad}",
            ]
        )
        added = check_encoding.added_lines_by_file(diff)
        findings = [
            (n, line) for n, line in added["src/z.py"] if check_encoding.mojibake_lines(line)
        ]
        assert findings == [(6, bad)]


class TestAgainstTheRealIncident:
    """The positive control, reconstructed rather than read from git so the test
    does not depend on a sha surviving a rebase."""

    def test_a_service_py_shaped_docstring_is_caught(self):
        original = "\n".join(
            [
                '"""Monitoring service.',
                "",
                "# " + BOX_RULE * 60,
                f"Feed staleness {EM_DASH} the link is up but nothing is arriving.",
                "# " + BOX_RULE * 60,
                '"""',
                'ALERT = "FEED STALE: no data for {value:.0f}s ' + EM_DASH + ' link is up"',
            ]
        )
        assert check_encoding.mojibake_lines(original) == []
        corrupted = _corrupt(original)
        assert [n for n, _ in check_encoding.mojibake_lines(corrupted)] == [3, 4, 5, 7]

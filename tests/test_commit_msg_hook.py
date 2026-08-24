"""Pin the commit-msg gate adopted on 2026-08-12.

Each bad message below breaks exactly ONE rule, so a guard that stops firing
cannot be covered by another guard catching the same input. The positive
controls are real messages taken from this repo's history, not messages
loosened until the checker admitted them.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

_HOOK = Path(__file__).resolve().parents[1] / "scripts" / "hooks" / "commit_msg_check.py"
_spec = importlib.util.spec_from_file_location("commit_msg_check", _HOOK)
assert _spec is not None and _spec.loader is not None
commit_msg_check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(commit_msg_check)
check = commit_msg_check.check


# 4e1886f, written to the rule and committed before the gate existed.
GOOD = """docs(lessons): record the commit-message ruling

The operator judged the commit history poorly written, and diagnosed it
as terminal summary lines pasted into git unchanged. That is the right
read: 91 of the last 100 subjects run past 50 characters and 26 past 72,
almost always because a comma-joined second clause is doing the
explaining that the body should do.

cbea.ms/git-commit is now the standard, with one deviation. Rule 3,
capitalize the subject, is superseded by the conventional-commit prefix
that all 100 recent commits already carry, on the guide's own
team-consistency principle.
"""

# ab38aa1's shape, subject repaired: a second real message, body-heavy.
GOOD_TERSE = "docs(t1): account for the incidental MESU6\n"


def _one(message: str) -> str:
    """Assert the message fails for exactly one reason and return that reason."""
    problems = check(message)
    assert len(problems) == 1, f"expected one problem, got {problems}"
    return problems[0]


class TestControls:
    def test_real_message_passes(self):
        assert check(GOOD) == []

    def test_subject_only_message_passes(self):
        assert check(GOOD_TERSE) == []

    def test_body_at_exactly_72_passes(self):
        body = "x" * 36 + " " + "y" * 35  # 72 characters
        assert len(body) == 72
        assert check(f"docs(t1): keep the body inside the wrap\n\n{body}\n") == []

    def test_subject_at_exactly_72_passes(self):
        subject = "docs(documentation/developer-manual): " + "a" * 34
        assert len(subject) == 72
        assert check(subject + "\n") == []


class TestSubject:
    def test_empty_message_is_refused(self):
        assert "empty" in _one("\n\n")

    def test_missing_blank_line_after_subject(self):
        message = "docs(t1): record the probe result\nThe body starts here.\n"
        assert "blank line" in _one(message)

    def test_subject_over_72_is_refused(self):
        # Post-prefix summary is 40, so only the 72 rule can fire.
        subject = "docs(documentation/developer-manual): " + "a" * 40
        assert len(subject) == 78
        assert "72" in _one(subject + "\n")

    def test_summary_over_50_is_refused(self):
        # Whole subject is 56, so only the 50 rule can fire.
        subject = "fix: " + "a" * 51
        assert len(subject) == 56
        assert "50" in _one(subject + "\n")

    def test_trailing_period_is_refused(self):
        assert "period" in _one("docs(t1): record the probe result.\n")

    def test_missing_conventional_prefix_is_refused(self):
        assert "prefix" in _one("Record the probe result\n")

    def test_capitalised_summary_is_refused(self):
        assert "lowercase" in _one("docs(t1): Record the probe result\n")

    def test_identifier_start_is_allowed(self):
        # e21e5ec's real subject, repaired for length. `U5` is a task id, and
        # so are T1, SVI, GCZ6 and WP4: the rule is about an ordinary word.
        assert check("docs(todo): U5 step 1 run, it refutes the cause\n") == []


class TestBody:
    def test_body_line_over_72_is_refused(self):
        body = "x" * 73
        assert "72" in _one(f"docs(t1): record the probe result\n\n{body}\n")

    def test_long_unbreakable_token_is_allowed(self):
        url = "https://example.com/" + "p" * 80
        assert check(f"docs(t1): cite the source\n\n{url}\n") == []

    def test_fenced_block_is_allowed(self):
        wide = "$ " + "z" * 90
        message = f"docs(t1): record the probe result\n\n```\n{wide}\n```\n"
        assert check(message) == []


class TestProhibitions:
    def test_em_dash_is_refused(self):
        # Escaped, not literal: the ban is on the character appearing in a file.
        dash = "\u2014"
        message = f"docs(t1): record the probe result\n\nThe tape {dash} all of it {dash} late.\n"
        assert "em dash" in _one(message)

    def test_double_hyphen_in_prose_is_refused(self):
        message = "docs(t1): record the probe result\n\nThe tape -- all of it -- is late.\n"
        assert "double hyphen" in _one(message)

    def test_double_hyphen_inside_backticks_is_allowed(self):
        message = "docs(t1): scope the check\n\nRuns `git diff --cached -- '*.py'` on staged paths.\n"
        assert check(message) == []

    def test_backtick_span_broken_across_lines_is_allowed(self):
        # c5dd409's real body. The span is closed, but the wrap put the `--`
        # on one line and the closing backtick on the next.
        message = (
            "docs(t1): re-run the item's own success criterion\n"
            "\n"
            'Re-ran the check today: `git grep -n "for_gold" --\n'
            "src/ config/ AGENTS.md` returns exactly one line.\n"
        )
        assert check(message) == []

    def test_co_authored_by_claude_is_refused(self):
        message = "docs(t1): record the probe result\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n"
        assert "attribution" in _one(message)

    def test_generated_with_footer_is_refused(self):
        message = "docs(t1): record the probe result\n\nGenerated with Claude Code\n"
        assert "attribution" in _one(message)


class TestFileReading:
    """The hook is handed a PATH by git, so how it decodes that file is a guard too.

    These go through main() rather than check(), because the defect they pin
    lives in the read and is invisible to a string-in test.
    """

    def test_bom_prefixed_message_is_accepted(self, tmp_path):
        # PowerShell 5.1's `Set-Content -Encoding utf8` writes a BOM, so a
        # message composed the documented way on this host arrives with U+FEFF
        # in front of the prefix. Decoded as plain utf-8 that lands inside the
        # subject and the hook refuses it for a missing `type(scope): ` prefix,
        # which is both wrong and the most misleading answer available.
        path = tmp_path / "COMMIT_EDITMSG"
        path.write_text(GOOD_TERSE, encoding="utf-8-sig")
        assert path.read_bytes().startswith(b"\xef\xbb\xbf")
        assert commit_msg_check.main(["commit-msg", str(path)]) == 0

    def test_bom_is_stripped_from_the_message_file(self, tmp_path):
        # The codec above governs only what the HOOK reads. git stores the
        # file's raw bytes, so tolerating the BOM for checking still let one
        # reach the object store: 70db73de's subject on origin/main began
        # EF BB BF, and this gate returned 0 on it. A commit-msg hook may
        # rewrite the message file and git reads the rewritten version back,
        # so the repair belongs here rather than in an error message. D385.
        path = tmp_path / "COMMIT_EDITMSG"
        path.write_text(GOOD_TERSE, encoding="utf-8-sig")
        assert path.read_bytes().startswith(b"\xef\xbb\xbf")
        assert commit_msg_check.main(["commit-msg", str(path)]) == 0
        assert not path.read_bytes().startswith(b"\xef\xbb\xbf")
        assert path.read_text(encoding="utf-8") == GOOD_TERSE

    def test_stripping_the_bom_leaves_the_rest_of_the_bytes_alone(self, tmp_path):
        # The strip is done on bytes, not by decoding and re-encoding, because
        # a text-mode rewrite on this host translates every line ending and
        # would turn a message repair into a whole-file change.
        path = tmp_path / "COMMIT_EDITMSG"
        body = b"docs(t1): keep the bytes\n\nfirst line\r\nsecond line\n"
        path.write_bytes(b"\xef\xbb\xbf" + body)
        assert commit_msg_check.main(["commit-msg", str(path)]) == 0
        assert path.read_bytes() == body

    def test_plain_message_still_passes_through_main(self, tmp_path):
        path = tmp_path / "COMMIT_EDITMSG"
        path.write_text(GOOD, encoding="utf-8")
        assert not path.read_bytes().startswith(b"\xef\xbb\xbf")
        assert commit_msg_check.main(["commit-msg", str(path)]) == 0

    def test_main_still_refuses_a_bad_message_from_a_file(self, tmp_path):
        path = tmp_path / "COMMIT_EDITMSG"
        path.write_text("Record the probe result\n", encoding="utf-8")
        assert commit_msg_check.main(["commit-msg", str(path)]) == 1


class TestExemptions:
    def test_merge_commit_is_exempt(self):
        assert check("Merge branch 'symbol-agnostic' into main to pick up the ladder work\n") == []

    def test_revert_commit_is_exempt(self):
        message = 'Revert "docs(trader-manual): apply the Part B review, and correct the thing"\n'
        assert check(message) == []

    def test_fixup_commit_is_exempt(self):
        assert check("fixup! docs(trader-manual): apply the Part B review, and correct it\n") == []

    def test_comment_lines_are_ignored(self):
        message = (
            "docs(t1): record the probe result\n"
            "# Please enter the commit message for your changes. Lines starting\n"
            "# with '#' will be ignored, and an empty message aborts the commit.\n"
        )
        assert check(message) == []

    def test_verbose_diff_below_the_scissors_is_ignored(self):
        message = (
            "docs(t1): record the probe result\n"
            "# ------------------------ >8 ------------------------\n"
            "diff --git a/tasks/lessons.md b/tasks/lessons.md\n"
            "+" + "x" * 120 + "\n"
        )
        assert check(message) == []

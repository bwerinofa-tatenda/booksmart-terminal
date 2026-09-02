"""Pin the comment budget gate: caps of 3, 15 and 50% past 10, added lines only.

The first two caps are the instruments and the share is a backstop, so the
tests are weighted that way. Only a line of CODE ends a comment block, which is
what stops the block cap being evaded by pressing Enter every three lines, and
it is pinned directly rather than left to the share.

Thresholds and their calibration: tasks/comment-budget-2026-08-26.md.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
_SCRIPTS = _ROOT / "scripts"

Q = '"""'
# Escaped, not literal: a literal BOM here is invisible in review and any
# editor that normalises encodings would silently unpin the tests below.
BOM = "\ufeff"


def _load(name: str):
    # scripts/ goes on sys.path because comment_budget imports check_encoding
    # for the diff parser rather than carrying a third copy of it.
    if str(_SCRIPTS) not in sys.path:
        sys.path.insert(0, str(_SCRIPTS))
    spec = importlib.util.spec_from_file_location(name, _SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


comment_budget = _load("comment_budget")


def _source(*rows: str) -> str:
    return "\n".join(rows) + "\n"


def _seed_repo(tmp_path: Path) -> Path:
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "seed.py").write_text("x = 1\n", encoding="utf-8")
    subprocess.run(["git", "add", "seed.py"], cwd=tmp_path, check=True)
    _commit(tmp_path, "seed")
    return tmp_path


def _commit(repo: Path, message: str) -> None:
    subprocess.run(
        ["git", "-c", "user.email=t@e.st", "-c", "user.name=t", "commit", "-qm", message],
        cwd=repo,
        check=True,
    )


def _run_gate(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(_SCRIPTS / "comment_budget.py"), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def _every_line(source: str) -> set[int]:
    return set(range(1, len(source.splitlines()) + 1))


def _check(source: str, added: set[int] | None = None):
    return comment_budget.violations(
        "f.py", source, _every_line(source) if added is None else added
    )


def _commentary(source: str, added: set[int] | None = None) -> int:
    return comment_budget.commentary(
        source, _every_line(source) if added is None else added
    )


def _function_with_docstring(doc_lines: int, before: tuple[str, ...] = ()) -> str:
    rows = [*before, "def f():", f"    {Q}summary."]
    rows += [f"    detail {i}" for i in range(1, doc_lines - 1)]
    rows += [f"    {Q}", "    return 1"]
    return _source(*rows)


class TestBlockCap:
    def test_three_added_comment_lines_pass(self):
        source = _source("# one", "# two", "# three", "x = 1")
        assert _check(source) == []

    def test_four_added_comment_lines_fail(self):
        source = _source("# one", "# two", "# three", "# four", "x = 1")
        found = _check(source)
        assert [(v.kind, v.added, v.cap) for v in found] == [("block", 4, 3)]

    def test_the_violation_points_at_the_first_line_of_the_block(self):
        source = _source("x = 1", "# one", "# two", "# three", "# four")
        assert [v.lineno for v in _check(source)] == [2]

    def test_a_blank_line_does_not_end_the_block(self):
        """The evasion, killed at its root. Two comment paragraphs with no code
        between them describe the same next statement, so they are one block."""
        source = _source("# one", "# two", "# three", "", "# four", "# five", "# six")
        assert [(v.kind, v.added) for v in _check(source)] == [("block", 6)]

    def test_several_blank_lines_do_not_end_the_block(self):
        source = _source("# one", "# two", "", "", "# three", "# four", "x = 1")
        assert [v.added for v in _check(source)] == [4]

    def test_a_code_line_ends_the_block(self):
        source = _source("# one", "# two", "# three", "x = 1", "# four", "# five")
        assert _check(source) == []

    def test_pressing_enter_every_three_lines_does_not_help(self):
        rows: list[str] = []
        for group in range(4):
            rows += [f"# note {group}a", f"# note {group}b", f"# note {group}c", ""]
        assert [v.added for v in _check(_source(*rows, "x = 1"))] == [12]

    def test_trailing_comments_do_not_form_a_block(self):
        """Five commented statements are five statements, not a comment block."""
        source = _source(*[f"x{i} = {i}  # note" for i in range(5)])
        assert _check(source) == []

    def test_touching_a_legacy_block_passes(self):
        """Forward-only, the same property that makes vale_changed.py usable.
        A twenty-line block predating the gate stays committable."""
        source = _source(*[f"# legacy {i}" for i in range(20)], "x = 1")
        assert _check(source, added={5}) == []

    def test_adding_four_lines_to_a_legacy_block_fails(self):
        source = _source(*[f"# legacy {i}" for i in range(20)], "x = 1")
        assert [v.added for v in _check(source, added={5, 6, 7, 8})] == [4]

    def test_a_budget_pragma_exempts_the_block(self):
        source = _source(
            "# budget: the incident narrative is the point here",
            "# one",
            "# two",
            "# three",
            "# four",
            "x = 1",
        )
        assert _check(source) == []

    def test_noqa_and_type_ignore_do_not_count(self):
        source = _source(
            "# noqa: E501",
            "# type: ignore[attr-defined]",
            "# ruff: noqa",
            "# fmt: off",
            "x = 1",
        )
        assert _check(source) == []

    def test_a_shebang_does_not_count(self):
        source = _source("#!/usr/bin/env python", "# one", "# two", "# three", "x = 1")
        assert _check(source) == []


class TestDocstringCap:
    def test_fifteen_added_docstring_lines_pass(self):
        assert _check(_function_with_docstring(15)) == []

    def test_sixteen_added_docstring_lines_fail(self):
        found = _check(_function_with_docstring(16))
        assert [(v.kind, v.added, v.cap) for v in found] == [("docstring", 16, 15)]

    def test_a_module_docstring_counts(self):
        rows = [f"{Q}summary."] + [f"detail {i}" for i in range(15)] + [Q, "x = 1"]
        assert [v.kind for v in _check(_source(*rows))] == ["docstring"]

    def test_touching_a_legacy_docstring_passes(self):
        assert _check(_function_with_docstring(40), added={4}) == []

    def test_a_pragma_above_the_def_exempts(self):
        source = _function_with_docstring(16, before=("# budget: a golden-hash changelog",))
        assert _check(source) == []

    def test_a_pragma_on_the_def_line_exempts(self):
        source = _function_with_docstring(16).replace(
            "def f():", "def f():  # budget: a golden-hash changelog"
        )
        assert _check(source) == []

    def test_a_pragma_above_a_decorator_exempts(self):
        source = _function_with_docstring(
            16, before=("# budget: a golden-hash changelog", "@property")
        )
        assert _check(source) == []

    def test_a_class_docstring_counts(self):
        rows = ["class C:", f"    {Q}summary."]
        rows += [f"    detail {i}" for i in range(15)]
        rows += [f"    {Q}", "    x = 1"]
        assert [v.kind for v in _check(_source(*rows))] == ["docstring"]


class TestShareCap:
    def test_ten_added_comment_lines_pass_whatever_the_share(self):
        """The floor. Below it a two-line docstring on a one-line helper is a
        100% comment diff, and a gate that fires there fires on everything."""
        assert comment_budget.over_share(10, 10) is False

    def test_eleven_added_comment_lines_at_full_share_fail(self):
        assert comment_budget.over_share(11, 11) is True

    def test_exactly_fifty_percent_passes(self):
        assert comment_budget.over_share(50, 100) is False

    def test_just_over_fifty_percent_fails(self):
        assert comment_budget.over_share(51, 100) is True

    def test_a_diff_with_no_added_lines_is_not_a_division_by_zero(self):
        assert comment_budget.over_share(0, 0) is False

    def test_many_individually_legal_regions_still_fail(self):
        """The share's actual job, and the only thing it can see that the other
        two caps cannot. Six functions, every docstring inside the cap of 15,
        and the change is still two thirds prose."""
        rows: list[str] = []
        for index in range(6):
            rows += [f"def f{index}():", f"    {Q}summary."]
            rows += [f"    detail {n}" for n in range(8)]
            rows += [f"    {Q}", "    return 1"]
        source = _source(*rows)
        assert _check(source) == []
        assert comment_budget.over_share(_commentary(source), len(source.splitlines())) is True

    def test_commentary_counts_added_lines_only(self):
        source = _source(*[f"# legacy {i}" for i in range(20)], "x = 1")
        assert _commentary(source, added={5, 6}) == 2

    def test_an_exempt_block_is_not_counted_in_the_share(self):
        """Otherwise the pragma buys nothing: an exempted forty-line block would
        still blow the share and the commit would be refused anyway."""
        source = _source(
            "# budget: the incident narrative is the point here",
            *[f"# detail {i}" for i in range(20)],
            "x = 1",
        )
        assert _commentary(source) == 0

    def test_code_lines_are_not_commentary(self):
        source = _source(*[f"x{i} = {i}" for i in range(20)])
        assert _commentary(source) == 0

    def test_deleting_more_comment_than_it_adds_passes(self):
        """The share is a backstop against a diff that ADDS commentary, and a
        comment being cut down is the opposite of one. Counting added lines
        alone makes every such change read as 100% comment."""
        assert comment_budget.over_share(14, 14, removed=110) is False

    def test_a_removal_does_not_licence_a_net_addition(self):
        """So the removed side subtracts rather than exempting: deleting five
        lines while adding forty is still mostly new prose."""
        assert comment_budget.over_share(40, 40, removed=5) is True

    def test_the_ratio_reads_the_added_side_and_the_floor_reads_the_net(self):
        """Written while mutating the fix, because using the net in the ratio
        too is the plausible alternative and nothing was pinning the choice. A
        removal elsewhere does not make the added prose less prose: 30 of 50
        added lines is a mostly-comment change either way."""
        assert comment_budget.over_share(30, 50, removed=10) is True


class TestRemovedLineParser:
    def test_the_hunk_header_is_read_off_the_old_side(self):
        """A single-hunk diff starts at the same line on both sides, so reading
        the wrong half of `@@ -a,b +c,d @@` is invisible there. It takes an
        earlier hunk that shifted the numbering, which is what this is."""
        diff = (
            "diff --git a/f.py b/f.py\n"
            "--- a/f.py\n"
            "+++ b/f.py\n"
            "@@ -1,2 +1,0 @@\n"
            "-x = 1\n"
            "-y = 2\n"
            "@@ -20,1 +18,0 @@\n"
            "-# gone\n"
        )
        assert comment_budget.removed_lines_by_file(diff) == {"f.py": {1, 2, 20}}

    def test_added_lines_are_not_counted_as_removed(self):
        diff = (
            "diff --git a/f.py b/f.py\n"
            "--- a/f.py\n"
            "+++ b/f.py\n"
            "@@ -3,1 +3,2 @@\n"
            "-# old\n"
            "+# new\n"
            "+# newer\n"
        )
        assert comment_budget.removed_lines_by_file(diff) == {"f.py": {3}}


class TestUnparseableSource:
    def test_a_file_that_does_not_parse_is_reported_not_skipped(self):
        """A silent skip is the false-clean failure mode the ruff --no-cache
        note in AGENTS.md is about. Refuse instead."""
        found = _check(_source("def f(:", "    pass"))
        assert [v.kind for v in found] == ["unparsed"]

    def test_unparseable_source_contributes_no_commentary(self):
        assert _commentary(_source("def f(:", "    pass")) == 0


class TestByteOrderMark:
    """A BOM is a decoding artifact, not a syntax error, and three tracked
    files carry one. Both swallow sites above fire on it, and the commentary
    one is silent."""

    def test_a_bom_does_not_make_a_file_unscorable(self):
        source = BOM + _source("# one", "# two", "# three", "# four", "x = 1")
        assert [(v.lineno, v.kind, v.added, v.cap) for v in _check(source)] == [
            (1, "block", 4, 3)
        ]

    def test_a_bom_does_not_zero_the_commentary_count(self):
        source = BOM + _source("# one", "# two", "x = 1")
        assert _commentary(source) == 2

    def test_a_bom_does_not_shift_the_line_numbering(self):
        source = BOM + _source("x = 1", "# one", "# two", "# three", "# four", "y = 2")
        assert [v.lineno for v in _check(source)] == [2]


@pytest.mark.medium
class TestEndToEnd:
    """The wiring, because a broken diff parse and a clean tree are the same
    output. Run against a throwaway repo so the gate is exercised the way the
    pre-commit hook exercises it."""

    def test_a_clean_staged_change_passes(self, tmp_path):
        repo = _seed_repo(tmp_path)
        (repo / "clean.py").write_text("# one\ny = 2\n", encoding="utf-8")
        subprocess.run(["git", "add", "clean.py"], cwd=repo, check=True)
        assert _run_gate(repo).returncode == 0

    def test_a_staged_oversized_block_is_refused(self, tmp_path):
        repo = _seed_repo(tmp_path)
        body = "".join(f"# note {i}\n" for i in range(6)) + "y = 2\n"
        (repo / "bloat.py").write_text(body, encoding="utf-8")
        subprocess.run(["git", "add", "bloat.py"], cwd=repo, check=True)
        result = _run_gate(repo)
        assert result.returncode == 1
        assert "bloat.py" in result.stderr

    def test_an_unstaged_oversized_block_is_not_refused(self, tmp_path):
        """Staged scope, for the reason the ruff gate is staged-scoped: two
        sessions share the working tree and neither may block the other. The
        bloat goes in a TRACKED file, because an untracked one is invisible to
        every form of git diff and so would pin nothing."""
        repo = _seed_repo(tmp_path)
        body = "".join(f"# note {i}\n" for i in range(6)) + "x = 1\n"
        (repo / "seed.py").write_text(body, encoding="utf-8")
        assert _run_gate(repo).returncode == 0

    def test_shrinking_a_docstring_is_not_a_mostly_comment_diff(self, tmp_path):
        """Wave 2's shape, end to end: a 30-line docstring collapses to 12 and
        a pointer. Every added line is prose, so the share reads 100% until the
        removed side is counted, and the cleanup gate refuses the cleanup."""
        repo = _seed_repo(tmp_path)
        head = ["def f():", f"    {Q}summary."]
        tail = [f"    {Q}", "    return 1"]
        long_doc = head + [f"    detail {i}" for i in range(28)] + tail
        (repo / "shrink.py").write_text("\n".join(long_doc) + "\n", encoding="utf-8")
        subprocess.run(["git", "add", "shrink.py"], cwd=repo, check=True)
        _commit(repo, "long")

        short_doc = head + [f"    the record now lives elsewhere, part {i}" for i in range(12)] + tail
        (repo / "shrink.py").write_text("\n".join(short_doc) + "\n", encoding="utf-8")
        subprocess.run(["git", "add", "shrink.py"], cwd=repo, check=True)
        result = _run_gate(repo)
        assert result.returncode == 0, result.stderr


@pytest.mark.medium
class TestTheRangeArgument:
    """--range is the calibration instrument rather than the hook path, and
    every way it can go wrong is silent: a clean run, a run that diffed
    nothing, and a run where git failed outright all print nothing and exit 0.

    Its twin in scripts/test_hygiene.py got the single-rev guard at bdd25a66
    and this one never did, so the same command is refused by one gate and
    answered with a false clean by the other.
    """

    @staticmethod
    def _two_commits(tmp_path: Path) -> Path:
        repo = _seed_repo(tmp_path)
        body = "".join(f"# note {i}\n" for i in range(6)) + "y = 2\n"
        (repo / "bloat.py").write_text(body, encoding="utf-8")
        subprocess.run(["git", "add", "bloat.py"], cwd=repo, check=True)
        _commit(repo, "bloat")
        return repo

    def test_a_two_dot_range_scores_the_commit(self, tmp_path):
        """The control. The refusals below must not be bought by disarming the
        form that works, and nothing pinned this path before."""
        result = _run_gate(self._two_commits(tmp_path), "--range", "HEAD~1..HEAD")
        assert result.returncode == 1
        assert "bloat.py" in result.stderr

    def test_a_single_rev_is_refused_rather_than_returning_clean(self, tmp_path):
        """`git diff HEAD~1` compares HEAD~1 to the WORKING TREE, so the line
        numbers come from the tree and the source they index from the rev."""
        result = _run_gate(self._two_commits(tmp_path), "--range", "HEAD~1")
        assert result.returncode != 0, (
            "`--range HEAD~1` exited 0 on a repo whose HEAD adds a 6-line "
            "comment block. Expected a refusal, which is what the twin gate "
            "gives for the same argument."
        )
        assert "bloat.py" not in result.stderr, "it found the block, so this arm proves nothing"

    def test_an_empty_side_is_refused_rather_than_returning_clean(self, tmp_path):
        """`..HEAD` carries the two dots a guard looks for and still means
        nothing: git reads the empty side as HEAD, so both ends are HEAD."""
        result = _run_gate(self._two_commits(tmp_path), "--range", "..HEAD")
        assert result.returncode != 0, (
            "`--range ..HEAD` exited 0 on a repo whose HEAD adds a 6-line "
            "comment block. Expected a refusal: an empty side makes both ends "
            "HEAD, so the diff is empty whatever the tree holds."
        )
        assert "bloat.py" not in result.stderr, "it found the block, so this arm proves nothing"

    def test_a_range_git_cannot_resolve_is_refused_rather_than_returning_clean(self, tmp_path):
        """git exits 128 on an unknown rev and prints nothing to stdout, and
        an empty diff parses to no findings, so a hard failure becomes a
        pass."""
        result = _run_gate(self._two_commits(tmp_path), "--range", "no-such-rev..HEAD")
        assert result.returncode == 2, (
            f"`--range no-such-rev..HEAD` exited {result.returncode}. Expected "
            "2, the could-not-run code: git exits 128 on an unresolvable rev, "
            "0 would call a failed diff clean, and 1 is this gate's word for "
            "findings, which would report a defect nobody has.\n"
            f"stderr: {result.stderr}"
        )
        assert "Traceback" not in result.stderr, (
            "the gate crashed rather than refusing. A caller reads the exit "
            "code, so an unhandled GitFailed is a refusal by accident."
        )
        assert "bloat.py" not in result.stderr, "it found the block, so this arm proves nothing"

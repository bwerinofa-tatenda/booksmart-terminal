"""Pin the comment budget gate: caps of 3, 15 and 30% past 10, added lines only.

The third cap is not redundant with the first. A blank line resets a comment
block, so the per-block cap alone is defeated by pressing Enter every three
lines. TestBlockCap pins that evasion PASSING the block rule, and TestShareCap
pins the share catching it, so the reason the third cap exists is readable from
the tests rather than only from D429.

Thresholds and their calibration: tasks/comment-budget-2026-08-26.md.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_SCRIPTS = _ROOT / "scripts"

Q = '"""'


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

    def test_a_blank_line_resets_the_block(self):
        """The evasion. Pinned as passing on purpose: the share cap is what
        catches it, and without this test nobody can see why that cap exists."""
        source = _source("# one", "# two", "# three", "", "# four", "# five", "# six")
        assert _check(source) == []

    def test_a_code_line_resets_the_block(self):
        source = _source("# one", "# two", "# three", "x = 1", "# four", "# five")
        assert _check(source) == []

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

    def test_exactly_thirty_percent_passes(self):
        assert comment_budget.over_share(30, 100) is False

    def test_just_over_thirty_percent_fails(self):
        assert comment_budget.over_share(31, 100) is True

    def test_a_diff_with_no_added_lines_is_not_a_division_by_zero(self):
        assert comment_budget.over_share(0, 0) is False

    def test_the_blank_line_evasion_is_caught_by_the_share(self):
        """The same source TestBlockCap pins as passing, run through the cap
        that is meant to catch it. Twelve comment lines in seventeen."""
        rows: list[str] = []
        for group in range(4):
            rows += [f"# note {group}a", f"# note {group}b", f"# note {group}c", ""]
        rows += ["x = 1"]
        source = _source(*rows)
        assert _check(source) == []
        assert _commentary(source) == 12
        assert comment_budget.over_share(12, len(source.splitlines())) is True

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


class TestUnparseableSource:
    def test_a_file_that_does_not_parse_is_reported_not_skipped(self):
        """A silent skip is the false-clean failure mode the ruff --no-cache
        note in AGENTS.md is about. Refuse instead."""
        found = _check(_source("def f(:", "    pass"))
        assert [v.kind for v in found] == ["unparsed"]

    def test_unparseable_source_contributes_no_commentary(self):
        assert _commentary(_source("def f(:", "    pass")) == 0


class TestEndToEnd:
    """The wiring, because a broken diff parse and a clean tree are the same
    output. Run against a throwaway repo so the gate is exercised the way the
    pre-commit hook exercises it."""

    @staticmethod
    def _repo(tmp_path: Path) -> Path:
        subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
        (tmp_path / "seed.py").write_text("x = 1\n", encoding="utf-8")
        subprocess.run(["git", "add", "seed.py"], cwd=tmp_path, check=True)
        subprocess.run(
            ["git", "-c", "user.email=t@e.st", "-c", "user.name=t", "commit", "-qm", "seed"],
            cwd=tmp_path,
            check=True,
        )
        return tmp_path

    @staticmethod
    def _run(cwd: Path) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(_SCRIPTS / "comment_budget.py")],
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    def test_a_clean_staged_change_passes(self, tmp_path):
        repo = self._repo(tmp_path)
        (repo / "clean.py").write_text("# one\ny = 2\n", encoding="utf-8")
        subprocess.run(["git", "add", "clean.py"], cwd=repo, check=True)
        assert self._run(repo).returncode == 0

    def test_a_staged_oversized_block_is_refused(self, tmp_path):
        repo = self._repo(tmp_path)
        body = "".join(f"# note {i}\n" for i in range(6)) + "y = 2\n"
        (repo / "bloat.py").write_text(body, encoding="utf-8")
        subprocess.run(["git", "add", "bloat.py"], cwd=repo, check=True)
        result = self._run(repo)
        assert result.returncode == 1
        assert "bloat.py" in result.stderr

    def test_an_unstaged_oversized_block_is_not_refused(self, tmp_path):
        """Staged scope, for the reason the ruff gate is staged-scoped: two
        sessions share the working tree and neither may block the other."""
        repo = self._repo(tmp_path)
        body = "".join(f"# note {i}\n" for i in range(6)) + "y = 2\n"
        (repo / "bloat.py").write_text(body, encoding="utf-8")
        assert self._run(repo).returncode == 0

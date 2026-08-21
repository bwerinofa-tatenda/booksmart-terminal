"""Pin the doc-path checker, written before the checker exists.

The register at tasks/operator-rulings.md is designed so that an EMPTY
destination is the alarm. A destination that is filled in and wrong defeats
that alarm instead of raising it, which is the failure this tool exists to
catch, so the `moved` case matters as much as the `missing` one: a path that
resolves under a different prefix is recoverable and must be reported as such
rather than as an absence.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

_TOOL = Path(__file__).resolve().parents[1] / "scripts" / "check_doc_paths.py"
_spec = importlib.util.spec_from_file_location("check_doc_paths", _TOOL)
assert _spec is not None and _spec.loader is not None
check_doc_paths = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_doc_paths)
check = check_doc_paths.check


def _tree(root: Path) -> None:
    (root / "src" / "booksmart").mkdir(parents=True)
    (root / "src" / "booksmart" / "main.py").write_text("a\nb\nc\n", encoding="utf-8")
    (root / "frontend" / "scripts").mkdir(parents=True)
    (root / "frontend" / "scripts" / "headless-g8.mjs").write_text("x\n", encoding="utf-8")


class TestResolving:
    def test_a_path_that_exists_is_not_reported(self, tmp_path):
        _tree(tmp_path)
        assert check(tmp_path, "see `src/booksmart/main.py` for it\n") == []

    def test_a_path_that_exists_nowhere_is_missing(self, tmp_path):
        _tree(tmp_path)
        problems = check(tmp_path, "see `src/booksmart/nope.py` for it\n")
        assert [p.kind for p in problems] == ["missing"]
        assert problems[0].path == "src/booksmart/nope.py"
        assert problems[0].line == 1

    def test_a_directory_does_not_count_as_resolved(self, tmp_path):
        # A destination has to be a FILE. A directory whose name happens to carry
        # an extension would otherwise resolve, and the anchor branch would then
        # try to read lines out of it.
        _tree(tmp_path)
        (tmp_path / "docs" / "notes.md").mkdir(parents=True)
        assert [p.kind for p in check(tmp_path, "see `docs/notes.md` for it\n")] == ["missing"]

    def test_a_path_under_a_different_prefix_is_moved_not_missing(self, tmp_path):
        # The real case: the register said `scripts/headless-g8.mjs` and the file
        # is at `frontend/scripts/headless-g8.mjs`. Reporting that as an absence
        # sends the reader looking for a lost artifact that was never lost.
        _tree(tmp_path)
        problems = check(tmp_path, "the harness `scripts/headless-g8.mjs` asserts it\n", strict=True)
        assert [p.kind for p in problems] == ["moved"]
        assert "frontend/scripts/headless-g8.mjs" in problems[0].detail


class TestLoudness:
    """The tool has to be quiet enough to run, or it becomes a gate people skip.

    These documents deliberately write `tracker.py` and `deploy.ps1` as shorthand
    when the surrounding sentence already names the directory. That is a writing
    convention, not a broken destination, so `moved` is off by default and only
    the strict pass, meant for a register whose whole job is exact destinations,
    reports it.
    """

    def test_moved_is_silent_by_default(self, tmp_path):
        _tree(tmp_path)
        assert check(tmp_path, "the harness `scripts/headless-g8.mjs` asserts it\n") == []

    def test_missing_is_reported_by_default(self, tmp_path):
        _tree(tmp_path)
        assert [p.kind for p in check(tmp_path, "`src/booksmart/nope.py`\n")] == ["missing"]

    def test_an_anchor_is_reported_by_default(self, tmp_path):
        _tree(tmp_path)
        assert [p.kind for p in check(tmp_path, "`src/booksmart/main.py:99`\n")] == ["anchor"]

    def test_a_leading_dash_fragment_is_not_a_path(self, tmp_path):
        # AGENTS.md writes `-default.yaml` for the {es,nq}-default.yaml pair.
        _tree(tmp_path)
        assert check(tmp_path, "both `-default.yaml` copies are gone\n") == []

    def test_node_modules_is_not_offered_as_an_alternate(self, tmp_path):
        _tree(tmp_path)
        (tmp_path / "node_modules" / "pkg").mkdir(parents=True)
        (tmp_path / "node_modules" / "pkg" / "tool.py").write_text("x\n", encoding="utf-8")
        assert [p.kind for p in check(tmp_path, "`a/tool.py`\n", strict=True)] == ["missing"]


class TestAnchors:
    def test_an_anchor_inside_the_file_is_not_reported(self, tmp_path):
        _tree(tmp_path)
        assert check(tmp_path, "at `src/booksmart/main.py:3` it happens\n") == []

    def test_an_anchor_past_the_end_is_reported(self, tmp_path):
        _tree(tmp_path)
        problems = check(tmp_path, "at `src/booksmart/main.py:99` it happens\n")
        assert [p.kind for p in problems] == ["anchor"]
        assert "3 lines" in problems[0].detail

    def test_a_range_is_judged_on_its_end(self, tmp_path):
        _tree(tmp_path)
        assert check(tmp_path, "at `src/booksmart/main.py:1-3` it happens\n") == []
        assert [p.kind for p in check(tmp_path, "`src/booksmart/main.py:1-9`\n")] == ["anchor"]


class TestWhatIsIgnored:
    def test_a_url_is_ignored(self, tmp_path):
        _tree(tmp_path)
        assert check(tmp_path, "see `https://example.com/a/b.md` for it\n") == []

    def test_a_container_path_is_ignored(self, tmp_path):
        # `/app/scripts/probe.py` is a path inside a container, not on this tree.
        _tree(tmp_path)
        assert check(tmp_path, "run `/app/scripts/probe.py` inside it\n") == []

    def test_a_home_relative_path_is_ignored(self, tmp_path):
        # `~/.claude/...` is the machine-local memory store. It is a real
        # destination and it is by definition not on this tree, so probing for
        # it can only ever produce a false absence.
        _tree(tmp_path)
        assert check(tmp_path, "the memory at `~/.claude/agents/thing.md`\n", strict=True) == []

    def test_a_placeholder_is_ignored(self, tmp_path):
        _tree(tmp_path)
        assert check(tmp_path, "write `path/to/file.md` here\n") == []

    def test_unbackticked_prose_is_ignored(self, tmp_path):
        # Only backticked tokens count. Prose mentioning a filename is not a
        # destination claim, and treating it as one makes the tool too loud to run.
        _tree(tmp_path)
        assert check(tmp_path, "the file src/booksmart/nope.py is gone\n") == []

    def test_a_dotted_name_with_a_slash_is_not_a_path(self, tmp_path):
        # `system_metrics/hypertable_size.trades` is a metric name and `trades`
        # is not a file extension. A dot after a slash was enough to make the
        # tool call it a path, so qualified metric, table and NATS subject names
        # were all reported as absences. A known extension is required on both
        # branches of the pattern, not only on the bare-filename one.
        _tree(tmp_path)
        text = "the gauge `system_metrics/hypertable_size.trades` froze\n"
        assert check(tmp_path, text, strict=True) == []

    def test_a_secret_env_file_is_never_probed(self, tmp_path):
        # `.env.prod` must not appear in output either way. Existence is not a
        # read, but the file has its own rule and the tool stays away from it.
        _tree(tmp_path)
        assert check(tmp_path, "the key lives in `.env.prod` today\n") == []


class TestReporting:
    def test_the_citing_line_is_reported(self, tmp_path):
        _tree(tmp_path)
        text = "one\ntwo\nsee `src/booksmart/nope.py`\n"
        assert check(tmp_path, text)[0].line == 3

    def test_every_problem_is_reported_not_just_the_first(self, tmp_path):
        _tree(tmp_path)
        text = "`src/booksmart/nope.py`\n`src/booksmart/also-nope.py`\n"
        assert len(check(tmp_path, text)) == 2

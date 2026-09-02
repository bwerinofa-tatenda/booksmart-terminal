"""Pin the test-hygiene gate: no timed sleep, no private state in an assert.

Both rules come out of the testing doctrine of 2026-09-02. A small test has no
wall-clock dependency, so a sleep in one is a race it has decided to lose
occasionally; and private state may ARRANGE but never ASSERT, because an
assertion through the internals breaks on a refactor that changed no behaviour.

Scored over ADDED lines only, so the 233 sleeps and the private assertions
already in the suite are not a work list. Rulings: D497 and
tasks/testing-doctrine-2026-09-02.md.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
_SCRIPTS = _ROOT / "scripts"


def _load(name: str):
    if str(_SCRIPTS) not in sys.path:
        sys.path.insert(0, str(_SCRIPTS))
    spec = importlib.util.spec_from_file_location(name, _SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


test_hygiene = _load("test_hygiene")


def _source(*rows: str) -> str:
    return "\n".join(rows) + "\n"


def _check(source: str, added: set[int] | None = None):
    every = set(range(1, len(source.splitlines()) + 1))
    return test_hygiene.findings_for_source(
        "tests/test_x.py", source, every if added is None else added
    )


def _rules(source: str, added: set[int] | None = None) -> list[str]:
    return [finding.rule for finding in _check(source, added)]


class TestTheSleepRule:
    def test_a_nonzero_asyncio_sleep_is_flagged(self):
        source = _source("import asyncio", "async def test_x():", "    await asyncio.sleep(0.5)")
        assert _rules(source) == ["sleep"]

    def test_a_nonzero_time_sleep_is_flagged(self):
        source = _source("import time", "def test_x():", "    time.sleep(2)")
        assert _rules(source) == ["sleep"]

    def test_a_bare_imported_sleep_is_flagged(self):
        source = _source("from time import sleep", "def test_x():", "    sleep(1)")
        assert _rules(source) == ["sleep"]

    def test_a_keyword_duration_is_flagged(self):
        """`asyncio.sleep(delay=1)` waits exactly as long as `sleep(1)`. The
        rule read the positional list alone, so the shortest way past it was
        to type the parameter name."""
        source = _source(
            "import asyncio", "async def test_x():", "    await asyncio.sleep(delay=1)"
        )
        assert _rules(source) == ["sleep"]

    def test_a_zero_sleep_is_a_scheduler_yield_and_passes(self):
        source = _source("import asyncio", "async def test_x():", "    await asyncio.sleep(0)")
        assert _rules(source) == []

    def test_a_zero_keyword_duration_is_a_scheduler_yield_too(self):
        """The control on the arm above. Reading the keyword must not make the
        rule fire on every keyword call, or the yield everyone writes to hand
        the loop back becomes uncommittable."""
        source = _source(
            "import asyncio", "async def test_x():", "    await asyncio.sleep(delay=0)"
        )
        assert _rules(source) == []

    def test_a_computed_duration_is_not_flagged(self):
        """Accepted imprecision. Firing on `sleep(interval)` when the caller
        passes zero would teach everyone to reach for the pragma, which is the
        failure mode the comment budget was calibrated to avoid."""
        source = _source("import asyncio", "async def test_x():", "    await asyncio.sleep(gap)")
        assert _rules(source) == []

    def test_an_injected_clocks_sleep_is_not_flagged(self):
        """The rule is about waiting on the wall clock. A fake clock's `sleep`
        advances a counter, which is the fix the gate's own banner recommends,
        so refusing it would refuse the remedy."""
        source = _source("async def test_x():", "    await clock.sleep(2)")
        assert _rules(source) == []

    def test_a_sleep_on_an_aliased_time_module_is_not_flagged(self):
        """Recorded hole rather than a claim of completeness: the receiver has
        to be spelled `time` or `asyncio` for the rule to fire."""
        source = _source("import time as t", "def test_x():", "    t.sleep(2)")
        assert _rules(source) == []

    def test_the_finding_names_the_duration(self):
        source = _source("import time", "def test_x():", "    time.sleep(2.5)")
        assert "2.5" in _check(source)[0].detail

    def test_a_sleep_on_an_unchanged_line_is_not_flagged(self):
        source = _source("import time", "def test_x():", "    time.sleep(2)")
        assert _rules(source, added={1, 2}) == []


class TestThePrivateAssertRule:
    def test_an_assert_reading_private_state_is_flagged(self):
        source = _source("def test_x():", "    assert tracker._window == 20")
        assert _rules(source) == ["private-assert"]

    def test_the_finding_names_the_attribute(self):
        source = _source("def test_x():", "    assert tracker._window == 20")
        assert "_window" in _check(source)[0].detail

    def test_arranging_with_private_state_passes(self):
        """The whole of the rule: reaching in to set up is a shortcut around a
        long arrange, and it breaks loudly at the point of the change."""
        source = _source("def test_x():", "    tracker._window = 20", "    assert tracker.bias()")
        assert _rules(source) == []

    def test_a_namedtuple_accessor_passes(self):
        """`_asdict` and its siblings are documented public API. The leading
        underscore is there to leave the field namespace free."""
        source = _source("def test_x():", "    assert point._asdict() == {}")
        assert _rules(source) == []

    def test_a_dunder_passes(self):
        source = _source("def test_x():", "    assert value.__class__ is Bar")
        assert _rules(source) == []

    def test_a_helper_on_the_test_class_passes(self):
        """The rule is about the SUBJECT's internals. A test's own private
        helper couples the test to nothing. Measured: the first version fired
        on `self._collected_e2e_ids()` in tests/test_suite_sizes.py."""
        source = _source("class TestX:", "    def test_y(self):", "        assert self._ids() == []")
        assert _rules(source) == []

    def test_a_helper_on_the_class_object_passes(self):
        source = _source("class TestX:", "    def test_y(cls):", "        assert cls._ids() == []")
        assert _rules(source) == []

    def test_the_tests_own_private_attribute_passes(self):
        """The two arms above no longer reach the self exemption: both call the
        helper, and a private METHOD call is skipped a step earlier by a rule
        added after them. A mutation pass found the exemption unpinned as a
        result, so the attribute form is what exercises it now."""
        source = _source("class TestX:", "    def test_y(self):", "        assert self._ids == []")
        assert _rules(source) == []

    def test_a_private_attribute_on_the_class_object_passes(self):
        """The other half of the same tuple, so dropping either name from it
        fails an arm rather than only narrowing the exemption."""
        source = _source("class TestX:", "    def test_y(cls):", "        assert cls._ids == []")
        assert _rules(source) == []

    def test_the_failure_message_is_not_scored(self):
        """The message is diagnostics, not a claim about behaviour."""
        source = _source("def test_x():", "    assert feed.ready(), feed._last_error")
        assert _rules(source) == []

    def test_a_private_module_function_is_not_scored(self):
        """The rule is about private STATE. Calling a private function by name
        is a different argument, and not one this gate settles."""
        source = _source("def test_x():", "    assert _floor_minute(60) == 60")
        assert _rules(source) == []

    def test_a_private_method_call_is_not_scored(self):
        """The same practice as the arm above, written through an object. It
        used to get the opposite verdict, decided by import style alone, and
        25% of the suite's hits were this shape."""
        source = _source("def test_x():", "    assert Runtime._classify(row) is None")
        assert _rules(source) == []

    def test_a_screaming_case_private_constant_is_not_scored(self):
        """A constant is not state. Naming the calibration constant beats
        retyping its value, and the rule used to push the other way."""
        source = _source("def test_x():", "    assert budget == 600 * mod._SLOT_FRACTION")
        assert _rules(source) == []

    def test_a_private_read_hoisted_into_a_local_is_still_scored(self):
        """The escape that mattered: `got = obj._x` then `assert got == []` is
        the same change detector, and it was invisible where the pragma is
        visible. A gate whose undetectable bypass is the cheap one selects for
        the undetectable bypass."""
        source = _source(
            "def test_x():", "    got = detector._candidates", "    assert got == []"
        )
        assert _rules(source) == ["private-assert"]

    def test_an_annotated_hoist_is_still_scored(self):
        """The same hoist with a type on it. Annotating a local is ordinary
        style, not an evasion, which is what makes the gap expensive: the
        author gets a clean run for writing better code."""
        source = _source(
            "def test_x():", "    got: list = detector._candidates", "    assert got == []"
        )
        assert _rules(source) == ["private-assert"]

    def test_a_getattr_on_a_private_name_is_scored(self):
        source = _source("def test_x():", '    assert getattr(feed, "_pending") == 3')
        assert _rules(source) == ["private-assert"]

    def test_a_vars_subscript_on_a_private_name_is_scored(self):
        """`vars(obj)["_x"]` is `obj._x` spelled through the instance dict. It
        couples the assertion to the internals exactly as tightly, and it is
        the second reflective spelling after getattr."""
        source = _source("def test_x():", '    assert vars(detector)["_candidates"] == []')
        assert _rules(source) == ["private-assert"]

    def test_a_dunder_dict_subscript_on_a_private_name_is_scored(self):
        """The third spelling. `__dict__` is a dunder, so the direct-attribute
        rule deliberately skips it and the read went unscored."""
        source = _source("def test_x():", '    assert detector.__dict__["_candidates"] == []')
        assert _rules(source) == ["private-assert"]

    def test_a_vars_subscript_on_a_public_name_is_not_scored(self):
        """Reflection is not the offence. Reading a public attribute through
        the instance dict couples the test to nothing the object does not
        already expose."""
        source = _source("def test_x():", '    assert vars(detector)["candidates"] == []')
        assert _rules(source) == []

    def test_an_ordinary_mapping_lookup_is_not_scored(self):
        """The control that stops the fix from being 'any string subscript'.
        A key beginning with an underscore is a key, and a cache keyed that way
        is public data, not the object's internals."""
        source = _source("def test_x():", '    assert store.cache["_pending"] == 3')
        assert _rules(source) == []

    def test_a_local_the_assert_never_reads_is_not_scored(self):
        """Control for the hoist rule. Reaching in to ARRANGE through a local
        is still arranging, which the rule allows."""
        source = _source(
            "def test_x():", "    book = feed._book", "    book.add(1)", "    assert feed.depth()"
        )
        assert _rules(source) == []

    def test_a_local_from_a_public_attribute_is_not_scored(self):
        source = _source("def test_x():", "    got = detector.candidates", "    assert got == []")
        assert _rules(source) == []


class TestThePragma:
    def test_a_pragma_on_the_line_exempts_it(self):
        source = _source(
            "import time", "def test_x():", "    time.sleep(2)  # hygiene: the vendor daemon"
        )
        assert _rules(source) == []

    def test_a_pragma_above_the_statement_exempts_it(self):
        source = _source(
            "def test_x():",
            "    # hygiene: the queue depth has no public accessor yet",
            "    assert bus._pending == 3",
        )
        assert _rules(source) == []

    def test_an_unrelated_comment_does_not_exempt(self):
        source = _source("import time", "def test_x():", "    time.sleep(2)  # settle")
        assert _rules(source) == ["sleep"]

    def test_a_pragma_above_an_enclosing_block_exempts_its_body(self):
        """Written once, in the place anyone would put it. The old guard was
        the innermost statement alone, so the author wrote the pragma, the
        hook still refused, and nothing in the output said where it should
        have gone."""
        source = _source(
            "def test_x():",
            "    # hygiene: no public accessor yet",
            "    for case in cases:",
            "        assert case.obj._a",
            "        assert case.obj._b",
        )
        assert _rules(source) == []

    def test_a_pragma_above_a_function_exempts_nothing(self):
        """The limit on the rule above, and the reason it is enclosing BLOCKS
        rather than any enclosing statement: a whole-function exemption is a
        pragma that stops being read."""
        source = _source(
            "# hygiene: legacy suite",
            "def test_x():",
            "    assert bus._pending == 3",
            "    assert bus._depth == 1",
        )
        assert _rules(source) == ["private-assert", "private-assert"]


class TestScope:
    def test_a_source_file_is_not_scored(self):
        assert not test_hygiene.scores("src/booksmart/feeds/base.py")

    def test_a_test_file_is_scored(self):
        assert test_hygiene.scores("tests/test_svi.py")

    def test_a_nested_test_file_is_scored(self):
        assert test_hygiene.scores("tests/integration/test_bridge.py")

    def test_a_script_named_like_a_test_is_not_scored(self):
        assert not test_hygiene.scores("scripts/test_hygiene.py")


class TestAFileThatDoesNotParse:
    def test_is_refused_rather_than_skipped(self):
        """A silent pass on an unparseable file is the false-clean failure the
        ruff --no-cache note in AGENTS.md is about."""
        assert _rules(_source("def test_x(:")) == ["unparsed"]


def _seed_repo(tmp_path: Path, seed: str) -> Path:
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_a.py").write_text(seed, encoding="utf-8")
    _commit(tmp_path, "seed")
    return tmp_path


def _commit(repo: Path, message: str) -> None:
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(
        ["git", "-c", "user.email=t@e.st", "-c", "user.name=t", "commit", "-qm", message],
        cwd=repo,
        check=True,
    )


def _run_gate(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(_SCRIPTS / "test_hygiene.py"), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


@pytest.mark.medium
class TestWhatCountsAsAnAddedLine:
    """The diff arithmetic, against a throwaway repo, because a broken filter
    and a clean tree produce the same output. `git diff` reports a MOVED line
    as added, so forward-only over diff lines is not forward-only over new
    lines, and a rename is a fourth status the filter used to drop."""

    LEGACY = "import time\n\n\ndef test_one():\n    time.sleep(3)\n"

    def test_a_renamed_and_edited_file_is_scored(self, tmp_path):
        """--diff-filter=ACM drops R, and git detects a rename even when a
        third of the file changed, so `git mv` plus an edit hid every added
        line. Fake consolidation into tests/fakes/ is exactly this shape."""
        # Big enough that the append stays above git's 50% similarity
        # threshold, or the change is reported as a delete plus an add and the
        # arm passes without ever reaching the rename path.
        seed = "import time\n\n\n" + "".join(f"def test_{i}():\n    assert True\n\n\n" for i in range(12))
        repo = _seed_repo(tmp_path, seed)
        subprocess.run(
            ["git", "mv", "tests/test_a.py", "tests/test_b.py"], cwd=repo, check=True
        )
        moved = repo / "tests" / "test_b.py"
        moved.write_text(seed + "def test_last():\n    time.sleep(7)\n", encoding="utf-8")
        subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
        status = subprocess.run(
            ["git", "diff", "--cached", "--name-status"],
            cwd=repo, capture_output=True, text=True, check=True,
        ).stdout
        assert status.startswith("R"), f"git did not call this a rename: {status!r}"
        result = _run_gate(repo)
        assert result.returncode == 1
        assert "test_b.py" in result.stderr

    def test_a_reindented_legacy_file_is_not_re_presented(self, tmp_path):
        """Wrapping module-level tests in a class changes no behaviour and
        re-presents every line as added. 136 of 391 test files carry at least
        one legacy hit, so this is what teaches a suite to reach for
        --no-verify."""
        repo = _seed_repo(tmp_path, self.LEGACY)
        (repo / "tests" / "test_a.py").write_text(
            "import time\n\n\nclass TestGroup:\n    def test_one(self):\n        time.sleep(3)\n",
            encoding="utf-8",
        )
        subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
        assert _run_gate(repo).returncode == 0

    def test_one_deletion_forgives_one_copy_and_no_more(self, tmp_path):
        """Why the moved side is a multiset and not a set. One line left and
        two identical ones arrived, so one of them is new however alike they
        read, and a set would forgive both."""
        repo = _seed_repo(tmp_path, self.LEGACY)
        (repo / "tests" / "test_a.py").write_text(
            "import time\n\n\nclass TestGroup:\n    def test_one(self):\n        time.sleep(3)\n"
            "\n    def test_two(self):\n        time.sleep(3)\n",
            encoding="utf-8",
        )
        subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
        result = _run_gate(repo)
        assert result.returncode == 1
        assert "test_a.py:9" in result.stderr
        assert "test_a.py:6" not in result.stderr

    def test_a_new_sleep_in_a_reindented_file_is_still_scored(self, tmp_path):
        """The control on the arm above, and the arm that stops the fix from
        being 'score nothing'. The moved line is forgiven and the new one is
        not, in the same diff."""
        repo = _seed_repo(tmp_path, self.LEGACY)
        (repo / "tests" / "test_a.py").write_text(
            "import time\n\n\nclass TestGroup:\n    def test_one(self):\n        time.sleep(3)\n"
            "\n    def test_two(self):\n        time.sleep(9)\n",
            encoding="utf-8",
        )
        subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
        result = _run_gate(repo)
        assert result.returncode == 1
        assert "9s" in result.stderr
        assert "3s" not in result.stderr

    def test_a_non_ascii_filename_is_scored(self, tmp_path):
        """git quotes and octal-escapes a non-ASCII path by default, so the
        header reads `"b/tests/test_caf\\303\\251.py"` and `removeprefix("b/")`
        leaves the quote in place. Nothing downstream matches that path, so
        every finding in the file is dropped and the gate returns clean."""
        repo = _seed_repo(tmp_path, self.LEGACY)
        (repo / "tests" / "test_café.py").write_text(
            "import time\n\n\ndef test_accented():\n    time.sleep(5)\n", encoding="utf-8"
        )
        subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
        result = _run_gate(repo)
        assert result.returncode == 1, (
            "the gate passed a staged file named test_café.py carrying a 5s "
            "sleep. Expected a refusal: the sleep rule does not care what the "
            "file is called, so a clean result means the path never matched."
        )
        assert "5s" in result.stderr


@pytest.mark.medium
class TestTheRangeArgument:
    """--range is the calibration instrument rather than the hook path, which
    is exactly why a quiet clean run from it is expensive: it is the command
    anyone reaches for to ask how big the debt is.
    """

    PADDING = "def test_pad():\n" + "    assert True\n" * 11

    def _two_commits(self, tmp_path: Path) -> Path:
        repo = _seed_repo(tmp_path, self.PADDING)
        (repo / "tests" / "test_a.py").write_text(
            self.PADDING + "\n\nimport time\n\n\ndef test_late():\n    time.sleep(4)\n",
            encoding="utf-8",
        )
        _commit(repo, "add a sleep")
        return repo

    def test_a_two_dot_range_scores_the_commit(self, tmp_path):
        """The control. The fix must refuse the broken form without disarming
        the working one, and nothing pinned this path before."""
        result = _run_gate(self._two_commits(tmp_path), "--range", "HEAD~1..HEAD")
        assert result.returncode == 1
        assert "4s" in result.stderr

    def test_a_single_rev_is_refused_rather_than_returning_clean(self, tmp_path):
        """`git diff HEAD~1` compares HEAD~1 to the WORKING TREE, so the line
        numbers come from the tree while `git show HEAD~1:path` supplies the
        source they are looked up in. The sleep's line exists in one and not
        the other, so the finding is dropped and the run exits 0 on a tree that
        has the defect. Refusing beats guessing which side the caller meant."""
        result = _run_gate(self._two_commits(tmp_path), "--range", "HEAD~1")
        assert result.returncode != 0
        assert "4s" not in result.stderr, "it found the sleep, so this arm proves nothing"
        assert "base..head" in result.stderr

    def test_an_empty_side_is_refused_rather_than_returning_clean(self, tmp_path):
        """`..HEAD` carries the two dots the guard looks for and still means
        nothing: git reads the empty side as HEAD, so it diffs HEAD against
        HEAD and the gate reports clean on a tree that has the defect."""
        result = _run_gate(self._two_commits(tmp_path), "--range", "..HEAD")
        assert result.returncode != 0, (
            "`--range ..HEAD` exited 0 on a repo whose HEAD adds a 4s sleep. "
            "Expected a refusal: an empty side makes both ends HEAD, so the "
            "diff is empty and the clean result says nothing about the tree."
        )
        assert "4s" not in result.stderr, "it found the sleep, so this arm proves nothing"

    def test_a_range_git_cannot_resolve_is_refused_rather_than_returning_clean(self, tmp_path):
        """The false-clean shape one layer down. `git diff` exits 128 on an
        unknown rev and prints nothing to stdout, and an empty diff parses to
        no findings, so the gate turns git's hard failure into a pass."""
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
        assert "4s" not in result.stderr, "it found the sleep, so this arm proves nothing"

    def test_a_missing_head_is_refused_too(self, tmp_path):
        """The mirror of the empty base, and it fails differently rather than
        harmlessly: git reads `HEAD~1..` as `HEAD~1..HEAD` and diffs something
        real, while the gate is left with no rev to read the source from."""
        result = _run_gate(self._two_commits(tmp_path), "--range", "HEAD~1..")
        assert result.returncode != 0, (
            "`--range HEAD~1..` exited 0. Expected a refusal: git fills the "
            "empty end in and the gate does not, so the two disagree about "
            "which blob the line numbers belong to."
        )

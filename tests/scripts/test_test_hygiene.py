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
import sys
from pathlib import Path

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

    def test_a_zero_sleep_is_a_scheduler_yield_and_passes(self):
        source = _source("import asyncio", "async def test_x():", "    await asyncio.sleep(0)")
        assert _rules(source) == []

    def test_a_computed_duration_is_not_flagged(self):
        """Accepted imprecision. Firing on `sleep(interval)` when the caller
        passes zero would teach everyone to reach for the pragma, which is the
        failure mode the comment budget was calibrated to avoid."""
        source = _source("import asyncio", "async def test_x():", "    await asyncio.sleep(gap)")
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

    def test_the_failure_message_is_not_scored(self):
        """The message is diagnostics, not a claim about behaviour."""
        source = _source("def test_x():", "    assert feed.ready(), feed._last_error")
        assert _rules(source) == []

    def test_a_private_module_function_is_not_scored(self):
        """The rule is about private STATE. Calling a private function by name
        is a different argument, and not one this gate settles."""
        source = _source("def test_x():", "    assert _floor_minute(60) == 60")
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

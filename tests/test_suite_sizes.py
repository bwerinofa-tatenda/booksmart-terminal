"""Pin the test-size taxonomy: the directory sets the default, an explicit
marker beats it, every size carries a timeout, and the default run excludes
large.

Sizes are Google's (Test Sizes, 2010-12-13): a small test opens no socket,
starts no process, and does not sleep. The taxonomy is only worth having if it
is enforced, which is why the timeout table is pinned here alongside the
mapping. Rulings and the measurements behind the numbers:
tasks/testing-doctrine-2026-09-02.md.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[1]


def _conftest():
    spec = importlib.util.spec_from_file_location(
        "booksmart_tests_conftest", _ROOT / "tests" / "conftest.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sizes = _conftest()


class TestTheDirectorySetsTheDefault:
    def test_a_test_at_the_root_of_tests_is_small(self):
        assert sizes.size_of(("test_svi.py",), declared=frozenset()) == "small"

    def test_a_test_under_integration_is_medium(self):
        parts = ("integration", "test_monitoring_bridge.py")
        assert sizes.size_of(parts, declared=frozenset()) == "medium"

    def test_a_test_under_e2e_is_large(self):
        parts = ("e2e", "test_ws_contract.py")
        assert sizes.size_of(parts, declared=frozenset()) == "large"

    def test_an_unrecognised_directory_is_small(self):
        parts = ("indicators", "test_refill.py")
        assert sizes.size_of(parts, declared=frozenset()) == "small"


class TestAnExplicitMarkerWins:
    def test_a_root_test_may_declare_itself_medium(self):
        parts = ("test_suite_sizes.py",)
        assert sizes.size_of(parts, declared=frozenset({"medium"})) == "medium"

    def test_an_e2e_test_may_declare_itself_small(self):
        """The directory default is a default, not a ceiling. A pure helper
        test living beside the e2e suite should not pay a 900 second budget."""
        parts = ("e2e", "test_url_builder.py")
        assert sizes.size_of(parts, declared=frozenset({"small"})) == "small"

    def test_declaring_two_sizes_is_an_error(self):
        """Silently picking one would make the timeout a coin flip."""
        with pytest.raises(ValueError, match="more than one size"):
            sizes.size_of(("test_x.py",), declared=frozenset({"small", "large"}))


class TestEverySizeIsBudgeted:
    def test_the_three_sizes_are_exactly_small_medium_large(self):
        assert sizes.SIZES == ("small", "medium", "large")

    def test_the_budgets_are_thirty_three_hundred_and_nine_hundred_seconds(self):
        """The one whole-object comparison in this file, because the table IS
        the contract. Every other arm here derived its expectation from
        `TIMEOUT_SECONDS` itself, so 29/299/899 left all seventeen green:
        measured, and it is the change detector the file exists to forbid.

        A budget is what makes the taxonomy more than a wish, and the numbers
        are not arbitrary. 30 s found a 122.43 s test declared small on the
        hook's first run. 300 s and 900 s are the tiers a localhost round trip
        and a full stack are allowed.
        """
        assert sizes.TIMEOUT_SECONDS == {"small": 30, "medium": 300, "large": 900}

    def test_the_budgets_increase_with_the_size(self):
        budgets = [sizes.TIMEOUT_SECONDS[s] for s in sizes.SIZES]
        assert budgets == sorted(budgets) and len(set(budgets)) == 3


class TestTheHookAppliesTheBudget:
    """Resolved on this file's own collected items, so the hook itself runs.
    A table nobody applies is a comment.
    """

    def test_a_root_test_is_marked_small_and_budgeted_at_the_small_timeout(self, request):
        assert request.node.get_closest_marker("small") is not None
        assert request.node.get_closest_marker("timeout").args[0] == sizes.TIMEOUT_SECONDS["small"]

    @pytest.mark.medium
    def test_a_declared_medium_test_is_budgeted_at_the_medium_timeout(self, request):
        assert request.node.get_closest_marker("timeout").args[0] == sizes.TIMEOUT_SECONDS["medium"]


@pytest.mark.timeout(11)
class TestAHandWrittenTimeoutSurvivesTheHook:
    """Declared on the CLASS, which is the only arm that bites. A
    function-level `timeout` marker sits ahead of the hook's appended one in
    `own_markers` and wins whatever the hook does, so an arm written that way
    passes even when the guard is deleted. Measured: that mutant survived.
    """

    def test_the_hook_leaves_it_alone(self, request):
        assert request.node.get_closest_marker("timeout").args[0] == 11


@pytest.mark.medium
class TestTheDefaultRunExcludesLarge:
    """Resolved through a real pytest process, because the thing being pinned
    is what the configured command actually selects. Asserting on the ini file
    would pass while the option was spelled wrong.
    """

    @staticmethod
    def _collected_e2e_ids(*args: str) -> list[str]:
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/e2e", "--collect-only", "-q", *args],
            cwd=_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        return [ln for ln in proc.stdout.splitlines() if ln.startswith("tests/e2e/")]

    # The files that need a running stack. They are the whole of what
    # `not large` should be removing, and this arm is what caught the fourth
    # arriving unannounced when the live UOA test moved out of a medium module.
    LIVE_STACK = (
        "test_pipeline.py",
        "test_rithmic.py",
        "test_stability.py",
        "test_uoa_live.py",
    )

    # And the four classes that want it from inside a file whose other three
    # classes do not. That split is why the marks there are per class.
    LIVE_STACK_CLASSES = (
        "TestMarketHolidayContract",
        "TestSignalCreatedContract",
        "TestEventTypeRouting",
        "TestMockLiveAlignment",
    )

    def test_the_live_stack_files_are_deselected_by_default(self):
        stems = [line.split("::")[0].rsplit("/", 1)[-1] for line in self._collected_e2e_ids()]
        assert [stem for stem in stems if stem in self.LIVE_STACK] == []

    def test_the_hermetic_e2e_files_are_in_the_default_run(self):
        """63 of the 89 tests under e2e PASS with nothing running, so
        deselecting the directory took a WebSocket auth gate and a UOA
        contract out of the project's verification gate. The premise was that
        they only ever reached a skip; measurement refuted it."""
        stems = {line.split("::")[0].rsplit("/", 1)[-1] for line in self._collected_e2e_ids()}
        assert {"test_ws_auth_gate.py", "test_uoa_contract.py"} <= stems

    def test_nothing_else_under_e2e_is_deselected(self):
        """Naming the two whole files left the class marks unpinned, and 33 of
        the 63 recovered tests come from three classes. Dropping one of those
        marks loses 11 tests from the gate and every other arm here stays
        green: the mutant survived until this arm existed."""
        # Compared without the parameter id. The two collections are separate
        # processes, and one test is parametrized over a freshly salted scrypt
        # hash, so its id differs between them and every id was a phantom.
        def key(node: str) -> str:
            return node.split("[")[0]

        every = {key(node) for node in self._collected_e2e_ids("-m", "small or medium or large")}
        deselected = every - {key(node) for node in self._collected_e2e_ids()}
        assert deselected, "the default run collected everything, so this proves nothing"
        for node in sorted(deselected):
            path, _, rest = node.partition("::")
            stem = path.rsplit("/", 1)[-1]
            owner = rest.split("::")[0]
            assert stem in self.LIVE_STACK or owner in self.LIVE_STACK_CLASSES, node

    def test_the_e2e_suite_is_still_reachable_by_asking_for_large(self):
        assert self._collected_e2e_ids("-m", "large") != []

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

    def test_each_size_has_a_timeout(self):
        assert set(sizes.TIMEOUT_SECONDS) == set(sizes.SIZES)

    def test_the_budgets_increase_with_the_size(self):
        budgets = [sizes.TIMEOUT_SECONDS[s] for s in sizes.SIZES]
        assert budgets == sorted(budgets) and len(set(budgets)) == 3


@pytest.mark.medium
class TestTheDefaultRunExcludesLarge:
    """Resolved through a real pytest process, because the thing being pinned
    is what the configured command actually selects. Asserting on the ini file
    would pass while the option was spelled wrong.
    """

    @staticmethod
    def _collect(*args: str) -> str:
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/e2e", "--collect-only", "-q", *args],
            cwd=_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        return proc.stdout

    def test_the_e2e_suite_is_deselected_by_default(self):
        assert "/1 error" not in self._collect()
        assert "0 tests collected" in self._collect()

    def test_the_e2e_suite_is_still_reachable_by_asking_for_large(self):
        out = self._collect("-m", "large")
        assert "tests collected" in out
        assert "0 tests collected" not in out

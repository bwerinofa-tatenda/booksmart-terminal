"""Pytest template for BookSmart.

Copy this file's structure into `tests/` and replace the placeholders with a
real subject, fixtures, and assertions. The examples are intentionally skipped
so this template remains runnable if executed directly by mistake.
"""

from __future__ import annotations

import pytest


class TestFeatureName:
    def test_happy_path(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Describe the externally observable behavior."""
        pytest.skip("Template only: replace with real setup, action, and assertions")

    @pytest.mark.parametrize(
        ("raw_value", "expected"),
        [
            ("example-a", "expected-a"),
            ("example-b", "expected-b"),
        ],
    )
    def test_input_normalization(self, raw_value: str, expected: str) -> None:
        """Prefer parameterization for stable input/output coverage."""
        pytest.skip(
            f"Template only: replace with real subject logic for {raw_value} -> {expected}"
        )

    @pytest.mark.asyncio
    async def test_async_flow(self) -> None:
        """Use the asyncio marker only on async tests that need it."""
        pytest.skip("Template only: replace with real async assertions")


def test_regression_case() -> None:
    """Write one focused test for the exact bug being fixed."""
    pytest.skip("Template only: replace with the concrete regression scenario")

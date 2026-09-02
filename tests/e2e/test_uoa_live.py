"""UOA checks against a BookSmart server that is already running.

Split out of `test_uoa_e2e.py` so it can carry a size of its own. That module
declares `medium` at module level, and a second size on one function raises
(`tests/conftest.py:size_of`), so the only way to give this test the `large` it
needs was to move it. It carries no size marker: `tests/e2e` defaults to large.

Run with `PYTHONPATH=src python -m pytest tests/e2e/test_uoa_live.py -m large`
against a running stack. The default gate is `-m "not large"`, so it is
deselected there rather than skipped (D497 C7).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from tests.e2e.conftest import WSTestClient


async def test_live_uoa_status_on_connect(ws_client: "WSTestClient") -> None:
    """Test UOA_STATUS is received on connect to live server."""
    try:
        status = await ws_client.wait_for_event("UOA_STATUS", timeout=5.0)
        assert "degraded" in status
        assert "message" in status
        assert isinstance(status["degraded"], bool)
    except TimeoutError:
        pytest.fail("UOA_STATUS not received within timeout")

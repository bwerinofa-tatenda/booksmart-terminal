"""A3 step 4: the heatmap size ceiling, and the instrument that reads it.

Gate 2 M6 in one line: rev 2 added an 8 GiB ceiling as a new guard with no test
and no reachable instrument, which is exactly the shape ``pin-the-defect``
exists to refuse. A ceiling nothing asserts is a comment.

This directory is created by this step. It holds threshold assertions rather
than the whole of the monitoring service, which ``tests/test_monitoring.py``
already covers at length; the split is by subject, so a later reader looking
for "what does the service alert on" has one file to open.
"""

from __future__ import annotations

from unittest.mock import AsyncMock

from booksmart.monitoring.registry import MetricsRegistry
from booksmart.monitoring.service import MonitoringService


def _service() -> MonitoringService:
    """Default settings, because the ceiling must not need configuring."""
    bot = AsyncMock()
    bot.broadcast_monitoring = AsyncMock()
    return MonitoringService(bot=bot, registry=MetricsRegistry())


def _threshold(service: MonitoringService, key: str) -> dict:
    matches = [t for t in service._thresholds if t["key"] == key]
    assert len(matches) == 1, f"expected exactly one {key} threshold, got {len(matches)}"
    return matches[0]


def test_heatmap_columns_carries_a_size_ceiling() -> None:
    """The gauge is per table, so the threshold has to be per table too.

    ``_collect_db_metric`` publishes ``db.hypertable_size.<table>`` one key per
    table, deliberately, so a shared ``db.hypertable_size`` key cannot say which
    table grew. A threshold keyed on the bare prefix would match nothing.
    """
    threshold = _threshold(_service(), "db.hypertable_size.heatmap_columns")

    assert threshold["op"] == "gt"
    # 8 GiB, binary. Not 8e9: the difference is 590 MB, which is most of a day
    # of tier 0 at 1 Hz, so the decimal form fires late rather than merely
    # differently.
    assert threshold["value"] == 8 * 1024**3

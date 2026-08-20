"""#154 layer 1, second half: the sequence counters have to leave the process.

`6f48039` added seven counters to `NatsFeed.get_status()`. `_collect_feed_metric`
enumerates the gauges it publishes one by one rather than iterating the status
dict, so a new status key reaches nothing until a line is added for it, and the
numbers would be readable only from `docker logs`. That is `6e5a747` again, which
is the precedent D296 names: a counter built to answer a question, exposed
nowhere, and so unable to answer it.

These tests pin the export. The load-bearing one is the third: a feed that does
not report the counters must publish no gauge at all, because a zero written for
a feed that never measured anything reads as "measured, and clean".
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from booksmart.monitoring.registry import MetricsRegistry
from booksmart.monitoring.service import MonitoringService

_OUTCOMES = ("first", "absent", "repeat", "advance", "gap", "backwards", "missing")


def _make_feed(**overrides):
    """A NatsFeed-shaped mock whose status carries the #154 counters."""
    status = {
        "connected": True,
        "bridge.state": "STREAMING",
        "bridge.mbo_count": 25000,
        "mbo_sequence.first": 1,
        "mbo_sequence.absent": 0,
        "mbo_sequence.repeat": 24000,
        "mbo_sequence.advance": 900,
        "mbo_sequence.gap": 97,
        "mbo_sequence.backwards": 2,
        "mbo_sequence.missing": 431,
        "mbo_sequence.by_instrument": {"GCZ6": {"gap": 97, "missing": 431}},
        # Carried because the real status has it, and because it is the tell
        # for a lost prefix filter: a bool is an int, so a filter that keeps
        # every numeric value publishes this one under an "unknown" component.
        "warming_up": False,
    }
    status.update(overrides)
    feed = MagicMock()
    type(feed).__name__ = "NatsFeed"
    feed.is_connected = MagicMock(return_value=True)
    feed.get_status = MagicMock(return_value=status)
    return feed


def _make_service(feed):
    registry = MetricsRegistry()
    bot = AsyncMock()
    bot.broadcast_monitoring = AsyncMock()
    return MonitoringService(bot=bot, registry=registry, feed=feed), registry


def _sequence_points(registry):
    return {p.metric_name: p.value for p in registry.flush() if p.component == "mbo_sequence"}


@pytest.mark.asyncio
async def test_every_counter_is_published_not_only_the_anomalies():
    """All seven, and the reason is that four of them are the denominator.

    `first`, `absent`, `repeat`, `advance`, `gap` and `backwards` are exclusive
    over MBO ticks, so a loss rate can only be computed if the ordinary outcomes
    are exported alongside the anomalies. Publishing `gap` alone gives a number
    with nothing to divide it by.
    """
    svc, registry = _make_service(_make_feed())

    await svc._collect_feed_metric()
    flushed = registry.flush()
    points = {p.metric_name: p.value for p in flushed if p.component == "mbo_sequence"}

    assert set(points) == set(_OUTCOMES)
    assert points["gap"] == 97.0
    assert points["missing"] == 431.0
    assert points["absent"] == 0.0
    assert points["advance"] == 900.0

    # And nothing but the prefixed keys. `MetricsRegistry._split_key` files a
    # key with no dot under the component "unknown", so anything there means
    # the prefix stopped selecting and the whole status dict is being exported.
    assert not [p for p in flushed if p.component == "unknown"]


@pytest.mark.asyncio
async def test_the_per_instrument_detail_is_not_published_as_a_gauge():
    """`mbo_sequence.by_instrument` is a nested dict, and the block that would
    publish it sits inside a blanket `except Exception: pass`.

    So passing it to `float()` does not raise loudly: it silently abandons the
    rest of the block, taking every bridge gauge declared below it. The dict has
    to be skipped by a test on its type, not by luck of ordering.
    """
    svc, registry = _make_service(_make_feed())

    await svc._collect_feed_metric()
    points = registry.flush()

    assert not [p for p in points if p.metric_name == "by_instrument"]
    bridge = [p for p in points if p.component == "bridge" and p.metric_name == "mbo_count"]
    assert len(bridge) == 1
    assert bridge[0].value == 25000.0


@pytest.mark.asyncio
async def test_a_feed_that_does_not_measure_publishes_no_gauge():
    """The control, and the one that decides whether the export is honest.

    Only NatsFeed decodes MBO. If the synthetic and replay feeds published a
    zero for every counter, the gauge would say "no gaps" for a process that
    never looked, which is the failure mode the whole item exists to remove.
    """
    feed = MagicMock()
    type(feed).__name__ = "SyntheticFeed"
    feed.is_connected = MagicMock(return_value=True)
    feed.get_status = MagicMock(return_value={"connected": True})

    svc, registry = _make_service(feed)
    await svc._collect_feed_metric()

    assert _sequence_points(registry) == {}

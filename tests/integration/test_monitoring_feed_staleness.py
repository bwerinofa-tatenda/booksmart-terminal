"""Feed-staleness alarm (#119) — the 2026-07-27 blackout signature.

On 2026-07-27 the tick feed went dark from 16:59:18 to 20:35:08 UTC (3h35m50s)
and no alert fired. ``feed.connected`` and ``bridge.connected`` both read 1.0 for
the entire outage: the NATS link was healthy and the bridge kept publishing
``rithmic.status`` with state STREAMING, because neither of those measures
whether Rithmic is actually sending anything. The blackout was the endpoint of a
day of flapping on the same gateway — eight separate multi-minute gaps, each
beginning within ~100ms across all three products and ending on the same second.

The central test here is the CONTROL: it drives the exact blackout signature
through ``_collect_cycle`` and asserts both pre-existing alarms stay silent while
the new rule fires. That is what makes the new rule demonstrably load-bearing
rather than merely additional.

Assertions resolve the threshold out of the production ``_THRESHOLDS`` list and
drive the real collector, so a retune moves the tests with it and none of them
can pass against a private copy of the rule.
"""

from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from booksmart.monitoring.registry import MetricsRegistry
from booksmart.monitoring.service import _THRESHOLDS, MonitoringService

KEY = "feed.last_tick_age_seconds"

# Resolved from production, never hardcoded: these tests must follow a retune.
_RULE = next(r for r in _THRESHOLDS if r["key"] == KEY)
_LIMIT = float(_RULE["value"])

# Measured on 2026-07-27 over open-and-connected windows: the worst gap between
# consecutive quotes on the thinnest instrument (GCQ6, overnight Globex). ES was
# 6.6s and NQ 2.2s. This is EVIDENCE, not configuration — the assertion below
# pins that it is not the threshold, so a future retune down to 15s would fail
# loudly instead of silently making this test vacuous.
_MEASURED_WORST_LEGIT_GAP_S = 15.0


def test_measured_gap_is_not_the_threshold():
    """Guard the guard: the quiet-market case must sit strictly below the limit.

    If someone retunes the rule to at-or-below the worst measured legitimate
    gap, ``test_quiet_market_does_not_fire`` would still pass while the alarm
    started paging on ordinary overnight gold. This fails first and says why.
    """
    assert _MEASURED_WORST_LEGIT_GAP_S < _LIMIT, (
        f"threshold {_LIMIT}s is at or below the worst measured legitimate "
        f"quote gap ({_MEASURED_WORST_LEGIT_GAP_S}s) — the alarm would fire on "
        f"a merely illiquid instrument"
    )


def _make_feed(
    *,
    age,
    waited=None,
    connected=True,
    bridge_state="STREAMING",
    queue_depth=0,
    overflow_drops=0,
):
    """A feed wearing the blackout signature: link up, source silent.

    ``waited`` is seconds since we last published subscribe commands. It is the
    only thing that separates a cold open from a feed that asked for data and
    was never given any, so it is what the collector falls back to when ``age``
    is None. None means we have not asked for anything yet.

    Set explicitly rather than left to MagicMock: an auto-created attribute is
    callable and returns a MagicMock, which the collector would try to float().
    """
    feed = MagicMock()
    feed.is_connected = MagicMock(return_value=connected)
    feed.last_tick_age_seconds = MagicMock(return_value=age)
    feed.seconds_since_subscribe = MagicMock(return_value=waited)
    feed.get_status = MagicMock(
        return_value={
            "connected": connected,
            "bridge.state": bridge_state,
            "event_queue_depth": queue_depth,
            "queue_overflow_drops": overflow_drops,
            "last_tick_age_seconds": age,
        }
    )
    return feed


def _make_service(feed):
    bot = AsyncMock()
    bot.broadcast_monitoring = AsyncMock()
    registry = MetricsRegistry()
    svc = MonitoringService(bot=bot, registry=registry, feed=feed)
    return svc, bot, registry


@contextmanager
def _patch_db(market_open):
    """Patch DB + market hours. ``market_open`` may be a bool or a callable."""
    fake_session = MagicMock()
    fake_session.flush = AsyncMock()
    fake_session.rollback = AsyncMock()
    mock_ctx = AsyncMock()
    mock_ctx.__aenter__ = AsyncMock(return_value=fake_session)
    mock_ctx.__aexit__ = AsyncMock(return_value=False)

    gate = market_open if callable(market_open) else (lambda *a, **k: market_open)

    with (
        patch(
            "booksmart.monitoring.service.pg_health_check",
            new_callable=AsyncMock,
            return_value=True,
        ),
        patch("booksmart.monitoring.service.get_pg_session", return_value=mock_ctx),
        patch("booksmart.monitoring.service._market_open", side_effect=gate),
    ):
        yield


def _alerts(bot):
    return [c[0][0].text for c in bot.broadcast_monitoring.call_args_list]


def _stale_alerts(bot):
    return [m for m in _alerts(bot) if "FEED STALE" in m]


async def _run_cycles(svc, offsets, t0):
    with patch("booksmart.monitoring.service.datetime") as mock_dt:
        for offset in offsets:
            mock_dt.now.return_value = t0 + timedelta(seconds=offset)
            await svc._collect_cycle()


# Monday 2026-07-27 18:00 UTC = 14:00 ET — inside RTH for all three products,
# clear of the 16:15 equity halt and the 17:00 maintenance break.
T0 = datetime(2026, 7, 27, 18, 0, tzinfo=timezone.utc)


class TestBlackoutSignature:
    @pytest.mark.asyncio
    async def test_stale_feed_fires_critical(self):
        """The 3h36m outage, driven through the real collection cycle."""
        svc, bot, _ = _make_service(_make_feed(age=3600.0))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30], T0)

        fired = _stale_alerts(bot)
        assert len(fired) == 1
        assert "CRITICAL" in fired[0]
        assert "3600" in fired[0]

    @pytest.mark.asyncio
    async def test_pre_existing_alarms_stay_silent(self):
        """THE CONTROL — why 3h36m went unnoticed.

        Same signature. Both connectivity gauges read 1.0 and neither legacy
        alert fires, so the staleness rule is the only thing standing between a
        dark feed and silence. If this ever starts failing because one of the
        old alarms began catching it, the new rule's justification changes and
        that should be a deliberate decision, not a quiet one.
        """
        svc, bot, registry = _make_service(_make_feed(age=3600.0))

        await svc._collect_feed_metric()
        gauges = {f"{p.component}.{p.metric_name}": p.value for p in registry.flush()}

        assert gauges["feed.connected"] == 1.0
        assert gauges["bridge.connected"] == 1.0
        assert gauges[KEY] == 3600.0

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30], T0)

        msgs = _alerts(bot)
        assert not any("Feed disconnected" in m for m in msgs)
        assert not any("Rithmic bridge unreachable" in m for m in msgs)
        assert len(_stale_alerts(bot)) == 1

    @pytest.mark.asyncio
    async def test_not_fired_on_a_single_cycle(self):
        """One violating observation only records first-seen."""
        svc, bot, _ = _make_service(_make_feed(age=3600.0))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0], T0)

        assert _stale_alerts(bot) == []
        assert KEY in svc._alert_state


class TestFeedThatNeverStarted:
    """The 2026-08-12 outage: a feed that asked for data and never got any.

    The products restarted and published their subscribe commands into a 21s
    window in which the bridge was dead, so NATS core discarded them. Not one
    tick arrived for the whole process lifetime, which made
    ``last_tick_age_seconds()`` return None forever, which left the gauge unset,
    which made ``_evaluate_thresholds`` skip the rule. The desk was dark 5h11m
    and this alarm never fired.

    A feed that dies mid-session pages in ~150-180s. A feed that never starts
    has to page too, or the alarm is absent in the worse of the two cases.
    """

    @pytest.mark.asyncio
    async def test_waiting_since_subscribe_fires_critical(self):
        svc, bot, _ = _make_service(_make_feed(age=None, waited=1200.0))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30], T0)

        fired = _stale_alerts(bot)
        assert len(fired) == 1
        assert "CRITICAL" in fired[0]
        assert "1200" in fired[0]

    @pytest.mark.asyncio
    async def test_a_real_tick_age_is_preferred_over_the_wait(self):
        """The wait is a fallback, not a replacement.

        Once a tick has arrived, its age is the better measure: it keeps
        counting from the last data, whereas the subscribe clock is reset by a
        bridge-restart resubscribe and would read as freshness we do not have.
        """
        svc, _bot, registry = _make_service(_make_feed(age=3600.0, waited=5.0))

        await svc._collect_feed_metric()
        gauges = {f"{p.component}.{p.metric_name}": p.value for p in registry.flush()}

        assert gauges[KEY] == 3600.0


class TestNoFalseFire:
    @pytest.mark.asyncio
    async def test_quiet_market_does_not_fire(self):
        """A thin instrument between quotes is not an outage."""
        svc, bot, _ = _make_service(_make_feed(age=_MEASURED_WORST_LEGIT_GAP_S))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30, 60, 121, 300], T0)

        assert _stale_alerts(bot) == []

    @pytest.mark.asyncio
    async def test_threshold_boundary_is_exclusive(self):
        """Op is 'gt': exactly at the limit must not fire, just over must."""
        at_limit, _bot_a, _ = _make_service(_make_feed(age=_LIMIT))
        over, bot_o, _ = _make_service(_make_feed(age=_LIMIT + 0.1))

        with _patch_db(market_open=True):
            await _run_cycles(at_limit, [0, 30], T0)
            await _run_cycles(over, [0, 30], T0)

        assert _stale_alerts(_bot_a) == []
        assert len(_stale_alerts(bot_o)) == 1

    @pytest.mark.asyncio
    async def test_before_any_subscribe_cannot_fire(self):
        """Nothing has been asked for, so nothing can be late.

        This is the honest half of what test_cold_start_cannot_fire used to
        assert. That test used "no tick yet this lifetime" as the quiet
        condition and ran cycles out to an hour with the market open, which is
        the 2026-08-12 outage exactly, asserted as correct. The quiet condition
        is narrower: we have not published a subscribe command yet.
        """
        svc, bot, registry = _make_service(_make_feed(age=None, waited=None))

        await svc._collect_feed_metric()
        keys = {f"{p.component}.{p.metric_name}" for p in registry.flush()}
        assert KEY not in keys

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30, 121, 600, 3600], T0)

        assert _stale_alerts(bot) == []
        assert KEY not in svc._alert_state

    @pytest.mark.asyncio
    async def test_cold_open_waiting_for_the_first_tick_does_not_fire(self):
        """The case the old test was protecting, kept.

        We subscribed 5s ago and the first tick of the process has not landed.
        That is an ordinary cold open, not an outage.
        """
        svc, bot, _ = _make_service(_make_feed(age=None, waited=5.0))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30, 121, 600], T0)

        assert _stale_alerts(bot) == []

    @pytest.mark.asyncio
    async def test_market_closed_does_not_fire(self):
        """Overnight and weekends the source is silent by design."""
        svc, bot, _ = _make_service(_make_feed(age=36000.0))

        with _patch_db(market_open=False):
            await _run_cycles(svc, [0, 30, 121, 600], T0)

        assert _stale_alerts(bot) == []

    @pytest.mark.asyncio
    async def test_sustain_clock_does_not_survive_a_scheduled_break(self):
        """A break must reset the clock, not be counted as part of an outage.

        ES/NQ halt 16:15-16:30 ET and all three products halt 17:00-18:00 ET.
        ``_evaluate_thresholds`` skips a key that is absent from the snapshot
        WITHOUT clearing its state, so without an explicit pop a clock started
        before the halt would survive it and fire on the first cycle after
        reopen — an alert for a scheduled break, which is exactly the noise that
        trains an operator to ignore the channel.
        """
        svc, bot, _ = _make_service(_make_feed(age=3600.0))
        phase = {"open": True}

        with _patch_db(market_open=lambda *a, **k: phase["open"]):
            await _run_cycles(svc, [0], T0)  # open, stale → first-seen recorded
            assert KEY in svc._alert_state

            phase["open"] = False
            await _run_cycles(svc, [30], T0)  # halt → clock discarded
            assert KEY not in svc._alert_state

            phase["open"] = True
            await _run_cycles(svc, [900], T0)  # reopen, first cycle only records

        assert _stale_alerts(bot) == []
        assert KEY in svc._alert_state


class TestQueueDepthInstrumentation:
    @pytest.mark.asyncio
    async def test_queue_depth_exported(self):
        """#118: the indicator path's backlog is observable, no threshold yet."""
        svc, _, registry = _make_service(_make_feed(age=1.0, queue_depth=4321))

        await svc._collect_feed_metric()
        gauges = {f"{p.component}.{p.metric_name}": p.value for p in registry.flush()}
        assert gauges["feed.event_queue_depth"] == 4321.0

    @pytest.mark.asyncio
    async def test_queue_depth_absent_when_feed_does_not_report_it(self):
        feed = MagicMock()
        feed.is_connected = MagicMock(return_value=True)
        feed.last_tick_age_seconds = MagicMock(return_value=1.0)
        feed.get_status = MagicMock(
            return_value={"connected": True, "bridge.state": "STREAMING"}
        )
        svc, _, registry = _make_service(feed)

        await svc._collect_feed_metric()
        keys = {f"{p.component}.{p.metric_name}" for p in registry.flush()}
        assert "feed.event_queue_depth" not in keys

    @pytest.mark.asyncio
    async def test_overflow_drops_exported(self):
        """#68 fix 2: how much was destroyed, not just how deep the backlog got.

        D141 found this count readable only from a 60 s log line, so there was
        no way to ask how much market data ES had lost over any window.
        """
        svc, _, registry = _make_service(_make_feed(age=1.0, overflow_drops=8137))

        await svc._collect_feed_metric()
        gauges = {f"{p.component}.{p.metric_name}": p.value for p in registry.flush()}
        assert gauges["feed.queue_overflow_drops"] == 8137.0

    @pytest.mark.asyncio
    async def test_a_healthy_feed_still_writes_a_zero(self):
        """GC loses nothing, and that has to be readable as 0 rather than as silence.

        An absent series and a healthy one look identical — the #118 gotcha
        (a gauge queried under the wrong name read exactly like code that had
        never shipped).
        """
        svc, _, registry = _make_service(_make_feed(age=1.0, overflow_drops=0))

        await svc._collect_feed_metric()
        gauges = {f"{p.component}.{p.metric_name}": p.value for p in registry.flush()}
        assert gauges["feed.queue_overflow_drops"] == 0.0

    @pytest.mark.asyncio
    async def test_overflow_drops_absent_when_feed_does_not_report_it(self):
        feed = MagicMock()
        feed.is_connected = MagicMock(return_value=True)
        feed.last_tick_age_seconds = MagicMock(return_value=1.0)
        feed.get_status = MagicMock(
            return_value={"connected": True, "bridge.state": "STREAMING"}
        )
        svc, _, registry = _make_service(feed)

        await svc._collect_feed_metric()
        keys = {f"{p.component}.{p.metric_name}" for p in registry.flush()}
        assert "feed.queue_overflow_drops" not in keys


class TestStalenessGaugeIsIndependentOfBridgeCollection:
    @pytest.mark.asyncio
    async def test_gauge_survives_a_failing_get_status(self):
        """The alarm's input must not sit behind the bridge block's bare except.

        Bridge metrics are diagnostics and may fail silently; a CRITICAL alarm
        may not. Mutate ``get_status`` to raise and the staleness gauge must
        still be exported.
        """
        feed = _make_feed(age=3600.0)
        feed.get_status = MagicMock(side_effect=RuntimeError("bridge status boom"))
        svc, _, registry = _make_service(feed)

        await svc._collect_feed_metric()
        gauges = {f"{p.component}.{p.metric_name}": p.value for p in registry.flush()}

        assert gauges[KEY] == 3600.0
        assert "bridge.connected" not in gauges

"""Tests for the monitoring subsystem: registry, market hours, service, watchdog."""

from __future__ import annotations

import asyncio
import time
from collections import deque
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from sqlalchemy.exc import PendingRollbackError

from booksmart.monitoring.registry import MetricPoint, MetricsRegistry


class TestMetricPoint:
    def test_dataclass_fields(self):
        now = datetime.now(timezone.utc)
        mp = MetricPoint(time=now, component="feed", metric_name="latency_ms", value=42.0)
        assert mp.time == now
        assert mp.component == "feed"
        assert mp.metric_name == "latency_ms"
        assert mp.value == 42.0
        assert mp.labels == {}

    def test_dataclass_with_labels(self):
        mp = MetricPoint(
            time=datetime.now(timezone.utc),
            component="ai",
            metric_name="latency_ms",
            value=850.0,
            labels={"provider": "claude"},
        )
        assert mp.labels == {"provider": "claude"}


class TestMetricsRegistry:
    def test_record_and_flush(self):
        reg = MetricsRegistry()
        reg.record("feed.last_tick_age_ms", 1240.0)
        reg.record("ai.latency_ms", 850.0, labels={"provider": "claude"})

        points = reg.flush()
        assert len(points) == 2

        feed_point = next(p for p in points if p.component == "feed")
        assert feed_point.metric_name == "last_tick_age_ms"
        assert feed_point.value == 1240.0

        ai_point = next(p for p in points if p.component == "ai")
        assert ai_point.metric_name == "latency_ms"
        assert ai_point.labels == {"provider": "claude"}

    def test_flush_clears_transient_points(self):
        reg = MetricsRegistry()
        reg.record("feed.tick", 1.0)
        assert len(reg.flush()) == 1
        assert len(reg.flush()) == 0  # transient points cleared

    def test_gauges_persist_across_flush(self):
        reg = MetricsRegistry()
        reg.set_gauge("feed.connected", 1.0)

        points1 = reg.flush()
        assert len(points1) == 1
        assert points1[0].value == 1.0

        # Gauge persists
        points2 = reg.flush()
        assert len(points2) == 1
        assert points2[0].value == 1.0

    def test_gauge_overwrite(self):
        reg = MetricsRegistry()
        reg.set_gauge("feed.connected", 1.0)
        reg.set_gauge("feed.connected", 0.0)

        points = reg.flush()
        gauge_points = [p for p in points if p.metric_name == "connected"]
        assert len(gauge_points) == 1
        assert gauge_points[0].value == 0.0

    def test_mixed_records_and_gauges(self):
        reg = MetricsRegistry()
        reg.record("feed.tick", 1.0)
        reg.record("feed.tick", 2.0)
        reg.set_gauge("db.healthy", 1.0)

        points = reg.flush()
        # 2 transient + 1 gauge
        assert len(points) == 3

    def test_split_key_no_dot(self):
        reg = MetricsRegistry()
        reg.record("orphan", 99.0)
        points = reg.flush()
        assert points[0].component == "unknown"
        assert points[0].metric_name == "orphan"

    def test_split_key_multiple_dots(self):
        reg = MetricsRegistry()
        reg.record("feed.tick.sub.detail", 5.0)
        points = reg.flush()
        assert points[0].component == "feed"
        assert points[0].metric_name == "tick.sub.detail"

    def test_thread_safety(self):
        """Concurrent writes should not lose data."""
        import threading

        reg = MetricsRegistry()
        n = 500

        def writer(offset):
            for i in range(n):
                reg.record(f"t.metric_{offset}", float(i))

        threads = [threading.Thread(target=writer, args=(j,)) for j in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        points = reg.flush()
        assert len(points) == 4 * n


from booksmart.core.market_hours import CME_HOLIDAYS_2026, is_gc_market_open  # noqa: E402


class TestMarketHours:
    def _utc(self, year, month, day, hour=12, minute=0):
        return datetime(year, month, day, hour, minute, tzinfo=timezone.utc)

    # ── Normal trading hours ──────────────────────────────────────────────

    def test_monday_midday_open(self):
        # Mon 2026-04-06 12:00 UTC → open
        assert is_gc_market_open(self._utc(2026, 4, 6, 12, 0)) is True

    def test_wednesday_afternoon_open(self):
        assert is_gc_market_open(self._utc(2026, 4, 8, 15, 30)) is True

    # ── Daily maintenance break (21:00–22:00 UTC) ────────────────────────

    def test_maintenance_start_closed(self):
        assert is_gc_market_open(self._utc(2026, 4, 6, 21, 0)) is False

    def test_maintenance_mid_closed(self):
        assert is_gc_market_open(self._utc(2026, 4, 6, 21, 30)) is False

    def test_maintenance_end_minute_before_closed(self):
        assert is_gc_market_open(self._utc(2026, 4, 6, 21, 59)) is False

    def test_maintenance_end_open(self):
        assert is_gc_market_open(self._utc(2026, 4, 6, 22, 0)) is True

    # ── Weekend closure (Fri 21:00 → Sun 22:00) ─────────────────────────

    def test_friday_before_close_open(self):
        # Fri 2026-04-10 20:59 → open
        assert is_gc_market_open(self._utc(2026, 4, 10, 20, 59)) is True

    def test_friday_close_closed(self):
        # Fri 2026-04-10 21:00 → closed
        assert is_gc_market_open(self._utc(2026, 4, 10, 21, 0)) is False

    def test_saturday_closed(self):
        # Sat 2026-04-11 12:00 → closed
        assert is_gc_market_open(self._utc(2026, 4, 11, 12, 0)) is False

    def test_sunday_before_open_closed(self):
        # Sun 2026-04-12 21:59 → closed
        assert is_gc_market_open(self._utc(2026, 4, 12, 21, 59)) is False

    def test_sunday_open(self):
        # Sun 2026-04-12 22:00 → open
        assert is_gc_market_open(self._utc(2026, 4, 12, 22, 0)) is True

    # ── CME holidays ─────────────────────────────────────────────────────

    def test_new_years_day_closed(self):
        assert is_gc_market_open(self._utc(2026, 1, 1, 12, 0)) is False

    def test_christmas_closed(self):
        assert is_gc_market_open(self._utc(2026, 12, 25, 10, 0)) is False

    def test_good_friday_closed(self):
        assert is_gc_market_open(self._utc(2026, 4, 3, 14, 0)) is False

    def test_holidays_list_complete(self):
        assert len(CME_HOLIDAYS_2026) == 9


from booksmart.monitoring.service import (  # noqa: E402
    _PGDATA_DAYS_TO_FULL_WARN,
    MonitoringService,
)

_SERVICE_LOGGER = "booksmart.monitoring.service.logger"


class _FeedHoldingABook:
    """A feed whose book is the biggest thing it owns.

    Deliberately not a MagicMock: a mock's own `__dict__` carries the
    internal bookkeeping collections, and a census assertion would then be
    reading mock internals rather than the wiring under test.
    """

    def __init__(self, size: int) -> None:
        self._book = deque(range(size))

    def is_connected(self) -> bool:
        return True


def _census_log_entries(log) -> list[dict]:
    return [
        call.kwargs
        for call in log.info.call_args_list
        if call.args and call.args[0] == "process.heap_census"
    ]


class TestMonitoringService:
    def _make_service(self, *, feed=None, options_feed=None, **kwargs):
        bot = AsyncMock()
        bot.broadcast_monitoring = AsyncMock()
        registry = MetricsRegistry()
        svc = MonitoringService(
            bot=bot,
            registry=registry,
            feed=feed,
            options_feed=options_feed,
            **kwargs,
        )
        return svc, bot, registry

    @pytest.mark.asyncio
    async def test_start_sends_startup_message(self):
        svc, bot, _ = self._make_service()
        await svc.start()
        bot.broadcast_monitoring.assert_called_once()
        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert "BOOKSMART STARTED" in msg
        assert "CAT" in msg

    @pytest.mark.asyncio
    async def test_stop_sends_shutdown_message(self):
        svc, bot, _ = self._make_service()
        await svc.stop()
        bot.broadcast_monitoring.assert_called_once()
        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert "BOOKSMART STOPPING" in msg

    def test_set_backfill_metrics_publishes_each_field_to_its_own_gauge(self):
        """Six fields, six gauges, and no field wired to the wrong one.

        `set_backfill_metrics` had no test at all, and it is the only thing that
        makes a startup backfill visible to anything other than a log grep. The
        deploy runbook reads these gauges to decide whether a new image is
        actually running, so a field crossed with its neighbour would report a
        confident wrong number rather than an obvious absence. Every value below
        is distinct for that reason: with six equal values a swap is invisible.
        """
        svc, _, registry = self._make_service()

        svc.set_backfill_metrics(
            gaps_found=163,
            chunks_fetched=1,
            chunks_failed=2,
            chunks_skipped_live=161,
            duration_seconds=6.393,
            synthetic_trades_written=7,
        )

        published = {
            p.metric_name: p.value for p in registry.flush() if p.component == "backfill"
        }
        assert published == {
            "gaps_found": 163.0,
            "chunks_fetched": 1.0,
            "chunks_failed": 2.0,
            "chunks_skipped_live": 161.0,
            "duration_seconds": 6.393,
            "synthetic_trades_written": 7.0,
        }

    @staticmethod
    def _patch_db(market_open: bool):
        """Return a combined context manager that patches DB + market hours."""
        from contextlib import contextmanager

        @contextmanager
        def _ctx():
            # Use MagicMock for session so .add() is a plain mock (no coroutine)
            fake_session = MagicMock()
            fake_session.flush = AsyncMock()
            fake_session.rollback = AsyncMock()
            mock_ctx = AsyncMock()
            mock_ctx.__aenter__ = AsyncMock(return_value=fake_session)
            mock_ctx.__aexit__ = AsyncMock(return_value=False)

            with (
                patch(
                    "booksmart.monitoring.service.pg_health_check",
                    new_callable=AsyncMock,
                    return_value=True,
                ),
                patch(
                    "booksmart.monitoring.service.get_pg_session",
                    return_value=mock_ctx,
                ),
                patch(
                    "booksmart.monitoring.service._market_open",
                    return_value=market_open,
                ),
            ):
                yield

        return _ctx()

    @pytest.mark.asyncio
    async def test_collect_cycle_records_process_metrics(self):
        svc, bot, registry = self._make_service()

        with self._patch_db(market_open=False):
            await svc._collect_cycle()

        # Verify bot was NOT called for heartbeat (market closed)
        bot.broadcast_monitoring.assert_not_called()

    @pytest.mark.asyncio
    async def test_collect_cycle_exports_allocated_blocks(self):
        """RSS alone cannot separate a leak from allocator fragmentation.

        `process.memory_mb` is what found the wedge cycle, but it only says the
        process is bigger. The live block count moves with the number of objects
        alive, so the two together say whether more objects are being retained
        or the same objects are sitting in a more fragmented heap.
        """
        svc, _, registry = self._make_service()

        with self._patch_db(market_open=False):
            await svc._collect_cycle()

        points = {f"{p.component}.{p.metric_name}": p.value for p in registry.flush()}
        assert points["process.allocated_blocks"] > 0

    @pytest.mark.asyncio
    async def test_heap_census_names_a_collection_held_by_a_root(self):
        feed = _FeedHoldingABook(4096)
        svc, _, _ = self._make_service(feed=feed)

        with self._patch_db(market_open=False), patch(_SERVICE_LOGGER) as log:
            await svc._collect_cycle()

        entries = _census_log_entries(log)
        assert len(entries) == 1
        largest = entries[0]["largest"][0]
        assert largest["path"] == "feed._book"
        assert largest["size"] == 4096

    @pytest.mark.asyncio
    async def test_heap_census_runs_on_a_cadence_not_every_cycle(self):
        """A cycle is ~35 s. Censusing each one buries the growth signal.

        The census is read as a series - which path grew between samples - so
        it needs to be sparse enough to read and regular enough to compare.
        """
        svc, _, _ = self._make_service(feed=_FeedHoldingABook(64))

        with self._patch_db(market_open=False), patch(_SERVICE_LOGGER) as log:
            await svc._collect_cycle()
            await svc._collect_cycle()
            await svc._collect_cycle()

        assert len(_census_log_entries(log)) == 1

    @pytest.mark.asyncio
    async def test_heap_census_is_skipped_when_no_roots_are_wired(self):
        svc, _, _ = self._make_service()

        with self._patch_db(market_open=False), patch(_SERVICE_LOGGER) as log:
            await svc._collect_cycle()

        assert _census_log_entries(log) == []

    @pytest.mark.asyncio
    async def test_collect_cycle_survives_a_census_that_raises(self):
        """The census is a diagnostic. It must not be able to end the cycle.

        Every hazard it could hit is guarded and tested, but it walks live
        trading objects, so the residual case is the one nobody predicted -
        and losing monitoring is a strictly worse outcome than losing a
        census sample.
        """
        svc, _, registry = self._make_service(feed=_FeedHoldingABook(8))

        with (
            self._patch_db(market_open=False),
            patch(
                "booksmart.monitoring.service.census",
                side_effect=RuntimeError("walked off the end"),
            ),
        ):
            await svc._collect_cycle()

        points = {f"{p.component}.{p.metric_name}": p.value for p in registry.flush()}
        assert points["heartbeat.alive"] == 1.0

    @pytest.mark.asyncio
    async def test_a_failing_census_backs_off_like_a_successful_one(self):
        """A census that always raises must not warn on every cycle.

        Stamping the census time only on success looks like the careful
        choice and is the wrong one: whatever makes the walk raise is
        unlikely to fix itself, so the retry becomes a warning every ~35 s
        for the life of the process, in the logs an operator reads during
        exactly the incident this was built for.
        """
        svc, _, _ = self._make_service(feed=_FeedHoldingABook(8))

        with (
            self._patch_db(market_open=False),
            patch(
                "booksmart.monitoring.service.census",
                side_effect=RuntimeError("walked off the end"),
            ),
            patch(_SERVICE_LOGGER) as log,
        ):
            await svc._collect_cycle()
            await svc._collect_cycle()
            await svc._collect_cycle()

        failures = [
            call
            for call in log.warning.call_args_list
            if call.args and call.args[0] == "process.heap_census_failed"
        ]
        assert len(failures) == 1

    @pytest.mark.asyncio
    async def test_collect_cycle_sends_heartbeat_when_market_open(self):
        svc, bot, registry = self._make_service()

        with self._patch_db(market_open=True):
            await svc._collect_cycle()

        # First cycle with market open → heartbeat sent
        bot.broadcast_monitoring.assert_called_once()
        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert "BOOKSMART ALIVE" in msg
        # Feed/DB are table rows now, not "Feed:" prefixes — see
        # tests/integration/test_monitoring_heartbeat_msg.py for the row-level
        # assertions. Here it is enough that both metrics reached the message.
        assert "Feed" in msg
        assert "DB" in msg

    @pytest.mark.asyncio
    async def test_feed_connected_metric_with_connected_feed(self):
        feed = MagicMock()
        feed.is_connected = MagicMock(return_value=True)
        svc, bot, registry = self._make_service(feed=feed)

        await svc._collect_feed_metric()
        # Gauge should be set
        points = registry.flush()
        feed_points = [p for p in points if p.component == "feed" and p.metric_name == "connected"]
        assert len(feed_points) == 1
        assert feed_points[0].value == 1.0

    @pytest.mark.asyncio
    async def test_feed_connected_metric_with_disconnected_feed(self):
        feed = MagicMock()
        feed.is_connected = MagicMock(return_value=False)
        svc, bot, registry = self._make_service(feed=feed)

        await svc._collect_feed_metric()
        points = registry.flush()
        feed_points = [p for p in points if p.component == "feed" and p.metric_name == "connected"]
        assert len(feed_points) == 1
        assert feed_points[0].value == 0.0

    @pytest.mark.asyncio
    async def test_feed_metric_skipped_when_no_is_connected(self):
        """Feed without is_connected() method → assume OK (1.0)."""
        feed = MagicMock(spec=[])  # no methods
        svc, bot, registry = self._make_service(feed=feed)

        await svc._collect_feed_metric()
        points = registry.flush()
        feed_points = [p for p in points if p.component == "feed" and p.metric_name == "connected"]
        assert len(feed_points) == 1
        assert feed_points[0].value == 1.0

    @pytest.mark.asyncio
    async def test_bridge_connected_metric_streaming_state(self):
        feed = MagicMock()
        feed.is_connected = MagicMock(return_value=True)
        feed.get_status = MagicMock(return_value={"connected": True, "bridge.state": "STREAMING"})
        svc, bot, registry = self._make_service(feed=feed)

        await svc._collect_feed_metric()
        points = registry.flush()
        bridge_points = [
            p for p in points if p.component == "bridge" and p.metric_name == "connected"
        ]
        assert len(bridge_points) == 1
        assert bridge_points[0].value == 1.0

    @pytest.mark.asyncio
    async def test_bridge_connected_metric_connecting_state(self):
        """Bridge process publishing status but Rithmic unreachable → gauge 0.0."""
        feed = MagicMock()
        feed.is_connected = MagicMock(return_value=True)
        feed.get_status = MagicMock(return_value={"connected": True, "bridge.state": "CONNECTING"})
        svc, bot, registry = self._make_service(feed=feed)

        await svc._collect_feed_metric()
        points = registry.flush()
        bridge_points = [
            p for p in points if p.component == "bridge" and p.metric_name == "connected"
        ]
        assert len(bridge_points) == 1
        assert bridge_points[0].value == 0.0

    @pytest.mark.asyncio
    async def test_bridge_connected_metric_nats_disconnected(self):
        feed = MagicMock()
        feed.is_connected = MagicMock(return_value=False)
        feed.get_status = MagicMock(return_value={"connected": False, "bridge.state": "STREAMING"})
        svc, bot, registry = self._make_service(feed=feed)

        await svc._collect_feed_metric()
        points = registry.flush()
        bridge_points = [
            p for p in points if p.component == "bridge" and p.metric_name == "connected"
        ]
        assert len(bridge_points) == 1
        assert bridge_points[0].value == 0.0

    @pytest.mark.asyncio
    async def test_bridge_metrics_skipped_when_no_bridge_state(self):
        """Status dict without bridge.state → no bridge gauges set."""
        feed = MagicMock()
        feed.is_connected = MagicMock(return_value=True)
        feed.get_status = MagicMock(return_value={"connected": True})
        svc, bot, registry = self._make_service(feed=feed)

        await svc._collect_feed_metric()
        points = registry.flush()
        bridge_points = [p for p in points if p.component == "bridge"]
        assert bridge_points == []

    @pytest.mark.asyncio
    async def test_threshold_not_fired_before_sustained(self):
        """Alert should not fire until condition sustained for 120s."""
        svc, bot, _ = self._make_service()

        now = datetime.now(timezone.utc)
        snapshot = {"db.healthy": 0.0}

        await svc._evaluate_thresholds(snapshot, now)
        bot.broadcast_monitoring.assert_not_called()

        # 60s later — still not enough
        await svc._evaluate_thresholds(snapshot, now + timedelta(seconds=60))
        bot.broadcast_monitoring.assert_not_called()

    @pytest.mark.asyncio
    async def test_threshold_fired_after_sustained(self):
        """Alert fires after sustained 120s violation."""
        svc, bot, _ = self._make_service()

        now = datetime.now(timezone.utc)
        snapshot = {"db.healthy": 0.0}

        # First observation → records first-seen
        await svc._evaluate_thresholds(snapshot, now)
        # 121s later → fires
        await svc._evaluate_thresholds(snapshot, now + timedelta(seconds=121))
        bot.broadcast_monitoring.assert_called_once()
        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert "Database unreachable" in msg

    @pytest.mark.asyncio
    async def test_threshold_cooldown(self):
        """After firing, same alert should not re-fire within 10 min."""
        svc, bot, _ = self._make_service()

        now = datetime.now(timezone.utc)
        snapshot = {"db.healthy": 0.0}

        # First observation + sustained → fire
        await svc._evaluate_thresholds(snapshot, now)
        await svc._evaluate_thresholds(snapshot, now + timedelta(seconds=121))
        assert bot.broadcast_monitoring.call_count == 1

        # 5 min later → still in cooldown, new sustained violation starts
        await svc._evaluate_thresholds(snapshot, now + timedelta(seconds=421))
        await svc._evaluate_thresholds(snapshot, now + timedelta(seconds=542))
        assert bot.broadcast_monitoring.call_count == 1  # no re-fire

    @pytest.mark.asyncio
    async def test_threshold_clears_on_recovery(self):
        """If condition clears, alert state is reset."""
        svc, bot, _ = self._make_service()

        now = datetime.now(timezone.utc)

        await svc._evaluate_thresholds({"db.healthy": 0.0}, now)
        assert "db.healthy" in svc._alert_state

        # Condition clears
        await svc._evaluate_thresholds({"db.healthy": 1.0}, now + timedelta(seconds=30))
        assert "db.healthy" not in svc._alert_state

    def test_resolve_feed_mode_synthetic(self):
        feed = MagicMock()
        type(feed).__name__ = "SyntheticFeed"
        svc, _, _ = self._make_service(feed=feed)
        assert svc._resolve_feed_mode() == "synthetic"

    def test_resolve_feed_mode_replay(self):
        feed = MagicMock()
        type(feed).__name__ = "ReplayFeed"
        svc, _, _ = self._make_service(feed=feed)
        assert svc._resolve_feed_mode() == "replay"

    def test_resolve_feed_mode_nats(self):
        feed = MagicMock()
        type(feed).__name__ = "NatsFeed"
        svc, _, _ = self._make_service(feed=feed)
        assert svc._resolve_feed_mode() == "nats"

    def test_resolve_feed_mode_none(self):
        svc, _, _ = self._make_service(feed=None)
        assert svc._resolve_feed_mode() == "unknown"

    @pytest.mark.asyncio
    async def test_memory_threshold(self):
        """Memory > 1500 MB should trigger after sustained period."""
        svc, bot, _ = self._make_service()
        now = datetime.now(timezone.utc)
        snapshot = {"process.memory_mb": 1600.0}

        await svc._evaluate_thresholds(snapshot, now)
        await svc._evaluate_thresholds(snapshot, now + timedelta(seconds=121))
        bot.broadcast_monitoring.assert_called_once()
        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert "Memory high: 1600 MB" in msg

    @pytest.mark.asyncio
    async def test_feed_disconnected_threshold(self):
        svc, bot, _ = self._make_service()
        now = datetime.now(timezone.utc)
        snapshot = {"feed.connected": 0.0}

        await svc._evaluate_thresholds(snapshot, now)
        await svc._evaluate_thresholds(snapshot, now + timedelta(seconds=121))
        bot.broadcast_monitoring.assert_called_once()
        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert "Feed disconnected" in msg

    def test_recorder_flush_share_is_published_per_table(self):
        """The per-table breakout has to leave the process to be usable.

        ``last_flush_ms`` has been computed since the writer was written and is
        read by nothing, so the flush cost has never been queryable at all. The
        aggregate is published alongside the per-table values because the
        quantity that picks the remedy is a SHARE, and a share needs its
        denominator in the same table as its numerator.

        Distinct metric NAMES rather than one name with a table label, because
        ``MetricsRegistry`` keys gauges by name alone: one key with rotating
        labels would keep only whichever table was written last. The label is
        set as well, for querying.
        """
        writer = SimpleNamespace(
            rows_written=0,
            rows_dropped=0,
            write_errors=0,
            last_flush_ms=200.0,
            last_flush_ms_by_table={"bbo_quotes": 180.0, "trades": 15.0},
        )
        svc, _bot, registry = self._make_service(batch_writer=writer)

        svc._collect_recorder_metric()
        gauges = {
            f"{p.component}.{p.metric_name}": p for p in registry.flush()
        }

        assert gauges["recorder.flush_ms"].value == 200.0
        assert gauges["recorder.flush_ms_bbo_quotes"].value == 180.0
        assert gauges["recorder.flush_ms_trades"].value == 15.0
        assert gauges["recorder.flush_ms_bbo_quotes"].labels == {"table": "bbo_quotes"}

    @pytest.mark.asyncio
    async def test_recorder_rows_dropped_delta_threshold_fires_after_sustain(self):
        svc, bot, _ = self._make_service()
        now = datetime.now(timezone.utc)

        for i in range(5):
            await svc._evaluate_thresholds(
                {"recorder.rows_dropped": float(i)},
                now + timedelta(seconds=30 * i),
            )
            bot.broadcast_monitoring.assert_not_called()

        await svc._evaluate_thresholds(
            {"recorder.rows_dropped": 5.0},
            now + timedelta(seconds=150),
        )

        bot.broadcast_monitoring.assert_called_once()
        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert "WARNING" in msg
        assert "Recorder dropping rows: 5 total" in msg

    @pytest.mark.asyncio
    async def test_recorder_rows_dropped_delta_threshold_resets_on_zero_delta(self):
        svc, bot, _ = self._make_service()
        now = datetime.now(timezone.utc)

        for offset, value in (
            (0, 0.0),
            (30, 1.0),
            (60, 2.0),
            (90, 2.0),
            (120, 3.0),
            (150, 4.0),
        ):
            await svc._evaluate_thresholds(
                {"recorder.rows_dropped": value},
                now + timedelta(seconds=offset),
            )

        bot.broadcast_monitoring.assert_not_called()
        assert "recorder.rows_dropped" in svc._alert_state

    @pytest.mark.asyncio
    async def test_options_metric_set_when_down(self):
        """options_feed reporting down → gauge options.connected = 0.0."""
        options_feed = MagicMock()
        options_feed.current_options_status = MagicMock(return_value=(False, "down"))
        svc, _, registry = self._make_service(options_feed=options_feed)

        svc._collect_options_metric()
        points = registry.flush()
        opt_points = [
            p for p in points if p.component == "options" and p.metric_name == "connected"
        ]
        assert len(opt_points) == 1
        assert opt_points[0].value == 0.0

    @pytest.mark.asyncio
    async def test_options_metric_skipped_when_no_options_feed(self):
        """No options_feed → no options gauge."""
        svc, _, registry = self._make_service(options_feed=None)

        svc._collect_options_metric()
        points = registry.flush()
        opt_points = [p for p in points if p.component == "options"]
        assert opt_points == []

    @pytest.mark.asyncio
    async def test_options_down_alert_fires_during_market_hours(self):
        """Options up once, then down sustained 300s → one CRITICAL alert."""
        options_feed = MagicMock()
        # Connected on the first cycle (arms the seen-connected gate), then down.
        options_feed.current_options_status = MagicMock(
            side_effect=[(True, ""), (False, "down"), (False, "down")]
        )
        svc, bot, _ = self._make_service(options_feed=options_feed)

        t0 = datetime(2026, 4, 6, 12, 0, tzinfo=timezone.utc)
        t1 = t0 + timedelta(seconds=30)
        t2 = t1 + timedelta(seconds=301)

        with self._patch_db(market_open=True):
            with patch("booksmart.monitoring.service.datetime") as mock_dt:
                mock_dt.now.return_value = t0
                await svc._collect_cycle()  # connected → arms gate, no alert
                mock_dt.now.return_value = t1
                await svc._collect_cycle()  # down → records first-seen
                msgs = [c[0][0].text for c in bot.broadcast_monitoring.call_args_list]
                assert not any("Options feed down" in m for m in msgs)

                mock_dt.now.return_value = t2
                await svc._collect_cycle()  # down 301s later → fires

        msgs = [c[0][0].text for c in bot.broadcast_monitoring.call_args_list]
        opt_alerts = [m for m in msgs if "Options feed down" in m]
        assert len(opt_alerts) == 1
        assert "CRITICAL" in opt_alerts[0]

    @pytest.mark.asyncio
    async def test_options_cold_reopen_never_alerts(self):
        """A feed that has never been up cannot alert, even past 300s."""
        options_feed = MagicMock()
        options_feed.current_options_status = MagicMock(return_value=(False, "warming up"))
        svc, bot, _ = self._make_service(options_feed=options_feed)

        t0 = datetime(2026, 4, 6, 12, 0, tzinfo=timezone.utc)

        with self._patch_db(market_open=True):
            with patch("booksmart.monitoring.service.datetime") as mock_dt:
                for offset in (0, 30, 121, 301, 600, 900):
                    mock_dt.now.return_value = t0 + timedelta(seconds=offset)
                    await svc._collect_cycle()

        msgs = [c[0][0].text for c in bot.broadcast_monitoring.call_args_list]
        assert not any("Options feed down" in m for m in msgs)
        assert "options.connected" not in svc._alert_state
        assert svc._options_seen_connected is False

    @pytest.mark.asyncio
    async def test_options_sustain_override_no_alert_before_300s(self):
        """Once connected, a down feed must not alert at the global 120s sustain."""
        options_feed = MagicMock()
        options_feed.current_options_status = MagicMock(
            side_effect=[(True, ""), (False, "down"), (False, "down")]
        )
        svc, bot, _ = self._make_service(options_feed=options_feed)

        t0 = datetime(2026, 4, 6, 12, 0, tzinfo=timezone.utc)

        with self._patch_db(market_open=True):
            with patch("booksmart.monitoring.service.datetime") as mock_dt:
                mock_dt.now.return_value = t0
                await svc._collect_cycle()  # connected
                mock_dt.now.return_value = t0 + timedelta(seconds=30)
                await svc._collect_cycle()  # down → first-seen
                mock_dt.now.return_value = t0 + timedelta(seconds=151)
                await svc._collect_cycle()  # 121s of downtime — past 120s, under 300s

        msgs = [c[0][0].text for c in bot.broadcast_monitoring.call_args_list]
        assert not any("Options feed down" in m for m in msgs)

    @pytest.mark.asyncio
    async def test_options_down_blip_under_300s_no_alert(self):
        """Connected, a brief down-blip shorter than 300s, then back up → no alert."""
        options_feed = MagicMock()
        options_feed.current_options_status = MagicMock(
            side_effect=[(True, ""), (False, "blip"), (True, "")]
        )
        svc, bot, _ = self._make_service(options_feed=options_feed)

        t0 = datetime(2026, 4, 6, 12, 0, tzinfo=timezone.utc)

        with self._patch_db(market_open=True):
            with patch("booksmart.monitoring.service.datetime") as mock_dt:
                mock_dt.now.return_value = t0
                await svc._collect_cycle()  # connected
                mock_dt.now.return_value = t0 + timedelta(seconds=30)
                await svc._collect_cycle()  # down → first-seen
                mock_dt.now.return_value = t0 + timedelta(seconds=60)
                await svc._collect_cycle()  # back up → clears state

        msgs = [c[0][0].text for c in bot.broadcast_monitoring.call_args_list]
        assert not any("Options feed down" in m for m in msgs)
        assert "options.connected" not in svc._alert_state

    @pytest.mark.asyncio
    async def test_options_down_silent_when_market_closed(self):
        """Options down off-hours → no broadcast and no lingering alert state."""
        options_feed = MagicMock()
        options_feed.current_options_status = MagicMock(return_value=(False, "down"))
        svc, bot, _ = self._make_service(options_feed=options_feed)

        t0 = datetime(2026, 4, 11, 12, 0, tzinfo=timezone.utc)  # Saturday → closed
        t1 = t0 + timedelta(seconds=121)

        with self._patch_db(market_open=False):
            with patch("booksmart.monitoring.service.datetime") as mock_dt:
                mock_dt.now.return_value = t0
                await svc._collect_cycle()
                mock_dt.now.return_value = t1
                await svc._collect_cycle()

        msgs = [c[0][0].text for c in bot.broadcast_monitoring.call_args_list]
        assert not any("Options feed down" in m for m in msgs)
        assert "options.connected" not in svc._alert_state

    @pytest.mark.asyncio
    async def test_options_down_alert_carries_the_reason(self):
        """The status message says WHY (2026-08-28: a stale cached chain);
        'Options feed down' alone sent the operator hunting the wrong feed."""
        reason = "Serving cached options chain, 0.2 days old"
        options_feed = MagicMock()
        options_feed.current_options_status = MagicMock(
            side_effect=[(True, ""), (False, reason), (False, reason)]
        )
        svc, bot, _ = self._make_service(options_feed=options_feed)

        t0 = datetime(2026, 4, 6, 12, 0, tzinfo=timezone.utc)

        with self._patch_db(market_open=True):
            with patch("booksmart.monitoring.service.datetime") as mock_dt:
                for offset in (0, 30, 331):
                    mock_dt.now.return_value = t0 + timedelta(seconds=offset)
                    await svc._collect_cycle()

        msgs = [c[0][0].text for c in bot.broadcast_monitoring.call_args_list]
        opt_alerts = [m for m in msgs if "Options feed down" in m]
        assert len(opt_alerts) == 1
        assert reason in opt_alerts[0]

    @pytest.mark.asyncio
    async def test_alert_header_names_the_active_product(self):
        """Three containers share one alert wording; the header says whose."""
        options_feed = MagicMock()
        options_feed.current_options_status = MagicMock(
            side_effect=[(True, ""), (False, "down"), (False, "down")]
        )
        svc, bot, _ = self._make_service(options_feed=options_feed)

        t0 = datetime(2026, 4, 6, 12, 0, tzinfo=timezone.utc)

        with self._patch_db(market_open=True):
            with (
                patch(
                    "booksmart.monitoring.service.get_active_product",
                    return_value=MagicMock(product_id="GC"),
                ),
                patch("booksmart.monitoring.service.datetime") as mock_dt,
            ):
                for offset in (0, 30, 331):
                    mock_dt.now.return_value = t0 + timedelta(seconds=offset)
                    await svc._collect_cycle()

        msgs = [c[0][0].text for c in bot.broadcast_monitoring.call_args_list]
        opt_alerts = [m for m in msgs if "Options feed down" in m]
        assert len(opt_alerts) == 1
        assert "GC MONITORING ALERT" in opt_alerts[0]

    @pytest.mark.asyncio
    async def test_deliver_alert_routes_severity_to_the_bot(self):
        """The incident path (reconnect storms, resets) must route CRITICALs
        to the critical chat exactly like the threshold path."""
        svc, bot, _ = self._make_service()

        await svc._deliver_alert("Feed reconnect rate high", severity="CRITICAL")

        assert bot.broadcast_monitoring.await_count == 1
        assert bot.broadcast_monitoring.await_args.kwargs.get("severity") == "CRITICAL"

    # ── Event-loop lag probe ──────────────────────────────────────────────

    @pytest.mark.asyncio
    async def test_collect_cycle_exports_lag_gauge_and_resets_max(self):
        """event_loop.lag_ms gauge carries the max since the last cycle, then resets."""
        svc, _, registry = self._make_service()
        svc._lag_max_ms = 1234.5

        with self._patch_db(market_open=False):
            await svc._collect_cycle()

        points = registry.flush()
        lag_points = [
            p for p in points if p.component == "event_loop" and p.metric_name == "lag_ms"
        ]
        assert len(lag_points) == 1
        assert lag_points[0].value == 1234.5
        assert svc._lag_max_ms == 0.0

    @pytest.mark.asyncio
    async def test_lag_probe_records_blocked_loop_drift(self, monkeypatch):
        """A synchronous block while the probe sleeps is recorded as lag."""
        monkeypatch.setattr("booksmart.monitoring.service._LAG_PROBE_INTERVAL", 0.01)
        svc, _, _ = self._make_service()

        probe = asyncio.create_task(svc._lag_probe_loop())
        await asyncio.sleep(0)  # let the probe enter its first sleep
        time.sleep(0.1)  # block the event loop synchronously
        await asyncio.sleep(0.05)  # let the probe wake and record the drift
        probe.cancel()
        with pytest.raises(asyncio.CancelledError):
            await probe

        assert svc._lag_max_ms >= 50.0

    @pytest.mark.asyncio
    async def test_run_loop_starts_and_cancels_lag_probe(self):
        """run_loop owns the probe task: starts it on entry, cancels it on exit."""
        svc, _, _ = self._make_service()

        with self._patch_db(market_open=False):
            loop_task = asyncio.create_task(svc.run_loop())
            await asyncio.sleep(0.05)  # first cycle runs; probe task created
            assert svc._lag_probe_task is not None
            assert not svc._lag_probe_task.done()

            loop_task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await loop_task

        with pytest.raises(asyncio.CancelledError):
            await svc._lag_probe_task

    # ── Incident alerting: reconnect counter + rate alert ─────────────────

    @staticmethod
    async def _drain_alerts():
        """Let fire-and-forget _safe_alert tasks run to completion."""
        for _ in range(3):
            await asyncio.sleep(0)

    @pytest.mark.asyncio
    async def test_record_feed_reconnect_increments_counter_and_gauge(self):
        """Each reconnect bumps the cumulative counter and exports the gauge."""
        svc, _, registry = self._make_service()

        base = datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)
        svc.record_feed_reconnect(base)
        await self._drain_alerts()

        assert svc._feed_reconnects == 1
        points = registry.flush()
        gauge = [
            p for p in points if p.component == "feed" and p.metric_name == "reconnects"
        ]
        assert len(gauge) == 1
        assert gauge[0].value == 1.0

    @pytest.mark.asyncio
    async def test_reconnect_rate_alert_fires_once_within_cooldown(self):
        """Two reconnects in 30 min fire exactly one rate alert; a third is muted."""
        svc, bot, _ = self._make_service()

        base = datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)
        svc.record_feed_reconnect(base)  # first — below count threshold
        await self._drain_alerts()
        assert bot.broadcast_monitoring.call_count == 0

        svc.record_feed_reconnect(base + timedelta(minutes=10))  # second — fires
        await self._drain_alerts()
        assert bot.broadcast_monitoring.call_count == 1
        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert "reconnect" in msg.lower()
        assert "WARNING" in msg

        # Third within the cooldown window: no second alert.
        svc.record_feed_reconnect(base + timedelta(minutes=20))
        await self._drain_alerts()
        assert bot.broadcast_monitoring.call_count == 1

    @pytest.mark.asyncio
    async def test_reconnect_window_evicts_old_events(self):
        """Reconnects spaced beyond the 30-min window do not accumulate a rate alert."""
        svc, bot, _ = self._make_service()

        base = datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)
        svc.record_feed_reconnect(base)
        # 31 minutes later the first event has aged out of the window, so the
        # window holds only this one event — no rate alert.
        svc.record_feed_reconnect(base + timedelta(minutes=31))
        await self._drain_alerts()

        assert bot.broadcast_monitoring.call_count == 0
        assert len(svc._reconnect_window) == 1

    # ── Incident alerting: reason-tagged indicator resets ─────────────────

    @pytest.mark.asyncio
    async def test_indicator_reset_alert_tagged_with_reason(self):
        """notify_indicator_reset sends a plain-text reason-tagged alert."""
        svc, bot, _ = self._make_service()

        svc.notify_indicator_reset("reconnect")
        await self._drain_alerts()

        bot.broadcast_monitoring.assert_called_once()
        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert "reset" in msg.lower()
        assert "reconnect" in msg

    @pytest.mark.asyncio
    async def test_roll_and_daily_reset_do_not_trip_reconnect_rate(self):
        """Roll/daily resets alert but never count toward the reconnect-rate alert."""
        svc, bot, _ = self._make_service()

        svc.notify_indicator_reset("roll")
        svc.notify_indicator_reset("daily")
        await self._drain_alerts()

        # Both reset incidents announced...
        msgs = [c[0][0].text for c in bot.broadcast_monitoring.call_args_list]
        assert any("roll" in m for m in msgs)
        assert any("daily" in m for m in msgs)
        # ...but none counted as a reconnect or produced a rate alert.
        assert svc._feed_reconnects == 0
        assert svc._reconnect_window == []
        assert svc._reconnect_alert_last is None
        assert not any("reconnecting repeatedly" in m for m in msgs)

    @pytest.mark.asyncio
    async def test_safe_alert_never_raises_into_caller(self):
        """A failing Telegram send must not propagate out of the reset path."""
        svc, bot, _ = self._make_service()
        bot.broadcast_monitoring.side_effect = RuntimeError("telegram down")

        # Must not raise even though delivery fails.
        svc.notify_indicator_reset("reconnect")
        svc.record_feed_reconnect(datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc))
        await self._drain_alerts()  # delivery attempted and swallowed

    # ── Incident alerting: pipeline-duration warning ──────────────────────

    @pytest.mark.asyncio
    async def test_pipeline_duration_warns_above_threshold_with_breakdown(self, monkeypatch):
        """A slow pipeline run warns with the timing breakdown and sets the gauge."""
        monkeypatch.setattr("booksmart.monitoring.service._PIPELINE_DURATION_WARN_MS", 5000.0)
        svc, bot, registry = self._make_service()

        svc.report_pipeline_duration_ms(
            6000.0,
            breakdown="gex_ms=200 insert_ms=5500",
            now=datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc),
        )
        await self._drain_alerts()

        bot.broadcast_monitoring.assert_called_once()
        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert "WARNING" in msg
        assert "6000" in msg
        assert "insert_ms=5500" in msg

        points = registry.flush()
        gauge = [
            p
            for p in points
            if p.component == "options" and p.metric_name == "pipeline_duration_ms"
        ]
        assert len(gauge) == 1
        assert gauge[0].value == 6000.0

    @pytest.mark.asyncio
    async def test_pipeline_duration_below_threshold_no_warning(self, monkeypatch):
        """A fast pipeline run sets the gauge but does not warn."""
        monkeypatch.setattr("booksmart.monitoring.service._PIPELINE_DURATION_WARN_MS", 5000.0)
        svc, bot, registry = self._make_service()

        svc.report_pipeline_duration_ms(120.0)
        await self._drain_alerts()

        bot.broadcast_monitoring.assert_not_called()
        points = registry.flush()
        gauge = [
            p
            for p in points
            if p.component == "options" and p.metric_name == "pipeline_duration_ms"
        ]
        assert len(gauge) == 1
        assert gauge[0].value == 120.0

    @pytest.mark.asyncio
    async def test_pipeline_duration_warning_respects_cooldown(self, monkeypatch):
        """Two slow runs inside the cooldown produce a single warning."""
        monkeypatch.setattr("booksmart.monitoring.service._PIPELINE_DURATION_WARN_MS", 5000.0)
        svc, bot, _ = self._make_service()

        base = datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)
        svc.report_pipeline_duration_ms(7000.0, now=base)
        svc.report_pipeline_duration_ms(8000.0, now=base + timedelta(minutes=1))
        await self._drain_alerts()

        assert bot.broadcast_monitoring.call_count == 1

    @pytest.mark.asyncio
    async def test_lag_gauge_sustained_threshold_alerts(self):
        """event_loop.lag_ms above 2s, sustained past the window, fires a WARNING."""
        svc, bot, _ = self._make_service()

        t0 = datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)
        # First breach only arms the sustain timer (first-seen recorded).
        await svc._evaluate_thresholds({"event_loop.lag_ms": 3000.0}, t0)
        assert bot.broadcast_monitoring.call_count == 0
        assert "event_loop.lag_ms" in svc._alert_state

        # Still breaching past the sustain window → alert.
        later = t0 + timedelta(seconds=121)
        await svc._evaluate_thresholds({"event_loop.lag_ms": 3000.0}, later)
        assert bot.broadcast_monitoring.call_count == 1
        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert "lag" in msg.lower()
        assert "WARNING" in msg

    @pytest.mark.asyncio
    async def test_lag_gauge_transient_spike_does_not_alert(self):
        """A single below-threshold cycle clears the sustain timer (no alert)."""
        svc, bot, _ = self._make_service()

        t0 = datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)
        await svc._evaluate_thresholds({"event_loop.lag_ms": 3000.0}, t0)
        # Next cycle lag back to normal — timer resets.
        await svc._evaluate_thresholds({"event_loop.lag_ms": 50.0}, t0 + timedelta(seconds=30))
        assert "event_loop.lag_ms" not in svc._alert_state
        assert bot.broadcast_monitoring.call_count == 0

    @pytest.mark.asyncio
    async def test_pgdata_growth_alert_fires_when_sustained_above_threshold(self):
        svc, bot, _ = self._make_service(db_growth_warn_gb_per_day=2.0)

        t0 = datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)
        await svc._evaluate_thresholds({"db.pgdata_growth_gb_per_day": 3.5}, t0)
        assert bot.broadcast_monitoring.call_count == 0
        assert "db.pgdata_growth_gb_per_day" in svc._alert_state

        await svc._evaluate_thresholds(
            {"db.pgdata_growth_gb_per_day": 3.5},
            t0 + timedelta(seconds=121),
        )
        assert bot.broadcast_monitoring.call_count == 1
        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert "WARNING" in msg
        assert "growth" in msg.lower()

    @pytest.mark.asyncio
    async def test_pgdata_growth_alert_does_not_fire_below_threshold(self):
        svc, bot, _ = self._make_service(db_growth_warn_gb_per_day=2.0)

        t0 = datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)
        await svc._evaluate_thresholds({"db.pgdata_growth_gb_per_day": 1.5}, t0)
        await svc._evaluate_thresholds(
            {"db.pgdata_growth_gb_per_day": 1.5},
            t0 + timedelta(seconds=121),
        )
        assert "db.pgdata_growth_gb_per_day" not in svc._alert_state
        assert bot.broadcast_monitoring.call_count == 0

    @pytest.mark.asyncio
    async def test_pgdata_growth_default_threshold_clears_benign_growth(self):
        """The DEFAULT must stay quiet on the growth this database actually has.

        D428, and it deliberately takes the default rather than passing one, so
        it pins the shipped value. The two tests above pass 2.0 explicitly and
        stay green whatever the default becomes; nothing pinned the default.

        Measured from pgdata's own size across days, net growth is 3.49 GB/day
        and the largest single movement is 1.4887 GB. On the 6 h horizon that
        burst enters the rate as 1.4887 * 4 = 5.95 GB/day on top of the 3.49
        baseline, so a wholly benign window can read 9.44 GB/day. A default at
        or below that alerts on a healthy database, which is what 2.0 did.
        """
        svc, bot, _ = self._make_service()

        t0 = datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)
        for offset in (0, 121):
            await svc._evaluate_thresholds(
                {"db.pgdata_growth_gb_per_day": 9.44},
                t0 + timedelta(seconds=offset),
            )
        assert "db.pgdata_growth_gb_per_day" not in svc._alert_state
        assert bot.broadcast_monitoring.call_count == 0

    @pytest.mark.asyncio
    async def test_pgdata_growth_default_threshold_still_catches_a_runaway(self):
        """The other side of D428, and it is why the fix cannot just be a big
        number. Free space measured 294 GB and the headroom alert warns under
        21 days, so the rate that breaches it is 294 / 21 = 14.0 GB/day. A
        default above that would leave the rate alarm silent while days-to-full
        was already firing.

        Green before the fix as well as after. It is the control: it brackets
        the default from above while the test above brackets it from below.
        """
        svc, bot, _ = self._make_service()

        t0 = datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)
        for offset in (0, 121):
            await svc._evaluate_thresholds(
                {"db.pgdata_growth_gb_per_day": 14.0},
                t0 + timedelta(seconds=offset),
            )
        assert bot.broadcast_monitoring.call_count == 1
        assert "WARNING" in bot.broadcast_monitoring.call_args[0][0].text

    def test_pgdata_growth_default_matches_the_shipped_setting(self):
        """The two defaults must agree, because only one of them ships.

        main.py passes settings.db_growth_warn_gb_per_day into the service, so
        Settings is the value production runs on and the constructor default is
        reached only by direct construction, which is what these tests do. The
        bracket tests above therefore pin the constructor and would not notice
        Settings drifting away from it. Found by mutating config.py alone and
        watching the suite stay green.
        """
        import inspect

        from booksmart.config import Settings

        ctor_default = inspect.signature(MonitoringService.__init__).parameters[
            "db_growth_warn_gb_per_day"
        ].default
        assert ctor_default == Settings.model_fields["db_growth_warn_gb_per_day"].default

    @pytest.mark.asyncio
    async def test_pgdata_growth_gauge_measures_over_baseline_window(self):
        svc, _, registry = self._make_service()
        t0 = datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)

        # First sample establishes the baseline -> 0 (no prior to compare).
        svc._update_pgdata_growth_gauge(1_000_000_000, t0)
        assert registry._gauges["db.pgdata_growth_gb_per_day"][0] == 0.0

        # Within the 10-min minimum window -> still 0 (no short-cycle extrapolation).
        svc._update_pgdata_growth_gauge(1_500_000_000, t0 + timedelta(minutes=5))
        assert registry._gauges["db.pgdata_growth_gb_per_day"][0] == 0.0

        # >= 10-min window -> growth measured over the full window from baseline:
        # exactly 1 GiB over 20 min = 72 GiB/day.
        svc._update_pgdata_growth_gauge(
            1_000_000_000 + 1024**3, t0 + timedelta(minutes=20)
        )
        rate = registry._gauges["db.pgdata_growth_gb_per_day"][0]
        assert rate == pytest.approx(72.0, rel=1e-3)

    @pytest.mark.asyncio
    async def test_pgdata_growth_gauge_zero_on_shrink(self):
        svc, _, registry = self._make_service()
        t0 = datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)
        svc._update_pgdata_growth_gauge(2_000_000_000, t0)
        # pgdata shrank (compression/retention) -> clamp to 0, never negative.
        svc._update_pgdata_growth_gauge(1_000_000_000, t0 + timedelta(minutes=20))
        assert registry._gauges["db.pgdata_growth_gb_per_day"][0] == 0.0

    @pytest.mark.asyncio
    async def test_pgdata_growth_gauge_never_reports_zero_while_still_growing(self):
        """The gauge must not publish a hard 0.0 while the database is growing.

        The baseline rolls after HORIZON, and the old implementation then held
        the gauge at 0.0 until the NEW window reached MIN_WINDOW. Measured on
        GC over 24h that is 30 zero-runs averaging 614s, which is DE-32's
        "reads 0.00 at some point in every single hour".

        0.0 is not "unknown" to anything downstream. It is published into
        system_metrics and read as a rate, where it is indistinguishable from a
        database that has stopped growing. This walks 14 hours at a steady 24
        GiB/day and asserts the gauge never once reports zero after the window
        first opens.

        The span is 14h and not 3h on purpose, and the reason is worth keeping.
        At 3h a mutant that restores the reset SURVIVES, because the horizon is
        6h and a 3h walk never reaches the trim at all. The arm has to outrun
        the horizon or it pins nothing.
        """
        svc, _, registry = self._make_service()
        t0 = datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)
        per_minute = 1024**3 // 60  # 1 GiB/hour, so exactly 24 GiB/day

        readings: list[tuple[int, float]] = []
        for minute in range(841):
            svc._update_pgdata_growth_gauge(
                1_000_000_000 + per_minute * minute,
                t0 + timedelta(minutes=minute),
            )
            readings.append(
                (minute, registry._gauges["db.pgdata_growth_gb_per_day"][0])
            )

        # Before MIN_WINDOW there is genuinely nothing to report; that is the
        # one legitimate zero and it happens once per process.
        settled = [(m, v) for m, v in readings if m >= 10]
        zeros = [m for m, v in settled if v == 0.0]
        assert not zeros, f"gauge reported a hard 0.0 at minutes {zeros}"

        # And the rate it does report is the real one, throughout.
        for _, value in settled:
            assert value == pytest.approx(24.0, rel=0.05)

    @pytest.mark.asyncio
    async def test_pgdata_free_space_and_headroom_gauges_published(self, monkeypatch):
        """Free disk is the input DE-32 named as missing, so it gets a gauge.

        days_to_full is the actionable form: absolute size against free space
        at the measured rate. Measured 2026-08-26 the real numbers are 294.3 GB
        free at 3.49 GB/day, which is 84 days.
        """
        svc, _, registry = self._make_service()
        t0 = datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)

        monkeypatch.setattr(
            "booksmart.monitoring.service.shutil.disk_usage",
            lambda _path: SimpleNamespace(
                total=453 * 1024**3, used=159 * 1024**3, free=294 * 1024**3
            ),
        )

        # Establish a window with a known rate: exactly 3 GiB/day.
        svc._update_pgdata_growth_gauge(1_000_000_000, t0)
        svc._update_pgdata_growth_gauge(
            1_000_000_000 + (3 * 1024**3) // 2, t0 + timedelta(hours=12)
        )
        svc._update_pgdata_headroom_gauges()

        free = registry._gauges["db.pgdata_free_bytes"][0]
        assert free == pytest.approx(float(294 * 1024**3))

        days = registry._gauges["db.pgdata_days_to_full"][0]
        assert days == pytest.approx(294.0 / 3.0, rel=0.02)

    @pytest.mark.asyncio
    async def test_pgdata_days_to_full_is_not_zero_when_not_growing(self, monkeypatch):
        """A flat database must not read as a full one.

        days_to_full is the numerator of an alert that fires when the value is
        LOW, so the zero-growth case is the dangerous one: 0.0 would mean "full
        now" and would fire on every process start, before any growth has been
        measured at all. That is the always-true alert this whole change exists
        to remove, reintroduced through the back door.
        """
        svc, _, registry = self._make_service()
        monkeypatch.setattr(
            "booksmart.monitoring.service.shutil.disk_usage",
            lambda _path: SimpleNamespace(
                total=453 * 1024**3, used=159 * 1024**3, free=294 * 1024**3
            ),
        )

        # Cold start: no samples at all, so no rate has been measured.
        svc._update_pgdata_headroom_gauges()
        days = registry._gauges["db.pgdata_days_to_full"][0]
        assert days > _PGDATA_DAYS_TO_FULL_WARN, (
            "a database with no measured growth must not read as nearly full"
        )

    @pytest.mark.asyncio
    async def test_pgdata_days_to_full_ignores_a_burst_in_the_first_minutes(
        self, monkeypatch
    ):
        """A write burst just after a restart must not read as a full disk.

        The growth window opens at 10 minutes, which is a 144x extrapolation to
        a day. The largest single pgdata movement measured on GC over 24h is
        1.4887 GB, an ordinary compression or checkpoint event, and 1.4887 x 144
        is 214 GB/day. Against 294 GB free that is 1.4 days to full, well under
        the 21-day floor, so it fires a WARNING.

        This happens on EVERY container recreate, ten minutes in, because the
        sample deque starts empty in a fresh process. The three product
        containers were all recreated at 06:25:23Z today.

        The rate gauge itself is fine at that width: it is an informational
        series and a noisy early reading is honest. What is not fine is
        deriving an ALERT from it, because days-to-full inherits the full 144x
        error and is compared against a fixed threshold. So the floor belongs
        on the derivation, not on the rate.
        """
        svc, _, registry = self._make_service()
        t0 = datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)
        monkeypatch.setattr(
            "booksmart.monitoring.service.shutil.disk_usage",
            lambda _path: SimpleNamespace(
                total=453 * 1024**3, used=159 * 1024**3, free=294 * 1024**3
            ),
        )

        svc._update_pgdata_growth_gauge(1_000_000_000, t0)
        burst = int(1.4887 * 1024**3)
        svc._update_pgdata_growth_gauge(
            1_000_000_000 + burst, t0 + timedelta(minutes=10)
        )
        svc._update_pgdata_headroom_gauges()

        days = registry._gauges["db.pgdata_days_to_full"][0]
        assert days > _PGDATA_DAYS_TO_FULL_WARN, (
            f"a {burst / 1024**3:.4f} GiB burst 10 minutes after a restart "
            f"extrapolated to {days:.2f} days to full, which fires a WARNING "
            f"on every recreate"
        )

    @pytest.mark.asyncio
    async def test_pgdata_days_to_full_still_fires_on_a_sustained_high_rate(
        self, monkeypatch
    ):
        """The positive control, and without it the test above is satisfied by
        a fix that simply never publishes days-to-full again.

        Same disk, same alert threshold, but the rate is measured over a window
        wide enough to trust. 10 GiB over 6 hours is 40 GiB/day, which is 7.35
        days against 294 GB free, and that must still be reported as low.
        """
        svc, _, registry = self._make_service()
        t0 = datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)
        monkeypatch.setattr(
            "booksmart.monitoring.service.shutil.disk_usage",
            lambda _path: SimpleNamespace(
                total=453 * 1024**3, used=159 * 1024**3, free=294 * 1024**3
            ),
        )

        svc._update_pgdata_growth_gauge(1_000_000_000, t0)
        svc._update_pgdata_growth_gauge(
            1_000_000_000 + 10 * 1024**3, t0 + timedelta(hours=6)
        )
        svc._update_pgdata_headroom_gauges()

        days = registry._gauges["db.pgdata_days_to_full"][0]
        assert days == pytest.approx(294.0 / 40.0, rel=0.02)
        assert days < _PGDATA_DAYS_TO_FULL_WARN

    @pytest.mark.asyncio
    async def test_pgdata_headroom_alert_fires_when_days_to_full_is_low(self):
        """The alert that replaces a rate nobody can act on.

        A rate alert cannot separate benign pre-plateau growth from a disk
        about to fill; days-to-full can, because it carries both terms.
        """
        svc, bot, _ = self._make_service()
        t0 = datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)

        await svc._evaluate_thresholds({"db.pgdata_days_to_full": 9.0}, t0)
        assert bot.broadcast_monitoring.call_count == 0
        assert "db.pgdata_days_to_full" in svc._alert_state

        await svc._evaluate_thresholds(
            {"db.pgdata_days_to_full": 9.0}, t0 + timedelta(seconds=121)
        )
        assert bot.broadcast_monitoring.call_count == 1
        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert "WARNING" in msg

    @pytest.mark.asyncio
    async def test_pgdata_headroom_alert_quiet_at_todays_real_headroom(self):
        """The positive control, and it is the arm that stops this alert being
        the thing it replaces.

        Today's measured headroom is 84 days. An alert that fires on that is
        another always-true alert, so this pins the quiet case with the real
        production number rather than an arbitrary comfortable one.
        """
        svc, bot, _ = self._make_service()
        t0 = datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)

        await svc._evaluate_thresholds({"db.pgdata_days_to_full": 84.0}, t0)
        await svc._evaluate_thresholds(
            {"db.pgdata_days_to_full": 84.0}, t0 + timedelta(seconds=121)
        )
        assert "db.pgdata_days_to_full" not in svc._alert_state
        assert bot.broadcast_monitoring.call_count == 0

    @pytest.mark.asyncio
    async def test_hypertable_size_gauges_unique_per_table(self, monkeypatch):
        svc, _, registry = self._make_service()

        class _FakeCM:
            async def __aenter__(self):
                return object()

            async def __aexit__(self, *exc):
                return False

        monkeypatch.setattr(
            "booksmart.monitoring.service.pg_health_check",
            AsyncMock(return_value=True),
        )
        monkeypatch.setattr(
            "booksmart.monitoring.service.get_pg_session",
            lambda: _FakeCM(),
        )
        svc._load_pgdata_bytes = AsyncMock(return_value=1_000_000)
        svc._load_hypertable_size_bytes = AsyncMock(return_value=12345)

        await svc._collect_db_metric(
            datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc)
        )

        size_keys = {
            k for k in registry._gauges if k.startswith("db.hypertable_size.")
        }
        # One gauge per table, not collapsed onto a single shared key, and
        # asserted BY NAME rather than by count: a count passes when one table
        # is silently swapped for another, which is the failure that matters
        # here, since a table dropped from _HYPERTABLE_SIZE_TABLES stops being
        # watched without anything going red.
        assert size_keys == {
            "db.hypertable_size.trades",
            "db.hypertable_size.bbo_quotes",
            "db.hypertable_size.mbp_snapshots",
            "db.hypertable_size.options_trades",
            "db.hypertable_size.large_trade_alerts",
            "db.hypertable_size.large_trade_followthroughs",
            "db.hypertable_size.svi_alerts",
            "db.hypertable_size.uoa_events",
            "db.hypertable_size.heatmap_columns",
        }

    @pytest.mark.asyncio
    async def test_tape_freshness_survives_a_poisoned_probe_session(
        self, monkeypatch
    ):
        """A capacity gauge must not be able to disable the tape-stall detector.

        Measured in production on 2026-08-20. One pooled connection went
        invalid mid-cycle, and because every DB probe shares a single session
        and each one swallows its own exception without rolling back, the nine
        hypertable-size probes poisoned the tape-freshness probe that runs
        after them. All three products logged thirteen failed probes per cycle
        for five consecutive cycles.

        What makes it worth a test rather than a log line is that the failure
        is silent at the alert layer. ``tape_is_stalled`` treats a missing
        reading as absence of evidence and returns False, so a blacked-out
        cycle publishes ``db.tape_stalled`` as an affirmative 0.0 rather than
        going absent. The comment above that threshold says the detector is
        deliberately not conditioned on anything else, because it has to keep
        working "when the reason is one no guard anticipated"; sharing a
        session with nine capacity probes is exactly such a condition.

        The fake reproduces the real shape rather than a generic error: the
        FIRST session raises PendingRollbackError for every statement once it
        is invalid, and only a NEWLY opened session answers.
        """
        svc, _, registry = self._make_service()
        sessions_opened: list = []

        class _Session:
            def __init__(self, poisoned: bool):
                self.poisoned = poisoned

            async def execute(self, *_args, **_kwargs):
                if self.poisoned:
                    raise PendingRollbackError(
                        "Can't reconnect until invalid transaction is rolled back."
                    )
                return SimpleNamespace(scalar_one_or_none=lambda: 42.0)

        class _FakeCM:
            async def __aenter__(self):
                session = _Session(poisoned=not sessions_opened)
                sessions_opened.append(session)
                return session

            async def __aexit__(self, *exc):
                return False

        monkeypatch.setattr(
            "booksmart.monitoring.service.pg_health_check",
            AsyncMock(return_value=True),
        )
        monkeypatch.setattr(
            "booksmart.monitoring.service.get_pg_session",
            lambda: _FakeCM(),
        )

        await svc._collect_db_metric(
            datetime(2026, 8, 20, 17, 24, tzinfo=timezone.utc)
        )

        assert "db.tape_live_age_seconds" in registry._gauges, (
            "the tape-freshness probe shares its session with the capacity "
            "probes, so one invalidated connection blacks out the CRITICAL "
            "tape-stall detector for the rest of the cycle"
        )
        assert registry._gauges["db.tape_live_age_seconds"][0] == 42.0

    # ── Persistence: one poisoned point must not kill the batch (S39) ─────

    @staticmethod
    def _patch_metrics_session(monkeypatch, reject):
        """Patch get_pg_session with a session that rejects rows at flush time.

        Models the two DB behaviours that made S39 bite: a row is rejected
        only when the INSERT is flushed (never on ``add``), and a failed flush
        aborts the whole transaction until it is rolled back — either fully or
        to a SAVEPOINT. Returns the session so the test can see what landed.
        """

        class _FakeSavepoint:
            def __init__(self, session):
                self._session = session

            async def __aenter__(self):
                return self

            async def __aexit__(self, exc_type, exc, tb):
                if exc_type is not None:
                    # ROLLBACK TO SAVEPOINT: drop only this point's row and
                    # clear the abort so the transaction can carry on.
                    self._session._pending.clear()
                    self._session._aborted = False
                return False

        class _FakeSession:
            def __init__(self):
                self._pending = []
                self._aborted = False
                self.written = []

            def add(self, row):
                self._pending.append(row)

            def add_all(self, rows):
                self._pending.extend(rows)

            async def flush(self):
                if self._aborted:
                    raise RuntimeError(
                        "current transaction is aborted, commands ignored "
                        "until end of transaction block"
                    )
                pending, self._pending = self._pending, []
                if any(reject(row) for row in pending):
                    self._aborted = True
                    raise ValueError(
                        "numeric field overflow: a field with precision 14, "
                        "scale 4 must round to an absolute value less than 10^10"
                    )
                self.written.extend(pending)

            async def rollback(self):
                self._pending.clear()
                self._aborted = False

            def begin_nested(self):
                return _FakeSavepoint(self)

        session = _FakeSession()

        class _FakeSessionCM:
            async def __aenter__(self):
                return session

            async def __aexit__(self, exc_type, exc, tb):
                if exc_type is None:
                    await session.flush()  # get_pg_session commits on success
                return False

        monkeypatch.setattr(
            "booksmart.monitoring.service.get_pg_session",
            lambda: _FakeSessionCM(),
        )
        return session

    @staticmethod
    def _poisoned_points():
        """A batch whose second point is the one the DB will reject.

        The heartbeat sits *after* the poison on purpose: an isolation retry
        that forgot the rollback would still lose it to the aborted
        transaction.
        """
        now = datetime.now(timezone.utc)
        return [
            MetricPoint(time=now, component="process", metric_name="memory_mb", value=512.0),
            MetricPoint(time=now, component="db", metric_name="pgdata_bytes", value=1.1e10),
            MetricPoint(time=now, component="heartbeat", metric_name="alive", value=1.0),
            MetricPoint(time=now, component="feed", metric_name="connected", value=1.0),
        ]

    @staticmethod
    def _reject_oversized_pgdata(row):
        return row.component == "db" and float(row.value) >= 1e10

    @pytest.mark.asyncio
    async def test_persist_isolates_poisoned_point_from_heartbeat(self, monkeypatch):
        """A rejected point must not take the rest of the batch down with it.

        2026-07-24 (S23/S39): db.pgdata_bytes crossed 10 GB and overflowed
        numeric(14,4), which failed the whole batch — so component='heartbeat'
        stopped being written and the dead-man switch (watchdog.py) latched on
        a frozen last_seen.
        """
        session = self._patch_metrics_session(
            monkeypatch, reject=self._reject_oversized_pgdata
        )
        svc, _, _ = self._make_service()

        await svc._persist_metrics(self._poisoned_points())

        written = {(r.component, r.metric_name) for r in session.written}
        # The row the dead-man switch reads must survive above all else.
        assert ("heartbeat", "alive") in written
        assert ("process", "memory_mb") in written
        assert ("feed", "connected") in written
        # Only the poisoned point is dropped.
        assert ("db", "pgdata_bytes") not in written

    @pytest.mark.asyncio
    async def test_persist_logs_rejected_point_with_error_text(self, monkeypatch):
        """The dropped point is named in the log, with the driver's message.

        M0b lesson: error_class alone is not diagnosable — only the message
        text identifies which column overflowed.
        """
        self._patch_metrics_session(monkeypatch, reject=self._reject_oversized_pgdata)
        svc, _, _ = self._make_service()

        with patch("booksmart.monitoring.service.logger") as log:
            await svc._persist_metrics(self._poisoned_points())

        calls = [
            c for c in log.error.call_args_list
            if c.args and c.args[0] == "monitoring.persist_point_failed"
        ]
        assert len(calls) == 1
        kwargs = calls[0].kwargs
        assert kwargs["component"] == "db"
        assert kwargs["metric_name"] == "pgdata_bytes"
        assert kwargs["error_class"] == "ValueError"
        assert "numeric field overflow" in kwargs["error"]



class TestSystemMetricModel:
    def test_model_tablename(self):
        from booksmart.core.models import SystemMetricModel

        assert SystemMetricModel.__tablename__ == "system_metrics"

    def test_model_columns(self):
        from booksmart.core.models import SystemMetricModel

        col_names = {c.name for c in SystemMetricModel.__table__.columns}
        # WP5 / 0020: instrument added for shared-spine keying.
        assert col_names == {"time", "component", "metric_name", "instrument", "value", "labels"}

    def test_model_primary_key(self):
        from booksmart.core.models import SystemMetricModel

        pk_cols = {c.name for c in SystemMetricModel.__table__.primary_key.columns}
        # WP5 / 0020: instrument joins the PK so each product's heartbeat is distinct.
        assert pk_cols == {"time", "component", "metric_name", "instrument"}



class TestWatchdogDeadManDelivery:
    """The dead-man alert reaches the CONFIGURED group, or says it could not.

    ``TelegramConfig.group_id`` defaults to empty rather than to a group id
    because a hardcoded default has already misdelivered: on 2026-07-20 GC ran
    with a stale ``.env.prod`` that carried no ``TELEGRAM_GROUP_ID``, the default
    took over, and ~2.1h of alerts went to the supergroup the operator had
    migrated away from. Silence in the new group was the only symptom.

    The watchdog is the only ``src/`` reader of this field — the main pipeline
    takes its chat id from the SessionProfile — so these tests are where the
    fail-closed contract lives: no send, plus an explicit ``undeliverable``
    record, so a misconfigured env reads as broken rather than as healthy.
    """

    @staticmethod
    async def _run_one_check(group_id: str, db_ready: bool = True):
        """Drive ``run_watchdog`` through exactly one stale-heartbeat check.

        Returns ``(bot mock, list of structlog event names)``. Events come from
        ``structlog.testing.capture_logs``, not ``caplog``: this logger is a
        structlog one and the configured factory prints straight to stdout, so
        nothing reaches the stdlib handlers pytest captures.

        The loop is a bare ``while True`` whose only exit is the trailing
        ``asyncio.sleep``, and ``CancelledError`` is the one exception it
        re-raises instead of swallowing (watchdog.py:146), so raising it from the
        patched sleep ends the iteration on the loop's own documented path — it
        cannot be mistaken for ``watchdog.loop_error``.
        """
        bot = AsyncMock()
        tg = MagicMock(bot_token="token", group_id=group_id, monitoring_thread_id=1)

        result = MagicMock()
        result.scalar.return_value = None  # no heartbeat row at all → stale
        session = AsyncMock()
        session.execute = AsyncMock(return_value=result)
        db_ctx = AsyncMock()
        db_ctx.__aenter__ = AsyncMock(return_value=session)
        db_ctx.__aexit__ = AsyncMock(return_value=False)

        spec = MagicMock(root_symbol="GC")
        spec.market_hours.is_open.return_value = True  # closed markets skip the check

        async def _stop(_seconds):
            raise asyncio.CancelledError

        from structlog.testing import capture_logs

        from booksmart.monitoring import watchdog

        with (
            patch.object(watchdog, "load_config", return_value=MagicMock()),
            patch.object(watchdog, "TelegramConfig", return_value=tg),
            patch.object(watchdog, "init_postgres", new_callable=AsyncMock),
            # The readiness wait sleeps on the same `asyncio` module object the
            # loop's exit is patched through, so leaving it real would raise
            # CancelledError before the first check instead of after it.
            patch.object(
                watchdog, "wait_for_postgres", AsyncMock(return_value=db_ready)
            ),
            patch.object(watchdog, "get_pg_session", return_value=db_ctx),
            patch.object(watchdog, "Bot", return_value=bot),
            # Resolved by a function-local import, so patch the products module.
            patch("booksmart.products.get_product", return_value=spec),
            patch("booksmart.products.load_profile_from_env"),
            patch.object(watchdog.asyncio, "sleep", _stop),
        ):
            with capture_logs() as logs:
                with pytest.raises(asyncio.CancelledError):
                    await watchdog.run_watchdog()

        return bot, [entry["event"] for entry in logs]

    @pytest.mark.asyncio
    async def test_db_not_ready_is_logged_rather_than_claimed_connected(self):
        """An auto-heal restart brings this process up while Postgres replays WAL.

        `init_postgres` builds a lazy engine and never connects, so the old
        unconditional `watchdog.db_connected` was a claim the boot could not
        support: measured 2026-08-13, the product process logged the equivalent
        line 21.3 s before the server accepted connections.
        """
        _, events = await self._run_one_check(
            group_id="-1004419477368", db_ready=False
        )

        assert "watchdog.db_not_ready" in events
        assert "watchdog.db_connected" not in events

    def test_group_id_default_is_empty(self, monkeypatch):
        """No env var → no group, never the retired supergroup."""
        monkeypatch.delenv("TELEGRAM_GROUP_ID", raising=False)
        from booksmart.config import TelegramConfig

        assert TelegramConfig().group_id == ""

    @pytest.mark.asyncio
    async def test_blank_group_logs_undeliverable_instead_of_sending(self):
        bot, events = await self._run_one_check(group_id="")

        bot.send_message.assert_not_awaited()
        assert "watchdog.dead_man_alert_undeliverable" in events
        # The critical still fires — the process is down either way. The pair is
        # the point: "down" AND "nobody was told".
        assert "watchdog.dead_man_triggered" in events

    @pytest.mark.asyncio
    async def test_configured_group_still_receives_the_alert(self):
        bot, events = await self._run_one_check(group_id="-1004419477368")

        bot.send_message.assert_awaited_once()
        assert bot.send_message.await_args.kwargs["chat_id"] == "-1004419477368"
        assert "watchdog.dead_man_alert_undeliverable" not in events

    @pytest.mark.asyncio
    async def test_dead_man_alert_is_sent_with_html_parse_mode(self):
        """The alert body is HTML, so ``parse_mode`` must travel with it.

        This is a raw ``telegram.Bot``, not BookSmartBot — nothing downstream
        reads ``parse_mode`` off the TelegramMessage, so omitting the kwarg would
        deliver literal ``<b>DEAD MAN TRIGGERED</b>`` markup on the one alert that
        only fires when the system is already down.
        """
        from telegram.constants import ParseMode

        bot, _ = await self._run_one_check(group_id="-1004419477368")

        kwargs = bot.send_message.await_args.kwargs
        assert kwargs["parse_mode"] == ParseMode.HTML
        assert "<b>DEAD MAN TRIGGERED</b>" in kwargs["text"]

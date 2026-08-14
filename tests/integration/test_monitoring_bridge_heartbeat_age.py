"""Bridge heartbeat staleness — the RTT gauge freezes, it does not rise.

``BridgeMetrics.HeartbeatRttMs`` is assigned only on the path that handles a
heartbeat REPLY. When Rithmic stops answering, the field keeps its last good
value, so ``bridge.heartbeat_rtt_ms`` reads 30 ms rather than climbing, and the
existing ``> 5000`` rule can never fire on the condition it appears to watch.
``bridge.connected`` cannot catch it either: the bridge keeps publishing state
STREAMING throughout.

The central test is the CONTROL. It drives the exact signature — frozen-low
RTT, STREAMING, ticks still arriving — through ``_collect_cycle`` and asserts
every pre-existing alarm stays silent while the new rule fires. That is what
makes the rule demonstrably load-bearing rather than merely additional.

120s is calibrated, not guessed. Over one bridge process life (2026-08-14,
73 minutes) there were 152 gaps between answered heartbeats: min 21.4s, median
30.0s, mean 30.0s, p95 36.5s, max 45.1s, and the single gap above 45s sat at
the edge of a degraded episode. 120s is four missed heartbeats and 2.7x the
worst legitimate gap.

WARNING rather than CRITICAL because ticks kept flowing throughout that
degraded episode (``feed.last_tick_age_seconds`` 0.0003 to 0.19s). A silent
heartbeat is a degraded control channel, not lost market data; the alarm for
lost market data already exists and is CRITICAL.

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

KEY = "bridge.heartbeat_age_seconds"
RTT_KEY = "bridge.heartbeat_rtt_ms"

_RULE = next(r for r in _THRESHOLDS if r["key"] == KEY)
_LIMIT = float(_RULE["value"])
_RTT_LIMIT = float(next(r for r in _THRESHOLDS if r["key"] == RTT_KEY)["value"])

# Measured 2026-08-14 over one bridge process life: the longest interval between
# two answered heartbeats, 45.1s, against a 30s nominal cadence. EVIDENCE, not
# configuration — the assertion below pins that it is not the threshold, so a
# retune down to 40s would fail loudly instead of quietly making the
# no-false-fire tests vacuous.
_MEASURED_WORST_LEGIT_GAP_S = 45.1

# The frozen value actually observed on the wire while replies were missing.
_FROZEN_RTT_MS = 30.5


def test_measured_worst_gap_is_not_the_threshold():
    """Guard the guard: an ordinary late heartbeat must sit below the limit."""
    assert _MEASURED_WORST_LEGIT_GAP_S < _LIMIT, (
        f"threshold {_LIMIT}s is at or below the worst measured gap between "
        f"answered heartbeats ({_MEASURED_WORST_LEGIT_GAP_S}s) — the alarm "
        f"would fire on a bridge that is merely a beat late"
    )


def test_the_rule_is_a_warning_not_a_critical():
    """Ticks keep flowing while the heartbeat is silent, so this is not an outage.

    Raising it to CRITICAL would put a degraded control channel on the same
    channel as a dark feed, which is how an operator learns to ignore both.
    """
    assert _RULE["severity"] == "WARNING"


def test_the_rule_does_not_double_count_its_own_duration():
    """sustain 0, for the same reason ``feed.last_tick_age_seconds`` uses it.

    The metric IS a duration: a 120s age already means 120s of measured
    silence. The default sustain would require another 120s on top.
    """
    assert _RULE["sustain"] == 0


def _make_feed(
    *,
    age,
    rtt_ms=_FROZEN_RTT_MS,
    connected=True,
    bridge_state="STREAMING",
    tick_age=0.05,
):
    """A feed wearing the frozen-RTT signature: link up, heartbeat silent.

    ``last_tick_age_seconds`` is set explicitly rather than left to MagicMock:
    an auto-created attribute is callable and returns a MagicMock, which the
    collector would try to float().
    """
    feed = MagicMock()
    type(feed).__name__ = "NatsFeed"
    feed.is_connected = MagicMock(return_value=connected)
    feed.last_tick_age_seconds = MagicMock(return_value=tick_age)
    feed.seconds_since_subscribe = MagicMock(return_value=None)
    feed.get_status = MagicMock(
        return_value={
            "connected": connected,
            "bridge.state": bridge_state,
            RTT_KEY: rtt_ms,
            KEY: age,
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
    return [m for m in _alerts(bot) if "heartbeat stale" in m.lower()]


async def _run_cycles(svc, offsets, t0):
    with patch("booksmart.monitoring.service.datetime") as mock_dt:
        for offset in offsets:
            mock_dt.now.return_value = t0 + timedelta(seconds=offset)
            await svc._collect_cycle()


# Monday 2026-07-27 18:00 UTC = 14:00 ET — inside RTH for all three products,
# clear of the 16:15 equity halt and the 17:00 maintenance break.
T0 = datetime(2026, 7, 27, 18, 0, tzinfo=timezone.utc)


class TestFrozenRttSignature:
    @pytest.mark.asyncio
    async def test_a_silent_heartbeat_fires_a_warning(self):
        svc, bot, _ = _make_service(_make_feed(age=600.0))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30], T0)

        fired = _stale_alerts(bot)
        assert len(fired) == 1
        assert "WARNING" in fired[0]
        assert "600" in fired[0]

    @pytest.mark.asyncio
    async def test_pre_existing_alarms_stay_silent(self):
        """THE CONTROL — why a silent heartbeat is invisible today.

        Every existing gauge reads healthy under the exact signature: the link
        is up, the bridge says STREAMING, market data is arriving, and the RTT
        is frozen at a value far BELOW its own alarm rather than above it. If
        one of the old alarms ever starts catching this, the new rule's
        justification changes and that should be a deliberate decision.
        """
        svc, bot, registry = _make_service(_make_feed(age=600.0))

        await svc._collect_feed_metric()
        gauges = {f"{p.component}.{p.metric_name}": p.value for p in registry.flush()}

        assert gauges["feed.connected"] == 1.0
        assert gauges["bridge.connected"] == 1.0
        assert gauges["feed.last_tick_age_seconds"] == 0.05
        assert gauges[RTT_KEY] == _FROZEN_RTT_MS
        assert gauges[RTT_KEY] < _RTT_LIMIT, (
            "the frozen RTT must sit below its own threshold — that is the "
            "whole reason the existing rule cannot see this condition"
        )
        assert gauges[KEY] == 600.0

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30], T0)

        msgs = _alerts(bot)
        assert not any("Feed disconnected" in m for m in msgs)
        assert not any("Rithmic bridge unreachable" in m for m in msgs)
        assert not any("FEED STALE" in m for m in msgs)
        assert not any("RTT high" in m for m in msgs)
        assert len(_stale_alerts(bot)) == 1

    @pytest.mark.asyncio
    async def test_not_fired_on_a_single_cycle(self):
        svc, bot, _ = _make_service(_make_feed(age=600.0))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0], T0)

        assert _stale_alerts(bot) == []
        assert KEY in svc._alert_state


class TestNoFalseFire:
    @pytest.mark.asyncio
    async def test_a_beat_late_does_not_fire(self):
        """The worst gap ever measured between answered heartbeats."""
        svc, bot, _ = _make_service(_make_feed(age=_MEASURED_WORST_LEGIT_GAP_S))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30, 60, 121, 300], T0)

        assert _stale_alerts(bot) == []

    @pytest.mark.asyncio
    async def test_threshold_boundary_is_exclusive(self):
        """Op is 'gt': exactly at the limit must not fire, just over must."""
        at_limit, bot_a, _ = _make_service(_make_feed(age=_LIMIT))
        over, bot_o, _ = _make_service(_make_feed(age=_LIMIT + 1.0))

        with _patch_db(market_open=True):
            await _run_cycles(at_limit, [0, 30], T0)
            await _run_cycles(over, [0, 30], T0)

        assert _stale_alerts(bot_a) == []
        assert len(_stale_alerts(bot_o)) == 1

    @pytest.mark.asyncio
    async def test_an_unreadable_stamp_sets_no_gauge_and_cannot_fire(self):
        """None must stay absent, not become a 0.0 that reads as perfect health.

        A gauge set to 0.0 would be silently below every threshold forever,
        which is the frozen-RTT failure wearing a different number.
        """
        svc, bot, registry = _make_service(_make_feed(age=None))

        await svc._collect_feed_metric()
        keys = {f"{p.component}.{p.metric_name}" for p in registry.flush()}
        assert KEY not in keys

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30, 600], T0)

        assert _stale_alerts(bot) == []
        assert KEY not in svc._alert_state

    @pytest.mark.asyncio
    async def test_market_closed_does_not_fire(self):
        svc, bot, _ = _make_service(_make_feed(age=36000.0))

        with _patch_db(market_open=False):
            await _run_cycles(svc, [0, 30, 121, 600], T0)

        assert _stale_alerts(bot) == []

    @pytest.mark.asyncio
    async def test_sustain_clock_does_not_survive_a_scheduled_break(self):
        """A break must reset the clock, not be counted as part of an outage.

        ``_evaluate_thresholds`` skips a key that is absent from the snapshot
        WITHOUT clearing its state, so without an explicit pop in the
        market-closed branch a clock started before the 17:00-18:00 ET halt
        would survive it and fire on the first cycle after reopen.
        """
        svc, bot, _ = _make_service(_make_feed(age=600.0))
        phase = {"open": True}

        with _patch_db(market_open=lambda *a, **k: phase["open"]):
            await _run_cycles(svc, [0], T0)  # open, silent → first-seen recorded
            assert KEY in svc._alert_state

            phase["open"] = False
            await _run_cycles(svc, [30], T0)  # halt → clock discarded
            assert KEY not in svc._alert_state

            phase["open"] = True
            await _run_cycles(svc, [900], T0)  # reopen, first cycle only records

        assert _stale_alerts(bot) == []
        assert KEY in svc._alert_state


class TestTheAlertSaysWhatToDo:
    @pytest.mark.asyncio
    async def test_the_message_names_the_frozen_gauge(self):
        """The operator's first instinct will be to check the RTT, which is fine.

        It reads 30 ms. The message has to say why that is not reassuring, or
        the alert sends its reader to the one number that cannot answer it.
        """
        svc, bot, _ = _make_service(_make_feed(age=600.0))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30], T0)

        fired = _stale_alerts(bot)
        assert len(fired) == 1
        assert "RTT" in fired[0]

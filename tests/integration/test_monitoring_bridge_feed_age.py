"""Bridge feed age — data arriving fast and data arriving current are different.

On 2026-08-21 the bridge served a tape 470-489s behind the market for most of
the cash session and nothing fired. It had not disconnected, stalled or dropped
anything: it had fallen to ~38% of real time under the ES/NQ option chains, so
it was reading every frame and publishing them at 13,000-15,500 msg/s, simply
further and further behind. The frontend showed prices eight minutes old.

Every existing rule is blind to this, and ``feed.last_tick_age_seconds`` is the
one that hurts. It measures how long since a tick ARRIVED, and ticks were
arriving 15,000 times a second, so it read ~0 throughout — the healthiest number
on the board. ``bridge.connected`` read 1, state STREAMING. The heartbeat was
answered, so ``bridge.heartbeat_age_seconds`` read ~1s. The RTT sat at 766ms,
below its own 5000ms limit. Arrival recency is not content currency, and until
now nothing measured the second one.

The central test is the CONTROL. It drives the exact measured signature through
``_collect_cycle`` and asserts every pre-existing alarm stays silent while the
new rule fires. That is what makes the rule load-bearing rather than additional.

180s is calibrated, not guessed. Reconstructed from 46 ``large_trade`` emissions
that day, each carrying the log's wall clock and the Rithmic exchange ``ssboe``
of the print behind it: from 08:03 to 13:11 the feed ran 0-9s behind, with three
isolated spikes at 17.9s, 83.6s and 69.5s that recovered on their own. It then
climbed monotonically — 47.8s, 86.6s, 175.2s, 491.0s — from the 13:30 UTC cash
open. 180s is 2.15x the worst spike that self-corrected, and it is also the
point at which the operator noticed unaided ("at least 3 minutes behind").

CRITICAL, unlike the heartbeat rule. A silent heartbeat is a degraded control
channel while market data still flows. This is worse than a dark feed: a dark
feed is visibly dark, and this one looks live while every price on it is wrong.
Signals were emitted against eight-minute-old gold for hours.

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

KEY = "bridge.feed_age_seconds"
RTT_KEY = "bridge.heartbeat_rtt_ms"
HB_AGE_KEY = "bridge.heartbeat_age_seconds"
TICK_AGE_KEY = "feed.last_tick_age_seconds"

_RULE = next(r for r in _THRESHOLDS if r["key"] == KEY)
_LIMIT = float(_RULE["value"])
_RTT_LIMIT = float(next(r for r in _THRESHOLDS if r["key"] == RTT_KEY)["value"])
_HB_AGE_LIMIT = float(next(r for r in _THRESHOLDS if r["key"] == HB_AGE_KEY)["value"])
_TICK_AGE_LIMIT = float(next(r for r in _THRESHOLDS if r["key"] == TICK_AGE_KEY)["value"])

# Measured 2026-08-21: the worst transient lag spike that recovered without
# intervention, out of a morning that otherwise ran 0-9s behind. EVIDENCE, not
# configuration — the assertion below pins that it is not the threshold, so a
# retune down to 60s would fail loudly rather than quietly making the
# no-false-fire tests vacuous.
_MEASURED_WORST_LEGIT_SPIKE_S = 83.6

# The state of every other gauge while the feed was eight minutes stale.
_INCIDENT_FEED_AGE_S = 489.0
_INCIDENT_RTT_MS = 766.0
_INCIDENT_HB_AGE_S = 1.0
_INCIDENT_TICK_AGE_S = 0.05


def test_measured_worst_spike_is_not_the_threshold():
    """Guard the guard: a transient burst that self-corrects must not fire."""
    assert _MEASURED_WORST_LEGIT_SPIKE_S < _LIMIT, (
        f"threshold {_LIMIT}s is at or below the worst measured lag spike that "
        f"recovered on its own ({_MEASURED_WORST_LEGIT_SPIKE_S}s) — the alarm "
        f"would fire on a bridge that catches up unaided"
    )


def test_the_rule_is_critical():
    """A feed that looks live and is wrong is worse than one that is dark."""
    assert _RULE["severity"] == "CRITICAL"


def test_the_rule_does_not_double_count_its_own_duration():
    """sustain 0, as for both sibling age rules: the metric IS a duration."""
    assert _RULE["sustain"] == 0


def _make_feed(
    *,
    feed_age,
    rtt_ms=_INCIDENT_RTT_MS,
    hb_age=_INCIDENT_HB_AGE_S,
    connected=True,
    bridge_state="STREAMING",
    tick_age=_INCIDENT_TICK_AGE_S,
):
    """A feed wearing the measured signature: fast, connected, and far behind.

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
            HB_AGE_KEY: hb_age,
            KEY: feed_age,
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


def _lag_alerts(bot):
    return [m for m in _alerts(bot) if "behind the market" in m.lower()]


async def _run_cycles(svc, offsets, t0):
    with patch("booksmart.monitoring.service.datetime") as mock_dt:
        for offset in offsets:
            mock_dt.now.return_value = t0 + timedelta(seconds=offset)
            await svc._collect_cycle()


# Monday 2026-07-27 18:00 UTC = 14:00 ET — inside RTH for all three products,
# clear of the 16:15 equity halt and the 17:00 maintenance break.
T0 = datetime(2026, 7, 27, 18, 0, tzinfo=timezone.utc)


class TestLaggingFeedSignature:
    @pytest.mark.asyncio
    async def test_a_lagging_feed_fires_a_critical(self):
        svc, bot, _ = _make_service(_make_feed(feed_age=_INCIDENT_FEED_AGE_S))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30], T0)

        fired = _lag_alerts(bot)
        assert len(fired) == 1
        assert "CRITICAL" in fired[0]
        assert "489" in fired[0]

    @pytest.mark.asyncio
    async def test_pre_existing_alarms_stay_silent(self):
        """THE CONTROL — why eight minutes of lag was invisible for six hours.

        Every gauge on the board reads healthy under the measured signature,
        and two of them read BETTER than healthy: ticks are arriving every
        50ms, and the heartbeat was answered a second ago. If one of the old
        alarms ever starts catching this, the new rule's justification changes
        and that should be a deliberate decision rather than a silent overlap.
        """
        svc, bot, registry = _make_service(_make_feed(feed_age=_INCIDENT_FEED_AGE_S))

        await svc._collect_feed_metric()
        gauges = {f"{p.component}.{p.metric_name}": p.value for p in registry.flush()}

        assert gauges["feed.connected"] == 1.0
        assert gauges["bridge.connected"] == 1.0
        assert gauges[KEY] == _INCIDENT_FEED_AGE_S

        assert gauges[TICK_AGE_KEY] < _TICK_AGE_LIMIT, (
            "ticks were arriving 15,000 times a second while the data on them "
            "was eight minutes old — arrival recency is the gauge that makes "
            "this condition look healthiest, not merely the one that misses it"
        )
        assert gauges[RTT_KEY] < _RTT_LIMIT
        assert gauges[HB_AGE_KEY] < _HB_AGE_LIMIT

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30], T0)

        msgs = _alerts(bot)
        assert not any("Feed disconnected" in m for m in msgs)
        assert not any("Rithmic bridge unreachable" in m for m in msgs)
        assert not any("FEED STALE" in m for m in msgs)
        assert not any("RTT high" in m for m in msgs)
        assert not any("heartbeat stale" in m.lower() for m in msgs)
        assert len(_lag_alerts(bot)) == 1

    @pytest.mark.asyncio
    async def test_not_fired_on_a_single_cycle(self):
        svc, bot, _ = _make_service(_make_feed(feed_age=_INCIDENT_FEED_AGE_S))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0], T0)

        assert _lag_alerts(bot) == []
        assert KEY in svc._alert_state

    @pytest.mark.asyncio
    async def test_it_fires_early_in_the_ramp_not_at_the_end(self):
        """The whole point is catching this at 3 minutes, not at 8.

        The measured ramp passed 175.2s at 13:48 and 491.0s at 13:56. Firing
        only at the latter would page eight minutes into a divergence that was
        already legible, and readable-in-hindsight is what it did all day.
        """
        svc, bot, _ = _make_service(_make_feed(feed_age=185.0))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30], T0)

        assert len(_lag_alerts(bot)) == 1


class TestNoFalseFire:
    @pytest.mark.asyncio
    async def test_a_recovering_spike_does_not_fire(self):
        """The worst transient lag that corrected itself that morning."""
        svc, bot, _ = _make_service(_make_feed(feed_age=_MEASURED_WORST_LEGIT_SPIKE_S))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30, 60, 121, 300], T0)

        assert _lag_alerts(bot) == []

    @pytest.mark.asyncio
    async def test_threshold_boundary_is_exclusive(self):
        """Op is 'gt': exactly at the limit must not fire, just over must."""
        at_limit, bot_a, _ = _make_service(_make_feed(feed_age=_LIMIT))
        over, bot_o, _ = _make_service(_make_feed(feed_age=_LIMIT + 1.0))

        with _patch_db(market_open=True):
            await _run_cycles(at_limit, [0, 30], T0)
            await _run_cycles(over, [0, 30], T0)

        assert _lag_alerts(bot_a) == []
        assert len(_lag_alerts(bot_o)) == 1

    @pytest.mark.asyncio
    async def test_an_unreadable_ssboe_sets_no_gauge_and_cannot_fire(self):
        """None must stay absent, not become a 0.0 that reads as perfect health.

        The bridge publishes ``last_trade_ssboe: 0`` before its first trade, so
        this is the cold-start path, not an exotic one.
        """
        svc, bot, registry = _make_service(_make_feed(feed_age=None))

        await svc._collect_feed_metric()
        keys = {f"{p.component}.{p.metric_name}" for p in registry.flush()}
        assert KEY not in keys

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30, 600], T0)

        assert _lag_alerts(bot) == []
        assert KEY not in svc._alert_state

    @pytest.mark.asyncio
    async def test_market_closed_does_not_fire(self):
        """Overnight the last trade is legitimately hours old."""
        svc, bot, _ = _make_service(_make_feed(feed_age=36000.0))

        with _patch_db(market_open=False):
            await _run_cycles(svc, [0, 30, 121, 600], T0)

        assert _lag_alerts(bot) == []

    @pytest.mark.asyncio
    async def test_sustain_clock_does_not_survive_a_scheduled_break(self):
        """A break must reset the clock, not be counted as part of an outage.

        ``_evaluate_thresholds`` skips a key absent from the snapshot WITHOUT
        clearing its state, so without an explicit pop in the market-closed
        branch a clock started before the 17:00-18:00 ET halt would survive it
        and fire on the first cycle after reopen.
        """
        svc, bot, _ = _make_service(_make_feed(feed_age=_INCIDENT_FEED_AGE_S))
        phase = {"open": True}

        with _patch_db(market_open=lambda *a, **k: phase["open"]):
            await _run_cycles(svc, [0], T0)  # open, lagging → first-seen recorded
            assert KEY in svc._alert_state

            phase["open"] = False
            await _run_cycles(svc, [30], T0)  # halt → clock discarded
            assert KEY not in svc._alert_state

            phase["open"] = True
            await _run_cycles(svc, [900], T0)  # reopen, first cycle only records

        assert _lag_alerts(bot) == []
        assert KEY in svc._alert_state


class TestTheAlertSaysWhatToDo:
    @pytest.mark.asyncio
    async def test_the_message_distinguishes_lag_from_silence(self):
        """The operator's instinct will be to check whether data is arriving.

        It is, at fifteen thousand messages a second. The message has to say
        that the feed is flowing and behind, or it sends its reader to the one
        class of gauge that cannot answer it — the same trap the whole incident
        turned on.
        """
        svc, bot, _ = _make_service(_make_feed(feed_age=_INCIDENT_FEED_AGE_S))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30], T0)

        fired = _lag_alerts(bot)
        assert len(fired) == 1
        assert "arriving" in fired[0].lower()

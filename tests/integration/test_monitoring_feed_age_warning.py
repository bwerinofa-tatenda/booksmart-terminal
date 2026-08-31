"""WARNING tier under the 180s feed-age CRITICAL — operator ruling 2026-08-31.

The 2026-08-31 backlog peaked near 81s and fired nothing: the operator caught
it by eye against a second screen. Episodes below the CRITICAL line need to
page without revisiting D351's 180s calibration, so this is a second rule on
the same key: >60s sustained 120s, WARNING, silent above 180s where the
CRITICAL owns the message. Amplitude alone cannot separate a real episode
from the worst measured self-recovering spike (83.6s); the sustain does.

Two rules on one key is new: ``_alert_state``/``_alert_cooldown`` were keyed
by metric key alone, so the CRITICAL's not-violated branch would clear the
WARNING's sustain clock every cycle, and a WARNING fire would start a shared
cooldown that gags the escalation to CRITICAL. The coexistence tests here pin
per-rule state, not just the new rule.
"""

from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from booksmart.monitoring.registry import MetricsRegistry
from booksmart.monitoring.service import _THRESHOLDS, MonitoringService

KEY = "bridge.feed_age_seconds"

_CRITICAL_RULE = next(
    r for r in _THRESHOLDS if r["key"] == KEY and r["severity"] == "CRITICAL"
)

# Measured 2026-08-21 (see test_monitoring_bridge_feed_age.py): the worst
# transient spike that recovered unaided. The WARNING floor sits BELOW it on
# purpose; persistence, not amplitude, is what keeps this spike silent.
_MEASURED_WORST_LEGIT_SPIKE_S = 83.6

# Measured 2026-08-31: the episode that went unpaged (peak ~81s, ~25 min).
_UNPAGED_EPISODE_AGE_S = 81.0


def _warn_rule() -> dict:
    rules = [r for r in _THRESHOLDS if r["key"] == KEY and r["severity"] == "WARNING"]
    if not rules:
        pytest.fail(f"no WARNING tier on {KEY}")
    assert len(rules) == 1
    return rules[0]


def _make_feed(age):
    """``age`` is a float, or a dict whose ``"age"`` is read on every cycle."""
    read = (lambda: age["age"]) if isinstance(age, dict) else (lambda: age)
    feed = MagicMock()
    type(feed).__name__ = "NatsFeed"
    feed.is_connected = MagicMock(return_value=True)
    feed.last_tick_age_seconds = MagicMock(return_value=0.05)
    feed.seconds_since_subscribe = MagicMock(return_value=None)
    feed.get_status = MagicMock(
        side_effect=lambda: {
            "connected": True,
            "bridge.state": "STREAMING",
            "bridge.heartbeat_rtt_ms": 766.0,
            "bridge.heartbeat_age_seconds": 1.0,
            KEY: read(),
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


def _calls(bot):
    return bot.broadcast_monitoring.call_args_list


def _alerts(bot):
    return [c[0][0].text for c in _calls(bot)]


def _warn_alerts(bot):
    return [m for m in _alerts(bot) if "MONITORING ALERT - WARNING" in m and "late" in m]


def _critical_alerts(bot):
    return [m for m in _alerts(bot) if "behind the market" in m.lower()]


def _feed_age_alerts(bot):
    """Both tiers; the 5-minute heartbeat also lands in broadcast_monitoring,
    so 'no alert' can never be asserted as 'no message'."""
    return _warn_alerts(bot) + _critical_alerts(bot)


async def _run_cycles(svc, offsets, t0):
    with patch("booksmart.monitoring.service.datetime") as mock_dt:
        for offset in offsets:
            mock_dt.now.return_value = t0 + timedelta(seconds=offset)
            await svc._collect_cycle()


# Monday 2026-07-27 18:00 UTC = 14:00 ET — inside RTH, clear of breaks.
T0 = datetime(2026, 7, 27, 18, 0, tzinfo=timezone.utc)


class TestTheTierItself:
    def test_calibrated_as_ruled(self):
        rule = _warn_rule()
        assert rule["value"] == 60
        assert rule["sustain"] == 120

    def test_the_floor_sits_below_the_worst_transient(self):
        """Amplitude cannot clear 83.6s; the sustain test below is what does."""
        assert _warn_rule()["value"] < _MEASURED_WORST_LEGIT_SPIKE_S

    def test_silent_above_the_critical_line(self):
        """One episode, one page: past 180s the CRITICAL owns the message."""
        assert _warn_rule()["ceiling"] == _CRITICAL_RULE["value"]

    def test_template_cannot_shadow_the_critical_filters(self):
        """Tests filter CRITICALs on 'behind the market'; the WARNING must not
        match it, or every no-false-fire assertion goes vacuous."""
        rendered = _warn_rule()["template"].format(value=81.0)
        assert "behind the market" not in rendered.lower()
        assert "FEED STALE" not in rendered


class TestTheUnpagedEpisode:
    @pytest.mark.asyncio
    async def test_81s_sustained_fires_a_warning_and_no_critical(self):
        svc, bot, _ = _make_service(_make_feed(_UNPAGED_EPISODE_AGE_S))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30, 60, 90, 121], T0)

        fired = _warn_alerts(bot)
        assert len(fired) == 1
        assert "81" in fired[0]
        assert _critical_alerts(bot) == []

    @pytest.mark.asyncio
    async def test_the_warning_is_routed_with_its_severity(self):
        """The bot routes CRITICALs to the critical topic off this kwarg, so a
        WARNING mislabeled CRITICAL would page the wrong channel."""
        svc, bot, _ = _make_service(_make_feed(_UNPAGED_EPISODE_AGE_S))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 121], T0)

        warn_calls = [
            c for c in _calls(bot) if "MONITORING ALERT - WARNING" in c[0][0].text
        ]
        assert len(warn_calls) == 1
        assert warn_calls[0].kwargs.get("severity") == "WARNING"


class TestNoFalseFire:
    @pytest.mark.asyncio
    async def test_a_transient_spike_stays_silent(self):
        """The 83.6s spike recovered inside a minute; the sustain outlives it."""
        age = {"age": _MEASURED_WORST_LEGIT_SPIKE_S}
        svc, bot, _ = _make_service(_make_feed(age))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30], T0)
            age["age"] = 5.0
            await _run_cycles(svc, [60, 90, 121, 300], T0)

        assert _feed_age_alerts(bot) == []

    @pytest.mark.asyncio
    async def test_the_floor_is_exclusive(self):
        svc, bot, _ = _make_service(_make_feed(60.0))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30, 121, 300], T0)

        assert _feed_age_alerts(bot) == []

    @pytest.mark.asyncio
    async def test_the_status_cadence_baseline_stays_silent(self):
        """15-26s is the healthy reading between bridge status refreshes."""
        age = {"age": 15.0}
        svc, bot, _ = _make_service(_make_feed(age))

        with _patch_db(market_open=True):
            for i, offset in enumerate(range(0, 331, 30)):
                age["age"] = 15.0 + (i % 4) * 3.7
                await _run_cycles(svc, [offset], T0)

        assert _feed_age_alerts(bot) == []

    @pytest.mark.asyncio
    async def test_market_close_clears_the_warning_clock(self):
        """A clock armed before a halt must not shorten the sustain after it."""
        phase = {"open": True}
        svc, bot, _ = _make_service(_make_feed(_UNPAGED_EPISODE_AGE_S))

        with _patch_db(market_open=lambda *a, **k: phase["open"]):
            await _run_cycles(svc, [0, 30], T0)  # armed at 0
            phase["open"] = False
            await _run_cycles(svc, [60], T0)  # halt discards the clock
            phase["open"] = True
            await _run_cycles(svc, [90, 150], T0)  # re-armed at 90
            assert _warn_alerts(bot) == []  # 60s elapsed, not 150
            await _run_cycles(svc, [211], T0)  # 121s since re-arm

        assert len(_warn_alerts(bot)) == 1


class TestCoexistenceWithTheCritical:
    """Two rules, one key: each needs its own sustain clock and cooldown."""

    @pytest.mark.asyncio
    async def test_a_critical_episode_pages_once_at_critical(self):
        svc, bot, _ = _make_service(_make_feed(489.0))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30, 60, 90, 121, 150], T0)

        fired = _critical_alerts(bot)
        assert len(fired) == 1
        assert "489" in fired[0]
        crit_calls = [c for c in _calls(bot) if "behind the market" in c[0][0].text.lower()]
        assert crit_calls[0].kwargs.get("severity") == "CRITICAL"
        assert _warn_alerts(bot) == []

    @pytest.mark.asyncio
    async def test_a_warning_fire_never_gags_the_escalation(self):
        """Shared cooldown would suppress the CRITICAL for 10 minutes after a
        WARNING fired — the escalation is the page that matters most."""
        age = {"age": _UNPAGED_EPISODE_AGE_S}
        svc, bot, _ = _make_service(_make_feed(age))

        with _patch_db(market_open=True):
            await _run_cycles(svc, [0, 30, 60, 90, 121], T0)
            assert len(_warn_alerts(bot)) == 1
            age["age"] = 200.0
            await _run_cycles(svc, [150, 180], T0)

        fired = _critical_alerts(bot)
        assert len(fired) == 1
        assert "200" in fired[0]

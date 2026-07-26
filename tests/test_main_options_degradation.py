from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

import pytest

from booksmart.main import _hedging_snapshot_due
from booksmart.options import startup as options_startup
from booksmart.telegram.bot import BookSmartBot
from booksmart.telegram.formatters import format_hedging_pressure_0dte


class _Provider:
    def __init__(self, value: str) -> None:
        self.value = value


class _OptionsSettings:
    def __init__(self, provider: str) -> None:
        self.provider = _Provider(provider)


def test_initialize_options_feed_success_does_not_mark_degraded(monkeypatch):
    settings = _OptionsSettings("rithmic")
    status_updates: list[tuple[bool, str]] = []
    feed = object()

    monkeypatch.setattr(
        options_startup,
        "create_options_feed",
        lambda provider, config: feed,
    )

    result = options_startup.initialize_options_feed(
        options_settings=settings,
        set_options_status=lambda connected, message: status_updates.append((connected, message)),
    )

    assert result is feed
    assert status_updates == []


def test_initialize_options_feed_auth_error_enters_degraded_mode(monkeypatch):
    settings = _OptionsSettings("oic")
    status_updates: list[tuple[bool, str]] = []

    def _raise_auth_error(provider, config):
        del provider, config
        raise options_startup.OptionsAuthConfigError("missing credentials")

    monkeypatch.setattr(options_startup, "create_options_feed", _raise_auth_error)

    result = options_startup.initialize_options_feed(
        options_settings=settings,
        set_options_status=lambda connected, message: status_updates.append((connected, message)),
    )

    assert result is None
    assert status_updates == [
        (False, "Options feed unavailable (provider=oic): missing credentials")
    ]


def test_initialize_options_feed_provider_error_enters_degraded_mode(monkeypatch):
    settings = _OptionsSettings("rithmic")
    status_updates: list[tuple[bool, str]] = []

    def _raise_provider_error(provider, config):
        del provider, config
        raise options_startup.OptionsProviderError("bridge unavailable")

    monkeypatch.setattr(options_startup, "create_options_feed", _raise_provider_error)

    result = options_startup.initialize_options_feed(
        options_settings=settings,
        set_options_status=lambda connected, message: status_updates.append((connected, message)),
    )

    assert result is None
    assert status_updates == [
        (False, "Options feed unavailable (provider=rithmic): bridge unavailable")
    ]


def test_hedging_snapshot_due_is_false_without_latest_update():
    now = datetime(2026, 4, 25, 12, 0, tzinfo=timezone.utc)

    assert (
        _hedging_snapshot_due(
            last_sent=None,
            now=now,
            market_open=True,
            has_latest_hedging=False,
        )
        is False
    )


def test_hedging_snapshot_due_uses_a_flat_30m_interval_inside_market_hours():
    now = datetime(2026, 4, 25, 12, 0, tzinfo=timezone.utc)

    assert _hedging_snapshot_due(
        last_sent=None,
        now=now,
        market_open=True,
        has_latest_hedging=True,
    )

    # The killzone/off-hours split cadence (10 min in-zone, 60 min out) is gone:
    # one flat 1800s interval now (main.py:185), and the boundary is inclusive.
    assert not _hedging_snapshot_due(
        last_sent=now - timedelta(minutes=29),
        now=now,
        market_open=True,
        has_latest_hedging=True,
    )
    assert _hedging_snapshot_due(
        last_sent=now - timedelta(minutes=30),
        now=now,
        market_open=True,
        has_latest_hedging=True,
    )


def test_hedging_snapshot_never_due_while_the_market_is_closed():
    """The off-hours arm did not slow down — it stopped.

    `killzone_active=False` used to mean "still send, just hourly". Its successor
    `market_open=False` is an outright block (main.py:183), and both live call
    sites feed it from `active_market_hours.is_open(now)`, so no elapsed time can
    make a closed-market snapshot due.
    """
    now = datetime(2026, 4, 25, 12, 0, tzinfo=timezone.utc)

    for elapsed in (timedelta(minutes=30), timedelta(minutes=60), timedelta(days=1)):
        assert not _hedging_snapshot_due(
            last_sent=now - elapsed,
            now=now,
            market_open=False,
            has_latest_hedging=True,
        )
    assert not _hedging_snapshot_due(
        last_sent=None,
        now=now,
        market_open=False,
        has_latest_hedging=True,
    )


# ── 0DTE hedging snapshot post (mirrors hedging_snapshot_loop's 0DTE branch) ──


def _hedging_dict() -> dict:
    return {
        "score": 0.4,
        "direction": "BULLISH",
        "regime": "MEAN_REVERSION",
        "regime_intensity": 0.5,
        "call_wall_strike": 3360.0,
        "put_wall_strike": 3325.0,
        "narrative": "Positive GEX (MEAN_REVERSION regime).",
    }


async def _run_0dte_tick(bot: BookSmartBot, latest_hp: dict | None, *, has_latest: bool) -> bool:
    """Replays one tick of hedging_snapshot_loop's 0DTE branch with real callables.

    Returns True iff the tick posted to the 0DTE thread. Cadence is forced due
    (last_sent=None) so the test isolates the id-gate + bucket-presence checks.
    """
    if not bot.hedging_0dte_thread_id:
        return False
    if not _hedging_snapshot_due(
        last_sent=None, now=datetime.now(timezone.utc), market_open=True,
        has_latest_hedging=has_latest,
    ):
        return False
    bucket_0dte = (latest_hp or {}).get("buckets", {}).get("0dte")
    if bucket_0dte is None:
        return False
    await bot.broadcast_hedging_0dte(
        format_hedging_pressure_0dte(bucket_0dte, "GC", datetime.now(timezone.utc))
    )
    return True


@pytest.mark.asyncio
async def test_0dte_tick_posts_when_bucket_present_and_thread_set():
    bot = BookSmartBot(token="token", group_id="-1003872663727", hedging_0dte_thread_id=32)
    bot._send_to_topic = AsyncMock()
    latest_hp = {"buckets": {"0dte": {"hedging": _hedging_dict(), "quote_count": 8}}}

    posted = await _run_0dte_tick(bot, latest_hp, has_latest=True)

    assert posted is True
    bot._send_to_topic.assert_awaited_once()
    thread_id, _ = bot._send_to_topic.await_args.args
    assert thread_id == 32


@pytest.mark.asyncio
async def test_0dte_tick_skips_when_bucket_absent():
    bot = BookSmartBot(token="token", group_id="-1003872663727", hedging_0dte_thread_id=32)
    bot._send_to_topic = AsyncMock()
    latest_hp = {"buckets": {"weekly": {"hedging": _hedging_dict(), "quote_count": 8}}}

    posted = await _run_0dte_tick(bot, latest_hp, has_latest=True)

    assert posted is False
    bot._send_to_topic.assert_not_awaited()


@pytest.mark.asyncio
async def test_0dte_tick_skips_when_thread_id_unset():
    bot = BookSmartBot(token="token", group_id="-1003872663727")
    bot._send_to_topic = AsyncMock()
    latest_hp = {"buckets": {"0dte": {"hedging": _hedging_dict(), "quote_count": 8}}}

    posted = await _run_0dte_tick(bot, latest_hp, has_latest=True)

    assert posted is False
    bot._send_to_topic.assert_not_awaited()


@pytest.mark.asyncio
async def test_0dte_tick_skips_when_no_latest_hedging():
    bot = BookSmartBot(token="token", group_id="-1003872663727", hedging_0dte_thread_id=32)
    bot._send_to_topic = AsyncMock()

    posted = await _run_0dte_tick(bot, None, has_latest=False)

    assert posted is False
    bot._send_to_topic.assert_not_awaited()

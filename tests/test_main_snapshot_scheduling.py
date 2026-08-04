from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from telegram.constants import ParseMode

from booksmart.core.types import BBOEvent
from booksmart.feeds.rithmic.order_book import OrderBook
from booksmart.main import (
    _HOURLY_MARKET_BRIEF_CRON_HOURS,
    _broadcast_liquidity_posts,
    _completed_gc_daily_session,
    _completed_trading_week_for_weekly_brief,
    _consume_manual_brief_trigger_file,
    _current_gc_session_open,
    _has_new_svi_update,
    _hilo_recompute_due,
    _market_data_broadcasts_allowed,
    _missing_ai_role_providers,
    _normalize_manual_brief_trigger_reason,
    _record_specialist_live_pipeline_skip,
    _snapshot_due,
    _staleness_banner,
    _volume_profile_recovery_coverage,
    _weekly_brief_catch_up_cooldown_until,
    _weekly_brief_catch_up_is_cooling_down,
    _weekly_market_brief_due,
)
from booksmart.telegram.rendering import TelegramMessage


def _utc(hour: int, minute: int = 0) -> datetime:
    return datetime(2026, 4, 23, hour, minute, tzinfo=timezone.utc)


def test_snapshot_due_is_immediately_true_when_never_sent():
    assert _snapshot_due(
        last_sent=None,
        now=_utc(10, 0),
        market_open=True,
        interval_seconds=600,
    )


def test_snapshot_due_is_false_whenever_the_market_is_closed():
    # The market gate wins over both the never-sent case and an elapsed interval.
    assert not _snapshot_due(
        last_sent=None,
        now=_utc(10, 0),
        market_open=False,
        interval_seconds=600,
    )
    assert not _snapshot_due(
        last_sent=_utc(10, 0),
        now=_utc(12, 0),
        market_open=False,
        interval_seconds=600,
    )


def test_snapshot_due_only_once_the_interval_has_fully_elapsed():
    last_sent = _utc(10, 0)

    assert not _snapshot_due(
        last_sent=last_sent,
        now=last_sent + timedelta(minutes=9, seconds=59),
        market_open=True,
        interval_seconds=600,
    )
    assert _snapshot_due(
        last_sent=last_sent,
        now=last_sent + timedelta(minutes=10),
        market_open=True,
        interval_seconds=600,
    )


def test_hilo_recompute_due_on_first_call_when_never_recomputed():
    assert _hilo_recompute_due(None, _utc(10, 0), session_changed=False)


def test_hilo_recompute_due_on_session_change():
    last = _utc(10, 0)
    assert _hilo_recompute_due(last, last + timedelta(minutes=1), session_changed=True)


def test_hilo_recompute_due_after_six_hours_fallback():
    last = _utc(0, 0)
    assert not _hilo_recompute_due(
        last, last + timedelta(hours=5, minutes=59), session_changed=False
    )
    assert _hilo_recompute_due(
        last, last + timedelta(hours=6), session_changed=False
    )


def test_hilo_recompute_not_due_recent_and_no_session_change():
    last = _utc(10, 0)
    assert not _hilo_recompute_due(
        last, last + timedelta(minutes=30), session_changed=False
    )


def test_has_new_svi_update_false_when_no_latest_timestamp():
    assert not _has_new_svi_update(
        latest_update_timestamp=None,
        last_sent_update_timestamp=_utc(10, 0),
    )


def test_has_new_svi_update_true_when_timestamp_changes():
    assert _has_new_svi_update(
        latest_update_timestamp=_utc(10, 5),
        last_sent_update_timestamp=_utc(10, 0),
    )


def test_has_new_svi_update_false_when_timestamp_same():
    ts = _utc(10, 5)
    assert not _has_new_svi_update(
        latest_update_timestamp=ts,
        last_sent_update_timestamp=ts,
    )


def test_market_data_broadcasts_blocked_on_saturday():
    assert not _market_data_broadcasts_allowed(datetime(2026, 5, 2, 12, 0, tzinfo=timezone.utc))


def test_market_data_broadcasts_allowed_after_sunday_reopen_dst():
    assert _market_data_broadcasts_allowed(datetime(2026, 5, 3, 22, 0, tzinfo=timezone.utc))


def test_current_gc_session_open_uses_dst_open_hour_mid_session():
    assert _current_gc_session_open(
        datetime(2026, 6, 3, 16, 0, tzinfo=timezone.utc)
    ) == datetime(2026, 6, 2, 22, 0, tzinfo=timezone.utc)


def test_current_gc_session_open_uses_standard_open_hour_mid_session():
    assert _current_gc_session_open(
        datetime(2026, 12, 2, 16, 0, tzinfo=timezone.utc)
    ) == datetime(2026, 12, 1, 23, 0, tzinfo=timezone.utc)


def test_current_gc_session_open_skips_daily_maintenance_gap():
    assert _current_gc_session_open(
        datetime(2026, 6, 3, 21, 30, tzinfo=timezone.utc)
    ) is None


def test_current_gc_session_open_skips_weekend():
    assert _current_gc_session_open(
        datetime(2026, 6, 6, 12, 0, tzinfo=timezone.utc)
    ) is None


def test_current_gc_session_open_sunday_evening_reopen():
    assert _current_gc_session_open(
        datetime(2026, 6, 7, 22, 5, tzinfo=timezone.utc)
    ) == datetime(2026, 6, 7, 22, 0, tzinfo=timezone.utc)


def test_completed_gc_daily_session_uses_dst_close_interval():
    assert _completed_gc_daily_session(
        datetime(2026, 6, 3, 21, 0, tzinfo=timezone.utc)
    ) == (
        datetime(2026, 6, 3, tzinfo=timezone.utc).date(),
        datetime(2026, 6, 2, 22, 0, tzinfo=timezone.utc),
        datetime(2026, 6, 3, 21, 0, tzinfo=timezone.utc),
    )


def test_completed_gc_daily_session_uses_standard_close_interval():
    assert _completed_gc_daily_session(
        datetime(2026, 12, 2, 22, 0, tzinfo=timezone.utc)
    ) == (
        datetime(2026, 12, 2, tzinfo=timezone.utc).date(),
        datetime(2026, 12, 1, 23, 0, tzinfo=timezone.utc),
        datetime(2026, 12, 2, 22, 0, tzinfo=timezone.utc),
    )


def test_completed_gc_daily_session_skips_sunday_preopen_reset():
    assert _completed_gc_daily_session(
        datetime(2026, 6, 7, 21, 0, tzinfo=timezone.utc)
    ) is None


def test_completed_gc_daily_session_none_when_market_open_at_probe_minute():
    # The reset crons are paired (21:00 dst / 22:00 std); only the in-DST-window
    # slot may emit a daily. The other slot lands on an OPEN minute and must
    # return None so the daily is generated exactly once per UTC date.
    # STD 21:00 UTC (16:00 ET) is mid-session — the close is 22:00 UTC STD.
    assert _completed_gc_daily_session(
        datetime(2026, 12, 2, 21, 0, tzinfo=timezone.utc)
    ) is None
    # DST 22:00 UTC (18:00 ET) is the post-break reopen — the close was 21:00 UTC DST.
    assert _completed_gc_daily_session(
        datetime(2026, 6, 3, 22, 0, tzinfo=timezone.utc)
    ) is None


def test_hourly_market_brief_cron_covers_every_open_hour_incl_dst_2300():
    # The cron fires every hour 00:00-23:00 UTC; generate_hourly_brief no-ops the
    # closed break hours at runtime via is_gc_market_open, so the range must span
    # all 24 slots. Hour 23 is load-bearing: 23:00 UTC is an OPEN trading hour
    # under US DST (19:00 ET) that a 0-22 range silently dropped for ~8 months/yr.
    from booksmart.core.market_hours import is_gc_market_open

    start, _, end = _HOURLY_MARKET_BRIEF_CRON_HOURS.partition("-")
    covered = set(range(int(start), int(end) + 1))
    assert covered == set(range(24))
    # 23:00 UTC under US DST is open, so the slot is genuinely needed (not churn).
    assert is_gc_market_open(datetime(2026, 6, 30, 23, 0, tzinfo=timezone.utc))
    assert 23 in covered


def _skip_snapshot():
    return SimpleNamespace(
        cycle_id="cycle-1",
        panel_id="panel-1",
        source_killzone="H14",
        generated_at=_utc(14, 0),
    )


async def test_record_specialist_live_pipeline_skip_defaults_to_pipeline_error(monkeypatch):
    """A GENUINE failure keeps PIPELINE_ERROR when no outcome is passed.

    The default is the conservative one on purpose: a caller that forgets is
    over-reported as an error, never under-reported as a benign skip. This test
    used to pass ``reason="NO_CURRENT_SPECIALIST_BIAS"`` and assert
    PIPELINE_ERROR, which pinned the defect rather than the behaviour — a
    deliberate skip is not a failure. It now uses a reason that really is one.
    """
    captured = {}

    async def fake_record_attempt(**kwargs):
        captured.update(kwargs)
        return 123

    monkeypatch.setattr("booksmart.signals.attempts.record_attempt", fake_record_attempt)
    slot_at = _utc(14, 10)

    attempt_id = await _record_specialist_live_pipeline_skip(
        instrument="GCM6",
        slot_at=slot_at,
        reason="SPECIALIST_LIVE_CONTEXT_BUILD_FAILED",
        snapshot=_skip_snapshot(),
        error_class="ValueError",
        error_message="boom",
    )

    assert attempt_id == 123
    assert captured["instrument"] == "GCM6"
    assert captured["outcome"] == "PIPELINE_ERROR"
    assert captured["signal_type"] == "NO_SIGNAL"
    assert captured["error_class"] == "ValueError"
    assert captured["error_message"] == "boom"
    assert captured["macro_brief_failed"] is True
    assert captured["created_at"] == slot_at
    assert captured["context"]["specialist_bias"]["cycle_id"] == "cycle-1"
    # The snapshot's killzone is no longer a column on the attempt — it rides
    # inside the context blob, which is the only place it survives now.
    assert captured["context"]["specialist_bias"]["source_killzone"] == "H14"


async def test_record_specialist_live_pipeline_skip_honours_explicit_skipped(monkeypatch):
    """A deliberate skip must record SKIPPED, not PIPELINE_ERROR.

    Pins the M5 defect: 881 consecutive NO_CURRENT_SPECIALIST_BIAS skips were
    written as PIPELINE_ERROR, so the error rate read 100% while nothing threw.
    """
    from booksmart.signals import attempts as signal_attempts

    captured = {}

    async def fake_record_attempt(**kwargs):
        captured.update(kwargs)
        return 7

    monkeypatch.setattr("booksmart.signals.attempts.record_attempt", fake_record_attempt)

    await _record_specialist_live_pipeline_skip(
        instrument="GCM6",
        slot_at=_utc(14, 10),
        reason="NO_CURRENT_SPECIALIST_BIAS",
        snapshot=_skip_snapshot(),
        outcome=signal_attempts.OUTCOME_SKIPPED,
    )

    assert captured["outcome"] == "SKIPPED"
    assert captured["outcome"] != signal_attempts.OUTCOME_PIPELINE_ERROR
    # A skip carries no exception text — absent beats redundant.
    assert captured["error_message"] is None
    assert captured["error_class"] == "NO_CURRENT_SPECIALIST_BIAS"


def test_skipped_is_a_distinct_registered_outcome():
    """SKIPPED must be its own value AND registered, not an alias.

    Pins the constant rather than trusting it: asserting the literal separately
    from the symbol catches a future edit that redefines OUTCOME_SKIPPED to
    PIPELINE_ERROR, which would silently restore the defect while every
    symbol-based assertion above still passed.
    """
    from booksmart.signals import attempts as signal_attempts

    assert signal_attempts.OUTCOME_SKIPPED == "SKIPPED"
    assert signal_attempts.OUTCOME_SKIPPED != signal_attempts.OUTCOME_PIPELINE_ERROR
    assert signal_attempts.OUTCOME_SKIPPED in signal_attempts.VALID_OUTCOMES
    assert signal_attempts.OUTCOME_PIPELINE_ERROR in signal_attempts.VALID_OUTCOMES


def test_volume_profile_recovery_coverage_marks_full_session():
    session_open = datetime(2026, 6, 7, 22, 0, tzinfo=timezone.utc)
    coverage = _volume_profile_recovery_coverage(
        session_open + timedelta(minutes=1),
        session_open + timedelta(minutes=10),
        session_open,
        10,
    )

    assert coverage == {
        "start": (session_open + timedelta(minutes=1)).isoformat(),
        "end": (session_open + timedelta(minutes=10)).isoformat(),
        "full_session": True,
        "bars": 10,
    }


def test_volume_profile_recovery_coverage_marks_truncated_decode():
    session_open = datetime(2026, 6, 7, 22, 0, tzinfo=timezone.utc)
    coverage = _volume_profile_recovery_coverage(
        session_open + timedelta(minutes=5),
        session_open + timedelta(minutes=10),
        session_open,
        5,
    )

    assert coverage["full_session"] is False


def test_weekly_market_brief_due_sunday_midday_cat():
    assert _weekly_market_brief_due(datetime(2026, 5, 3, 10, 0, tzinfo=timezone.utc))
    assert not _weekly_market_brief_due(datetime(2026, 5, 1, 18, 45, tzinfo=timezone.utc))
    assert not _weekly_market_brief_due(datetime(2026, 5, 3, 9, 59, tzinfo=timezone.utc))


def test_completed_trading_week_for_sunday_weekly_brief():
    week_start, week_end = _completed_trading_week_for_weekly_brief(
        datetime(2026, 5, 3, 10, 0, tzinfo=timezone.utc)
    )

    assert week_start.isoformat() == "2026-04-27"
    assert week_end.isoformat() == "2026-05-01"


def test_weekly_brief_catch_up_cooldown_until_adds_two_hours():
    now = datetime(2026, 5, 3, 10, 15, tzinfo=timezone.utc)

    assert _weekly_brief_catch_up_cooldown_until(now) == datetime(
        2026, 5, 3, 12, 15, tzinfo=timezone.utc
    )


def test_weekly_brief_catch_up_is_cooling_down_only_before_expiry():
    now = datetime(2026, 5, 3, 10, 15, tzinfo=timezone.utc)
    cooldown_until = datetime(2026, 5, 3, 12, 15, tzinfo=timezone.utc)

    assert _weekly_brief_catch_up_is_cooling_down(now, cooldown_until)
    assert not _weekly_brief_catch_up_is_cooling_down(cooldown_until, cooldown_until)
    assert not _weekly_brief_catch_up_is_cooling_down(now, None)


def test_missing_ai_role_providers_checks_all_runtime_roles():
    missing = _missing_ai_role_providers(
        {
            "macro": "alibaba",
            "brief": "alibaba",
            "micro": "deepseek",
            "veto": "deepseek",
            "specialist": "openrouter",
        },
        registered_providers=("deepseek",),
    )

    assert missing == [
        ("macro", "alibaba"),
        ("brief", "alibaba"),
        ("specialist", "openrouter"),
    ]


def test_missing_ai_role_providers_ignores_blank_inherited_roles():
    assert _missing_ai_role_providers(
        {"veto": "", "micro": "deepseek"},
        registered_providers=("deepseek",),
    ) == []



def test_normalize_manual_brief_reason_uses_default_for_blank_input():
    assert _normalize_manual_brief_trigger_reason(None) == "manual_file_trigger"
    assert _normalize_manual_brief_trigger_reason("   \n  ") == "manual_file_trigger"


def test_normalize_manual_brief_reason_compacts_whitespace_and_caps_length():
    reason = "  run   immediate\nbrief   test  "
    assert _normalize_manual_brief_trigger_reason(reason) == "run immediate brief test"

    very_long = "x" * 500
    normalized = _normalize_manual_brief_trigger_reason(very_long)
    assert len(normalized) == 160
    assert normalized == very_long[:160]


def test_consume_manual_brief_trigger_file_returns_reason_and_deletes_file(tmp_path):
    trigger_file = tmp_path / "brief_now.txt"
    trigger_file.write_text("  smoke   test   reason\n", encoding="utf-8")

    reason = _consume_manual_brief_trigger_file(str(trigger_file))

    assert reason == "smoke test reason"
    assert not trigger_file.exists()


def test_consume_manual_brief_trigger_file_returns_none_when_missing(tmp_path):
    trigger_file = tmp_path / "missing_brief_now.txt"

    assert _consume_manual_brief_trigger_file(str(trigger_file)) is None


class _StubHeatmapConfig:
    tick_size = 0.10


class _StubHeatmap:
    def __init__(self, key_levels):
        self.config = _StubHeatmapConfig()
        self._key_levels = key_levels

    async def get_key_levels(self, symbol):
        return self._key_levels


class _StubBot:
    def __init__(self):
        self.key_levels_top_n = 5
        self.liquidity_calls = []
        self.key_levels_calls = []

    async def broadcast_liquidity_snapshot(self, message):
        self.liquidity_calls.append(message)

    async def broadcast_key_levels_snapshot(self, message):
        self.key_levels_calls.append(message)


class _StubVolumeProfile:
    def __init__(self):
        self.calls = []

    def get_state(self, symbol):
        self.calls.append(symbol)
        return {
            "low_volume_nodes": [{"price": 4496.0, "volume": 10}],
            "naked_prior_pocs": [{"price": 4488.0, "age_days": 3}],
        }


def _seeded_order_book() -> OrderBook:
    book = OrderBook()
    book.update_bbo(
        BBOEvent(
            instrument="GCM6",
            timestamp=_utc(12, 0),
            bid=4495.0,
            bid_size=1,
            ask=4497.0,
            ask_size=1,
        )
    )
    book.replace_mbp_levels([(4495.0, 30)], [(4497.0, 40)], update_type=7)
    return book


def _key_level() -> dict:
    return {"price_zone": 4500.0, "avg_volume": 100, "above_price": True}


async def test_broadcast_liquidity_posts_sends_snapshot_when_present():
    order_book = _seeded_order_book()
    heatmap = _StubHeatmap([_key_level()])
    bot = _StubBot()

    await _broadcast_liquidity_posts(order_book, heatmap, bot, "GCM6")

    assert len(bot.liquidity_calls) == 1
    assert len(bot.key_levels_calls) == 1


async def test_broadcast_liquidity_posts_threads_volume_profile_footer():
    order_book = _seeded_order_book()
    heatmap = _StubHeatmap([_key_level()])
    bot = _StubBot()
    volume_profile = _StubVolumeProfile()

    await _broadcast_liquidity_posts(
        order_book,
        heatmap,
        bot,
        "GCM6",
        volume_profile=volume_profile,
    )

    payload = bot.key_levels_calls[0]
    # Not `hasattr(payload, "text") else str(payload)`: that shim is where the
    # banner defect hid, since it silently accepts a flattened payload.
    text = payload.text
    assert volume_profile.calls == ["GCM6"]
    assert "Thin zones: 4,496.0" in text
    assert "Untested POCs: 4,488.0 (3d)" in text


async def test_broadcast_liquidity_posts_skips_liquidity_on_empty_book():
    # Empty book (BBO set but no resting levels) -> build_cob_snapshot returns
    # None -> no liquidity post, but key-levels still fires.
    order_book = OrderBook()
    order_book.update_bbo(
        BBOEvent(
            instrument="GCM6",
            timestamp=_utc(12, 0),
            bid=4495.0,
            bid_size=1,
            ask=4497.0,
            ask_size=1,
        )
    )
    heatmap = _StubHeatmap([_key_level()])
    bot = _StubBot()

    await _broadcast_liquidity_posts(order_book, heatmap, bot, "GCM6")

    assert bot.liquidity_calls == []
    assert len(bot.key_levels_calls) == 1


async def test_broadcast_liquidity_posts_skips_key_levels_when_empty():
    order_book = _seeded_order_book()
    heatmap = _StubHeatmap([])
    bot = _StubBot()

    await _broadcast_liquidity_posts(order_book, heatmap, bot, "GCM6")

    assert len(bot.liquidity_calls) == 1
    assert bot.key_levels_calls == []


async def test_broadcast_liquidity_posts_prepends_staleness_banner():
    """The banner must ride along INSIDE the envelope, not flatten it.

    The previous version of this test asserted
    ``bot.liquidity_calls[0].startswith(...)``, which can only pass when the
    payload is a bare ``str`` — and it was, because the banner branch used an
    f-string on a ``TelegramMessage``. That pinned the defect: the operator
    received the dataclass repr, with ``parse_mode`` dropped, on exactly the
    branch that fires when the feed is stale. Assert the envelope survives.
    """
    order_book = _seeded_order_book()
    heatmap = _StubHeatmap([_key_level()])
    bot = _StubBot()
    banner = _staleness_banner(600.0)

    await _broadcast_liquidity_posts(
        order_book, heatmap, bot, "GCM6", staleness_banner=banner
    )

    for payload in (bot.liquidity_calls[0], bot.key_levels_calls[0]):
        assert isinstance(payload, TelegramMessage)
        assert payload.parse_mode == ParseMode.HTML
        assert payload.text.startswith(f"{banner}\n\n")
        # The repr leaking into the message is the whole failure mode.
        assert "TelegramMessage(" not in payload.text


def test_staleness_banner_none_when_age_unknown():
    assert _staleness_banner(None) is None


def test_staleness_banner_none_below_threshold():
    assert _staleness_banner(179.9) is None
    assert _staleness_banner(0.0) is None


def test_staleness_banner_just_over_threshold():
    banner = _staleness_banner(181.0)

    assert banner is not None
    assert "STALE DATA" in banner
    assert "3 min" in banner


def test_staleness_banner_large_age_minute_count():
    banner = _staleness_banner(3725.0)

    assert banner is not None
    assert "62 min" in banner


def test_staleness_banner_is_single_ascii_line():
    banner = _staleness_banner(600.0)

    assert banner is not None
    assert "\n" not in banner
    assert banner == banner.encode("ascii", errors="ignore").decode("ascii")



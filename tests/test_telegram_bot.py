from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from telegram.constants import ParseMode

from booksmart.core.types import SignalUpdated
from booksmart.telegram.bot import BookSmartBot
from booksmart.telegram.rendering import TelegramMessage


def _make_update(thread_id: int, text: str, chat_id: int = -1003872663727):
    message = SimpleNamespace(text=text, message_thread_id=thread_id)
    message.reply_text = AsyncMock()
    chat = SimpleNamespace(id=chat_id)
    update = SimpleNamespace(effective_message=message, effective_chat=chat)
    return update, message


def _as_text(payload: TelegramMessage | str) -> str:
    if isinstance(payload, TelegramMessage):
        assert payload.parse_mode == ParseMode.HTML
        return payload.text
    return payload


@pytest.mark.asyncio
async def test_handle_thread_input_updates_large_trade_filter():
    applied_values: list[int] = []

    def _apply_threshold(value: int) -> bool:
        applied_values.append(value)
        return True

    bot = BookSmartBot(
        token="token",
        group_id="-1003872663727",
        large_trades_thread_id=1039,
        liquidity_thread_id=1037,
        on_large_trade_threshold_update=_apply_threshold,
    )
    update, message = _make_update(1039, "25")

    await bot._handle_thread_input(update, None)

    assert applied_values == [25]
    message.reply_text.assert_awaited_once_with(
        "<b>LARGE TRADE FILTER</b>\n<b>Status</b>: Set to 25 contracts",
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )


@pytest.mark.asyncio
async def test_handle_thread_input_updates_key_level_bucket_width_and_calls_callback():
    applied_ticks: list[int] = []

    def _apply_ticks(ticks: int) -> bool:
        applied_ticks.append(ticks)
        return True

    bot = BookSmartBot(
        token="token",
        group_id="-1003872663727",
        key_levels_thread_id=2350,
        on_key_level_bucket_ticks_update=_apply_ticks,
    )
    update, message = _make_update(2350, "2.5")

    await bot._handle_thread_input(update, None)

    assert bot.key_level_bucket_ticks == 25
    assert applied_ticks == [25]
    message.reply_text.assert_awaited_once_with(
        "<b>KEY LEVEL BIN WIDTH</b>\n<b>Status</b>: Set to $2.50 (25 ticks)",
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )


@pytest.mark.asyncio
async def test_handle_thread_input_updates_key_level_top_n():
    bot = BookSmartBot(
        token="token",
        group_id="-1003872663727",
        key_levels_thread_id=2350,
    )
    update, message = _make_update(2350, "top 7")

    await bot._handle_thread_input(update, None)

    assert bot.key_levels_top_n == 7
    message.reply_text.assert_awaited_once_with(
        "<b>KEY LEVEL SNAPSHOT DEPTH</b>\n<b>Status</b>: Set to top 7 levels per side",
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )


@pytest.mark.asyncio
async def test_handle_thread_input_invalid_key_level_input_shows_guidance():
    bot = BookSmartBot(
        token="token",
        group_id="-1003872663727",
        key_levels_thread_id=2350,
    )
    update, message = _make_update(2350, "abc")

    await bot._handle_thread_input(update, None)

    assert bot.key_levels_top_n == 5
    assert bot.key_level_bucket_ticks == 25
    message.reply_text.assert_awaited_once_with(
        "<b>KEY LEVEL SETTINGS</b>\n"
        "<b>Status</b>: Unchanged\n"
        "<b>Accepted</b>: &#x27;top N&#x27; or positive width in dollars/ticks\n"
        "<b>Examples</b>: top 7, 2.5, $2.5, 25 ticks",
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )


@pytest.mark.asyncio
async def test_handle_thread_input_ignores_non_matching_thread():
    bot = BookSmartBot(
        token="token",
        group_id="-1003872663727",
        large_trades_thread_id=1039,
        key_levels_thread_id=2350,
    )
    update, message = _make_update(9999, "30")

    await bot._handle_thread_input(update, None)

    assert bot.key_level_bucket_ticks == 25
    message.reply_text.assert_not_called()


@pytest.mark.asyncio
async def test_send_to_topic_uses_message_thread_for_non_general_topics():
    bot = BookSmartBot(
        token="token",
        group_id="-1003872663727",
        monitoring_thread_id=1,
        svi_thread_id=1035,
    )
    bot._bot = AsyncMock()

    await bot.broadcast_svi("SVI ALERT")

    bot._bot.send_message.assert_awaited_once_with(
        chat_id="-1003872663727",
        text="SVI ALERT",
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
        message_thread_id=1035,
    )


@pytest.mark.asyncio
async def test_send_to_topic_omits_message_thread_for_general_topic():
    bot = BookSmartBot(
        token="token",
        group_id="-1003872663727",
        monitoring_thread_id=1,
    )
    bot._bot = AsyncMock()

    await bot.broadcast_monitoring("BookSmart alive")

    bot._bot.send_message.assert_awaited_once_with(
        chat_id="-1003872663727",
        text="BookSmart alive",
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )


@pytest.mark.asyncio
async def test_send_to_topic_splits_long_messages_to_same_thread():
    bot = BookSmartBot(token="token", group_id="-1003872663727", svi_thread_id=1035)
    bot._bot = AsyncMock()

    await bot.broadcast_svi("Alpha\n\n" + ("B" * 4000))

    assert bot._bot.send_message.await_count >= 2
    for call in bot._bot.send_message.await_args_list:
        assert call.kwargs["chat_id"] == "-1003872663727"
        assert call.kwargs["message_thread_id"] == 1035
        assert call.kwargs["parse_mode"] == ParseMode.HTML
        assert call.kwargs["disable_web_page_preview"] is True


@pytest.mark.asyncio
async def test_send_to_topic_respects_message_envelope_preview_option():
    bot = BookSmartBot(token="token", group_id="-1003872663727", news_thread_id=2353)
    bot._bot = AsyncMock()

    await bot.broadcast_news(TelegramMessage("<b>News</b>", disable_web_page_preview=False))

    bot._bot.send_message.assert_awaited_once_with(
        chat_id="-1003872663727",
        text="<b>News</b>",
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=False,
        message_thread_id=2353,
    )


@pytest.mark.asyncio
async def test_broadcast_signal_update_routes_to_signals_thread():
    """AI signal updates must route to signals_thread_id."""
    bot = BookSmartBot(
        token="token",
        group_id="-1003872663727",
        signals_thread_id=4,
    )
    bot._send_to_topic = AsyncMock()
    event = SignalUpdated(
        signal_id="050626NY1",
        update_type="TARGET_HIT",
        timestamp=datetime(2026, 4, 22, 8, 15, tzinfo=timezone.utc),
        target_index=1,
    )

    await bot.broadcast_signal_update(event)

    bot._send_to_topic.assert_awaited_once()
    thread_id, payload = bot._send_to_topic.await_args.args
    text = _as_text(payload)
    assert thread_id == 4
    assert "SIGNAL UPDATE - 050626NY1" in text
    assert "<b>Target</b>: T2" in text


@pytest.mark.asyncio
async def test_broadcast_signal_routes_to_signals_thread():
    """AI-generated signals must route to signals_thread_id."""
    bot = BookSmartBot(
        token="token",
        group_id="-1003872663727",
        signals_thread_id=4,
    )
    bot._send_to_topic = AsyncMock()

    await bot.broadcast_signal({"signal_type": "LONG", "instrument": "GC", "confidence": "HIGH"})

    bot._send_to_topic.assert_awaited_once()
    thread_id, payload = bot._send_to_topic.await_args.args
    text = _as_text(payload)
    assert thread_id == 4
    assert "SIGNAL" in text


@pytest.mark.asyncio
async def test_broadcast_key_levels_snapshot_routes_to_key_levels_thread():
    bot = BookSmartBot(
        token="token",
        group_id="-1003872663727",
        key_levels_thread_id=2350,
    )
    bot._send_to_topic = AsyncMock()

    await bot.broadcast_key_levels_snapshot("KEY LEVELS SNAPSHOT")

    bot._send_to_topic.assert_awaited_once_with(2350, "KEY LEVELS SNAPSHOT")


@pytest.mark.asyncio
async def test_broadcast_liquidity_marker_routes_to_liquidity_marker_thread():
    bot = BookSmartBot(token="token", group_id="-1003872663727", liquidity_marker_thread_id=11249)
    bot._send_to_topic = AsyncMock()

    await bot.broadcast_liquidity_marker("STACKING")

    bot._send_to_topic.assert_awaited_once_with(11249, "STACKING")


@pytest.mark.asyncio
async def test_broadcast_news_routes_to_news_thread():
    bot = BookSmartBot(token="token", group_id="-1003872663727", news_thread_id=2353)
    bot._send_to_topic = AsyncMock()

    await bot.broadcast_news("BREAKING NEWS")

    bot._send_to_topic.assert_awaited_once_with(2353, "BREAKING NEWS")


@pytest.mark.asyncio
async def test_broadcast_hedging_0dte_routes_to_configured_thread():
    bot = BookSmartBot(token="token", group_id="-1003872663727", hedging_0dte_thread_id=54650)
    bot._send_to_topic = AsyncMock()

    await bot.broadcast_hedging_0dte("HEDGING PRESSURE 0DTE")

    bot._send_to_topic.assert_awaited_once_with(54650, "HEDGING PRESSURE 0DTE")


@pytest.mark.asyncio
async def test_broadcast_hedging_0dte_noop_when_thread_id_unset():
    bot = BookSmartBot(token="token", group_id="-1003872663727")
    bot._send_to_topic = AsyncMock()

    await bot.broadcast_hedging_0dte("HEDGING PRESSURE 0DTE")

    assert bot.hedging_0dte_thread_id == 0
    bot._send_to_topic.assert_not_awaited()


@pytest.mark.asyncio
async def test_broadcast_brief_alert_routes_to_briefs_thread():
    bot = BookSmartBot(token="token", group_id="-1003872663727", briefs_thread_id=3)
    bot._send_to_topic = AsyncMock()

    await bot.broadcast_brief_alert("MARKET BRIEF ALERT")

    bot._send_to_topic.assert_awaited_once_with(3, "MARKET BRIEF ALERT", allow_in_observe=True)


@pytest.mark.asyncio
async def test_broadcast_brief_formats_markdown_for_briefs_thread():
    bot = BookSmartBot(token="token", group_id="-1003872663727", briefs_thread_id=3)
    bot._send_to_topic = AsyncMock()

    await bot.broadcast_brief("15/05/26: NY6\n\n## PRIMARY HYPOTHESIS\nCompression.")

    bot._send_to_topic.assert_awaited_once()
    thread_id, payload = bot._send_to_topic.await_args.args
    text = _as_text(payload)
    assert thread_id == 3
    assert "<b>GOLD MARKET BRIEF</b>" in text
    assert "<b>PRIMARY HYPOTHESIS</b>" in text
    assert "## PRIMARY HYPOTHESIS" not in text


# ── observe mode: briefs are the one category that survives ──────────────────
#
# ES and NQ run mode="observe", which suppressed EVERY outbound send at the
# single choke point, so both products generated briefs nobody ever saw. The
# exemption is granted per call site, not per thread id: News and Monitoring are
# shared topics, so a thread-id allow-set could match a category it was never
# meant to let through.


@pytest.mark.asyncio
async def test_observe_mode_delivers_briefs():
    bot = BookSmartBot(
        token="token",
        group_id="-1003872663727",
        briefs_thread_id=3,
        mode="observe",
    )
    bot._bot = AsyncMock()

    delivered = await bot.broadcast_brief("15/05/26: NY6\n\n## PRIMARY HYPOTHESIS\nCompression.")

    assert delivered is True
    bot._bot.send_message.assert_awaited_once()
    assert bot._bot.send_message.await_args.kwargs["message_thread_id"] == 3


@pytest.mark.asyncio
async def test_observe_mode_delivers_brief_alerts():
    bot = BookSmartBot(
        token="token",
        group_id="-1003872663727",
        briefs_thread_id=3,
        mode="observe",
    )
    bot._bot = AsyncMock()

    await bot.broadcast_brief_alert("MARKET BRIEF ALERT")

    bot._bot.send_message.assert_awaited_once()
    assert bot._bot.send_message.await_args.kwargs["text"] == "MARKET BRIEF ALERT"


@pytest.mark.asyncio
async def test_observe_mode_still_suppresses_signals():
    bot = BookSmartBot(
        token="token",
        group_id="-1003872663727",
        briefs_thread_id=3,
        signals_thread_id=7,
        mode="observe",
    )
    bot._bot = AsyncMock()

    await bot.broadcast_signal("LONG GC 3421.5")

    bot._bot.send_message.assert_not_awaited()


@pytest.mark.asyncio
async def test_observe_mode_exempts_the_call_site_not_the_briefs_thread():
    """broadcast_to_all_threads targets the briefs thread too, and must stay silent.

    The exemption belongs to the brief broadcasters. Anything else addressing
    thread 3 is not a brief and does not inherit it.
    """
    bot = BookSmartBot(
        token="token",
        group_id="-1003872663727",
        briefs_thread_id=3,
        signals_thread_id=7,
        mode="observe",
    )
    bot._bot = AsyncMock()

    await bot.broadcast_to_all_threads("STARTUP NOTICE")

    bot._bot.send_message.assert_not_awaited()


@pytest.mark.asyncio
async def test_broadcast_to_all_threads_sends_once_per_distinct_topic():
    """Categories may share a topic, and the notice must arrive once per topic.

    Mirrors the shipped es-draft map, where signals, liquidity, key_levels, svi,
    delta, hedging and absorption all resolve to thread 4. Undeduplicated, a
    single market-open notice arrives in the ES Signals topic seven times.

    Thread 1 is the General topic, which is addressed by omitting
    ``message_thread_id`` entirely, hence the ``.get(..., 1)`` below.
    """
    bot = BookSmartBot(
        token="token",
        group_id="-1004419477368",
        mode="live",
        signals_thread_id=4,
        liquidity_thread_id=4,
        key_levels_thread_id=4,
        svi_thread_id=4,
        delta_thread_id=4,
        hedging_thread_id=4,
        absorption_thread_id=4,
        liquidity_marker_thread_id=None,
        large_trades_thread_id=None,
        uoa_thread_id=None,
        monitoring_thread_id=1,
        briefs_thread_id=2,
        news_thread_id=6,
    )
    bot._bot = AsyncMock()

    await bot.broadcast_to_all_threads("MARKET OPEN")

    sent = [
        call.kwargs.get("message_thread_id", 1)
        for call in bot._bot.send_message.await_args_list
    ]
    assert sent == [4, 1, 2, 6], f"one send per distinct topic expected, got {sent}"


@pytest.mark.asyncio
async def test_live_mode_delivers_signals_unchanged():
    bot = BookSmartBot(
        token="token",
        group_id="-1003872663727",
        signals_thread_id=7,
        mode="live",
    )
    bot._bot = AsyncMock()

    await bot.broadcast_signal("LONG GC 3421.5")

    bot._bot.send_message.assert_awaited_once()
    assert bot._bot.send_message.await_args.kwargs["message_thread_id"] == 7


def _monitoring_bot(**kwargs):
    bot = BookSmartBot(
        token="token",
        group_id="-1003872663727",
        monitoring_thread_id=7,
        mode="live",
        **kwargs,
    )
    bot._bot = AsyncMock()
    return bot


@pytest.mark.asyncio
async def test_broadcast_monitoring_critical_routes_to_the_critical_topic():
    """Operator 2026-08-31: CRITICALs get their own topic, so they are not
    buried under heartbeats and warnings in the monitoring one. 24088 is the
    live topic id."""
    bot = _monitoring_bot(monitoring_critical_thread_id=24088)

    await bot.broadcast_monitoring("Options feed down", severity="CRITICAL")

    bot._bot.send_message.assert_awaited_once()
    kwargs = bot._bot.send_message.await_args.kwargs
    assert kwargs["chat_id"] == "-1003872663727"
    assert kwargs["message_thread_id"] == 24088


@pytest.mark.asyncio
async def test_broadcast_monitoring_warning_stays_in_the_monitoring_thread():
    bot = _monitoring_bot(monitoring_critical_thread_id=24088)

    await bot.broadcast_monitoring("Event-loop lag sustained: 2500ms", severity="WARNING")

    bot._bot.send_message.assert_awaited_once()
    kwargs = bot._bot.send_message.await_args.kwargs
    assert kwargs["chat_id"] == "-1003872663727"
    assert kwargs["message_thread_id"] == 7


@pytest.mark.asyncio
async def test_broadcast_monitoring_critical_falls_back_without_a_topic():
    """No profile whitelists monitoring_critical until the code is deployed, so
    a CRITICAL must land in the monitoring thread then, never be suppressed."""
    bot = _monitoring_bot()

    await bot.broadcast_monitoring("Feed disconnected", severity="CRITICAL")

    bot._bot.send_message.assert_awaited_once()
    kwargs = bot._bot.send_message.await_args.kwargs
    assert kwargs["chat_id"] == "-1003872663727"
    assert kwargs["message_thread_id"] == 7

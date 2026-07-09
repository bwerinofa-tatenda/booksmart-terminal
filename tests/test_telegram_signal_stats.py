"""Tests for the /signal_stats Telegram command and supporting formatter.

Covers three surfaces:

1. ``BookSmartBot._parse_signal_stats_window`` — argument parsing (window
   shortcuts and rejection of bad input).
2. ``format_signal_stats`` — formatter rendering for empty / populated
   summaries (outcomes, failed-gate histogram, veto reasons).
3. ``BookSmartBot._handle_signal_stats_command`` — end-to-end handler against
   a real on-disk SQLite, asserting it reads from the attempt repo and replies
   with the formatted message in the originating thread.
"""

from __future__ import annotations

from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from telegram.constants import ParseMode

from booksmart.signals import attempts
from booksmart.telegram.bot import BookSmartBot
from booksmart.telegram.formatters import (
    format_signal_stats,
    format_signal_stats_invalid_window,
)


# ---------------------------------------------------------------------------
# Fixtures


def _make_command_update(
    thread_id: int | None,
    chat_id: int = -1003872663727,
):
    """Build a minimal SimpleNamespace ``Update`` for a /signal_stats command."""
    message = SimpleNamespace(text="/signal_stats", message_thread_id=thread_id)
    message.reply_text = AsyncMock()
    chat = SimpleNamespace(id=chat_id)
    update = SimpleNamespace(effective_message=message, effective_chat=chat)
    return update, message


def _make_context(args: list[str] | None):
    return SimpleNamespace(args=args or [])


# ---------------------------------------------------------------------------
# Window parsing


class TestParseSignalStatsWindow:
    def test_empty_args_defaults_to_24h(self):
        result = BookSmartBot._parse_signal_stats_window(None)
        assert result is not None
        delta, label, killzone = result
        assert delta == timedelta(hours=24)
        assert "24" in label
        assert killzone is None

    def test_empty_list_defaults_to_24h(self):
        result = BookSmartBot._parse_signal_stats_window([])
        assert result is not None
        delta, _, killzone = result
        assert delta == timedelta(hours=24)
        assert killzone is None

    def test_hours_token(self):
        result = BookSmartBot._parse_signal_stats_window(["6h"])
        assert result is not None
        delta, label, killzone = result
        assert delta == timedelta(hours=6)
        assert "6h" in label
        assert killzone is None

    def test_minutes_token(self):
        result = BookSmartBot._parse_signal_stats_window(["30m"])
        assert result is not None
        delta, label, killzone = result
        assert delta == timedelta(minutes=30)
        assert "30m" in label
        assert killzone is None

    def test_days_token(self):
        result = BookSmartBot._parse_signal_stats_window(["2d"])
        assert result is not None
        delta, label, killzone = result
        assert delta == timedelta(days=2)
        assert "2d" in label
        assert killzone is None

    def test_unit_is_case_insensitive(self):
        result = BookSmartBot._parse_signal_stats_window(["6H"])
        assert result is not None
        delta, _, killzone = result
        assert delta == timedelta(hours=6)
        assert killzone is None

    def test_rejects_missing_unit(self):
        assert BookSmartBot._parse_signal_stats_window(["6"]) is None

    def test_rejects_garbage_token(self):
        assert BookSmartBot._parse_signal_stats_window(["forever"]) is None

    def test_rejects_zero(self):
        assert BookSmartBot._parse_signal_stats_window(["0h"]) is None

    def test_rejects_negative_pattern(self):
        # Leading minus does not match the [0-9.] prefix.
        assert BookSmartBot._parse_signal_stats_window(["-1h"]) is None

    def test_rejects_window_above_cap(self):
        # cap is 30d (720h); 9999d should be rejected.
        assert BookSmartBot._parse_signal_stats_window(["9999d"]) is None

    def test_rejects_multiple_tokens(self):
        assert BookSmartBot._parse_signal_stats_window(["6h", "extra"]) is None

    def test_parses_window_and_killzone(self):
        result = BookSmartBot._parse_signal_stats_window(["6h", "LON1"])
        assert result is not None
        delta, label, killzone = result
        assert delta == timedelta(hours=6)
        assert "6h" in label
        assert killzone == "LON1"

    def test_killzone_only_defaults_window(self):
        result = BookSmartBot._parse_signal_stats_window(["LON1"])
        assert result is not None
        delta, label, killzone = result
        assert delta == timedelta(hours=24)
        assert killzone == "LON1"

    def test_killzone_case_insensitive(self):
        result = BookSmartBot._parse_signal_stats_window(["lon1"])
        assert result is not None
        _, _, killzone = result
        assert killzone == "LON1"

    def test_rejects_unknown_killzone(self):
        assert BookSmartBot._parse_signal_stats_window(["6h", "FAKE"]) is None

    def test_rejects_three_tokens(self):
        assert BookSmartBot._parse_signal_stats_window(["6h", "LON1", "extra"]) is None

    def test_killzone_and_window_order_independent(self):
        result = BookSmartBot._parse_signal_stats_window(["NY2", "2d"])
        assert result is not None
        delta, _, killzone = result
        assert delta == timedelta(days=2)
        assert killzone == "NY2"


# ---------------------------------------------------------------------------
# Formatter


class TestFormatSignalStats:
    def test_empty_window_renders_status_line(self):
        summary = {
            "total": 0,
            "since": "2026-05-16T12:00:00+00:00",
            "until": "2026-05-16T18:00:00+00:00",
            "killzone": None,
            "outcomes": {
                "EMITTED": 0, "NO_SIGNAL": 0, "VETOED": 0, "PIPELINE_ERROR": 0,
            },
            "failed_gates": {},
            "veto_reasons": {},
            "window": "last 6h",
        }
        msg = format_signal_stats(summary)
        assert msg.parse_mode == ParseMode.HTML
        assert "SIGNAL STATS" in msg.text
        assert "last 6h" in msg.text
        assert "No attempts recorded" in msg.text

    def test_populated_summary_renders_outcomes_and_gates(self):
        summary = {
            "total": 10,
            "since": "2026-05-16T00:00:00+00:00",
            "until": "2026-05-17T00:00:00+00:00",
            "killzone": None,
            "outcomes": {
                "EMITTED": 2,
                "NO_SIGNAL": 6,
                "VETOED": 1,
                "PIPELINE_ERROR": 1,
            },
            "suppressed_duplicates": 1,
            "failed_gates": {"GATE_4b": 4, "GATE_1": 1, "GATE_6": 1},
            "veto_reasons": {"insufficient_frameworks": 1},
            "window": "last 24h",
        }
        msg = format_signal_stats(summary)
        text = msg.text
        assert "Total attempts" in text and "10" in text
        assert "EMITTED" in text
        assert "NO_SIGNAL" in text
        assert "VETOED" in text
        assert "PIPELINE_ERROR" in text
        assert "SUPPRESSED_DUP" in text
        assert "Failed gates" in text
        assert "GATE_4b" in text
        assert "Veto reasons" in text
        assert "insufficient_frameworks" in text

    def test_killzone_filter_surfaced(self):
        summary = {
            "total": 1,
            "since": "2026-05-16T00:00:00+00:00",
            "until": "2026-05-17T00:00:00+00:00",
            "killzone": "LON1",
            "outcomes": {"EMITTED": 1, "NO_SIGNAL": 0, "VETOED": 0, "PIPELINE_ERROR": 0},
            "failed_gates": {},
            "veto_reasons": {},
        }
        msg = format_signal_stats(summary)
        assert "Killzone" in msg.text and "LON1" in msg.text

    def test_invalid_window_message_present(self):
        msg = format_signal_stats_invalid_window()
        assert msg.parse_mode == ParseMode.HTML
        assert "SIGNAL STATS" in msg.text
        assert "/signal_stats" in msg.text

    def test_lifecycle_outcomes_block_rendered(self):
        summary = {
            "total": 5,
            "since": "2026-05-16T00:00:00+00:00",
            "until": "2026-05-17T00:00:00+00:00",
            "killzone": None,
            "outcomes": {"EMITTED": 5, "NO_SIGNAL": 0, "VETOED": 0, "PIPELINE_ERROR": 0},
            "failed_gates": {},
            "veto_reasons": {},
            "window": "last 24h",
            "lifecycle": {
                "total": 6,
                "update_type_counts": {
                    "CONFIRMATION": 2,
                    "TARGET_HIT": 3,
                    "STOP_HIT": 1,
                },
                "mean_time_to_first_target_by_tier": {"HIGH": 180.0},
            },
        }
        msg = format_signal_stats(summary)
        assert "Outcomes (lifecycle)" in msg.text
        assert "TARGET_HIT" in msg.text
        assert "Mean time to first target" in msg.text
        assert "HIGH" in msg.text

    def test_lifecycle_block_omitted_when_absent(self):
        summary = {
            "total": 5,
            "since": "2026-05-16T00:00:00+00:00",
            "until": "2026-05-17T00:00:00+00:00",
            "killzone": None,
            "outcomes": {"EMITTED": 5, "NO_SIGNAL": 0, "VETOED": 0, "PIPELINE_ERROR": 0},
            "failed_gates": {},
            "veto_reasons": {},
            "window": "last 24h",
        }
        msg = format_signal_stats(summary)
        assert "Outcomes (lifecycle)" not in msg.text

    def test_lifecycle_block_rendered_when_no_attempts(self):
        summary = {
            "total": 0,
            "since": "2026-05-16T00:00:00+00:00",
            "until": "2026-05-17T00:00:00+00:00",
            "killzone": None,
            "outcomes": {"EMITTED": 0, "NO_SIGNAL": 0, "VETOED": 0, "PIPELINE_ERROR": 0},
            "failed_gates": {},
            "veto_reasons": {},
            "window": "last 30m",
            "lifecycle": {
                "total": 1,
                "update_type_counts": {"TARGET_HIT": 1},
                "mean_time_to_first_target_by_tier": {},
            },
        }
        msg = format_signal_stats(summary)
        assert "No attempts recorded" in msg.text
        assert "Outcomes (lifecycle)" in msg.text
        assert "TARGET_HIT" in msg.text


# ---------------------------------------------------------------------------
# Handler integration


@pytest.mark.asyncio
async def test_handle_signal_stats_command_replies_with_summary(bd_session):
    # Seed: 1 EMITTED + 2 NO_SIGNAL (one with GATE_4b).
    await attempts.record_attempt(
        instrument="GCM6",
        outcome=attempts.OUTCOME_EMITTED,
        signal_type="LONG",
        confidence="MEDIUM",
    )
    await attempts.record_attempt(
        instrument="GCM6",
        outcome=attempts.OUTCOME_NO_SIGNAL,
        failed_gate="GATE_4b",
    )
    await attempts.record_attempt(
        instrument="GCM6",
        outcome=attempts.OUTCOME_NO_SIGNAL,
        failed_gate="GATE_1",
    )

    bot = BookSmartBot(
        token="token",
        group_id="-1003872663727",
        signals_thread_id=4,
    )
    update, message = _make_command_update(thread_id=4)
    context = _make_context([])  # default = 24h window

    await bot._handle_signal_stats_command(update, context)

    message.reply_text.assert_awaited()
    sent_text, kwargs = (
        message.reply_text.call_args.args[0],
        message.reply_text.call_args.kwargs,
    )
    assert kwargs["parse_mode"] == ParseMode.HTML
    assert "SIGNAL STATS" in sent_text
    assert "Total attempts" in sent_text
    assert "EMITTED" in sent_text and "NO_SIGNAL" in sent_text
    assert "GATE_4b" in sent_text
    # Default window label is rendered.
    assert "last 24h" in sent_text


@pytest.mark.asyncio
async def test_handle_signal_stats_command_handles_custom_window(bd_session):
    await attempts.record_attempt(
        instrument="GCM6", outcome=attempts.OUTCOME_NO_SIGNAL, failed_gate="GATE_4b"
    )
    bot = BookSmartBot(
        token="token", group_id="-1003872663727", signals_thread_id=4
    )
    update, message = _make_command_update(thread_id=4)
    context = _make_context(["6h"])

    await bot._handle_signal_stats_command(update, context)

    message.reply_text.assert_awaited()
    sent_text = message.reply_text.call_args.args[0]
    assert "last 6h" in sent_text


@pytest.mark.asyncio
async def test_handle_signal_stats_command_replies_with_guidance_on_bad_input(
    bd_session,
):
    bot = BookSmartBot(
        token="token", group_id="-1003872663727", signals_thread_id=4
    )
    update, message = _make_command_update(thread_id=4)
    context = _make_context(["forever"])

    await bot._handle_signal_stats_command(update, context)

    message.reply_text.assert_awaited()
    sent_text = message.reply_text.call_args.args[0]
    assert "/signal_stats" in sent_text
    assert "Invalid window" in sent_text


@pytest.mark.asyncio
async def test_handle_signal_stats_command_ignores_other_groups(bd_session):
    bot = BookSmartBot(
        token="token", group_id="-1003872663727", signals_thread_id=4
    )
    # Update arrives from a chat that does not match the configured group.
    update, message = _make_command_update(thread_id=4, chat_id=-9999999)
    context = _make_context([])

    await bot._handle_signal_stats_command(update, context)

    message.reply_text.assert_not_awaited()


@pytest.mark.asyncio
async def test_handle_signal_stats_command_falls_back_to_signals_thread(
    bd_session,
):
    """When the command arrives without a thread id, reply uses signals thread."""
    bot = BookSmartBot(
        token="token", group_id="-1003872663727", signals_thread_id=4
    )
    update, message = _make_command_update(thread_id=None)
    context = _make_context([])

    await bot._handle_signal_stats_command(update, context)

    # Reply was sent (via message.reply_text, which is preferred over topic
    # send when an effective message is present).
    message.reply_text.assert_awaited()


@pytest.mark.asyncio
async def test_handle_signal_stats_command_registered_on_start_skipped_when_no_token():
    """``start()`` is a no-op when token is empty — no Application is built."""
    bot = BookSmartBot(token="", group_id="-1003872663727")
    await bot.start()
    assert bot._application is None

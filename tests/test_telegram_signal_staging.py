"""Tests for ``BookSmartBot.broadcast_signal_staging``.

Mirrors the ``broadcast_hedging_0dte`` disabled-when-0 contract: id 0 sends
nothing; id set routes ``format_signal(signal)`` to ``_send_to_topic`` on the
staging thread.
"""

from __future__ import annotations

from unittest.mock import AsyncMock

from booksmart.telegram.bot import BookSmartBot
from booksmart.telegram.formatters import format_signal


def _signal() -> dict:
    return {
        "signal_type": "LONG",
        "instrument": "GC",
        "confidence": "HIGH",
        "killzone": "NY",
        "entry_price": 3372.5,
        "stop_loss": 3370.0,
        "targets": [],
    }


async def test_disabled_when_thread_id_zero():
    bot = BookSmartBot(token="t", group_id="-1003872663727", signals_staging_thread_id=0)
    bot._send_to_topic = AsyncMock(return_value=True)

    await bot.broadcast_signal_staging(_signal())

    bot._send_to_topic.assert_not_awaited()


async def test_sends_to_staging_thread_when_set():
    bot = BookSmartBot(token="t", group_id="-1003872663727", signals_staging_thread_id=78468)
    bot._send_to_topic = AsyncMock(return_value=True)

    signal = _signal()
    await bot.broadcast_signal_staging(signal)

    bot._send_to_topic.assert_awaited_once()
    args, _ = bot._send_to_topic.call_args
    assert args[0] == 78468
    # Second positional arg is the formatted message (TelegramMessage).
    expected = format_signal(signal)
    assert args[1].text == expected.text


async def test_passes_through_string_payload():
    bot = BookSmartBot(token="t", group_id="-1003872663727", signals_staging_thread_id=78468)
    bot._send_to_topic = AsyncMock(return_value=True)

    await bot.broadcast_signal_staging("raw staging text")

    bot._send_to_topic.assert_awaited_once()
    args, _ = bot._send_to_topic.call_args
    assert args[0] == 78468
    assert args[1] == "raw staging text"


def test_default_staging_thread_id_is_zero():
    bot = BookSmartBot(token="t", group_id="-1003872663727")
    assert bot.signals_staging_thread_id == 0

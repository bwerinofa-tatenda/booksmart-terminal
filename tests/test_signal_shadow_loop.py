"""Unit tests for the shadow "staging" loop iteration (``_shadow_loop_once``).

Covers the per-iteration orchestration — NO_SIGNAL, dedup suppression,
emit+persist+broadcast, the no-LOW-gate behaviour, and the OFF-hours killzone
display label — without standing up all of ``main()``. The pure dedup/return
helpers are covered separately in ``test_signal_shadow_dedup.py``.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock

from booksmart.main import _shadow_loop_once, _shadow_session_label

NOW = datetime(2026, 6, 18, 12, 0, tzinfo=timezone.utc)


def _orch(signal):
    orch = MagicMock()
    orch.generate_signal = AsyncMock(return_value=signal)
    return orch


def _call(orch, *, emissions=None, session="NEW_YORK"):
    bot = MagicMock()
    bot.broadcast_signal_staging = AsyncMock()
    save = AsyncMock()
    mark = AsyncMock()
    status = asyncio.run(
        _shadow_loop_once(
            orchestrator=orch,
            bot=bot,
            instrument="GC",
            session=session,
            now=NOW,
            emissions=emissions if emissions is not None else [],
            window_minutes=30,
            save_staging_signal=save,
            mark_suppressed=mark,
        )
    )
    return status, bot, save, mark


def test_no_signal_does_nothing():
    status, bot, save, mark = _call(_orch(None))
    assert status == "no_signal"
    save.assert_not_called()
    bot.broadcast_signal_staging.assert_not_called()
    mark.assert_not_called()


def test_emitted_long_persists_and_broadcasts():
    signal = {
        "id": "180626NY1",
        "signal_type": "LONG",
        "confidence": "MEDIUM",
        "killzone": "NY2",
    }
    emissions: list = []
    status, bot, save, mark = _call(_orch(signal), emissions=emissions)
    assert status == "emitted"
    save.assert_called_once_with(signal)
    bot.broadcast_signal_staging.assert_awaited_once_with(signal)
    mark.assert_not_called()
    assert emissions == [(NOW, "LONG", "MEDIUM")]
    assert signal["killzone"] == "NY2"  # preserved, not overwritten


def test_off_hours_signal_gets_off_label():
    # The orchestrator leaves killzone None out of hours; the loop fills "OFF".
    signal = {"id": "180626OFF1", "signal_type": "LONG", "killzone": None}
    status, bot, save, mark = _call(_orch(signal), session="OFF_HOURS")
    assert status == "emitted"
    assert signal["killzone"] == "OFF"
    bot.broadcast_signal_staging.assert_awaited_once()


def test_low_tier_is_still_posted():
    # No LOW gate in staging — a LOW signal must still persist + broadcast.
    signal = {
        "id": "180626NY2",
        "signal_type": "LONG",
        "confidence": "LOW",
        "killzone": "NY2",
    }
    status, bot, save, mark = _call(_orch(signal))
    assert status == "emitted"
    save.assert_called_once()
    bot.broadcast_signal_staging.assert_awaited_once()


def test_suppressed_when_same_dir_inside_cooldown():
    signal = {
        "id": "180626NY3",
        "signal_type": "LONG",
        "confidence": "MEDIUM",
        "killzone": "NY2",
    }
    emissions = [(NOW, "LONG", "MEDIUM")]
    status, bot, save, mark = _call(_orch(signal), emissions=emissions)
    assert status == "suppressed"
    mark.assert_called_once_with("180626NY3")
    save.assert_not_called()
    bot.broadcast_signal_staging.assert_not_called()
    assert emissions == [(NOW, "LONG", "MEDIUM")]  # suppression does not extend the window


def test_tier_escalation_is_not_suppressed():
    signal = {
        "id": "180626NY4",
        "signal_type": "LONG",
        "confidence": "HIGH",
        "killzone": "NY2",
    }
    emissions = [(NOW, "LONG", "MEDIUM")]
    status, bot, save, mark = _call(_orch(signal), emissions=emissions)
    assert status == "emitted"
    save.assert_called_once()
    bot.broadcast_signal_staging.assert_awaited_once()
    assert emissions[-1] == (NOW, "LONG", "HIGH")


def test_session_label_helper():
    assert _shadow_session_label("OFF_HOURS") == "OFF"
    assert _shadow_session_label(None) == "OFF"
    assert _shadow_session_label("NEW_YORK") == "NEW_YORK"
    assert _shadow_session_label("LONDON") == "LONDON"

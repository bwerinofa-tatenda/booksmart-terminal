"""_persist_and_deliver_live_signal: what is saved, and what is sent."""

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from booksmart.core.booksmart_data_models import StagingMechDirectiveModel
from booksmart.main import _persist_and_deliver_live_signal
from booksmart.signals.repository import get_signal_by_code

pytestmark = pytest.mark.medium

_INSTRUMENT = "GCZ6:COMEX"
_FLIP = datetime(2026, 9, 8, 9, 0, 0, tzinfo=timezone.utc)


class _Recorder:
    """Stands in for the Telegram bot. Records, sends nothing."""

    def __init__(self):
        self.sent = []

    async def broadcast_signal(self, signal):
        self.sent.append(signal)


def _snapshot():
    return SimpleNamespace(
        cycle_id="cyc-1",
        panel_id="pan-1",
        source_killzone="NY",
        generated_at=_FLIP,
    )


def _config(*, suppress=True, broadcast_low=True):
    return SimpleNamespace(
        broadcast_low_signals=broadcast_low,
        suppress_first_loop_delivery=suppress,
    )


def _signal(
    code,
    *,
    offset_seconds,
    provider="mech",
    confidence="HIGH",
    confidence_explicit=False,
):
    return {
        "id": code,
        "instrument": _INSTRUMENT,
        "signal_type": "LONG",
        "confidence": confidence,
        "confidence_explicit": confidence_explicit,
        "ai_provider": provider,
        "entry_price": 3500.0,
        "timestamp": (_FLIP + timedelta(seconds=offset_seconds)).isoformat(),
    }


async def _seed_flip(bd_session):
    """One SHORT then one LONG, so the LONG row is the start of its run."""
    async with bd_session.get_bd_session() as db:
        for minutes, bias in ((-30, "SHORT"), (0, "LONG")):
            db.add(
                StagingMechDirectiveModel(
                    created_at=_FLIP + timedelta(minutes=minutes),
                    generated_at=_FLIP + timedelta(minutes=minutes),
                    instrument=_INSTRUMENT,
                    brief_mode="mech",
                    bias=bias,
                )
            )
        await db.flush()


async def _persisted(code):
    row = await get_signal_by_code(code, _INSTRUMENT)
    assert row is not None, f"signal {code} was not persisted"
    return row["payload"]


async def _deliver(signal, config):
    recorder = _Recorder()
    outcome = await _persist_and_deliver_live_signal(
        signal,
        bot=recorder,
        ai_config=config,
        snapshot=_snapshot(),
        slot_at=_FLIP,
    )
    return outcome, recorder


async def test_a_first_loop_signal_is_saved_and_not_sent(bd_session):
    await _seed_flip(bd_session)
    outcome, recorder = await _deliver(_signal("T3-1", offset_seconds=300), _config())
    assert outcome == "withheld_first_loop"
    assert recorder.sent == []
    payload = await _persisted("T3-1")
    assert payload["reemission_class"] == "first"
    assert payload["reemission_suppressed"] is True


async def test_a_later_loop_signal_is_saved_and_sent(bd_session):
    await _seed_flip(bd_session)
    outcome, recorder = await _deliver(_signal("T3-2", offset_seconds=1800), _config())
    assert outcome == "delivered"
    assert len(recorder.sent) == 1
    payload = await _persisted("T3-2")
    assert payload["reemission_class"] == "repeat"
    assert payload["reemission_suppressed"] is False


async def test_the_flag_off_delivers_a_first_loop_signal_but_still_marks_it(bd_session):
    await _seed_flip(bd_session)
    outcome, recorder = await _deliver(
        _signal("T3-3", offset_seconds=300), _config(suppress=False)
    )
    assert outcome == "delivered"
    assert len(recorder.sent) == 1
    payload = await _persisted("T3-3")
    assert payload["reemission_class"] == "first"
    assert payload["reemission_suppressed"] is False


async def test_a_non_mech_signal_is_never_marked(bd_session):
    await _seed_flip(bd_session)
    outcome, recorder = await _deliver(
        _signal("T3-4", offset_seconds=300, provider="deepseek"), _config()
    )
    assert outcome == "delivered"
    assert len(recorder.sent) == 1
    payload = await _persisted("T3-4")
    assert not [k for k in payload if k.startswith("reemission_")]


async def test_a_failed_directive_read_fails_open(bd_session, monkeypatch):
    await _seed_flip(bd_session)

    async def _boom(instrument, at):
        raise RuntimeError("directive read failed")

    monkeypatch.setattr(
        "booksmart.signals.repository.directive_run_start", _boom
    )
    outcome, recorder = await _deliver(_signal("T3-5", offset_seconds=300), _config())
    assert outcome == "delivered"
    assert len(recorder.sent) == 1
    payload = await _persisted("T3-5")
    assert payload["reemission_class"] == "unknown"
    assert payload["reemission_suppressed"] is False


async def test_a_low_tier_later_loop_signal_is_withheld_by_the_low_gate(bd_session):
    await _seed_flip(bd_session)
    outcome, recorder = await _deliver(
        _signal(
            "T3-6",
            offset_seconds=1800,
            confidence="LOW",
            confidence_explicit=True,
        ),
        _config(broadcast_low=False),
    )
    assert outcome == "withheld_low"
    assert recorder.sent == []
    payload = await _persisted("T3-6")
    assert payload["reemission_class"] == "repeat"

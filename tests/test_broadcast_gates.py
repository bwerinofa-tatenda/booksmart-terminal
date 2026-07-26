from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from booksmart.main import (
    _low_tier_broadcast_suppressed,
    _panel_block_with_age,
    _signal_update_broadcast_suppressed,
)


def test_low_reversal_signal_not_suppressed():
    sig = {"confidence": "LOW", "confidence_explicit": True,
           "reversal_against_position": True}
    assert _low_tier_broadcast_suppressed(sig, broadcast_low=False) is False


def test_low_non_reversal_signal_suppressed():
    sig = {"confidence": "LOW", "confidence_explicit": True}
    assert _low_tier_broadcast_suppressed(sig, broadcast_low=False) is True


def test_low_signal_passes_when_flag_on():
    sig = {"confidence": "LOW", "confidence_explicit": True}
    assert _low_tier_broadcast_suppressed(sig, broadcast_low=True) is False


def test_reversed_update_not_suppressed():
    ev = SimpleNamespace(update_type="REVERSED", confidence="LOW")
    assert _signal_update_broadcast_suppressed(ev, broadcast_low=False) is False


def test_low_target_hit_update_suppressed():
    ev = SimpleNamespace(update_type="TARGET_HIT", confidence="LOW")
    assert _signal_update_broadcast_suppressed(ev, broadcast_low=False) is True


def test_panel_block_with_age_appends_age_line():
    now = datetime.now(timezone.utc)
    snapshot = SimpleNamespace(
        panel_block='<specialist_panel id="x">…</specialist_panel>',
        generated_at=now - timedelta(minutes=25),
    )
    block = _panel_block_with_age(snapshot, now)
    assert block.endswith('<panel_age minutes="25"/>')
    assert block.startswith('<specialist_panel id="x">')

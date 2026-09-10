"""The three re-emission keys on both full wire paths, and on neither summary.

The dashboard keeps showing a withheld signal (ruling 4), so the marker has to
reach the surfaces that carry the whole payload. The summary path is a fixed
shape the frontend already parses and is deliberately left alone; the last test
here is the control that keeps it that way.
"""

from datetime import datetime

from booksmart.core.types import SignalGenerated
from booksmart.websocket.serializers import (
    normalize_signal_full,
    normalize_signal_summary,
    serialize,
)

REEMISSION_KEYS = (
    "reemission_class",
    "reemission_seconds_since_flip",
    "reemission_suppressed",
)

_AT = datetime(2026, 9, 8, 14, 30, 0)


def _payload(*, marked: bool) -> dict:
    payload = {
        "id": "080926NY1",
        "instrument": "GCZ6",
        "signal_type": "LONG",
        "confidence": "HIGH",
        "timestamp": _AT.isoformat(),
        "entry_price": 4638.0,
        "targets": [{"label": "TP1", "price": 4646.0, "hit": False}],
        "stop_loss": 4634.0,
        "bias_reasoning": "absorption at the low",
    }
    if marked:
        payload["reemission_class"] = "first"
        payload["reemission_seconds_since_flip"] = 301.5
        payload["reemission_suppressed"] = True
    return payload


def _live_frame(payload: dict) -> dict:
    return serialize(
        SignalGenerated(
            signal_id=payload["id"],
            instrument=payload["instrument"],
            signal_type=payload["signal_type"],
            timestamp=_AT,
            full_signal=payload,
        )
    )


def _history_frame(payload: dict) -> dict:
    return normalize_signal_full(
        {"id": payload["id"], "payload": payload, "generated_at": _AT}
    )


def test_both_full_paths_forward_every_reemission_value_verbatim():
    payload = _payload(marked=True)
    expected = {k: payload[k] for k in REEMISSION_KEYS}
    live = _live_frame(payload)
    history = _history_frame(payload)
    assert {k: live.get(k) for k in REEMISSION_KEYS} == expected
    assert {k: history.get(k) for k in REEMISSION_KEYS} == expected


def test_an_unmarked_signal_gains_no_reemission_key_on_either_full_path():
    """The omit-when-absent control both serializer comments require."""
    payload = _payload(marked=False)
    live = _live_frame(payload)
    history = _history_frame(payload)
    assert [k for k in REEMISSION_KEYS if k in live] == []
    assert [k for k in REEMISSION_KEYS if k in history] == []


def test_the_summary_path_carries_no_reemission_key_by_design():
    """Control for R6. The list wire shape does not change.

    normalize_signal_summary builds a fixed object and does not read
    _PASSTHROUGH_KEYS. Adding the marker there would change the shape for every
    signal, and nothing on the frontend reads it.
    """
    summary = normalize_signal_summary(
        {"id": "080926NY1", "payload": _payload(marked=True), "generated_at": _AT}
    )
    assert [k for k in REEMISSION_KEYS if k in summary] == []

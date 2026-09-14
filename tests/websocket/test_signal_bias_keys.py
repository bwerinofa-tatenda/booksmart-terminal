"""L1 step 1: the EMISSION status and the six bias keys, on BOTH wire paths.

An episode emission reaches the dashboard through two normalizers, the live
SIGNAL_CREATED frame and the history one, and the bias row and chart mark read
the same six keys from either. The payload here is built from the real
``EpisodeEmission.to_signal`` rather than a literal, so a producer rename fails
in this file instead of shipping a half-filled card.
"""

from datetime import datetime

from booksmart.core.types import SignalGenerated
from booksmart.signals.episode_emission import EpisodeEmission
from booksmart.websocket.serializers import normalize_signal_full, serialize

# ``episode_emission`` belongs with the five payload fields because it is the
# discriminator every downstream branch keys on, never the null price (H7).
BIAS_KEYS = (
    "episode_emission",
    "episode_type",
    "confirming_at",
    "level_price",
    "conviction",
    "conviction_threshold",
)

_AT = datetime(2026, 8, 28, 14, 30, 0)
_CONFIRMING_AT = datetime(2026, 8, 28, 14, 28, 30)


def _emission_payload() -> dict:
    return EpisodeEmission(
        instrument="GCZ6",
        side="SHORT",
        at=_AT,
        code="EP280826NY1",
        level_price=4640.0,
        conviction=0.6231,
        threshold=0.6,
        confirming_type="BREAK_ACCEPT",
        confirming_verdict="RESOLVED_BREAK",
        confirming_side="SHORT",
        confirming_age_s=90.0,
        confirming_at=_CONFIRMING_AT,
    ).to_signal()


def _ai_payload() -> dict:
    """A pre-emission AI signal, whose wire shape must stay byte-identical."""
    return {
        "id": "280826NY1",
        "instrument": "GCZ6",
        "signal_type": "LONG",
        "confidence": "HIGH",
        "timestamp": _AT.isoformat(),
        "entry_price": 4638.0,
        "targets": [{"label": "TP1", "price": 4646.0, "hit": False}],
        "stop_loss": 4634.0,
        "bias_reasoning": "absorption at the low",
    }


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


def test_live_frame_labels_an_emission_emission_not_active():
    assert _live_frame(_emission_payload())["status"] == "EMISSION"


def test_history_frame_labels_an_emission_emission_not_active():
    assert _history_frame(_emission_payload())["status"] == "EMISSION"


def test_live_frame_carries_every_bias_key():
    frame = _live_frame(_emission_payload())
    assert [k for k in BIAS_KEYS if k not in frame] == []


def test_history_frame_carries_every_bias_key():
    frame = _history_frame(_emission_payload())
    assert [k for k in BIAS_KEYS if k not in frame] == []


def test_both_paths_forward_every_bias_value_verbatim():
    """Presence is not enough: the meter reads the number, not the key."""
    payload = _emission_payload()
    expected = {k: payload[k] for k in BIAS_KEYS}
    live = _live_frame(payload)
    history = _history_frame(payload)
    assert {k: live.get(k) for k in BIAS_KEYS} == expected
    assert {k: history.get(k) for k in BIAS_KEYS} == expected


def test_an_ai_signal_gains_no_bias_key_on_either_path():
    """The omit-when-absent control, which both serializer comments require."""
    payload = _ai_payload()
    live = _live_frame(payload)
    history = _history_frame(payload)
    assert [k for k in BIAS_KEYS if k in live] == []
    assert [k for k in BIAS_KEYS if k in history] == []
    assert live["status"] == "ACTIVE"
    assert history["status"] == "ACTIVE"


def test_an_explicit_status_outranks_the_emission_fallback_on_both_paths():
    """Pins the step 2 rename: the explicit limb is what makes it safe (F3)."""
    payload = _emission_payload() | {"status": "INVALIDATED"}
    assert _live_frame(payload)["status"] == "INVALIDATED"
    assert _history_frame(payload)["status"] == "INVALIDATED"

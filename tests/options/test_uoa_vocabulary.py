"""The emitted UOA vocabulary is exactly what a detector can produce.

SKEW_SHIFT needs an IV surface nothing in this repo builds, so it never
fires; UNUSUAL_RATIO is its frontend label and has no other producer.
ACCUMULATION was never a backend value at all.
"""

from __future__ import annotations

from booksmart.options.uoa.types import UOASignalType
from booksmart.websocket.serializers import _UOA_SIGNAL_TYPE_MAP


def test_signal_type_enum_has_only_reachable_members() -> None:
    assert {t.value for t in UOASignalType} == {
        "VOLUME_SPIKE",
        "BLOCK_TRADE",
        "SHORT_DATED_OTM",
    }


def test_wire_vocabulary_has_only_reachable_values() -> None:
    assert set(_UOA_SIGNAL_TYPE_MAP.values()) == {"SPIKE", "BLOCK", "OTM"}

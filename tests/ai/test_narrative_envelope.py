"""The narrative shadow envelope, built directly rather than through a cycle.

The wiring harness's directive is always BALANCE and NEUTRAL, so the directional
target arms, the invalid reference prices and the key set are pinned here
(mech-calendar plan step 12).
"""

from __future__ import annotations

import json
import math
from dataclasses import replace
from datetime import datetime, timezone

import pytest

from booksmart.ai import narrative
from booksmart.ai.mech_directive import MechDirective

_NOW = datetime(2026, 9, 14, 13, 30, tzinfo=timezone.utc)

_NEUTRAL = MechDirective(
    regime="BALANCE",
    bias="NEUTRAL",
    conviction="WAIT",
    primary_p=0.30,
    dimensions_aligned=0,
    invalidation="SVI_REGIME:CHOPPY",
    squeeze_watch="NONE",
    alt1_bias="LONG",
    alt1_p=0.30,
    alt1_activation="SVI_REGIME:CHOPPY",
    alt2_bias="SHORT",
    alt2_p=0.20,
    alt2_activation="SVI_REGIME:CHOPPY",
    rules_fired=[],
    digest_text="digest",
    directive_block="<brief_directive>",
)

_KEYS = {
    "version",
    "status",
    "reason",
    "prose",
    "regime",
    "bound_values",
    "reference_price",
    "reference_at",
    "target",
}


def _accepted(directive: MechDirective = _NEUTRAL, *, price=2350.25, now=_NOW) -> dict:
    return narrative.envelope(
        "accepted",
        directive,
        {"price": "2350.25"},
        json.dumps({"price": price}),
        now,
        prose="Buyers hold above [[price]].",
    )


@pytest.mark.parametrize(
    "bias,expected,stratum",
    [
        ("LONG", "up", "directional"),
        ("SHORT", "down", "directional"),
        ("NEUTRAL", None, "neutral"),
    ],
)
def test_the_target_expects_the_direction_of_the_bias(bias, expected, stratum):
    target = _accepted(replace(_NEUTRAL, bias=bias))["target"]

    assert (target["expected"], target["stratum"]) == (expected, stratum)


def test_the_target_is_declared_in_full():
    assert _accepted(replace(_NEUTRAL, bias="LONG"))["target"] == {
        "measure": "mid_price_direction",
        "horizons_minutes": [30, 60],
        "expected": "up",
        "stratum": "directional",
        "ties": "own_outcome",
        "reference_source": "directive_input_price",
    }


def test_a_valid_price_and_a_clock_give_the_reference():
    envelope = _accepted()

    assert (envelope["reference_price"], envelope["reference_at"]) == (
        2350.25,
        _NOW.isoformat(),
    )


@pytest.mark.parametrize("price", [None, 0.0, -1.5, math.nan, math.inf, "2350"])
def test_an_invalid_price_gives_no_reference(price):
    envelope = _accepted(price=price)

    assert (envelope["reference_price"], envelope["reference_at"]) == (None, None)


def test_no_clock_gives_no_reference():
    envelope = _accepted(now=None)

    assert (envelope["reference_price"], envelope["reference_at"]) == (None, None)


@pytest.mark.parametrize("status", ["accepted", "rejected", "provider_failure"])
def test_every_status_carries_all_nine_keys(status):
    # A missing key and a null key read the same to .get and differently to SQL.
    envelope = narrative.envelope(status, _NEUTRAL, {}, None, _NOW, prose=None, reason=None)

    assert set(envelope) == _KEYS

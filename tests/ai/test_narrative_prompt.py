"""The placeholder table the narrative model reads."""

from __future__ import annotations

from booksmart.ai import narrative
from booksmart.ai.mech_directive import MechDirective

_DIRECTIVE = MechDirective(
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


def _table(bound: dict[str, str]) -> list[str]:
    _, user = narrative.build_prompt(_DIRECTIVE, bound)
    return user.splitlines()


def test_each_level_carries_its_side_of_price():
    lines = _table({"price": "7647", "vah": "7624", "call_wall": "7657.38", "poc": "7647"})

    for line in (
        "[[vah]] = 7624 (below price)",
        "[[call_wall]] = 7657.38 (above price)",
        "[[poc]] = 7647 (at price)",
    ):
        assert line in lines, f"table line {line!r} is missing; the table reads {lines[-4:]}"


def test_a_level_without_a_price_carries_no_side():
    lines = _table({"vah": "7624"})

    assert "[[vah]] = 7624" in lines, f"with no price the VAH line reads {lines[-1]!r}"


def test_a_level_or_price_that_is_not_finite_carries_no_side():
    against_nan_price = _table({"price": "nan", "vah": "7624"})[-1]
    infinite_level = _table({"price": "7647", "val": "inf"})[-1]

    assert (against_nan_price, infinite_level) == ("[[vah]] = 7624", "[[val]] = inf"), (
        f"a side was stated against a non-finite number: {against_nan_price!r}, {infinite_level!r}"
    )


def test_a_value_that_is_not_a_level_carries_no_side():
    lines = _table({"price": "7647", "front_dte": "0"})

    assert lines[-2:] == ["[[price]] = 7647", "[[front_dte]] = 0"], (
        f"a non-level value gained an annotation: {lines[-2:]}"
    )

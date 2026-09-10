"""Tests for the per-expiration options ledger."""

from __future__ import annotations

import dataclasses
import json
from datetime import date

import pytest

from booksmart.core.booksmart_data import _json_serializer
from booksmart.options.expiration_ledger import (
    LedgerQuote,
    build_expiration_ledger,
    extract_option_root,
)

EVAL_DATE = date(2026, 9, 14)
FRONT = date(2026, 9, 18)
BACK = date(2026, 10, 27)
FAR = date(2026, 11, 24)


def _quote(
    expiration: date,
    root: str | None,
    *,
    volume: int = 0,
    open_interest: int = 0,
) -> LedgerQuote:
    return LedgerQuote(
        expiration=expiration,
        root=root,
        is_call=True,
        strike=2650.0,
        gamma=0.01,
        open_interest=open_interest,
        volume=volume,
    )


@pytest.mark.small
def test_blocks_are_keyed_by_expiration_and_root() -> None:
    ledger = build_expiration_ledger(
        [
            _quote(FRONT, "OG", volume=10, open_interest=100),
            _quote(FRONT, "OG1", volume=4, open_interest=40),
        ],
        evaluation_date=EVAL_DATE,
    )

    assert len(ledger.blocks) == 2
    assert sorted(block.root or "" for block in ledger.blocks) == ["OG", "OG1"]
    assert {block.expiration_date for block in ledger.blocks} == {FRONT}


@pytest.mark.small
def test_front_expiration_is_the_earliest_block() -> None:
    ledger = build_expiration_ledger(
        [
            _quote(BACK, "OG", volume=5, open_interest=50),
            _quote(FRONT, "OG", volume=7, open_interest=70),
            _quote(FAR, "OG", volume=3, open_interest=30),
        ],
        evaluation_date=EVAL_DATE,
    )

    assert ledger.front_expiration == FRONT


@pytest.mark.small
def test_volume_share_sums_to_one_across_blocks() -> None:
    """Every block here carries positive volume.

    A zero-volume block's share is None rather than 0.0, and None does not
    sum, so a fixture mixing the two would make this test and the next one
    disagree about what a share is.
    """
    ledger = build_expiration_ledger(
        [
            _quote(FRONT, "OG", volume=10, open_interest=100),
            _quote(BACK, "OG", volume=30, open_interest=300),
        ],
        evaluation_date=EVAL_DATE,
    )

    assert len(ledger.blocks) == 2
    assert sum(block.volume_share for block in ledger.blocks) == pytest.approx(1.0)


@pytest.mark.small
def test_zero_volume_block_has_none_share_not_zero() -> None:
    ledger = build_expiration_ledger(
        [
            _quote(FRONT, "OG", volume=10, open_interest=100),
            _quote(BACK, "OG", volume=0, open_interest=300),
        ],
        evaluation_date=EVAL_DATE,
    )
    by_expiration = {block.expiration_date: block for block in ledger.blocks}

    assert by_expiration[BACK].volume_share is None
    assert by_expiration[FRONT].volume_share == pytest.approx(1.0)


@pytest.mark.small
def test_zero_dte_block_withholds_open_interest() -> None:
    ledger = build_expiration_ledger(
        [
            _quote(EVAL_DATE, "OG", volume=10, open_interest=5000),
            _quote(BACK, "OG", volume=10, open_interest=300),
        ],
        evaluation_date=EVAL_DATE,
    )
    by_expiration = {block.expiration_date: block for block in ledger.blocks}

    assert by_expiration[EVAL_DATE].total_open_interest is None
    assert by_expiration[EVAL_DATE].open_interest_withheld_reason is not None
    assert by_expiration[BACK].total_open_interest == 300
    assert by_expiration[BACK].open_interest_withheld_reason is None
    for block in ledger.blocks:
        assert not hasattr(block, "oi_share")


@pytest.mark.small
def test_largest_excludes_zero_dte_and_its_share_uses_the_dte1_denominator() -> None:
    ledger = build_expiration_ledger(
        [
            _quote(EVAL_DATE, "OG", volume=10, open_interest=5000),
            _quote(FRONT, "OG", volume=10, open_interest=3000),
            _quote(BACK, "OG", volume=10, open_interest=1000),
        ],
        evaluation_date=EVAL_DATE,
    )

    assert ledger.largest is not None
    assert ledger.largest.expiration_date == FRONT
    assert ledger.largest.oi_share == pytest.approx(0.75)


@pytest.mark.small
def test_empty_input_returns_an_empty_ledger_not_an_error() -> None:
    ledger = build_expiration_ledger([], evaluation_date=EVAL_DATE)

    assert len(ledger.blocks) == 0
    assert ledger.front_expiration is None
    assert ledger.largest is None
    assert ledger.version == 1


@pytest.mark.small
def test_all_blocks_are_zero_dte_leaves_largest_none() -> None:
    ledger = build_expiration_ledger(
        [
            _quote(EVAL_DATE, "OG", volume=10, open_interest=5000),
            _quote(EVAL_DATE, "OG1", volume=4, open_interest=2000),
        ],
        evaluation_date=EVAL_DATE,
    )

    assert len(ledger.blocks) == 2
    assert ledger.front_expiration == EVAL_DATE
    assert ledger.largest is None


@pytest.mark.small
def test_the_ledger_serializes_through_the_projects_json_serializer() -> None:
    ledger = build_expiration_ledger(
        [
            _quote(FRONT, "OG", volume=10, open_interest=100),
            _quote(BACK, "OG", volume=30, open_interest=300),
        ],
        evaluation_date=EVAL_DATE,
    )
    round_tripped = json.loads(_json_serializer(dataclasses.asdict(ledger)))

    assert len(round_tripped["blocks"]) == 2
    assert round_tripped["blocks"][0]["expiration_date"] == "2026-09-18"
    assert round_tripped["blocks"][1]["expiration_date"] == "2026-10-27"
    assert round_tripped["front_expiration"] == "2026-09-18"


@pytest.mark.small
@pytest.mark.parametrize(
    ("symbol", "expected"),
    [
        ("OGQ6 C2650", "OG"),
        ("OGJ6C2800", "OG"),
        ("OG1M6 P5755", "OG1"),
        ("G1RM6 C3250", "G1R"),
        ("SPX260318C05000000", "SPX"),
        ("SPXW260918C05500000", "SPXW"),
        ("NOT A SYMBOL", None),
    ],
)
def test_extract_option_root_handles_both_symbol_grammars(
    symbol: str, expected: str | None
) -> None:
    assert extract_option_root(symbol) == expected

"""Tests for the per-expiration options ledger."""

from __future__ import annotations

import json
from collections.abc import Sequence
from datetime import date, datetime, timedelta, timezone

import pytest

from booksmart.core.booksmart_data import _json_serializer
from booksmart.options.expiration_ledger import (
    BaselineSession,
    LedgerQuote,
    build_expiration_ledger,
    derive_front_context,
    extract_option_root,
    ledger_payload,
)

EVAL_DATE = date(2026, 9, 14)
FRONT = date(2026, 9, 18)
BACK = date(2026, 10, 27)
FAR = date(2026, 11, 24)
SETTLE = datetime(2026, 9, 18, 18, 30, tzinfo=timezone.utc)
DERIVED_NOW = datetime(2026, 9, 14, 17, 0, tzinfo=timezone.utc)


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
        oi_coverage=1.0,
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
        oi_coverage=1.0,
    )

    assert ledger.front_expiration == FRONT


@pytest.mark.small
def test_the_front_block_is_identified_when_two_roots_share_the_date() -> None:
    """A date names two blocks whenever a weekly lands on a monthly's day.

    front_expiration alone cannot say which block step 6 gives its derived
    fields to, so the ledger names the root beside it.
    """
    ledger = build_expiration_ledger(
        [
            _quote(FRONT, "OG1", volume=4, open_interest=40),
            _quote(FRONT, "OG", volume=10, open_interest=100),
        ],
        evaluation_date=EVAL_DATE,
        oi_coverage=1.0,
    )

    assert len(ledger.blocks) == 2
    assert ledger.front_expiration == FRONT
    assert ledger.front_root == "OG"
    assert (ledger.front_expiration, ledger.front_root) == (
        ledger.blocks[0].expiration_date,
        ledger.blocks[0].root,
    )


@pytest.mark.small
def test_volume_share_sums_to_one_over_every_block_including_zero_dte() -> None:
    """Every block here carries positive volume, the 0DTE block included.

    A zero-volume block's share is None rather than 0.0, and None does not
    sum, so a fixture mixing the two would make this test and the next one
    disagree about what a share is.

    0DTE is in the denominator on purpose. Its open interest is stale and is
    withheld; its volume traded today and is most of what expiry-day gamma
    is. Excluding it would inflate every other block's share.
    """
    ledger = build_expiration_ledger(
        [
            _quote(EVAL_DATE, "OG", volume=10, open_interest=5000),
            _quote(FRONT, "OG", volume=10, open_interest=100),
            _quote(BACK, "OG", volume=30, open_interest=300),
        ],
        evaluation_date=EVAL_DATE,
        oi_coverage=1.0,
    )
    by_expiration = {block.expiration_date: block for block in ledger.blocks}

    assert len(ledger.blocks) == 3
    assert sum(block.volume_share for block in ledger.blocks) == pytest.approx(1.0)
    assert by_expiration[EVAL_DATE].volume_share == pytest.approx(0.2)
    assert by_expiration[FRONT].total_volume == 10
    assert by_expiration[BACK].total_volume == 30


@pytest.mark.small
def test_zero_volume_block_has_none_share_not_zero() -> None:
    ledger = build_expiration_ledger(
        [
            _quote(FRONT, "OG", volume=10, open_interest=100),
            _quote(BACK, "OG", volume=0, open_interest=300),
        ],
        evaluation_date=EVAL_DATE,
        oi_coverage=1.0,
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
        oi_coverage=1.0,
    )
    by_expiration = {block.expiration_date: block for block in ledger.blocks}

    assert by_expiration[EVAL_DATE].total_open_interest is None
    assert by_expiration[EVAL_DATE].open_interest_withheld_reason is not None
    assert by_expiration[BACK].total_open_interest == 300
    assert by_expiration[BACK].open_interest_withheld_reason is None
    for block in ledger.blocks:
        assert not hasattr(block, "oi_share")


@pytest.mark.small
def test_an_expired_block_is_withheld_under_a_reason_that_fits_it() -> None:
    """The condition is <=, so it covers an expired block as well as 0DTE.

    A reason naming only zero_dte misnames the expired one, and the reason
    string is not internal: it goes into the JSONB payload and a human reads
    it at step 8. Asserted as a literal, because an assertion against the
    imported constant moves with it and pins nothing.
    """
    expired = date(2026, 9, 11)
    ledger = build_expiration_ledger(
        [
            _quote(expired, "OG", volume=10, open_interest=5000),
            _quote(EVAL_DATE, "OG", volume=10, open_interest=4000),
            _quote(FRONT, "OG", volume=10, open_interest=3000),
        ],
        evaluation_date=EVAL_DATE,
        oi_coverage=1.0,
    )
    by_expiration = {block.expiration_date: block for block in ledger.blocks}

    assert by_expiration[expired].total_open_interest is None
    assert by_expiration[EVAL_DATE].total_open_interest is None
    assert (
        by_expiration[expired].open_interest_withheld_reason
        == by_expiration[EVAL_DATE].open_interest_withheld_reason
        == "open_interest_structurally_stale_at_or_past_expiry"
    )
    assert by_expiration[FRONT].open_interest_withheld_reason is None


@pytest.mark.small
def test_largest_excludes_zero_dte_and_its_share_uses_the_dte1_denominator() -> None:
    ledger = build_expiration_ledger(
        [
            _quote(EVAL_DATE, "OG", volume=10, open_interest=5000),
            _quote(FRONT, "OG", volume=10, open_interest=3000),
            _quote(BACK, "OG", volume=10, open_interest=1000),
        ],
        evaluation_date=EVAL_DATE,
        oi_coverage=1.0,
    )

    assert ledger.largest is not None
    assert ledger.largest.expiration_date == FRONT
    assert ledger.largest.oi_share == pytest.approx(0.75)


@pytest.mark.small
def test_the_largest_block_breaks_a_tie_on_the_earlier_expiration() -> None:
    """Equal open interest is ordinary, not a corner: two roots share a date
    every week a weekly lands on a monthly, and a roll week levels two months.

    The plan names a tiebreak for the block sort and none for largest, so this
    pins the one the implementation has rather than leaving step 6 to find it.
    The quotes arrive out of order on purpose: the answer is a property of the
    ledger, not of the order the feed happened to emit.
    """
    ledger = build_expiration_ledger(
        [
            _quote(BACK, "OG", volume=10, open_interest=3000),
            _quote(FRONT, "OG1", volume=10, open_interest=3000),
            _quote(FRONT, "OG", volume=10, open_interest=3000),
        ],
        evaluation_date=EVAL_DATE,
        oi_coverage=1.0,
    )

    assert ledger.largest is not None
    assert (ledger.largest.expiration_date, ledger.largest.root) == (FRONT, "OG")


@pytest.mark.small
def test_empty_input_returns_an_empty_ledger_not_an_error() -> None:
    ledger = build_expiration_ledger([], evaluation_date=EVAL_DATE, oi_coverage=1.0)

    assert len(ledger.blocks) == 0
    assert ledger.front_expiration is None
    assert ledger.largest is None
    assert ledger.version == 2


@pytest.mark.small
def test_all_blocks_are_zero_dte_leaves_largest_none() -> None:
    ledger = build_expiration_ledger(
        [
            _quote(EVAL_DATE, "OG", volume=10, open_interest=5000),
            _quote(EVAL_DATE, "OG1", volume=4, open_interest=2000),
        ],
        evaluation_date=EVAL_DATE,
        oi_coverage=1.0,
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
        oi_coverage=1.0,
    )
    round_tripped = json.loads(_json_serializer(ledger_payload(ledger)))

    assert len(round_tripped["blocks"]) == 2
    assert round_tripped["blocks"][0]["expiration_date"] == "2026-09-18"
    assert round_tripped["blocks"][1]["expiration_date"] == "2026-10-27"
    assert round_tripped["front_expiration"] == "2026-09-18"
    assert round_tripped["front_root"] == "OG"
    assert round_tripped["version"] == 2
    assert round_tripped["blocks"][0]["unit"] == "contracts.v1"
    assert round_tripped["largest"]["unit"] == "contracts.v1"


@pytest.mark.small
def test_the_raw_dataclass_serializes_to_a_repr_string_not_an_object() -> None:
    """This is why ledger_payload exists, and it fails silently without it.

    The write path is json.dumps(obj, default=str), which swallows a
    dataclass and stores its repr as a JSON string with no error.
    """
    ledger = build_expiration_ledger(
        [_quote(FRONT, "OG", volume=10, open_interest=100)],
        evaluation_date=EVAL_DATE,
        oi_coverage=1.0,
    )

    assert isinstance(json.loads(_json_serializer({"led": ledger}))["led"], str)
    assert isinstance(json.loads(_json_serializer({"led": ledger_payload(ledger)}))["led"], dict)


@pytest.mark.small
def test_datetime_expirations_serialize_as_calendar_dates() -> None:
    """Every feed builds an OptionQuote whose expiration is a datetime.

    datetime subclasses date, so the annotation on LedgerQuote.expiration
    accepts one and nothing static objects. Without a coercion the block is
    keyed by an instant rather than a day.
    """
    front_dt = datetime(2026, 9, 18, 20, 30, tzinfo=timezone.utc)
    back_dt = datetime(2026, 10, 27, 20, 30, tzinfo=timezone.utc)
    ledger = build_expiration_ledger(
        [
            _quote(front_dt, "OG", volume=10, open_interest=100),
            _quote(back_dt, "OG", volume=30, open_interest=300),
        ],
        evaluation_date=EVAL_DATE,
        oi_coverage=1.0,
    )
    round_tripped = json.loads(_json_serializer(ledger_payload(ledger)))

    assert [block["expiration_date"] for block in round_tripped["blocks"]] == [
        "2026-09-18",
        "2026-10-27",
    ]
    assert round_tripped["front_expiration"] == "2026-09-18"


@pytest.mark.small
def test_one_expiry_day_is_one_block_however_the_feeds_time_it() -> None:
    """Two quotes on the same expiry day, timed apart, are one block."""
    morning = datetime(2026, 9, 18, 13, 30, tzinfo=timezone.utc)
    afternoon = datetime(2026, 9, 18, 20, 30, tzinfo=timezone.utc)
    ledger = build_expiration_ledger(
        [
            _quote(morning, "OG", volume=10, open_interest=100),
            _quote(afternoon, "OG", volume=30, open_interest=300),
        ],
        evaluation_date=EVAL_DATE,
        oi_coverage=1.0,
    )

    assert len(ledger.blocks) == 1
    assert ledger.blocks[0].expiration_date == FRONT
    assert ledger.blocks[0].total_open_interest == 400
    assert ledger.blocks[0].total_volume == 40


@pytest.mark.small
def test_a_datetime_evaluation_date_withholds_the_whole_expiry_day() -> None:
    """A 0DTE block expiring later in the session day is still 0DTE.

    Comparing instants rather than days lets a block that expires this
    afternoon outrank every real block on open interest the ledger exists
    to call stale, and nothing raises on the way.
    """
    evaluation_dt = datetime(2026, 9, 14, 13, 30, tzinfo=timezone.utc)
    zero_dte = datetime(2026, 9, 14, 20, 30, tzinfo=timezone.utc)
    front_dt = datetime(2026, 9, 18, 20, 30, tzinfo=timezone.utc)
    ledger = build_expiration_ledger(
        [
            _quote(zero_dte, "OG", volume=10, open_interest=5000),
            _quote(front_dt, "OG", volume=10, open_interest=3000),
        ],
        evaluation_date=evaluation_dt,
        oi_coverage=1.0,
    )
    by_expiration = {block.expiration_date: block for block in ledger.blocks}

    assert by_expiration[EVAL_DATE].total_open_interest is None
    assert by_expiration[EVAL_DATE].open_interest_withheld_reason is not None
    assert ledger.largest is not None
    assert ledger.largest.expiration_date == FRONT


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


def _ctx_quote(
    expiration: date | datetime,
    root: str | None,
    *,
    volume: int = 0,
    open_interest: int = 0,
    gex_vol: float = 0.0,
    is_call: bool = True,
) -> LedgerQuote:
    return LedgerQuote(
        expiration=expiration,
        root=root,
        is_call=is_call,
        strike=2650.0,
        gamma=0.01,
        open_interest=open_interest,
        volume=volume,
        gex_vol=gex_vol,
    )


def _pool(
    volumes: Sequence[int], gex_vol: Sequence[float] | None = None
) -> list[BaselineSession]:
    values = list(volumes)
    exposures = list(gex_vol) if gex_vol is not None else [float(v) for v in values]
    return [
        BaselineSession(
            session_day=date(2026, 8, 3) + timedelta(days=index),
            front_volume=volume,
            front_abs_gex_vol=abs_gex,
        )
        for index, (volume, abs_gex) in enumerate(zip(values, exposures, strict=True))
    ]


def _front_ledger(
    *,
    volume: int = 300,
    gex_vol: float = 300.0,
    back_volume: int = 50,
    oi_coverage: float | None = 1.0,
    extra: Sequence[LedgerQuote] = (),
):
    return build_expiration_ledger(
        [
            _ctx_quote(SETTLE, "OG", volume=volume, open_interest=1000, gex_vol=gex_vol),
            _ctx_quote(
                BACK, "OG", volume=back_volume, open_interest=2000, gex_vol=float(back_volume)
            ),
            *extra,
        ],
        evaluation_date=EVAL_DATE,
        oi_coverage=oi_coverage,
    )


@pytest.mark.small
def test_the_volume_ratio_divides_by_the_pools_median_not_its_mean() -> None:
    """The pool is skewed, so the two statistics cannot agree by accident.

    Eleven quiet sessions and one heavy one give a median of 100 and a mean of
    200, which is the shape a holiday week or an expiry-day spike produces.
    """
    ledger = derive_front_context(
        _front_ledger(volume=300), baseline=_pool([100] * 11 + [1300]), now=DERIVED_NOW
    )

    assert ledger.front is not None
    assert ledger.front.volume_ratio == pytest.approx(3.0)
    assert ledger.front.baseline_sessions == 12
    assert ledger.front.baseline_unavailable_reason is None


@pytest.mark.small
def test_a_pool_one_session_short_of_the_floor_names_the_count_it_had() -> None:
    """Eleven is asserted as a literal, not as the constant minus one.

    Reading the floor off the module makes the arrange move with a mutant and
    the test agree with whatever the code says.
    """
    ledger = derive_front_context(
        _front_ledger(), baseline=_pool([100] * 11), now=DERIVED_NOW
    )

    assert ledger.front is not None
    assert ledger.front.volume_ratio is None
    assert ledger.front.rank is None
    assert ledger.front.abs_gex_vol_ratio is None
    assert ledger.front.baseline_sessions == 11
    assert ledger.front.baseline_unavailable_reason == "baseline_sessions_below_floor_11"
    assert (
        ledger.front.gamma_ratio_unavailable_reason == "baseline_sessions_below_floor_11"
    )


@pytest.mark.small
def test_the_floor_admits_a_pool_of_exactly_twelve_sessions() -> None:
    """The other half of the boundary: 11 refuses and 12 admits, so 12 it is."""
    ledger = derive_front_context(
        _front_ledger(volume=300), baseline=_pool([100] * 12), now=DERIVED_NOW
    )

    assert ledger.front is not None
    assert ledger.front.baseline_sessions == 12
    assert ledger.front.baseline_unavailable_reason is None
    assert ledger.front.volume_ratio == pytest.approx(3.0)


@pytest.mark.small
def test_a_missing_baseline_leaves_the_rest_of_the_ledger_whole() -> None:
    """No baseline is a distinct reason from a short one, and both are read.

    A step 8 reader that cannot tell "the query failed" from "this product is
    twelve sessions old" has no way to decide whether to wait.
    """
    ledger = derive_front_context(_front_ledger(), baseline=None, now=DERIVED_NOW)

    assert ledger.front is not None
    assert ledger.front.volume_ratio is None
    assert ledger.front.rank is None
    assert ledger.front.abs_gex_vol_ratio is None
    assert ledger.front.baseline_sessions == 0
    assert ledger.front.baseline_unavailable_reason == "baseline_not_loaded"
    assert ledger.front.gamma_ratio_unavailable_reason == "baseline_not_loaded"
    assert ledger.front.as_of == DERIVED_NOW
    assert ledger.front.settles_utc == SETTLE
    assert [block.expiration_date for block in ledger.blocks] == [FRONT, BACK]
    assert ledger.largest is not None


@pytest.mark.small
@pytest.mark.parametrize(
    ("expiration", "expected"),
    [(date(2026, 9, 24), True), (date(2026, 9, 25), False)],
)
def test_the_largest_block_says_whether_it_lands_on_the_published_rule(
    expiration: date, expected: bool
) -> None:
    """OGV6 terminated 2026-09-24, having walked back off Friday 09-25.

    The False case is that Friday, which is the day the naive fourth-to-last
    business day rule returns and the exchange does not use.
    """
    ledger = build_expiration_ledger(
        [_quote(expiration, "OG", volume=10, open_interest=3000)],
        evaluation_date=date(2026, 9, 10),
        oi_coverage=1.0,
    )

    assert ledger.largest is not None
    assert ledger.largest.matches_rule is expected


@pytest.mark.small
def test_the_rank_counts_the_baseline_sessions_that_traded_more() -> None:
    ledger = derive_front_context(
        _front_ledger(volume=300),
        baseline=_pool([500] * 6 + [100] * 6),
        now=DERIVED_NOW,
    )

    assert ledger.front is not None
    assert ledger.front.rank == 7
    assert ledger.front.volume_ratio == pytest.approx(1.0)


@pytest.mark.small
def test_a_session_that_matched_todays_volume_does_not_outrank_it() -> None:
    """Ties are ordinary here: a quiet week repeats the same round lot size.

    Counting them as ahead sends a median session to the bottom of its own
    pool, which is the reading a trader acts on.
    """
    ledger = derive_front_context(
        _front_ledger(volume=200),
        baseline=_pool([500] * 3 + [200] * 9),
        now=DERIVED_NOW,
    )

    assert ledger.front is not None
    assert ledger.front.rank == 4


@pytest.mark.small
def test_the_gamma_ratio_stops_at_settlement_and_the_volume_ratio_does_not() -> None:
    """One ledger, two instants, so nothing but the clock differs.

    Past settlement the front's gamma is discharged and the ratio describes an
    expired surface; the day's volume is a completed fact and still compares.
    """
    pool = _pool([100] * 12)
    ledger = _front_ledger(volume=300, gex_vol=300.0)

    before = derive_front_context(
        ledger, baseline=pool, now=SETTLE - timedelta(minutes=1)
    )
    after = derive_front_context(ledger, baseline=pool, now=SETTLE)

    assert before.front is not None
    assert before.front.abs_gex_vol_ratio == pytest.approx(3.0)
    assert before.front.gamma_ratio_unavailable_reason is None
    assert after.front is not None
    assert after.front.abs_gex_vol_ratio is None
    assert after.front.gamma_ratio_unavailable_reason == "settled"
    assert after.front.volume_ratio == pytest.approx(3.0)


@pytest.mark.small
def test_the_front_numerator_sums_every_block_that_shares_the_expiration() -> None:
    """A weekly landing on the monthly's day makes one date two blocks.

    Taking the front BLOCK rather than the front DATE drops the weekly, and it
    drops it on the busiest day of the month.
    """
    ledger = _front_ledger(
        volume=200,
        gex_vol=200.0,
        extra=(_ctx_quote(SETTLE, "OG1", volume=100, open_interest=500, gex_vol=100.0),),
    )
    derived = derive_front_context(ledger, baseline=_pool([100] * 12), now=DERIVED_NOW)

    assert len([b for b in ledger.blocks if b.expiration_date == FRONT]) == 2
    assert derived.front is not None
    assert derived.front.volume_ratio == pytest.approx(3.0)
    assert derived.front.abs_gex_vol_ratio == pytest.approx(3.0)


@pytest.mark.small
def test_the_front_gamma_numerator_sums_magnitudes_not_signed_exposure() -> None:
    """strike_gex negates a put, so a two-sided block nets toward zero.

    The pool it divides is already absolute, and the ratio reads quiet on the
    busiest day of the month rather than loud. The repository's own abs() is
    pinned on the denominator; this is the same guard on the numerator.
    """
    ledger = _front_ledger(
        volume=200,
        gex_vol=200.0,
        extra=(
            _ctx_quote(
                SETTLE, "OG", volume=100, open_interest=500, gex_vol=-100.0, is_call=False
            ),
        ),
    )
    derived = derive_front_context(ledger, baseline=_pool([100] * 12), now=DERIVED_NOW)

    assert derived.front is not None
    # 200 + 100 absolute, against 200 - 100 signed, over a pool median of 100.
    assert derived.front.abs_gex_vol_ratio == pytest.approx(3.0)
    assert derived.front.volume_ratio == pytest.approx(3.0)


@pytest.mark.small
def test_low_oi_coverage_nulls_the_open_interest_and_the_largest() -> None:
    """Below the floor a block total counts only the minority of the chain that
    reported open interest, so no total is published and nothing ranks.
    """
    ledger = build_expiration_ledger(
        [
            _quote(FRONT, "OG", volume=10, open_interest=3000),
            _quote(BACK, "OG", volume=30, open_interest=1000),
        ],
        evaluation_date=EVAL_DATE,
        oi_coverage=0.125,
    )

    assert [block.total_open_interest for block in ledger.blocks] == [None, None]
    assert ledger.largest is None


@pytest.mark.small
def test_low_oi_coverage_leaves_volume_shares_intact() -> None:
    """Coverage measures open interest only, and both front ratios read volume."""
    ledger = derive_front_context(
        _front_ledger(volume=300, oi_coverage=0.125),
        baseline=_pool([100] * 12),
        now=DERIVED_NOW,
    )

    assert [block.volume_share for block in ledger.blocks] == pytest.approx(
        [300 / 350, 50 / 350]
    )
    assert ledger.front is not None
    assert ledger.front.volume_ratio == pytest.approx(3.0)
    assert ledger.front.abs_gex_vol_ratio == pytest.approx(3.0)
    assert ledger.front.baseline_unavailable_reason is None


@pytest.mark.small
def test_low_oi_coverage_records_the_reason() -> None:
    """A 0DTE block keeps the stale reason, which holds whatever the coverage.

    Literals, so a renamed constant is caught rather than followed.
    """
    ledger = build_expiration_ledger(
        [
            _quote(EVAL_DATE, "OG", volume=10, open_interest=5000),
            _quote(FRONT, "OG", volume=10, open_interest=3000),
        ],
        evaluation_date=EVAL_DATE,
        oi_coverage=0.125,
    )
    by_expiration = {block.expiration_date: block for block in ledger.blocks}

    assert ledger.open_interest_unavailable_reason == (
        "open_interest_coverage_below_threshold_0.1250"
    )
    assert (
        by_expiration[EVAL_DATE].open_interest_withheld_reason
        == "open_interest_structurally_stale_at_or_past_expiry"
    )
    assert (
        by_expiration[FRONT].open_interest_withheld_reason
        == "open_interest_coverage_below_threshold_0.1250"
    )


@pytest.mark.small
@pytest.mark.parametrize(
    ("oi_coverage", "reason"),
    [(0.19, "open_interest_coverage_below_threshold_0.1900"), (0.20, None)],
)
def test_the_coverage_floor_refuses_below_twenty_percent_and_admits_at_it(
    oi_coverage: float, reason: str | None
) -> None:
    ledger = build_expiration_ledger(
        [_quote(FRONT, "OG", volume=10, open_interest=3000)],
        evaluation_date=EVAL_DATE,
        oi_coverage=oi_coverage,
    )

    assert ledger.open_interest_unavailable_reason == reason
    assert ledger.blocks[0].total_open_interest == (None if reason else 3000)


@pytest.mark.small
def test_an_unmeasured_coverage_withholds_open_interest_instead_of_raising() -> None:
    """None means the engine did not measure, which is not the same as enough."""
    ledger = build_expiration_ledger(
        [_quote(FRONT, "OG", volume=10, open_interest=3000)],
        evaluation_date=EVAL_DATE,
        oi_coverage=None,
    )

    assert ledger.open_interest_unavailable_reason == "open_interest_coverage_not_measured"
    assert ledger.blocks[0].total_open_interest is None
    assert ledger.largest is None


@pytest.mark.small
def test_zero_total_volume_nulls_the_ratio_and_the_rank() -> None:
    """No volume anywhere says nothing about today's activity. Open interest
    is a separate measurement and still reads.
    """
    ledger = derive_front_context(
        _front_ledger(volume=0, gex_vol=0.0, back_volume=0),
        baseline=_pool([100] * 12),
        now=DERIVED_NOW,
    )

    assert ledger.front is not None
    assert ledger.front.volume_ratio is None
    assert ledger.front.rank is None
    assert ledger.front.baseline_unavailable_reason == "chain_volume_zero"
    assert ledger.largest is not None


@pytest.mark.small
def test_a_dark_chain_mutes_the_gamma_ratio_rather_than_reading_zero() -> None:
    """The front's gamma exposure is weighted by volume, so no volume fabricates 0.0."""
    ledger = derive_front_context(
        _front_ledger(volume=0, gex_vol=0.0, back_volume=0),
        baseline=_pool([100] * 12),
        now=DERIVED_NOW,
    )

    assert ledger.front is not None
    assert ledger.front.abs_gex_vol_ratio is None
    assert ledger.front.gamma_ratio_unavailable_reason == "chain_volume_zero"


@pytest.mark.small
def test_a_dark_front_on_a_traded_chain_says_the_front_is_dark() -> None:
    """The baseline admits only sessions whose front traded, so a zero cannot rank
    against it. The back month traded here, so the chain is not the reason.
    """
    ledger = derive_front_context(
        _front_ledger(volume=0, gex_vol=0.0),
        baseline=_pool([100] * 12),
        now=DERIVED_NOW,
    )

    assert ledger.front is not None
    assert ledger.front.volume_ratio is None
    assert ledger.front.rank is None
    assert ledger.front.abs_gex_vol_ratio is None
    assert ledger.front.baseline_unavailable_reason == "front_volume_zero"
    assert ledger.front.gamma_ratio_unavailable_reason == "front_volume_zero"


@pytest.mark.small
def test_both_dark_mutes_both_halves_and_says_so() -> None:
    ledger = derive_front_context(
        _front_ledger(volume=0, gex_vol=0.0, back_volume=0, oi_coverage=0.0),
        baseline=_pool([100] * 12),
        now=DERIVED_NOW,
    )

    assert ledger.largest is None
    assert ledger.open_interest_unavailable_reason == (
        "open_interest_coverage_below_threshold_0.0000"
    )
    assert ledger.front is not None
    assert ledger.front.volume_ratio is None
    assert ledger.front.baseline_unavailable_reason == "chain_volume_zero"
    assert ledger.front.gamma_ratio_unavailable_reason == "chain_volume_zero"

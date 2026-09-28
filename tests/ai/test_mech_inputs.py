"""CalendarFacts bound into SynthInputs (mech-calendar plan step 8)."""

from __future__ import annotations

import dataclasses
import json
import re
from datetime import date, datetime, time, timezone
from types import SimpleNamespace

import pytest

from booksmart.ai import mech_directive
from booksmart.ai.mech_inputs import build_synth_inputs
from booksmart.ai.specialists.contract import STATE_ENUMS, Finding
from booksmart.ai.specialists.fusion import fuse_panel
from booksmart.ai.specialists.registry import SPECIALISTS
from booksmart.ai.specialists.runtime import SpecialistPanel
from booksmart.core import market_holidays
from booksmart.indicators.delta import reward
from booksmart.options.expiration_ledger import (
    OI_COVERAGE_BELOW_THRESHOLD_PREFIX,
    BaselineSession,
    LedgerQuote,
    build_expiration_ledger,
    derive_front_context,
    ledger_payload,
)
from booksmart.products.es import ES
from booksmart.products.gc import GC
from booksmart.products.nq import NQ


def _at(year: int, month: int, day: int, hour: int, minute: int = 0) -> datetime:
    return datetime(year, month, day, hour, minute, tzinfo=timezone.utc)


# 10:00 ET on a Thursday inside the calendar horizon, with no holiday.
_THURSDAY = _at(2026, 9, 10, 14)


def _finding(key: str) -> Finding:
    return Finding(
        specialist_key=key,
        bias="LONG",
        state=sorted(STATE_ENUMS[key])[0],
        trajectory="STRENGTHENING",
        confidence=0.7,
        one_line="ok",
        report="body",
        primary_level=None,
        primary_level_role=None,
        degraded=False,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=None,
        raw=f"SPECIALIST: {key}",
    )


def _inputs(ctx: dict, product: object, now: datetime) -> mech_directive.SynthInputs:
    panel = SpecialistPanel(
        findings={key: _finding(key) for key in SPECIALISTS},
        generated_at=0.0,
        cycle_id="calendar-facts",
        panel_id="calendar-facts",
        invoked_keys=tuple(SPECIALISTS),
        latency_by_key=dict.fromkeys(SPECIALISTS, 0.0),
    )
    return build_synth_inputs(ctx, fuse_panel(panel), panel, None, product, now=now)


def _facts(ctx: dict, product: object, now: datetime) -> mech_directive.CalendarFacts:
    return _inputs(ctx, product, now).calendar_facts


def _quote(expiration: date | datetime, root: str, open_interest: int, volume: int) -> LedgerQuote:
    return LedgerQuote(
        expiration=expiration,
        root=root,
        is_call=True,
        strike=3600.0,
        gamma=0.01,
        open_interest=open_interest,
        volume=volume,
        gex_vol=5.0,
    )


def _ledger_ctx(
    quotes: tuple[LedgerQuote, ...], *, oi_coverage: float | None, now: datetime
) -> dict:
    ledger = build_expiration_ledger(quotes, evaluation_date=now, oi_coverage=oi_coverage)
    baseline = [BaselineSession(date(2026, 8, day), 400, 2.0) for day in range(1, 13)]
    payload = ledger_payload(derive_front_context(ledger, baseline=baseline, now=now))
    return {"options": {"expiration_ledger": payload}}


# A weekly expiring the next day, and the OGV6 monthly holding nine tenths of the OI.
_OG2_SETTLES = _at(2026, 9, 11, 17, 30)
_GC_QUOTES = (
    _quote(_OG2_SETTLES, "OG2", open_interest=100, volume=500),
    _quote(_at(2026, 9, 24, 17, 30), "OG", open_interest=900, volume=300),
)


@pytest.mark.small
@pytest.mark.parametrize("round_trip", [False, True], ids=["in_memory", "jsonb_round_trip"])
def test_calendar_facts_are_bound_into_synth_inputs(round_trip: bool) -> None:
    ctx = _ledger_ctx(_GC_QUOTES, oi_coverage=0.9, now=_THURSDAY)
    if round_trip:
        ctx = json.loads(json.dumps(ctx, default=str))
    facts = _facts(ctx, GC, _THURSDAY)
    assert facts.holiday_semantics == "none_scheduled"
    assert facts.cash_close_et == time(16, 0)
    assert (facts.weekday, facts.session) == ("THURSDAY", "NEW_YORK")
    assert (facts.front_expiration, facts.front_dte) == (date(2026, 9, 11), 1)
    assert (facts.front_root, facts.front_settles_utc) == ("OG2", _OG2_SETTLES)
    assert (facts.front_volume_ratio, facts.front_rank, facts.baseline_sessions) == (1.25, 1, 12)
    assert (facts.front_abs_gex_vol_ratio, facts.gamma_ratio_unavailable_reason) == (2.5, None)
    assert facts.largest == mech_directive.LargestBlockFacts(date(2026, 9, 24), 0.9, True)
    assert facts.next_monthly_termination_dte == 14


@pytest.mark.small
@pytest.mark.parametrize(
    ("now", "semantics", "holiday_reason", "clock_reason"),
    [
        (_at(2028, 3, 15, 15), "unknown", "calendar_horizon_exceeded", "calendar_horizon_exceeded"),
        (_at(2026, 11, 27, 15), "early_close", None, "early_close_time_unknown"),
        (_at(2026, 9, 7, 15), "full_closure", None, "full_closure"),
        (_at(2026, 9, 12, 15), "none_scheduled", None, "weekend"),
    ],
    ids=["past_horizon", "early_close", "full_closure", "weekend"],
)
def test_clock_facts_are_none_off_an_ordinary_weekday(
    now: datetime, semantics: str, holiday_reason: str | None, clock_reason: str
) -> None:
    facts = _facts({}, ES, now)
    assert (facts.holiday_semantics, facts.holiday_unavailable_reason) == (semantics, holiday_reason)
    assert (facts.cash_close_et, facts.index_options_close_et) == (None, None)
    assert facts.clock_unavailable_reason == clock_reason


@pytest.mark.small
def test_a_holiday_name_without_semantics_is_unknown_not_an_ordinary_day(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delitem(market_holidays.HOLIDAY_SEMANTICS, "Labor Day")
    facts = _facts({}, ES, _at(2026, 9, 7, 15))
    assert (facts.holiday_semantics, facts.holiday_unavailable_reason) == (
        "unknown",
        "holiday_semantics_unknown",
    )
    assert (facts.cash_close_et, facts.clock_unavailable_reason) == (None, "holiday_semantics_unknown")


@pytest.mark.small
def test_cash_close_and_options_close_are_separate_fields() -> None:
    facts = _facts({}, ES, _THURSDAY)
    assert (facts.cash_close_et, facts.index_options_close_et) == (time(16, 0), time(16, 15))

    options_moved = SimpleNamespace(
        market_hours=ES.market_hours,
        options=dataclasses.replace(ES.options, session_close_et=time(15, 0)),
        calendar=ES.calendar,
    )
    facts = _facts({}, options_moved, _THURSDAY)
    assert (facts.cash_close_et, facts.index_options_close_et) == (time(16, 0), time(15, 0))

    cash_moved = SimpleNamespace(
        market_hours=dataclasses.replace(ES.market_hours, cash_session=(time(9, 30), time(15, 45))),
        options=ES.options,
        calendar=ES.calendar,
    )
    facts = _facts({}, cash_moved, _THURSDAY)
    assert (facts.cash_close_et, facts.index_options_close_et) == (time(15, 45), time(16, 15))


@pytest.mark.small
def test_missing_ledger_nulls_expiration_facts_and_keeps_calendar_facts() -> None:
    facts = _facts({}, GC, _THURSDAY)
    missing = "expiration_ledger_missing"
    assert (facts.front_expiration, facts.front_unavailable_reason) == (None, missing)
    assert (facts.front_volume_ratio, facts.baseline_unavailable_reason) == (None, missing)
    assert facts.gamma_ratio_unavailable_reason == missing
    assert (facts.largest, facts.largest_unavailable_reason) == (None, missing)
    assert facts.holiday_semantics == "none_scheduled"
    assert facts.cash_close_et == time(16, 0)


@pytest.mark.small
def test_an_empty_chain_names_its_own_reasons_not_a_missing_ledger() -> None:
    facts = _facts(_ledger_ctx((), oi_coverage=0.9, now=_THURSDAY), GC, _THURSDAY)
    assert (facts.front_expiration, facts.front_unavailable_reason) == (None, "no_front_expiration")
    reasons = (facts.baseline_unavailable_reason, facts.gamma_ratio_unavailable_reason)
    assert reasons == ("front_context_missing", "front_context_missing")
    assert facts.largest_unavailable_reason == "no_dte1_block_with_open_interest"


@pytest.mark.small
def test_a_settled_front_keeps_its_volume_ratio_and_names_why_gamma_is_gone() -> None:
    after_settle = _at(2026, 9, 11, 18)
    facts = _facts(_ledger_ctx(_GC_QUOTES, oi_coverage=0.9, now=after_settle), GC, after_settle)
    assert (facts.front_dte, facts.front_volume_ratio, facts.baseline_unavailable_reason) == (
        0,
        1.25,
        None,
    )
    assert (facts.front_abs_gex_vol_ratio, facts.gamma_ratio_unavailable_reason) == (None, "settled")


@pytest.mark.small
def test_gc_index_options_close_is_none_with_a_reason() -> None:
    facts = _facts({}, GC, _THURSDAY)
    assert facts.index_options_close_et is None
    assert facts.index_options_close_unavailable_reason == "no_index_options"
    assert facts.cash_close_et == time(16, 0)


@pytest.mark.small
def test_gated_oi_leaves_no_largest_group_at_all() -> None:
    facts = _facts(_ledger_ctx(_GC_QUOTES, oi_coverage=0.05, now=_THURSDAY), GC, _THURSDAY)
    assert facts.largest is None
    reason = facts.largest_unavailable_reason
    assert (reason or "").startswith(OI_COVERAGE_BELOW_THRESHOLD_PREFIX), reason

    whole = {"expiration": date(2026, 9, 24), "oi_share": 0.9, "matches_rule": True}
    for name in whole:
        with pytest.raises(ValueError, match=name):
            mech_directive.LargestBlockFacts(**{**whole, name: None})


@pytest.mark.small
def test_a_largest_block_with_no_open_interest_share_is_withheld_whole() -> None:
    no_oi = (
        _quote(_OG2_SETTLES, "OG2", open_interest=0, volume=500),
        _quote(_at(2026, 9, 24, 17, 30), "OG", open_interest=0, volume=300),
    )
    facts = _facts(_ledger_ctx(no_oi, oi_coverage=0.9, now=_THURSDAY), GC, _THURSDAY)
    assert (facts.largest, facts.largest_unavailable_reason) == (None, "largest_oi_share_unavailable")


@pytest.mark.small
@pytest.mark.parametrize(("key", "value"), [("matches_rule", None), ("expiration_date", "not-a-date")])
def test_a_malformed_largest_block_is_a_reason_not_a_crash(key: str, value: object) -> None:
    ctx = _ledger_ctx(_GC_QUOTES, oi_coverage=0.9, now=_THURSDAY)
    ctx["options"]["expiration_ledger"]["largest"][key] = value
    facts = _facts(ctx, GC, _THURSDAY)
    assert (facts.largest, facts.largest_unavailable_reason) == (None, "largest_block_malformed")


@pytest.mark.small
def test_no_dte1_block_and_gated_oi_give_different_reasons() -> None:
    zero_dte_only = (_quote(date(2026, 9, 10), "OG1", open_interest=100, volume=500),)
    no_dte1 = _facts(_ledger_ctx(zero_dte_only, oi_coverage=0.9, now=_THURSDAY), GC, _THURSDAY)
    gated = _facts(_ledger_ctx(_GC_QUOTES, oi_coverage=0.05, now=_THURSDAY), GC, _THURSDAY)
    assert (no_dte1.largest, gated.largest) == (None, None)
    reasons = (no_dte1.largest_unavailable_reason, gated.largest_unavailable_reason)
    assert None not in reasons
    assert reasons[0] != reasons[1], reasons


@pytest.mark.small
def test_front_dte_counts_from_the_date_the_ledger_gates_on() -> None:
    # 22:00 ET on the Thursday is already Friday in UTC, the ledger's evaluation date.
    evening = _at(2026, 9, 11, 2)
    facts = _facts(_ledger_ctx(_GC_QUOTES, oi_coverage=0.9, now=evening), GC, evening)
    assert (facts.front_dte, facts.weekday) == (0, "THURSDAY")


@pytest.mark.small
@pytest.mark.parametrize(
    ("product", "now", "reason"),
    [
        (GC, _at(2027, 12, 29, 15), "calendar_horizon_exceeded"),
        (ES, _THURSDAY, "no_monthly_option_termination_rule"),
    ],
    ids=["gc_past_horizon", "es_has_no_rule"],
)
def test_monthly_termination_dte_is_none_with_a_reason(
    product: object, now: datetime, reason: str
) -> None:
    facts = _facts({}, product, now)
    assert facts.next_monthly_termination_dte is None
    assert facts.next_monthly_termination_unavailable_reason == reason


_BARE_GC = SimpleNamespace(market_hours=GC.market_hours, calendar=GC.calendar)


@pytest.mark.small
@pytest.mark.parametrize(
    ("product", "now", "product_id", "as_of_et"),
    [
        (GC, _THURSDAY, "GC", time(10, 0)),
        (ES, _at(2026, 11, 12, 15), "ES", time(10, 0)),
        (_BARE_GC, _THURSDAY, None, time(10, 0)),
    ],
    ids=["gc_daylight_time", "es_standard_time", "bare_product"],
)
def test_the_product_and_the_eastern_wall_clock_are_bound(
    product: object, now: datetime, product_id: str | None, as_of_et: time
) -> None:
    facts = _facts({}, product, now)
    assert (facts.product_id, facts.as_of_et) == (product_id, as_of_et)


# P21, 2026-09-08: every GC snapshot from 04:30Z to 13:30Z read no open interest and no
# volume, so the engine measured no coverage at all.
_P21_SESSION = _at(2026, 9, 8, 10)
_P21_QUOTES = tuple(
    dataclasses.replace(quote, open_interest=0, volume=0, gex_vol=0.0) for quote in _GC_QUOTES
)


@pytest.mark.small
@pytest.mark.parametrize(
    ("quotes", "oi_coverage", "renders"),
    [(_P21_QUOTES, None, False), (_GC_QUOTES, 0.05, False), (_GC_QUOTES, 0.9, True)],
    ids=["p21_session", "gated_coverage", "healthy_control"],
)
def test_block_line_absent_when_there_is_no_largest_group(
    quotes: tuple[LedgerQuote, ...], oi_coverage: float | None, renders: bool
) -> None:
    ctx = _ledger_ctx(quotes, oi_coverage=oi_coverage, now=_P21_SESSION)
    inputs = _inputs(ctx, GC, _P21_SESSION)
    params = mech_directive.SynthParams(tick_size=0.10, level_grid=2.0)
    digest = mech_directive.synthesize_directive(inputs, params, None).digest_text
    labels = [line.split(":", 1)[0] for line in digest.splitlines()]
    assert ("BLOCK" in labels) is renders, labels


# The CBOE parse stamps a date-only expiry as midnight UTC (cboe_feed.py, expiry_dt).
_MIDNIGHT_QUOTES = (
    _quote(_at(2026, 9, 10, 0), "SPXW", open_interest=0, volume=900),
    _quote(_at(2026, 9, 11, 0), "SPXW", open_interest=5000, volume=300),
    _quote(_at(2026, 9, 15, 0), "SPXW", open_interest=20000, volume=200),
)


def _expiry_line(ctx: dict, product: object, now: datetime) -> str:
    inputs = _inputs(ctx, product, now)
    params = mech_directive.SynthParams(tick_size=0.25, level_grid=5.0)
    digest = mech_directive.synthesize_directive(inputs, params, None).digest_text
    return next(line for line in digest.splitlines() if line.startswith("EXPIRY:"))


@pytest.mark.small
def test_a_midnight_stamped_expiry_is_not_a_settle_time() -> None:
    ctx = _ledger_ctx(_MIDNIGHT_QUOTES, oi_coverage=0.9, now=_THURSDAY)
    facts = _facts(ctx, ES, _THURSDAY)
    assert (facts.front_dte, facts.front_settles_utc) == (0, None)
    assert (facts.front_abs_gex_vol_ratio, facts.gamma_ratio_unavailable_reason) == (2.5, None)
    line = _expiry_line(ctx, ES, _THURSDAY)
    assert "settled" not in line, line
    assert not re.search(r"\d\d:\d\d", line), line


@pytest.mark.small
@pytest.mark.parametrize(
    ("brief_at", "stale"),
    [(_at(2026, 9, 10, 19, 45), False), (_at(2026, 9, 11, 0, 30), True)],
    ids=["same_session", "after_the_session_date_rolled"],
)
def test_a_front_context_from_an_earlier_session_date_is_withheld(
    brief_at: datetime, stale: bool
) -> None:
    last_poll = _at(2026, 9, 10, 19, 25)
    ctx = _ledger_ctx(_MIDNIGHT_QUOTES, oi_coverage=0.9, now=last_poll)
    facts = _facts(ctx, NQ, brief_at)
    reason = "front_context_stale" if stale else None
    assert (facts.front_dte, facts.front_volume_ratio) == ((None, None) if stale else (0, 2.25))
    assert facts.front_unavailable_reason == reason
    assert facts.baseline_unavailable_reason == reason
    assert facts.gamma_ratio_unavailable_reason == reason
    assert "(-" not in _expiry_line(ctx, NQ, brief_at)


@pytest.mark.small
@pytest.mark.parametrize(
    ("brief_at", "stale"),
    [(_at(2026, 9, 23, 23, 45), False), (_at(2026, 9, 24, 0, 0), True)],
    ids=["same_utc_date", "after_the_utc_date_rolled"],
)
def test_a_stale_ledger_withholds_its_largest_block_too(brief_at: datetime, stale: bool) -> None:
    quotes = (
        _quote(_at(2026, 9, 24, 17, 30), "OG", open_interest=900, volume=300),
        _quote(_at(2026, 10, 27, 17, 30), "OG", open_interest=100, volume=50),
    )
    ctx = _ledger_ctx(quotes, oi_coverage=0.9, now=_at(2026, 9, 23, 23, 30))
    inputs = _inputs(ctx, GC, brief_at)
    facts = inputs.calendar_facts
    got = (facts.largest is None, facts.largest_unavailable_reason)
    expected = (stale, "front_context_stale" if stale else None)
    assert got == expected, f"GC polled 23:30Z, read {brief_at.isoformat()}: {facts.largest}"
    assert (facts.front_settles_utc is None) is stale, (
        f"GC polled 23:30Z, read {brief_at.isoformat()}: settles {facts.front_settles_utc}"
    )
    params = mech_directive.SynthParams(tick_size=0.10, level_grid=2.0)
    digest = mech_directive.synthesize_directive(inputs, params, None).digest_text
    labels = [line.split(":", 1)[0] for line in digest.splitlines()]
    assert ("BLOCK" in labels) is not stale, labels


@pytest.mark.small
@pytest.mark.parametrize(
    ("brief_at", "gamma"),
    [
        (_at(2026, 9, 11, 17, 20), (2.5, None)),
        (_OG2_SETTLES, (None, "settled")),
        (_at(2026, 9, 11, 18), (None, "settled")),
    ],
    ids=["before_the_settle", "at_the_settle", "after_the_settle"],
)
def test_settled_is_decided_again_at_the_brief_clock(
    brief_at: datetime, gamma: tuple[float | None, str | None]
) -> None:
    ctx = _ledger_ctx(_GC_QUOTES, oi_coverage=0.9, now=_at(2026, 9, 11, 17, 15))
    facts = _facts(ctx, GC, brief_at)
    got = (
        facts.front_volume_ratio,
        facts.front_abs_gex_vol_ratio,
        facts.gamma_ratio_unavailable_reason,
    )
    assert got == (1.25, *gamma), f"GC front polled 17:15Z, read at {brief_at.isoformat()}"


@pytest.mark.small
def test_a_read_after_the_settle_keeps_a_reason_the_poll_already_gave() -> None:
    polled_at = _at(2026, 9, 11, 17, 15)
    ledger = build_expiration_ledger(_GC_QUOTES, evaluation_date=polled_at, oi_coverage=0.9)
    front = derive_front_context(ledger, baseline=[], now=polled_at)
    ctx = {"options": {"expiration_ledger": ledger_payload(front)}}
    facts = _facts(ctx, GC, _at(2026, 9, 11, 18))
    got = (facts.front_abs_gex_vol_ratio, facts.gamma_ratio_unavailable_reason)
    assert got == (None, "baseline_sessions_below_floor_0"), "GC polled 17:15Z, read 18:00Z"


_DARK_OG2 = dataclasses.replace(
    _quote(_OG2_SETTLES, "OG2", open_interest=100, volume=0), gex_vol=0.0
)
_DARK_OG = dataclasses.replace(
    _quote(_at(2026, 9, 24, 17, 30), "OG", open_interest=900, volume=0), gex_vol=0.0
)


@pytest.mark.small
@pytest.mark.parametrize(
    ("quotes", "gex_norm", "poll_reason"),
    [
        (_GC_QUOTES, 0.0, "gamma_median_not_positive"),
        ((_DARK_OG2, _GC_QUOTES[1]), 2.0, "front_volume_zero"),
        ((_DARK_OG2, _DARK_OG), 2.0, "chain_volume_zero"),
    ],
    ids=["gamma_median_not_positive", "front_volume_zero", "chain_volume_zero"],
)
def test_a_read_after_the_settle_says_settled_over_a_reason_ranked_below_it(
    quotes: tuple[LedgerQuote, ...], gex_norm: float, poll_reason: str
) -> None:
    polled_at = _at(2026, 9, 11, 17, 15)
    ledger = build_expiration_ledger(quotes, evaluation_date=polled_at, oi_coverage=0.9)
    baseline = [BaselineSession(date(2026, 8, day), 400, gex_norm) for day in range(1, 13)]
    derived = derive_front_context(ledger, baseline=baseline, now=polled_at)
    assert derived.front.gamma_ratio_unavailable_reason == poll_reason, "arrange"
    ctx = {"options": {"expiration_ledger": ledger_payload(derived)}}
    facts = _facts(ctx, GC, _at(2026, 9, 11, 18))
    got = (facts.front_abs_gex_vol_ratio, facts.gamma_ratio_unavailable_reason)
    assert got == (None, "settled"), f"GC polled 17:15Z with {poll_reason}, read 18:00Z"


_EARLY_CLOSE_QUOTES = (_quote(_at(2026, 11, 27, 0), "NDXP", open_interest=0, volume=900),)
_NO_CASH_SESSION = SimpleNamespace(
    market_hours=dataclasses.replace(NQ.market_hours, cash_session=None),
    calendar=NQ.calendar,
)


@pytest.mark.small
@pytest.mark.parametrize(
    ("quotes", "polled_at", "brief_at", "product", "gamma"),
    [
        pytest.param(
            _MIDNIGHT_QUOTES,
            _at(2026, 9, 10, 19, 30),
            _at(2026, 9, 10, 19, 59),
            NQ,
            (2.5, None),
            id="before_the_cash_close",
        ),
        pytest.param(
            _MIDNIGHT_QUOTES,
            _at(2026, 9, 10, 19, 30),
            _at(2026, 9, 10, 20),
            NQ,
            (None, "settled"),
            id="at_the_cash_close",
        ),
        pytest.param(
            _MIDNIGHT_QUOTES,
            _at(2026, 9, 10, 20, 25),
            _at(2026, 9, 10, 22),
            NQ,
            (None, "settled"),
            id="after_the_cash_close",
        ),
        pytest.param(
            _MIDNIGHT_QUOTES[1:],
            _at(2026, 9, 11, 0, 15),
            _at(2026, 9, 11, 0, 30),
            NQ,
            (2.5, None),
            id="next_utc_date_before_its_own_close",
        ),
        pytest.param(
            _EARLY_CLOSE_QUOTES,
            _at(2026, 11, 27, 21),
            _at(2026, 11, 27, 23),
            NQ,
            (None, "settled"),
            id="early_close_day_after_the_regular_close",
        ),
        pytest.param(
            _MIDNIGHT_QUOTES,
            _at(2026, 9, 10, 20, 25),
            _at(2026, 9, 10, 22),
            _NO_CASH_SESSION,
            (2.5, None),
            id="product_without_a_cash_session",
        ),
        pytest.param(
            (_quote(_at(2026, 11, 12, 0), "NDXP", open_interest=0, volume=900),),
            _at(2026, 11, 12, 19, 30),
            _at(2026, 11, 12, 20, 30),
            NQ,
            (2.5, None),
            id="standard_time_before_the_cash_close",
        ),
    ],
)
def test_a_front_with_no_settle_stamp_has_settled_by_the_cash_close(
    quotes: tuple[LedgerQuote, ...],
    polled_at: datetime,
    brief_at: datetime,
    product: object,
    gamma: tuple[float | None, str | None],
) -> None:
    ctx = _ledger_ctx(quotes, oi_coverage=0.9, now=polled_at)
    facts = _facts(ctx, product, brief_at)
    got = (facts.front_abs_gex_vol_ratio, facts.gamma_ratio_unavailable_reason)
    assert got == gamma, f"front {facts.front_expiration} read at {brief_at.isoformat()}"


@pytest.mark.small
@pytest.mark.parametrize(
    ("signs", "expected"),
    [
        ({"5m": -1}, ("5m",)),
        ({"1h": -1}, ("1h",)),
        ({"1h": -1, "5m": -1}, ("5m", "1h")),
        ({"4h": -1, "8h": -1}, ()),
        ({"5m": 1}, ()),
    ],
    ids=["5m", "1h", "window_order", "4h_8h_excluded", "same_sign"],
)
def test_a_below_floor_delta_divergence_is_published_in_window_order(
    signs: dict[str, int], expected: tuple[str, ...]
) -> None:
    timeframes = {
        name: {
            "delta": reward.REWARD_DELTA_FLOOR[name] * 0.5,
            "returns_points": sign * (reward.REWARD_RETURNS_FLOOR_POINTS[name] + 1),
            "window_fill_pct": 0.9,
        }
        for name, sign in signs.items()
    }
    inputs = _inputs({"delta": {"timeframes": timeframes}}, GC, _THURSDAY)
    got = inputs.delta_divergent_timeframes
    assert got == expected, f"rows {signs} published {got}"

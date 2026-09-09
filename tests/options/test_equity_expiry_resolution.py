"""B3 — ES/NQ option expiry resolution for UOA seeder replay (DRAFT date rules).

Frozen-date proofs for ``EquityIndexOptionSymbology.resolve_expiry_datetime``:
monthly third-Friday with holiday walk-back (Juneteenth), EW{n}/QN{n} nth-Friday
weeklies, EW end-of-month (last business day), E{w}{A-D} dailies (A=Mon…D=Thu),
the GC decade year rule, and the single 15:00 America/Chicago walltime
(DST-aware: 20:00 UTC in July/CDT, 21:00 UTC in January/CST). GC's resolver is
pinned unchanged (12:30 CT, UNADJUSTED third Friday) in the same file.

The date rules are the operator-approved DRAFTS (2026-07-11): the empirical
soak-lock against a live discovery reply is a deferred market-open operator
step (OPERATOR-TODO §B) — these tests are the offline gate.
"""

from __future__ import annotations

from datetime import date, datetime, timezone

import pytest

from booksmart.products import get_product
from booksmart.products.base import EquityIndexOptionSymbology, GCOptionSymbology

_AS_OF = date(2026, 7, 11)


def _resolve(product: str, symbol: str, as_of: date = _AS_OF) -> datetime:
    sym = get_product(product).options.uoa_source.symbology
    parsed = sym.parse(symbol)
    assert parsed is not None, f"{symbol} must parse under the {product} grammar"
    return sym.resolve_expiry_datetime(symbol, parsed, as_of=as_of)


def test_es_monthly_serial_third_friday():
    # July 2026 third Friday = 2026-07-17; 15:00 America/Chicago (CDT) = 20:00 UTC.
    assert _resolve("ES", "ESN6 C7500") == datetime(2026, 7, 17, 20, 0, tzinfo=timezone.utc)


def test_es_monthly_juneteenth_walk_back():
    # June 2026 third Friday = 06-19 = Juneteenth → prior business day 06-18.
    # (GC's unadjusted get_third_friday would say 06-19 — the equity resolver
    # must NOT inherit it.)
    assert _resolve("ES", "ESM6 C6000") == datetime(2026, 6, 18, 20, 0, tzinfo=timezone.utc)


def test_es_weekly_nth_friday():
    # EW2 = 2nd Friday of July 2026 = 07-10.
    assert _resolve("ES", "EW2N6 C10100") == datetime(2026, 7, 10, 20, 0, tzinfo=timezone.utc)


def test_es_weekly_holiday_walk_back():
    # 1st Friday of July 2026 = 07-03 = observed Independence Day → 07-02 (Thu).
    assert _resolve("ES", "EW1N6 C6300") == datetime(2026, 7, 2, 20, 0, tzinfo=timezone.utc)


def test_es_eom_last_business_day():
    # EW (no week digit) = end-of-month: last business day of July 2026 = 07-31 (Fri).
    assert _resolve("ES", "EWN6 C6300") == datetime(2026, 7, 31, 20, 0, tzinfo=timezone.utc)


def test_es_daily_first_monday():
    # E1A = week-1 Monday daily: 1st Monday of July 2026 = 07-06.
    assert _resolve("ES", "E1AN6 C4400") == datetime(2026, 7, 6, 20, 0, tzinfo=timezone.utc)


def test_nq_weekly_nth_friday():
    assert _resolve("NQ", "QN2N6 C20500") == datetime(2026, 7, 10, 20, 0, tzinfo=timezone.utc)


def test_january_walltime_is_cst():
    # ESF7 = January 2027 serial monthly: 3rd Friday 2027-01-15; 15:00 CST = 21:00 UTC.
    assert _resolve("ES", "ESF7 C7500") == datetime(2027, 1, 15, 21, 0, tzinfo=timezone.utc)


def test_decade_rule_keeps_recent_past_symbol_in_current_decade():
    # as_of 2026-07-11, year digit 6 → 2026 even though June already expired (a
    # replayed symbol is never more than months stale).
    assert _resolve("ES", "ESM6 C6000").year == 2026


def test_explicit_walltime_kwargs_override_ctor_defaults():
    sym = get_product("ES").options.uoa_source.symbology
    parsed = sym.parse("ESN6 C7500")
    resolved = sym.resolve_expiry_datetime(
        "ESN6 C7500", parsed, local_time="08:30", tz_name="America/Chicago", as_of=_AS_OF
    )
    assert resolved == datetime(2026, 7, 17, 13, 30, tzinfo=timezone.utc)


def test_bare_symbology_without_calendar_raises_loudly():
    sym = EquityIndexOptionSymbology(monthly_roots=("ES",), weekly_roots=("EW1",))
    parsed = sym.parse("ESN6 C7500")
    with pytest.raises(ValueError, match="calendar"):
        sym.resolve_expiry_datetime("ESN6 C7500", parsed, as_of=_AS_OF)


def test_gc_resolver_unchanged():
    # GC keeps 12:30 CT, untouched by step 1. The third Friday is replaced by
    # the OG termination rule, so the byte-identity pin now stands on
    # calculate_option_expiry("M", 2026); the Juneteenth clause retires with it.
    gc = GCOptionSymbology()
    parsed = {
        "month": 6,
        "year_digit": 6,
        "option_type": "CALL",
        "strike": 2000.0,
        "is_weekly": False,
        "week": None,
    }
    resolved = gc.resolve_expiry_datetime("OGM6 C2000", parsed, as_of=date(2026, 6, 15))
    assert resolved == datetime(2026, 5, 26, 17, 30, tzinfo=timezone.utc)

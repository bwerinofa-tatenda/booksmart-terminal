"""GC monthly option discovery - the OG candidate walk.

Root cause and evidence: ``docs/gex-ladder-dark-buckets-2026-08-24.md``.

Every assertion here fails on the pre-fix tree. There
``_candidate_option_contracts`` derives its two monthly OG codes from the
RESOLVED FUTURES contract and walks only the GC active-month chain
(Feb/Apr/Jun/Aug/Oct/Dec), so with GCZ6 active on 2026-08-24 it emits
``["OGZ6", "OGG7"]``. Those terminate 2026-11-24 and 2027-01-26, DTE 92 and
155 against ``max_days_to_expiry`` 75, so every monthly instrument is pruned,
no quote survives ``monthly = not q.is_weekly``, and the engine omits the
MONTHLY bucket entirely - which the GEX LADDER renders as an em dash.

The two termination dates asserted below are measured, not derived: of the 58
GC option expiries this system has ever ingested, 2026-07-28 carried 882
snapshots (OGQ6) and 2026-09-24 carried 371 (OGV6).
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace

from booksmart.core.contract_calendar import GCContractCalendar
from booksmart.options.feeds import nats_options_feed as feed_mod
from booksmart.options.feeds.config import RithmicOptionsConfig
from booksmart.options.feeds.factory import _create_nats_options_feed
from booksmart.options.feeds.nats_options_feed import NatsOptionsFeed
from booksmart.products.base import GCOptionSymbology
from booksmart.products.gc import GC


class _FrozenDate(date):
    @classmethod
    def today(cls):
        return date(2026, 8, 24)


def test_og_termination_matches_the_ingested_expiries():
    """The 4th-last-business-day rule reproduces both stored monthly chains."""
    cal = GCContractCalendar()
    assert cal.calculate_option_expiry("Q", 2026) == date(2026, 7, 28)
    assert cal.calculate_option_expiry("V", 2026) == date(2026, 9, 24)


def test_og_termination_walks_back_off_a_friday():
    """OGV6: Sept 2026's 4th-last business day is a Friday, so it walks back."""
    cal = GCContractCalendar()
    assert cal._nth_last_business_day(date(2026, 9, 30), 4) == date(2026, 9, 25)
    assert date(2026, 9, 25).weekday() == 4
    assert cal.calculate_option_expiry("V", 2026) == date(2026, 9, 24)


def test_og_termination_walks_back_off_a_holiday():
    """OGZ7: Wed 2027-11-24 is the day before Thanksgiving, so it walks back."""
    cal = GCContractCalendar()
    assert cal._nth_last_business_day(date(2027, 11, 30), 4) == date(2027, 11, 24)
    assert cal.calculate_option_expiry("Z", 2027) == date(2027, 11, 23)
    # OGF6: the walk-back off Fri 2025-12-26 lands on Christmas Day, so it
    # keeps stepping until it reaches a business day.
    assert cal._nth_last_business_day(date(2025, 12, 31), 4) == date(2025, 12, 26)
    assert cal.calculate_option_expiry("F", 2026) == date(2025, 12, 24)


def test_og_termination_is_not_the_futures_last_trade_date():
    """The option rule is the 4th-last business day, the futures rule the 3rd.

    Reusing ``calculate_expiry`` here would be wrong by exactly one business
    day. ``resolve_option_expiration`` agrees with the option rule by
    delegation, so it pins the same date rather than the third Friday of the
    CONTRACT month, which would be wrong by 22 days for OGV6.
    """
    from booksmart.options.feeds.config import resolve_option_expiration

    cal = GCContractCalendar()
    assert cal.calculate_expiry("Z", 2026) == date(2026, 11, 25)
    assert cal.calculate_option_expiry("Z", 2026) == date(2026, 11, 24)
    assert resolve_option_expiration(
        10, 6, as_of=date(2026, 8, 24)
    ) == cal.calculate_option_expiry("V", 2026)
    assert cal.calculate_option_expiry("V", 2026) == date(2026, 9, 24)


def test_gc_walk_reaches_the_serial_month():
    """September is a SERIAL month, so no GCU6 future exists to derive OGU6 from.

    The walk is over calendar months and their OG terminations, never over the
    GC futures chain - the same lesson ``EquityIndexOptionSymbology`` records
    for the ES serials.
    """
    sym = GCOptionSymbology()
    assert 9 not in GCContractCalendar.GC_CONTRACT_MONTHS
    assert sym.candidate_monthly_contracts(GC.calendar, date(2026, 8, 24)) == [
        "OGU6",
        "OGV6",
    ]


def test_gc_walk_advances_past_a_termination():
    """OGU6 stays a candidate through its termination day and drops the next."""
    sym = GCOptionSymbology()
    cal = GC.calendar
    assert cal.calculate_option_expiry("U", 2026) == date(2026, 8, 26)
    assert sym.candidate_monthly_contracts(cal, date(2026, 8, 26)) == ["OGU6", "OGV6"]
    assert sym.candidate_monthly_contracts(cal, date(2026, 8, 27)) == ["OGV6", "OGX6"]


def test_feed_asks_for_near_dated_chains_with_gcz6_active(monkeypatch):
    """The operator's symptom, at the seam that produced it.

    Pre-fix this returns ``["OGZ6", "OGG7"]``: the December future is the
    active contract, and the derivation follows the future rather than the
    option calendar.
    """
    monkeypatch.setattr(feed_mod, "date", _FrozenDate)
    monkeypatch.setenv("RITHMIC_OPTIONS_UNDERLYING_CONTRACT", "GCZ6")
    feed = NatsOptionsFeed(
        config=RithmicOptionsConfig(), symbology=GCOptionSymbology()
    )
    assert feed._resolve_underlying_contract() == "GCZ6"
    assert feed._candidate_option_contracts() == ["OGU6", "OGV6"]


def test_factory_hands_the_gc_feed_a_symbology(monkeypatch):
    """The wire the hook needs, and it was missing.

    ``_create_nats_options_feed`` built the GC feed with no ``symbology``, so
    ``self._symbology`` was ``None`` and the ``getattr`` hook at
    ``nats_options_feed.py:1108`` found nothing however the symbology class was
    written. Measured pre-fix: ``feed._symbology is None``.
    """
    monkeypatch.setattr(feed_mod, "date", _FrozenDate)
    monkeypatch.setenv("RITHMIC_OPTIONS_UNDERLYING_CONTRACT", "GCZ6")
    feed = _create_nats_options_feed(SimpleNamespace(spot_stale_seconds=300.0))
    assert isinstance(feed._symbology, GCOptionSymbology)
    assert feed._candidate_option_contracts() == ["OGU6", "OGV6"]


def test_factory_prefers_the_threaded_spec_symbology():
    """``main.py`` already resolves the arm; the rithmic branch dropped it.

    ``initialize_options_feed`` threads ``options_spec=_opt_arm``, and the CBOE
    branch and the UOA tap both use it. Only this branch ignored it, which is
    why GC's own ``GCOptionSymbology`` instance never reached its feed.
    """
    feed = _create_nats_options_feed(
        SimpleNamespace(spot_stale_seconds=300.0), options_spec=GC.options
    )
    assert feed._symbology is GC.options.symbology


def test_both_candidates_survive_the_dte_cut():
    """What actually relights the bucket: both codes are inside the 75-day cap.

    This is the assertion that ties the walk to the symptom. Pre-fix the two
    candidates sit at DTE 92 and 155, so ``_filter_discovered_options`` drops
    every monthly instrument and the MONTHLY bucket is omitted.
    """
    sym = GCOptionSymbology()
    cal = GC.calendar
    cfg = RithmicOptionsConfig()
    today = date(2026, 8, 24)
    dtes = [
        (
            cal.calculate_option_expiry(
                code[2], sym.resolve_year(int(code[3]), as_of=today)
            )
            - today
        ).days
        for code in sym.candidate_monthly_contracts(cal, today)
    ]
    assert dtes == [2, 31]
    assert all(0 <= dte <= cfg.max_days_to_expiry for dte in dtes)

"""The BOOK-1 failed-auction census on synthetic bars (tasks/book1-census-brief.md).

Loaded by path, following ``tests/scripts/test_score_week_capture.py``.
"""

from __future__ import annotations

import dataclasses
import importlib.util
import random
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest

from booksmart.products.registry import get_product
from booksmart.research.episode_outcomes import Bar, t3_distance

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "failed_auction_census.py"
_spec = importlib.util.spec_from_file_location("failed_auction_census", _SCRIPT)
assert _spec and _spec.loader
C = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = C
_spec.loader.exec_module(C)

ET = ZoneInfo("America/New_York")
UTC = timezone.utc
ES_HOURS = get_product("ES").market_hours
GC_HOURS = get_product("GC").market_hours
MINUTE = timedelta(minutes=1)


def _et(day: date, hh: int, mm: int = 0) -> datetime:
    return datetime.combine(day, time(hh, mm), tzinfo=ET).astimezone(UTC)


def _row(at, o, h, lo, c, instrument="ESZ6", volume=1.0, bid=1.0, ask=1.0):
    return C.MinuteRow(at, instrument, o, h, lo, c, volume, bid, ask)


def _bars(start: datetime, shapes, instrument="ESZ6"):
    """Consecutive minutes from ``start``; a shape is a close or an (o, h, l, c)."""
    out = []
    for n, shape in enumerate(shapes):
        o, h, lo, c = (shape,) * 4 if isinstance(shape, float) else shape
        out.append(_row(start + n * MINUTE, o, h, lo, c, instrument))
    return out


def _session(hours, day: date, instrument, price, *, start=None, end=None, skip=0):
    """A flat bar on every open minute of ``day``'s window, less the last ``skip``."""
    cursor = start or _et(day - timedelta(days=1), 18)
    stop = end or _et(day, 17)
    rows = []
    while cursor < stop:
        if hours.is_open(cursor):
            rows.append(_row(cursor, price, price, price, price, instrument))
        cursor += MINUTE
    return rows[: len(rows) - skip]


def _with(rows, at, o, h, lo, c):
    """``rows`` with the bar at ``at`` replaced by the given shape."""
    return [
        _row(r.at, o, h, lo, c, r.instrument) if r.at == at else r for r in rows
    ]


def _ref(price=100.0, kind="high", live_from=None, live_until=None, name="prior_day_high"):
    return C.Ref(
        name=name,
        price=price,
        kind=kind,
        live_from=live_from or datetime(2026, 1, 1, tzinfo=UTC),
        live_until=live_until or datetime(2027, 1, 1, tzinfo=UTC),
    )


def _probe(bars, ref, **overrides):
    kwargs = {
        "tick": 0.25,
        "penetration_ticks": 4,
        "window_bars": C.RECLAIM_WINDOW_BARS,
        "window_s": C.RECLAIM_WINDOW_S,
        "scan_bars": C.SCAN_BARS,
    }
    kwargs.update(overrides)
    return C.probe_events(bars, ref, **kwargs)


T0 = _et(date(2026, 9, 23), 10)
INSIDE = (99.0, 99.5, 98.5, 99.0)


# 1. Trading day


def test_a_bar_at_1759_et_is_that_day_and_one_at_1800_is_the_next():
    d = date(2026, 9, 15)
    assert C.trading_day(_et(d, 17, 59)) == d
    assert C.trading_day(_et(d, 18, 0)) == d + timedelta(days=1)


# 2. Contract


def test_the_higher_summed_volume_picks_the_contract_not_the_bar_count_or_name():
    many_small = [_row(T0 + n * MINUTE, 1, 1, 1, 1, "ESZ6", volume=10) for n in range(5)]
    few_large = [_row(T0 + n * MINUTE, 1, 1, 1, 1, "ESU6", volume=100) for n in range(2)]
    assert C.contract_for(many_small + few_large) == "ESU6"


def test_a_volume_tie_goes_to_the_higher_instrument_name():
    rows = [_row(T0, 1, 1, 1, 1, "ESU6", volume=50), _row(T0, 1, 1, 1, 1, "ESZ6", volume=50)]
    assert C.contract_for(rows) == "ESZ6"


# 3. Window bounds


def test_a_window_includes_a_bar_at_its_start_and_excludes_one_at_its_end():
    rows = _bars(T0, [1.0, 1.0, 1.0])
    kept = C.in_window(rows, T0, T0 + 2 * MINUTE)
    assert [r.at for r in kept] == [T0, T0 + MINUTE]


# 4. Overnight not live before 09:30


def _overnight_day(close_0929):
    d = date(2026, 9, 23)
    rows = _session(ES_HOURS, d, "ESZ6", 99.0, end=_et(d, 9, 30))
    rows = _with(rows, _et(d, 3), 99.0, 100.0, 99.0, 99.0)
    rows = _with(rows, _et(d, 9, 29), 99.0, 100.0, 99.0, close_0929)
    rows.append(_row(_et(d, 9, 30), 99.5, 100.5, 99.5, 99.75))
    refs = C.references(d, "ESZ6", C.group_by_day(rows), ES_HOURS, pit=False)
    probes = _probe(rows, refs["overnight_high"], penetration_ticks=C.GATE_TICKS["ES"])
    return refs["overnight_high"], probes


def test_an_overnight_probe_at_0930_from_a_close_inside_at_0929_is_an_event():
    ref, probes = _overnight_day(close_0929=99.75)
    assert ref.price == 100.0
    assert [(p.probe_at, p.failed) for p in probes] == [(_et(date(2026, 9, 23), 9, 30), True)]


def test_the_overnight_high_is_not_live_before_0930_so_a_0929_close_at_it_arms_nothing():
    # The 09:29 bar is inside the window that sets the high, so it can't probe
    # it; what the look-ahead guard decides is the state the 09:30 bar sees.
    ref, probes = _overnight_day(close_0929=100.0)
    assert ref.live_from == _et(date(2026, 9, 23), 9, 30)
    assert probes == []


# 5. Prior week


def test_the_prior_week_ignores_a_higher_high_this_week_and_two_weeks_back():
    rows = []
    for d in (date(2026, 9, 21) + timedelta(days=n) for n in range(5)):
        rows += _session(GC_HOURS, d, "GCZ6", 2000.0)
    rows = _with(rows, _et(date(2026, 9, 23), 12), 2000.0, 2150.0, 2000.0, 2000.0)
    rows.append(_row(_et(date(2026, 9, 28), 12), 2000, 2200.0, 2000, 2000, "GCZ6"))
    rows.append(_row(_et(date(2026, 9, 15), 12), 2000, 2300.0, 2000, 2000, "GCZ6"))
    refs = C.references(date(2026, 9, 30), "GCZ6", C.group_by_day(rows), GC_HOURS, pit=True)
    assert refs["prior_week_high"].price == 2150.0


def test_a_prior_week_missing_a_whole_session_is_none():
    rows = []
    for d in (date(2026, 9, 21) + timedelta(days=n) for n in range(4)):
        rows += _session(GC_HOURS, d, "GCZ6", 2000.0)
    refs = C.references(date(2026, 9, 30), "GCZ6", C.group_by_day(rows), GC_HOURS, pit=True)
    assert refs["prior_week_high"] is None


# 6. Coverage


def _prior_day_ref(rows, contract="GCZ6"):
    rows = rows + [_row(_et(date(2026, 9, 23), 10), 2000, 2000, 2000, 2000, contract)]
    refs = C.references(date(2026, 9, 23), contract, C.group_by_day(rows), GC_HOURS, pit=True)
    return refs["prior_day_high"]


def test_coverage_of_exactly_95_percent_gives_the_reference():
    rows = _session(GC_HOURS, date(2026, 9, 22), "GCZ6", 2000.0, skip=69)
    assert len(rows) == 1311
    assert _prior_day_ref(rows).price == 2000.0


def test_coverage_just_under_95_percent_gives_none():
    rows = _session(GC_HOURS, date(2026, 9, 22), "GCZ6", 2000.0, skip=70)
    assert _prior_day_ref(rows) is None


# 7. Same contract


def test_another_contracts_higher_high_never_sets_the_reference():
    rows = _session(GC_HOURS, date(2026, 9, 22), "GCZ6", 2000.0)
    rows.append(_row(_et(date(2026, 9, 22), 10), 2000, 2100.0, 2000, 2000, "GCQ6"))
    assert _prior_day_ref(rows).price == 2000.0


def test_a_window_with_no_bar_of_the_days_contract_is_none():
    rows = _session(GC_HOURS, date(2026, 9, 22), "GCQ6", 2000.0)
    assert _prior_day_ref(rows) is None


# 8 and 9. Penetration and the strict close


def test_a_bar_exactly_at_the_penetration_starts_a_probe_and_one_tick_short_does_not():
    at_gate = _bars(T0, [INSIDE, (99.0, 101.0, 99.0, 99.5)])
    short = _bars(T0, [INSIDE, (99.0, 100.75, 99.0, 99.5)])
    assert len(_probe(at_gate, _ref())) == 1
    assert _probe(short, _ref()) == []


def test_the_fractional_es_gate_is_met_by_a_bar_exactly_on_it():
    high = _bars(T0, [INSIDE, (99.0, 100.4, 99.0, 99.5)])
    low = _bars(T0, [(101.0, 101.5, 100.5, 101.0), (101.0, 101.0, 99.6, 100.5)])
    assert len(_probe(high, _ref(), penetration_ticks=1.6)) == 1
    assert len(_probe(low, _ref(kind="low"), penetration_ticks=1.6)) == 1


def test_the_fractional_gate_holds_where_float_subtraction_lands_just_short():
    # 5000.4 - 5000.0 is 0.39999999999964 in binary floating point.
    high = _bars(T0, [(4999.0, 4999.5, 4998.5, 4999.0), (4999.0, 5000.4, 4999.0, 4999.5)])
    low = _bars(T0, [(5001.0, 5001.5, 5000.5, 5001.0), (5001.0, 5001.0, 4999.6, 5000.5)])
    assert len(_probe(high, _ref(5000.0), penetration_ticks=1.6)) == 1
    assert len(_probe(low, _ref(5000.0, kind="low"), penetration_ticks=1.6)) == 1


def test_a_close_equal_to_the_reference_is_not_a_reclaim():
    bars = _bars(
        T0, [INSIDE, (99.0, 101.0, 99.0, 100.5), (100.5, 100.5, 100.0, 100.0), (100.0, 100.0, 99.5, 99.75)]
    )
    [probe] = _probe(bars, _ref())
    assert probe.bars_to_reclaim == 3
    assert probe.reclaim_at == T0 + 3 * MINUTE


# 10 and 11. The reclaim window


def test_a_reclaim_on_bar_3_fails_the_probe():
    bars = _bars(T0, [INSIDE, (99.0, 101.0, 99.0, 100.5), 100.5, 99.75])
    [probe] = _probe(bars, _ref())
    assert (probe.bars_to_reclaim, probe.failed) == (3, True)


def test_a_reclaim_on_bar_4_does_not_fail_the_probe():
    bars = _bars(T0, [INSIDE, (99.0, 101.0, 99.0, 100.5), 100.5, 100.5, 99.75])
    [probe] = _probe(bars, _ref())
    assert (probe.bars_to_reclaim, probe.failed) == (4, False)


def test_a_gap_putting_bar_3s_close_past_600_seconds_is_no_event():
    head = _bars(T0, [INSIDE, (99.0, 101.0, 99.0, 100.5), 100.5])
    late = [_row(T0 + 11 * MINUTE, 100.5, 100.5, 99.5, 99.75)]
    [probe] = _probe(head + late, _ref())
    assert (probe.bars_to_reclaim, probe.failed) == (3, False)


def test_a_bar_3_close_exactly_600_seconds_after_the_probe_is_an_event():
    head = _bars(T0, [INSIDE, (99.0, 101.0, 99.0, 100.5), 100.5])
    late = [_row(T0 + 10 * MINUTE, 100.5, 100.5, 99.5, 99.75)]
    [probe] = _probe(head + late, _ref())
    assert probe.failed is True


# 12. Live span


def test_no_probe_starts_before_the_reference_is_live():
    bars = _bars(T0, [INSIDE, (99.0, 101.0, 99.0, 99.5), INSIDE, INSIDE])
    assert _probe(bars, _ref(live_from=T0 + 2 * MINUTE)) == []


# 13. Fade side and delta


def test_a_high_reference_fades_short_and_a_low_one_long():
    up = _bars(T0, [INSIDE, (99.0, 101.0, 99.0, 99.5)])
    down = _bars(T0, [(101.0, 101.5, 100.5, 101.0), (101.0, 101.0, 99.0, 100.5)])
    assert [p.fade_side for p in _probe(up, _ref())] == ["SHORT"]
    assert [p.fade_side for p in _probe(down, _ref(kind="low"))] == ["LONG"]


def test_delta_is_positive_for_aggression_in_the_probes_direction():
    up = [
        _row(T0, *INSIDE),
        _row(T0 + MINUTE, 99.0, 101.0, 99.0, 99.5, bid=2.0, ask=7.0),
    ]
    down = [
        _row(T0, 101.0, 101.5, 100.5, 101.0),
        _row(T0 + MINUTE, 101.0, 101.0, 99.0, 100.5, bid=9.0, ask=4.0),
    ]
    assert _probe(up, _ref())[0].delta == 5.0
    assert _probe(down, _ref(kind="low"))[0].delta == 5.0


def test_a_bar_missing_a_volume_side_makes_the_delta_none():
    bars = [_row(T0, *INSIDE), _row(T0 + MINUTE, 99.0, 101.0, 99.0, 99.5, bid=None)]
    assert _probe(bars, _ref())[0].delta is None


# 21. Held outside


def test_after_a_probe_that_holds_outside_a_further_push_starts_nothing_until_a_close_inside():
    shapes = [
        INSIDE,
        (99.0, 101.0, 99.0, 100.5),
        (100.5, 101.0, 100.5, 100.75),
        (100.75, 102.0, 100.75, 101.5),
        101.0,
        101.0,
        (101.0, 101.0, 99.5, 99.5),
        (99.5, 101.0, 99.5, 99.75),
    ]
    probes = _probe(_bars(T0, shapes), _ref(), scan_bars=3)
    assert [(p.probe_at, p.bars_to_reclaim, p.failed) for p in probes] == [
        (T0 + MINUTE, None, False),
        (T0 + 7 * MINUTE, 1, True),
    ]


# 14 and 15. Joins


EVENT = T0 + 5 * MINUTE


def _signal(offset, side="SHORT", code="EP123", instrument="ESZ6:CME"):
    return C.Signal(instrument, side, code, EVENT + offset)


def test_a_signal_at_exactly_60_minutes_joins_and_one_a_second_later_does_not():
    on_edge = [_signal(timedelta(minutes=60))]
    past = [_signal(timedelta(minutes=60, seconds=1))]
    kw = {"contract": "ESZ6", "event_at": EVENT, "fade_side": "SHORT"}
    assert C.signal_join(on_edge, **kw) == (True, True, True)
    assert C.signal_join(past, **kw) == (False, False, False)


def test_a_signal_reads_fade_side_and_episode_code_separately():
    rows = [_signal(timedelta(minutes=1), side="LONG", code="090926LON1")]
    kw = {"contract": "ESZ6", "event_at": EVENT, "fade_side": "SHORT"}
    assert C.signal_join(rows, **kw) == (True, False, False)
    other = [_signal(timedelta(minutes=1), instrument="ESU6:CME")]
    assert C.signal_join(other, **kw) == (False, False, False)


def _finding(offset, degraded=False):
    return C.Finding("liquidity", "ESZ6:CME", "BREAKOUT", "LONG", degraded, EVENT + offset)


def test_a_liquidity_finding_at_exactly_the_event_does_not_join():
    assert C.liquidity_join([_finding(timedelta(0))], contract="ESZ6", event_at=EVENT) is None


def test_a_liquidity_finding_joins_up_to_60_minutes_and_not_a_second_later():
    edge = _finding(timedelta(minutes=60))
    past = _finding(timedelta(minutes=60, seconds=1))
    assert C.liquidity_join([edge], contract="ESZ6", event_at=EVENT) == edge
    assert C.liquidity_join([past], contract="ESZ6", event_at=EVENT) is None


def test_the_first_non_degraded_liquidity_finding_is_the_one_read():
    first = _finding(timedelta(minutes=2), degraded=True)
    second = _finding(timedelta(minutes=30))
    third = _finding(timedelta(minutes=40))
    joined = C.liquidity_join([third, first, second], contract="ESZ6", event_at=EVENT)
    assert joined == second


def _absorption(price, side="SELL", offset=timedelta(0)):
    return C.Absorption("ESZ6", T0 + offset, price, side)


def _defending(rows):
    return C.absorption_defending(
        rows,
        contract="ESZ6",
        fade_side="SHORT",
        ref_price=100.0,
        probe_at=T0,
        reclaim_at=T0 + 2 * MINUTE,
        tick=0.25,
        zone_ticks=16,
    )


def test_an_absorption_at_the_zone_edge_on_the_defending_side_counts():
    assert _defending([_absorption(104.0)]) is True


def test_an_absorption_on_the_wrong_side_or_one_tick_outside_the_zone_does_not():
    assert _defending([_absorption(100.0, side="BUY")]) is False
    assert _defending([_absorption(104.25)]) is False


def test_an_absorption_counts_until_the_confirmation_deadline_after_the_reclaim_close():
    reach = 2 * MINUTE + timedelta(seconds=60 + C.CONFIRMATION_DEADLINE_S)
    assert _defending([_absorption(100.0, offset=reach)]) is True
    assert _defending([_absorption(100.0, offset=reach + timedelta(seconds=1))]) is False
    assert _defending([_absorption(100.0, offset=-timedelta(seconds=1))]) is False


def _episode(ticks, seconds, verdict="PROMOTED"):
    return C.Episode(
        "STOP_RUN_RECLAIM", "ESZ6", "SHORT", 100.0 + ticks * 0.25, verdict,
        T0 + timedelta(seconds=seconds), ("RECLAIMED", "CONFIRMED_MARKER", verdict),
    )


def _match(rows, episode_type="STOP_RUN_RECLAIM"):
    return C.episode_match(
        rows, episode_type=episode_type, contract="ESZ6", ref_price=100.0,
        probe_at=T0, tick=0.25,
    )


def test_an_episode_at_4_ticks_and_15_minutes_matches():
    assert _match([_episode(4, 900)]) == "PROMOTED"
    assert _match([_episode(-4, -900)]) == "PROMOTED"


def test_an_episode_at_5_ticks_or_15_minutes_and_a_second_does_not_match():
    assert _match([_episode(5, 0)]) is None
    assert _match([_episode(0, 901)]) is None
    assert _match([_episode(0, 0)], episode_type="BREAK_ACCEPT") is None


def test_the_nearest_episode_in_time_gives_the_verdict():
    rows = [_episode(0, 600, "EXPIRED"), _episode(0, -60, "PROMOTED")]
    assert _match(rows) == "PROMOTED"


# 16. Cash-session check


def test_main_exits_2_naming_the_product_when_its_cash_session_differs(monkeypatch, capsys):
    odd = dataclasses.replace(ES_HOURS, cash_session=(time(9, 0), time(16, 0)))

    def fake(pid):
        real = get_product(pid)
        hours = odd if pid == "NQ" else real.market_hours
        return SimpleNamespace(market_hours=hours, tick_size=real.tick_size)

    def no_query(sql):
        raise AssertionError("the cash-session check must run before any query")

    monkeypatch.setattr(C, "get_product", fake)
    monkeypatch.setattr(C, "query", no_query)
    assert C.main(["--products", "ES,NQ"]) == 2
    assert "NQ" in capsys.readouterr().err


# 17. Buckets


@pytest.mark.parametrize(
    ("hh", "mm", "expected"),
    [(18, 0, "overnight"), (9, 29, "overnight"), (9, 30, "cash_open"), (10, 29, "cash_open"),
     (10, 30, "midday"), (14, 59, "midday"), (15, 0, "cash_close"), (15, 59, "cash_close"),
     (16, 0, "after_close"), (16, 59, "after_close")],
)
def test_bucket_edges_on_the_real_cash_session(hh, mm, expected):
    assert C.bucket(_et(date(2026, 9, 23), hh, mm), ES_HOURS) == expected


@pytest.mark.parametrize(
    ("hh", "mm", "expected"),
    [(9, 59, "overnight"), (10, 0, "cash_open"), (11, 0, "midday"), (14, 0, "cash_close"),
     (15, 0, "after_close")],
)
def test_bucket_edges_move_with_a_made_up_cash_session(hh, mm, expected):
    spec = dataclasses.replace(ES_HOURS, cash_session=(time(10, 0), time(15, 0)))
    assert C.bucket(_et(date(2026, 9, 23), hh, mm), spec) == expected


# 18. Firing hours


def _days(n):
    return [date(2026, 9, 1) + timedelta(days=k) for k in range(n)]


def test_a_bucket_of_nine_strongly_negative_events_stays_in():
    events = [(d, "midday", -5.0 - 0.01 * k) for k, d in enumerate(_days(9))]
    row = C.firing_hours(events)["midday"]
    assert (row.n, row.verdict) == (9, "in (n<10)")


def test_a_bucket_of_ten_strongly_negative_events_on_separate_days_is_out():
    events = [(d, "midday", -5.0 - 0.01 * k) for k, d in enumerate(_days(10))]
    row = C.firing_hours(events)["midday"]
    assert (row.n, row.verdict) == (10, "out")
    assert row.hi < 0


def test_ten_negative_events_on_two_days_stay_in_because_clustering_widens_the_interval():
    d1, d2 = _days(2)
    events = [(d1, "midday", -1.0)] * 5 + [(d2, "midday", -3.0)] * 5
    row = C.firing_hours(events)["midday"]
    assert row.se == pytest.approx(1.0)
    assert (row.n, row.verdict) == (10, "in")


def test_every_bucket_is_reported_even_when_empty():
    rows = C.firing_hours([])
    assert list(rows) == list(C.BUCKETS)
    assert all(r.n == 0 and r.verdict == "in (n<10)" for r in rows.values())


def test_clustered_mean_is_cr1_by_trading_day():
    d1, d2 = _days(2)
    n, mean, se = C.clustered_mean({d1: [1.0, 3.0], d2: [5.0]})
    assert (n, mean) == (3, 3.0)
    assert se == pytest.approx(4.0 / 3.0)
    assert C.clustered_mean({d1: [1.0, 3.0]})[2] is None


# 19. Slots


def test_0930_et_is_slot_31_either_side_of_the_daylight_change():
    assert C.slot(_et(date(2026, 10, 30), 9, 30), ET) == 31
    assert C.slot(_et(date(2026, 11, 2), 9, 30), ET) == 31


def test_1800_is_slot_0_and_1659_is_slot_45():
    assert C.slot(_et(date(2026, 9, 22), 18, 0), ET) == 0
    assert C.slot(_et(date(2026, 9, 23), 16, 59), ET) == 45


# 20. Slot test


def test_a_slot_under_ten_events_is_outside_the_tested_set_and_one_tested_slot_has_no_p():
    events = [(d, 0, 1.0) for d in _days(10)] + [(d, 1, -1.0) for d in _days(9)]
    tested, statistic, p = C.slot_test(events, random.Random(C.SEED))
    assert tested == [0]
    assert p is None


def test_the_permutation_keeps_each_trading_days_outcomes_on_that_day():
    # One event a day, so a shuffle within a day changes nothing: every
    # permutation reproduces the observed statistic and p is exactly 1.
    days = _days(20)
    events = [(d, 0, 1.0) for d in days[:10]] + [(d, 1, -1.0) for d in days[10:]]
    tested, statistic, p = C.slot_test(events, random.Random(C.SEED))
    assert tested == [0, 1]
    assert statistic == pytest.approx(1.0)
    assert p == 1.0


# 22. Outcomes


def test_move60_and_exc60_read_the_reclaim_bars_close():
    reclaim = T0
    rows = [Bar(reclaim - MINUTE, 101.0, 98.0, 99.0), Bar(reclaim, 100.5, 99.5, 100.0)]
    rows += [Bar(reclaim + k * MINUTE, 101.0, 99.5, 100.5) for k in range(1, 60)]
    rows.append(Bar(reclaim + 60 * MINUTE, 102.0, 100.5, 101.0))
    stamps = [b.at for b in rows]
    t3 = t3_distance("ES")
    long = C.outcomes("LONG", reclaim, rows, stamps, ES_HOURS, "ES")
    assert long.exc15_t3 == pytest.approx(1.0 / t3)
    assert long.exc60_t3 == pytest.approx(2.0 / t3)
    assert long.move60_t3 == pytest.approx(1.0 / t3)
    short = C.outcomes("SHORT", reclaim, rows, stamps, ES_HOURS, "ES")
    assert short.move60_t3 == pytest.approx(-1.0 / t3)


def test_an_incomplete_window_gives_no_outcome():
    rows = [Bar(T0, 100.5, 99.5, 100.0), Bar(T0 + MINUTE, 101.0, 99.0, 100.0)]
    got = C.outcomes("LONG", T0, rows, [b.at for b in rows], ES_HOURS, "ES")
    assert (got.exc15_t3, got.exc60_t3, got.move60_t3) == (None, None, None)


# 23. Prior RTH on a Monday, and GC's pit window


def test_on_a_monday_prior_rth_is_fridays_cash_session_and_pit_its_0820_window():
    friday, thursday = date(2026, 9, 18), date(2026, 9, 17)
    rows = _session(GC_HOURS, friday, "GCZ6", 2000.0, start=_et(friday, 8), end=_et(friday, 16))
    rows = _with(rows, _et(friday, 12), 2000.0, 2010.0, 2000.0, 2000.0)
    rows = _with(rows, _et(friday, 8, 30), 2000.0, 2020.0, 2000.0, 2000.0)
    rows += _session(GC_HOURS, thursday, "GCZ6", 2050.0, start=_et(thursday, 9, 30),
                     end=_et(thursday, 16))
    refs = C.references(date(2026, 9, 21), "GCZ6", C.group_by_day(rows), GC_HOURS, pit=True)
    assert refs["prior_rth_high"].price == 2010.0
    assert refs["pit_high"].price == 2020.0


def test_es_carries_no_pit_reference():
    refs = C.references(date(2026, 9, 21), "ESZ6", {}, ES_HOURS, pit=False)
    assert "pit_high" not in refs
    assert refs["prior_rth_high"] is None


# The GC reference window


def test_gc_picks_pit_unless_the_other_window_is_ahead_by_more_than_the_combined_se():
    days = _days(10)
    swing = [1.0 if k % 2 else -1.0 for k in range(10)]
    close = [(d, "prior_rth_high", 0.5 + s) for d, s in zip(days, swing, strict=True)]
    close += [(d, "pit_low", 0.4 + s) for d, s in zip(days, swing, strict=True)]
    assert C.gc_reference_choice(close)["pick"] == "pit"
    wide = [(d, "prior_rth_high", 2.0 + 0.01 * k) for k, d in enumerate(days)]
    wide += [(d, "pit_low", 0.4 + 0.01 * k) for k, d in enumerate(days)]
    assert C.gc_reference_choice(wide)["pick"] == "prior_rth"

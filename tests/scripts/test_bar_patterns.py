"""The bar-pattern study's own tests (plan: tasks/bar-patterns-plan-2026-10-20.md).

Synthetic candles and minute bars only; ``load`` is the door to the container and nothing
here calls it. Every test asserts on returned patterns, candles, units or verdicts, never on
the rendered report. Candle fixtures are 30m long and consecutive unless a test says
otherwise, and the unit is 10.
"""

from __future__ import annotations

import importlib
import importlib.util
import sys
from dataclasses import replace
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from booksmart.feeds.bars.series import Bar
from booksmart.indicators.candles.model import Candle
from booksmart.products.registry import get_product

_SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(_SCRIPTS))
_spec = importlib.util.spec_from_file_location("bar_patterns", _SCRIPTS / "bar_patterns.py")
assert _spec and _spec.loader
PT = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = PT
_spec.loader.exec_module(PT)
BB = importlib.import_module("bias_backtest")

NY = ZoneInfo("America/New_York")
UNIT = 10.0
STEP = 1800
T0 = int(datetime(2026, 10, 14, 14, 0, tzinfo=timezone.utc).timestamp())


# -- builders -----------------------------------------------------------------


def candles(*ohlc, start=T0, step=STEP):
    return [
        Candle("30m", start + i * step, start + (i + 1) * step, o, h, lo, c, 0, 0, 30)
        for i, (o, h, lo, c) in enumerate(ohlc)
    ]


def hits(bars, i, unit=UNIT):
    return PT.detect(candles(*bars), i, unit)


def mirrored(bars):
    return [(200 - o, 200 - lo, 200 - h, 200 - c) for o, h, lo, c in bars]


def et(y, m, d, hh, mm):
    return datetime(y, m, d, hh, mm, tzinfo=NY).timestamp()


def weekdays(first, n):
    out, d = [], first
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


# One LONG fixture per pattern: (bars as (O, H, L, C), index of the last pattern bar).
OB_BARS = [(100, 105, 95, 100), (100, 108, 93, 107.5)]
IB_PRIOR = (100, 120, 100, 119)
NR7_PRIOR = [(100, 105, 95, 100)] * 6
LONG_FIXTURES = {
    "OB": (OB_BARS, 1),
    "ENG": ([(110, 111, 101, 102), (102, 113, 101.5, 112)], 1),
    "IB": ([IB_PRIOR, (119, 119.5, 112, 118)], 1),
    "SC": ([IB_PRIOR, (119, 121, 114, 118)], 1),
    "TBR": ([(110, 111, 100, 101), (101, 112, 100.5, 111)], 1),
    "KR": ([(106, 108, 100, 101), (101, 110, 98, 109)], 1),
    "FT": ([(100, 116, 99, 115), (115, 119, 114, 118)], 1),
    "PIN": ([(110, 112, 104, 106), (106, 108, 96, 107)], 1),
    "3BR": ([(120, 121, 104, 105), (105, 106, 102, 104), (104, 116, 103.5, 115)], 2),
    "NR7": ([*NR7_PRIOR, (100, 101.5, 98.5, 100), (100, 110, 99.5, 109)], 7),
}


# -- detection ----------------------------------------------------------------


def test_outside_bar_needs_close_in_top_third():
    miss = [OB_BARS[0], (100, 108, 93, 100)]
    assert ("OB", "LONG") in hits(OB_BARS, 1), "outside bar closing at 0.97 of range not found"
    assert ("OB", "LONG") not in hits(miss, 1), "outside bar closing mid-range was counted"


def test_size_floor_drops_small_outside_bar():
    assert ("OB", "LONG") in hits(OB_BARS, 1, unit=10), "range 15 at unit 10 should pass"
    assert ("OB", "LONG") not in hits(OB_BARS, 1, unit=20), "range 15 at unit 20 should drop"


def test_inside_bar_side_follows_close_position():
    up = hits([IB_PRIOR, (119, 119.5, 112, 118)], 1)
    down = hits([IB_PRIOR, (119, 119.5, 100.5, 101)], 1)
    mid = hits([IB_PRIOR, (119, 119.5, 109, 110)], 1)
    assert ("IB", "LONG") in up, "inside bar closing near the top of the wide bar not LONG"
    assert ("IB", "SHORT") in down, "inside bar closing near the bottom not SHORT"
    assert not {("IB", "LONG"), ("IB", "SHORT")} & set(mid), "mid-range inside bar was counted"


def test_small_candle_counts_when_not_inside():
    found = hits([IB_PRIOR, (119, 121, 114, 118)], 1)
    assert ("SC", "LONG") in found, "small candle poking above the wide bar not found"
    assert ("IB", "LONG") not in found, "a bar with a higher high was counted as inside"


def test_engulfing_needs_close_past_first_open():
    first = (110, 111, 101, 102)
    assert ("ENG", "LONG") in hits([first, (102, 113, 101.5, 112)], 1), "engulfing not found"
    assert ("ENG", "LONG") not in hits([first, (102, 113, 101.5, 109)], 1), (
        "a close under the first open was counted"
    )


def test_two_bar_reversal_needs_matching_low():
    first = (110, 111, 100, 101)
    assert ("TBR", "LONG") in hits([first, (101, 112, 100.5, 111)], 1), "tweezer not found"
    assert ("TBR", "LONG") not in hits([first, (101, 112, 98.5, 111)], 1), (
        "lows 1.5 apart at unit 10 were counted as matching"
    )


def test_key_reversal_needs_new_low():
    first = (106, 108, 100, 101)
    assert ("KR", "LONG") in hits([first, (101, 110, 98, 109)], 1), "key reversal not found"
    assert ("KR", "LONG") not in hits([first, (101, 110, 100, 109)], 1), (
        "a bar that made no new low was counted"
    )


def test_follow_through_needs_close_past_high():
    first = (100, 116, 99, 115)
    assert ("FT", "LONG") in hits([first, (115, 119, 114, 118)], 1), "follow-through not found"
    assert ("FT", "LONG") not in hits([first, (115, 119, 114, 115.5)], 1), (
        "a close under the wide bar's high was counted"
    )


def test_pin_bar_needs_close_inside_prior_range():
    first = (110, 112, 104, 106)
    assert ("PIN", "LONG") in hits([first, (106, 108, 96, 107)], 1), "pin bar not found"
    assert ("PIN", "LONG") not in hits([first, (106, 107, 96, 103.5)], 1), (
        "a pin bar closing under the prior low was counted"
    )


def test_three_bar_reversal_needs_close_past_body_midpoint():
    bars, i = LONG_FIXTURES["3BR"]
    miss = [*bars[:2], (104, 116, 103.5, 112)]
    assert ("3BR", "LONG") in hits(bars, i), "three-bar reversal not found"
    assert ("3BR", "LONG") not in hits(miss, i), "a close short of the body midpoint was counted"


def test_nr7_needs_wide_break_bar():
    bars, i = LONG_FIXTURES["NR7"]
    miss = [*bars[:7], (100, 108.5, 99.5, 108)]
    assert ("NR7", "LONG") in hits(bars, i), "narrowest-of-seven break not found"
    assert ("NR7", "LONG") not in hits(miss, i), "a break bar under the floor was counted"


@pytest.mark.parametrize("code", list(LONG_FIXTURES), ids=list(LONG_FIXTURES))
def test_mirror_gives_short(code):
    bars, i = LONG_FIXTURES[code]
    assert (code, "SHORT") in hits(mirrored(bars), i), f"{code} reflected is not found as SHORT"


def test_pattern_never_spans_a_gap():
    joined = candles(*OB_BARS)
    late = replace(
        joined[1], start_epoch=joined[1].start_epoch + STEP, end_epoch=joined[1].end_epoch + STEP
    )
    gapped = [joined[0], late]
    assert ("OB", "LONG") in PT.detect(joined, 1, UNIT), "consecutive outside bar not found"
    assert ("OB", "LONG") not in PT.detect(gapped, 1, UNIT), "a pattern spanned a missing candle"


# -- clock and sessions -------------------------------------------------------

COLLAPSE = {
    "asia": "overnight",
    "london": "overnight",
    "us data": "overnight",
    "late": "overnight",
    "cash open": "cash open",
    "midday": "midday",
    "close": "close",
}


@pytest.mark.parametrize("product", ["GC", "ES", "NQ"])
def test_window_of_collapses_to_general_bucket(product):
    mh = get_product(product).market_hours
    day0 = int(datetime(2026, 10, 14, tzinfo=timezone.utc).timestamp())
    bad = [
        t
        for t in range(day0, day0 + 86400, 60)
        if COLLAPSE.get(PT.window_of(t, mh)) != BB.general_bucket(t)
    ]
    assert not bad, f"{product}: {len(bad)} minutes disagree with general_bucket, first at {bad[0]}"


def test_window_edges_follow_cash_session():
    mh = get_product("GC").market_hours
    edges = [
        ((9, 29), "us data"),
        ((9, 30), "cash open"),
        ((10, 30), "midday"),
        ((15, 0), "close"),
        ((16, 0), "late"),
        ((17, 0), "late"),
        ((18, 0), "asia"),
        ((3, 0), "london"),
        ((8, 0), "us data"),
    ]
    for day in ((2026, 10, 14), (2026, 11, 18)):
        wrong = {
            f"{day} {hh:02d}:{mm:02d}": PT.window_of(et(*day, hh, mm), mh)
            for (hh, mm), want in edges
            if PT.window_of(et(*day, hh, mm), mh) != want
        }
        assert not wrong, f"windows differ from the cash-session edges: {wrong}"


def session_minutes(d, price_open, price_high, price_low, price_close):
    start = int(datetime.combine(d - timedelta(days=1), time(18, 0), tzinfo=NY).timestamp())
    end = int(datetime.combine(d, time(17, 0), tzinfo=NY).timestamp())
    return [
        Bar(t, price_open, price_high, price_low, price_close, 0, 0, 0, 0, "history")
        for t in range(start, end, 60)
    ]


def test_build_sessions_uses_window_contract_only():
    mh = get_product("GC").market_hours
    day = date(2026, 8, 3)
    tape = {
        "GCZ6": session_minutes(day, 4100, 4101, 4100, 4101),
        "GCQ6": session_minutes(day, 4000, 4000, 4000, 4000),
    }
    sessions = PT.build_sessions("GC", tape, mh)
    assert [(s.day, s.contract) for s in sessions] == [(day, "GCZ6")], (
        "expected one GCZ6 session on 2026-08-03"
    )
    lows = [c.low for c in sessions[0].candles["30m"]]
    assert lows and min(lows) >= 4100, f"a GCQ6 bar leaked into the session, lowest low {min(lows)}"


def test_four_hour_candles_anchor_at_session_open():
    mh = get_product("GC").market_hours
    day = date(2026, 10, 14)
    sessions = PT.build_sessions("GC", {"GCZ6": session_minutes(day, 4100, 4101, 4100, 4101)}, mh)
    assert len(sessions) == 1, "expected the one session on 2026-10-14"
    four = sessions[0].candles["4h"]
    starts = [datetime.fromtimestamp(c.start_epoch, NY).hour for c in four]
    ends = datetime.fromtimestamp(four[-1].end_epoch, NY).strftime("%H:%M")
    assert starts == [18, 22, 2, 6, 10, 14], f"4h candles start at ET hours {starts}"
    assert ends == "17:00", f"the last 4h candle ends at {ends} ET"


def flat_session(day, rng):
    return PT.Session(day, "GCQ6", {"30m": candles((100, 100 + rng, 100, 100))})


def test_unit_is_mean_range_of_prior_five_sessions():
    days = weekdays(date(2026, 6, 22), 6)
    sessions = [flat_session(d, r) for d, r in zip(days, (10, 20, 30, 40, 50, 60), strict=True)]
    units = PT.session_units(sessions, "30m")
    assert units.get(days[5]) == pytest.approx(30.0), f"sixth session unit is {units.get(days[5])}"
    assert days[4] not in units, "a session with only four earlier sessions got a unit"


# -- forward windows ----------------------------------------------------------


def placed(start, contract="GCZ6", day=date(2026, 10, 14)):
    return PT.Placed(candles((100, 101, 99, 100), start=start)[0], day, contract)


def test_forward_crosses_daily_break():
    a_start = int(et(2026, 10, 14, 16, 30))
    a = placed(a_start)
    b = placed(a_start + STEP + 3600, day=date(2026, 10, 15))
    c = placed(b.candle.end_epoch, day=date(2026, 10, 15))
    assert PT.forward_candles([a, b, c], 0, 2) == [b.candle, c.candle]


def test_forward_stops_at_weekend_gap():
    a_start = int(et(2026, 10, 16, 16, 30))
    a = placed(a_start, day=date(2026, 10, 16))
    b = placed(a_start + STEP + 49 * 3600, day=date(2026, 10, 19))
    c = placed(b.candle.end_epoch, day=date(2026, 10, 19))
    assert PT.forward_candles([a, b, c], 0, 2) is None, "a window crossed the weekend"


def test_forward_stops_at_contract_change():
    a = placed(T0)
    b = placed(T0 + STEP, contract="GCG7")
    c = placed(T0 + 2 * STEP, contract="GCG7")
    assert PT.forward_candles([a, b, c], 0, 2) is None, "a window crossed a contract change"


def test_signed_excess_subtracts_baseline():
    assert PT.signed_excess(0.5, 0.2, "LONG") == pytest.approx(0.3)
    assert PT.signed_excess(0.5, 0.2, "SHORT") == pytest.approx(-0.3)


def drifting_session(day, slope):
    """Four consecutive 30m candles of range 10 from 18:00 ET of the day before."""
    start = int(datetime.combine(day - timedelta(days=1), time(18, 0), tzinfo=NY).timestamp())
    out, prev = [], 100.0
    for k in range(4):
        close = 100.0 + slope * (k + 1)
        high, low = max(prev, close) + 4.5, min(prev, close) - 4.5
        out.append(
            Candle("30m", start + k * STEP, start + (k + 1) * STEP, prev, high, low, close, 0, 0, 30)
        )
        prev = close
    return PT.Session(day, "GCQ6", {"30m": out})


def test_measure_baseline_is_per_half():
    rising = [drifting_session(d, 1) for d in weekdays(date(2026, 6, 22), 8)]
    falling = [drifting_session(d, -1) for d in weekdays(date(2026, 7, 2), 4)]
    baseline = PT.measure("GC", rising + falling, "30m").baseline
    assert baseline.get("discovery") == pytest.approx(0.2), f"discovery baseline {baseline}"
    assert baseline.get("holdout") == pytest.approx(-0.2), f"holdout baseline {baseline}"


# -- verdicts and families ----------------------------------------------------

GC_DISCOVERY = weekdays(date(2026, 6, 18), 10)
GC_HOLDOUT = weekdays(date(2026, 7, 2), 10)
ALTERNATING = [1.0, 0.8] * 5
HOLDOUT_MIXED = [1.0, -0.2] * 5


def event(day, value, pattern="OB", hh=12):
    when = int(datetime.combine(day, time(hh, 0), tzinfo=NY).timestamp())
    half = BB.half_of(day, PT.DISCOVERY_LAST["GC"])
    return PT.Event("GC", "30m", pattern, "LONG", when, day, half, {2: value}, 0.0, 0.0, value)


def cell_of(discovery, holdout, pattern="OB", per_session=2):
    """Each session gets its own value from the list, repeated per_session times."""
    events = [
        event(d, v, pattern)
        for days, values in ((GC_DISCOVERY, discovery), (GC_HOLDOUT, holdout))
        for d, v in zip(days, values, strict=True)
        for _ in range(per_session)
    ]
    return PT.Cell("GC", "30m", pattern, "LONG", events)


def spread_cell(n, pattern="OB"):
    """n events spread round-robin over ten discovery and ten holdout sessions."""
    days = GC_DISCOVERY + GC_HOLDOUT
    events = [event(days[k % 20], 0.5 + 0.1 * (k % 3), pattern) for k in range(n)]
    return PT.Cell("GC", "30m", pattern, "LONG", events)


def test_cell_under_min_rows_is_untested():
    thin, enough = spread_cell(29, "OB"), spread_cell(30, "ENG")
    verdicts = PT.judge([thin, enough]).verdicts
    assert verdicts[thin.key].tested is False, "a cell of 29 events was tested"
    assert verdicts[enough.key].tested is True, "a cell of 30 events over 20 sessions not tested"


def test_candidate_needs_positive_discovery_t():
    up = cell_of(ALTERNATING, HOLDOUT_MIXED, "OB")
    down = cell_of([-v for v in ALTERNATING], HOLDOUT_MIXED, "ENG")
    verdicts = PT.judge([up, down]).verdicts
    assert verdicts[up.key].candidate is True, "positive discovery cell with t 27 not a candidate"
    assert verdicts[down.key].candidate is False, "negative discovery cell was a candidate"


def test_stage_two_line_values():
    assert PT.stage_two_line(1) == pytest.approx(1.645, abs=1e-3)
    assert PT.stage_two_line(10) == pytest.approx(2.576, abs=1e-3)
    assert PT.stage_two_line(0) is None


def test_stage_two_line_scales_with_candidate_count():
    base = cell_of(ALTERNATING, HOLDOUT_MIXED, "OB")
    holdout = [e for e in base.events if e.half == "holdout"]
    t = BB.clustered_t([e.excess for e in holdout], [e.session for e in holdout])
    assert t == pytest.approx(2.0), f"arrange: holdout clustered t is {t}, not 2.0"
    copies = [cell_of(ALTERNATING, HOLDOUT_MIXED, code) for code in ("ENG", "KR")]
    alone = PT.judge([base])
    crowd = PT.judge([base, *copies])
    assert alone.verdicts[base.key].passed is True, "a lone candidate at holdout t 2.0 did not pass"
    assert crowd.candidates == 3, f"expected three stage-one candidates, got {crowd.candidates}"
    passed = [crowd.verdicts[c.key].passed for c in (base, *copies)]
    assert passed == [False, False, False], f"three candidates at t 2.0 should miss z* 2.128: {passed}"


def test_expected_candidates_counts_tested_cells_only():
    cells = [spread_cell(40, c) for c in ("OB", "ENG", "KR")]
    cells += [spread_cell(10, c) for c in ("IB", "SC")]
    family = PT.judge(cells)
    assert family.tested == 3, f"expected 3 tested cells, got {family.tested}"
    assert family.expected_candidates == pytest.approx(3 * 0.02275, rel=1e-3)


def test_bucket_family_counts_populated_buckets():
    wednesdays = [date(2026, 7, 1) - timedelta(days=7 * k) for k in range(10)]
    wednesdays += [date(2026, 7, 8) + timedelta(days=7 * k) for k in range(10)]
    events = [event(d, 1.0 if k % 2 else 0.5) for k, d in enumerate(wednesdays) for _ in range(2)]
    cell = PT.Cell("GC", "30m", "OB", "LONG", events)
    family = PT.judge([cell])
    assert family.verdicts[cell.key].tested, "arrange: the Wednesday cell should be tested"
    buckets = PT.bucket_family([cell], family.verdicts)
    assert buckets.k == 2, f"one window and one weekday should make k 2, got {buckets.k}"


def test_runs_z_sign():
    assert PT.runs_z([1, 1, 1, 1, -1, -1, -1, -1]) < 0
    assert PT.runs_z([1, -1] * 4) > 0
    assert PT.runs_z([1, 1, 1]) is None

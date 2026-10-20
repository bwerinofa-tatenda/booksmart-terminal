"""The follow-through study's own tests (plan: tasks/follow-through-plan-2026-10-20.md).

Synthetic candles only; ``load`` is the door to the container and nothing here calls it.
Every test asserts on returned scores, readings, rows or verdicts, never on the rendered
report. Candle fixtures are 30m long and consecutive unless a test says otherwise, and the
unit is 10.
"""

from __future__ import annotations

import importlib
import importlib.util
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from booksmart.indicators.candles.model import Candle

_SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(_SCRIPTS))
_spec = importlib.util.spec_from_file_location("follow_through", _SCRIPTS / "follow_through.py")
assert _spec and _spec.loader
FT = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = FT
_spec.loader.exec_module(FT)
BP = importlib.import_module("bar_patterns")
BB = importlib.import_module("bias_backtest")

NY = ZoneInfo("America/New_York")
UNIT = 10.0
STEP = 1800
T0 = int(datetime(2026, 10, 14, 14, 0, tzinfo=timezone.utc).timestamp())
WITH, AGAINST, FLAT, MISSING = "FLOW_WITH", "FLOW_AGAINST", "FLOW_FLAT", "FLOW_MISSING"


# -- builders -----------------------------------------------------------------


def candles(*ohlc, start=T0, step=STEP):
    return [
        Candle("30m", start + i * step, start + (i + 1) * step, o, h, lo, c, 0, 0, 30)
        for i, (o, h, lo, c) in enumerate(ohlc)
    ]


def duo(first, second):
    return candles(first, second)


def volume_candle(delta, volume=100, ohlc=(100, 110, 100, 108)):
    o, h, lo, c = ohlc
    return Candle("30m", T0, T0 + STEP, o, h, lo, c, volume, delta, 30)


def mirrored(bars):
    return [(200 - o, 200 - lo, 200 - h, 200 - c) for o, h, lo, c in bars]


def reading(first, second, flows, unit=UNIT):
    b1, b2 = duo(first, second)
    return FT.reading_of(b1, b2, unit, *flows)


STRONG = (100, 110, 100, 108.5)
CONTINUATION_ARM = (STRONG, (108.5, 113, 108, 112), (WITH, FLAT))
PAUSE_ARM = (STRONG, (108.5, 110, 107, 109), (MISSING, MISSING))
WEAK_ARM = ((100, 110, 100, 105), (105, 106, 96, 96.5), (FLAT, WITH))
STRONG_REVERSAL_ARM = (STRONG, (108.5, 109, 98, 98.5), (AGAINST, WITH))
FAILED_ARM = (STRONG, (108.5, 109, 98, 98.5), (WITH, WITH))

CLOSES = [100, 101, 102, 103, 104, 110, 111, 112]
SESSION_DAYS = [date(2026, 6, d) for d in (22, 23, 24, 25, 26, 29)]


def session_of(day, replace=None):
    start = int(
        datetime.combine(day - timedelta(days=1), time(18, 0), tzinfo=NY).timestamp()
    )
    ohlc = []
    for close in CLOSES:
        open_ = close - 1
        ohlc.append((open_, max(open_, close) + 4.5, min(open_, close) - 4.5, close))
    for i, bar in (replace or {}).items():
        ohlc[i] = bar
    return BP.Session(day, "GCQ6", {"30m": candles(*ohlc, start=start)})


def session_set(replace=None):
    sessions = [session_of(d) for d in SESSION_DAYS[:-1]]
    return [*sessions, session_of(SESSION_DAYS[-1], replace)]


def pair_stub(timeframe="30m", past=True, flows=(AGAINST, WITH), y=0.0):
    return FT.Pair(
        "GC", timeframe, 0, date(2026, 6, 22), "discovery", -0.5, -0.5, past, *flows, None, y, {}
    )


# -- the pair and its scores ------------------------------------------------------


def test_follow_through_is_signed_by_push():
    up = FT.follow_through(*duo((100, 110, 100, 108), (108, 113, 107, 112)))
    down = FT.follow_through(*duo((108, 110, 100, 102), (102, 103, 97, 98)))
    against = FT.follow_through(*duo((100, 110, 100, 108), (108, 109, 103, 104)))
    assert up == pytest.approx(0.4), "up push carried up should score +0.4"
    assert down == pytest.approx(0.4), "down push carried down should score +0.4"
    assert against == pytest.approx(-0.4), "up push given back should score -0.4"


def test_past_open_needs_close_beyond_first_open():
    b1 = (100, 110, 100, 108)
    assert FT.past_open(*duo(b1, (108, 109, 99, 99.5))), "close 99.5 is past the open 100"
    assert not FT.past_open(*duo(b1, (108, 109, 100, 100.5))), "close 100.5 is not past it"


def test_cap_limits_f_for_the_slope():
    assert FT.capped(5.0) == 3.0, "5.0 should cap at 3.0"
    assert FT.capped(-4.0) == -3.0, "-4.0 should cap at -3.0"
    assert FT.capped(0.7) == pytest.approx(0.7), "0.7 should pass unchanged"


def test_flow_reads_missing_below_coverage_floor():
    assert FT.flow_of(volume_candle(30), {T0: 90}) == WITH, "coverage 0.90 is on the floor"
    assert FT.flow_of(volume_candle(30), {T0: 89}) == MISSING, "coverage 0.89 is below it"
    assert FT.flow_of(volume_candle(-30), {T0: 100}) == AGAINST, "sell delta on an up candle"
    assert FT.flow_of(volume_candle(1), {T0: 100}) == FLAT, "1% delta is inside the flat band"
    assert FT.flow_of(volume_candle(0, volume=0), {T0: 100}) == MISSING, "no volume has no flow"


def test_strong_push_needs_control_and_unit():
    strong = candles(STRONG)[0]
    half = candles((100, 110, 100, 105))[0]
    assert FT.strong_push(strong, 10.0), "body 0.85 with the close on top at the unit"
    assert not FT.strong_push(strong, 11.0), "range 10 is under the floor at unit 11"
    assert not FT.strong_push(half, 10.0), "body share 0.5 is not in control"


# -- the four readings --------------------------------------------------------------


def test_continuation_needs_flow_with():
    b2 = (108.5, 113, 108, 112)
    assert reading(STRONG, b2, (WITH, FLAT)) == "CONTINUATION", "carry on a with-flow push"
    assert reading(STRONG, b2, (FLAT, FLAT)) is None, "a flat-flow push is not a continuation"


def test_pause_needs_small_answer():
    assert reading(STRONG, (108.5, 110, 107, 109), (MISSING, MISSING)) == "PAUSE", "range 3"
    assert reading(STRONG, (108.5, 112, 105, 109), (MISSING, MISSING)) is None, "range 7 is big"


def test_reversal_after_weak_push_needs_answer_flow():
    first, second = (100, 110, 100, 105), (105, 106, 96, 96.5)
    assert reading(first, second, (FLAT, WITH)) == "REVERSAL", "weak push, strong answer, flow"
    assert reading(first, second, (FLAT, FLAT)) is None, "a flat answer is not a reversal"


def test_strong_push_answered_strongly_splits_on_flow():
    second = (108.5, 109, 98, 98.5)
    assert reading(STRONG, second, (AGAINST, WITH)) == "REVERSAL", "against-flow push"
    assert reading(STRONG, second, (WITH, WITH)) == "FAILED_PUSH", "with-flow push"
    assert reading(STRONG, second, (FLAT, FLAT)) == "FAILED_PUSH", "flat-flow push"
    assert reading(STRONG, second, (MISSING, WITH)) is None, "missing flow reads nothing"


def test_answer_must_close_past_first_open():
    assert reading(STRONG, (108.5, 109, 98, 98.5), (WITH, WITH)) == "FAILED_PUSH", "past open"
    assert reading(STRONG, (108.5, 109, 99, 100.5), (WITH, WITH)) is None, "inside bar 1's open"


@pytest.mark.parametrize(
    ("first", "second", "flows", "expected"),
    [
        (*CONTINUATION_ARM, "CONTINUATION"),
        (*PAUSE_ARM, "PAUSE"),
        (*WEAK_ARM, "REVERSAL"),
        (*STRONG_REVERSAL_ARM, "REVERSAL"),
        (*FAILED_ARM, "FAILED_PUSH"),
    ],
    ids=["continuation", "pause", "weak", "strong", "failed"],
)
def test_mirror_gives_same_reading(first, second, flows, expected):
    plain = reading(first, second, flows)
    flipped_first, flipped_second = mirrored([first, second])
    flipped = reading(flipped_first, flipped_second, flows)
    assert plain == expected, f"unreflected arm should read {expected}, got {plain}"
    assert flipped == expected, f"reflected arm should read {expected}, got {flipped}"


def test_contrast_rows_flag_against_then_with():
    pairs = [
        pair_stub(flows=(AGAINST, WITH)),
        pair_stub(flows=(WITH, WITH)),
        pair_stub(flows=(MISSING, WITH)),
        pair_stub(past=False, flows=(AGAINST, WITH)),
        pair_stub(timeframe="15m", flows=(AGAINST, WITH)),
    ]
    assert [r.x for r in FT.flow_contrast_rows(pairs)] == [1.0, 0.0]


# -- measuring the pairs of a session set ------------------------------------------


def test_measure_pairs_counts_doji_and_missing_forward():
    out = FT.measure_pairs("GC", session_set({0: (100, 105, 95, 100)}), "30m", {})
    assert out.doji == 1, f"one doji bar 1 expected, got {out.doji}"
    assert len(out.pairs) == 4, f"four scored pairs expected, got {len(out.pairs)}"
    assert out.no_forward == 2, f"two pairs without a forward window, got {out.no_forward}"
    assert out.no_unit == 40, f"five unitless sessions of eight candles, got {out.no_unit}"


def test_pair_outcome_is_excess_signed_by_push():
    sessions = session_set({2: (103, 107.5, 97.5, 102)})
    out = FT.measure_pairs("GC", sessions, "30m", {})
    end = sessions[-1].candles["30m"][3].end_epoch
    hit = [p for p in out.pairs if p.when == end]
    assert len(hit) == 1, f"exactly one pair ends at candle 3, got {len(hit)}"
    assert hit[0].f == pytest.approx(-0.1), f"f should be -0.1, got {hit[0].f}"
    assert hit[0].y == pytest.approx(-1 / 3, abs=1e-9), f"y should be -1/3, got {hit[0].y}"
    assert hit[0].raw[4] == pytest.approx(-0.9), f"raw[4] should be -0.9, got {hit[0].raw[4]}"


# -- the statistics, the families and the timing -----------------------------------

DISC = [
    date(2026, 6, 18), date(2026, 6, 19), date(2026, 6, 22), date(2026, 6, 23),
    date(2026, 6, 24), date(2026, 6, 25), date(2026, 6, 26), date(2026, 6, 29),
    date(2026, 6, 30), date(2026, 7, 1),
]  # fmt: skip
HOLD = [
    date(2026, 7, 2), date(2026, 7, 3), date(2026, 7, 6), date(2026, 7, 7),
    date(2026, 7, 8), date(2026, 7, 9), date(2026, 7, 10), date(2026, 7, 13),
    date(2026, 7, 14), date(2026, 7, 15),
]  # fmt: skip
SLOPE_X = [0.0, 1.0, 2.0, 0.0, 1.0, 2.0]
SLOPE_Y = [0.0, 1.0, 3.0, 1.0, 2.0, 2.0]


def noon(day):
    return int(datetime.combine(day, time(12, 0), tzinfo=NY).timestamp())


def slope_rows(days, sign, c, trend=1.0):
    rows = []
    for g, day in enumerate(days):
        u = (-0.5, -0.5, 0.5) if g % 2 == 0 else (0.5, 0.5, -0.5)
        rows += [
            FT.Row(float(x), sign * (trend * x + c * u[x]), day, noon(day)) for x in range(3)
        ]
    return rows


def counted_rows(per_day):
    rows = []
    for day, n in per_day:
        rows += [FT.Row(0.0, float(len(rows) % 5), day, noon(day)) for _ in range(n)]
    return rows


def member(rows, name, kind="slope", family="primary"):
    return FT.Member(family, (family, "GC", "30m", name), kind, "GC", rows)


def verdict_of(fam, m):
    assert m.key in fam.verdicts, f"no verdict for {m.key}"
    return fam.verdicts[m.key]


def test_clustered_slope_hand_computed():
    first = FT.clustered_slope(SLOPE_X, SLOPE_Y, list("aaabbb"))
    assert first is not None, "two clusters with spread in x should give a slope"
    assert first == (pytest.approx(1.0), pytest.approx(2.0)), f"slope 1.0, t 2.0, got {first}"
    assert FT.clustered_slope(SLOPE_X, SLOPE_Y, list("aaaaaa")) is None, "one cluster has no t"
    assert FT.clustered_slope([1.0] * 6, SLOPE_Y, list("aaabbb")) is None, "constant x has no slope"


def test_slope_on_indicator_is_mean_difference():
    got = FT.clustered_slope([1, 1, 0, 0, 1, 0], [3, 5, 1, 2, 4, 0], list("abcdef"))
    assert got is not None, "an indicator with both values should give a slope"
    assert got[0] == pytest.approx(3.0), f"mean of ones 4 minus mean of zeros 1, got {got[0]}"


def test_slope_contributions_average_to_slope():
    z = FT.slope_contributions(SLOPE_X, SLOPE_Y)
    assert len(z) == 6, f"one contribution per row, got {len(z)}"
    assert sum(z) / len(z) == pytest.approx(1.0), "contributions should average to the slope"


def test_member_gates():
    a = member(counted_rows([(d, 2) for d in DISC] + [(d, 1) for d in HOLD])[:-1], "A", "mean")
    b = member(counted_rows([(d, 2) for d in DISC] + [(d, 1) for d in HOLD]), "B", "mean")
    days = DISC + HOLD
    c_rows = counted_rows([(d, 3) for d in days])
    c_rows = [FT.Row(1.0 if i < 10 else 0.0, r.y, r.session, r.when) for i, r in enumerate(c_rows)]
    d_rows = counted_rows([(d, 3) for d in days])
    pattern = {0: (1.0, 0.0, 1.0), 1: (0.0, 1.0, 0.0)}
    d_rows = [
        FT.Row(pattern[(i // 3) % 2][i % 3], r.y, r.session, r.when) for i, r in enumerate(d_rows)
    ]
    c = member(c_rows, "C", "contrast", "flow")
    d = member(d_rows, "D", "contrast", "flow")
    fam = FT.judge_family([a, b, c, d])
    tested = [verdict_of(fam, m).tested for m in (a, b, c, d)]
    assert tested == [False, True, False, True], f"gates A, B, C, D should read F, T, F, T: {tested}"


def test_stage_one_is_two_sided():
    n = member(slope_rows(DISC + HOLD, -1, 0.5), "N")
    z = member(slope_rows(DISC + HOLD, 1, 0.5, trend=0.0), "Z")
    fam = FT.judge_family([n, z])
    vn, vz = verdict_of(fam, n), verdict_of(fam, z)
    assert vn.candidate and vn.direction == -1, f"a negative slope should be a candidate: {vn}"
    assert not vz.candidate, f"a flat slope should not be a candidate: {vz}"


def test_confirmation_needs_same_sign_in_holdout():
    p = member(slope_rows(DISC, -1, 0.5) + slope_rows(HOLD, -1, 0.5), "P")
    q = member(slope_rows(DISC, -1, 0.5) + slope_rows(HOLD, 1, 0.5), "Q")
    fam = FT.judge_family([p, q])
    vp, vq = verdict_of(fam, p), verdict_of(fam, q)
    assert vp.passed and vp.consistent, f"same sign in both halves should pass: {vp}"
    assert vq.candidate and not vq.passed, f"a flipped holdout must not confirm: {vq}"
    assert not vq.consistent, f"a flipped holdout is not consistent: {vq}"


def test_stage_two_line_scales_with_candidate_count():
    rows = slope_rows(DISC, 1, 0.5) + slope_rows(HOLD, 1, 3.0)
    held_out = FT.clustered_slope(
        [r.x for r in rows[30:]], [r.y for r in rows[30:]], [r.session for r in rows[30:]]
    )
    assert held_out is not None and held_out[1] == pytest.approx(2.0), f"arrange: {held_out}"
    m, m2, m3 = (member(rows, name) for name in ("M", "M2", "M3"))
    one = FT.judge_family([m])
    three = FT.judge_family([m, m2, m3])
    assert verdict_of(one, m).passed, "t 2.0 clears the line 1.645 for one candidate"
    assert not any(verdict_of(three, x).passed for x in (m, m2, m3)), "t 2.0 misses 2.128"


def test_expected_candidates_is_two_sided():
    full = [(d, 2) for d in DISC] + [(d, 1) for d in HOLD]
    thin = [(d, 1) for d in DISC]
    members = [member(counted_rows(full), name, "mean") for name in ("a", "b", "c")]
    members += [member(counted_rows(thin), name, "mean") for name in ("d", "e")]
    fam = FT.judge_family(members)
    assert fam.tested == 3, f"three of five members clear the gate, got {fam.tested}"
    assert fam.expected_candidates == pytest.approx(3 * 2 * BP.CHANCE, rel=1e-3)


def test_bucket_line_is_two_sided():
    wednesdays = [date(2026, 7, 1) - timedelta(days=7 * i) for i in range(10)]
    wednesdays += [date(2026, 7, 1) + timedelta(days=7 * i) for i in range(1, 11)]
    rows = []
    for day in wednesdays:
        rows += [FT.Row(0.0, 1.0 if k % 2 == 0 else -0.5, day, noon(day)) for k in range(2)]
    m = member(rows, "W", "mean", "readings")
    fam = FT.judge_family([m])
    buckets = FT.timing_buckets([m], fam.verdicts)
    assert buckets.k == 2, f"one window and one weekday bucket expected, got {buckets.k}"
    assert buckets.line == pytest.approx(BP.stage_two_line(4)), f"line was {buckets.line}"


def test_timing_values_by_kind():
    rows = [
        FT.Row(x, y, DISC[i // 3], noon(DISC[i // 3]))
        for i, (x, y) in enumerate(zip(SLOPE_X, SLOPE_Y, strict=True))
    ]
    slope = FT.timing_values(member(rows, "S"))
    assert len(slope) == 6, f"one value per row, got {len(slope)}"
    assert sum(slope) / 6 == pytest.approx(1.0), "slope values should average to the slope"
    mean_rows = [FT.Row(0.0, y, DISC[0], noon(DISC[0])) for y in (0.5, -1.0, 2.0)]
    assert FT.timing_values(member(mean_rows, "R", "mean", "readings")) == [0.5, -1.0, 2.0]
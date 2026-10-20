"""Follow-through of the second candle on the first, on GC, ES and NQ candles.

Reads ``public.minute_bars`` for the front-month contracts of the bar-pattern run, builds the
live indicator's candles with their flow, scores each consecutive pair of one session on how far
bar 2 carried or gave back bar 1's push, reads the move after bar 2 in units of the prior five
sessions' mean candle range net of the drift, and prints a markdown report (or writes it with
``--out``). Writes nothing to the database. Every parameter is fixed in
``tasks/follow-through-plan-2026-10-20.md``.

Run from the host: ``docker compose exec`` is the only route to Postgres here. The sessions,
unit, split and drift come from ``bar_patterns``, the statistics helpers from
``bias_backtest``, both imported.
"""

from __future__ import annotations

import argparse
import math
import sys
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import date

sys.path.insert(0, "src")

from bar_patterns import (  # noqa: E402
    ALPHA,
    CHANCE,
    CONTRACTS,
    DISCOVERY_LAST,
    FIRST_BAR,
    FLOOR,
    HORIZONS,
    LAST_BAR,
    MIN_HALF_SESSIONS,
    MIN_ROWS,
    PERMUTATIONS,
    PRIMARY,
    PRODUCTS,
    SLOT_MIN_ROWS,
    SMALL,
    WEEKDAYS,
    WINDOW_ORDER,
    WINDOWS,
    BucketFamily,
    Placed,
    Session,
    build_sessions,
    forward_candles,
    measure,
    runs_z,
    session_units,
    signed_excess,
    stage_two_line,
    window_of,
)
from bias_backtest import (  # noqa: E402
    EDGE_T,
    PERMUTATION_SEED,
    Obs,
    SlotTest,
    _f,
    _md,
    _pct,
    clustered_t,
    half_of,
    query,
    slot_test,
)

from booksmart.feeds.bars.series import Bar  # noqa: E402
from booksmart.indicators.candles.model import (  # noqa: E402
    Candle,
    classify_candle,
    flow_state,
    shape_of,
)
from booksmart.products.registry import get_product  # noqa: E402

TIMEFRAMES = ("15m", "30m", "1h")
PRIMARY_TF = "30m"
F_CAP = 3.0
CARRY = 0.25
FLOW_COVERAGE_FLOOR = 0.90
FLOW_WITH = "FLOW_WITH"
FLOW_AGAINST = "FLOW_AGAINST"
FLOW_FLAT = "FLOW_FLAT"
FLOW_MISSING = "FLOW_MISSING"
READINGS = ("CONTINUATION", "PAUSE", "REVERSAL", "FAILED_PUSH")
EXPECTED_SIGN = {"CONTINUATION": "+", "PAUSE": "none", "REVERSAL": "-", "FAILED_PUSH": "-"}
F_BINS = (
    ("< -1", -math.inf, -1.0),
    ("-1 to -0.25", -1.0, -0.25),
    ("-0.25 to 0.25", -0.25, 0.25),
    ("0.25 to 1", 0.25, 1.0),
    (">= 1", 1.0, math.inf),
)
TWO_SIDED = 2 * CHANCE
_IN_CONTROL = {1: "BUYERS_IN_CONTROL", -1: "SELLERS_IN_CONTROL"}

Key = tuple[str, str, str, str]


@dataclass(frozen=True)
class Pair:
    product: str
    timeframe: str
    when: int
    session: date
    half: str
    f_raw: float
    f: float
    past_open: bool
    flow1: str
    flow2: str
    reading: str | None
    y: float
    raw: dict[int, float | None]


@dataclass(frozen=True)
class PairSet:
    pairs: list[Pair]
    baseline: dict[str, float]
    doji: int
    no_unit: int
    no_forward: int
    clipped: int
    missing_flow: int


@dataclass(frozen=True)
class Row:
    x: float
    y: float
    session: date
    when: int


@dataclass(frozen=True)
class Member:
    family: str
    key: Key
    kind: str
    product: str
    rows: list[Row]


@dataclass(frozen=True)
class MemberVerdict:
    tested: bool
    estimate: float | None
    t: float | None
    discovery_estimate: float | None
    discovery_t: float | None
    holdout_estimate: float | None
    holdout_t: float | None
    consistent: bool
    candidate: bool
    direction: int
    passed: bool


@dataclass(frozen=True)
class FamilyVerdict:
    verdicts: dict[Key, MemberVerdict]
    tested: int
    candidates: int
    line: float | None
    expected_candidates: float
    passes: list[Key]


# -- the pair and its scores ----------------------------------------------------


def _range(c: Candle) -> float:
    return c.high - c.low


def _push(c: Candle) -> int:
    return (c.close > c.open) - (c.close < c.open)


def follow_through(b1: Candle, b2: Candle) -> float:
    """How far bar 2 closed from bar 1's close, in bar 1's range, signed by bar 1's push."""
    r1 = _range(b1)
    return _push(b1) * (b2.close - b1.close) / r1 if r1 > 0 else 0.0


def capped(f: float) -> float:
    return max(-F_CAP, min(F_CAP, f))


def past_open(b1: Candle, b2: Candle) -> bool:
    """Bar 2 closed beyond bar 1's open, against the push."""
    r1 = _range(b1)
    return r1 > 0 and follow_through(b1, b2) < -abs(b1.close - b1.open) / r1


def coverage(candle: Candle, minutes: dict[int, int]) -> float | None:
    """Share of the candle's volume whose aggressor side is known."""
    if candle.volume <= 0:
        return None
    known = sum(minutes.get(e, 0) for e in range(candle.start_epoch, candle.end_epoch, 60))
    return known / candle.volume


def flow_of(candle: Candle, minutes: dict[int, int]) -> str:
    cover = coverage(candle, minutes)
    if cover is None or cover < FLOW_COVERAGE_FLOOR:
        return FLOW_MISSING
    return flow_state(candle, shape_of(candle))


def strong_push(candle: Candle, unit: float) -> bool:
    state = classify_candle(shape_of(candle))
    return state in _IN_CONTROL.values() and _range(candle) >= FLOOR * unit


def reading_of(b1: Candle, b2: Candle, unit: float, flow1: str, flow2: str) -> str | None:
    """The one of four readings the pair matches, or None."""
    d1 = _push(b1)
    if d1 == 0 or _range(b1) <= 0:
        return None
    f = follow_through(b1, b2)
    strong1 = strong_push(b1, unit)
    answer = (
        past_open(b1, b2)
        and classify_candle(shape_of(b2)) == _IN_CONTROL[-d1]
        and _range(b2) >= FLOOR * unit
    )
    stall = abs(f) < CARRY and _range(b2) <= SMALL * _range(b1)
    if strong1 and flow1 == FLOW_WITH and f >= CARRY:
        return "CONTINUATION"
    if strong1 and stall:
        return "PAUSE"
    if (not strong1 or flow1 == FLOW_AGAINST) and answer and flow2 == FLOW_WITH:
        return "REVERSAL"
    if strong1 and flow1 in (FLOW_WITH, FLOW_FLAT) and answer:
        return "FAILED_PUSH"
    return None


def measure_pairs(
    product: str,
    sessions: list[Session],
    timeframe: str,
    minutes: dict[str, dict[int, int]],
) -> PairSet:
    """Every scored pair of consecutive candles of one product and timeframe."""
    ordered = sorted(sessions, key=lambda s: s.day)
    units = session_units(ordered, timeframe)
    baseline = measure(product, ordered, timeframe).baseline
    split = DISCOVERY_LAST[product]
    series: list[Placed] = []
    offset: dict[date, int] = {}
    for s in ordered:
        offset[s.day] = len(series)
        series += [Placed(c, s.day, s.contract) for c in s.candles.get(timeframe, [])]

    pairs: list[Pair] = []
    doji = no_unit = no_forward = clipped = missing_flow = 0
    for s in ordered:
        candles = s.candles.get(timeframe, [])
        unit = units.get(s.day)
        if unit is None:
            no_unit += len(candles)
            continue
        half = half_of(s.day, split)
        contract_minutes = minutes.get(s.contract, {})
        for k in range(1, len(candles)):
            b1, b2 = candles[k - 1], candles[k]
            if b1.end_epoch != b2.start_epoch:
                continue
            d1 = _push(b1)
            if d1 == 0:
                doji += 1
                continue
            ahead = {h: forward_candles(series, offset[s.day] + k, h) for h in HORIZONS}
            if ahead[PRIMARY] is None:
                no_forward += 1
                continue
            f_raw = follow_through(b1, b2)
            clipped += abs(f_raw) > F_CAP
            flow1, flow2 = flow_of(b1, contract_minutes), flow_of(b2, contract_minutes)
            missing_flow += FLOW_MISSING in (flow1, flow2)
            long_move = (ahead[PRIMARY][-1].close - b2.close) / unit
            raw = {
                h: None if a is None else d1 * (a[-1].close - b2.close) / unit
                for h, a in ahead.items()
            }
            pairs.append(
                Pair(
                    product,
                    timeframe,
                    b2.end_epoch,
                    s.day,
                    half,
                    f_raw,
                    capped(f_raw),
                    past_open(b1, b2),
                    flow1,
                    flow2,
                    reading_of(b1, b2, unit, flow1, flow2),
                    signed_excess(long_move, baseline[half], "LONG" if d1 > 0 else "SHORT"),
                    raw,
                )
            )
    return PairSet(pairs, baseline, doji, no_unit, no_forward, clipped, missing_flow)


def flow_contrast_rows(pairs: list[Pair]) -> list[Row]:
    """The 30m answers past bar 1's open with both flows known, x = 1 for against-then-with."""
    return [
        Row(
            1.0 if p.flow1 == FLOW_AGAINST and p.flow2 == FLOW_WITH else 0.0,
            p.y,
            p.session,
            p.when,
        )
        for p in pairs
        if p.timeframe == PRIMARY_TF and p.past_open and FLOW_MISSING not in (p.flow1, p.flow2)
    ]


# -- statistics, families and timing --------------------------------------------


def clustered_slope(
    x: list[float], y: list[float], clusters: list
) -> tuple[float, float | None] | None:
    """OLS slope of y on x with the cluster-robust t of ``clustered_t``'s form.

    ``V = G/(G-1) * sum_g (sum_{i in g} (x_i - xbar) e_i)^2 / Sxx^2``. None for fewer than
    two clusters or no spread in x; t is None when V is zero.
    """
    n = len(x)
    if n < 2:
        return None
    xbar, ybar = sum(x) / n, sum(y) / n
    sxx = sum((xi - xbar) ** 2 for xi in x)
    if sxx <= 1e-18:
        return None
    beta = sum((xi - xbar) * (yi - ybar) for xi, yi in zip(x, y, strict=True)) / sxx
    sums: dict = defaultdict(float)
    for xi, yi, c in zip(x, y, clusters, strict=True):
        sums[c] += (xi - xbar) * ((yi - ybar) - beta * (xi - xbar))
    g = len(sums)
    if g < 2:
        return None
    var = g / (g - 1) * sum(s * s for s in sums.values()) / (sxx * sxx)
    return beta, (beta / math.sqrt(var) if var > 1e-18 else None)


def slope_contributions(x: list[float], y: list[float]) -> list[float]:
    """Per-row terms whose mean is the OLS slope, so the mean machinery can read a slope."""
    n = len(x)
    xbar, ybar = sum(x) / n, sum(y) / n
    spread = sum((xi - xbar) ** 2 for xi in x) / n
    if spread <= 1e-18:
        return [0.0] * n
    return [(xi - xbar) * (yi - ybar) / spread for xi, yi in zip(x, y, strict=True)]


def _sign(value: float) -> int:
    return (value > 0) - (value < 0)


def _estimate(member: Member, rows: list[Row]) -> tuple[float | None, float | None]:
    if not rows:
        return None, None
    y, sessions = [r.y for r in rows], [r.session for r in rows]
    if member.kind == "mean":
        return sum(y) / len(y), clustered_t(y, sessions)
    got = clustered_slope([r.x for r in rows], y, sessions)
    return (None, None) if got is None else got


def _halves(member: Member) -> dict[str, list[Row]]:
    split = DISCOVERY_LAST[member.product]
    halves: dict[str, list[Row]] = {"discovery": [], "holdout": []}
    for r in member.rows:
        halves[half_of(r.session, split)].append(r)
    return halves


def _is_tested(member: Member, halves: dict[str, list[Row]]) -> bool:
    if len(member.rows) < MIN_ROWS:
        return False
    if any(len({r.session for r in rows}) < MIN_HALF_SESSIONS for rows in halves.values()):
        return False
    if member.kind == "contrast":
        ones = sum(r.x == 1.0 for r in member.rows)
        return ones >= MIN_ROWS and len(member.rows) - ones >= MIN_ROWS
    return True


def confirmed(v: MemberVerdict, line: float | None) -> bool:
    """Stage two: a candidate whose holdout t, in its direction, clears the family line."""
    if not v.candidate or line is None or v.holdout_t is None:
        return False
    return v.direction * v.holdout_t >= line


_UNTESTED = MemberVerdict(False, None, None, None, None, None, None, False, False, 0, False)


def judge_family(members: list[Member]) -> FamilyVerdict:
    """Gate, consistent bar, two-sided stage one and holdout confirmation for every member."""
    screened: dict[Key, MemberVerdict] = {}
    for m in members:
        halves = _halves(m)
        if not _is_tested(m, halves):
            continue
        est, t = _estimate(m, m.rows)
        d_est, d_t = _estimate(m, halves["discovery"])
        h_est, h_t = _estimate(m, halves["holdout"])
        estimates = (est, d_est, h_est)
        same_sign = None not in estimates and len({_sign(v) for v in estimates}) == 1
        consistent = bool(
            t is not None and abs(t) >= EDGE_T and same_sign and _sign(est) != 0
        )
        candidate = d_t is not None and abs(d_t) >= EDGE_T
        direction = _sign(d_est) if candidate and d_est is not None else 0
        screened[m.key] = MemberVerdict(
            True, est, t, d_est, d_t, h_est, h_t, consistent, candidate, direction, False
        )
    k = sum(v.candidate for v in screened.values())
    line = stage_two_line(k)
    verdicts: dict[Key, MemberVerdict] = {}
    for m in members:
        v = screened.get(m.key)
        verdicts[m.key] = (
            _UNTESTED if v is None else replace(v, passed=v.consistent and confirmed(v, line))
        )
    return FamilyVerdict(
        verdicts,
        len(screened),
        k,
        line,
        len(screened) * TWO_SIDED,
        [key for key, v in verdicts.items() if v.passed],
    )


def timing_values(member: Member) -> list[float]:
    """Per-row values of the timing split: slope contributions or y. A contrast has none."""
    if member.kind == "slope":
        return slope_contributions([r.x for r in member.rows], [r.y for r in member.rows])
    if member.kind == "mean":
        return [r.y for r in member.rows]
    return []


def _timed(members: list[Member], verdicts: dict) -> list[Member]:
    return [
        m for m in members if m.kind != "contrast" and m.key in verdicts and verdicts[m.key].tested
    ]


def _mean_of(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def _groups(member: Member) -> dict[str, list[int]]:
    """Row indices of a member by timing window and by weekday of the session."""
    mh = get_product(member.product).market_hours
    groups: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(member.rows):
        groups[window_of(r.when, mh)].append(i)
        groups[r.session.strftime("%a")].append(i)
    return groups


def _bucket_stats(
    member: Member, values: list[float], index: list[int]
) -> tuple[float, float | None]:
    picked = [values[i] for i in index]
    return sum(picked) / len(picked), clustered_t(picked, [member.rows[i].session for i in index])


def timing_buckets(members: list[Member], verdicts: dict) -> BucketFamily:
    """Window and weekday buckets of the timed members that hold enough rows."""
    rows = []
    for m in _timed(members, verdicts):
        values = timing_values(m)
        for label, index in _groups(m).items():
            if len(index) >= MIN_ROWS:
                mean, t = _bucket_stats(m, values, index)
                rows.append((m.key, label, len(index), mean, t))
    line = stage_two_line(2 * len(rows))
    return BucketFamily(
        rows,
        len(rows),
        line,
        sum(1 for r in rows if r[4] is not None and abs(r[4]) >= EDGE_T),
        len(rows) * TWO_SIDED,
        [r for r in rows if line is not None and r[4] is not None and abs(r[4]) >= line],
    )


def slot_pass(members: list[Member], verdicts: dict, n_perm: int) -> dict:
    """One slot test per timed member, over its timing values."""
    return {
        m.key: slot_test(
            [Obs(r.when, v) for r, v in zip(m.rows, timing_values(m), strict=True)],
            n_perm=n_perm,
            seed=PERMUTATION_SEED,
            min_rows=SLOT_MIN_ROWS,
        )
        for m in _timed(members, verdicts)
    }


def _session_signs(member: Member) -> list[int]:
    by_session: dict[date, list[float]] = defaultdict(list)
    for r, v in zip(member.rows, timing_values(member), strict=True):
        by_session[r.session].append(v)
    return [_sign(sum(v) / len(v)) for _, v in sorted(by_session.items())]


# -- the study, the report and the door to Postgres -----------------------------


FAMILIES = ("primary", "secondary", "flow", "readings")


@dataclass(frozen=True)
class Study:
    sessions: dict[str, list[Session]]
    pairsets: dict[tuple[str, str], PairSet]
    members: dict[str, list[Member]]
    families: dict[str, FamilyVerdict]
    verdicts: dict[Key, MemberVerdict]
    timed: list[Member]
    buckets: BucketFamily
    slots: dict[Key, SlotTest]
    n_perm: int


def _members(pairsets: dict[tuple[str, str], PairSet]) -> dict[str, list[Member]]:
    def slope(family: str, product: str, timeframe: str) -> Member:
        rows = [Row(p.f, p.y, p.session, p.when) for p in pairsets[(product, timeframe)].pairs]
        return Member(family, (family, product, timeframe, "slope"), "slope", product, rows)

    def reading(product: str, timeframe: str, name: str) -> Member:
        rows = [
            Row(0.0, p.y, p.session, p.when)
            for p in pairsets[(product, timeframe)].pairs
            if p.reading == name
        ]
        return Member("readings", ("readings", product, timeframe, name), "mean", product, rows)

    def contrast(product: str) -> Member:
        rows = flow_contrast_rows(pairsets[(product, PRIMARY_TF)].pairs)
        key = ("flow", product, PRIMARY_TF, "contrast")
        return Member("flow", key, "contrast", product, rows)

    others = [tf for tf in TIMEFRAMES if tf != PRIMARY_TF]
    return {
        "primary": [slope("primary", p, PRIMARY_TF) for p in PRODUCTS],
        "secondary": [slope("secondary", p, tf) for p in PRODUCTS for tf in others],
        "flow": [contrast(p) for p in PRODUCTS],
        "readings": [
            reading(p, tf, name) for p in PRODUCTS for tf in TIMEFRAMES for name in READINGS
        ],
    }


def analyse(
    bars: dict[str, dict[str, list[Bar]]], minutes: dict[str, dict[int, int]], n_perm: int
) -> Study:
    """Every product's sessions, pairs, members and verdicts from the loaded bars."""
    sessions = {
        p: build_sessions(p, bars.get(p, {}), get_product(p).market_hours) for p in PRODUCTS
    }
    pairsets = {
        (p, tf): measure_pairs(p, sessions[p], tf, minutes) for p in PRODUCTS for tf in TIMEFRAMES
    }
    members = _members(pairsets)
    families = {name: judge_family(members[name]) for name in FAMILIES}
    verdicts = {key: v for fam in families.values() for key, v in fam.verdicts.items()}
    timed = [m for name in ("primary", "secondary", "readings") for m in members[name]]
    return Study(
        sessions,
        pairsets,
        members,
        families,
        verdicts,
        timed,
        timing_buckets(timed, verdicts),
        slot_pass(timed, verdicts, n_perm),
        n_perm,
    )


# -- the report ---------------------------------------------------------------


def _key(key: Key) -> str:
    return " ".join(key)


def _scope_section(study: Study, source: str) -> list[str]:
    lines = [
        "## Scope",
        "",
        f"Source: {source}",
        "",
        "Front-month windows by session date and the split date of each product, from the "
        "bar-pattern run:",
        "",
    ]
    rows = [
        [p, contract, first.isoformat(), last.isoformat(), DISCOVERY_LAST[p].isoformat()]
        for p in PRODUCTS
        for contract, first, last in WINDOWS[p]
    ]
    lines += _md(["product", "contract", "first session", "last session", "discovery last"], rows)
    rows = []
    for p in PRODUCTS:
        days = [s.day for s in study.sessions[p]]
        halves = [half_of(d, DISCOVERY_LAST[p]) for d in days]
        rows.append([p, str(len(days)), str(halves.count("discovery")), str(halves.count("holdout"))])
    lines += _md(["product", "sessions", "discovery", "holdout"], rows)
    rows = []
    for (p, tf), ps in study.pairsets.items():
        candles = sum(len(s.candles.get(tf, [])) for s in study.sessions[p])
        rows.append(
            [p, tf, str(candles), str(len(ps.pairs)), str(ps.doji), str(ps.no_unit)]
            + [str(ps.no_forward), str(ps.clipped), str(ps.missing_flow)]
        )
    headers = [
        "product", "timeframe", "candles", "pairs scored", "doji bar 1", "candles with no unit",
        "no forward window", f"clipped (abs F > {F_CAP:g})", "pairs with a missing flow",
    ]  # fmt: skip
    return [*lines, *_md(headers, rows)]


def _slot_family(study: Study) -> tuple[int, float | None, list[Key]]:
    """K_s, the line 0.05 / K_s, and the members whose slot test clears it."""
    with_p = [(k, s.p) for k, s in study.slots.items() if s.p is not None]
    line = ALPHA / len(with_p) if with_p else None
    return len(with_p), line, [k for k, p in with_p if line is not None and p < line]


def _family_section(study: Study) -> list[str]:
    rows = []
    for name in FAMILIES:
        fam = study.families[name]
        rows.append(
            [
                name,
                str(len(study.members[name])),
                str(fam.tested),
                str(fam.candidates),
                _f(fam.expected_candidates, 2),
                _f(fam.line),
                str(sum(confirmed(v, fam.line) for v in fam.verdicts.values())),
                str(sum(v.consistent for v in fam.verdicts.values())),
                ", ".join(_key(k) for k in fam.passes) if fam.passes else "none",
            ]
        )
    headers = [
        "family", "members", "tested", "stage-1 candidates (K)", "expected by chance",
        "stage-2 line", "confirmed", "consistent bar", "PASS",
    ]  # fmt: skip
    buckets = study.buckets
    slot_k, slot_line, slot_clears = _slot_family(study)
    z_values = [runs_z(_session_signs(m)) for m in study.timed if m.key in study.slots]
    streaky = sum(1 for z in z_values if z is not None and z <= -2.0)
    return [
        "## Family summary",
        "",
        f"Tested: at least {MIN_ROWS} rows and {MIN_HALF_SESSIONS} sessions in each half. Expected "
        f"by chance is tested x {_f(TWO_SIDED, 5)} (two-sided). The stage-2 line is one-sided on "
        "the candidate's direction.",
        "",
        *_md(headers, rows),
        f"- Bucket family (window and weekday buckets of the timed members with at least "
        f"{MIN_ROWS} rows): K_b = {buckets.k}, two-sided line {_f(buckets.line)}. Reaching "
        f"abs(t) >= {EDGE_T}: {buckets.over_two} against {_f(buckets.expected_over_two, 2)} "
        f"expected. Timing candidates: {len(buckets.candidates)}.",
        f"- Slot family: K_s = {slot_k} timed members with a p, line {_f(slot_line, 5)} "
        f"({study.n_perm} permutations, seed {PERMUTATION_SEED}). Members that clear it: "
        f"{len(slot_clears)}" + (": " + ", ".join(_key(k) for k in slot_clears) if slot_clears else "."),
        f"- Runs across sessions: {streaky} timed members with z <= -2.0 against "
        f"{_f(len(study.slots) * CHANCE, 2)} expected.",
        "- The question was chosen after the bar-pattern result had been read on both halves, so "
        "neither half is untouched by it. A pass is a candidate for sessions after 2026-10-19, "
        "never an edge. A timing candidate is a candidate for the next discovery round.",
        "",
    ]


def _core_cells(m: Member, v: MemberVerdict) -> list[str]:
    """The n, sessions, estimate, halves and D7 verdict cells shared by every table."""
    n, sessions = str(len(m.rows)), str(len({r.session for r in m.rows}))
    if not v.tested:
        return [n, sessions, "thin", *["-"] * 9]
    stage = "no" if not v.candidate else ("+" if v.direction > 0 else "-")
    held = v.direction * v.holdout_t if v.candidate and v.holdout_t is not None else None
    return [
        n,
        sessions,
        _f(v.estimate),
        _f(v.t, 2),
        _f(v.discovery_estimate),
        _f(v.discovery_t, 2),
        _f(v.holdout_estimate),
        _f(v.holdout_t, 2),
        "yes" if v.consistent else "no",
        stage,
        _f(held, 2),
        "PASS" if v.passed else "no",
    ]


CORE_HEADERS = [
    "n", "sessions", "estimate", "t", "discovery", "discovery t", "holdout", "holdout t",
    "consistent bar", "stage 1", "holdout dir x t", "PASS",
]  # fmt: skip


def _raw_slope(study: Study, m: Member, horizon: int) -> str:
    pairs = [p for p in study.pairsets[(m.product, m.key[2])].pairs if p.raw.get(horizon) is not None]
    got = clustered_slope(
        [p.f for p in pairs], [p.raw[horizon] for p in pairs], [p.session for p in pairs]
    )
    return "n/a" if got is None else f"{_f(got[0])} ({_f(got[1], 2)})"


def _slope_table(study: Study, family: str) -> list[str]:
    verdicts = study.families[family].verdicts
    rows = [
        [
            m.product,
            m.key[2],
            *_core_cells(m, verdicts[m.key]),
            _raw_slope(study, m, 1),
            _raw_slope(study, m, 4),
        ]
        for m in study.members[family]
    ]
    headers = ["product", "tf", *CORE_HEADERS, "slope on raw[1] (t)", "slope on raw[4] (t)"]
    return _md(headers, rows)


def _bin_table(study: Study) -> list[str]:
    rows = []
    for m in study.members["primary"]:
        for label, low, high in F_BINS:
            ys = [r.y for r in m.rows if low <= r.x < high]
            rows.append([m.product, label, str(len(ys)), _f(_mean_of(ys))])
    return _md(["product", "F bin", "n", "mean y"], rows)


def _flow_table(study: Study) -> list[str]:
    verdicts = study.families["flow"].verdicts
    rows = []
    for m in study.members["flow"]:
        core = _core_cells(m, verdicts[m.key])
        ones = [r.y for r in m.rows if r.x == 1.0]
        zeros = [r.y for r in m.rows if r.x == 0.0]
        rows.append(
            [m.product, *core[:2], str(len(ones)), _f(_mean_of(ones)), _f(_mean_of(zeros)), *core[2:]]
        )
    headers = [
        "product", "rows", "sessions", "rows with x = 1", "mean y x = 1", "mean y x = 0",
        "contrast", *CORE_HEADERS[3:],
    ]  # fmt: skip
    return _md(headers, rows)


def _readings_table(study: Study) -> list[str]:
    verdicts = study.families["readings"].verdicts
    rows = []
    for m in study.members["readings"]:
        v = verdicts[m.key]
        name, tf = m.key[3], m.key[2]
        row = [m.product, tf, name, EXPECTED_SIGN[name], *_core_cells(m, v)]
        if v.tested:
            pairs = [p for p in study.pairsets[(m.product, tf)].pairs if p.reading == name]
            raw = {h: [p.raw[h] for p in pairs if p.raw.get(h) is not None] for h in (1, 4)}
            row += [
                _pct(sum(r.y > 0 for r in m.rows) / len(m.rows)),
                _f(_mean_of(raw[1])),
                _f(_mean_of(raw[4])),
            ]
        else:
            row += ["-"] * 3
        rows.append(row)
    headers = [
        "product", "tf", "reading", "expected sign", *CORE_HEADERS, "share y > 0", "mean raw[1]",
        "mean raw[4]",
    ]  # fmt: skip
    return _md(headers, rows)


def _mean_with_n(values: list[float], index: list[int]) -> str:
    picked = [values[i] for i in index]
    return f"{_f(_mean_of(picked))} ({len(picked)})"


def _timing_tables(study: Study) -> list[str]:
    windows, weekdays = [], []
    for m in study.timed:
        v = study.verdicts[m.key]
        if not v.tested:
            continue
        values, groups = timing_values(m), _groups(m)
        slot_p = study.slots[m.key].p
        windows.append(
            [
                _key(m.key),
                *[_mean_with_n(values, groups.get(w, [])) for w in WINDOW_ORDER],
                _f(slot_p, 4),
                _f(runs_z(_session_signs(m)), 2),
            ]
        )
        weekdays.append([_key(m.key), *[_mean_with_n(values, groups.get(d, [])) for d in WEEKDAYS]])
    return [
        "Mean value (rows) per window on the exchange clock, the slot-test p, and the runs z "
        "(negative means wins and losses come in streaks). A slope member's value is its "
        "contribution to the slope.",
        "",
        *_md(["member", *WINDOW_ORDER, "slot p", "runs z"], windows),
        "### Weekday of the session",
        "",
        *_md(["member", *WEEKDAYS], weekdays),
    ]


def _detail_block(study: Study, m: Member, why: str) -> list[str]:
    v = study.verdicts[m.key]
    lines = [f"### {_key(m.key)} ({why})", ""]
    timed = m.kind != "contrast"
    values = timing_values(m) if timed else [r.y for r in m.rows]
    if timed:
        groups = _groups(m)
        rows = []
        for label in (*WINDOW_ORDER, *WEEKDAYS):
            if label in groups:
                mean, t = _bucket_stats(m, values, groups[label])
                rows.append([label, str(len(groups[label])), _f(mean), _f(t, 2)])
        lines += _md(["bucket", "n", "mean value", "t"], rows)
        slot = study.slots.get(m.key)
        if slot is not None and m.key in _slot_family(study)[2]:
            lines += [f"Slots clear the family line (p = {slot.p:.4f}):", ""]
            lines += _md(
                ["slot", "n", "mean value"], [[a, str(b), _f(c)] for a, b, c in slot.tested]
            )
    weeks: dict[str, list[float]] = defaultdict(list)
    for r, value in zip(m.rows, values, strict=True):
        iso = r.session.isocalendar()
        weeks[f"{iso[0]}-W{iso[1]:02d}"].append(value)
    lines += _md(
        ["ISO week", "n", "mean value"],
        [[w, str(len(x)), _f(_mean_of(x))] for w, x in sorted(weeks.items())],
    )
    flags = [
        f"stage 1 {'yes' if v.candidate else 'no'}",
        f"consistent bar {'yes' if v.consistent else 'no'}",
        f"PASS {'yes' if v.passed else 'no'}",
    ]
    return [*lines, ", ".join(flags) + ".", ""]


def render(study: Study, source: str) -> str:
    """The markdown report of plan D11."""
    lines = ["# Follow-through of bar 2 on bar 1, on GC, ES and NQ: results", ""]
    lines += _scope_section(study, source)
    lines += _family_section(study)
    lines += [
        "## Primary: slope of the 2-bar outcome on F, 30m",
        "",
        *_slope_table(study, "primary"),
        "## F bins (primary members, descriptive)",
        "",
        *_bin_table(study),
        "## Secondary: slope at 15m and 1h",
        "",
        *_slope_table(study, "secondary"),
        "## Flow: against-then-with among 30m answers past bar 1's open",
        "",
        *_flow_table(study),
        "## Readings",
        "",
        *_readings_table(study),
        "## Timing: windows, slot test and runs",
        "",
        *_timing_tables(study),
        "## Detail blocks",
        "",
    ]
    reasons: dict[Key, list[str]] = defaultdict(list)
    for key, v in study.verdicts.items():
        if v.candidate:
            reasons[key].append("stage-1 candidate")
        if v.passed:
            reasons[key].append("PASS")
    for key, label, *_ in study.buckets.candidates:
        reasons[key].append(f"timing candidate in {label}")
    for key in _slot_family(study)[2]:
        reasons[key].append("slot test clears")
    by_key = {m.key: m for fam in study.members.values() for m in fam}
    for key, why in reasons.items():
        lines += _detail_block(study, by_key[key], ", ".join(why))
    if not reasons:
        lines += ["No member is a stage-1 candidate, a pass or a timing candidate.", ""]
    return "\n".join(lines)


# -- the door to Postgres -----------------------------------------------------

FLOW_BARS_SQL = f"""
COPY (
    SELECT instrument, extract(epoch FROM timestamp)::bigint AS epoch,
           "open", high, low, "close", volume, bid_volume, ask_volume, source
    FROM public.minute_bars
    WHERE instrument IN ({", ".join(f"'{c}'" for c in CONTRACTS)})
      AND timestamp >= '{FIRST_BAR}' AND timestamp < '{LAST_BAR}'
    ORDER BY instrument, timestamp
) TO STDOUT WITH CSV HEADER
"""
SOURCE = (
    "`public.minute_bars`, all sources (history and live), the seven front-month contracts "
    f"of the bar-pattern run, bars from {FIRST_BAR} to {LAST_BAR}, with their volume and "
    "bid and ask volume"
)


def load() -> tuple[dict[str, dict[str, list[Bar]]], dict[str, dict[int, int]]]:
    """Minute bars per product and contract, and per contract the known-side volume by minute."""
    bars: dict[str, dict[str, list[Bar]]] = {p: defaultdict(list) for p in PRODUCTS}
    minutes: dict[str, dict[int, int]] = defaultdict(dict)
    for row in query(FLOW_BARS_SQL):
        name, epoch = row["instrument"], int(row["epoch"])
        bid, ask = int(row["bid_volume"] or 0), int(row["ask_volume"] or 0)
        bars[name[:2]][name].append(
            Bar(
                epoch,
                float(row["open"]),
                float(row["high"]),
                float(row["low"]),
                float(row["close"]),
                int(row["volume"] or 0),
                bid,
                ask,
                0,
                row["source"],
            )
        )
        minutes[name][epoch] = minutes[name].get(epoch, 0) + bid + ask
    if not any(bars.values()):
        raise SystemExit("no minute bars for the front-month contracts")
    return {p: dict(by_contract) for p, by_contract in bars.items()}, dict(minutes)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", help="write the report here instead of printing it")
    parser.add_argument("--permutations", type=int, default=PERMUTATIONS)
    args = parser.parse_args()
    bars, minutes = load()
    text = render(analyse(bars, minutes, args.permutations), SOURCE)
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text + "\n")
    else:
        print(text)


if __name__ == "__main__":
    main()

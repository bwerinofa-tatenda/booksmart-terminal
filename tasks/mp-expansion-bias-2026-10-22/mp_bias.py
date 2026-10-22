"""A Master Pattern 15m-expansion bias on CFD proxies (tasks/mp-expansion-bias-2026-10-22.md).

Read-only: it reads the MasterPattern project's CSVs and the news calendar, and writes one report file.
"""
import argparse
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import candle_bias as cb
import pandas as pd

MP_ROOT = Path(r"C:\Users\Tatenda Bwerinofa\Projects\MasterPattern")
sys.path.insert(0, str(MP_ROOT / "research"))
from replicate import master_pattern  # noqa: E402

bb, cm, FACTS = cb.bb, cb.cm, cb.FACTS
PROXY = {"GC": "XAUUSD", "NQ": "US100"}
SERVER_UTC_OFFSET_S = 3 * 3600  # EEST; the offset probe in the plan measured +3 over the window
FIRST, LAST = date(2026, 7, 21), date(2026, 10, 20)
DIRECTION = {1: "UP", -1: "DOWN"}


def read_proxy(asset, tf, first, last):
    raw = pd.read_csv(MP_ROOT / "market data" / asset / f"{asset}_{tf}.csv",
                      usecols=["time", "open", "high", "low", "close"], engine="pyarrow")
    epoch = pd.to_datetime(raw["time"], format="%Y.%m.%d %H:%M").astype("int64") // 10**9 - SERVER_UTC_OFFSET_S
    keep = (epoch >= int(datetime.combine(first, datetime.min.time(), timezone.utc).timestamp())) & (
        epoch < int(datetime.combine(last + timedelta(days=1), datetime.min.time(), timezone.utc).timestamp()))
    raw, epoch = raw[keep], epoch[keep]
    return [bb.Bar(int(e), float(o), float(h), float(lo), float(c))
            for e, o, h, lo, c in zip(epoch, raw["open"], raw["high"], raw["low"], raw["close"], strict=False)]


def expansions(asset, first, last):
    """(known epoch, direction) of every emitted M15 expansion; known at the bar's close."""
    bars = read_proxy(asset, "M15", first, last)
    trace = {}
    master_pattern([b.open for b in bars], [b.high for b in bars], [b.low for b in bars],
                   [b.close for b in bars], trace=trace)
    return [(bars[i].epoch + 900, d) for i, d, *_ in trace["events"]]


def mp_runs(product, bars, events):
    """One answered run per closed 15m candle: the expansion's direction, then the candle rule's steps 2 to 4."""
    t3, (cash_lo, _) = FACTS[product]["t3"], FACTS[product]["cash"]
    known = [k for k, _ in events]
    sessions = defaultdict(list)
    for b in bars:
        sessions[bb.session_date(b.epoch)].append(cb.CBar(b.epoch, b.open, b.high, b.low, b.close))
    runs, prior, last_4h = [], None, None
    for s in sorted(sessions):
        cur = sessions[s]
        start, end = cb.at_ny(s - timedelta(days=1), 18 * 60), cb.at_ny(s, 17 * 60)
        c4h = cm.build_candles(cur, "4h", start, end)
        fixed = []
        if prior:
            fixed += [max(b.high for b in prior), min(b.low for b in prior)]
            pc = [b for b in prior if cash_lo <= (bb._ny(b.epoch).hour * 60 + bb._ny(b.epoch).minute)
                  < FACTS[product]["cash"][1]]
            if pc:
                fixed += [max(b.high for b in pc), min(b.low for b in pc)]
        cash_open = cb.at_ny(s, cash_lo)
        overnight = [b for b in cur if b.epoch < cash_open]
        on_levels = [max(b.high for b in overnight), min(b.low for b in overnight)] if overnight else []
        for c in cm.build_candles(cur, "15m", start, end):
            m = c.end_epoch
            i = bisect_right(known, m) - 1
            lean = DIRECTION[events[i][1]] if i >= 0 else "NONE"
            closed_4h = [x for x in c4h if x.end_epoch <= m]
            h4 = closed_4h[-1] if closed_4h else last_4h
            levels = fixed + (on_levels if m > cash_open else [])
            runs.append(bb.Run(m + cb.GENERATED_AFTER_S, m, "answered", rule(lean, h4, c, levels, t3)))
        if c4h:
            last_4h = c4h[-1]
        prior = cur
    return runs


def rule(lean, h4, c15, levels, t3):
    if lean == "NONE":
        return "NONE"
    if cm.lean_of(cb.name_of(h4)) not in ("NONE", lean):
        return "NONE"
    if (lean, cb.name_of(c15)) in (("UP", "SELLERS_IN_CONTROL"), ("DOWN", "BUYERS_IN_CONTROL")):
        return "NONE"
    for level in levels:
        gap = level - c15.close if lean == "UP" else c15.close - level
        if 0 < gap <= t3:
            return "NONE"
    return cb.SIDE[lean]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    parser.add_argument("--permutations", type=int, default=bb.PERMUTATIONS)
    args = parser.parse_args()
    news = sorted({float(r["event_time"]) for r in bb.query(bb.EVENTS_SQL)})
    warm = FIRST - timedelta(days=cb.WARMUP_DAYS)
    coverage = ["| product | proxy | sessions | first | last | expansions | runs | LONG | SHORT | NONE | "
                "bias before the filters LONG/SHORT/NONE |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    outcomes, trades = [], {k: [] for k in cb.STRATEGIES}
    for product, asset in PROXY.items():
        events = expansions(asset, FIRST - timedelta(days=60), LAST)
        bars = read_proxy(asset, "M1", warm, LAST + timedelta(days=1))
        runs = [r for r in mp_runs(product, bars, events) if FIRST <= bb.session_date(r.as_of) <= LAST]
        raw = Counter(DIRECTION[events[bisect_right([k for k, _ in events], r.as_of) - 1][1]] for r in runs)
        sides = Counter(r.side for r in runs)
        sess = sorted({bb.session_date(r.as_of) for r in runs})
        n_exp = sum(1 for k, _ in events if FIRST <= bb.session_date(k) <= LAST)
        coverage.append(f"| {product} | {asset} | {len(sess)} | {sess[0]} | {sess[-1]} | {n_exp} | {len(runs)} | "
                        f"{sides['LONG']} | {sides['SHORT']} | {sides['NONE']} | {raw['UP']}/{raw['DOWN']}/0 |")
        outcomes += [o for o in bb.forward_outcomes(product, runs, bars) if FIRST <= o.session <= LAST]
        for label, keywords in cb.STRATEGIES.items():
            trades[label] += [t for t in cb.simulate(product, runs, bars, news, keywords) if FIRST <= t.session <= LAST]

    out = ["# Master Pattern 15m-expansion bias on CFD proxies: results", "",
           f"Generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M}Z by `tasks/mp-expansion-bias-2026-10-22/mp_bias.py`. "
           "Plan: `tasks/mp-expansion-bias-2026-10-22.md`. GC is XAUUSD and NQ is US100 (FBS feed), "
           "traded with the futures' micro specs.", "", *coverage, "",
           "## Part A: the 60-minute move after each directional run, in ATR, signed by the bias", "",
           *cb.VERDICT_HEAD, *cb.part_a_rows(outcomes, "MP 15m"), "",
           "## F1 to F3 (Asia C1, London K1, US off; 2 micros; $0.50 a side)", "", *cb.STRAT_HEAD]
    for label in cb.STRATEGIES:
        out += cb.strategy_rows(label, trades[label])
    out += ["", "## Timing", ""]
    out += bb._timing("F1 R per trade", [bb.Obs(t.fill_time, t.r) for t in trades["F1"]], args.permutations)
    out += bb._timing("Part A, directional runs, ATR",
                      [bb.Obs(o.when, o.atr_units) for o in outcomes if o.side != "NONE" and o.atr_units is not None],
                      args.permutations)
    out += ["F1 by ISO week:", "", "| week | trades | R | $ |", "|---|---|---|---|"]
    by_week = defaultdict(list)
    for t in trades["F1"]:
        y, w, _ = t.session.isocalendar()
        by_week[f"{y}-W{w:02d}"].append(t)
    for w in sorted(by_week):
        ts = by_week[w]
        out.append(f"| {w} | {len(ts)} | {sum(t.r for t in ts):+.1f} | {sum(t.net for t in ts):+,.0f} |")
    with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(out) + "\n")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()

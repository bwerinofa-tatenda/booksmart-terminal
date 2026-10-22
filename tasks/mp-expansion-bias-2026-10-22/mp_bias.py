"""A Master Pattern 15m-expansion bias on CFD proxies (tasks/mp-expansion-bias-2026-10-22.md).

Read-only: it reads the MasterPattern project's CSVs and the news calendar, and writes one report file.
"""
import argparse
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import NamedTuple

import candle_bias as cb
import pandas as pd

MP_ROOT = Path(r"C:\Users\Tatenda Bwerinofa\Projects\MasterPattern")
sys.path.insert(0, str(MP_ROOT / "research"))
from replicate import master_pattern  # noqa: E402

bb = cb.bb
PROXY = {"GC": "XAUUSD", "NQ": "US100"}
SERVER_UTC_OFFSET_S = 3 * 3600  # EEST; the offset probe in the plan measured +3 over the window
M15_S = 900
FIRST, LAST = date(2026, 7, 21), date(2026, 10, 20)
SIDE = {1: "LONG", -1: "SHORT"}
NEVER = float("inf")


class Expansion(NamedTuple):
    known: int       # close of the expansion bar
    side: str        # liquidity below is LONG, above is SHORT
    line_end: float  # close of the bar that trades through the liquidity line; known when there is no line


def read_proxy(asset, tf, first, last):
    raw = pd.read_csv(MP_ROOT / "market data" / asset / f"{asset}_{tf}.csv",
                      usecols=["time", "open", "high", "low", "close"], engine="pyarrow")
    epoch = pd.to_datetime(raw["time"], format="%Y.%m.%d %H:%M").astype("int64") // 10**9 - SERVER_UTC_OFFSET_S
    keep = (epoch >= int(datetime.combine(first, datetime.min.time(), timezone.utc).timestamp())) & (
        epoch < int(datetime.combine(last + timedelta(days=1), datetime.min.time(), timezone.utc).timestamp()))
    raw, epoch = raw[keep], epoch[keep]
    return [bb.Bar(int(e), float(o), float(h), float(lo), float(c))
            for e, o, h, lo, c in zip(epoch, raw["open"], raw["high"], raw["low"], raw["close"], strict=True)]


def expansions(asset, first, last):
    """Every emitted M15 expansion with its liquidity line's life, by replicate.py's own touch rule."""
    bars = read_proxy(asset, "M15", first, last)
    trace = {}
    master_pattern([b.open for b in bars], [b.high for b in bars], [b.low for b in bars],
                   [b.close for b in bars], trace=trace)
    out = []
    for i, d, _level, liq, _kind in trace["events"]:
        end = NEVER
        for j in range(i, len(bars)):
            if (bars[j].low < liq) if d == 1 else (bars[j].high > liq):
                end = bars[j].epoch + M15_S
                break
        out.append(Expansion(bars[i].epoch + M15_S, SIDE[d], end))
    return out


def mp_runs(bars, events, live_line):
    """One answered run per 15m close: the latest expansion's side, NONE while its line is gone if live_line."""
    known = [e.known for e in events]
    first_mark = (bars[0].epoch // M15_S + 1) * M15_S
    runs = []
    for m in range(first_mark, bars[-1].epoch + 60 + 1, M15_S):
        i = bisect_right(known, m) - 1
        side = "NONE"
        if i >= 0 and (not live_line or m < events[i].line_end):
            side = events[i].side
        runs.append(bb.Run(m + cb.GENERATED_AFTER_S, m, "answered", side))
    return runs


READINGS = {"line live": True, "latest expansion": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    parser.add_argument("--permutations", type=int, default=bb.PERMUTATIONS)
    args = parser.parse_args()
    news = sorted({float(r["event_time"]) for r in bb.query(bb.EVENTS_SQL)})
    warm = FIRST - timedelta(days=cb.WARMUP_DAYS)
    coverage = ["| reading | product | proxy | sessions | expansions | marks | LONG | SHORT | NONE |",
                "|---|---|---|---|---|---|---|---|---|"]
    outcomes = {r: [] for r in READINGS}
    trades = {(r, k): [] for r in READINGS for k in cb.STRATEGIES}
    for product, asset in PROXY.items():
        events = expansions(asset, FIRST - timedelta(days=60), LAST + timedelta(days=1))
        bars = read_proxy(asset, "M1", warm, LAST + timedelta(days=1))
        n_exp = sum(1 for e in events if FIRST <= bb.session_date(e.known) <= LAST)
        for reading, live_line in READINGS.items():
            runs = mp_runs(bars, events, live_line)
            kept = [r for r in runs if FIRST <= bb.session_date(r.as_of) <= LAST and bb.session_date(r.as_of).weekday() < 5]
            sides = Counter(r.side for r in kept)
            coverage.append(f"| {reading} | {product} | {asset} | {len({bb.session_date(r.as_of) for r in kept})} | {n_exp} | "
                            f"{len(kept)} | {sides['LONG']} | {sides['SHORT']} | {sides['NONE']} |")
            outcomes[reading] += [o for o in bb.forward_outcomes(product, runs, bars) if FIRST <= o.session <= LAST]
            for label, keywords in cb.STRATEGIES.items():
                trades[(reading, label)] += [t for t in cb.simulate(product, runs, bars, news, keywords)
                                             if FIRST <= t.session <= LAST]

    out = ["# Master Pattern 15m-expansion bias on CFD proxies: results (rev 2)", "",
           f"Generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M}Z by `tasks/mp-expansion-bias-2026-10-22/mp_bias.py`. "
           "Plan: `tasks/mp-expansion-bias-2026-10-22.md`. GC is XAUUSD and NQ is US100 (FBS feed), "
           "traded with the futures' micro specs. No filters: the bias is the expansion alone.", "",
           "Readings: **line live** is the latest expansion's side only while its liquidity line is drawn and "
           "untouched; **latest expansion** is its side until the next expansion.", "", *coverage, "",
           "## Part A: the 60-minute move after each directional run, in ATR, signed by the bias", "", *cb.VERDICT_HEAD]
    for reading in READINGS:
        out += cb.part_a_rows(outcomes[reading], reading)
    out += ["", "## F1 to F3 (Asia C1, London K1, US off; 2 micros; $0.50 a side)", "", *cb.STRAT_HEAD]
    for reading in READINGS:
        for label in cb.STRATEGIES:
            out += cb.strategy_rows(f"{label} {reading}", trades[(reading, label)])
    for reading in READINGS:
        f1 = trades[(reading, "F1")]
        out += ["", f"## Timing, {reading}", ""]
        out += bb._timing("F1 R per trade", [bb.Obs(t.fill_time, t.r) for t in f1], args.permutations)
        out += bb._timing("Part A, directional runs, ATR",
                          [bb.Obs(o.when, o.atr_units) for o in outcomes[reading]
                           if o.side != "NONE" and o.atr_units is not None], args.permutations)
        out += ["F1 by ISO week:", "", "| week | trades | R | $ |", "|---|---|---|---|"]
        by_week = defaultdict(list)
        for t in f1:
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

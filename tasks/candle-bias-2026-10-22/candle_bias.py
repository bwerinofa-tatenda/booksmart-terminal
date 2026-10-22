"""A candles-only 30m bias, on the front-month history and against the model (tasks/candle-bias-2026-10-22.md).

Read-only: it queries minute bars and writes one report file.
"""
import argparse
import contextlib
import io
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import date, datetime, time, timedelta, timezone
from typing import NamedTuple

with contextlib.redirect_stdout(io.StringIO()):
    import extend_probe as ep
from booksmart.indicators.candles import model as cm
from booksmart.outlook.facts import PRODUCTS as FACTS

bb, fp = ep.bb, ep.fp
GENERATED_AFTER_S = 120
WARMUP_DAYS = 4
WINDOWS = {
    "GC": [("GCM6", date(2026, 3, 23), date(2026, 5, 26)), ("GCQ6", date(2026, 5, 27), date(2026, 7, 28)),
           ("GCZ6", date(2026, 8, 2), date.today())],
    "NQ": [("NQU6", date(2026, 6, 15), date(2026, 9, 14)), ("NQZ6", date(2026, 9, 18), date.today())],
}
FRAMING = {"Asia": "C1", "London": "K1"}
STRATEGIES = {"F1": {}, "F2": {"adds": True}, "F3": dict(bb.CASES)["C2"]}
COMPARE_FROM = date(2026, 9, 21)
SIDE = {"UP": "LONG", "DOWN": "SHORT"}


class CBar(NamedTuple):
    epoch: int
    open: float
    high: float
    low: float
    close: float
    volume: int = 0
    bid_volume: int = 0
    ask_volume: int = 0


def name_of(candle):
    return cm.classify_candle(cm.shape_of(candle)) if candle else "NO_CONTROL"


def at_ny(day, minutes):
    return int(datetime.combine(day, time(minutes // 60, minutes % 60), bb.NY).timestamp())


def candle_runs(product, bars):
    """One answered run per closed 30m candle, by the rule in the plan."""
    t3, (cash_lo, cash_hi) = FACTS[product]["t3"], FACTS[product]["cash"]
    sessions = defaultdict(list)
    for b in bars:
        sessions[bb.session_date(b.epoch)].append(CBar(b.epoch, b.open, b.high, b.low, b.close))
    runs, prior, last_4h = [], None, None
    for s in sorted(sessions):
        cur = sessions[s]
        start, end = at_ny(s - timedelta(days=1), 18 * 60), at_ny(s, 17 * 60)
        c15 = {c.end_epoch: c for c in cm.build_candles(cur, "15m", start, end)}
        c4h = cm.build_candles(cur, "4h", start, end)
        fixed = []
        if prior:
            fixed += [max(b.high for b in prior), min(b.low for b in prior)]
            pc = [b for b in prior if cash_lo <= (bb._ny(b.epoch).hour * 60 + bb._ny(b.epoch).minute) < cash_hi]
            if pc:
                fixed += [max(b.high for b in pc), min(b.low for b in pc)]
        cash_open = at_ny(s, cash_lo)
        overnight = [b for b in cur if b.epoch < cash_open]
        on_levels = [max(b.high for b in overnight), min(b.low for b in overnight)] if overnight else []
        for c in cm.build_candles(cur, "30m", start, end):
            m = c.end_epoch
            closed_4h = [x for x in c4h if x.end_epoch <= m]
            h4 = closed_4h[-1] if closed_4h else last_4h
            levels = fixed + (on_levels if m > cash_open else [])
            runs.append(bb.Run(m + GENERATED_AFTER_S, m, "answered", rule(c, h4, c15.get(m), levels, t3)))
        if c4h:
            last_4h = c4h[-1]
        prior = cur
    return runs


def rule(c30, h4, c15, levels, t3):
    lean = cm.lean_of(name_of(c30))
    if lean == "NONE":
        return "NONE"
    if cm.lean_of(name_of(h4)) not in ("NONE", lean):
        return "NONE"
    veto = name_of(c15)
    if (lean, veto) in (("UP", "SELLERS_IN_CONTROL"), ("DOWN", "BUYERS_IN_CONTROL")):
        return "NONE"
    price = c30.close
    for level in levels:
        gap = level - price if lean == "UP" else price - level
        if 0 < gap <= t3:
            return "NONE"
    return SIDE[lean]


def simulate(product, runs, bars, events, keywords):
    """F1's framing on one tape: Asia every signal, London against the prior session, US off."""
    epochs = [b.epoch for b in bars]
    ohlc = {}
    for b in bars:
        key = bb.session_date(b.epoch)
        ohlc[key] = (ohlc[key][0] if key in ohlc else b.open, b.close)
    order = sorted(ohlc)

    def allowed(side, fill_time):
        i = bisect_left(epochs, fill_time)
        if i == len(epochs):
            return True
        start = epochs[i]
        framing = FRAMING.get(fp.phase(start), "off")
        if framing == "off":
            return False
        if framing == "K1":
            s = bb.session_date(start)
            k = order.index(s) if s in order else 0
            if k == 0:
                return True
            o, c = ohlc[order[k - 1]]
            return not (c - o) or (c - o > 0) != (side == "LONG")
        return True

    original = bb._rearmed

    def rearmed(buckets, sig, prior, episode):
        fill_time = max(sig.end, bb._ceil_minute(sig.run.generated_at))
        return allowed(sig.side, fill_time) and original(buckets, sig, prior, episode)

    bb._rearmed = rearmed
    try:
        return bb.simulate(product, runs, bars, events, **keywords).trades
    finally:
        bb._rearmed = original


def load_bars(contract, first, last):
    lo = datetime.combine(first - timedelta(days=WARMUP_DAYS), time(0), timezone.utc)
    hi = datetime.combine(last + timedelta(days=1), time(23, 59), timezone.utc)
    sql = (f"COPY (SELECT extract(epoch FROM timestamp)::bigint AS epoch, open, high, low, close "
           f"FROM public.minute_bars WHERE instrument = '{contract}' AND timestamp >= '{lo.isoformat()}' "
           f"AND timestamp <= '{hi.isoformat()}' ORDER BY timestamp) TO STDOUT WITH CSV HEADER")
    return [bb.Bar(int(r["epoch"]), float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"]))
            for r in bb.query(sql)]


def median_session(sessions):
    ordered = sorted(set(sessions))
    return ordered[(len(ordered) - 1) // 2]


def verdict_row(label, values, sessions):
    if not values:
        return f"| {label} | 0 | | | | | | |"
    v = bb.edge_verdict(values, sessions, median_session(sessions))
    return (f"| {label} | {v.n} | {v.sessions} | {v.mean:+.3f} | {v.t:+.2f} | {v.discovery_mean:+.3f} | "
            f"{v.holdout_mean:+.3f} | {'yes' if v.edge else 'no'} |")


VERDICT_HEAD = ["| scope | n | sessions | mean | t (clustered) | first half | second half | edge |",
                "|---|---|---|---|---|---|---|---|"]


def part_a_rows(outcomes, label):
    rows = []
    for scope, keep in ((f"{label} pooled", lambda o: True), (f"{label} GC", lambda o: o.product == "GC"),
                        (f"{label} NQ", lambda o: o.product == "NQ"),
                        (f"{label} LONG", lambda o: o.side == "LONG"), (f"{label} SHORT", lambda o: o.side == "SHORT")):
        cell = [o for o in outcomes if o.side != "NONE" and o.atr_units is not None and keep(o)]
        rows.append(verdict_row(scope, [o.atr_units for o in cell], [o.session for o in cell]))
    return rows


def strategy_rows(label, trades):
    rows = []
    for scope, keep in (("pooled", lambda t: True), ("GC", lambda t: t.product == "GC"), ("NQ", lambda t: t.product == "NQ")):
        ts = [t for t in trades if keep(t)]
        if not ts:
            continue
        s, p = bb.trade_stats(ts), bb.portfolio_stats(ts)
        v = bb.edge_verdict([t.r for t in ts], [t.session for t in ts], median_session([t.session for t in ts]))
        pf = f"{s.profit_factor:.2f}" if s.profit_factor is not None else "n/a"
        rows.append(f"| {label} | {scope} | {len(ts)} | {s.win_rate:.0%} | {s.total_r:+.1f} | {s.total_usd:+,.0f} | "
                    f"{v.mean:+.3f} ({v.t:+.2f}) | {v.discovery_mean:+.3f} / {v.holdout_mean:+.3f} | {pf} | "
                    f"{p.max_dd_usd:,.0f} | {'yes' if v.edge else 'no'} |")
    return rows


STRAT_HEAD = ["| algo | scope | trades | win % | total R | $ | mean R (t) | halves | PF | max DD $ | edge |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]


def in_window(session, first, last):
    return first <= session <= last


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    parser.add_argument("--permutations", type=int, default=bb.PERMUTATIONS)
    args = parser.parse_args()
    events = ep.live.events
    out = ["# Candles-only 30m bias: results", "",
           f"Generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M}Z by `tasks/candle-bias-2026-10-22/candle_bias.py`. "
           "Plan and rule: `tasks/candle-bias-2026-10-22.md`.", ""]

    # -- history ----------------------------------------------------------------
    hist_runs, hist_outcomes, hist_trades = [], [], {k: [] for k in STRATEGIES}
    coverage = ["| product | contract | sessions | first | last | runs | LONG | SHORT | NONE |", "|---|---|---|---|---|---|---|---|---|"]
    for product, windows in WINDOWS.items():
        for contract, first, last in windows:
            bars = load_bars(contract, first, last)
            runs = [r for r in candle_runs(product, bars) if in_window(bb.session_date(r.as_of), first, last)]
            sides = Counter(r.side for r in runs)
            sess = sorted({bb.session_date(r.as_of) for r in runs})
            coverage.append(f"| {product} | {contract} | {len(sess)} | {sess[0]} | {sess[-1]} | {len(runs)} | "
                            f"{sides['LONG']} | {sides['SHORT']} | {sides['NONE']} |")
            hist_runs += [(product, r) for r in runs]
            hist_outcomes += [o for o in bb.forward_outcomes(product, runs, bars) if in_window(o.session, first, last)]
            for label, keywords in STRATEGIES.items():
                hist_trades[label] += [t for t in simulate(product, runs, bars, events, keywords)
                                       if in_window(t.session, first, last)]
    out += ["## 1. History: every front-month session", "", *coverage, "",
            "Before July 2026 the calendar holds no USD events, so the news guard does nothing there.", "",
            "### Part A: the 60-minute move after each directional run, in ATR, signed by the bias", "",
            *VERDICT_HEAD, *part_a_rows(hist_outcomes, "candle rule"), "",
            "### F1 to F3 (Asia C1, London K1, US off; 2 micros; engine fees $0.50 a side)", "", *STRAT_HEAD]
    for label in STRATEGIES:
        out += strategy_rows(label, hist_trades[label])
    out += ["", "F1 by month:", "", "| month | trades | R | $ |", "|---|---|---|---|"]
    by_month = defaultdict(list)
    for t in hist_trades["F1"]:
        by_month[t.session.strftime("%Y-%m")].append(t)
    for m in sorted(by_month):
        ts = by_month[m]
        out.append(f"| {m} | {len(ts)} | {sum(t.r for t in ts):+.1f} | {sum(t.net for t in ts):+,.0f} |")

    # -- comparison with the model ----------------------------------------------
    model_runs = {p: [r for r in ep.replay_runs[p] if r.generated_at < ep.BOUNDARY]
                  + [r for r in ep.live.runs[p] if r.generated_at >= ep.BOUNDARY] for p in fp.PRODUCTS}
    last_session = max(bb.session_date(r.as_of) for p in fp.PRODUCTS for r in model_runs[p])
    agree = ["| product | marks in both | same side | opposite | model side, rule NONE | rule side, model NONE | both NONE | "
             "model LONG/SHORT/NONE | rule LONG/SHORT/NONE |", "|---|---|---|---|---|---|---|---|---|"]
    cmp_outcomes = {"model": [], "candle rule": []}
    cmp_trades = {(src, k): [] for src in ("model", "candle rule") for k in STRATEGIES}
    for p in fp.PRODUCTS:
        bars = ep.live.bars[p]
        rule_runs = candle_runs(p, bars)
        sources = {
            "model": [r for r in model_runs[p] if COMPARE_FROM <= bb.session_date(r.as_of) <= last_session],
            "candle rule": [r for r in rule_runs if COMPARE_FROM <= bb.session_date(r.as_of) <= last_session],
        }
        marks = {src: {int(r.as_of // 1800 * 1800): r.side for r in runs} for src, runs in sources.items()}
        both = sorted(set(marks["model"]) & set(marks["candle rule"]))
        pairs = Counter()
        for m in both:
            a, b = marks["model"][m], marks["candle rule"][m]
            pairs["same" if a == b != "NONE" else "opp" if "NONE" not in (a, b) else
                  "model" if b == "NONE" and a != "NONE" else "rule" if a == "NONE" and b != "NONE" else "none"] += 1
        ms, rs = Counter(marks["model"][m] for m in both), Counter(marks["candle rule"][m] for m in both)
        agree.append(f"| {p} | {len(both)} | {pairs['same']} | {pairs['opp']} | {pairs['model']} | {pairs['rule']} | "
                     f"{pairs['none']} | {ms['LONG']}/{ms['SHORT']}/{ms['NONE']} | {rs['LONG']}/{rs['SHORT']}/{rs['NONE']} |")
        for src, runs in sources.items():
            cmp_outcomes[src] += bb.forward_outcomes(p, runs, bars)
            for label, keywords in STRATEGIES.items():
                cmp_trades[(src, label)] += simulate(p, runs, bars, ep.live.events, keywords)
    control = ["| algo | extend_probe trades, R | this harness, model runs: trades, R |", "|---|---|---|"]
    for label in STRATEGIES:
        a = [t for t in ep.extended[label] if COMPARE_FROM <= t.session <= last_session]
        b = cmp_trades[("model", label)]
        control.append(f"| {label} | {len(a)}, {sum(t.r for t in a):+.2f} | {len(b)}, {sum(t.r for t in b):+.2f} |")
    out += ["", f"## 2. The model's bias and the candle rule, sessions {COMPARE_FROM} to {last_session}", "",
            "Same bars for both (extend_probe's). Model runs: the on-mark replay to 10-19 21:30Z, live after.", "",
            "### Agreement, mark by mark", "", *agree, "",
            "### Control: this harness reproduces extend_probe's model trades", "", *control, "",
            "### Part A, both", "", *VERDICT_HEAD]
    for src, outs in cmp_outcomes.items():
        out += part_a_rows(outs, src)
    out += ["", "### F1 to F3, both", "", *STRAT_HEAD]
    for label in STRATEGIES:
        for src in ("model", "candle rule"):
            out += strategy_rows(f"{label} {src}", cmp_trades[(src, label)])

    # -- timing -----------------------------------------------------------------
    out += ["", "## 3. Timing, history", ""]
    out += bb._timing("F1 R per trade", [bb.Obs(t.fill_time, t.r) for t in hist_trades["F1"]], args.permutations)
    out += bb._timing("Part A, directional runs, ATR",
                      [bb.Obs(o.when, o.atr_units) for o in hist_outcomes if o.side != "NONE" and o.atr_units is not None],
                      args.permutations)
    out += ["F1 by ISO week:", "", "| week | trades | R | $ |", "|---|---|---|---|"]
    by_week = defaultdict(list)
    for t in hist_trades["F1"]:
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

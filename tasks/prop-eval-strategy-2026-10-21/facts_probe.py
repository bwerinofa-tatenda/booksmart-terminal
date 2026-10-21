"""Mechanical facts about F1 and F3 that a funded-account strategy has to fit. Not a backtest.

Reads the trades `extend_probe` builds (replay to session 10-19, live runs after) and reports risk per
trade in dollars, peak open micros across GC and NQ, holds past the firms' flat times, exit reasons,
and fill-minute exits. Run from the repo root with PYTHONPATH=scripts;src;tasks/bias-backtest-optimise-2026-10-21.
"""
import contextlib
import io
import statistics
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import timedelta

with contextlib.redirect_stdout(io.StringIO()):
    import extend_probe as ep
bb = ep.bb


def opens(t):
    """(time, +micros) for each entry and (time, -micros) for each leg's exit."""
    out = [(t.fill_time, sum(leg.micros for leg in t.legs))]
    out += [(a.fill_time, sum(leg.micros for leg in a.legs)) for a in t.adds]
    out += [(leg.time, -leg.micros) for leg in t.all_legs]
    return out


def crosses(t, hour, minute, weekday=None):
    """Whether the trade is open at hour:minute New York time on any day (or only that weekday)."""
    start, end = bb._ny(t.fill_time), bb._ny(t.exit_time)
    day = start.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if day <= start:
        day += timedelta(days=1)
    while day < end:
        if weekday is None or day.weekday() == weekday:
            return True
        day += timedelta(days=1)
    return False


def q(values, p):
    return statistics.quantiles(values, n=100)[p - 1] if len(values) > 1 else values[0]


def equity_path(ts):
    """Per minute, the account's realized plus open P&L at the adverse extreme and at the close.

    Every open leg of both products is marked by `bb._marks`, the same marking `account_touches` uses.
    """
    updates = defaultdict(list)
    for k, t in enumerate(ts):
        bars = ep.live.bars[t.product]
        epochs = [b.epoch for b in bars]
        for j in range(bisect_left(epochs, t.fill_time), len(bars)):
            if bars[j].epoch >= t.exit_time:
                break
            updates[bars[j].epoch].append((k, *bb._marks(t, bars[j], bb.SPECS[t.product])))
        updates[t.exit_time].append((k, t.net, t.net))
    worst, close = defaultdict(float), defaultdict(float)
    worst_sum = close_sum = 0.0
    out = []
    for m in sorted(updates):
        for k, w, c in updates[m]:
            worst_sum += w - worst[k]
            close_sum += c - close[k]
            worst[k], close[k] = w, c
        out.append((m, worst_sum, close_sum))
    return out


print("### Risk per trade, first entry (2 micros), dollars\n")
print("| case | product | trades | p10 | median | p90 | max | share over $250 |\n|---|---|---|---|---|---|---|---|")
for label in ("F1", "F3"):
    for p in ep.fp.PRODUCTS:
        r = sorted(bb.SPECS[p].point_value * t.stop_distance * (t.legs[0].micros + t.legs[1].micros)
                   for t in ep.extended[label] if t.product == p)
        print(f"| {label} | {p} | {len(r)} | {q(r, 10):.0f} | {statistics.median(r):.0f} | {q(r, 90):.0f} | "
              f"{max(r):.0f} | {sum(x > 250 for x in r) / len(r):.0%} |")

print("\n### Exposure, holds and exits\n")
print("| case | peak open micros, both products | sessions | trades per session | open at 16:10 ET | "
      "open at 17:00 ET Friday | max entries in a trade | exits in the fill minute |\n|---|---|---|---|---|---|---|---|")
for label in ("F1", "F3"):
    ts = ep.extended[label]
    level = peak = 0
    for _, d in sorted((e for t in ts for e in opens(t)), key=lambda e: (e[0], e[1])):
        level += d
        peak = max(peak, level)
    sessions = len({t.session for t in ts})
    fill_minute = sum(min(leg.time for leg in t.legs) <= t.fill_time + 60 for t in ts)
    print(f"| {label} | {peak} | {sessions} | {len(ts) / sessions:.1f} | {sum(crosses(t, 16, 10) for t in ts)} | "
          f"{sum(crosses(t, 17, 0, weekday=4) for t in ts)} | {max(t.entries for t in ts)} | {fill_minute} |")

print("\n### Leg exit reasons\n")
print("| case | " + " | ".join(r for r in ("tp1", "tp2", "stop", "breakeven", "flip", "news", "data_end")) + " |")
print("|---|" + "---|" * 7)
for label in ("F1", "F3"):
    c = Counter(leg.reason for t in ep.extended[label] for leg in t.all_legs)
    print(f"| {label} | " + " | ".join(str(c[r]) for r in ("tp1", "tp2", "stop", "breakeven", "flip", "news",
                                                             "data_end")) + " |")

print("\n### Drawdown on exit equity, as the earlier summary reported it\n")
print("| case | max DD $ | max DD R |\n|---|---|---|")
for label in ("F1", "F3"):
    ts = ep.extended[label]
    print(f"| {label} | {bb.portfolio_stats(ts).max_dd_usd:,.0f} | {bb.trade_stats(ts).max_drawdown_r:.1f} |")

print("\n### Daily P&L, both products in one account, dollars\n")
print("| case | sessions | total | mean | sd | worst | p10 | median | p90 | best | best day / total | losing days | "
      "days of $150+ |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for label in ("F1", "F3"):
    days = defaultdict(float)
    for t in ep.extended[label]:
        days[t.session] += t.net
    v = sorted(days.values())
    print(f"| {label} | {len(v)} | {sum(v):,.0f} | {statistics.mean(v):,.0f} | {statistics.stdev(v):,.0f} | "
          f"{v[0]:,.0f} | {q(v, 10):,.0f} | {statistics.median(v):,.0f} | {q(v, 90):,.0f} | {v[-1]:,.0f} | "
          f"{v[-1] / sum(v):.0%} | {sum(x < 0 for x in v)} | {sum(x >= 150 for x in v)} |")

# Topstep's round trip per micro, commission plus exchange and NFA, read 2026-10-21 from
# help.topstep.com/en/articles/8284213. The engine charges 2 * COMMISSION.
TOPSTEP_RT = {"GC": 1.92, "NQ": 1.22}
print("\n### The edge at Topstep's fees instead of the engine's $1.00 round trip\n")
print("| case | micros round-tripped | extra cost $ | total $ at the engine's fee | at Topstep's | mean R (t) | "
      "holdout mean R | at Topstep's fees: mean R (t) | holdout mean R |\n|---|---|---|---|---|---|---|---|---|")
for label in ("F1", "F3"):
    ts = ep.extended[label]
    extra = [sum(leg.micros for leg in t.all_legs) * (TOPSTEP_RT[t.product] - 2 * bb.COMMISSION) for t in ts]
    risk = [t.stop_distance * bb.SPECS[t.product].point_value * (t.legs[0].micros + t.legs[1].micros) for t in ts]
    sessions = [t.session for t in ts]
    before = bb.edge_verdict([t.r for t in ts], sessions, bb.REPLAY_DISCOVERY_LAST)
    after = bb.edge_verdict([(t.net - x) / r for t, x, r in zip(ts, extra, risk, strict=True)], sessions,
                            bb.REPLAY_DISCOVERY_LAST)
    print(f"| {label} | {sum(t.micros for t in ts)} | {sum(extra):,.0f} | {sum(t.net for t in ts):,.0f} | "
          f"{sum(t.net for t in ts) - sum(extra):,.0f} | {before.mean:+.3f} ({before.t:+.2f}) | "
          f"{before.holdout_mean:+.3f} | {after.mean:+.3f} ({after.t:+.2f}) | {after.holdout_mean:+.3f} |")

print("\n### Drawdown with open positions marked at the adverse extreme each minute, dollars\n")
print("| case | below the best end-of-day balance (EOD trailing) | below the running close-marked high "
      "(intraday trailing, a lower bound) | worst fall inside one session | p90 session's worst fall |\n"
      "|---|---|---|---|---|")
for label in ("F1", "F3"):
    path = equity_path(ep.extended[label])
    eod_high = run_high = 0.0
    eod_dd = intra_dd = 0.0
    session_low = {}
    start = {}
    balance = 0.0
    current = None
    for m, w, c in path:
        day = bb.session_date(m)
        if day != current:
            eod_high, current = max(eod_high, balance), day
            start[day] = balance
        eod_dd = max(eod_dd, eod_high - w)
        intra_dd = max(intra_dd, run_high - w)
        run_high = max(run_high, c)
        session_low[day] = min(session_low.get(day, 0.0), w - start[day])
        balance = c
    falls = sorted(-x for x in session_low.values())
    print(f"| {label} | {eod_dd:,.0f} | {intra_dd:,.0f} | {falls[-1]:,.0f} | {q(falls, 90):,.0f} |")

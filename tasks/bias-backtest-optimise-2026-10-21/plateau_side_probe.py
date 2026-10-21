"""Plateau follow-up: was the second half's problem the side the bias picked?"""
from collections import defaultdict

import bias_backtest as bb

PATH = "D:/booksmart-data/research/bias_replay_2026-10-19.jsonl"
PRODUCTS = ("GC", "NQ")
LAST = bb.REPLAY_DISCOVERY_LAST
runs, _ = bb.read_runs(PATH)
data = bb.load(runs)


def h(session):
    return "first" if session <= LAST else "second"


print("| product | half | group | n | total R | mean R | win % |")
print("|---|---|---|---|---|---|---|")
for p in PRODUCTS:
    bars = data.bars[p]
    sess = defaultdict(list)
    for b in bars:
        sess[bb.session_date(b.epoch)].append(b)
    move = {s: bs[-1].close - bs[0].open for s, bs in sess.items()}
    cells = defaultdict(list)
    for t in bb.simulate(p, runs[p], bars, data.events).trades:
        sign = 1 if t.side == "LONG" else -1
        cells[(h(t.session), t.side)].append(t)
        with_day = sign * move[t.session] > 0
        cells[(h(t.session), "with the session's net move" if with_day else "against it")].append(t)
    for key in sorted(cells):
        ts = cells[key]
        r = [t.r for t in ts]
        print(f"| {p} | {key[0]} | {key[1]} | {len(r)} | {sum(r):+.1f} | {sum(r) / len(r):+.3f} | "
              f"{100 * sum(t.net > 0 for t in ts) / len(ts):.0f} |")
    up = sum(1 for s, m in move.items() if m > 0 and s >= min(move))
    print(f"| {p} | all | sessions up / down | {up} / {len(move) - up} |  |  |  |")
    outs = [o for o in bb.forward_outcomes(p, runs[p], bars) if o.side != "NONE" and o.atr_units is not None]
    for half in ("first", "second"):
        xs = [o.atr_units for o in outs if h(o.session) == half]
        longs = sum(o.side == "LONG" for o in outs if h(o.session) == half)
        print(f"| {p} | {half} | the bias alone, 60 min, ATR | {len(xs)} | {sum(xs):+.1f} | "
              f"{sum(xs) / len(xs):+.3f} | {100 * sum(x > 0 for x in xs) / len(xs):.0f} (longs {longs}) |")

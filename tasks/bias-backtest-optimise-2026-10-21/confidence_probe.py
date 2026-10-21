"""Do HIGH-confidence 30m biases do better than LOW ones? Part A moves and C1 trades by confidence."""
import json
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import datetime

import bias_backtest as bb

PATH = "D:/booksmart-data/research/bias_replay_2026-10-19.jsonl"
PRODUCTS = ("GC", "NQ")
ORDER = ("HIGH", "MEDIUM", "LOW", "?")

confidence = {}
with open(PATH, encoding="utf-8") as handle:
    for line in handle:
        if line.strip():
            row = json.loads(line)
            key = (row["instrument"][:2].upper(), datetime.fromisoformat(row["generated_at"]).timestamp())
            confidence[key] = row.get("confidence") or "?"

runs, _ = bb.read_runs(PATH)
data = bb.load(runs)


def table(title, cells, value, unit):
    print(f"\n### {title}\n")
    print(f"| confidence | n | mean {unit} (t) | total {unit} | win % | disc mean (n) | hold mean (n) |")
    print("|---|---|---|---|---|---|---|")
    for c in ORDER:
        items = cells.get(c)
        if not items:
            continue
        v = [value(x) for x in items]
        d = [value(x) for x in items if x.session <= bb.REPLAY_DISCOVERY_LAST]
        h = [value(x) for x in items if x.session > bb.REPLAY_DISCOVERY_LAST]
        t_ = bb.clustered_t(v, [x.session for x in items])
        win = 100 * sum(x > 0 for x in v) / len(v)
        dm = f"{sum(d) / len(d):+.3f} ({len(d)})" if d else "-"
        hm = f"{sum(h) / len(h):+.3f} ({len(h)})" if h else "-"
        print(f"| {c} | {len(v)} | {sum(v) / len(v):+.3f} ({t_:+.2f}) | {sum(v):+.1f} | {win:.0f} | {dm} | {hm} |")


mix = Counter()
moves = defaultdict(list)
trades = defaultdict(list)
for p in PRODUCTS:
    for r in runs[p]:
        if r.side != "NONE":
            mix[(p, confidence[(p, r.generated_at)])] += 1
    for o in bb.forward_outcomes(p, runs[p], data.bars[p]):
        if o.side != "NONE" and o.atr_units is not None:
            moves[confidence[(p, o.when)]].append(o)
    times = [r.generated_at for r in runs[p]]
    for t in bb.simulate(p, runs[p], data.bars[p], data.events).trades:
        run = runs[p][bisect_right(times, t.fill_time) - 1]
        trades[confidence[(p, run.generated_at)]].append(t)

print("LONG/SHORT runs by confidence:", dict(sorted(mix.items())))
table("Part A: 60-minute move after a LONG or SHORT bias, ATR units, GC + NQ", moves, lambda o: o.atr_units, "ATR")
table("C1 trades by the confidence of the bias in force at the fill, GC + NQ", trades, lambda t: t.r, "R")

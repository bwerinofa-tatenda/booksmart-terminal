"""With no loss limit: does a trade's result depend on the losses before it in the session?"""
from collections import defaultdict

import bias_backtest as bb

PATH = "D:/booksmart-data/research/bias_replay_2026-10-19.jsonl"
PRODUCTS = ("GC", "NQ")
runs, _ = bb.read_runs(PATH)
data = bb.load(runs)

cells = defaultdict(list)
for p in PRODUCTS:
    trades = bb.simulate(p, runs[p], data.bars[p], data.events, daily_limit=False).trades
    by_session = defaultdict(list)
    for t in trades:
        by_session[t.session].append(t)
    for ts in by_session.values():
        ts.sort(key=lambda t: t.fill_time)
        losses = streak = 0
        cum = 0.0
        for t in ts:
            cells[("losses before it in the session", "3+" if losses >= 3 else str(losses))].append(t)
            cells[("losses in a row just before it", "2+" if streak >= 2 else str(streak))].append(t)
            band = "<= -3R" if cum <= -3 else "-3R to 0" if cum < 0 else ">= 0"
            cells[("session R before it", band)].append(t)
            if t.net < 0:
                losses += 1
                streak += 1
            else:
                streak = 0
            cum += t.r

print("| question | group | n | mean R | total R | win % | disc mean R (n) | hold mean R (n) |")
print("|---|---|---|---|---|---|---|---|")
for (k, v), ts in sorted(cells.items()):
    r = [t.r for t in ts]
    d = [t.r for t in ts if t.session <= bb.REPLAY_DISCOVERY_LAST]
    h = [t.r for t in ts if t.session > bb.REPLAY_DISCOVERY_LAST]
    t_ = bb.clustered_t(r, [t.session for t in ts])
    win = 100 * sum(t.net > 0 for t in ts) / len(ts)
    print(f"| {k} | {v} | {len(r)} | {sum(r) / len(r):+.3f} (t {t_:+.2f}) | {sum(r):+.1f} | {win:.0f} | "
          f"{sum(d) / len(d):+.3f} ({len(d)}) | {sum(h) / len(h):+.3f} ({len(h)}) |")

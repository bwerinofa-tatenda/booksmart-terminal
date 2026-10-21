"""Why the base case's equity stops rising after 2026-10-02: halves compared, plus a chance control."""
import random
import statistics as st
from collections import defaultdict

import bias_backtest as bb

PATH = "D:/booksmart-data/research/bias_replay_2026-10-19.jsonl"
PRODUCTS = ("GC", "NQ")
LAST = bb.REPLAY_DISCOVERY_LAST
runs, _ = bb.read_runs(PATH)
data = bb.load(runs)
base = {p: bb.simulate(p, runs[p], data.bars[p], data.events).trades for p in PRODUCTS}


def h(session):
    return "first" if session <= LAST else "second"


print("## Trades by half (GC + NQ, base)\n")
print("| half | product | trades | sessions | win % | TP1 % | full stop % | mean win R | mean loss R | total R | median ATR | 3rd-loss sessions |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")
for p in PRODUCTS + ("both",):
    for half in ("first", "second"):
        ts = [t for q in PRODUCTS if p in (q, "both") for t in base[q] if h(t.session) == half]
        sess = {(t.session, t.product) for t in ts}
        wins = [t.r for t in ts if t.net > 0]
        losses = [t.r for t in ts if t.net <= 0]
        third = 0
        for s in sess:
            third += sum(t.net < 0 for t in ts if (t.session, t.product) == s) >= bb.MAX_LOSSES
        print(
            f"| {half} | {p} | {len(ts)} | {len(sess)} | {100 * len(wins) / len(ts):.0f} | "
            f"{100 * sum(t.tp1_hit for t in ts) / len(ts):.0f} | "
            f"{100 * sum(t.legs[0].reason == 'stop' for t in ts) / len(ts):.0f} | "
            f"{st.mean(wins):+.2f} | {st.mean(losses):+.2f} | {sum(t.r for t in ts):+.1f} | "
            f"{st.median(t.atr for t in ts):.2f} | {third} of {len(sess)} |"
        )

print("\n## R by session (GC + NQ summed), in date order\n")
by_session = defaultdict(float)
for p in PRODUCTS:
    for t in base[p]:
        by_session[t.session] += t.r
for s in sorted(by_session):
    print(f"- {s} ({h(s)}): {by_session[s]:+.1f}R")
first = sorted((v for s, v in by_session.items() if h(s) == "first"), reverse=True)
print(f"\nFirst half total {sum(first):+.1f}R; its best 3 sessions {sum(first[:3]):+.1f}R; without them {sum(first[3:]):+.1f}R")

print("\n## The market by half: how much of each session's range it kept (|close - open| / range)\n")
for p in PRODUCTS:
    sessions = defaultdict(list)
    for b in data.bars[p]:
        sessions[bb.session_date(b.epoch)].append(b)
    cells = defaultdict(list)
    for s, bs in sessions.items():
        if len(bs) < 600:
            continue
        rng = max(b.high for b in bs) - min(b.low for b in bs)
        cells[h(s)].append((abs(bs[-1].close - bs[0].open) / rng, rng))
    for half in ("first", "second"):
        xs = cells[half]
        print(f"- {p} {half}: {len(xs)} sessions, kept {st.mean(x for x, _ in xs):.2f} of the range on average, "
              f"median range {st.median(r for _, r in xs):.1f} points")

print("\n## Chance control: shuffle whole sessions between the halves\n")
vals = list(by_session.items())
n_first = sum(h(s) == "first" for s, _ in vals)
obs = sum(v for s, v in vals if h(s) == "first") - sum(v for s, v in vals if h(s) == "second")
rng = random.Random(20261021)
totals = [v for _, v in vals]
k = 0
for _ in range(20000):
    rng.shuffle(totals)
    if sum(totals[:n_first]) - sum(totals[n_first:]) >= obs:
        k += 1
print(f"Observed first minus second: {obs:+.1f}R over {len(vals)} sessions ({n_first} first). "
      f"Share of shuffles at least that far apart: {k / 20000:.3f}")

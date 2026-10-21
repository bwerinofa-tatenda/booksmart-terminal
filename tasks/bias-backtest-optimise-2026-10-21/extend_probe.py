"""Extend C1, add-ons, C2 and F1 to F3 past session 10-19 with the live on-mark runs. GC + NQ.

Runs: the on-mark replay through session 10-19, then `outlook_runs` from 2026-10-19 21:30Z, the
first live session on the mark (D647). Two controls: the live and the forward-replay answers for
session 10-20, mark by mark, and the old sessions' trades, which must not move.
"""
import contextlib
import io
from datetime import date, datetime, timezone

with contextlib.redirect_stdout(io.StringIO()):
    import framing_probe as fp
bb = fp.bb

BOUNDARY = datetime(2026, 10, 19, 21, 30, tzinfo=timezone.utc).timestamp()
FORWARD = "D:/booksmart-data/research/bias_replay_forward_2026-10-20.jsonl"
LAST_REPLAYED = date(2026, 10, 19)
COMBOS = (("C1", "C1", fp.ALL_C1), ("C1 with add-ons", "C1 with add-ons", fp.ALL_C1), ("C2", "C2", fp.ALL_C1),
          ("F1", "C1", fp.chosen), ("F2", "C1 with add-ons", fp.chosen), ("F3", "C2", fp.chosen))
original = {label: fp.results[(strategy, fp.name(rules))] for label, strategy, rules in COMBOS}
live = bb.load()
forward, _ = bb.read_runs(FORWARD)


def use(runs):
    """Point framing_probe at these runs and the current bars."""
    fp.runs, fp.data = runs, bb.Data(runs, live.bars, live.events)
    fp.epochs = {p: [b.epoch for b in live.bars[p]] for p in fp.PRODUCTS}
    fp.ohlc = {}
    for p in fp.PRODUCTS:
        for b in live.bars[p]:
            key = (p, bb.session_date(b.epoch))
            fp.ohlc[key] = (fp.ohlc[key][0] if key in fp.ohlc else b.open, b.close)
    fp.order = {p: sorted(s for q, s in fp.ohlc if q == p) for p in fp.PRODUCTS}
    return {label: fp.run(rules, fp.STRATEGIES[strategy]) for label, strategy, rules in COMBOS}


def splice(after):
    return {p: [r for r in fp.runs[p] if r.generated_at < BOUNDARY] + [r for r in after[p] if r.generated_at >= BOUNDARY]
            for p in fp.PRODUCTS}


replay_runs = {p: list(fp.runs[p]) for p in fp.PRODUCTS}
extended = use(splice(live.runs))
fp.runs = replay_runs
alt = use(splice(forward))
new = sorted({t.session for ts in extended.values() for t in ts if t.session > LAST_REPLAYED})

print("### Control 1: live and forward-replay answers, session 10-20\n")
print("| product | marks in both | same side | live LONG/SHORT | replay LONG/SHORT |\n|---|---|---|---|---|")
for p in fp.PRODUCTS:
    def by_mark(runs):
        return {int(r.as_of // 1800 * 1800): r.side for r in runs
                if r.generated_at >= BOUNDARY and bb.session_date(r.as_of) == date(2026, 10, 20)}
    a, b = by_mark(live.runs[p]), by_mark(forward[p])
    both = sorted(set(a) & set(b))
    print(f"| {p} | {len(both)} | {sum(a[m] == b[m] for m in both)} | {sum(a[m] != 'NONE' for m in both)} | "
          f"{sum(b[m] != 'NONE' for m in both)} |")

print("\n### Control 2: sessions to 10-19 unchanged\n")
print("| case | trades before | trades now | R before | R now |\n|---|---|---|---|---|")
for label, *_ in COMBOS:
    old = [t for t in extended[label] if t.session <= LAST_REPLAYED]
    print(f"| {label} | {len(original[label])} | {len(old)} | {sum(t.r for t in original[label]):+.2f} | "
          f"{sum(t.r for t in old):+.2f} |")

print(f"\n### New sessions on the live runs: {', '.join(map(str, new))}\n")
print("| case | " + " | ".join(f"{s} trades, R, $" for s in new) + " | open at data end |")
print("|---|" + "---|" * (len(new) + 1))
for label, *_ in COMBOS:
    cells = []
    for s in new:
        ts = [t for t in extended[label] if t.session == s]
        cells.append(f"{len(ts)}, {sum(t.r for t in ts):+.1f}, {sum(t.net for t in ts):+,.0f}")
    print(f"| {label} | " + " | ".join(cells) + f" | {sum(t.data_end for t in extended[label])} |")

print("\n### Session 10-20 on the forward replay instead of the live runs\n")
print("| case | live trades, R | replay trades, R |\n|---|---|---|")
for label, *_ in COMBOS:
    a = [t for t in extended[label] if t.session == date(2026, 10, 20)]
    b = [t for t in alt[label] if t.session == date(2026, 10, 20)]
    print(f"| {label} | {len(a)}, {sum(t.r for t in a):+.1f} | {len(b)}, {sum(t.r for t in b):+.1f} |")

print(f"\n### Whole run, 09-21 to {new[-1]}\n")
print("| case | trades | total R | to 10-02 | 10-05 to 10-19 | new sessions | mean R (t) | holdout mean | return | "
      "max DD |\n|---|---|---|---|---|---|---|---|---|---|")
for label, *_ in COMBOS:
    ts = extended[label]
    s = bb.portfolio_stats(ts)
    v = bb.edge_verdict([t.r for t in ts], [t.session for t in ts], bb.REPLAY_DISCOVERY_LAST)
    part = [sum(t.r for t in ts if lo < t.session <= hi) for lo, hi in
            ((date.min, bb.REPLAY_DISCOVERY_LAST), (bb.REPLAY_DISCOVERY_LAST, LAST_REPLAYED), (LAST_REPLAYED, date.max))]
    print(f"| {label} | {len(ts)} | {s.total_r:+.1f} | {part[0]:+.1f} | {part[1]:+.1f} | {part[2]:+.1f} | "
          f"{v.mean:+.3f} ({v.t:+.2f}) | {v.holdout_mean:+.3f} | {s.return_pct:+.1%} | {s.max_dd_pct:.1%} |")

print("\n### F1 to F3 on the new sessions, by product and phase\n")
print("| case | product | phase | trades | R | $ |\n|---|---|---|---|---|---|")
for label in ("F1", "F2", "F3"):
    for p in fp.PRODUCTS:
        for ph in ("Asia", "London"):
            cell = [t for t in extended[label] if t.session > LAST_REPLAYED and t.product == p
                    and fp.phase(t.fill_time) == ph]
            if cell:
                print(f"| {label} | {p} | {ph} | {len(cell)} | {sum(t.r for t in cell):+.1f} | "
                      f"{sum(t.net for t in cell):+,.0f} |")

"""Is the daily limit leaving London and New York profit on the table? GC + NQ, C1 rules.

Phases on the New York clock: Asia 18:00 to 03:00, London 03:00 to 09:30, US 09:30 to 18:00.
In-sample on the same 21 sessions; descriptive, not an edge test.
"""
from collections import Counter, defaultdict

import bias_backtest as bb

PATH = "D:/booksmart-data/research/bias_replay_2026-10-19.jsonl"
PRODUCTS = ("GC", "NQ")
PHASES = ("Asia", "London", "US")
ORIG_SESSION = bb.session_date

runs, _ = bb.read_runs(PATH)
data = bb.load(runs)


def phase(epoch):
    t = bb._ny(epoch)
    m = t.hour * 60 + t.minute
    if m >= 18 * 60 or m < 3 * 60:
        return "Asia"
    return "London" if m < 9 * 60 + 30 else "US"


def sim(**kw):
    return {p: bb.simulate(p, runs[p], data.bars[p], data.events, **kw).trades for p in PRODUCTS}


def key(p, t):
    return p, t.fill_time, t.side


def line(label, items):
    if not items:
        print(f"| {label} | 0 | - | - | - | - | - |")
        return
    r = [t.r for _, t in items]
    sessions = [ORIG_SESSION(t.fill_time) for _, t in items]
    d = [t.r for _, t in items if ORIG_SESSION(t.fill_time) <= bb.REPLAY_DISCOVERY_LAST]
    h = [t.r for _, t in items if ORIG_SESSION(t.fill_time) > bb.REPLAY_DISCOVERY_LAST]
    win = 100 * sum(t.net > 0 for _, t in items) / len(items)
    t_ = bb.clustered_t(r, sessions)
    t_text = "-" if t_ is None else f"{t_:+.2f}"
    print(f"| {label} | {len(r)} | {sum(r) / len(r):+.3f} ({t_text}) | "
          f"{sum(r):+.1f} | {win:.0f} | {sum(d):+.1f} ({len(d)}) | {sum(h):+.1f} ({len(h)}) |")


base = sim()
nolimit = sim(daily_limit=False)
bb.session_date = lambda epoch: (ORIG_SESSION(epoch), phase(epoch))
per_phase = sim()
bb.session_date = ORIG_SESSION

# Where the session limit fires in the base case: the exit of the trade that trips it.
hits, product_sessions = Counter(), set()
for p in PRODUCTS:
    by_session = defaultdict(list)
    for t in base[p]:
        by_session[t.session].append(t)
    product_sessions |= {(p, s) for s in by_session}
    for ts in by_session.values():
        losses, cum = 0, 0.0
        for t in sorted(ts, key=lambda t: t.fill_time):
            losses += t.net < 0
            cum += t.r
            if losses >= bb.MAX_LOSSES or cum <= bb.R_FLOOR:
                hits[phase(t.exit_time)] += 1
                break
print(f"Base product-sessions with a trade: {len(product_sessions)}; limit fired in: {dict(hits)}, "
      f"not fired: {len(product_sessions) - sum(hits.values())}")

base_keys = {key(p, t) for p in PRODUCTS for t in base[p]}
header = "| trades | n | mean R (t) | total R | win % | first half R (n) | second half R (n) |\n|---|---|---|---|---|---|---|"
for label, other in (("per-phase limit (3 / -3R reset at London and US)", per_phase), ("no limit", nolimit)):
    other_keys = {key(p, t) for p in PRODUCTS for t in other[p]}
    extra = [(p, t) for p in PRODUCTS for t in other[p] if key(p, t) not in base_keys]
    dropped = [(p, t) for p in PRODUCTS for t in base[p] if key(p, t) not in other_keys]
    print(f"\n### Trades the base limit skips, against {label}\n")
    print(header)
    for ph in PHASES:
        line(f"skipped, {ph} fills", [(p, t) for p, t in extra if phase(t.fill_time) == ph])
    line("skipped, all", extra)
    line("taken by base only (displaced)", dropped)

print("\n### Base case trades by phase\n")
print(header)
for ph in PHASES:
    line(f"{ph} fills", [(p, t) for p in PRODUCTS for t in base[p] if phase(t.fill_time) == ph])

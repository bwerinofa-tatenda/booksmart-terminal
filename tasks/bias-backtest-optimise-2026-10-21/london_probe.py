"""After the limit fires in Asia, would a fresh 3 / -3R budget for early London pay? GC + NQ, C1 rules.

The rule: in a product-session whose limit fired in Asia (before 03:00 New York), new entries are
allowed again from 03:00 with their own 3 losses / -3R budget, until a cut-off; other sessions keep
the base case. In-sample on the same 21 sessions, cut-offs chosen after seeing the phase results, so
nothing here is an edge test.
"""
from collections import defaultdict

import bias_backtest as bb

PATH = "D:/booksmart-data/research/bias_replay_2026-10-19.jsonl"
PRODUCTS = ("GC", "NQ")
ORIG_SESSION = bb.session_date
LONDON_OPEN = 3 * 60
CUTOFFS = (("04:00", 4 * 60), ("05:00", 5 * 60), ("06:15 (first half of 03:00 to 09:30)", 6 * 60 + 15),
           ("07:15 (first half of London's 08:00 to 16:30)", 7 * 60 + 15), ("09:30 (all of London)", 9 * 60 + 30))

runs, _ = bb.read_runs(PATH)
data = bb.load(runs)


def ny_minute(epoch):
    t = bb._ny(epoch)
    return t.hour * 60 + t.minute


def phase(epoch):
    m = ny_minute(epoch)
    if m >= 18 * 60 or m < LONDON_OPEN:
        return "Asia"
    return "London" if m < 9 * 60 + 30 else "US"


def sim():
    return {p: bb.simulate(p, runs[p], data.bars[p], data.events).trades for p in PRODUCTS}


def half_r(items, which):
    return sum(t.r for t in items if (ORIG_SESSION(t.fill_time) <= bb.REPLAY_DISCOVERY_LAST) == (which == "disc"))


base = sim()
bb.session_date = lambda epoch: (ORIG_SESSION(epoch), phase(epoch))
per_phase = sim()
bb.session_date = ORIG_SESSION

asia_fired, problems = set(), []
for p in PRODUCTS:
    by_session = defaultdict(list)
    for t in base[p]:
        by_session[t.session].append(t)
    for s, ts in by_session.items():
        losses, cum = 0, 0.0
        for t in sorted(ts, key=lambda t: t.fill_time):
            losses += t.net < 0
            cum += t.r
            if losses >= bb.MAX_LOSSES or cum <= bb.R_FLOOR:
                if phase(t.exit_time) == "Asia":
                    asia_fired.add((p, s))
                break
    for s in {s for q, s in asia_fired if q == p}:
        base_asia = sorted(t.fill_time for t in base[p] if t.session == s)
        phase_asia = sorted(t.fill_time for t in per_phase[p]
                            if ORIG_SESSION(t.fill_time) == s and phase(t.fill_time) == "Asia")
        if base_asia != phase_asia:
            problems.append((p, s))
print(f"Product-sessions whose limit fired in Asia: {len(asia_fired)}; "
      f"Asia trades differing between base and per-phase runs: {problems or 'none'}")

london = [t for p in PRODUCTS for t in per_phase[p]
          if (p, ORIG_SESSION(t.fill_time)) in asia_fired and phase(t.fill_time) == "London"]
base_all = [t for p in PRODUCTS for t in base[p]]
b = bb.portfolio_stats(base_all)
print("\n### Extra London trades by cut-off, and the account with them added\n")
print("| new entries until (NY) | extra n | mean R (t) | extra R | win % | extra R first half | extra R second half "
      "| account total R | return | max DD |")
print("|---|---|---|---|---|---|---|---|---|---|")
print(f"| base, no extra | 0 | - | - | - | - | - | {b.total_r:+.1f} | {b.return_pct:+.1%} | {b.max_dd_pct:.1%} |")
for label, cut in CUTOFFS:
    extra = [t for t in london if ny_minute(t.fill_time) < cut]
    if not extra:
        print(f"| {label} | 0 | - | - | - | - | - | - | - | - |")
        continue
    r = [t.r for t in extra]
    t_ = bb.clustered_t(r, [ORIG_SESSION(t.fill_time) for t in extra])
    t_text = "-" if t_ is None else f"{t_:+.2f}"
    s = bb.portfolio_stats(base_all + extra)
    win = 100 * sum(t.net > 0 for t in extra) / len(extra)
    print(f"| {label} | {len(r)} | {sum(r) / len(r):+.3f} ({t_text}) | {sum(r):+.1f} | {win:.0f} | "
          f"{half_r(extra, 'disc'):+.1f} | {half_r(extra, 'hold'):+.1f} | {s.total_r:+.1f} | "
          f"{s.return_pct:+.1%} | {s.max_dd_pct:.1%} |")

print("\n### The same extra London trades by fill hour, New York time\n")
print("| fill hour | n | mean R | total R | win % | first half R | second half R |")
print("|---|---|---|---|---|---|---|")
for hour in range(3, 10):
    hs = [t for t in london if ny_minute(t.fill_time) // 60 == hour]
    if hs:
        r = [t.r for t in hs]
        win = 100 * sum(t.net > 0 for t in hs) / len(hs)
        print(f"| {hour:02d}:00 | {len(r)} | {sum(r) / len(r):+.3f} | {sum(r):+.1f} | {win:.0f} | "
              f"{half_r(hs, 'disc'):+.1f} | {half_r(hs, 'hold'):+.1f} |")

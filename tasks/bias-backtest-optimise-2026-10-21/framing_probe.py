"""The best entry rule per phase for Asia and London, US off. GC + NQ.

Named before any number was seen (2026-10-21). Each phase takes one of three rules for a NEW
position, judged at the fill bar on the New York clock:
  C1: every signal the engine takes.
  K1: only signals against the previous CME session's net move (its last close less its first open).
  off: no new positions.
Asia is 18:00 to 03:00, London 03:00 to 09:30, US 09:30 to 18:00 and always off. An add follows its
position, so it is never filtered. Every pair is re-simulated, because a skipped entry frees the slot,
the re-arm and the loss budget for later signals.

Three strategies: C1, C1 with add-ons (`adds=True`), and C2. The framing is chosen once, on C1, as
the highest total R to 10-02, then run unchanged under the other two. K1 was named after October had
been seen, so the half after 10-02 is no clean holdout: the framing is a candidate, never a result.
"""
import itertools
from bisect import bisect_left

import bias_backtest as bb

PATH = "D:/booksmart-data/research/bias_replay_2026-10-19.jsonl"
PRODUCTS = ("GC", "NQ")
RULES = ("C1", "K1", "off")
STRATEGIES = {"C1": {}, "C1 with add-ons": {"adds": True}, "C2": dict(bb.CASES)["C2"]}
ORIG_REARMED = bb._rearmed

runs, _ = bb.read_runs(PATH)
data = bb.load(runs)
epochs = {p: [b.epoch for b in data.bars[p]] for p in PRODUCTS}

ohlc = {}
for p in PRODUCTS:
    for b in data.bars[p]:
        key = (p, bb.session_date(b.epoch))
        ohlc[key] = (ohlc[key][0] if key in ohlc else b.open, b.close)
order = {p: sorted(s for q, s in ohlc if q == p) for p in PRODUCTS}


def phase(epoch):
    t = bb._ny(epoch)
    m = t.hour * 60 + t.minute
    if m >= 18 * 60 or m < 3 * 60:
        return "Asia"
    return "London" if m < 9 * 60 + 30 else "US"


def prior_move(p, session):
    i = order[p].index(session) if session in order[p] else 0
    if i == 0:
        return None
    s = order[p][i - 1]
    return ohlc[(p, s)][1] - ohlc[(p, s)][0]


def allowed(p, side, fill_time, rules):
    i = bisect_left(epochs[p], fill_time)
    if i == len(epochs[p]):
        return True
    start = epochs[p][i]
    rule = rules.get(phase(start), "off")
    if rule == "off":
        return False
    if rule == "K1":
        m = prior_move(p, bb.session_date(start))
        return not m or (m > 0) != (side == "LONG")
    return True


def run(rules, keywords):
    trades = []
    for p in PRODUCTS:
        def rearmed(buckets, sig, prior, episode, p=p):
            fill_time = max(sig.end, bb._ceil_minute(sig.run.generated_at))
            if not allowed(p, sig.side, fill_time, rules):
                return False
            return ORIG_REARMED(buckets, sig, prior, episode)

        bb._rearmed = rearmed
        try:
            trades += bb.simulate(p, runs[p], data.bars[p], data.events, **keywords).trades
        finally:
            bb._rearmed = ORIG_REARMED
    return trades


def disc(t):
    return t.session <= bb.REPLAY_DISCOVERY_LAST


def row(label, ts):
    s = bb.portfolio_stats(ts)
    v = bb.edge_verdict([t.r for t in ts], [t.session for t in ts], bb.REPLAY_DISCOVERY_LAST)
    nq_after = sum(t.r for t in ts if not disc(t) and t.product == "NQ")
    return (f"| {label} | {len(ts)} | {s.total_r:+.1f} | {sum(t.r for t in ts if disc(t)):+.1f} | "
            f"{sum(t.r for t in ts if not disc(t)):+.1f} | {nq_after:+.1f} | {v.mean:+.3f} ({v.t:+.2f}) | "
            f"{s.return_pct:+.1%} | {s.max_dd_pct:.1%} |")


HEADER = ("| framing | trades | total R | to 10-02 R | after R | NQ after R | mean R (t) | return | max DD |\n"
          "|---|---|---|---|---|---|---|---|---|")
ALL_C1 = {"Asia": "C1", "London": "C1", "US": "C1"}
ALL_K1 = {"Asia": "K1", "London": "K1", "US": "K1"}
grid = [{"Asia": a, "London": lo} for a, lo in itertools.product(RULES, RULES) if (a, lo) != ("off", "off")]


def name(rules):
    return ", ".join(f"{ph} {rules.get(ph, 'off')}" for ph in ("Asia", "London", "US"))


results = {}
for strategy, keywords in STRATEGIES.items():
    for rules in [ALL_C1, ALL_K1, *grid]:
        results[(strategy, name(rules))] = run(rules, keywords)

chosen = max(grid, key=lambda r: sum(t.r for t in results[("C1", name(r))] if disc(t)))
print(f"Chosen on C1, highest total R to 10-02: **{name(chosen)}**\n")
for strategy in STRATEGIES:
    print(f"### {strategy}\n\n{HEADER}")
    for rules in [ALL_C1, ALL_K1, *grid]:
        mark = " (chosen)" if rules is chosen else ""
        print(row(name(rules) + mark, results[(strategy, name(rules))]))
    print()

print("### Chosen framing by product and phase\n")
print("| strategy | product | phase | trades | total R | to 10-02 R | after R |\n|---|---|---|---|---|---|---|")
for strategy in STRATEGIES:
    ts = results[(strategy, name(chosen))]
    for p, ph in itertools.product(PRODUCTS, ("Asia", "London", "US")):
        cell = [t for t in ts if t.product == p and phase(t.fill_time) == ph]
        if cell:
            print(f"| {strategy} | {p} | {ph} | {len(cell)} | {sum(t.r for t in cell):+.1f} | "
                  f"{sum(t.r for t in cell if disc(t)):+.1f} | {sum(t.r for t in cell if not disc(t)):+.1f} |")

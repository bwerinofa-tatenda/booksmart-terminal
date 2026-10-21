"""Which conditions known at the fill separate October's C1 losers? GC + NQ, by half.

Filters named before any number was seen (2026-10-21), each split by the trade's side:
  prior: the previous CME session's net move (its last close less its first open).
  so_far: the fill price against the session's first open.
  trend5: the net move over the five previous sessions.
  vol: ATR at the fill above or below the product's median ATR over the first half's trades.
Plus product by phase. In-sample on the same 21 sessions: a filter that holds in both halves is a
candidate for a pre-named case on new sessions, never a result.
"""
from statistics import median

import bias_backtest as bb

PATH = "D:/booksmart-data/research/bias_replay_2026-10-19.jsonl"
PRODUCTS = ("GC", "NQ")

runs, _ = bb.read_runs(PATH)
data = bb.load(runs)
trades = [t for p in PRODUCTS for t in bb.simulate(p, runs[p], data.bars[p], data.events).trades]

ohlc = {}
for p in PRODUCTS:
    for b in data.bars[p]:
        key = (p, bb.session_date(b.epoch))
        ohlc[key] = (ohlc[key][0] if key in ohlc else b.open, b.close)
order = {p: sorted(s for q, s in ohlc if q == p) for p in PRODUCTS}


def disc(t):
    return t.session <= bb.REPLAY_DISCOVERY_LAST


def move(p, first, last):
    """Net move from the open of session index ``first`` to the close of ``last``; None if absent."""
    if first < 0:
        return None
    return ohlc[(p, order[p][last])][1] - ohlc[(p, order[p][first])][0]


def aligned(t, m):
    if m is None or m == 0:
        return None
    return "with" if (m > 0) == (t.side == "LONG") else "against"


def phase(epoch):
    t = bb._ny(epoch)
    m = t.hour * 60 + t.minute
    if m >= 18 * 60 or m < 3 * 60:
        return "Asia"
    return "London" if m < 9 * 60 + 30 else "US"


vol_median = {p: median(t.atr for t in trades if t.product == p and disc(t)) for p in PRODUCTS}
cells = {}
for t in trades:
    i = order[t.product].index(t.session)
    labels = {
        "prior session": aligned(t, move(t.product, i - 1, i - 1)),
        "session so far": aligned(t, t.entry - ohlc[(t.product, t.session)][0]),
        "five sessions": aligned(t, move(t.product, i - 5, i - 1)),
        "ATR at fill": "high" if t.atr > vol_median[t.product] else "low",
        "product, phase": f"{t.product} {phase(t.fill_time)}",
    }
    for name, value in labels.items():
        if value is not None:
            cells.setdefault((name, value), []).append(t)

print("| filter | cell | n | mean R (t) | win % | total R | to 10-02 R (n) | after R (n) | NQ after R (n) |")
print("|---|---|---|---|---|---|---|---|---|")
for (name, value), ts in sorted(cells.items()):
    r = [t.r for t in ts]
    t_ = bb.clustered_t(r, [t.session for t in ts])
    t_text = "-" if t_ is None else f"{t_:+.2f}"
    d = [t.r for t in ts if disc(t)]
    h = [t.r for t in ts if not disc(t)]
    nq = [t.r for t in ts if not disc(t) and t.product == "NQ"]
    win = 100 * sum(t.net > 0 for t in ts) / len(ts)
    print(f"| {name} | {value} | {len(r)} | {sum(r) / len(r):+.3f} ({t_text}) | {win:.0f} | {sum(r):+.1f} | "
          f"{sum(d):+.1f} ({len(d)}) | {sum(h):+.1f} ({len(h)}) | {sum(nq):+.1f} ({len(nq)}) |")

# The one filter positive in both halves, re-simulated: a skipped entry frees the slot and the
# loss budget for later signals. A session with no prior session in the tape trades as in C1.
ORIG_REARMED = bb._rearmed


def fade_prior(product):
    def rearmed(buckets, sig, prior, episode):
        s = bb.session_date(sig.end)
        i = order[product].index(s) if s in order[product] else 0
        if aligned_side(sig.side, move(product, i - 1, i - 1)) == "with":
            return False
        return ORIG_REARMED(buckets, sig, prior, episode)
    return rearmed


def aligned_side(side, m):
    if m is None or m == 0:
        return None
    return "with" if (m > 0) == (side == "LONG") else "against"


faded = []
for p in PRODUCTS:
    bb._rearmed = fade_prior(p)
    try:
        faded += bb.simulate(p, runs[p], data.bars[p], data.events).trades
    finally:
        bb._rearmed = ORIG_REARMED

print("\n| case | trades | total R | to 10-02 R | after R | NQ after R | return | max DD |")
print("|---|---|---|---|---|---|---|---|")
for label, ts in (("C1", trades), ("C1, only against the prior session", faded)):
    s = bb.portfolio_stats(ts)
    print(f"| {label} | {len(ts)} | {s.total_r:+.1f} | {sum(t.r for t in ts if disc(t)):+.1f} | "
          f"{sum(t.r for t in ts if not disc(t)):+.1f} | "
          f"{sum(t.r for t in ts if not disc(t) and t.product == 'NQ'):+.1f} | "
          f"{s.return_pct:+.1%} | {s.max_dd_pct:.1%} |")

print("\n| case | phase of fill | n | mean R (t) | win % | total R | to 10-02 R (n) | after R (n) | NQ after R (n) |")
print("|---|---|---|---|---|---|---|---|---|")
for label, ts in (("C1", trades), ("against the prior session", faded)):
    for ph in ("Asia", "London", "US"):
        cell = [t for t in ts if phase(t.fill_time) == ph]
        if not cell:
            continue
        r = [t.r for t in cell]
        t_ = bb.clustered_t(r, [t.session for t in cell])
        t_text = "-" if t_ is None else f"{t_:+.2f}"
        d = [t.r for t in cell if disc(t)]
        h = [t.r for t in cell if not disc(t)]
        nq = [t.r for t in cell if not disc(t) and t.product == "NQ"]
        win = 100 * sum(t.net > 0 for t in cell) / len(cell)
        print(f"| {label} | {ph} | {len(r)} | {sum(r) / len(r):+.3f} ({t_text}) | {win:.0f} | {sum(r):+.1f} | "
              f"{sum(d):+.1f} ({len(d)}) | {sum(h):+.1f} ({len(h)}) | {sum(nq):+.1f} ({len(nq)}) |")

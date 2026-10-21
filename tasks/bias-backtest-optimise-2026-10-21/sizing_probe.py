"""Size down after a loss and up after a win, per product. GC + NQ, C1 rules.

A new position's micros follow the product's earlier results. A win is net > 0, so a breakeven exit
after commission counts as a loss, as the daily limit counts it. Base is 2 micros. Step: 1 after a
loss, 3 after a win. Ladder: -1 a loss, +1 a win, floor 1, no cap. One micro exits at TP1 alone, as
`_slots` intends. In-sample on the same 21 sessions; descriptive, not an edge test.
"""
from collections import defaultdict
from itertools import pairwise

import bias_backtest as bb

PATH = "D:/booksmart-data/research/bias_replay_2026-10-19.jsonl"
PRODUCTS = ("GC", "NQ")
ORIG_SLOTS, ORIG_TRADE_OF = bb._slots, bb._trade_of

runs, _ = bb.read_runs(PATH)
data = bb.load(runs)


def slots(price, sign, order):
    # Trade.legs is a pair, so a one-micro position carries a closed, empty TP2 placeholder.
    found = ORIG_SLOTS(price, sign, order)
    if order.micros == 1:
        found.append(bb._Slot(price, "tp2", 0, bb.Leg(price, "none", 0, 0)))
    return found


def next_size(rule, size, won):
    if rule == "step":
        return bb.CONTRACTS + (1 if won else -1)
    return max(1, size + (1 if won else -1))


def sim(rule=None, reset=False):
    trades = []
    for p in PRODUCTS:
        state = {"pos": None, "last": None, "size": bb.CONTRACTS}

        def trade_of(product, pos, bars, epochs, spec, state=state):
            if pos is not state["pos"]:
                state["pos"] = pos
                last = state["last"]
                if last is None or (reset and last.session != pos.session):
                    state["size"] = bb.CONTRACTS
                else:
                    state["size"] = next_size(rule, state["size"], last.net > 0)
                o = pos.orders[0]
                pos.orders[0] = bb._Order(o.fill_i, o.atr, o.stop_distance, state["size"])
            state["last"] = ORIG_TRADE_OF(product, pos, bars, epochs, spec)
            return state["last"]

        if rule:
            bb._trade_of, bb._slots = trade_of, slots
        try:
            trades += bb.simulate(p, runs[p], data.bars[p], data.events).trades
        finally:
            bb._trade_of, bb._slots = ORIG_TRADE_OF, ORIG_SLOTS
    assert not any(t.adds for t in trades), "C1 takes no adds"
    return trades


def disc(t):
    return t.session <= bb.REPLAY_DISCOVERY_LAST


rows = [("flat 2 micros (C1)", sim())]
for rule in ("step", "ladder"):
    for reset in (False, True):
        rows.append((f"{rule}, {'reset each session' if reset else 'carried across sessions'}", sim(rule, reset)))

print("### The account under each sizing rule\n")
print("| sizing | trades | mean micros (max) | net $ | return | max DD $ (%) | profit factor | net $ to 10-02 "
      "| net $ after | net $ per micro |")
print("|---|---|---|---|---|---|---|---|---|---|")
for label, ts in rows:
    s = bb.portfolio_stats(ts)
    micros = [t.micros for t in ts]
    net = sum(t.net for t in ts)
    d = sum(t.net for t in ts if disc(t))
    pf = "-" if s.profit_factor is None else f"{s.profit_factor:.2f}"
    print(f"| {label} | {len(ts)} | {sum(micros) / len(micros):.2f} ({max(micros)}) | {net:+,.0f} | "
          f"{s.return_pct:+.1%} | {s.max_dd_usd:,.0f} ({s.max_dd_pct:.1%}) | {pf} | {d:+,.0f} | {net - d:+,.0f} | "
          f"{net / sum(micros):+.2f} |")

print("\n### Flat C1 trades by the result of the product's previous trade\n")
print("| previous trade in the product | n | mean R (t) | win % | mean R to 10-02 (n) | mean R after (n) |")
print("|---|---|---|---|---|---|")
cells = defaultdict(list)
for p in PRODUCTS:
    seq = sorted((t for t in rows[0][1] if t.product == p), key=lambda t: t.fill_time)
    for prev, cur in pairwise(seq):
        result = "a win" if prev.net > 0 else "a loss"
        cells[f"{result}, any session"].append(cur)
        if prev.session == cur.session:
            cells[f"{result}, same session"].append(cur)
for label in ("a win, any session", "a loss, any session", "a win, same session", "a loss, same session"):
    ts = cells[label]
    r = [t.r for t in ts]
    t_ = bb.clustered_t(r, [t.session for t in ts])
    t_text = "-" if t_ is None else f"{t_:+.2f}"
    d = [t.r for t in ts if disc(t)]
    h = [t.r for t in ts if not disc(t)]
    win = 100 * sum(t.net > 0 for t in ts) / len(ts)
    print(f"| {label} | {len(r)} | {sum(r) / len(r):+.3f} ({t_text}) | {win:.0f} | "
          f"{sum(d) / len(d):+.3f} ({len(d)}) | {sum(h) / len(h):+.3f} ({len(h)}) |")

"""Descriptive probes for the optimisation chat, on the engine and the 10-19 replay.

In-sample estimates on the same 21 sessions; nothing here is an edge test.
"""
import statistics as st
from bisect import bisect_left
from collections import Counter, defaultdict

import bias_backtest as bb

PATH = "D:/booksmart-data/research/bias_replay_2026-10-19.jsonl"
PRODUCTS = ("GC", "NQ")
DISC_LAST = bb.REPLAY_DISCOVERY_LAST
ORIG_SESSION = bb.session_date

runs, _ = bb.read_runs(PATH)
data = bb.load(runs)
bars = {p: data.bars[p] for p in PRODUCTS}
epochs = {p: [b.epoch for b in bars[p]] for p in PRODUCTS}


def phase(epoch):
    t = bb._ny(epoch)
    m = t.hour * 60 + t.minute
    if m >= 18 * 60 or m < 3 * 60:
        return "Asia"
    if m < 9 * 60 + 30:
        return "London"
    return "US"


def half(t):
    return "disc" if ORIG_SESSION(t.fill_time) <= DISC_LAST else "hold"


def one_r(p, t):
    return t.stop_distance * bb.SPECS[p].point_value * bb.CONTRACTS


def session_and_phase(epoch):
    return ORIG_SESSION(epoch), phase(epoch)


def sim(**kw):
    return {p: bb.simulate(p, runs[p], bars[p], data.events, **kw).trades for p in PRODUCTS}


def summary(label, trades):
    flat = sorted(((p, t) for p in trades for t in trades[p]), key=lambda x: x[1].exit_time)
    eq = peak = 10000.0
    dd = 0.0
    for _, t in flat:
        eq += t.net
        peak = max(peak, eq)
        dd = max(dd, (peak - eq) / peak)
    r = [t.r for _, t in flat]
    d = [t.r for _, t in flat if half(t) == "disc"]
    h = [t.r for _, t in flat if half(t) == "hold"]
    net = sum(t.net for _, t in flat)
    print(
        f"| {label} | {len(r)} | {net:+,.0f} | {net / 100:+.1f}% | {dd:.1%} | {sum(r):+.1f} | "
        f"{sum(d):+.1f} ({len(d)}) | {sum(h):+.1f} ({len(h)}) |"
    )


def hist_mode(minutes, width):
    c = Counter(int(m // width) for m in minutes)
    k, n = c.most_common(1)[0]
    return f"{k * width}-{(k + 1) * width} min ({n} of {len(minutes)})"


def q(xs):
    xs = sorted(xs)
    return f"p25 {xs[len(xs) // 4]:.0f}, median {st.median(xs):.0f}, p75 {xs[3 * len(xs) // 4]:.0f}"


base = sim()
print("## 0. Base, GC + NQ, reproduces the dashboard\n")
print("| case | n | net $ | return | max DD | total R | disc R (n) | hold R (n) |")
print("|---|---|---|---|---|---|---|---|")
summary("base, GC + NQ", base)

# 1. Durations ------------------------------------------------------------------
print("\n## 1. Durations (minutes, fill to exit)\n")
rows = [(p, t) for p in PRODUCTS for t in base[p]]
win = [(t.exit_time - t.fill_time) / 60 for _, t in rows if t.net > 0]
loss = [(t.exit_time - t.fill_time) / 60 for _, t in rows if t.net <= 0]
tp1 = [(t.legs[0].time - t.fill_time) / 60 for _, t in rows if t.tp1_hit]
stop = [(t.legs[0].time - t.fill_time) / 60 for _, t in rows if t.legs[0].reason == "stop"]
for label, xs in (("winners, whole position", win), ("losers, whole position", loss),
                  ("fill to TP1", tp1), ("fill to full stop", stop)):
    print(f"- {label}: n {len(xs)}, mode {hist_mode(xs, 10)}, {q(xs)}")
for cut in (15, 30, 60, 90):
    print(f"- TP1 within {cut} min: {sum(x <= cut for x in tp1)} of {len(tp1)}; "
          f"full stop within {cut} min: {sum(x <= cut for x in stop)} of {len(stop)}")

# 2. Path before the first leg's exit: MFE, MAE, structure ----------------------
print("\n## 2. Path before the first half exits (in R of the stop distance)\n")
paths = []
for p in PRODUCTS:
    bk = bb.five_minute_buckets(bars[p])
    by_end = {b.end: i for i, b in enumerate(bk)}
    spec = bb.SPECS[p]
    for t in base[p]:
        sign = 1 if t.side == "LONG" else -1
        f = bisect_left(epochs[p], t.fill_time)
        last = bisect_left(epochs[p], t.legs[0].time) - 1
        seg = bars[p][f : last + 1]
        k = by_end.get(t.signal_end)
        struct = None
        if k is not None and k >= 1:
            two = bk[k - 1 : k + 1]
            lvl = min(b.low for b in two) if sign == 1 else max(b.high for b in two)
            struct = (sign * (t.entry - lvl) + spec.tick) / t.stop_distance
        mfe = max((sign * ((b.high if sign == 1 else b.low) - t.entry) for b in seg), default=0)
        mae = max((sign * (t.entry - (b.low if sign == 1 else b.high)) for b in seg), default=0)
        paths.append((p, t, seg, mfe / t.stop_distance, mae / t.stop_distance, struct))

stops = [x for x in paths if x[1].legs[0].reason == "stop"]
tp1s = [x for x in paths if x[1].tp1_hit]
print(f"Stop = 1.5 ATR; TP1 = 2 ATR = 1.33R; TP2 = 3 ATR = 2.0R. Full stops {len(stops)}, TP1 hits {len(tp1s)}.\n")
for lvl in (0.25, 0.5, 0.75, 1.0):
    print(f"- full stops that first reached +{lvl}R: {sum(x[3] >= lvl for x in stops)} of {len(stops)}")
for lvl in (0.25, 0.5, 0.75):
    print(f"- TP1 winners that first went -{lvl}R against: {sum(x[4] >= lvl for x in tp1s)} of {len(tp1s)}")
mfe_all = [x[3] for x in paths]
for lvl in (0.5, 1.0, 1.33, 2.0):
    print(f"- all trades reaching +{lvl}R before the first half exits: {sum(m >= lvl for m in mfe_all)} of {len(mfe_all)}")
sd = [x[5] for x in paths if x[5] is not None]
print(f"- two-candle extreme + 1 tick, distance from entry in R: {q([s * 100 for s in sd])} (in hundredths of R)")
breach = [x for x in tp1s if x[5] is not None and x[4] >= x[5]]
print(f"- TP1 winners that went beyond the two-candle extreme first: {len(breach)} of {len(tp1s)}")
saved = [x for x in stops if x[5] is not None and x[5] < 1]
print(f"- full stops where the two-candle stop is tighter than 1.5 ATR: {len(saved)} of {len(stops)}")

# 3. Breakeven earlier: estimate on these trades ---------------------------------
print("\n## 3. Breakeven armed at +X R before TP1 (estimate on the same trades)\n")
print("| trigger | trades changed | stops turned to scratch | TP1 winners turned to scratch | delta R | disc | hold |")
print("|---|---|---|---|---|---|---|")
for trig in (0.5, 0.75, 1.0):
    dsum = Counter()
    changed = s2 = w2 = 0
    for p, t, seg, *_ in paths:
        sign = 1 if t.side == "LONG" else -1
        spec = bb.SPECS[p]
        hit = None
        for i, b in enumerate(seg):
            if hit is not None and ((b.low <= t.entry) if sign == 1 else (b.high >= t.entry)):
                scratch = -(2 * spec.tick * spec.point_value + 2 * bb.COMMISSION * bb.CONTRACTS)
                d = scratch / one_r(p, t) - t.r
                dsum["all"] += d
                dsum[half(t)] += d
                changed += 1
                s2 += t.legs[0].reason == "stop"
                w2 += t.tp1_hit
                break
            if hit is None and sign * ((b.high if sign == 1 else b.low) - t.entry) >= trig * t.stop_distance:
                hit = i
    print(f"| +{trig}R | {changed} | {s2} | {w2} | {dsum['all']:+.1f} | {dsum['disc']:+.1f} | {dsum['hold']:+.1f} |")

# 4. Time stop: exit at the open N minutes after the fill if TP1 hasn't filled ----
print("\n## 4. Time stop at N minutes if TP1 hasn't filled (estimate on the same trades)\n")
print("| N | trades cut | their actual R | R if cut | delta R | disc | hold |")
print("|---|---|---|---|---|---|---|")
for n in (30, 60, 90, 120):
    act = cut = 0.0
    dd = Counter()
    k = 0
    for p, t, *_ in paths:
        at = t.fill_time + n * 60
        if t.legs[0].time <= at:
            continue
        i = bisect_left(epochs[p], at)
        if i >= len(bars[p]):
            continue
        spec = bb.SPECS[p]
        sign = 1 if t.side == "LONG" else -1
        px = bars[p][i].open - sign * spec.tick
        net = sign * (px - t.entry) * spec.point_value * bb.CONTRACTS - 2 * bb.COMMISSION * bb.CONTRACTS
        r = net / one_r(p, t)
        k += 1
        act += t.r
        cut += r
        dd[half(t)] += r - t.r
    print(f"| {n} | {k} | {act:+.1f} | {cut:+.1f} | {cut - act:+.1f} | {dd['disc']:+.1f} | {dd['hold']:+.1f} |")

# 5. Loss limits, run through the engine ----------------------------------------
print("\n## 5. Loss limits, through the engine (GC + NQ)\n")
print("| case | n | net $ | return | max DD | total R | disc R (n) | hold R (n) |")
print("|---|---|---|---|---|---|---|---|")
summary("3 losses / -3R a session (base)", base)
summary("no limit", sim(daily_limit=False))
bb.session_date = session_and_phase
summary("3 / -3R per phase (Asia, London, US)", sim())
bb.MAX_LOSSES, bb.R_FLOOR = 2, -2.0
summary("2 / -2R per phase", sim())
bb.session_date = ORIG_SESSION
summary("2 / -2R a session", sim())
bb.MAX_LOSSES, bb.R_FLOOR = 3, -3.0
nolim = sim(daily_limit=False)
ph = defaultdict(list)
for p in PRODUCTS:
    for t in nolim[p]:
        ph[phase(t.fill_time)].append(t)
for name in ("Asia", "London", "US"):
    ts = ph[name]
    print(f"- no limit, {name} fills: n {len(ts)}, total R {sum(t.r for t in ts):+.1f}, "
          f"disc {sum(t.r for t in ts if half(t) == 'disc'):+.1f}, hold {sum(t.r for t in ts if half(t) == 'hold'):+.1f}")

# 6. Add-ons: split by whether the first entry had already taken TP1 -------------
print("\n## 6. Add-ons case: the add legs alone, by state of the first entry\n")
adds = sim(adds=True)
cells = defaultdict(lambda: [0, 0.0, 0.0, Counter()])
for p in PRODUCTS:
    spec = bb.SPECS[p]
    for t in adds[p]:
        sign = 1 if t.side == "LONG" else -1
        for a in t.adds:
            locked = t.legs[0].reason == "tp1" and t.legs[0].time <= a.fill_time
            net = sum(sign * (lg.price - a.entry) * spec.point_value * lg.micros for lg in a.legs)
            net -= 2 * bb.COMMISSION * sum(lg.micros for lg in a.legs)
            c = cells["after TP1 (first entry at breakeven)" if locked else "before TP1"]
            c[0] += 1
            c[1] += net
            c[2] += net / one_r(p, t)
            c[3][half(t)] += net / one_r(p, t)
for k, (n, net, r, hv) in cells.items():
    print(f"- {k}: adds {n}, net ${net:+,.0f}, {r:+.1f}R (disc {hv['disc']:+.1f}, hold {hv['hold']:+.1f})")

# 7. Risk per trade in dollars ---------------------------------------------------
print("\n## 7. 1R in dollars at 2 micros (stop distance x point value x 2)\n")
for p in PRODUCTS:
    rs = [one_r(p, t) for t in base[p]]
    print(f"- {p}: {q(rs)}, min {min(rs):.0f}, max {max(rs):.0f}")
flat = sorted((t for p in PRODUCTS for t in base[p]), key=lambda t: t.exit_time)
eq = peak = 10000.0
dd = 0.0
risk = st.mean(one_r(p, t) for p in PRODUCTS for t in base[p])
for t in flat:
    eq += t.r * risk
    peak = max(peak, eq)
    dd = max(dd, (peak - eq) / peak)
print(f"- constant risk of ${risk:.0f} a trade (the mean 1R above), fractional size allowed: "
      f"return {(eq - 10000) / 100:+.1f}%, max DD {dd:.1%}")

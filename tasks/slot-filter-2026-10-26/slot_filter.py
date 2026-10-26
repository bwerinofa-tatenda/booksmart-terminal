"""The 30m bias backtest with entries and adds only around each product's ten busiest half hours.

Plan: tasks/slot-filter-2026-10-26.md. Every case runs twice on the same harness as extend_probe.py
(the on-mark replay to session 10-19, the live runs after): as it stands, and with a gate that drops
any signal whose fill bar starts outside [S - 30 min, S + 30 min) of a top-ten slot S, in UTC.
Read-only: it reads the replay files and the database, and writes one report file.
"""
import argparse
import contextlib
import io
from bisect import bisect_left
from datetime import date, datetime, timezone

with contextlib.redirect_stdout(io.StringIO()):
    import extend_probe as ep
fp, bb = ep.fp, ep.bb

LAST = date(2026, 10, 23)
TOP10 = {"GC": ("00:30", "01:00", "01:30", "12:00", "12:30", "13:00", "13:30", "14:00", "14:30", "15:00"),
         "NQ": ("00:00", "12:00", "13:00", "13:30", "14:00", "14:30", "15:00", "15:30", "16:00", "16:30")}
CASES = (("C1", fp.STRATEGIES["C1"], fp.ALL_C1),
         ("C1 with add-ons", fp.STRATEGIES["C1 with add-ons"], fp.ALL_C1),
         ("C2", fp.STRATEGIES["C2"], fp.ALL_C1),
         ("C3", dict(bb.CASES)["C3"], fp.ALL_C1),
         ("C4", dict(bb.CASES)["C4"], fp.ALL_C1),
         ("C5 (no bias)", dict(bb.CASES)["C5"], fp.ALL_C1),
         ("F1", fp.STRATEGIES["C1"], fp.chosen),
         ("F2", fp.STRATEGIES["C1 with add-ons"], fp.chosen),
         ("F3", fp.STRATEGIES["C2"], fp.chosen))


def _minute(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


OPEN = {p: {(_minute(s) - 30 + k) % 1440 for s in slots for k in range(60)} for p, slots in TOP10.items()}


def permitted(product, epoch):
    t = datetime.fromtimestamp(epoch, timezone.utc)
    return t.hour * 60 + t.minute in OPEN[product]


def block(epoch):
    """Which window a fill sits in: the Asia evening one or the New York morning one."""
    return "evening" if datetime.fromtimestamp(epoch, timezone.utc).hour not in range(11, 18) else "morning"


ORIG_SIMULATE, ORIG_CANDIDATES = bb.simulate, bb.candidate_signals


def gated_simulate(product, runs, bars, events, **keywords):
    epochs = [b.epoch for b in bars]

    def candidates(buckets, periods, any_side=False):
        out = []
        for sig in ORIG_CANDIDATES(buckets, periods, any_side=any_side):
            i = bisect_left(epochs, max(sig.end, bb._ceil_minute(sig.run.generated_at)))
            if i == len(epochs) or permitted(product, epochs[i]):
                out.append(sig)
        return out

    bb.candidate_signals = candidates
    try:
        return ORIG_SIMULATE(product, runs, bars, events, **keywords)
    finally:
        bb.candidate_signals = ORIG_CANDIDATES


def run_all(simulate):
    bb.simulate = simulate
    try:
        return {label: [t for t in fp.run(rules, keywords) if t.session <= LAST] for label, keywords, rules in CASES}
    finally:
        bb.simulate = ORIG_SIMULATE


def stats(ts):
    s = bb.portfolio_stats(ts)
    v = bb.edge_verdict([t.r for t in ts], [t.session for t in ts], bb.REPLAY_DISCOVERY_LAST)
    total = sum(t.r for t in ts)
    first = sum(t.r for t in ts if t.session <= bb.REPLAY_DISCOVERY_LAST)
    return total, (f"{len(ts)} | {total:+.1f} | {first:+.1f} | {total - first:+.1f} | {v.mean:+.3f} ({v.t:+.2f}) | "
                   f"{v.holdout_mean:+.3f} | {s.return_pct:+.1%} | {s.max_dd_pct:.1%}")


def week(t):
    y, w, _ = t.session.isocalendar()
    return f"{y}-W{w:02d}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    parser.add_argument("--permutations", type=int, default=bb.PERMUTATIONS)
    args = parser.parse_args()

    fp.runs = ep.replay_runs
    with contextlib.redirect_stdout(io.StringIO()):
        control = ep.use(ep.splice(ep.live.runs))
    base = run_all(ORIG_SIMULATE)
    for label, *_ in ep.COMBOS:
        assert base[label] == [t for t in control[label] if t.session <= LAST], f"{label}: as-is run moved"
    gated = run_all(gated_simulate)
    sessions = sorted({t.session for ts in base.values() for t in ts})

    out = ["# The 30m bias backtest, entries only around the ten busiest half hours: results", "",
           f"Generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M}Z by `tasks/slot-filter-2026-10-26/slot_filter.py`. "
           f"Plan: `tasks/slot-filter-2026-10-26.md`. Sessions {sessions[0]} to {sessions[-1]} ({len(sessions)}), "
           "GC + NQ, 2 micros. Permitted fills, UTC: "
           "GC 00:00 to 02:00 and 11:30 to 15:30; NQ 23:30 to 00:30 and 11:30 to 17:00.", "",
           "## Every case, as it stands and gated", "",
           "| case | run | trades | total R | to 10-02 | after | mean R (t) | holdout mean | return | max DD | delta R |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for label, *_ in CASES:
        b_total, b_row = stats(base[label])
        g_total, g_row = stats(gated[label])
        out.append(f"| {label} | as is | {b_row} | |")
        out.append(f"| {label} | gated | {g_row} | {g_total - b_total:+.1f} |")

    out += ["", "## By product", "",
            "| case | product | trades as is | R as is | trades gated | R gated | delta R |", "|---|---|---|---|---|---|---|"]
    for label, *_ in CASES:
        for p in fp.PRODUCTS:
            b = [t for t in base[label] if t.product == p]
            g = [t for t in gated[label] if t.product == p]
            out.append(f"| {label} | {p} | {len(b)} | {sum(t.r for t in b):+.1f} | {len(g)} | "
                       f"{sum(t.r for t in g):+.1f} | {sum(t.r for t in g) - sum(t.r for t in b):+.1f} |")

    out += ["", "## The as-is trades split by whether their fill sits in a window", "",
            "A trade's R here is not what the gated run would earn, because a skipped trade frees the slot, "
            "the re-arm and the loss budget for later signals; the gated rows above are the re-simulated answer.", "",
            "| case | product | in window: trades, R, mean | outside: trades, R, mean |", "|---|---|---|---|"]
    for label, *_ in CASES:
        for p in fp.PRODUCTS:
            cells = []
            for inside in (True, False):
                ts = [t for t in base[label] if t.product == p and permitted(p, t.fill_time) == inside]
                mean = sum(t.r for t in ts) / len(ts) if ts else 0.0
                cells.append(f"{len(ts)}, {sum(t.r for t in ts):+.1f}, {mean:+.3f}")
            out.append(f"| {label} | {p} | {cells[0]} | {cells[1]} |")

    out += ["", "## Gated runs by window", "",
            "Evening is GC 00:00 to 02:00 and NQ 23:30 to 00:30Z; morning is 11:30Z on.", "",
            "| case | product | window | trades | R | mean | to 10-02 R | after R |", "|---|---|---|---|---|---|---|---|"]
    for label, *_ in CASES:
        for p in fp.PRODUCTS:
            for w in ("evening", "morning"):
                ts = [t for t in gated[label] if t.product == p and block(t.fill_time) == w]
                if ts:
                    first = sum(t.r for t in ts if t.session <= bb.REPLAY_DISCOVERY_LAST)
                    total = sum(t.r for t in ts)
                    out.append(f"| {label} | {p} | {w} | {len(ts)} | {total:+.1f} | {total / len(ts):+.3f} | "
                               f"{first:+.1f} | {total - first:+.1f} |")

    weeks = sorted({week(t) for ts in base.values() for t in ts})
    out += ["", "## R by ISO week, as is / gated", "", "| case | " + " | ".join(weeks) + " |",
            "|---|" + "---|" * len(weeks)]
    for label, *_ in CASES:
        cells = []
        for w in weeks:
            b = sum(t.r for t in base[label] if week(t) == w)
            g = sum(t.r for t in gated[label] if week(t) == w)
            cells.append(f"{b:+.1f} / {g:+.1f}")
        out.append(f"| {label} | " + " | ".join(cells) + " |")

    out += ["", "## Timing of the gated runs", ""]
    for label in ("C1", "F3"):
        out += bb._timing(f"{label} gated, R per trade", [bb.Obs(t.fill_time, t.r) for t in gated[label]],
                          args.permutations)
    with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(out) + "\n")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()

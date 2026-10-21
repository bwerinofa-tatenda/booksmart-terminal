"""What builds F3's drawdowns: each fall of 3% or more from the high, its trades, set against F1.

F3 is C2 under the chosen framing (Asia C1, London K1, US off), F1 the same framing on C1. A trade
is matched across the two by product and fill time. Equity follows `bb.portfolio_stats`: each
trade's net lands at its exit, from the $10,000 start.
"""
import contextlib
import io
from collections import defaultdict
from datetime import datetime, timezone

with contextlib.redirect_stdout(io.StringIO()):
    import framing_probe as fp
bb = fp.bb

f3 = sorted(fp.results[("C2", fp.name(fp.chosen))], key=lambda t: t.exit_time)
f1 = {(t.product, t.fill_time): t for t in fp.results[("C1", fp.name(fp.chosen))]}
THRESHOLD = 0.03


def utc(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).strftime("%m-%d %H:%MZ")


def drawdowns(trades):
    """Each fall from a high to its low before the next high, with the trades in between."""
    equity = peak = bb.START_EQUITY
    out, current = [], None
    for t in trades:
        equity += t.net
        if equity >= peak:
            if current and current["depth"] >= THRESHOLD:
                out.append(current)
            peak, current = equity, None
            continue
        if current is None:
            current = {"peak": peak, "trades": [], "depth": 0.0}
        current["trades"].append(t)
        if (peak - equity) / peak > current["depth"]:
            current["depth"], current["low_at"] = (peak - equity) / peak, len(current["trades"])
    if current and current["depth"] >= THRESHOLD:
        out.append(current)
    return out


def rule(t):
    return {"Asia": "C1", "London": "K1"}.get(fp.phase(t.fill_time), "off")


for n, dd in enumerate(drawdowns(f3), 1):
    fall = dd["trades"][: dd["low_at"]]
    print(f"### Drawdown {n}: {dd['depth']:.1%} from ${dd['peak']:,.0f}, "
          f"{utc(fall[0].fill_time)} to {utc(fall[-1].exit_time)}, {len(fall)} trades\n")
    print("| exit | product | phase (rule) | side | entries | micros | exit legs | F3 net | F3 R "
          "| F1 net |\n|---|---|---|---|---|---|---|---|---|---|")
    for t in fall:
        twin = f1.get((t.product, t.fill_time))
        print(f"| {utc(t.exit_time)} | {t.product} | {fp.phase(t.fill_time)} ({rule(t)}) | {t.side} | "
              f"{t.entries} | {t.micros} | {'/'.join(leg.reason for leg in t.all_legs)} | "
              f"{t.net:+,.0f} | {t.r:+.2f} | {f'{twin.net:+,.0f}' if twin else 'not taken'} |")
    by = defaultdict(float)
    for t in fall:
        by[(t.product, fp.phase(t.fill_time))] += t.net
    adds = sum(t.net for t in fall if t.adds)
    twins = [f1.get((t.product, t.fill_time)) for t in fall]
    print(f"\nNet ${sum(t.net for t in fall):+,.0f}: "
          + ", ".join(f"{p} {ph} ${v:+,.0f}" for (p, ph), v in sorted(by.items()))
          + f". Trades with adds ${adds:+,.0f}. Same signals under F1 "
          f"${sum(t.net for t in twins if t):+,.0f} ({sum(t is None for t in twins)} not taken by F1).\n")

print("### Losing trades by size, whole run\n")
print("| group | trades | losers | mean loss $ | worst $ | sum of losses $ |\n|---|---|---|---|---|---|")
for label, group in (("F3 with adds", [t for t in f3 if t.adds]), ("F3 without adds", [t for t in f3 if not t.adds]),
                     ("F1", list(f1.values()))):
    losers = [t.net for t in group if t.net < 0]
    print(f"| {label} | {len(group)} | {len(losers)} | {sum(losers) / len(losers):,.0f} | {min(losers):,.0f} | "
          f"{sum(losers):,.0f} |")

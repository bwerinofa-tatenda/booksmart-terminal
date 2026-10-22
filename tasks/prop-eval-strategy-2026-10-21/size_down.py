import contextlib
import io
from datetime import date

with contextlib.redirect_stdout(io.StringIO()):
    import extend_probe as ep
bb = ep.bb
FROM, CUT = date(2026, 9, 1), date(2026, 10, 2)


def one_micro(t):
    """The trade at 1 micro: keep each entry's TP1 leg (target 2 ATR or stop), drop the runner."""
    sign = 1 if t.side == "LONG" else -1
    pv = bb.SPECS[t.product].point_value
    entries = [(t.entry, t.legs[0])] + [(a.entry, a.legs[0]) for a in t.adds]
    return sum(sign * (leg.price - e) * pv - 2 * bb.COMMISSION for e, leg in entries)


def run(trades, rule):
    days = {}
    for t in trades:
        days.setdefault(t.session, []).append(t)
    small, eq, peak, dd, out = False, 0.0, 0.0, 0.0, []
    for s in sorted(days):
        pnl = sum(one_micro(t) if small else t.net for t in days[s])
        out.append((s, pnl, small))
        eq += pnl
        if rule == "win-day":
            small = pnl < 0 if not small else pnl <= 0
        elif rule == "new-high":
            small = eq < peak or pnl < 0
        peak = max(peak, eq)
        dd = max(dd, peak - eq)
    return out, dd


print(f"sessions from {min(t.session for t in ep.extended['F1'] if t.session >= FROM)}")
print("| case | rule | days at 1 micro | to 10-02 $ | after 10-02 $ | since 10-19 $ | total $ | worst day | max DD (day close) |")
print("|---|---|---|---|---|---|---|---|---|")
for label in ("F1", "F2", "F3"):
    ts = [t for t in ep.extended[label] if t.session >= FROM]
    for rule in ("always 2", "win-day", "new-high"):
        out, dd = run(ts, rule)
        early = sum(p for s, p, _ in out if s <= CUT)
        late = sum(p for s, p, _ in out if s > CUT)
        week = sum(p for s, p, _ in out if s >= date(2026, 10, 19))
        print(f"| {label} | {rule} | {sum(sm for *_, sm in out)}/{len(out)} | {early:+,.0f} | "
              f"{late:+,.0f} | {week:+,.0f} | {early + late:+,.0f} | "
              f"{min(p for _, p, _ in out):+,.0f} | {dd:,.0f} |")

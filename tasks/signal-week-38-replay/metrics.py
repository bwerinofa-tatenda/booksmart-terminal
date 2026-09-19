"""Trading metrics over sim_week.py output: python metrics.py <sim.json> <out.json> [slots.json]

Given a slots file (tasks/signal-week-37/parts/slots.json), only in-slot trades are scored.
"""
import json
import sys
from collections import defaultdict

with open(sys.argv[1], encoding="utf-8-sig") as f:
    d = json.load(f)
every = sorted(d["trades"], key=lambda t: t["generated_at"])
trades = every
if len(sys.argv) > 3:
    with open(sys.argv[3], encoding="utf-8") as f:
        slots = {p["product"]: {r["utc"] for r in p["rows"]} for p in json.load(f)["products"]}

    def slot_of(t):
        hh, mm = int(t["generated_at"][11:13]), int(t["generated_at"][14:16])
        return f"{hh:02d}:{'30' if mm >= 30 else '00'}"

    for t in every:
        t["slot"] = slot_of(t)
        t["in_slot"] = t["slot"] in slots[t["product"]]
    trades = [t for t in every if t["in_slot"]]


def stats(ts):
    pnl = [t["pnl"] for t in ts]
    wins = [p for p in pnl if p > 0]
    losses = [p for p in pnl if p < 0]
    gp, gl = sum(wins), -sum(losses)
    n = len(ts)
    streak = worst = 0
    for p in pnl:
        streak = streak + 1 if p < 0 else 0
        worst = max(worst, streak)
    return {
        "n": n, "net": sum(pnl), "net_r": sum(t["net_r"] for t in ts),
        "wins": len(wins), "losses": len(losses),
        "full_stops": sum(1 for t in ts if t["stopped"] and not t["t1"]),
        "partial_stops": sum(1 for t in ts if t["stopped"] and t["t1"]),
        "win_rate": len(wins) / n if n else None,
        "gross_profit": gp, "gross_loss": gl,
        "profit_factor": gp / gl if gl else None,
        "avg_win": gp / len(wins) if wins else None,
        "avg_loss": -gl / len(losses) if losses else None,
        "payoff": (gp / len(wins)) / (gl / len(losses)) if wins and losses else None,
        "expectancy": sum(pnl) / n if n else None,
        "largest_win": max(pnl), "largest_loss": min(pnl),
        "max_consec_losses": worst,
        "t1": sum(t["t1"] for t in ts), "t2": sum(t["t2"] for t in ts), "t3": sum(t["t3"] for t in ts),
        "risked": 10.0 * n,
    }


events = sorted(
    (e["at"], e["pnl"], t["id"], e["how"]) for t in trades for e in t["exits"]
)
equity, peak, mdd, curve = 0.0, 0.0, 0.0, []
dd_from = dd_to = None
peak_at = None
for at, pnl, tid, how in events:
    equity += pnl
    if equity > peak:
        peak, peak_at = equity, at
    if peak - equity > mdd:
        mdd, dd_from, dd_to = peak - equity, peak_at, at
    curve.append({"at": at, "equity": round(equity, 4), "pnl": round(pnl, 4), "id": tid, "how": how})

groups = defaultdict(list)
for t in trades:
    groups[t["product"]].append(t)
    groups[t["side"]].append(t)
    groups["day " + t["generated_at"][:10]].append(t)
filled = [t for t in trades if t["entry_touched"]]

out = {
    "all": stats(trades), "max_drawdown": mdd, "peak": peak, "dd_from": dd_from, "dd_to": dd_to,
    "groups": {k: stats(v) for k, v in sorted(groups.items())},
    "filled_only": stats(filled), "doubtful": [t["id"] for t in trades if not t["entry_touched"]],
    "curve": curve, "trades": trades, "tape_end": d["tape_end"],
    "every": [{"id": t["id"], "product": t["product"], "side": t["side"], "generated_at": t["generated_at"],
                "slot": t.get("slot"), "in_slot": t.get("in_slot"), "pnl": t["pnl"]} for t in every],
    "every_stats": stats(every),
    "out_stats": stats([t for t in every if not t.get("in_slot", True)]) if trades is not every else None,
    "ambiguous": sum(t["ambiguous"] for t in trades), "open": sum(t["open"] for t in trades),
}
with open(sys.argv[2], "w", encoding="utf-8") as f:
    json.dump(out, f)
a = out["all"]
print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in a.items()})
print("mdd", round(mdd, 2), "peak", round(peak, 2), dd_from, dd_to)
for k, v in out["groups"].items():
    print(k, v["n"], round(v["net"], 2), v["wins"], v["t1"], v["t2"], v["t3"])
f = out["filled_only"]
print("filled", f["n"], round(f["net"], 2), out["doubtful"], "amb", out["ambiguous"], "open", out["open"])

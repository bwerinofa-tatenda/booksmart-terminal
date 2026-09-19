"""$10-risk partial-exit replay of the week's constructed signals on 1-minute bars.

Run from the repo root: PYTHONPATH=src python tasks/signal-week-38-replay/sim_week.py <out.json>
Method and results: README.md beside this file.
"""
import importlib.util
import json
import sys
from collections import defaultdict
from datetime import datetime, timedelta

sys.path.insert(0, "src")
spec = importlib.util.spec_from_file_location("sws", "scripts/score_week_signals.py")
sws = importlib.util.module_from_spec(spec)
sys.modules["sws"] = sws
spec.loader.exec_module(sws)

SINCE = "2026-09-14 00:00+00"
UNTIL = datetime.fromisoformat("2026-09-19 00:00+00:00")
RISK = 10.0
SPLIT = (0.30, 0.30, 0.40)

rows = []
for raw in sws.query(sws.SIGNALS_SQL.format(since=SINCE)):
    if (raw["signal_code"] or "").startswith("EP"):
        continue
    gen = datetime.fromisoformat(raw["generated_at"])
    if gen >= UNTIL:
        continue
    prices, _ = sws._targets(raw["targets"])
    rows.append({
        "id": int(raw["id"]), "instrument": raw["instrument"], "side": raw["signal_type"],
        "code": raw["signal_code"], "tier": raw["confidence"] or None,
        "status": raw["status"] or None,
        "gen": gen,
        "entry": float(raw["entry_price"]) if raw["entry_price"] else None,
        "stop": float(raw["stop_loss"]) if raw["stop_loss"] else None,
        "targets": list(prices),
    })

lo = min(r["gen"] for r in rows) - timedelta(hours=1)
bars = defaultdict(list)
for raw in sws.query(sws.BARS_SQL.format(lo=lo.isoformat(), hi="2026-09-20 00:00+00")):
    bars[raw["instrument"]].append((
        datetime.fromisoformat(raw["timestamp"]),
        float(raw["high"]), float(raw["low"]), float(raw["close"]),
    ))
for series in bars.values():
    series.sort()


def simulate(r):
    series = bars.get(sws.bar_key(r["instrument"]), [])
    if r["entry"] is None or r["stop"] is None or len(r["targets"]) != 3:
        return None, "geometry is not entry/stop/3 targets"
    risk_pts = abs(r["entry"] - r["stop"])
    if risk_pts == 0:
        return None, "zero R"
    sign = 1 if r["side"] == "LONG" else -1
    opens = r["gen"].replace(second=0, microsecond=0) + timedelta(minutes=1)
    window = [b for b in series if b[0] >= opens]
    if not window:
        return None, "no forward tape"
    rr = [sign * (t - r["entry"]) / risk_pts for t in r["targets"]]
    exits = []  # (time, portion, R, how)
    open_legs = [0, 1, 2]
    ambiguous = False
    entry_touched = False
    for at, high, low, _close in window:
        if low <= r["entry"] <= high:
            entry_touched = True
        stop_hit = low <= r["stop"] if sign == 1 else high >= r["stop"]
        hit = [k for k in open_legs
               if (high >= r["targets"][k] if sign == 1 else low <= r["targets"][k])]
        if stop_hit and hit:
            ambiguous = True  # one minute holds both: take the stop, conservatively
            hit = []
        for k in hit:
            exits.append((at + timedelta(minutes=1), SPLIT[k], rr[k], f"T{k + 1}"))
            open_legs.remove(k)
        if stop_hit:
            for k in open_legs:
                exits.append((at + timedelta(minutes=1), SPLIT[k], -1.0, "stop"))
            open_legs = []
        if not open_legs:
            break
    if open_legs:
        at, _, _, close = window[-1]
        mark = sign * (close - r["entry"]) / risk_pts
        for k in open_legs:
            exits.append((at + timedelta(minutes=1), SPLIT[k], mark, "open (marked)"))
    net_r = sum(p * x for _, p, x, _ in exits)
    hits = {h for _, _, _, h in exits}
    return {
        "id": r["id"], "product": r["instrument"][:2], "side": r["side"], "tier": r["tier"],
        "code": r["code"], "status": r["status"], "generated_at": r["gen"].isoformat(),
        "entry": r["entry"], "stop": r["stop"], "targets": r["targets"],
        "risk_pts": risk_pts, "target_r": rr,
        "t1": "T1" in hits, "t2": "T2" in hits, "t3": "T3" in hits,
        "stopped": "stop" in hits, "open": "open (marked)" in hits,
        "ambiguous": ambiguous, "entry_touched": entry_touched,
        "net_r": net_r, "pnl": net_r * RISK,
        "closed_at": max(e[0] for e in exits).isoformat(),
        "exits": [{"at": e[0].isoformat(), "portion": e[1], "r": e[2], "how": e[3],
                    "pnl": e[1] * e[2] * RISK} for e in exits],
    }, None


out, skipped = [], []
for r in rows:
    res, why = simulate(r)
    if res:
        out.append(res)
    else:
        skipped.append({"id": r["id"], "instrument": r["instrument"], "reason": why})

tape_end = {k: v[-1][0].isoformat() for k, v in bars.items()}
with open(sys.argv[1], "w", encoding="utf-8") as f:
    json.dump({"since": SINCE, "trades": out, "skipped": skipped, "tape_end": tape_end}, f, indent=1)

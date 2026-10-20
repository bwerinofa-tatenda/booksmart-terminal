"""Descriptive screen: which kinds of bias calls go wrong, on the 2026-10-19 replay."""
import json
import re
from collections import defaultdict
from datetime import datetime

import bias_backtest as bb

PATH = "D:/booksmart-data/research/bias_replay_2026-10-19.jsonl"
NUM = r"([+-]?\d+(?:\.\d+)?)"

rows = {}
with open(PATH, encoding="utf-8") as fh:
    for line in fh:
        if line.strip():
            r = json.loads(line)
            key = (r["instrument"][:2].upper(), datetime.fromisoformat(r["generated_at"]).timestamp())
            rows[key] = r

runs, _ = bb.read_runs(PATH)
data = bb.load(runs)


def facts_of(r):
    return {f["id"]: f for f in (r.get("facts") or {}).get("facts", [])}


def parse(r):
    fs = facts_of(r)
    out = {}
    for f in fs.values():
        t = f["text"]
        if m := re.search(r"T3 = " + NUM, t):
            out["t3"] = float(m.group(1))
        if "Phase:" in t:
            out["phase"] = t.split("Phase: ")[1].split(".")[0]
        if m := re.search(r"cumulative delta since the 18:00 open: " + NUM + r" of (\d+).*?Price moved " + NUM, t):
            out["sd"], out["smove"] = float(m.group(1)), float(m.group(3))
        if m := re.match(r"Last 30 minutes: delta " + NUM + r" of \d+ .*?price " + NUM + " points", t):
            out["d30"], out["m30"] = float(m.group(1)), float(m.group(2))
        if m := re.match(r"Current session so far: high " + NUM + r" \(" + NUM + r" points.*?low " + NUM + r" \(" + NUM + " points", t):
            out["hi_d"], out["lo_d"] = float(m.group(2)), float(m.group(4))
    leans = [f["lean"] for f in fs.values()]
    out["up"], out["dn"] = leans.count("UP"), leans.count("DOWN")
    return out


def features(side, p):
    s = 1 if side == "LONG" else -1
    feats = {}
    t3 = p.get("t3")
    if "m30" in p and p["m30"] != 0:
        feats["last 30 min price move"] = "bias WITH it" if s * p["m30"] > 0 else "bias AGAINST it"
    if "smove" in p and t3:
        x = s * p["smove"] / t3
        feats["session move since 18:00"] = (
            "bias WITH, >1 T3" if x > 1 else "bias AGAINST, >1 T3" if x < -1 else "within 1 T3"
        )
    if "hi_d" in p and p["hi_d"] - p["lo_d"] > 0:
        pos = -p["lo_d"] / (p["hi_d"] - p["lo_d"])
        edge = (s > 0 and pos > 2 / 3) or (s < 0 and pos < 1 / 3)
        fade = (s > 0 and pos < 1 / 3) or (s < 0 and pos > 2 / 3)
        feats["place in session range"] = (
            "buys top / sells bottom third" if edge else "buys bottom / sells top third" if fade else "middle third"
        )
    if "sd" in p and t3 and abs(p["smove"]) > 0.5 * t3 and p["sd"] != 0:
        absorbed = (p["sd"] > 0) != (p["smove"] > 0)
        if absorbed:
            feats["session delta absorbed (price went the other way)"] = (
                "bias follows the delta" if s * p["sd"] > 0 else "bias follows price"
            )
    lean_with = p["up"] if s > 0 else p["dn"]
    lean_against = p["dn"] if s > 0 else p["up"]
    feats["DOWN/UP facts behind the call"] = (
        "6+ with, 0-1 against" if lean_with >= 6 and lean_against <= 1 else "other"
    )
    feats["phase"] = p.get("phase", "?")
    return feats


cells = defaultdict(list)
for product, prs in data.runs.items():
    for o in bb.forward_outcomes(product, prs, data.bars[product]):
        if o.side == "NONE" or o.atr_units is None:
            continue
        r = rows.get((product, o.when))
        if not r:
            continue
        f = features(o.side, parse(r))
        cells[("ALL", "all directional")].append(o)
        for k, v in f.items():
            cells[(k, v)].append(o)

def fmt(x):
    return "-" if x is None else f"{x:+.3f}"


print("| question | group | n | mean ATR | t | discovery | holdout | right % |")
print("|---|---|---|---|---|---|---|---|")
for (k, v), outs in sorted(cells.items()):
    vals = [o.atr_units for o in outs]
    sess = [o.session for o in outs]
    t = bb.clustered_t(vals, sess)
    d = [o.atr_units for o in outs if o.session <= bb.REPLAY_DISCOVERY_LAST]
    h = [o.atr_units for o in outs if o.session > bb.REPLAY_DISCOVERY_LAST]
    right = 100 * sum(1 for x in vals if x > 0) / len(vals)
    print(f"| {k} | {v} | {len(vals)} | {fmt(bb._mean(vals))} | {fmt(t)} | {fmt(bb._mean(d))} ({len(d)}) | {fmt(bb._mean(h))} ({len(h)}) | {right:.0f} |")

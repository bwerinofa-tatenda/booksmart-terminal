"""Print or count log lines in a time window.

Usage: python logwin.py <log> <start-iso> <end-iso> [count|show] [regex]
"""
import json
import re
import sys
from collections import Counter

path, start, end = sys.argv[1], sys.argv[2], sys.argv[3]
mode = sys.argv[4] if len(sys.argv) > 4 else "show"
rx = re.compile(sys.argv[5]) if len(sys.argv) > 5 else None
num = re.compile(r"\d+(\.\d+)?")
counts = Counter()
with open(path, encoding="utf-8", errors="replace") as fh:
    for line in fh:
        i = line.find("{")
        if i < 0:
            continue
        try:
            d = json.loads(line[i:])
        except Exception:
            continue
        t = d.get("timestamp", "")
        if not (start <= t <= end):
            continue
        ev = str(d.get("event", ""))
        if rx and not rx.search(line):
            continue
        if mode == "count":
            counts[(d.get("level", ""), num.sub("#", ev)[:90])] += 1
        else:
            rest = {
                k: v
                for k, v in d.items()
                if k not in ("event", "level", "logger", "timestamp")
            }
            s = json.dumps(rest)[:260] if rest else ""
            print(t[11:23], d.get("level", "")[:4], ev[:200], s)
if mode == "count":
    for (lvl, ev), n in counts.most_common(60):
        print(f"{n:7d} {lvl:8s} {ev}")

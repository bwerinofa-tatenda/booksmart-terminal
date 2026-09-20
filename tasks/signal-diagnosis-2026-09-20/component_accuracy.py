"""Is each analysis component directionally right on its own?

For every directional bias any specialist / fusion / directive expressed since
2026-09-01, compare its sign with the signed 60-minute and 240-minute forward
return of the product's front contract in public.minute_bars.

Dedup: one row per (component, product, 30-minute bucket), keeping the first.
A horizon is scored only when a bar exists within 5 minutes of the exact target
time; otherwise that horizon is counted as unscorable and excluded.

Read-only. Writes component-accuracy.md and component-accuracy.json.
"""

from __future__ import annotations

import csv
import io
import json
import math
import subprocess
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

PSQL = [
    "docker", "compose", "--env-file", ".env.prod", "-p", "booksmart",
    "exec", "-T", "timescaledb", "psql", "-U", "booksmart", "-d", "booksmart",
]
SINCE = "2026-09-01T00:00:00Z"
ERA = datetime(2026, 9, 14, 16, 35, tzinfo=timezone.utc)
HERE = Path(__file__).resolve().parent
HORIZONS = (60, 240)
TOL = timedelta(minutes=5)
DEDUP_MIN = 30
PRODUCT = {"GCZ6:COMEX": "GC", "ESU6:CME": "ES", "NQU6:CME": "NQ"}
BARS_FOR = {"GC": "GCZ6", "ES": "ESU6", "NQ": "NQU6"}


def query(sql: str) -> list[dict[str, str]]:
    r = subprocess.run(
        [*PSQL, "-c", f"COPY ({sql}) TO STDOUT WITH CSV HEADER"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
    )
    if r.returncode != 0:
        raise SystemExit(f"psql failed ({r.returncode}):\n{r.stderr}")
    return list(csv.DictReader(io.StringIO(r.stdout)))


def dt(v: str) -> datetime:
    return datetime.fromisoformat(v)


class Series:
    def __init__(self, rows: list[tuple[datetime, float]]):
        rows.sort()
        self.t = [r[0] for r in rows]
        self.c = [r[1] for r in rows]

    def at_or_before(self, when: datetime) -> float | None:
        i = bisect_right(self.t, when) - 1
        if i < 0 or when - self.t[i] > TOL:
            return None
        return self.c[i]

    def nearest(self, when: datetime) -> float | None:
        i = bisect_left(self.t, when)
        best = None
        for j in (i - 1, i):
            if 0 <= j < len(self.t):
                gap = abs(self.t[j] - when)
                if gap <= TOL and (best is None or gap < best[0]):
                    best = (gap, self.c[j])
        return best[1] if best else None


def load_bars() -> dict[str, Series]:
    rows = query(
        "select instrument, timestamp, close from public.minute_bars "
        f"where timestamp >= '{SINCE}' order by instrument, timestamp"
    )
    grouped = defaultdict(list)
    for r in rows:
        grouped[r["instrument"]].append((dt(r["timestamp"]), float(r["close"])))
    return {k: Series(v) for k, v in grouped.items()}


def load_votes() -> list[dict]:
    """One record per directional opinion, from all three layers."""
    votes = []

    for r in query(
        "select specialist_key, bias, state, degraded, generated_at, instrument "
        "from booksmart_data.staging_specialist_findings "
        f"where generated_at >= '{SINCE}' order by generated_at"
    ):
        if r["degraded"] == "t" or r["bias"] not in ("LONG", "SHORT"):
            continue
        votes.append({"component": f"specialist:{r['specialist_key']}",
                      "bias": r["bias"], "at": dt(r["generated_at"]),
                      "instrument": r["instrument"], "detail": r["state"]})

    for r in query(
        "select dominant_side, generated_at, instrument, flow_vote "
        "from booksmart_data.staging_fusion_panels "
        f"where generated_at >= '{SINCE}' order by generated_at"
    ):
        if r["dominant_side"] in ("LONG", "SHORT"):
            votes.append({"component": "fusion:dominant_side",
                          "bias": r["dominant_side"], "at": dt(r["generated_at"]),
                          "instrument": r["instrument"], "detail": None})
        fv = json.loads(r["flow_vote"]) if r["flow_vote"] else {}
        if fv.get("direction") in ("LONG", "SHORT"):
            comp = ("fusion:flow_vote_COHERENT" if fv.get("agreement") == "COHERENT"
                    else "fusion:flow_vote_other")
            votes.append({"component": comp, "bias": fv["direction"],
                          "at": dt(r["generated_at"]), "instrument": r["instrument"],
                          "detail": fv.get("agreement")})

    for r in query(
        "select bias, conviction, regime, generated_at, instrument "
        "from booksmart_data.staging_mech_directives "
        f"where generated_at >= '{SINCE}' order by generated_at"
    ):
        if r["bias"] in ("LONG", "SHORT"):
            votes.append({"component": "directive:bias", "bias": r["bias"],
                          "at": dt(r["generated_at"]), "instrument": r["instrument"],
                          "detail": r["conviction"]})
            votes.append({"component": f"directive:bias@{r['conviction']}",
                          "bias": r["bias"], "at": dt(r["generated_at"]),
                          "instrument": r["instrument"], "detail": r["regime"]})

    for r in query(
        "select signal_type, generated_at, instrument from booksmart_data.signals "
        f"where generated_at >= '{SINCE}' and signal_type in ('LONG','SHORT') "
        "order by generated_at"
    ):
        votes.append({"component": "emitted:signal_side", "bias": r["signal_type"],
                      "at": dt(r["generated_at"]), "instrument": r["instrument"],
                      "detail": None})
    return votes


def wilson_se(hits: int, n: int) -> tuple[float, float]:
    p = hits / n
    return p, math.sqrt(p * (1 - p) / n)


def main() -> None:
    bars = load_bars()
    votes = load_votes()
    print(f"raw directional votes: {len(votes)}", file=sys.stderr)

    seen: set[tuple] = set()
    scored = []
    unscorable = defaultdict(int)
    for v in sorted(votes, key=lambda x: x["at"]):
        prod = PRODUCT.get(v["instrument"])
        if prod is None:
            unscorable["unknown_instrument"] += 1
            continue
        key = (v["component"], prod,
               int(v["at"].timestamp() // (DEDUP_MIN * 60)))
        if key in seen:
            unscorable["deduped"] += 1
            continue
        seen.add(key)
        s = bars.get(BARS_FOR[prod])
        if s is None:
            unscorable["no_series"] += 1
            continue
        p0 = s.at_or_before(v["at"])
        if p0 is None:
            unscorable["no_bar_at_vote"] += 1
            continue
        rec = {"component": v["component"], "product": prod, "bias": v["bias"],
               "at": v["at"].isoformat(), "detail": v["detail"],
               "era": "pre" if v["at"] < ERA else "post"}
        any_h = False
        for h in HORIZONS:
            p1 = s.nearest(v["at"] + timedelta(minutes=h))
            if p1 is None:
                unscorable[f"no_bar_at_+{h}m"] += 1
                rec[f"ret_{h}"] = None
                continue
            ret = p1 - p0
            rec[f"ret_{h}"] = ret
            rec[f"correct_{h}"] = (ret > 0) if v["bias"] == "LONG" else (ret < 0)
            if ret == 0:
                rec[f"correct_{h}"] = None
                unscorable[f"flat_{h}"] += 1
            else:
                any_h = True
        if any_h:
            scored.append(rec)

    (HERE / "component-accuracy.json").write_text(
        json.dumps(scored, indent=1), encoding="utf-8")

    out = open(HERE / "component-accuracy.md", "w", encoding="utf-8")
    print("# Per-component directional accuracy vs forward return\n", file=out)
    print(f"Population: every directional opinion recorded since {SINCE}, "
          f"deduped to one per (component, product, {DEDUP_MIN}-minute bucket), "
          f"kept first. Correct = the sign of the close-to-close move matches "
          f"the bias. A flat move is excluded. Chance is 0.500.\n", file=out)
    print(f"Bookkeeping: {dict(unscorable)}\n", file=out)

    def block(rows, label):
        print(f"\n## {label}\n", file=out)
        print("| component | product | n60 | acc60 | SE | z | n240 | acc240 | SE | z |",
              file=out)
        print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |", file=out)
        groups = defaultdict(list)
        for r in rows:
            groups[(r["component"], r["product"])].append(r)
            groups[(r["component"], "ALL")].append(r)
        for (comp, prod), grp in sorted(groups.items()):
            cells = []
            for h in HORIZONS:
                ok = [r[f"correct_{h}"] for r in grp if r.get(f"correct_{h}") is not None]
                if len(ok) < 5:
                    cells.append((len(ok), None, None, None))
                    continue
                p, se = wilson_se(sum(ok), len(ok))
                z = (p - 0.5) / math.sqrt(0.25 / len(ok))
                cells.append((len(ok), p, se, z))
            def fmt(c):
                n, p, se, z = c
                if p is None:
                    return f"{n} | n<5 | . | ."
                return f"{n} | {p:.3f} | {se:.3f} | {z:+.2f}"
            star = " **" if any(c[3] is not None and abs(c[3]) > 2 for c in cells) else ""
            print(f"| {comp}{star} | {prod} | {fmt(cells[0])} | {fmt(cells[1])} |", file=out)

    block(scored, "All, 2026-09-01 to 2026-09-18")
    block([r for r in scored if r["era"] == "pre"], "Era: pre 2026-09-14T16:35Z")
    block([r for r in scored if r["era"] == "post"], "Era: post 2026-09-14T16:35Z")
    out.close()
    print(f"scored {len(scored)} votes; {dict(unscorable)}", file=sys.stderr)


if __name__ == "__main__":
    main()

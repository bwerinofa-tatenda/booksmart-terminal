"""Does any decision-time feature separate winners from losers?

Reads signal-features.json and prints, per feature value, the T1-first and
T2-first rate with a binomial standard error, and the z-score against the
population base rate. Values with n < 5 are printed as NOT REPORTED.
"""

from __future__ import annotations

import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROWS = json.loads((HERE / "signal-features.json").read_text(encoding="utf-8"))
MIN_N = 5

FEATURES = [
    "product", "side", "tier", "final_tier", "era", "session",
    "d_regime", "d_conviction", "d_primary_p", "d_dims_aligned",
    "flow_agreement", "flow_direction", "f_dominant", "f_dims",
    "n_agree", "n_oppose", "primary_reason", "constr_reason", "constr_block",
    "trigger_head", "declared_confidence", "bias_status", "d_invalidation",
    "d_squeeze", "stop_cap_exceeded", "net_bucket", "risk_bucket",
    "atr_ratio_bucket", "d_age_bucket", "r5_fired", "rev_suspended",
    "svi_state", "svi_bias", "delta_state", "delta_bias", "liq_state",
    "liq_bias", "opt_state", "opt_bias", "lt_state", "n_degraded",
    "svi_agrees", "delta_agrees", "liq_agrees", "opt_agrees",
]


def bucket(v, edges, labels):
    if v is None:
        return None
    for e, lab in zip(edges, labels, strict=False):
        if v < e:
            return lab
    return labels[-1]


def derive(r: dict) -> dict:
    d = dict(r)
    d["net_bucket"] = bucket(r["net"], [2.5, 4.0, 6.5], ["<2.5", "2.5-4", "4-6.5", ">=6.5"])
    rt = r["risk_ticks"]
    d["risk_bucket"] = bucket(rt, [20, 60, 120], ["<20t", "20-60t", "60-120t", ">=120t"])
    atr, rp = r["atr_points"], r["r_points"]
    d["atr_ratio_bucket"] = (
        bucket(rp / atr, [0.5, 1.0, 1.5], ["<0.5x", "0.5-1x", "1-1.5x", ">=1.5x"])
        if atr and rp else None
    )
    d["d_age_bucket"] = bucket(r["d_age_s"], [300, 600, 1200], ["<5m", "5-10m", "10-20m", ">=20m"])
    d["r5_fired"] = any(x == "R5" for x in r["d_rules"])
    d["rev_suspended"] = any(x.startswith("R3/R8") for x in r["d_rules"])
    sp = r["spec"]
    for key, pre in (("svi", "svi"), ("cumulative_delta", "delta"),
                     ("liquidity", "liq"), ("options", "opt"), ("large_trades", "lt")):
        f = sp.get(key) or {}
        deg = f.get("degraded")
        d[f"{pre}_state"] = "DEGRADED" if deg else f.get("state")
        d[f"{pre}_bias"] = "DEGRADED" if deg else f.get("bias")
        if pre != "lt":
            if deg or f.get("bias") not in ("LONG", "SHORT"):
                d[f"{pre}_agrees"] = "no_vote"
            else:
                d[f"{pre}_agrees"] = "agrees" if f["bias"] == r["side"] else "opposes"
    d["n_degraded"] = sum(1 for f in sp.values() if f.get("degraded"))
    return d


def rate(hits: int, n: int) -> tuple[float, float]:
    p = hits / n
    return p, math.sqrt(p * (1 - p) / n)


def table(rows: list[dict], label: str, out) -> None:
    n = len(rows)
    if n == 0:
        return
    p1, _ = rate(sum(r["t1_first"] for r in rows), n)
    p2, _ = rate(sum(r["t2_first"] for r in rows), n)
    print(f"\n## {label} (n={n}, base T1={p1:.3f}, base T2={p2:.3f})", file=out)
    print("\n| feature | value | n | T1 rate | SE | z(T1) | T2 rate | SE | z(T2) |", file=out)
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |", file=out)
    for feat in FEATURES:
        groups = defaultdict(list)
        for r in rows:
            groups[str(r.get(feat))].append(r)
        if len(groups) < 2:
            continue
        for val, grp in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            m = len(grp)
            if m < MIN_N:
                print(f"| {feat} | {val} | {m} | n<5 | . | . | n<5 | . | . |", file=out)
                continue
            g1, s1 = rate(sum(r["t1_first"] for r in grp), m)
            g2, s2 = rate(sum(r["t2_first"] for r in grp), m)
            z1 = (g1 - p1) / math.sqrt(p1 * (1 - p1) / m) if 0 < p1 < 1 else 0.0
            z2 = (g2 - p2) / math.sqrt(p2 * (1 - p2) / m) if 0 < p2 < 1 else 0.0
            flag = " **" if abs(z1) > 2 or abs(z2) > 2 else ""
            print(
                f"| {feat}{flag} | {val} | {m} | {g1:.3f} | {s1:.3f} | {z1:+.2f} "
                f"| {g2:.3f} | {s2:.3f} | {z2:+.2f} |", file=out
            )


def main() -> None:
    rows = [derive(r) for r in ROWS]
    out = open(HERE / "discrimination.md", "w", encoding="utf-8")
    print("# Discrimination: every decision-time feature vs outcome", file=out)
    print("\nz is against the population base rate under the null "
          "(SE_null = sqrt(p0(1-p0)/n)); SE printed is the group's own "
          "binomial error, sqrt(p(1-p)/n). ** marks |z| > 2.", file=out)
    table(rows, "All constructed signals", out)
    table([r for r in rows if r["era"] == "pre"], "Era: pre 2026-09-14T16:35Z", out)
    table([r for r in rows if r["era"] == "post"], "Era: post 2026-09-14T16:35Z", out)
    out.close()

    # A compact console summary of only the flagged cells.
    n = len(rows)
    p1 = sum(r["t1_first"] for r in rows) / n
    p2 = sum(r["t2_first"] for r in rows) / n
    print(f"base n={n} T1={p1:.3f} T2={p2:.3f}", file=sys.stderr)
    for feat in FEATURES:
        groups = defaultdict(list)
        for r in rows:
            groups[str(r.get(feat))].append(r)
        for val, grp in groups.items():
            m = len(grp)
            if m < MIN_N:
                continue
            g1 = sum(r["t1_first"] for r in grp) / m
            g2 = sum(r["t2_first"] for r in grp) / m
            z1 = (g1 - p1) / math.sqrt(p1 * (1 - p1) / m)
            z2 = (g2 - p2) / math.sqrt(p2 * (1 - p2) / m)
            if abs(z1) > 2 or abs(z2) > 2:
                print(f"FLAG {feat}={val} n={m} T1={g1:.3f} z={z1:+.2f} "
                      f"T2={g2:.3f} z={z2:+.2f}", file=sys.stderr)
    print("value counts (all):", file=sys.stderr)
    for feat in ("n_agree", "n_oppose", "d_conviction", "net_bucket"):
        print(" ", feat, dict(Counter(str(r.get(feat)) for r in rows)), file=sys.stderr)


if __name__ == "__main__":
    main()

"""Does the pipeline's OWN emission floor separate winners from losers?

74 of the 125 constructed signals carry a blocking primary_reason that never
fired, because ES and NQ run emission_decision: shadow. This contrasts the
signals the floor would have passed against the ones it would have blocked,
overall and within ES+NQ alone, where the enforce/shadow split cannot confound.

Read-only. Prints to stdout.
"""

from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROWS = json.loads((HERE / "signal-features.json").read_text(encoding="utf-8"))


def rate(group: list[dict], key: str) -> tuple[int, int, float, float]:
    n = len(group)
    if n == 0:
        return 0, 0, 0.0, 0.0
    h = sum(r[key] for r in group)
    p = h / n
    return n, h, p, math.sqrt(p * (1 - p) / n)


def contrast(a: list[dict], b: list[dict], key: str) -> str:
    na, ha = len(a), sum(r[key] for r in a)
    nb, hb = len(b), sum(r[key] for r in b)
    if na == 0 or nb == 0:
        return f"{key}: n<1 in a cell"
    pooled = (ha + hb) / (na + nb)
    se = math.sqrt(pooled * (1 - pooled) * (1 / na + 1 / nb))
    z = (ha / na - hb / nb) / se if se else 0.0
    return (f"{key}: pass {ha}/{na}={ha/na:.3f} vs blocked {hb}/{nb}={hb/nb:.3f} "
            f"z={z:+.2f}")


def main() -> None:
    print("product x own-floor verdict:",
          dict(Counter((r["product"], "BLOCKED" if r["primary_reason"] else "PASS")
                       for r in ROWS)))
    print("blocking reasons:",
          dict(Counter(r["primary_reason"] for r in ROWS if r["primary_reason"])))
    print()
    for prod in ("GC", "ES", "NQ", "ALL"):
        sub = [r for r in ROWS if prod == "ALL" or r["product"] == prod]
        for lab, grp in (("PASS", [r for r in sub if not r["primary_reason"]]),
                         ("BLOCKED", [r for r in sub if r["primary_reason"]])):
            n, _, p, se = rate(grp, "t1_first")
            _, _, p2, se2 = rate(grp, "t2_first")
            _, _, p3, se3 = rate(grp, "t3_first")
            print(f"{prod:3} {lab:8} n={n:3} T1={p:.3f}+-{se:.3f} "
                  f"T2={p2:.3f}+-{se2:.3f} T3={p3:.3f}+-{se3:.3f}")
    print()
    a = [r for r in ROWS if not r["primary_reason"]]
    b = [r for r in ROWS if r["primary_reason"]]
    for k in ("t1_first", "t2_first", "t3_first"):
        print("all products ", contrast(a, b, k))
    sub = [r for r in ROWS if r["product"] != "GC"]
    a = [r for r in sub if not r["primary_reason"]]
    b = [r for r in sub if r["primary_reason"]]
    for k in ("t1_first", "t2_first"):
        print("ES+NQ only   ", contrast(a, b, k))
    print()
    print("stop_first:", sum(r["stop_first"] for r in ROWS), "of", len(ROWS))
    print("n_agree x product:",
          dict(sorted(Counter((r["product"], r["n_agree"]) for r in ROWS).items())))
    print("tier x product:",
          dict(sorted(Counter((r["product"], r["tier"]) for r in ROWS).items())))


if __name__ == "__main__":
    main()

"""Power arithmetic for the edge-process plan. Reads nothing but the committed discovery CSV."""
import csv
from math import sqrt
from pathlib import Path

from scipy.stats import t

ROOT = Path(r"C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal")
rows = list(csv.DictReader((ROOT / "tasks/first-screen-cells-discovery.csv").open(encoding="utf-8")))

print("effective sd per trade, ALL cells, = e_net * sqrt(n) / t0 (the CR1 SE times sqrt(n))")
for r in rows:
    if r["cell"] != "ALL" or r["eligible"] != "yes":
        continue
    n, g, e, t0 = int(r["n"]), int(r["sessions"]), float(r["e_net"]), float(r["t0"])
    sd = e * sqrt(n) / t0
    print(f"  {r['arm']} {r['product']}: n {n} G {g} m {n / g:.2f} e_net {e:+.4f} t0 {t0:+.3f} sd_eff {sd:.3f}")

print()
print("bar t.isf(0.05/F, df) and power term t.isf(0.2, df)")
for f in (1, 2, 4, 6, 8, 10, 12, 16, 20, 24, 34, 48, 132):
    line = [f"F={f:>3}"]
    for df in (20, 30, 44, 60, 74, 100, 150, 1000):
        line.append(f"df{df}:{t.isf(0.05 / f, df):.3f}")
    print("  " + " ".join(line))
print("  power term:", " ".join(f"df{df}:{t.isf(0.2, df):.3f}" for df in (20, 30, 44, 60, 74, 100, 150, 1000)))

print()
print("trades needed for +0.1 R at 80% power: ((bar + t.isf(0.2, df)) * sd / 0.1) ** 2")
for sd in (0.77, 0.83, 1.0, 1.2, 1.414, 1.5, 1.73):
    parts = []
    for f in (1, 4, 8, 12, 20, 34, 132):
        for df in (74,):
            k = t.isf(0.05 / f, df) + t.isf(0.2, df)
            parts.append(f"F{f}:{(k * sd / 0.1) ** 2:,.0f}")
    print(f"  sd {sd}: " + " ".join(parts))

print()
print("same with the normal power term 0.8416 (the caller's form), df large")
for sd in (0.83, 1.43):
    parts = []
    for f in (12, 34, 132):
        k = t.isf(0.05 / f, 1000) + 0.8416
        parts.append(f"F{f}:{(k * sd / 0.1) ** 2:,.0f}")
    print(f"  sd {sd}: " + " ".join(parts))

print()
print("Bhatia-Davis variance bound for a mean-zero outcome on [-1, T]: T; sd sqrt(T)")
for T in (0.5, 0.6, 1.0, 1.5, 2.0, 3.0):
    print(f"  T {T}: sd bound {sqrt(T):.3f}; at mean +0.1 the bound (T - 0.1)(1 + 0.1) gives {sqrt((T - 0.1) * 1.1):.3f}")

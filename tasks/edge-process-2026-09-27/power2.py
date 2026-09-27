"""Planning arithmetic for the edge-process plan. Pure computation, no data."""

from math import ceil, sqrt

from scipy.stats import norm
from scipy.stats import t as student_t

ALPHA, POWER, EDGE = 0.05, 0.80, 0.10


def n_req(sd, family, rate=None, df=1000):
    """Trades for 80% power at +0.1 R; df iterated from the projected session count."""
    for _ in range(8):
        bar = student_t.isf(ALPHA / family, df)
        n = ceil(((bar + student_t.isf(1 - POWER, df)) * sd / EDGE) ** 2)
        if rate is None:
            return n, bar, df
        df = max(2, ceil(n / rate) - 1)
    return n, bar, df


print("n_req by family, sd = kappa * sqrt(T), kappa 1.2, rate 6 trades a date:")
for t_mean in (0.8, 1.0, 1.5, 2.0, 3.0):
    sd = 1.2 * sqrt(t_mean)
    row = []
    for fam in (4, 8, 12, 16, 20, 24):
        n, bar, df = n_req(sd, fam, rate=6)
        row.append(f"F{fam} {n}")
    print(f"  T {t_mean}: sd {sd:.3f}: " + ", ".join(row))

print("same with kappa 1.0:")
for t_mean in (0.8, 1.0, 1.5, 2.0, 3.0):
    sd = 1.0 * sqrt(t_mean)
    print(f"  T {t_mean}: " + ", ".join(f"F{f} {n_req(sd, f, rate=6)[0]}" for f in (8, 12, 16)))

print("futility at look 1 (retire when E net <= 0 at n_req/2), true edge +0.1:")
for fam in (8, 12, 16, 24):
    n, bar, df = n_req(1.2 * sqrt(2), fam, rate=6)
    se1 = 1.2 * sqrt(2) / sqrt(n / 2)
    p_retire = norm.cdf(-EDGE / se1)
    p_pass1 = norm.sf(bar - EDGE / se1)
    se2 = 1.2 * sqrt(2) / sqrt(n)
    p_pass2 = norm.sf(bar - EDGE / se2)
    print(f"  F{fam}: n_req {n}, bar {bar:.3f}; P(retire at look 1) {p_retire:.4f}; "
          f"P(pass at look 1) {p_pass1:.3f}; P(pass at look 2 alone) {p_pass2:.3f}")

print("futility false retirement is the only power cost; with the edge at 0 it retires:")
for fam in (12,):
    print(f"  F{fam}: P(retire at look 1 | edge 0) = {norm.cdf(0):.2f}")

print("gain from a family scan: n_req at F 12 against F 16, T 2, kappa 1.2:")
a, b = n_req(1.2 * sqrt(2), 12, rate=6)[0], n_req(1.2 * sqrt(2), 16, rate=6)[0]
print(f"  F12 {a}, F16 {b}, ratio {b / a:.3f}")

print("MDE at the first screen's GC discovery counts for comparison (F12, kappa 1.2):")
for label, n, t_mean, g in (("F4 GC", 263, 0.793, 63), ("A5 GC", 51, 2.0, 34)):
    sd = 1.2 * sqrt(t_mean)
    bar = student_t.isf(ALPHA / 12, g - 1)
    mde = (bar + student_t.isf(0.2, g - 1)) * sd / sqrt(n)
    print(f"  {label}: n {n}, MDE {mde:.3f} R")

"""Pure arithmetic for Decision D3: n_req at the plan's own formula, families 8, 24 and 44."""

from math import ceil, sqrt

from scipy.stats import t as student_t

KAPPA, MIN_EDGE, POWER, ALPHA = 1.25, 0.10, 0.80, 0.05


def n_required(mean_t, family, df):
    z = student_t.isf(0.9 * ALPHA / family, df) + student_t.isf(1 - POWER, df)
    return ceil((z * KAPPA * sqrt(mean_t) / MIN_EDGE) ** 2)


for mean_t in (0.8, 2.0):
    row = {f: n_required(mean_t, f, 236) for f in (8, 24, 44)}
    print(f"T {mean_t}: " + ", ".join(f"F{f} {n}" for f, n in row.items()),
          f"ratio 44/8 {row[44] / row[8]:.3f}", f"ratio 24/8 {row[24] / row[8]:.3f}")

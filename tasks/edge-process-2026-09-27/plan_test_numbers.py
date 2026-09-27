"""Pure arithmetic: the expected values the plan's red tests assert. Reads nothing."""

from math import ceil, sqrt

from scipy.stats import t as student_t

KAPPA, MIN_EDGE, POWER, ALPHA = 1.25, 0.10, 0.80, 0.05


def z_sum(family, df):
    return float(student_t.isf(0.9 * ALPHA / family, df) + student_t.isf(1 - POWER, df))


def n_required(mean_t, family, df):
    return ceil((z_sum(family, df) * KAPPA * sqrt(mean_t) / MIN_EDGE) ** 2)


def mde(mean_t, family, df, n):
    return z_sum(family, df) * KAPPA * sqrt(mean_t) / sqrt(n)


for args in [(1.0, 2, 100), (2.0, 8, 236), (0.5, 4, 150)]:
    print("n_required", args, n_required(*args), repr(z_sum(args[1], args[2])))
print("mde (2.0, 8, 236, 900)", repr(mde(2.0, 8, 236, 900)))
print("mde (1.0, 2, 100, 400)", repr(mde(1.0, 2, 100, 400)))

# ratio estimator example: dates with (product-sessions, summed net)
dates = [(2, 1.0), (1, -0.5), (3, 0.0)]
s_tot = sum(s for s, _ in dates)
x_tot = sum(x for _, x in dates)
r_hat = x_tot / s_tot
d = len(dates)
se = sqrt(d / (d - 1) * sum((x - r_hat * s) ** 2 for s, x in dates)) / s_tot
print("per_session", repr(r_hat), "se_session", repr(se))

# bars
for g, fam in [(50, 2), (200, 8)]:
    print("bar look1", g, fam, repr(float(student_t.isf(0.1 * ALPHA / fam, g - 1))))
    print("bar final", g, fam, repr(float(student_t.isf(0.9 * ALPHA / fam, g - 1))))
print("simultaneous t.isf(0.025/3, 40)", repr(float(student_t.isf(0.025 / 3, 40))))
print("simultaneous t.isf(0.025/1, 40)", repr(float(student_t.isf(0.025 / 1, 40))))

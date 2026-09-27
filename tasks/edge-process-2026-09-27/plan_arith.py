"""Planning arithmetic for the edge-process plan, revision 1. Pure computation, no data.

A. Trades needed for 80% power at the final look, relative to a single look at 0.05 / F, for
   three ways of spending over two looks (normal approximation, one-sided):
   - the 0.1 / 0.9 Bonferroni split (final look at 0.9 * 0.05 / F),
   - an equal Bonferroni split (final look at 0.5 * 0.05 / F),
   - O'Brien-Fleming at information 0.5 and 1.0 (bars c*sqrt2 and c, corr sqrt 0.5, total 0.05 / F).
B. The probability that a true +0.1 R edge is retired at look 1 (E net <= 0 at half of n_req).
C. Batch 1's gate, projected from the first screen's discovery rates (calibrate.py output,
   typed in below). The harness computes the real gate from counted firings; this is only the
   expectation to show the operator. kappa 1.25, F_gate 8, level 0.9 * 0.05 / 8, horizon
   2027-09-24, forward sessions = admission rate x calendar days.
"""

from datetime import date
from math import ceil, sqrt

from scipy.optimize import brentq
from scipy.stats import multivariate_normal, norm
from scipy.stats import t as student_t

ALPHA, EDGE, KAPPA = 0.05, 0.10, 1.25
POWER_Z = norm.isf(0.2)

print("A. trades for 80% power at the final look, relative to one look at 0.05 / F")
for family in (2, 4, 6, 8, 12, 16, 24):
    single = norm.isf(ALPHA / family)
    split = norm.isf(0.9 * ALPHA / family)
    equal = norm.isf(0.5 * ALPHA / family)
    rho = sqrt(0.5)
    mvn = multivariate_normal(mean=[0, 0], cov=[[1, rho], [rho, 1]])
    level = ALPHA / family
    obf = brentq(lambda c, a=level: (1 - mvn.cdf([c * sqrt(2), c])) - a, 1.0, 7.0)  # noqa: B023

    def ratio(bar, base=single):
        return ((bar + POWER_Z) / (base + POWER_Z)) ** 2

    print(
        f"  F {family:2d}: single bar {single:.3f}; 0.1/0.9 final bar {split:.3f} "
        f"(x{ratio(split):.3f}); equal split {equal:.3f} (x{ratio(equal):.3f}); "
        f"O'Brien-Fleming final {obf:.3f} (x{ratio(obf):.3f}), look 1 {obf * sqrt(2):.3f}; "
        f"0.1/0.9 look-1 bar {norm.isf(0.1 * ALPHA / family):.3f}"
    )

print("B. P(retire a true +0.1 R edge at look 1), E net <= 0 at n_req / 2")
for family in (2, 8, 24):
    z_full = norm.isf(0.9 * ALPHA / family) + POWER_Z
    print(f"  F {family:2d}: {norm.cdf(-z_full / sqrt(2)):.4f}")


def n_req(t_mean, family, dates):
    df = max(2, dates - 1)
    bar = student_t.isf(0.9 * ALPHA / family, df)
    sd = KAPPA * sqrt(t_mean)
    return ceil(((bar + student_t.isf(0.2, df)) * sd / EDGE) ** 2), bar, df


def mde(t_mean, family, dates, n):
    df = max(2, dates - 1)
    bar = student_t.isf(0.9 * ALPHA / family, df)
    return (bar + student_t.isf(0.2, df)) * KAPPA * sqrt(t_mean) / sqrt(n)


# calibrate.py, discovery half: worst-case (240-minute hold) firings per session, and mean T of
# the worst-case outcome-free firings. NQ F1 had one firing and no T line; its T is taken as 2.
RATE = {
    "F1": {"GC": 0.05, "ES": 0.14, "NQ": 1 / 28},
    "F4": {"GC": 2.58, "ES": 2.39, "NQ": 2.82},
    "A4": {"GC": 1.38, "ES": 1.32, "NQ": 1.11},
    "A5": {"GC": 0.72, "ES": 1.00, "NQ": 1.25},
}
T_MEAN = {
    "F1": {"GC": 2.233, "ES": 1.289, "NQ": 2.0},
    "F4": {"GC": 0.829, "ES": 0.751, "NQ": 0.686},
    "A4": {"GC": 2.0, "ES": 2.0, "NQ": 2.0},
    "A5": {"GC": 2.0, "ES": 2.0, "NQ": 2.0},
}
HOLDOUT = {"GC": 31, "ES": 13, "NQ": 14}
ADMITTED = {"GC": 115, "ES": 61, "NQ": 62}
WINDOW_DAYS = {
    "GC": (date(2026, 9, 24) - date(2026, 4, 1)).days + 1,
    "ES": (date(2026, 9, 24) - date(2026, 6, 1)).days + 1,
    "NQ": (date(2026, 9, 24) - date(2026, 6, 1)).days + 1,
}
FORWARD_DAYS = (date(2027, 9, 24) - date(2026, 9, 24)).days

print(f"C. batch 1 projected to 2027-09-24 ({FORWARD_DAYS} days), kappa {KAPPA}, F_gate 8")
for product in ("GC", "ES", "NQ"):
    rate = ADMITTED[product] / WINDOW_DAYS[product]
    print(f"  {product}: admission rate {rate:.3f} a calendar day over {WINDOW_DAYS[product]} days; "
          f"forward sessions {rate * FORWARD_DAYS:.0f}")
for arm in ("F1", "F4", "A4", "A5"):
    count = 0.0
    weighted_t = 0.0
    dates = 0.0
    for product in ("GC", "ES", "NQ"):
        sessions = HOLDOUT[product] + ADMITTED[product] / WINDOW_DAYS[product] * FORWARD_DAYS
        here = RATE[arm][product] * sessions
        count += here
        weighted_t += here * T_MEAN[arm][product]
        dates = max(dates, sessions)
    t_mean = weighted_t / count
    need, bar, df = n_req(t_mean, 8, round(dates))
    print(
        f"  {arm}: projected worst-case count {count:.0f} over about {dates:.0f} dates, mean T "
        f"{t_mean:.3f}; n_req {need} (bar {bar:.3f}); {'passes' if count >= need else 'parked'}; "
        f"MDE at the horizon {mde(t_mean, 8, round(dates), count):.3f} R"
    )

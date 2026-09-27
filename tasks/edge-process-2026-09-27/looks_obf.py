"""Planning arithmetic: Bonferroni over two looks against O'Brien-Fleming, normal approximation.

Per test, the error spent across both looks is 0.05 / (2 tests x K cards). Bonferroni gives each
look half of it. O'Brien-Fleming at information 0.5 and 1.0 uses bars c*sqrt(2) and c with
P(Z1 >= c sqrt 2 or Z2 >= c) = alpha, corr(Z1, Z2) = sqrt(0.5). Prints both look-2 bars and the
trades needed for 80% power at look 2 alone, relative to Bonferroni. Pure computation.
"""

from math import sqrt

from scipy.optimize import brentq
from scipy.stats import multivariate_normal, norm

POWER_Z = norm.isf(0.2)
for k in (1, 2, 3, 4, 6):
    alpha = 0.05 / (2 * k)
    bonf = norm.isf(alpha / 2)
    rho = sqrt(0.5)
    mvn = multivariate_normal(mean=[0, 0], cov=[[1, rho], [rho, 1]])

    def excess(c):
        both_below = mvn.cdf([c * sqrt(2), c])  # noqa: B023
        return (1 - both_below) - alpha  # noqa: B023

    obf = brentq(excess, 1.0, 6.0)
    ratio = ((obf + POWER_Z) / (bonf + POWER_Z)) ** 2
    print(
        f"K {k}: family {4 * k}, Bonferroni bar {bonf:.3f} at each look; O'Brien-Fleming bars "
        f"{obf * sqrt(2):.3f} and {obf:.3f}; trades for look-2 power, OBF / Bonferroni {ratio:.3f}"
    )

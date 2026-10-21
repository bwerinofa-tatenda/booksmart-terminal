"""Closed-form pass probability of a trailing-drawdown evaluation. Not a backtest.

Daily P&L is taken as Brownian motion with drift mu and sd sigma per session. Two results carry it:
the running high at the first drawdown of D is exponential with mean
m = sigma^2 / (2 mu) * (exp(2 mu D / sigma^2) - 1), which is D at mu = 0 (Lehoczky 1977); and the
gambler's-ruin probability of rising from x to T over a fixed floor. It ignores that the firms trail
only on end-of-day balances, that days are discrete, and every rule except the drawdown and the target.
The moments are facts_probe's: 23 sessions, 09-21 to 10-21.
"""
import math

D, T = 2000.0, 3000.0
SCENARIOS = {
    # case: (sd, {scenario: mean per session})
    "F1": (420.0, {"in-sample at Topstep's fees": 3714 / 23, "holdout at Topstep's fees (~0)": 0.0,
                   "no gross edge, Topstep's fees": -(502 * 1.00 + 288) / 23}),
    "F3": (551.0, {"in-sample at Topstep's fees": 4306 / 23, "holdout at Topstep's fees (~0)": 0.0,
                   "no gross edge, Topstep's fees": -(569 * 1.00 + 332) / 23}),
}


def high_mean(mu, sd, d):
    k = 2 * mu / sd**2
    return d if mu == 0 else (math.expm1(k * d)) / k


def rise(mu, sd, x, top):
    """Probability of reaching top before 0, from x."""
    if mu == 0:
        return x / top
    k = 2 * mu / sd**2
    return math.expm1(-k * x) / math.expm1(-k * top)


def topstep(mu, sd):
    """The MLL trails to the start balance and locks there."""
    return math.exp(-D / high_mean(mu, sd, D)) * rise(mu, sd, D, T)


def tradeify_select(mu, sd):
    """The drawdown trails to start + $100 and locks there."""
    return math.exp(-(D + 100) / high_mean(mu, sd, D)) * rise(mu, sd, D, T - 100)


def no_lock(mu, sd):
    return math.exp(-T / high_mean(mu, sd, D))


print("| case | drift scenario | size | mean $/session | sd | Topstep 50K | Tradeify Select 50K | no lock |")
print("|---|---|---|---|---|---|---|---|")
for case, (sd, drifts) in SCENARIOS.items():
    for name, mu in drifts.items():
        for size, k in (("2 micros", 1.0), ("3 micros", 1.5)):
            m, s = mu * k, sd * k
            print(f"| {case} | {name} | {size} | {m:+,.0f} | {s:,.0f} | {topstep(m, s):.0%} | "
                  f"{tradeify_select(m, s):.0%} | {no_lock(m, s):.0%} |")

print(f"\nZero drift, Topstep XFA: expected withdrawals = expected loss the firm absorbs = D / e = ${D / math.e:,.0f}"
      f" before the split, if no payout is taken before the MLL locks.")

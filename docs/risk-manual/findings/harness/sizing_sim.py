"""Pass-probability simulation for a FundingPips two-step evaluation.

Reproduces docs/risk-manual/findings/sizing-simulation-2026-08-07.md.

TWO PLANS.  The operator confirmed 2-Step PRO on 2026-08-07, which is the
default here.  Standard stays selectable because chapter 04's published band
was derived on it and the manual still cites that derivation.

WHAT THIS IS AND IS NOT.  This is a SIMULATION, not a measurement.  Its two
most important inputs, the win rate and the payoff, have never been measured on
this system.  The win rate is swept rather than assumed for that reason.  The
payoff of 1.67R comes from the operator's own worked example.  Read the output
as "what would happen IF", never as "what will happen".

The two measured inputs are real and come from research.mae, built by
harness/mae.sql:
  - the equity trough on a losing gold trade, in units of the stop
  - the equity trough on a winning gold trade, in units of the stop
Both matter because the account is breached on EQUITY including floating profit
and loss, on touch.  The trough is what the limit sees.  The realised loss is
what the balance sees.  They are different numbers and this script tracks both.

Usage:
    docker exec -i booksmart-timescaledb-1 psql -U booksmart -d booksmart -At \
      -c "select round(((entry-min_low)/d)::numeric,4) from research.mae \
          where product='GC' and long_out='long_loss';" > gc_loss.csv
    docker exec -i booksmart-timescaledb-1 psql -U booksmart -d booksmart -At \
      -c "select round(((entry-min_low)/d)::numeric,4) from research.mae \
          where product='GC' and long_out='long_win';"  > gc_win_mae.csv
    python sizing_sim.py gc_loss.csv gc_win_mae.csv [pro|standard]
"""

import sys

import numpy as np

# FundingPips published terms.  Verify against the live dashboard before use.
#   DLL  daily loss limit, percent of the higher of the day's opening balance
#        and opening equity, fixed at 00:00 platform time
#   MLL  maximum loss limit, STATIC, from the initial balance
#   T1   phase 1 profit target
#   T2   phase 2 profit target
PLANS = {
    "pro":      {"DLL": 0.03, "MLL": 0.06, "T1": 0.06, "T2": 0.06},
    "standard": {"DLL": 0.05, "MLL": 0.10, "T1": 0.08, "T2": 0.05},
}
PLAN = sys.argv[3] if len(sys.argv) > 3 else "pro"
DLL = PLANS[PLAN]["DLL"]
MLL = PLANS[PLAN]["MLL"]
T1 = PLANS[PLAN]["T1"]
T2 = PLANS[PLAN]["T2"]

R = 200 / 120.0  # payoff, from the operator's 200-pip target against a 120-pip stop
MAXDAYS = 200    # roughly one trading year.  Swept at the end: the plan itself
                 # sets no deadline, and the answer below 0.33% depends on one.
MAXTRADES = 3    # per day.  The trader manual says a day with no trade is normal.
NPATH = 20000
SEED = 11

RISKS = (0.0020, 0.0025, 0.0033, 0.005, 0.0075, 0.010, 0.015, 0.025)
WRS = (0.40, 0.45, 0.50)


def run(rng, loss_draw, win_mae, wr, risk, target, realistic, detail=False):
    """Return the fraction of paths that reach `target` before breaching.

    realistic=False models every loss as exactly one stop, which is what a
    balance-triggered account would see.  realistic=True checks both limits at
    the equity trough, sampling the measured draw distributions.

    detail=True instead returns (passed, breached, ran_out), which separates the
    two ways a path can fail.  They pull in opposite directions.
    """
    eq = np.ones(NPATH)
    floor = 1.0 - MLL
    alive = np.ones(NPATH, bool)
    won = np.zeros(NPATH, bool)

    for _ in range(MAXDAYS):
        if not (alive & ~won).any():
            break
        day_start = eq.copy()
        for _ in range(MAXTRADES):
            active = alive & ~won
            if not active.any():
                break
            budget = DLL * day_start - (day_start - eq)   # room left today
            unit = np.minimum(risk * eq, budget)          # one stop, in currency
            take = active & (unit > 1e-6)
            win = rng.random(NPATH) < wr

            if realistic:
                draw = np.where(win, rng.choice(win_mae, NPATH),
                                rng.choice(loss_draw, NPATH))
                trough = eq - unit * draw
                alive &= ~(take & (trough <= floor))                    # MLL on touch
                alive &= ~(take & ((day_start - trough) >= DLL * day_start))  # DLL on touch

            eq = np.where(take & alive, eq + np.where(win, unit * R, -unit), eq)
            alive &= eq > floor
            won |= alive & (eq >= 1.0 + target)

    if detail:
        return won.mean(), (~alive).mean(), (alive & ~won).mean()
    return won.mean()


def main():
    loss_draw = np.loadtxt(sys.argv[1])
    win_mae = np.loadtxt(sys.argv[2])
    rng = np.random.default_rng(SEED)

    print("measured gold draws: %d losses (p50 %.2f, p95 %.2f, max %.2f), "
          "%d wins (p50 %.2f, p95 %.2f)"
          % (len(loss_draw), np.percentile(loss_draw, 50),
             np.percentile(loss_draw, 95), loss_draw.max(),
             len(win_mae), np.percentile(win_mae, 50),
             np.percentile(win_mae, 95)))

    def table(realistic, risks=RISKS):
        print("  plan %s: DLL %.0f%%, MLL %.0f%%, targets %.0f%% and %.0f%%"
              % (PLAN, 100 * DLL, 100 * MLL, 100 * T1, 100 * T2))
        print("  both phases, %d paths, payoff %.2fR, %d-day deadline"
              % (NPATH, R, MAXDAYS))
        print("  risk      40%       45%       50%      worst")
        for risk in risks:
            vals = [run(rng, loss_draw, win_mae, wr, risk, T1, realistic)
                    * run(rng, loss_draw, win_mae, wr, risk, T2, realistic)
                    for wr in WRS]
            print("  %.2f%%  " % (risk * 100)
                  + "".join(" %5.1f%%  " % (100 * v) for v in vals)
                  + " %5.1f%%" % (100 * min(vals)))

    for label, realistic in (("balance-triggered (loss = exactly one stop)", False),
                             ("equity-triggered on touch (the real account)", True)):
        print("\n%s" % label)
        table(realistic)

    # Horizon sweep.  The 200-day deadline is a modelling input, not an account
    # rule, and the answer below 0.33% depends entirely on it.  Sizes at and
    # above 0.33% never run out of days, so they must be insensitive to it.
    global MAXDAYS
    small = (0.0010, 0.0017, 0.0020, 0.0025, 0.0033, 0.005)
    for days in (200, 1000):
        MAXDAYS = days
        print("\nhorizon sweep, equity-triggered")
        table(True, small)
    MAXDAYS = 200

    # How each path ended, phase 1 only.  Too small fails by timeout, too large
    # fails by breach, and the two failures do not cost the same.
    print("\nphase 1 only, equity-triggered, pass / breached / ran out of days")
    print("  risk   " + "".join("       %d%%           " % (100 * w) for w in WRS))
    for risk in (0.0020, 0.0025, 0.005, 0.010, 0.015, 0.025):
        cells = []
        for wr in WRS:
            p, b, t = run(rng, loss_draw, win_mae, wr, risk, T1, True, detail=True)
            cells.append("  %4.1f / %4.1f / %4.1f" % (100 * p, 100 * b, 100 * t))
        print("  %.2f%%  " % (risk * 100) + "".join(cells))


if __name__ == "__main__":
    main()

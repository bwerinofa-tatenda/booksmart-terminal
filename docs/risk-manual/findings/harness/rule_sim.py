"""Score the v2 sizing rule against the measured excursion draws.

Reproduces docs/risk-manual/findings/sizing-rule-2026-08-08.md and
docs/risk-manual/findings/concurrent-positions-2026-08-08.md.

    python rule_sim.py

THIS SCRIPT AND sizing_sim.py ARE NOT THE SAME MODEL, and the difference is the
whole point of this one.  sizing_sim.py runs a CONSTANT fraction of equity and
reproduces the v1 finding.  Its own limits section says that no table in it
scores the rule the reader was given.  This script runs the rule.

THE RULE, as ruled by the operator on 2026-08-08:

    the first position of the day  risks two fifths of the daily loss limit
    every position after that      risks 70 percent of the headroom left today
    no position ever               risks more than a fifth of the way to the floor

    headroom left today = the daily loss limit
                          minus every closed loss at its real size
                          minus every open position at its stop

    three trades a day, taken not lost

The divisor under the daily limit is how many stop distances the position can
travel against you before the day is gone.  The opener carries 2.50 of them.
Every position after it carries 1/0.70, which is 1.43.  That quantity is called
STOPS OF ABSORPTION throughout the manual and it is what section 1 below
measures directly.

WHAT IS MEASURED AND WHAT IS ASSUMED.  The draw distributions are measured, on
1,379 gold trades and about 400 each on ES and NQ.  The win rate and the payoff
are NOT measured on this system.  They are the operator's targets, so every
grid keeps a 40 and a 50 percent column to price being wrong.

The six input files hold the equity trough of one trade in units of its stop.
They are committed so that this runs without a database, which matters because
the history plant deletes expired contracts.  They were built from research.mae
(harness/mae.sql) with:

    select round(((entry-min_low)/d)::numeric,4) from research.mae
     where product='GC' and long_out='long_loss';    -> gc_loss.csv
     where product='GC' and long_out='long_win';     -> gc_win.csv
     ... and the same for ES and NQ.
"""

import numpy as np

PRODUCTS = ("ES", "GC", "NQ")

# FundingPips 2-Step Pro.  Verify against the live dashboard before relying on
# it.  DLL resets daily off the day's opening balance.  MLL is static.
DLL, MLL, T1, T2 = 0.03, 0.06, 0.06, 0.06

OPENER = 1 / 2.5   # the first position of the day, as a fraction of the DLL
FRAC = 0.70        # every position after it, as a fraction of what is left
FLOORDIV = 5.0     # no position exceeds a fifth of the distance to the floor

# Every cell gets its own generator, seeded from the cell's own coordinates.
# A single generator running through the tables in sequence makes a figure
# depend on how many tables came before it, so the same configuration prints
# two different values in two places. v1 carried that as a declared limit.
MAXDAYS, MAXTRADES, NPATH, SEED = 400, 3, 50_000, 11
WRS = (0.40, 0.50, 0.60, 0.70)
PAYOFFS = (1.5, 2.0, 2.5)
WR_REF, PAYOFF_REF = 0.60, 2.0


def load(product):
    lo = np.loadtxt(f"{product.lower()}_loss.csv")
    wi = np.loadtxt(f"{product.lower()}_win.csv")
    return lo, wi


def trough(rng, loss, win, wr, n, shared_u=None):
    """Sample the equity trough of one position, in units of its stop.

    shared_u forces every position in a set to take the SAME percentile, which
    is what two trades in one product, or in ES and NQ together, look like.
    """
    u = rng.random(n) if shared_u is None else shared_u
    return np.where(rng.random(n) < wr, np.quantile(win, u), np.quantile(loss, u))


# ---------------------------------------------------------------- section 1

def absorption_table():
    """What fraction of LOSING trades travels past a given divisor.

    A position sized at one Nth of the remaining budget survives every draw
    below N stops and ends the day on any draw above it.  This is the marginal
    measurement, so it needs no simulation and no assumed win rate.
    """
    divisors = [(15.00, "v1, a flat 0.20 percent"),
                (2.50, "the opener under the rule"),
                (2.00, "a 50 percent decay"),
                (1.43, "the rule, every trade after the opener"),
                (1.06, "three positions open at once")]
    print("\n1. STOPS OF ABSORPTION: percent of LOSING trades that end the day")
    print(f"{'stops':>7}  {'what carries it':<40} " + "".join(f"{p:>7}" for p in PRODUCTS))
    for d, label in divisors:
        cells = []
        for p in PRODUCTS:
            lo, _ = load(p)
            cells.append(f"{100.0 * (lo > d).mean():6.2f}%")
        print(f"{d:7.2f}  {label:<40} " + "".join(f"{c:>7}" for c in cells))
    print("  n = " + ", ".join(f"{p} {len(load(p)[0])}" for p in PRODUCTS))


# ---------------------------------------------------------------- section 2

def run(rng, loss, win, wr, payoff, target, frac=FRAC, cap_opener=True):
    """Fraction of paths that reach `target` before touching either limit.

    Both limits are checked at the EQUITY TROUGH, because the firm reads equity
    including floating profit and loss, on touch, at any instant.

    frac=None disables the decay and runs a flat opener-sized position every
    trade.  That is the control that shows what the decay is worth.
    """
    eq, floor = np.ones(NPATH), 1.0 - MLL
    alive, won = np.ones(NPATH, bool), np.zeros(NPATH, bool)
    for _ in range(MAXDAYS):
        if not (alive & ~won).any():
            break
        day_start = eq.copy()
        for t in range(MAXTRADES):
            active = alive & ~won
            if not active.any():
                break
            budget = DLL * day_start - (day_start - eq)
            if frac is None:
                unit = OPENER * DLL * day_start
            else:
                unit = frac * budget
                if t == 0 and cap_opener:
                    unit = np.minimum(unit, OPENER * DLL * day_start)
            unit = np.minimum(unit, (eq - floor) / FLOORDIV)
            unit = np.maximum(unit, 0.0)
            take = active & (unit > 1e-9)
            w = rng.random(NPATH) < wr
            u = rng.random(NPATH)
            draw = np.where(w, np.quantile(win, u), np.quantile(loss, u))
            tr = eq - unit * draw
            alive &= ~(take & (tr <= floor))
            alive &= ~(take & ((day_start - tr) >= DLL * day_start))
            eq = np.where(take & alive, eq + np.where(w, unit * payoff, -unit), eq)
            alive &= eq > floor
            won |= alive & (eq >= 1.0 + target)
    return won.mean(), (~alive).mean()


def cell(product, wr, payoff, **kw):
    """One grid cell, generated from its own coordinates so that it never
    depends on how many other cells were computed first."""
    lo, wi = load(product)
    key = [SEED, PRODUCTS.index(product), int(1000 * wr), int(1000 * payoff),
           int(1000 * (kw.get("frac") or 0.0))]
    p1, b1 = run(np.random.default_rng(key + [1]), lo, wi, wr, payoff, T1, **kw)
    p2, _ = run(np.random.default_rng(key + [2]), lo, wi, wr, payoff, T2, **kw)
    return p1 * p2, b1


def grid():
    print("\n2. PASS PROBABILITY UNDER THE RULE, both phases")
    print("   breach rate of a SINGLE phase in brackets")
    for p in PRODUCTS:
        print(f"\n  {p}")
        print(f"  {'payoff':>8}" + "".join(f"{int(100*w):>7}% win " for w in WRS))
        for payoff in PAYOFFS:
            cells = [cell(p, wr, payoff) for wr in WRS]
            print(f"  {payoff:7.1f}R"
                  + "".join(f"{100*v:8.1f} ({100*b:4.1f})" for v, b in cells))


# ---------------------------------------------------------------- section 3

def controls():
    print(f"\n3. WHAT THE DECAY IS WORTH, at {WR_REF:.0%} and {PAYOFF_REF}R")
    print(f"  {'model':<44}" + "".join(f"{p:>18}" for p in PRODUCTS))
    variants = [("no decay, a flat opener-sized position", {"frac": None}),
                ("the rule, 70 percent of what is left", {}),
                ("the same rule at 50 percent", {"frac": 0.50})]
    for label, kw in variants:
        cells = []
        for p in PRODUCTS:
            v, b = cell(p, WR_REF, PAYOFF_REF, **kw)
            cells.append(f"{100*v:7.1f}% ({100*b:4.1f}%)")
        print(f"  {label:<44}" + "".join(f"{c:>18}" for c in cells))
    print("  pass, both phases (breach of a single phase).  The middle row is"
          " the same configuration as the 60 percent, 2.0R cell above,"
          " and it prints the same number.")


# ---------------------------------------------------------------- section 4

def concurrency():
    """Price a second and a third position opened beside a live one.

    An open position reserves at its STOP, on the operator's ruling: once the
    position is open the full stop is already accepted.  The account, however,
    breaches on the trough, which is what this section measures.
    """
    r = [OPENER]                                   # 0.400 of the daily limit
    while len(r) < 3:
        r.append(FRAC * (1.0 - sum(r)))            # 0.420, then 0.126
    print("\n4. WHAT A SECOND AND A THIRD OPEN POSITION COST")
    print(f"   chance the DAY ends, at {WR_REF:.0%} win rate")
    print(f"  {'positions open':<16}{'sizes, x the limit':<26}{'stops':>6}"
          + "".join(f"{p + ' ind':>9}{p + ' cor':>9}" for p in PRODUCTS))
    for k in (1, 2, 3):
        sizes = r[:k]
        stops = 1.0 / sum(sizes)
        cells = []
        for p in PRODUCTS:
            lo, wi = load(p)
            rng = np.random.default_rng(SEED)
            for corr in (False, True):
                u = rng.random(NPATH) if corr else None
                total = sum(s * trough(rng, lo, wi, WR_REF, NPATH, u) for s in sizes)
                cells.append(f"{100 * (total > 1.0).mean():8.2f}%")
        shown = ", ".join(f"{s:.3f}" for s in sizes)
        print(f"  {k:<16}{shown:<26}{stops:6.2f}" + "".join(cells))
    print("  ind = the positions draw independently."
          " cor = both take the same percentile.")


if __name__ == "__main__":
    print(f"v2 sizing rule: opener {OPENER:.3f} of the daily limit, "
          f"then {FRAC:.0%} of what is left, floor term 1/{FLOORDIV:.0f}")
    print(f"plan: DLL {DLL:.0%}, MLL {MLL:.0%}, targets {T1:.0%} and {T2:.0%}. "
          f"{MAXTRADES} trades a day, {NPATH} paths, {MAXDAYS}-day horizon")
    absorption_table()
    grid()
    controls()
    concurrency()

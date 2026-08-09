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

THE THIRD CLAUSE BINDS FROM TRADE TWO OF DAY ONE, and this was not obvious.
At a fresh account the floor cap and the opener are the SAME NUMBER by identity:
the cap is M*B/5, the opener is 0.4*D*B, and M = 2D makes them equal.  So on any
doubling plan the floor clause is live from the very first day.  The operator's
own worked example gave 0.420 on trade two, which is legal only above 1.0162 x
the initial balance.  RULED 2026-08-08: the three clauses are the rule and the
worked example was rough.  The distance to the floor is measured AFTER reserving
an open position at its stop, the same treatment headroom already gives it.

STOPS OF ABSORPTION is how many stop distances a position travels before the
budget it draws on is gone.  A DIFFERENT CLAUSE BINDS ON EACH TRADE, so there is
no single figure for "every trade after the opener":

    trade 1   the opener clause binds       2.500 stops
    trade 2   the FLOOR clause binds        1.875 stops
    trade 3   the 70 percent clause binds   1.429 stops

Section 1 measures each of those divisors directly against the real draws.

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


def trough(rng, loss, win, wr, n, shared=None):
    """Sample the equity trough of one position, in units of its stop.

    shared is None for independent positions.  Pass the (u, w) pair returned by
    shared_draw() to force every position in a set onto the SAME percentile AND
    the SAME win-or-loss outcome, which is what two trades in one product look
    like, and what ES against NQ approaches.

    CORRECTED 2026-08-08.  The first version shared only the percentile and drew
    a fresh outcome coin per position, so a "correlated" pair could hold one
    winner and one loser.  The OUTCOME is the dominant term, because the loser
    distribution is far fatter than the winner one, so that version understated
    the correlated case by more than half at three positions.
    """
    if shared is None:
        u, w = rng.random(n), rng.random(n) < wr
    else:
        u, w = shared
    return np.where(w, np.quantile(win, u), np.quantile(loss, u))


def shared_draw(rng, wr, n):
    """One percentile and one outcome, to be reused by every position in a set."""
    return rng.random(n), rng.random(n) < wr


def sizes_under(reading, eq=1.0, day_start=1.0):
    """The size of each of three positions opened one beside the other.

    reading='rule'     applies all three clauses, so the floor clause binds.
    reading='headroom' applies the first two only, which is the operator's own
                       worked example.  The two disagree below 1.0162 x the
                       initial balance and section 4 reports both.
    """
    floor, out, spent = 1.0 - MLL, [], 0.0
    for t in range(3):
        unit = FRAC * (DLL * day_start - spent)
        if t == 0:
            unit = min(unit, OPENER * DLL * day_start)
        if reading == "rule":
            unit = min(unit, (eq - floor) / FLOORDIV)
        out.append(unit / (DLL * day_start))
        spent += unit
        eq -= unit
    return out


# ---------------------------------------------------------------- section 1

def absorption_table():
    """What fraction of LOSING trades travels past a given divisor.

    A position sized at one Nth of the remaining budget survives every draw
    below N stops and ends the day on any draw above it.  This is the marginal
    measurement, so it needs no simulation and no assumed win rate.
    """
    # A DIFFERENT CLAUSE BINDS ON EACH TRADE, which is why there is no single
    # figure for "every trade after the opener".  At a fresh account:
    #   trade 1  the opener clause binds        2.500 stops
    #   trade 2  the FLOOR clause binds         1.875 stops
    #   trade 3  the 70 percent clause binds    1.429 stops
    divisors = [(15.00, "v1, a flat 0.20 percent"),
                (2.50, "trade one, the opener clause"),
                (2.00, "a 50 percent decay, for comparison"),
                (1.875, "trade two, the FLOOR clause binding"),
                (1.43, "trade three, the 70 percent clause"),
                (1.09, "three positions open at once")]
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

def run(rng, loss, win, wr, payoff, target, frac=FRAC, cap_opener=True,
        use_floor=True):
    """Fraction of paths that reach `target` before touching either limit.

    Both limits are checked at the EQUITY TROUGH, because the firm reads equity
    including floating profit and loss, on touch, at any instant.

    frac=None disables the decay and runs a flat opener-sized position every
    trade.  That is the control that shows what the decay is worth.

    use_floor=False removes the third clause entirely, so nothing shrinks the
    size as the account falls toward the floor.  That is the control for the
    RISK RAMP, which is what chapter 11 is about.  The decay control above acts
    WITHIN a day and resets every morning.  This one acts ACROSS days and does
    not, so the two price different things and neither substitutes for the
    other.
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
            if use_floor:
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
    # APPEND ONLY, and only for the new arm.  Extending this key for every cell
    # would reseed every published figure in the findings and the chapters.
    if not kw.get("use_floor", True):
        key.append(7)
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
                ("the same rule at 50 percent", {"frac": 0.50}),
                ("the rule with NO floor clause, so no ramp",
                 {"use_floor": False}),
                ("no ramp and no decay, both controls at once",
                 {"frac": None, "use_floor": False})]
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

    Reported under BOTH readings of the rule, because they disagree.  At a fresh
    account the floor clause and the opener are the same number by identity, so
    the floor clause binds from the second position onward.  Which reading the
    manual states is the operator's to rule.
    """
    for reading in ("rule", "headroom"):
        r = sizes_under(reading)
        print(f"\n4{'ab'[reading == 'headroom']}. A SECOND AND A THIRD OPEN "
              f"POSITION, reading = {reading}")
        print(f"    chance the DAY ends, at {WR_REF:.0%} win rate, "
              f"at a FRESH account")
        print(f"  {'open':<6}{'sizes, x the limit':<26}{'stops':>6}"
              + "".join(f"{p + ' ind':>10}{p + ' same':>10}" for p in PRODUCTS))
        for k in (1, 2, 3):
            sizes, cells = r[:k], []
            for p in PRODUCTS:
                lo, wi = load(p)
                for corr in (False, True):
                    # seeded from the cell's own coordinates, as section 2 is
                    rng = np.random.default_rng(
                        [SEED, PRODUCTS.index(p), k, int(corr),
                         int(reading == "rule")])
                    sh = shared_draw(rng, WR_REF, NPATH) if corr else None
                    tot = sum(s * trough(rng, lo, wi, WR_REF, NPATH, sh)
                              for s in sizes)
                    cells.append(f"{100 * (tot > 1.0).mean():9.2f}%")
            shown = ", ".join(f"{s:.3f}" for s in sizes)
            print(f"  {k:<6}{shown:<26}{1.0 / sum(sizes):6.2f}" + "".join(cells))
    print("\n  ind  = the positions draw independently. The optimistic bound.")
    print("  same = every position takes the same percentile AND the same"
          " win-or-loss outcome.")
    print("         Two trades in one product. ES against NQ approaches it.")
    print("  The truth is BETWEEN these two, not outside them.")


def day_trace():
    """The three clauses disagree, and this is where you can see it.

    At a FRESH account the floor clause and the opener are the same number by
    identity: the cap is M*B/5 and the opener is 0.4*D*B, and M = 2D makes them
    equal.  So on any doubling plan the floor clause binds from the SECOND
    position of the very first day, and the operator's worked example, which
    gives 0.420 on trade two, is legal only above 1.0162 x the initial balance.
    """
    print("\n0. ONE LOSING DAY AT A FRESH ACCOUNT, all three clauses applied")
    print(f"   floor cap at the initial balance = {MLL / FLOORDIV:.5f}"
          f"   opener = {OPENER * DLL:.5f}   equal by identity when M = 2D")
    print(f"  {'t':>2}{'budget':>9}{'0.7*bud':>9}{'floor cap':>10}"
          f"{'opener':>9}{'UNIT':>9}{'x limit':>9}")
    eq, day_start, floor, spent = 1.0, 1.0, 1.0 - MLL, 0.0
    for t in range(MAXTRADES):
        budget = DLL * day_start - spent
        unit = FRAC * budget
        cap = OPENER * DLL * day_start
        if t == 0:
            unit = min(unit, cap)
        fc = (eq - floor) / FLOORDIV
        unit = min(unit, fc)
        print(f"  {t:>2}{budget:>9.5f}{FRAC * budget:>9.5f}{fc:>10.5f}"
              f"{cap:>9.5f}{unit:>9.5f}{unit / (DLL * day_start):>9.4f}")
        eq -= unit
        spent += unit
    print(f"   three-loss day = {100 * spent / (DLL * day_start):.2f} percent"
          f" of the daily limit")
    print(f"   the same day WITHOUT the floor clause = "
          f"{100 * sum(sizes_under('headroom')):.2f} percent")


# ---------------------------------------------------------------- section 5

EXITS = (0.25, 0.50, 0.60, 0.75, 0.90)


def early_exit():
    """Is a failed trade worth holding?  Measured, not modelled.

    Every trade in the study that reached x against the trader, counted by
    outcome.  Every loser reaches every x below 1.0 by construction, because
    the loss file is the trough of a trade that closed at its stop, so the
    denominator is (winners still alive at x) + (all losers).

    The comparison is a cost in units of R.  Cutting costs x.  Holding costs
    1 - p*(k+1) at payoff k.  The 3se column is the band on p itself.  The
    band on the COST is (k+1) times it, so at 2R multiply the printed 3se by
    three before you compare it against a margin.
    """
    print("")
    print("5. GETTING OUT BEFORE THE STOP. Measured, one assumed payoff")
    for prod in PRODUCTS:
        lo, wi = load(prod)
        base = len(wi) / (len(wi) + len(lo))
        print("")
        print(f"  {prod}  n = {len(wi) + len(lo)}  "
              f"unconditional win rate {100 * base:.1f} percent")
        print(f"  {'x':>6}{'p(win|x)':>10}{'3se':>8}{'cut':>7}"
              f"{'hold1.5R':>10}{'hold2R':>8}{'hold2.5R':>10}{'call@2R':>9}")
        for x in EXITS:
            alive = int((wi >= x).sum())
            n = alive + len(lo)
            q = alive / n
            se = (q * (1 - q) / n) ** 0.5
            hold = {k: 1 - q * (k + 1) for k in PAYOFFS}
            call = "cut" if x < hold[2.0] else "hold"
            print(f"  {x:>6.2f}{q:>10.3f}{3 * se:>8.3f}{x:>7.2f}"
                  f"{hold[1.5]:>10.3f}{hold[2.0]:>8.3f}{hold[2.5]:>10.3f}"
                  f"{call:>9}")
    print("")
    print("  Winners a stop tightened from the start would have killed:")
    print(f"  {'stop at':>9}" + "".join(f"{p:>8}" for p in PRODUCTS))
    for x in (0.25, 0.50, 0.75):
        row = [100 * float((load(p)[1] >= x).mean()) for p in PRODUCTS]
        print(f"  {x:>9.2f}" + "".join(f"{v:>7.1f}%" for v in row))
    print("")
    print("  What an early exit hands back, second trade, fresh account:")
    print(f"  {'opener out at':>15}{'size x limit':>14}{'absorption':>12}")
    for x in (1.00, 0.75, 0.50, 0.25):
        spent = OPENER * x
        headroom = 1.0 - spent
        fc = (MLL - spent * DLL) / FLOORDIV / DLL
        unit = min(FRAC * headroom, fc)
        print(f"  {x:>15.2f}{unit:>14.3f}{headroom / unit:>12.2f}")


if __name__ == "__main__":
    print(f"v2 sizing rule: opener {OPENER:.3f} of the daily limit, "
          f"then {FRAC:.0%} of what is left, floor term 1/{FLOORDIV:.0f}")
    print(f"plan: DLL {DLL:.0%}, MLL {MLL:.0%}, targets {T1:.0%} and {T2:.0%}. "
          f"{MAXTRADES} trades a day, {NPATH} paths, {MAXDAYS}-day horizon")
    day_trace()
    absorption_table()
    grid()
    controls()
    concurrency()
    early_exit()

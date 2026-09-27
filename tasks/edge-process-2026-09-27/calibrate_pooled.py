"""Read-only: the POOLED design effect of each arm over the first screen's discovery halves.

Per arm: every product's kept discovery trades together, clustered by session DATE (so GC, ES and
NQ trades on one date share a cluster). Prints n, G, iid sd, CR1-effective sd, design effect and
eff / sqrt(mean T). Also the ES and NQ same-date pairs. Nothing is written but stdout.
Run from the main tree: PYTHONPATH=src python <this file>
"""

import sys
import time
from collections import defaultdict
from math import sqrt
from pathlib import Path
from statistics import fmean, pstdev

ROOT = Path(r"C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal")
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from scripts import first_screen as fs  # noqa: E402
from scripts.first_screen_arms import DETECTORS  # noqa: E402
from scripts.first_screen_data import (  # noqa: E402
    PRODUCTS,
    admitted_sessions,
    check_admitted,
    parse_bars,
    pull_sql,
    run_psql,
)
from scripts.score_state_expectancy import clustered_se  # noqa: E402


def stats(trades):
    n = len(trades)
    net = [t.net for t in trades]
    days = [t.day for t in trades]
    g = len(set(days))
    se = clustered_se(net, days) * sqrt(g / (g - 1))
    eff = se * sqrt(n)
    iid = pstdev(net)
    mean_t = fmean(t.reach / t.d for t in trades)
    return n, g, fmean(net), iid, eff, mean_t


def main():
    t_start = time.time()
    kept = defaultdict(list)
    for product in PRODUCTS:
        bars = parse_bars(run_psql(pull_sql(product)))
        admitted = admitted_sessions(bars, product)
        check_admitted(product, admitted)
        run = fs.score_sessions(product, bars, admitted, "discovery")
        for arm in DETECTORS:
            kept[arm] += run.trades[arm]
        days = sorted({ctx for arm in DETECTORS for ctx in (t.day for t in run.trades[arm])})
        print(f"{product}: discovery trade dates {days[0]} to {days[-1]}")
    for arm in DETECTORS:
        trades = kept[arm]
        if len(trades) < 30:
            print(f"{arm} pooled: n {len(trades)}, skipped")
            continue
        n, g, e, iid, eff, mean_t = stats(trades)
        by_day = defaultdict(set)
        for t in trades:
            by_day[t.day].add(t.product)
        shared = sum(len(p) > 1 for p in by_day.values())
        print(
            f"{arm} pooled: n {n}, G {g}, dates with 2+ products {shared}, e_net {e:+.4f}, "
            f"iid sd {iid:.3f}, CR1 eff sd {eff:.3f}, design effect {(eff / iid) ** 2:.2f}, "
            f"mean T {mean_t:.3f}, eff / sqrt(mean T) {eff / sqrt(mean_t):.3f}"
        )
        esnq = [t for t in trades if t.product in ("ES", "NQ")]
        if len(esnq) >= 30:
            n, g, e, iid, eff, mean_t = stats(esnq)
            print(
                f"   ES+NQ only: n {n}, G {g}, iid sd {iid:.3f}, eff sd {eff:.3f}, "
                f"design effect {(eff / iid) ** 2:.2f}, eff / sqrt(mean T) {eff / sqrt(mean_t):.3f}"
            )
    print(f"elapsed {time.time() - t_start:.1f} s")


if __name__ == "__main__":
    main()

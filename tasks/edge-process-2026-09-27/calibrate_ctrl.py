"""Read-only: CR1-effective sd of net R and of (net - control) per arm, pooled and per product.

The first screen's discovery trades (fs.score_sessions), clustered by session date. Prints, per
cell with n >= 30: n, G, eff sd of net, eff sd of net - control, both over sqrt(mean T).
Nothing is written but stdout. Run from the main tree.
"""

import sys
import time
from collections import defaultdict
from math import sqrt
from pathlib import Path
from statistics import fmean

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


def eff(values, days):
    g = len(set(days))
    return clustered_se(values, days) * sqrt(g / (g - 1)) * sqrt(len(values))


def show(label, trades):
    if len(trades) < 30:
        print(f"{label}: n {len(trades)}, skipped")
        return
    days = [t.day for t in trades]
    net = [t.net for t in trades]
    diff = [t.net - t.control for t in trades]
    root_t = sqrt(fmean(t.reach / t.d for t in trades))
    e_net, e_diff = eff(net, days), eff(diff, days)
    print(
        f"{label}: n {len(trades)}, G {len(set(days))}, eff sd net {e_net:.3f}, "
        f"eff sd net-ctrl {e_diff:.3f}, ratio {e_diff / e_net:.3f}, "
        f"net/sqrtT {e_net / root_t:.3f}, net-ctrl/sqrtT {e_diff / root_t:.3f}"
    )


def main():
    start = time.time()
    pooled = defaultdict(list)
    for product in PRODUCTS:
        bars = parse_bars(run_psql(pull_sql(product)))
        admitted = admitted_sessions(bars, product)
        check_admitted(product, admitted)
        run = fs.score_sessions(product, bars, admitted, "discovery")
        for arm in DETECTORS:
            pooled[arm] += run.trades[arm]
            show(f"{arm} {product}", run.trades[arm])
    for arm in DETECTORS:
        show(f"{arm} pooled", pooled[arm])
    print(f"elapsed {time.time() - start:.1f} s")


if __name__ == "__main__":
    main()

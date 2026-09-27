"""Read-only: do the tracked tuner trades CSV and the first screen's discovery cells CSV reproduce
from the current code and the database? Compares in memory; writes nothing but stdout.
Run from the main tree: PYTHONPATH=src python <this file>
"""

import sys
import time
from pathlib import Path

ROOT = Path(r"C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal")
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from scripts import first_screen as fs  # noqa: E402
from scripts import walk_forward_tuner as wf  # noqa: E402
from scripts.first_screen_data import (  # noqa: E402
    PRODUCTS,
    admitted_sessions,
    check_admitted,
    parse_bars,
    pull_sql,
    run_psql,
)


def main():
    start = time.time()
    pulled = {}
    for product in PRODUCTS:
        bars = parse_bars(run_psql(pull_sql(product)))
        admitted = admitted_sessions(bars, product)
        check_admitted(product, admitted)
        pulled[product] = (bars, admitted)
    tracked = (ROOT / wf.TRADES_CSV).read_text(encoding="utf-8")
    made = wf.trades_csv(wf.tune(*pulled["GC"]))
    print(f"tuner trades CSV identical: {made == tracked} ({len(made.splitlines())} lines made, "
          f"{len(tracked.splitlines())} tracked); {time.time() - start:.1f} s")
    runs = [fs.score_sessions(p, *pulled[p], "discovery") for p in PRODUCTS]
    results = [r for run in runs for r in fs.product_cells(run, fs.FAMILY)]
    cells = fs.cells_csv("discovery", results)
    tracked_cells = (ROOT / fs.CELLS_CSV["discovery"]).read_text(encoding="utf-8")
    print(f"first-screen discovery cells CSV identical: {cells == tracked_cells} "
          f"({len(cells.splitlines())} lines made, {len(tracked_cells.splitlines())} tracked); "
          f"{time.time() - start:.1f} s")


if __name__ == "__main__":
    main()

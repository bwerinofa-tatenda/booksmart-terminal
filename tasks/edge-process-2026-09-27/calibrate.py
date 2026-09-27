"""Read-only calibration for the edge-process plan: the first screen's DISCOVERY half only.

Per arm and product: the realized trades (must reproduce tasks/first-screen-cells-discovery.csv's
ALL rows), the outcome-free counts a power gate could use, mean T = reach / d, the per-trade sd
three ways, and the stop-exit charges this plan would add. Nothing is written but stdout.
Run from the main tree: PYTHONPATH=src python <this file>
"""

import sys
import time
from bisect import bisect_left
from collections import Counter
from math import sqrt
from pathlib import Path
from statistics import fmean, pstdev

ROOT = Path(r"C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal")
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from booksmart.products.registry import get_product  # noqa: E402
from scripts import first_screen as fs  # noqa: E402
from scripts.first_screen_arms import DETECTORS, Context  # noqa: E402
from scripts.first_screen_data import (  # noqa: E402
    PRODUCTS,
    admitted_sessions,
    check_admitted,
    half_days,
    parse_bars,
    pull_sql,
    run_psql,
    session_bars,
    session_start,
    split_sessions,
)
from scripts.first_screen_features import (  # noqa: E402
    build_session,
    cash_open_minute,
    features_of,
    norms_for,
    prior_window,
    slot_values,
)
from scripts.first_screen_scoring import (  # noqa: E402
    HORIZON,
    build_pool,
    entry_bar,
    geometry,
    score_firing,
    take_non_overlapping,
    tapes_of,
    with_controls,
)
from scripts.score_state_expectancy import clustered_se  # noqa: E402

SLIP_TICKS = {"GC": 0.720, "ES": 0.059, "NQ": 1.234}


def worst_case(entries):
    """Greedy non-overlap with every trade held the full horizon: reads no outcome."""
    taken = []
    for at in sorted(entries):
        if not taken or at > taken[-1] + HORIZON:
            taken.append(at)
    return taken


def main():
    t_start = time.time()
    for product in PRODUCTS:
        tick, t3 = fs.check_p7(product)
        hours = get_product(product).market_hours
        bars = parse_bars(run_psql(pull_sql(product)))
        admitted = admitted_sessions(bars, product)
        check_admitted(product, admitted)
        split = split_sessions([day for day, _ in admitted])
        days = set(half_days(split, "discovery"))
        cut = session_start(split.holdout[0], hours.tz)
        bars = [bar for bar in bars if bar.at < cut]
        grouped = session_bars(bars, admitted, hours.tz)
        sessions = [build_session(d, n, grouped[(d, n)], hours.tz) for d, n in admitted]
        features = [features_of(s) for s in sessions]
        history = [slot_values(f) for f in features]
        contexts = [
            Context(sessions[k], features[k], norms_for(prior_window(history, k)),
                    sessions[k - 1], cash_open_minute(hours), tick, t3)
            for k in range(len(sessions)) if sessions[k].day in days
        ]
        tapes = tapes_of(bars)
        pool = build_pool(contexts, tapes)
        print(f"== {product}: discovery sessions {len(contexts)}, tick {tick}, T3 {t3}")
        for arm, detect in DETECTORS.items():
            fired = 0
            free = []  # (entry_at, T, bucket) for firings with an entry bar and a geometry
            scored = []
            for ctx in contexts:
                for firing in detect(ctx):
                    fired += 1
                    found = entry_bar(ctx.session, firing.trigger_end)
                    if found is not None:
                        minute, bar = found
                        sized = geometry(firing.side, bar.open, firing.stop_level, firing.target, ctx.t3)
                        if not isinstance(sized, str):
                            d, reach = sized
                            free.append((bar.at, reach / d, fs.bucket(minute), d))
                    result = score_firing(firing, ctx, tapes, hours, product)
                    if not isinstance(result, str):
                        scored.append(result)
            taken = take_non_overlapping(scored)
            kept, _ = with_controls(taken, pool, tapes, hours, tick)
            worst = set(worst_case([f[0] for f in free]))
            free_worst = [f for f in free if f[0] in worst]
            n = len(kept)
            line = (f"{arm} {product}: fired {fired}, outcome-free {len(free)}, worst-case {len(worst)}, "
                    f"scored {len(scored)}, P10 {len(taken)}, kept {n}")
            if n < 2:
                print(line)
                continue
            net = [t.net for t in kept]
            g = len({t.day for t in kept})
            se = clustered_se(net, [t.day for t in kept]) * sqrt(g / (g - 1))
            eff = se * sqrt(n)
            iid = pstdev(net)
            mean_t_kept = fmean(t.reach / t.d for t in kept)
            mean_t_free = fmean(f[1] for f in free_worst) if free_worst else float("nan")
            stops = [t for t in kept if t.kind in ("STOP", "AMBIGUOUS")]
            gaps = []
            for t in stops:
                tape = tapes[next(c.session.contract for c in contexts if c.session.day == t.day)]
                sign = 1.0 if t.side == "LONG" else -1.0
                entry = tape.bars[bisect_left(tape.stamps, t.entry_at)].open
                bar = tape.bars[bisect_left(tape.stamps, t.exit_at)]
                gaps.append(max(0.0, sign * ((entry - sign * t.d) - bar.open)) / t.d)
            slip = [SLIP_TICKS[product] * tick / t.d for t in stops]
            buckets = Counter(f[2] for f in free_worst)
            per_session = len(worst) / len(contexts)
            print(line)
            print(f"   G {g}, e_net {fmean(net):+.6f}, iid sd {iid:.3f}, CR1 eff sd {eff:.3f}, "
                  f"design effect {(eff / iid) ** 2:.2f}; mean T kept {mean_t_kept:.3f} "
                  f"(sqrt {sqrt(mean_t_kept):.3f}), mean T worst-case free {mean_t_free:.3f} "
                  f"(sqrt {sqrt(mean_t_free):.3f}); eff / sqrt(mean T kept) {eff / sqrt(mean_t_kept):.3f}, "
                  f"eff / sqrt(mean T free) {eff / sqrt(mean_t_free):.3f}")
            print(f"   worst-case per session {per_session:.2f}; buckets {dict(buckets)}; "
                  f"stop exits {len(stops)} of {n}; slip R per stop {fmean(slip) if slip else 0:.4f}; "
                  f"gap R per stop mean {fmean(gaps) if gaps else 0:.4f}, gapped {sum(x > 0 for x in gaps)}, "
                  f"max {max(gaps) if gaps else 0:.3f}; charge per trade "
                  f"{(sum(slip) + sum(gaps)) / n:.4f} R")
    print(f"elapsed {time.time() - t_start:.1f} s")


if __name__ == "__main__":
    main()

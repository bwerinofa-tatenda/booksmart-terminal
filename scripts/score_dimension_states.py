"""Score every specialist state against the forward tape. Reads only.

Each non-degraded finding in ``booksmart_data.staging_specialist_findings`` is
scored like a promoted episode: realised range, favourable and adverse
excursion over the horizon, in T3 units, against the local control of every
tape minute in the neighbourhood. A NEUTRAL finding has no side, so its rows
carry range only. Plan: ``tasks/edge-screen-2026-09-22.md``. Run from the host:

    python scripts/score_dimension_states.py
    python scripts/score_dimension_states.py --since 2026-09-01 --horizons 15,60
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from statistics import fmean

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))
sys.path.insert(0, str(ROOT_DIR))

from booksmart.research.episode_outcomes import Bar  # noqa: E402
from scripts.replay_ledger import load_bars, parse_stamp, product_of, query  # noqa: E402
from scripts.score_episode_followthrough import (  # noqa: E402
    HEADERS,
    Scored,
    control_samples,
    score_one,
    summarise,
    verdict,
    z_score,
)
from scripts.score_episode_outcomes import table  # noqa: E402

FINDINGS_SQL = """
COPY (
    SELECT instrument, specialist_key, state, bias, degraded, generated_at
    FROM booksmart_data.staging_specialist_findings
    WHERE generated_at >= '{since}'
    ORDER BY generated_at
) TO STDOUT WITH CSV HEADER
"""

# Range does not depend on side, so a NEUTRAL finding is scored with this side
# and its side columns are blanked in the report.
RANGE_CARRIER = "LONG"


@dataclass(frozen=True)
class StateObservation:
    """One finding shaped for ``score_one``; ``instrument`` is the bar key."""

    instrument: str
    side: str
    resolved_at: datetime
    specialist_key: str
    state: str
    product: str
    directional: bool


def bar_key(instrument: str) -> str:
    """``GCZ6:COMEX`` to ``GCZ6``, the key ``public.minute_bars`` uses."""
    return instrument.split(":", 1)[0].strip().upper()


def bias_label(observation: StateObservation) -> str:
    return "directional" if observation.directional else "NEUTRAL"


def observations_from(
    rows: Iterable[dict[str, str]],
) -> tuple[list[StateObservation], Counter[str]]:
    kept: list[StateObservation] = []
    dropped: Counter[str] = Counter()
    for row in rows:
        if row["degraded"] == "t":
            dropped["degraded"] += 1
            continue
        if not row["instrument"]:
            dropped["no instrument"] += 1
            continue
        if not row["state"]:
            dropped["no state"] += 1
            continue
        bias = row["bias"]
        if bias in ("LONG", "SHORT"):
            side, directional = bias, True
        elif bias == "NEUTRAL":
            side, directional = RANGE_CARRIER, False
        else:
            dropped["unknown bias"] += 1
            continue
        kept.append(
            StateObservation(
                instrument=bar_key(row["instrument"]),
                side=side,
                resolved_at=parse_stamp(row["generated_at"]),
                specialist_key=row["specialist_key"],
                state=row["state"],
                product=product_of(row["instrument"]),
                directional=directional,
            )
        )
    return kept, dropped


def score_observations(
    observations: list[StateObservation],
    bars: dict[str, list[Bar]],
    horizon: timedelta,
    neighbourhood: timedelta,
) -> tuple[list[Scored], Counter[str]]:
    control = control_samples(bars, horizon)
    stamps = {inst: [b.at for b in series] for inst, series in bars.items()}
    scored: list[Scored] = []
    dropped: Counter[str] = Counter()
    for observation in observations:
        if observation.instrument not in bars:
            dropped["no bar series"] += 1
            continue
        one = score_one(observation, bars, stamps, control, horizon, neighbourhood)
        if one is None:
            dropped["no complete forward window or no local control"] += 1
            continue
        scored.append(one)
    return scored, dropped


def state_rows(
    scored: list[Scored],
    key: Callable[[StateObservation], tuple[str, ...]],
    min_rows: int,
) -> list[list[str]]:
    """One row per group: the key, the bias label, then one cell per ``HEADERS``."""
    groups: dict[tuple[str, ...], list[Scored]] = defaultdict(list)
    for s in scored:
        groups[(*key(s.episode), bias_label(s.episode))].append(s)
    rows: list[list[str]] = []
    for group, members in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        if len(members) < min_rows:
            continue
        cells = summarise(members)
        if not members[0].episode.directional:
            d_range = [s.own.range_ - s.local.range_ for s in members]
            cells[HEADERS.index("d_mfe")] = ""
            cells[HEADERS.index("d_mae")] = ""
            cells[HEADERS.index("bin")] = verdict(fmean(d_range), z_score(d_range), 0.0, 0.0)
        rows.append([*group, *cells])
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since", default="2026-09-01")
    parser.add_argument("--horizons", default="15,60")
    parser.add_argument("--control-window-minutes", type=int, default=60)
    parser.add_argument("--min-rows", type=int, default=30)
    args = parser.parse_args()
    neighbourhood = timedelta(minutes=args.control_window_minutes)

    rows = query(FINDINGS_SQL.format(since=args.since))
    observations, dropped = observations_from(rows)
    bars = load_bars((parse_stamp(args.since) - neighbourhood).isoformat())
    print(f"findings since {args.since}: {len(rows)} read, {len(observations)} kept")
    for reason, count in sorted(dropped.items()):
        print(f"dropped before scoring, {reason}: {count}")
    print("bar series: " + ", ".join(f"{k} {len(v)}" for k, v in sorted(bars.items())))
    print("units are T3 distances; a NEUTRAL row is range only, so d_mfe and d_mae are blank")

    for minutes in (int(m) for m in args.horizons.split(",")):
        horizon = timedelta(minutes=minutes)
        scored, not_scored = score_observations(observations, bars, horizon, neighbourhood)
        print(f"\n# horizon {minutes} min: {len(scored)} scored")
        for reason, count in sorted(not_scored.items()):
            print(f"not scored, {reason}: {count}")
        by_state = state_rows(scored, lambda o: (o.specialist_key, o.state), args.min_rows)
        print("\n## by specialist and state\n")
        print(table(by_state, ["specialist", "state", "bias", *HEADERS]))
        by_product = state_rows(
            scored, lambda o: (o.specialist_key, o.state, o.product), args.min_rows
        )
        print("\n## by specialist, state and product\n")
        print(table(by_product, ["specialist", "state", "product", "bias", *HEADERS]))


if __name__ == "__main__":
    main()

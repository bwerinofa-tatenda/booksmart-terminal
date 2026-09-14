#!/usr/bin/env python3
"""Replay the EP emission budget over the ledger's own evaluations. READ-ONLY.

Not a filter over the emitted rows: suppressing a duplicate frees budget and
admits a later arm that is in no table. This re-runs the delivery budget in
``signals/episode_emission.py`` over the armed evaluations recorded in
``public.ledger_gate_decisions``, under three admission rules. The null arm is
the budget alone, and its reproduction of the emitted rows gates the others.

Method, the invariance argument and the verdict:
``docs/signal-review/2026-09-06/o8-dedup-replay.md``.

    PYTHONPATH=src python scripts/replay_episode_dedup.py --since 2026-09-02 \
        --until 2026-09-05
"""

from __future__ import annotations

import argparse
import csv
import io
import subprocess
import sys
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from pathlib import Path
from typing import Callable, Sequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from booksmart.research.episode_outcomes import (  # noqa: E402
    Bar,
    RaceVerdict,
    forward_window,
    t3_distance,
)
from booksmart.research.signal_outcomes import score_emission  # noqa: E402
from booksmart.signals.episode_emission import EpisodeEmitter  # noqa: E402

PSQL = [
    "docker", "compose", "--env-file", ".env.prod", "-p", "booksmart",
    "exec", "-T", "timescaledb", "psql", "-U", "booksmart", "-d", "booksmart",
]

RACE_HORIZON_MIN = 60
"""The horizon the review scores an EP row's direction on (diagnosis:47)."""

BURST_WINDOW_MIN = 5
"""Pre-registered burst definition: emissions this close, on levels within T3."""

# Every armed evaluation, with the level joined on the emission payload's own key.
# PROMOTED only: `_fresh_confirmation` admits strictly positive contributions.
# A faded BREAK_ACCEPT confirms the opposite case (D565), so its side is not joined.
ARMS_SQL = """
COPY (
    SELECT g.at, g.instrument, g.side, g.conviction, g.threshold,
           g.fresh_type, g.fresh_age_s,
           (SELECT count(*) FROM public.pattern_episodes p
             WHERE p.instrument = g.instrument
               AND (p.side = g.side OR p.episode_type = 'BREAK_ACCEPT')
               AND p.episode_type = g.fresh_type
               AND p.verdict = 'PROMOTED'
               AND p.resolved_at
                   = g.at - (g.fresh_age_s || ' seconds')::interval) AS level_n,
           (SELECT min(p.level_price) FROM public.pattern_episodes p
             WHERE p.instrument = g.instrument
               AND (p.side = g.side OR p.episode_type = 'BREAK_ACCEPT')
               AND p.episode_type = g.fresh_type
               AND p.verdict = 'PROMOTED'
               AND p.resolved_at
                   = g.at - (g.fresh_age_s || ' seconds')::interval) AS level_price
    FROM public.ledger_gate_decisions g
    WHERE g.emit AND g.at >= '{since}' AND g.at < '{until}'
    ORDER BY g.at, g.instrument, g.side
) TO STDOUT WITH CSV HEADER
"""

EMITTED_SQL = """
COPY (
    SELECT id, signal_code, instrument, signal_type, generated_at,
           payload->>'level_price' AS level_price,
           payload->>'confirming_at' AS confirming_at
    FROM booksmart_data.signals
    WHERE signal_code LIKE 'EP%'
      AND generated_at >= '{since}' AND generated_at < '{until}'
    ORDER BY id
) TO STDOUT WITH CSV HEADER
"""

BARS_SQL = """
COPY (
    SELECT instrument, timestamp, high, low, close
    FROM public.minute_bars
    WHERE timestamp BETWEEN '{lo}' AND '{hi}'
    ORDER BY instrument, timestamp
) TO STDOUT WITH CSV HEADER
"""


def query(sql: str) -> list[dict[str, str]]:
    """Run one query through the container and parse its CSV.

    Nothing from ``.env.prod`` reaches this output: ``exec`` resolves the file
    to build the environment and never renders it, unlike ``compose config``.
    """
    result = subprocess.run(
        [*PSQL, "-c", sql],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if result.returncode != 0:
        raise SystemExit(f"psql failed ({result.returncode}):\n{result.stderr}")
    return list(csv.DictReader(io.StringIO(result.stdout)))


def stamp(raw: str) -> datetime:
    return datetime.fromisoformat(raw.replace(" ", "T"))


def product_of(instrument: str) -> str:
    """``GCZ6:COMEX`` or ``GCZ6`` to ``GC``."""
    return instrument.split(":", 1)[0].strip().upper()[:2]


def bar_key(instrument: str) -> str:
    return instrument.split(":", 1)[0]


@dataclass(frozen=True)
class Arm:
    """One armed gate evaluation: a decision the ledger published."""

    at: datetime
    instrument: str
    side: str
    conviction: float
    level_price: float | None
    level_n: int
    fresh_type: str

    @property
    def product(self) -> str:
        return product_of(self.instrument)


@dataclass(frozen=True)
class Emission:
    """One arm the budget paid for, with its scored outcome."""

    arm: Arm
    seq: int
    prefix: str
    verdict: RaceVerdict | None = None
    mfe: float | None = None
    mae: float | None = None

    @property
    def r(self) -> float:
        """+1 named side first, -1 opposite first, 0 undecided or unscorable."""
        if self.verdict is None:
            return 0.0
        named = RaceVerdict.UP if self.arm.side == "LONG" else RaceVerdict.DOWN
        other = RaceVerdict.DOWN if self.arm.side == "LONG" else RaceVerdict.UP
        if self.verdict is named:
            return 1.0
        if self.verdict is other:
            return -1.0
        return 0.0

    @property
    def key(self) -> tuple[str, str, datetime]:
        return (self.arm.instrument, self.arm.side, self.arm.at)

    def label(self) -> str:
        return (
            f"{self.arm.product} {self.arm.side} {self.arm.at:%m-%d %H:%M:%S} "
            f"@ {self.arm.level_price if self.arm.level_price is not None else '?'}"
        )


def load_arms(since: str, until: str) -> list[Arm]:
    arms = []
    for row in query(ARMS_SQL.format(since=since, until=until)):
        raw_level = row["level_price"]
        arms.append(
            Arm(
                at=stamp(row["at"]),
                instrument=row["instrument"],
                side=row["side"],
                conviction=float(row["conviction"]),
                level_price=float(raw_level) if raw_level else None,
                level_n=int(row["level_n"]),
                fresh_type=row["fresh_type"] or "",
            )
        )
    return arms


def load_bars(lo: datetime, hi: datetime) -> tuple[dict[str, list[Bar]], dict[str, list[datetime]]]:
    bars: dict[str, list[Bar]] = defaultdict(list)
    for row in query(BARS_SQL.format(lo=lo.isoformat(), hi=hi.isoformat())):
        bars[row["instrument"]].append(
            Bar(
                at=stamp(row["timestamp"]),
                high=float(row["high"]),
                low=float(row["low"]),
                close=float(row["close"]),
            )
        )
    series = {k: sorted(v, key=lambda b: b.at) for k, v in bars.items()}
    return series, {k: [b.at for b in v] for k, v in series.items()}


Admit = Callable[[Arm, Sequence[Emission]], bool]


def admit_all(arm: Arm, issued: Sequence[Emission]) -> bool:
    """The null arm: the budget is the only gate, which is production today."""
    return True


def make_level_side_rule(window_min: int = 60) -> Admit:
    """Rule (i): one emission per hour per side, per level within T3.

    Keyed on emissions ISSUED, not on arms seen. Keying on arms would turn a
    suppression into a rolling blackout, which is a different rule.
    """

    def admit(arm: Arm, issued: Sequence[Emission]) -> bool:
        if arm.level_price is None:
            return True
        distance = t3_distance(arm.product)
        cutoff = arm.at - timedelta(minutes=window_min)
        for prior in issued:
            if prior.arm.instrument != arm.instrument:
                continue
            if prior.arm.side != arm.side:
                continue
            if prior.arm.at < cutoff:
                continue
            if prior.arm.level_price is None:
                continue
            if abs(prior.arm.level_price - arm.level_price) <= distance:
                return False
        return True

    return admit


def make_side_hold_rule(hold_min: float, arms: Sequence[Arm]) -> Admit:
    """Rule (ii): the side must have held for ``hold_min`` before emitting.

    Backward-looking, over ARMS rather than over emissions: the flip the rule
    exists to catch is the ledger changing its mind, and that is visible in the
    arm whether or not the budget paid for it. Reading it off emissions alone
    would make the rule depend on the budget it is meant to be independent of.
    """
    opposite = {"LONG": "SHORT", "SHORT": "LONG"}

    def admit(arm: Arm, issued: Sequence[Emission]) -> bool:
        cutoff = arm.at - timedelta(minutes=hold_min)
        for other in arms:
            if other.at >= arm.at:
                break
            if other.instrument != arm.instrument:
                continue
            if other.side != opposite[arm.side]:
                continue
            if other.at >= cutoff:
                return False
        return True

    return admit


def allocate(arms: Sequence[Arm], admit: Admit, max_per_session: int = 3) -> list[Emission]:
    """Spend the per-product-per-killzone budget over the admitted arms.

    The budget key is the emitter's own: ``EpisodeEmitter.session_prefix``
    plus the product root, which is what ``count_signals_for_session`` counts
    over (``signals/repository.py:209-248``). A refused arm consumes nothing,
    which is the whole freed-budget mechanism.
    """
    issued: list[Emission] = []
    spent: dict[tuple[str, str], int] = defaultdict(int)
    for arm in sorted(arms, key=lambda a: (a.at, a.instrument, a.side)):
        if not admit(arm, issued):
            continue
        prefix = EpisodeEmitter(arm.instrument).session_prefix(arm.at)
        key = (arm.product, prefix)
        if spent[key] >= max_per_session:
            continue
        spent[key] += 1
        issued.append(Emission(arm=arm, seq=spent[key], prefix=prefix))
    return issued


def score(
    emissions: Sequence[Emission],
    bars: dict[str, list[Bar]],
    marks: dict[str, list[datetime]],
    horizon_min: int = RACE_HORIZON_MIN,
) -> list[Emission]:
    """Race each emission's level both ways at the product's T3 distance."""
    out = []
    for em in emissions:
        key = bar_key(em.arm.instrument)
        series, stamps = bars.get(key, []), marks.get(key, [])
        if not series:
            out.append(replace(em, verdict=RaceVerdict.UNSCORABLE))
            continue
        distance = t3_distance(em.arm.product)
        reference, window, done = forward_window(
            series, stamps, em.arm.at, timedelta(minutes=horizon_min)
        )
        if reference is None:
            out.append(replace(em, verdict=RaceVerdict.UNSCORABLE))
            continue
        scored = score_emission(
            em.arm.side, reference, distance, window, window_complete=done
        )
        out.append(
            replace(
                em,
                verdict=scored.verdict,
                mfe=scored.mfe_points,
                mae=scored.mae_points,
            )
        )
    return out


def bursts(emissions: Sequence[Emission]) -> list[list[Emission]]:
    """Runs of emissions within BURST_WINDOW_MIN on levels within T3.

    The pre-registered definition, and it is NOT per side: 457 SHORT and 458
    LONG two minutes apart on the same NQ level are the burst class I names.
    """
    by_product: dict[str, list[Emission]] = defaultdict(list)
    for em in emissions:
        by_product[em.arm.product].append(em)
    out = []
    for product, group in by_product.items():
        distance = t3_distance(product)
        group = sorted(group, key=lambda e: e.arm.at)
        run: list[Emission] = []
        for em in group:
            if run and _joins(run[-1], em, distance):
                run.append(em)
                continue
            if len(run) > 1:
                out.append(run)
            run = [em]
        if len(run) > 1:
            out.append(run)
    return sorted(out, key=lambda r: r[0].arm.at)


def _joins(prior: Emission, em: Emission, distance: float) -> bool:
    if (em.arm.at - prior.arm.at) > timedelta(minutes=BURST_WINDOW_MIN):
        return False
    if prior.arm.level_price is None or em.arm.level_price is None:
        return False
    return abs(prior.arm.level_price - em.arm.level_price) <= distance


def load_actual(since: str, until: str) -> dict[tuple[str, str, datetime], dict[str, str]]:
    """The EP rows production wrote, keyed the way the payload joins them."""
    rows = {}
    for row in query(EMITTED_SQL.format(since=since, until=until)):
        rows[(bar_key(row["instrument"]), row["signal_type"],
              stamp(row["confirming_at"]))] = row
    return rows


def replay_key(em: Emission) -> tuple[str, str, datetime]:
    # fresh_age_s is 0 on every armed row in this window, so the gate stamp and
    # the confirming stamp coincide and this is the payload's own join key.
    return (bar_key(em.arm.instrument), em.arm.side, em.arm.at)


def check_null(
    emissions: Sequence[Emission], actual: dict[tuple[str, str, datetime], dict[str, str]]
) -> list[str]:
    """Compare the null arm against the rows production actually wrote.

    Returns the differences, empty when the null arm reproduces the record.
    """
    replayed = {replay_key(em): em for em in emissions}
    problems = []
    for key in sorted(actual.keys() - replayed.keys(), key=lambda k: k[2]):
        problems.append(f"emitted but not replayed: {actual[key]['signal_code']} "
                        f"id={actual[key]['id']} {key[0]} {key[1]} {key[2]}")
    for key in sorted(replayed.keys() - actual.keys(), key=lambda k: k[2]):
        problems.append(f"replayed but not emitted: {replayed[key].label()}")
    for key in sorted(actual.keys() & replayed.keys(), key=lambda k: k[2]):
        want = actual[key]["level_price"]
        got = replayed[key].arm.level_price
        if want and got is not None and abs(float(want) - got) > 1e-6:
            problems.append(f"level mismatch on {actual[key]['signal_code']}: "
                            f"emitted {want}, replayed {got}")
    return problems


def anchor_sensitivity(
    emissions: Sequence[Emission],
    actual: dict[tuple[str, str, datetime], dict[str, str]],
    bars: dict[str, list[Bar]],
    marks: dict[str, list[datetime]],
    horizon_min: int,
) -> tuple[list[tuple[str, Emission, Emission, float]], float, float]:
    """Re-score the null arm at ``generated_at`` instead of the gate stamp.

    A counterfactual emission has no send time, so the arms have to be scored
    at a stamp every arm owns, which is the gate's. That is a different
    measurement from the published per-emission table whenever the save lag is
    large, and this is how large.
    """
    rows = []
    gate_r = shifted_r = 0.0
    for em in sorted(emissions, key=lambda e: e.arm.at):
        row = actual.get(replay_key(em))
        if row is None:
            continue
        sent = stamp(row["generated_at"])
        moved = score([replace(em, arm=replace(em.arm, at=sent))],
                      bars, marks, horizon_min)[0]
        gate_r += em.r
        shifted_r += moved.r
        lag = (sent - em.arm.at).total_seconds() / 60.0
        rows.append((row["id"], em, moved, lag))
    return rows, gate_r, shifted_r


def score_hybrid(
    emissions: Sequence[Emission],
    actual: dict[tuple[str, str, datetime], dict[str, str]],
    bars: dict[str, list[Bar]],
    marks: dict[str, list[datetime]],
    horizon_min: int,
) -> list[Emission]:
    """Score a row at its own send time where it has one, else at the gate.

    Inconsistent across rows by construction, and that is the point: it is the
    closest available reading of what a trader acting on the sent message would
    have got, and it is the arm that could overturn a REJECT taken on the
    uniform anchor. A counterfactual row has no send time and keeps the gate.
    """
    moved = []
    for em in emissions:
        row = actual.get(replay_key(em))
        if row is None:
            moved.append(em)
            continue
        sent = stamp(row["generated_at"])
        moved.append(replace(em, arm=replace(em.arm, at=sent)))
    return score(moved, bars, marks, horizon_min)


def flip_intervals(arms: Sequence[Arm]) -> list[tuple[str, datetime, float]]:
    """Seconds between an arm and the nearest earlier opposite-side arm."""
    opposite = {"LONG": "SHORT", "SHORT": "LONG"}
    last: dict[tuple[str, str], datetime] = {}
    out = []
    for arm in sorted(arms, key=lambda a: a.at):
        prior = last.get((arm.instrument, opposite[arm.side]))
        if prior is not None:
            out.append((arm.instrument, arm.at, (arm.at - prior).total_seconds()))
        last[(arm.instrument, arm.side)] = arm.at
    return out


def total_r(emissions: Sequence[Emission]) -> float:
    return sum(em.r for em in emissions)


def _table(emissions: Sequence[Emission]) -> str:
    lines = ["| # | product side | at (UTC) | level | conviction | verdict | R |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    for i, em in enumerate(sorted(emissions, key=lambda e: e.arm.at), 1):
        level = "?" if em.arm.level_price is None else f"{em.arm.level_price:g}"
        verdict = em.verdict.value if em.verdict else "?"
        lines.append(
            f"| {i} | {em.arm.product} {em.arm.side} | "
            f"{em.arm.at:%m-%d %H:%M:%S} | {level} | {em.arm.conviction:.4f} | "
            f"{verdict} | {em.r:+.0f} |"
        )
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--since", default="2026-09-02")
    parser.add_argument("--until", default="2026-09-05")
    parser.add_argument("--hold-min", type=float, default=5.0,
                        help="rule (ii) hold duration, minutes")
    parser.add_argument("--dedup-window-min", type=int, default=60,
                        help="rule (i) window, minutes")
    parser.add_argument("--horizon-min", type=int, default=RACE_HORIZON_MIN)
    parser.add_argument("--budget", type=int, default=3)
    args = parser.parse_args(argv)

    arms = load_arms(args.since, args.until)
    print(f"armed evaluations: {len(arms)}")
    unresolved = [a for a in arms if a.level_price is None]
    ambiguous = [a for a in arms if a.level_n > 1]
    print(f"  level not joinable: {len(unresolved)}  |  "
          f"more than one candidate level: {len(ambiguous)}")

    lo = min(a.at for a in arms) - timedelta(hours=1)
    hi = max(a.at for a in arms) + timedelta(minutes=args.horizon_min + 120)
    bars, marks = load_bars(lo, hi)
    print(f"bar series loaded: {sorted(bars)}")

    print("\n=== observed opposite-side flip intervals over armed evaluations ===")
    flips = flip_intervals(arms)
    quick = sorted(s for _, _, s in flips if s <= 3600)
    print(f"n={len(flips)}, within one hour n={len(quick)}")
    if quick:
        print("  seconds: " + ", ".join(f"{s:.0f}" for s in quick[:40]))

    scored = {}
    for name, admit in (
        ("null", admit_all),
        ("rule-i", make_level_side_rule(args.dedup_window_min)),
        ("rule-ii", make_side_hold_rule(args.hold_min, arms)),
    ):
        emissions = score(
            allocate(arms, admit, args.budget), bars, marks, args.horizon_min
        )
        scored[name] = emissions
        print(f"\n=== {name}: {len(emissions)} emissions, total R "
              f"{total_r(emissions):+.0f} ===")

    actual = load_actual(args.since, args.until)
    print(f"\n=== null-arm control ({len(actual)} rows in the record) ===")
    problems = check_null(scored["null"], actual)
    if problems:
        print("NULL ARM DOES NOT REPRODUCE THE RECORD:")
        for line in problems:
            print("  " + line)
    else:
        print(f"null arm reproduces all {len(scored['null'])} emitted rows exactly")

    print("\n=== anchor sensitivity: gate stamp against generated_at ===")
    rows, gate_r, sent_r = anchor_sensitivity(
        scored["null"], actual, bars, marks, args.horizon_min
    )
    print(f"null R at the gate stamp {gate_r:+.0f}, at generated_at {sent_r:+.0f}")
    print("| id | product side | gate | sent | lag min | gate verdict | sent verdict |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for sid, em, moved, lag in rows:
        flag = "" if em.verdict is moved.verdict else "  <-- differs"
        print(f"| {sid} | {em.arm.product} {em.arm.side} | {em.arm.at:%m-%d %H:%M:%S} "
              f"| {moved.arm.at:%m-%d %H:%M:%S} | {lag:.1f} | "
              f"{em.verdict.value if em.verdict else '?'} | "
              f"{moved.verdict.value if moved.verdict else '?'} |{flag}")

    for name, emissions in scored.items():
        print(f"\n### {name}\n")
        print(_table(emissions))
        runs = bursts(emissions)
        print(f"\nbursts remaining: {len(runs)}")
        for run in runs:
            print("  " + " ; ".join(e.label() for e in run))

    print("\n=== per-burst breakdown, keyed on the null arm's bursts ===")
    for run in bursts(scored["null"]):
        keys = {e.key for e in run}
        print(f"burst of {len(run)}: {run[0].label()} ... R {total_r(run):+.0f}")
        for name in ("rule-i", "rule-ii"):
            kept = [e for e in scored[name] if e.key in keys]
            print(f"    {name}: {len(kept)} kept, R {total_r(kept):+.0f}")

    null_keys = {e.key for e in scored["null"]}
    for name in ("rule-i", "rule-ii"):
        keys = {e.key for e in scored[name]}
        added = [e for e in scored[name] if e.key not in null_keys]
        removed = [e for e in scored["null"] if e.key not in keys]
        print(f"\n=== {name} against null ===")
        print(f"newly admitted: {len(added)}  (R {total_r(added):+.0f})")
        for em in sorted(added, key=lambda e: e.arm.at):
            print(f"  + {em.label()}  {em.verdict.value if em.verdict else '?'} "
                  f"R={em.r:+.0f}")
        print(f"suppressed: {len(removed)}  (R {total_r(removed):+.0f})")
        for em in sorted(removed, key=lambda e: e.arm.at):
            print(f"  - {em.label()}  {em.verdict.value if em.verdict else '?'} "
                  f"R={em.r:+.0f}")
        delta = total_r(scored[name]) - total_r(scored["null"])
        # Every row scores +1, -1 or 0, so no single row can carry more than
        # 1 R. The one-row guard is stated as what the delta does when its
        # most favourable single contributor is dropped.
        contributors = [em.r for em in added] + [-em.r for em in removed]
        best = max(contributors, default=0.0)
        print(f"delta R {delta:+.0f}; drop the largest single contributor "
              f"({best:+.0f}) and the delta is {delta - best:+.0f}")

    print("\n=== rule-ii hold grid, SENSITIVITY ONLY, not the verdict arm ===")
    for hold in (2.0, 5.0, 10.0, 15.0, 30.0):
        emissions = score(
            allocate(arms, make_side_hold_rule(hold, arms), args.budget),
            bars, marks, args.horizon_min,
        )
        runs = bursts(emissions)
        print(f"  hold {hold:>4.0f} min: {len(emissions):>2} emissions, "
              f"R {total_r(emissions):+.0f}, bursts {len(runs)}")

    print("\n=== hybrid anchor: sent time where known, gate stamp otherwise ===")
    for name, emissions in scored.items():
        hybrid = score_hybrid(emissions, actual, bars, marks, args.horizon_min)
        print(f"  {name:>7}: {len(hybrid):>2} emissions, R {total_r(hybrid):+.0f} "
              f"(uniform gate anchor {total_r(emissions):+.0f})")

    print("\n=== summary, both anchors ===")
    print("| arm | emissions | total R gate | mean R gate | decided | named side "
          "first | total R hybrid | bursts |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for name, emissions in scored.items():
        hybrid = score_hybrid(emissions, actual, bars, marks, args.horizon_min)
        mean = total_r(emissions) / len(emissions) if emissions else 0.0
        # AMBIGUOUS and UNSCORABLE never enter a denominator, and NEITHER is a
        # decided race that neither side won, so it is not one either.
        decided = [e for e in emissions if e.r != 0.0]
        won = [e for e in decided if e.r > 0]
        rate = len(won) / len(decided) * 100 if decided else 0.0
        print(f"| {name} | {len(emissions)} | {total_r(emissions):+.0f} | "
              f"{mean:+.3f} | {len(decided)} | {len(won)} ({rate:.1f}%) | "
              f"{total_r(hybrid):+.0f} | {len(bursts(emissions))} |")

    print("\n=== what a FILTER over the 31 emitted rows would have reported ===")
    for name, admit in (
        ("rule-i", make_level_side_rule(args.dedup_window_min)),
        ("rule-ii", make_side_hold_rule(args.hold_min, arms)),
    ):
        kept: list[Emission] = []
        for em in sorted(scored["null"], key=lambda e: e.arm.at):
            if admit(em.arm, kept):
                kept.append(em)
        print(f"  {name:>7}: {len(kept):>2} emissions, R {total_r(kept):+.0f}, "
              f"bursts {len(bursts(kept))}  |  replay says "
              f"{len(scored[name])} emissions, R {total_r(scored[name]):+.0f}")

    print("\n=== OUTSIDE the pre-registration, reported as an observation only ===")
    level = make_level_side_rule(args.dedup_window_min)
    hold = make_side_hold_rule(args.hold_min, arms)
    union = score(
        allocate(arms, lambda a, i: level(a, i) and hold(a, i), args.budget),
        bars, marks, args.horizon_min,
    )
    hybrid = score_hybrid(union, actual, bars, marks, args.horizon_min)
    print(f"  (i) and (ii) together: {len(union)} emissions, "
          f"R {total_r(union):+.0f} gate / {total_r(hybrid):+.0f} hybrid, "
          f"bursts {len(bursts(union))}")
    print("  This rule is not in the pre-registration and is NOT adopted here.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

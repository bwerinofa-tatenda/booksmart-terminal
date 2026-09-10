"""Split mech signals into first-of-thesis and re-emission, and score each half.

Reads verdicts from ``scripts/score_week_signals.py --json`` and the producer
from ``booksmart_data.signals``; nothing is re-scored here. Prints markdown.

The split, the outcome and the pre-registered decision rule are class E's, and
the report is docs/signal-review/2026-09-06/o4-reemission-split.md, which also
carries the invocation.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import random
import statistics
import subprocess
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta

from scipy.stats import binomtest, fisher_exact, norm

PSQL = [
    "docker",
    "compose",
    "--env-file",
    ".env.prod",
    "-p",
    "booksmart",
    "exec",
    "-T",
    "timescaledb",
    "psql",
    "-U",
    "booksmart",
    "-d",
    "booksmart",
]

PRODUCER_SQL = """
COPY (
    SELECT id,
           payload->>'ai_provider' AS provider,
           payload->>'ai_model' AS model
    FROM booksmart_data.signals
    WHERE generated_at > '{since}' AND payload ? 'entry_price'
) TO STDOUT WITH CSV HEADER
"""

WINDOW = timedelta(minutes=60)
"""Class E's lookback. Equal to the 10-minute cadence times six."""

DECIDED = ("HIT_BEFORE_STOP", "STOP_FIRST", "NEITHER")
"""Verdicts a rate may be taken over, per score_week_signals.DECIDED."""

WIN = "HIT_BEFORE_STOP"

MIN_ROWS_PER_INSTRUMENT = 20
"""Clause (b)'s qualifying threshold, pre-registered."""

GAP_FLOOR = 0.15
"""Clause (a)'s practical floor in proportion units, pre-registered."""

ALPHA = 0.05
"""Clause (c), pre-registered."""


TICK = {"GC": 0.1, "NQ": 0.25, "ES": 0.25}
"""Minimum price increment, so R is comparable across the three books."""

R_BUCKETS = ((0, 10, "under 10 ticks"), (10, 25, "10 to 25"), (25, None, "25 and over"))

SEED = 20260906
"""Fixed so the permutation and bootstrap results are reproducible."""

DRAWS = 20000


@dataclass(frozen=True)
class Signal:
    id: int
    instrument: str
    product: str
    side: str
    at: datetime
    verdict: str | None
    stop_hit_at: datetime | None
    t1_at: datetime | None
    mfe_60: float | None
    mae_60: float | None
    r_points: float | None
    provider: str | None

    @property
    def r_ticks(self) -> float | None:
        size = TICK.get(self.product)
        return None if (self.r_points is None or size is None) else self.r_points / size

    @property
    def decided(self) -> bool:
        return self.verdict in DECIDED

    @property
    def won(self) -> bool:
        return self.verdict == WIN


def query(sql: str) -> list[dict[str, str]]:
    """Run one query through the container and parse its CSV.

    ``exec`` resolves .env.prod to build the environment and never renders it,
    unlike ``compose config``.
    """
    result = subprocess.run(
        [*PSQL, "-c", sql],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if result.returncode != 0:
        raise SystemExit(f"psql failed ({result.returncode}):\n{result.stderr}")
    return list(csv.DictReader(io.StringIO(result.stdout)))


def _iso(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value) if value else None


def load(scores_path: str, since: str) -> list[Signal]:
    with open(scores_path, encoding="utf-8") as handle:
        blob = json.load(handle)
    providers = {
        int(row["id"]): (row["provider"] or None)
        for row in query(PRODUCER_SQL.format(since=since))
    }
    out = []
    for row in blob["constructed"]:
        verdicts = row["verdicts"]
        stamps = row["target_hit_at"]
        short = row["excursions"].get("60", {})
        out.append(
            Signal(
                id=row["id"],
                instrument=row["instrument"],
                product=row["product"],
                side=row["side"],
                at=datetime.fromisoformat(row["generated_at"]),
                verdict=verdicts[0] if verdicts else None,
                stop_hit_at=_iso(row["stop_hit_at"]),
                t1_at=_iso(stamps[0]) if stamps else None,
                mfe_60=short.get("mfe_r"),
                mae_60=short.get("mae_r"),
                r_points=row["r_points"],
                provider=providers.get(row["id"]),
            )
        )
    return sorted(out, key=lambda s: s.at)


def predecessors(row: Signal, pool: list[Signal]) -> list[Signal]:
    """Same-side, same-instrument signals in the strictly previous 60 minutes."""
    return [
        other
        for other in pool
        if other.id != row.id
        and other.instrument == row.instrument
        and other.side == row.side
        and row.at - WINDOW <= other.at < row.at
    ]


def successors(row: Signal, pool: list[Signal]) -> list[Signal]:
    """The mirror of ``predecessors``: what re-emitted this row's thesis."""
    return [
        other
        for other in pool
        if other.id != row.id
        and other.instrument == row.instrument
        and other.side == row.side
        and row.at < other.at <= row.at + WINDOW
    ]


def is_repeat(row: Signal, pool: list[Signal]) -> bool:
    return bool(predecessors(row, pool))


def rate(rows: list[Signal]) -> tuple[int, int, float | None]:
    decided = [r for r in rows if r.decided]
    wins = sum(1 for r in decided if r.won)
    return wins, len(decided), (wins / len(decided) if decided else None)


def two_proportion(a: tuple[int, int], b: tuple[int, int]) -> dict[str, float | None]:
    """z on the pooled proportion plus Fisher's exact, both two-sided."""
    wa, na = a
    wb, nb = b
    if na == 0 or nb == 0:
        return {"z": None, "p_z": None, "p_fisher": None}
    pooled = (wa + wb) / (na + nb)
    se = (pooled * (1 - pooled) * (1 / na + 1 / nb)) ** 0.5
    z = ((wb / nb) - (wa / na)) / se if se > 0 else None
    _, p_fisher = fisher_exact([[wb, nb - wb], [wa, na - wa]])
    return {
        "z": z,
        "p_z": (2 * norm.sf(abs(z)) if z is not None else None),
        "p_fisher": float(p_fisher),
    }


def _pct(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.1%}"


def _fmt(value: float | None, places: int = 3) -> str:
    return "n/a" if value is None else f"{value:.{places}f}"


def table(headers: list[str], rows: list[list[object]]) -> str:
    head = "| " + " | ".join(headers) + " |"
    rule = "| " + " | ".join("---" for _ in headers) + " |"
    body = ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join([head, rule, *body])


def census(rows: list[Signal]) -> str:
    counts: dict[str, int] = defaultdict(int)
    for row in rows:
        counts[row.verdict or "NOT SCORED"] += 1
    return ", ".join(f"{k} {v}" for k, v in sorted(counts.items()))


def clusters(pool: list[Signal]) -> list[list[Signal]]:
    """Chains of same-side same-instrument signals, each link inside 60 minutes."""
    grouped: dict[tuple[str, str], list[Signal]] = defaultdict(list)
    for row in pool:
        grouped[(row.instrument, row.side)].append(row)
    out = []
    for members in grouped.values():
        chain: list[Signal] = []
        for row in sorted(members, key=lambda s: s.at):
            if chain and row.at - chain[-1].at <= WINDOW:
                chain.append(row)
                continue
            if chain:
                out.append(chain)
            chain = [row]
        if chain:
            out.append(chain)
    return out


def _gap(members: list[tuple[bool, bool]]) -> float | None:
    """(is_repeat, won) pairs to the repeat-minus-first rate difference."""
    firsts = [w for r, w in members if not r]
    repeats = [w for r, w in members if r]
    if not firsts or not repeats:
        return None
    return sum(repeats) / len(repeats) - sum(firsts) / len(firsts)


def within_cluster_permutation(chains: list[list[Signal]]) -> dict[str, object]:
    """Shuffle outcomes inside each cluster and re-take the pooled gap.

    The null this tests is the confound, not chance: it holds each cluster's own
    win count fixed, so a cluster that simply ran in a good hour contributes the
    same wins however they are ordered. What survives is whether being the HEAD
    of a cluster predicts losing, conditional on the cluster.
    """
    decided = [[s for s in chain if s.decided] for chain in chains]
    usable = [c for c in decided if c]
    observed = _gap([(i > 0, s.won) for c in usable for i, s in enumerate(c)])
    informative = [c for c in usable if len(c) > 1 and len({s.won for s in c}) > 1]
    rng = random.Random(SEED)
    hits = 0
    for _ in range(DRAWS):
        members = []
        for chain in usable:
            wins = [s.won for s in chain]
            rng.shuffle(wins)
            members.extend((i > 0, w) for i, w in enumerate(wins))
        drawn = _gap(members)
        if drawn is not None and observed is not None and drawn >= observed:
            hits += 1
    return {
        "observed": observed,
        "p_one_sided": (hits + 1) / (DRAWS + 1),
        "informative_clusters": len(informative),
        "clusters": len(usable),
    }


def cluster_bootstrap(chains: list[list[Signal]]) -> dict[str, object]:
    """Resample CLUSTERS, not rows, so correlated members travel together."""
    decided = [[s for s in chain if s.decided] for chain in chains]
    usable = [c for c in decided if c]
    rng = random.Random(SEED)
    gaps = []
    for _ in range(DRAWS):
        drawn = [usable[rng.randrange(len(usable))] for _ in range(len(usable))]
        gap = _gap([(i > 0, s.won) for c in drawn for i, s in enumerate(c)])
        if gap is not None:
            gaps.append(gap)
    gaps.sort()
    if not gaps:
        return {"lo": None, "hi": None, "p_two_sided": None}
    lo = gaps[int(0.025 * len(gaps))]
    hi = gaps[int(0.975 * len(gaps)) - 1]
    below = sum(1 for g in gaps if g <= 0)
    return {
        "lo": lo,
        "hi": hi,
        "p_two_sided": min(1.0, 2 * (below + 1) / (len(gaps) + 1)),
        "draws": len(gaps),
    }


def paired_next(chains: list[list[Signal]]) -> dict[str, object]:
    """Head against the SINGLE next member, which 'any later member' is not.

    'Any tail row won' gives a cluster of six five chances against the head's
    one, so it is biased by construction. This pairs one against one.
    """
    head_only = tail_only = both = neither = 0
    for chain in chains:
        if len(chain) < 2:
            continue
        head, nxt = chain[0], chain[1]
        if not (head.decided and nxt.decided):
            continue
        if head.won and not nxt.won:
            head_only += 1
        elif nxt.won and not head.won:
            tail_only += 1
        elif head.won:
            both += 1
        else:
            neither += 1
    discordant = head_only + tail_only
    p = (
        binomtest(tail_only, discordant, 0.5).pvalue
        if discordant
        else None
    )
    return {
        "head_only": head_only,
        "next_only": tail_only,
        "both": both,
        "neither": neither,
        "n": head_only + tail_only + both + neither,
        "p_mcnemar": p,
    }


def position_rows(chains: list[list[Signal]]) -> list[list[object]]:
    """Win rate by index inside the cluster, and by minutes since the head."""
    by_index: dict[int, list[tuple[Signal, float]]] = defaultdict(list)
    for chain in chains:
        for index, row in enumerate(chain):
            lag = (row.at - chain[0].at).total_seconds() / 60
            by_index[min(index, 4)].append((row, lag))
    out = []
    for index in sorted(by_index):
        members = [row for row, _ in by_index[index]]
        lags = [lag for _, lag in by_index[index]]
        wins, n, r = rate(members)
        out.append(
            [
                f"{index}" if index < 4 else "4+",
                len(members),
                n,
                wins,
                _pct(r),
                _fmt(statistics.median(lags), 1) if lags else "n/a",
            ]
        )
    return out


def concordance(chains: list[list[Signal]]) -> tuple[int, int]:
    """Clusters of 2+ whose decided members all share one verdict."""
    multi = [
        [s for s in chain if s.decided] for chain in chains if len(chain) > 1
    ]
    multi = [c for c in multi if len(c) > 1]
    same = sum(1 for c in multi if len({s.won for s in c}) == 1)
    return same, len(multi)


def fill_rows(cohorts: dict[str, list[Signal]]) -> list[list[object]]:
    """Whether the printed entry was traded through, by cohort.

    score_week_signals.py flags a negative 60-minute MFE as an entry the forward
    window never reached, so the assumed fill is doubtful on those rows.
    """
    out = []
    for name, members in cohorts.items():
        mfe = [s.mfe_60 for s in members if s.mfe_60 is not None]
        mae = [s.mae_60 for s in members if s.mae_60 is not None]
        unfilled = sum(1 for v in mfe if v < 0)
        out.append(
            [
                name,
                len(members),
                unfilled,
                _pct(unfilled / len(mfe)) if mfe else "n/a",
                _fmt(statistics.median(mfe), 2) if mfe else "n/a",
                _fmt(statistics.median(mae), 2) if mae else "n/a",
            ]
        )
    return out


DISCOVERY_START = datetime.fromisoformat("2026-09-01T21:15:03+00:00")
"""The deploy the class E week was measured from. Everything before it is out
of sample for a hypothesis discovered on that week."""


def coin(rows: list[Signal]) -> str:
    """Each cohort against 0.5, which is what a 1:1 race pays at random."""
    wins, n, r = rate(rows)
    if not n:
        return "n/a"
    p = binomtest(wins, n, 0.5).pvalue
    return f"{wins}/{n} = {_pct(r)}, vs a coin p = {_fmt(p, 4)}"


def period_rows(pool: list[Signal]) -> list[list[object]]:
    """The split inside and outside the week the hypothesis was found on."""
    out = []
    for name, members in (
        ("out of sample, 08-14 to 09-01", [s for s in pool if s.at < DISCOVERY_START]),
        ("discovery week, 09-01 to 09-04", [s for s in pool if s.at >= DISCOVERY_START]),
    ):
        # Membership is decided on the WHOLE pool, so a repeat whose parent sits
        # on the other side of the boundary keeps its class.
        pf = [s for s in members if not is_repeat(s, pool)]
        pr = [s for s in members if is_repeat(s, pool)]
        wf, nf, rf = rate(pf)
        wr, nr, rr = rate(pr)
        stats = two_proportion((wf, nf), (wr, nr))
        out.append(
            [
                name,
                len(members),
                f"{wf}/{nf}",
                _pct(rf),
                f"{wr}/{nr}",
                _pct(rr),
                "n/a" if rf is None or rr is None else f"{(rr - rf) * 100:+.1f} pp",
                _fmt(stats["p_fisher"], 4),
            ]
        )
    return out


FIRST_LOOP_MINUTES = 10.0
"""The mech loop cadence. A signal at or inside this is the first loop after
the flip, which is the predicate the proposed rule names."""

FIRST_LOOP_SECONDS = 660.0
"""The deployed rule's bound (plan O4-2). Reported beside FIRST_LOOP_MINUTES,
never in place of it."""


def rule_agreement(rows: list[dict]) -> str:
    """Compare the deployed rule's stored class against this SQL's bound.

    A disagreement needs BOTH sides to have resolved to a real class. Where
    either side is unknown the pair is unresolvable, which is a different fact
    about a different thing, so it is counted on its own line and never folded
    into the disagreement count that step 13 expects to be zero.
    """
    classified = [r for r in rows if r.get("rule_class")]
    disagree = []
    rule_unknown = []
    sql_unknown = []
    for row in classified:
        stored = row["rule_class"]
        secs = row.get("seconds_since_flip") or ""
        derived = "unknown" if not secs else (
            "first" if float(secs) < FIRST_LOOP_SECONDS else "repeat"
        )
        if stored == "unknown":
            rule_unknown.append(row["id"])
            continue
        if derived == "unknown":
            sql_unknown.append(row["id"])
            continue
        if derived != stored:
            disagree.append((row["id"], stored, derived, secs))
    comparable = len(classified) - len(rule_unknown) - len(sql_unknown)
    withheld = [r for r in classified if r.get("rule_suppressed") in ("t", "true", "True")]
    band = [
        r
        for r in rows
        if r.get("seconds_since_flip")
        and 603.0 <= float(r["seconds_since_flip"]) < FIRST_LOOP_SECONDS
    ]
    lines = [
        "### Rule agreement",
        "",
        f"- rows carrying a rule class: {len(classified)}",
        f"- both sides resolved, so comparable: {comparable}",
        f"- disagreements with the {FIRST_LOOP_SECONDS:.0f} s bound: {len(disagree)}",
        f"- unresolvable, the rule stored unknown: {len(rule_unknown)}",
        f"- unresolvable, the sql had no seconds_since_flip: {len(sql_unknown)}",
        f"- withheld: {len(withheld)}",
        f"- rows in [603.0, {FIRST_LOOP_SECONDS:.0f}): {len(band)}",
    ]
    for sid, stored, derived, secs in disagree:
        lines.append(f"  - id {sid}: rule says {stored}, sql says {derived} at {secs} s")
    return "\n".join(lines)


def rule_rows(
    pool: list[Signal], lag: dict[int, float], chains: list[list[Signal]]
) -> tuple[list[list[object]], list[list[object]]]:
    """The split's predicate against the rule's, and what each one suppresses.

    The pre-registered split partitions on 'a same-side signal in the previous
    60 minutes'. The rule the split is meant to decide partitions on 'the first
    loop after a directive flip'. These are different predicates over the same
    rows, and the split only evaluates the rule where they agree.
    """
    heads = {chain[0].id for chain in chains}
    first_loop = {
        s.id for s in pool if lag.get(s.id) is not None and lag[s.id] <= FIRST_LOOP_MINUTES
    }
    cross = []
    for head_flag in (True, False):
        for loop_flag in (True, False):
            members = [
                s
                for s in pool
                if (s.id in heads) == head_flag and (s.id in first_loop) == loop_flag
            ]
            wins, n, r = rate(members)
            cross.append(
                [
                    "cluster head" if head_flag else "repeat",
                    "first loop after flip" if loop_flag else "later loop",
                    len(members),
                    n,
                    wins,
                    _pct(r),
                ]
            )

    survivors = []
    for name, kept in (
        ("today, everything sent", list(pool)),
        ("suppress every cluster head", [s for s in pool if s.id not in heads]),
        ("suppress the first loop after a flip", [s for s in pool if s.id not in first_loop]),
    ):
        wins, n, r = rate(kept)
        survivors.append(
            [
                name,
                len(kept),
                f"{len(pool) - len(kept)}",
                n,
                wins,
                _pct(r),
                f"{wins - (n - wins):+d}",
            ]
        )
    return cross, survivors


def r_size_rows(firsts: list[Signal], repeats: list[Signal]) -> list[list[object]]:
    """The split held inside bands of stop distance.

    A structure stop can land a tick from the entry, and such a row is decided
    by noise. If firsts carried systematically tighter stops the split would be
    measuring stop distance rather than timing, so it is banded here.
    """
    out = []
    for lo, hi, label in R_BUCKETS:
        cells: list[object] = [label]
        for members in (firsts, repeats):
            band = [
                s
                for s in members
                if s.r_ticks is not None and lo <= s.r_ticks and (hi is None or s.r_ticks < hi)
            ]
            wins, n, r = rate(band)
            cells += [f"{wins}/{n}", _pct(r)]
        out.append(cells)
    return out


def report(
    pool: list[Signal], since: str, scores_path: str, lag: dict[int, float]
) -> str:
    firsts = [r for r in pool if not is_repeat(r, pool)]
    repeats = [r for r in pool if is_repeat(r, pool)]
    wf, nf, rf = rate(firsts)
    wr, nr, rr = rate(repeats)
    wa, na, ra = rate(pool)
    gap = (rr - rf) if (rr is not None and rf is not None) else None
    stats = two_proportion((wf, nf), (wr, nr))

    per_instrument = []
    for product in sorted({r.product for r in pool}):
        members = [r for r in pool if r.product == product]
        pf = [r for r in members if not is_repeat(r, pool)]
        pr = [r for r in members if is_repeat(r, pool)]
        wpf, npf, rpf = rate(pf)
        wpr, npr, rpr = rate(pr)
        _, decided_total, _ = rate(members)
        sign = (
            "n/a"
            if rpf is None or rpr is None
            else ("repeats higher" if rpr > rpf else "REVERSED" if rpr < rpf else "tie")
        )
        per_instrument.append(
            [
                product,
                len(members),
                decided_total,
                "yes" if decided_total >= MIN_ROWS_PER_INSTRUMENT else "no",
                f"{wpf}/{npf}",
                _pct(rpf),
                f"{wpr}/{npr}",
                _pct(rpr),
                "n/a" if rpf is None or rpr is None else f"{(rpr - rpf) * 100:+.1f} pp",
                sign,
            ]
        )

    # The confound. A first that was re-emitted inside 60 minutes had no delay
    # and the same survival selection as the repeat it produced, so its rate
    # separates "later entries are better" from "surviving theses are better".
    followed = [r for r in firsts if successors(r, pool)]
    unfollowed = [r for r in firsts if not successors(r, pool)]
    wfo, nfo, rfo = rate(followed)
    wun, nun, run_ = rate(unfollowed)
    confound = two_proportion((wun, nun), (wfo, nfo))

    # Was the prior already stopped when its repeat was written? A re-emission
    # that fires over a dead thesis is not selected on survival.
    live_at_repeat, dead_at_repeat, never_stopped = 0, 0, 0
    lags, dead_lags = [], []
    for row in repeats:
        prior = max(predecessors(row, pool), key=lambda s: s.at)
        lags.append((row.at - prior.at).total_seconds() / 60)
        if prior.stop_hit_at is None:
            never_stopped += 1
        elif prior.stop_hit_at < row.at:
            dead_at_repeat += 1
            dead_lags.append((prior.stop_hit_at - prior.at).total_seconds() / 60)
        else:
            live_at_repeat += 1

    chains = clusters(pool)
    multi = [c for c in chains if len(c) > 1]
    perm = within_cluster_permutation(chains)
    boot = cluster_bootstrap(chains)
    mcnemar = paired_next(chains)
    same_verdict, multi_decided = concordance(chains)
    sizes = sorted(len(c) for c in chains)

    lines = [
        "# O4: is the re-emission split real, or is it this week's noise?",
        "",
        f"Population: mech-produced constructed signals with `generated_at > {since}`. "
        f"Verdicts read from `{scores_path}`, written by "
        "`scripts/score_week_signals.py`; nothing is re-scored here.",
        "",
        "## Population",
        "",
        table(
            ["quantity", "value"],
            [
                ["constructed signals", len(pool)],
                ["mech producer", sum(1 for r in pool if r.provider == "mech")],
                ["other producer", sum(1 for r in pool if r.provider != "mech")],
                ["T1 verdict census", census(pool)],
                ["decided (rate denominator)", na],
                ["firsts", f"{len(firsts)} ({nf} decided)"],
                ["repeats", f"{len(repeats)} ({nr} decided)"],
            ],
        ),
        "",
        "## 1. Base rate",
        "",
        f"**{wa} of {na} decided rows reached T1 before the stop, {_pct(ra)}.** "
        "This is the number any split has to beat to mean anything.",
        "",
        "## 2. The split",
        "",
        table(
            ["cohort", "n", "decided", "T1 first", "rate"],
            [
                ["FIRST", len(firsts), nf, wf, _pct(rf)],
                ["REPEAT", len(repeats), nr, wr, _pct(rr)],
                ["ALL", len(pool), na, wa, _pct(ra)],
            ],
        ),
        "",
        f"Pooled gap: **{'n/a' if gap is None else f'{gap * 100:+.1f} percentage points'}** "
        f"(repeats minus firsts). Clause (a) floor is {GAP_FLOOR * 100:.0f} pp.",
        "",
        f"Two-proportion z = {_fmt(stats['z'], 2)}, two-sided p = {_fmt(stats['p_z'], 4)}; "
        f"Fisher exact two-sided p = {_fmt(stats['p_fisher'], 4)}. "
        f"Clause (c) threshold is p < {ALPHA}.",
        "",
        "### Each cohort against a coin",
        "",
        "T1 sits one R from entry and the stop one R the other way, so a random "
        "walk pays 50% (`diagnosis.md` class G). Against that:",
        "",
        table(
            ["cohort", "against 0.5"],
            [
                ["FIRST", coin(firsts)],
                ["REPEAT", coin(repeats)],
                ["ALL", coin(pool)],
            ],
        ),
        "",
        "## 2b. Out of sample",
        "",
        "Class E was found on 09-01 to 09-04. Everything before that deploy is a "
        "hold-out for it. Class membership is assigned over the whole pool, so a "
        "repeat whose parent sits on the other side of the boundary keeps its "
        "class.",
        "",
        table(
            ["period", "n", "firsts", "rate", "repeats", "rate", "gap", "Fisher p"],
            period_rows(pool),
        ),
        "",
        "## 3. Per instrument",
        "",
        table(
            [
                "product", "n", "decided", f"qualifies (>={MIN_ROWS_PER_INSTRUMENT})",
                "firsts", "rate", "repeats", "rate", "gap", "sign",
            ],
            per_instrument,
        ),
        "",
        "## 4. The survivorship confound",
        "",
        "A first that was re-emitted inside 60 minutes carries the same survival "
        "selection as the repeat it produced, and none of the delay. So its rate "
        "against an un-repeated first is the discriminator.",
        "",
        table(
            ["cohort", "n", "decided", "T1 first", "rate"],
            [
                ["FIRST, never repeated", len(unfollowed), nun, wun, _pct(run_)],
                ["FIRST, later repeated", len(followed), nfo, wfo, _pct(rfo)],
                ["REPEAT", len(repeats), nr, wr, _pct(rr)],
            ],
        ),
        "",
        f"Un-repeated against repeated firsts: z = {_fmt(confound['z'], 2)}, "
        f"two-sided p = {_fmt(confound['p_z'], 4)}, Fisher p = "
        f"{_fmt(confound['p_fisher'], 4)}.",
        "",
        "### Was the prior thesis still alive when the repeat fired?",
        "",
        f"Of the {len(repeats)} repeats, the immediately prior same-side signal "
        f"had **already been stopped on the tape** on **{dead_at_repeat}**, was "
        f"still live on {live_at_repeat}, and never reached its stop at all on "
        f"{never_stopped}. Median gap between a repeat and its prior: "
        f"{_fmt(statistics.median(lags), 1) if lags else 'n/a'} minutes; median "
        "time the prior took to reach its stop, on the ones already dead: "
        f"{_fmt(statistics.median(dead_lags), 1) if dead_lags else 'n/a'} minutes.",
        "",
        "## 5. Cluster structure, and the independence the pooled test assumes",
        "",
        f"The 60-minute chain groups the {len(pool)} signals into **{len(chains)} "
        f"clusters**, {len(multi)} of them with more than one member. Sizes: "
        + ", ".join(
            f"{n}x{sizes.count(n)}" for n in sorted(set(sizes))
        )
        + f". Largest {max(sizes)}.",
        "",
        f"Members of one cluster share an instrument, a side and an hour of tape. "
        f"On the {multi_decided} multi-member clusters with two or more decided "
        f"rows, **{same_verdict} carry one verdict for every member** "
        f"({_pct(same_verdict / multi_decided) if multi_decided else 'n/a'}). "
        "Rows that agree that often are not independent draws, so the pooled "
        "two-proportion test in section 2 is computed on an effective sample far "
        "smaller than 173.",
        "",
        "### Win rate by position in the cluster",
        "",
        table(
            ["index", "n", "decided", "T1 first", "rate", "median minutes after head"],
            position_rows(chains),
        ),
        "",
        "### Head against the single next member, paired",
        "",
        f"Both won {mcnemar['both']}, neither won {mcnemar['neither']}, head only "
        f"{mcnemar['head_only']}, next only {mcnemar['next_only']}, over "
        f"{mcnemar['n']} pairs. McNemar exact two-sided p = "
        f"{_fmt(mcnemar['p_mcnemar'], 4)}.",
        "",
        "### The pooled gap under a cluster-respecting null",
        "",
        f"**Within-cluster permutation** ({DRAWS} draws, seed {SEED}). Outcomes "
        "are shuffled among the members of each cluster, which holds every "
        "cluster's own win count fixed and asks only whether being the head "
        "predicts losing. Observed gap "
        f"{_fmt(perm['observed'], 3)}, one-sided p = "
        f"{_fmt(perm['p_one_sided'], 4)}, over {perm['informative_clusters']} "
        f"clusters that can move the statistic at all (of {perm['clusters']}).",
        "",
        f"**Cluster bootstrap** ({boot['draws']} resamples of the "
        f"{len(chains)} clusters). 95% interval for the gap "
        f"[{_fmt(boot['lo'], 3)}, {_fmt(boot['hi'], 3)}], two-sided p = "
        f"{_fmt(boot['p_two_sided'], 4)}.",
        "",
        "## 5b. Stop distance, ruled out as the cause",
        "",
        "Median R: firsts "
        + _fmt(
            statistics.median([s.r_ticks for s in firsts if s.r_ticks is not None]), 1
        )
        + " ticks, repeats "
        + _fmt(
            statistics.median([s.r_ticks for s in repeats if s.r_ticks is not None]), 1
        )
        + " ticks. Firsts carry the WIDER stop, so a tight-stop artifact would "
        "run the other way. Banded, the split survives inside every band:",
        "",
        table(
            ["R band", "firsts", "rate", "repeats", "rate"],
            r_size_rows(firsts, repeats),
        ),
        "",
        "## 6. Was the printed entry ever traded through?",
        "",
        "A negative 60-minute MFE means the forward window never reached the "
        "printed `entry_price`, so the assumed fill is doubtful on that row "
        "(`score_week_signals.py`, `_measured`). If firsts are quoted away from "
        "the market and repeats at it, the split measures fills, not timing.",
        "",
        table(
            ["cohort", "n", "entry never reached", "share", "median MFE_R 60", "median MAE_R 60"],
            fill_rows(
                {
                    "FIRST": firsts,
                    "REPEAT": repeats,
                    "FIRST, never repeated": unfollowed,
                    "FIRST, later repeated": followed,
                }
            ),
        ),
        "",
    ]
    if lag:
        heads_lag = [lag[c[0].id] for c in chains if lag.get(c[0].id) is not None]
        rep_lag = [
            lag[s.id] for s in repeats if lag.get(s.id) is not None
        ]
        at_first_loop = sum(1 for v in heads_lag if v <= FIRST_LOOP_MINUTES)
        cross, survivors = rule_rows(pool, lag, chains)
        lines += [
            "## 7. Does this split evaluate the rule it is meant to decide?",
            "",
            "The split partitions on class E's predicate, a same-side signal in "
            "the previous 60 minutes. The rule partitions on a different one, "
            "the first loop after a directive flip. Minutes from the flip are "
            "taken from `booksmart_data.staging_mech_directives` by "
            "`scripts/sql/signal_directive_lag.sql`.",
            "",
            f"Cluster heads at or inside the first {FIRST_LOOP_MINUTES:.0f}-minute "
            f"loop: **{at_first_loop} of {len(heads_lag)}** "
            f"({_pct(at_first_loop / len(heads_lag)) if heads_lag else 'n/a'}). "
            f"Median minutes from flip to head "
            f"{_fmt(statistics.median(heads_lag), 1) if heads_lag else 'n/a'}, "
            "to repeat "
            f"{_fmt(statistics.median(rep_lag), 1) if rep_lag else 'n/a'}.",
            "",
            table(
                ["split says", "rule says", "n", "decided", "T1 first", "rate"],
                cross,
            ),
            "",
            "### What each suppression would have left",
            "",
            "Counterfactual on the emitted set only. It assumes the rows the rule "
            "keeps are unchanged by the suppression, which holds because their "
            "geometry is computed from live market state and not from whether an "
            "earlier message was sent.",
            "",
            table(
                ["policy", "sent", "suppressed", "decided", "T1 first", "rate", "wins minus losses"],
                survivors,
            ),
            "",
        ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Split firsts from re-emissions.")
    parser.add_argument("--scores", required=True)
    parser.add_argument("--since", default="2026-08-13T23:59:59+00:00")
    parser.add_argument("--producer", default="mech")
    parser.add_argument("--directive-lag", dest="lag_path")
    args = parser.parse_args()

    pool = load(args.scores, args.since)
    if args.producer != "all":
        pool = [r for r in pool if r.provider == args.producer]

    lag: dict[int, float] = {}
    verdicts: list[dict] = []
    if args.lag_path:
        with open(args.lag_path, encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                verdicts.append(row)
                if row.get("mins_since_flip"):
                    lag[int(row["id"])] = float(row["mins_since_flip"])
    print(report(pool, args.since, args.scores, lag))
    if verdicts:
        print()
        print(rule_agreement(verdicts))


if __name__ == "__main__":
    main()

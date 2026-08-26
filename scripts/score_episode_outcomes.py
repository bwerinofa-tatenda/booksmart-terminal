"""Score the episode log against a T3-scale target, with its control (P5, 5.5).

Reads ``public.pattern_episodes`` and ``public.minute_bars`` and prints the
tables that seed the calibration matrix. It writes nothing and changes nothing.

**The control runs first, and it is not decoration.** It scores every minute of
the same window on the same rule, long and short, as if an episode had resolved
there. That is the hit rate of no information at all. If an episode type carries
nothing, its hit rate equals the baseline's; without the baseline printed beside
it, any hit rate at all reads as a result. This is DE-9's method, and it is the
reason that phase's forward numbers survived.

**Every table is split by verdict, and that is not a refinement.** ``side`` is
fixed when a candidate opens and rides onto the row unchanged whatever the
verdict, so a PROMOTED long and an INVALIDATED long are the same two letters
and opposite claims. Pooled, a negative lift is the expected reading of the
mixture even for a detector working perfectly, and nothing downstream can
separate them again. EXPIRED makes no claim about direction at all and is held
out of the scored tables entirely, counted on its own at the end.

Run from the host. Postgres publishes no host port here (the caddy overlay
clears it), so every query goes through ``docker compose exec``.

    python scripts/score_episode_outcomes.py
    python scripts/score_episode_outcomes.py --horizon-minutes 30
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import subprocess
import sys
from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta

sys.path.insert(0, "src")

from booksmart.research.episode_outcomes import (  # noqa: E402
    Bar,
    OutcomeVerdict,
    cell_key,
    favourable_excursion,
    local_rate,
    local_span,
    score_episode,
    t3_distance,
)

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

EPISODES_SQL = """
COPY (
    SELECT id, episode_type, instrument, side, verdict, resolved_at,
           session_bucket, confirmed_regime, priors
    FROM public.pattern_episodes
    ORDER BY resolved_at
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


@dataclass(frozen=True)
class Episode:
    id: int
    episode_type: str
    instrument: str
    side: str
    verdict: str
    resolved_at: datetime
    session_bucket: str
    confirmed_regime: str | None
    value_position: str | None = None
    """Where the level sat in value, the fourth axis of 5.5's matrix.

    Read out of the row's ``priors`` json. None on every stored row today,
    which is DE-33 and is a data gap rather than a code one: no detector
    stamps the field yet. The read is here so that closing DE-33 populates
    the axis with no further change, which is P5 review finding T2.
    """


def query(sql: str) -> list[dict[str, str]]:
    """Run one query through the container and parse its CSV.

    Nothing from ``.env.prod`` reaches this output: ``exec`` resolves the file
    to build the environment and never renders it, unlike ``compose config``.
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


def load() -> tuple[list[Episode], dict[str, list[Bar]]]:
    episodes = [
        Episode(
            id=int(row["id"]),
            episode_type=row["episode_type"],
            instrument=row["instrument"],
            side=row["side"],
            verdict=row["verdict"],
            resolved_at=datetime.fromisoformat(row["resolved_at"]),
            session_bucket=row["session_bucket"],
            confirmed_regime=row["confirmed_regime"] or None,
            value_position=json.loads(row["priors"] or "{}").get("value_position"),
        )
        for row in query(EPISODES_SQL)
    ]
    if not episodes:
        raise SystemExit("no episodes in the log")

    lo = min(e.resolved_at for e in episodes) - timedelta(hours=2)
    hi = max(e.resolved_at for e in episodes) + timedelta(hours=4)
    bars: dict[str, list[Bar]] = defaultdict(list)
    for row in query(BARS_SQL.format(lo=lo.isoformat(), hi=hi.isoformat())):
        bars[row["instrument"]].append(
            Bar(
                at=datetime.fromisoformat(row["timestamp"]),
                high=float(row["high"]),
                low=float(row["low"]),
                close=float(row["close"]),
            )
        )
    return episodes, dict(bars)


BAR = timedelta(minutes=1)
"""The tape's bar interval. ``public.minute_bars`` is one row a minute.

Named rather than inferred from the series, because the completeness rule below
counts bars against elapsed time and the series it is handed is exactly the one
suspected of having holes in it.
"""


def _window_complete(window: list[Bar], at: datetime, horizon: timedelta) -> bool:
    """Whether ``window`` really covers the interval ``(at, at + horizon]``.

    Three things have to hold, and the rule this replaces tested none of them.
    It asked whether the LAST stamp of the whole series reached the horizon,
    which is a fact about the end of the data and says nothing about the hour
    in question. On tape with interior holes, and that is the tape the
    published run scored, a window opens, steps over a missing hour and comes
    back with a handful of bars an hour later. ``series[start:end]`` returns
    those bars silently and the episode is scored MISS, which is absent tape
    read as flat tape.

    The three: the bars are consecutive, the first one arrives immediately
    after ``at`` rather than on the far side of a gap, and the window holds as
    many bars as the interval can contain.

    That third clause COUNTS rather than comparing a slack-adjusted stamp, and
    the difference is the whole of P5 review finding P5-1. It used to read
    ``last + BAR >= at + horizon``, whose slack is there because an episode
    resolves BETWEEN stamps: at ``at = T+00:30`` the last bar the window should
    hold is ``T+60``, half a minute short of ``at + horizon``. A control minute
    sits exactly ON a stamp, so at ``s = 0`` that slack is worth a whole bar and
    a window missing its final bar was admitted. Every control minute sits at
    ``s = 0`` and almost no episode does, so the control's rule was one bar
    laxer than the episodes' on every row it was the baseline for. Counting
    agrees at every ``s``.
    """
    if not window:
        return False
    first, last = window[0].at, window[-1].at
    contiguous = last - first == (len(window) - 1) * BAR
    starts_immediately = first - at <= BAR
    expected = int((at + horizon - first) / BAR) + 1
    return contiguous and starts_immediately and len(window) == expected


def forward_window(
    series: list[Bar], stamps: list[datetime], at: datetime, horizon: timedelta
) -> tuple[float | None, list[Bar], bool]:
    """The reference price, the bars ahead of it, and whether they cover it.

    The reference is the close of the bar containing ``at``. The window is
    strictly after it, so the bar the episode resolved inside cannot be scored
    as its own outcome, and it runs to the horizon inclusive: the interval is
    the half-open ``(at, at + horizon]``, which is the same interval
    ``control_window`` uses.
    """
    prior = bisect_right(stamps, at) - 1
    if prior < 0:
        return None, [], False
    start = bisect_right(stamps, at)
    window = series[start : bisect_right(stamps, at + horizon)]
    return series[prior].close, window, _window_complete(window, at, horizon)


def score_all(
    episodes: list[Episode], bars: dict[str, list[Bar]], horizon: timedelta
) -> list[tuple[Episode, object]]:
    scored = []
    stamps = {inst: [b.at for b in series] for inst, series in bars.items()}
    for episode in episodes:
        series = bars.get(episode.instrument, [])
        if not series:
            scored.append((episode, None))
            continue
        reference, window, complete = forward_window(
            series, stamps[episode.instrument], episode.resolved_at, horizon
        )
        if reference is None:
            scored.append((episode, None))
            continue
        scored.append(
            (
                episode,
                score_episode(
                    episode.instrument,
                    episode.side,
                    reference,
                    window,
                    window_complete=complete,
                ),
            )
        )
    return scored


def control_window(
    series: list[Bar], stamps: list[datetime], index: int, horizon: timedelta
) -> list[Bar]:
    """The bars a control minute is scored over, under the episode's own rule.

    Separate from ``forward_window`` only because the reference here is a bar
    rather than an instant, and it must produce the same interval or the
    control is not a control. A control reference sits exactly ON a stamp where
    an episode's almost never does, so a rule keyed on ``bisect_left`` hands
    the control one bar fewer than the episodes it is the baseline for, and
    every lift in every table carries the difference as a positive bias.
    """
    return series[index + 1 : bisect_right(stamps, series[index].at + horizon)]


def control_samples(
    bars: dict[str, list[Bar]],
    horizon: timedelta,
    lo: datetime,
    hi: datetime,
    *,
    pad: timedelta = timedelta(0),
) -> dict[tuple[str, str], list[tuple[datetime, bool]]]:
    """One entry per minute of the window: would an episode here have hit?

    This is the hit rate of no information, kept per minute rather than
    collapsed to one number, so ``local_rate`` can read the neighbourhood an
    episode actually stood in.

    ``pad`` widens the minutes sampled beyond the episode span on both sides,
    and it wants to be the neighbourhood radius. Without it an episode
    resolving in the first minute of the sample is scored against control
    minutes that all lie AFTER it, and one resolving in the last minute against
    minutes that all lie before, with nothing in the output saying so. The bars
    are already loaded: ``load`` pads two hours back and four forward.

    A minute whose window is incomplete is kept if it already HIT, and dropped
    otherwise. That is ``score_episode``'s own asymmetry, and the two have to
    match or the rate on one side is censored in a way the other is not: the
    episode rule admits a truncated window if and only if it hit, so a control
    that drops every truncated minute has no equivalent of a set whose hit rate
    is 1.0 by construction. P5 review finding P5-2.

    The excursion comes from ``favourable_excursion`` rather than being computed
    inline here, which is P5-7: one statistic decides every published number and
    it had two implementations. They agreed, so no published number was wrong,
    but F3 was already one instance of the control drifting from the episodes'
    rule and this was the larger opportunity for a second.
    """
    out: dict[tuple[str, str], list[tuple[datetime, bool]]] = {}
    for instrument, series in bars.items():
        stamps = [b.at for b in series]
        t3 = t3_distance(instrument)
        for side in ("LONG", "SHORT"):
            samples: list[tuple[datetime, bool]] = []
            for index, bar in enumerate(series):
                if not (lo - pad <= bar.at <= hi + pad):
                    continue
                window = control_window(series, stamps, index, horizon)
                excursion = favourable_excursion(side, bar.close, window)
                hit = excursion is not None and excursion >= t3
                if not hit and not _window_complete(window, bar.at, horizon):
                    continue
                samples.append((bar.at, hit))
            out[(instrument, side)] = samples
    return out


def rate(hits: int, scored: int) -> str:
    return f"{100.0 * hits / scored:.1f}%" if scored else "n/a"


def table(rows: list[list[str]], headers: list[str]) -> str:
    widths = [
        max(len(headers[i]), *(len(r[i]) for r in rows)) if rows else len(headers[i])
        for i in range(len(headers))
    ]
    line = "| " + " | ".join(h.ljust(widths[i]) for i, h in enumerate(headers)) + " |"
    rule = "|" + "|".join("-" * (w + 2) for w in widths) + "|"
    body = [
        "| " + " | ".join(c.ljust(widths[i]) for i, c in enumerate(r)) + " |"
        for r in rows
    ]
    return "\n".join([line, rule, *body])


@dataclass(frozen=True)
class VerdictKey:
    """A bucket, and the verdict of the rows in it. Never one without the other.

    ``side`` is fixed when a candidate OPENS and rides onto the row unchanged
    whatever the verdict, so a PROMOTED long and an INVALIDATED long are the
    same two letters and opposite claims: the first says the long case was
    confirmed, the second says a rule said no to it. Pooled into one bucket,
    a negative lift is the EXPECTED reading of the mixture even for a detector
    working perfectly, and there is no way back to the two numbers afterwards.
    """

    verdict: str
    key: tuple[str, ...]


def keyed(fn):
    """Wrap a key function so every bucket it makes carries the verdict too.

    A scalar key becomes a one-tuple, so every bucket prints as a row of cells
    whatever the caller returned.
    """

    def wrapped(episode: Episode) -> VerdictKey:
        raw = fn(episode)
        return VerdictKey(episode.verdict, raw if isinstance(raw, tuple) else (raw,))

    return wrapped


DIRECTIONAL = ("PROMOTED", "INVALIDATED")
"""The verdicts that make a claim about direction. EXPIRED is not one.

EXPIRED is the pattern's own deadline passing with nothing decided, and
``ledger.py`` files it as no evidence at all rather than as weak evidence.
Asking whether price then moved ``side`` is asking a question the row does not
answer, so those rows are counted and reported on their own rather than mixed
into a hit rate.
"""


def is_directional(verdict: str) -> bool:
    return verdict in DIRECTIONAL


def tally(
    scored: list[tuple[Episode, object]],
    key,
    samples: dict[tuple[str, str], list[tuple[datetime, bool]]],
    neighbourhood: timedelta,
) -> dict[object, tuple[int, int, int, float]]:
    """Hits, misses, unscorables and EXPECTED hits per key.

    The expected count is the sum of each episode's own control rate, taken for
    its instrument, its side, and the minutes around the time it resolved. Two
    confounds make that necessary rather than fussy. The three products
    baseline between 23% and 42% here, so a pooled rate against one baseline
    would report whichever product filled the bucket; and episodes cluster in
    time with volatility, so a session-wide baseline hands every cluster that
    landed in a move a lift it did not earn.

    An episode with no control minutes near it is counted UNSCORABLE rather
    than scored against nothing.

    The control is looked up on the side the row was SCORED on, which is the
    row's own side for every verdict. An INVALIDATED long stays a long here:
    ``ledger.observe`` files its negative weight into ``_case(event.side)``,
    the episode's own case, so what the ledger asserts is that the long case is
    weaker and not that the short case is stronger. Scoring it against the
    short side would test a symmetry the ledger declines to make. What changes
    for an INVALIDATED row is the READING, not the side: a lift below the
    baseline is the detector working.
    """
    out: dict[object, list[float]] = defaultdict(lambda: [0, 0, 0, 0.0])
    for episode, score in scored:
        bucket = out[key(episode)]
        expected = (
            None
            if score is None
            else local_rate(
                samples.get((episode.instrument, episode.side), []),
                episode.resolved_at,
                neighbourhood,
            )
        )
        if not reaches_a_lift(score) or expected is None:
            bucket[2] += 1
            continue
        bucket[3] += expected
        if score.outcome is OutcomeVerdict.HIT:
            bucket[0] += 1
        else:
            bucket[1] += 1
    return {k: (int(v[0]), int(v[1]), int(v[2]), v[3]) for k, v in out.items()}


def reaches_a_lift(score: object) -> bool:
    """Whether a row is one of the ones a published lift is computed from.

    The hit and miss columns, and nothing else. Named once and called from the
    three places that need it, because it is the same rule each time and P5-7
    was already one instance of this file carrying two implementations of one
    statistic. They agreed then; that was luck.
    """
    return score is not None and score.outcome is not OutcomeVerdict.UNSCORABLE


RESOLVABLE_N_EFF = 100.0
"""Effective n at which a 10 point lift is resolvable at two standard errors.

``SE = sqrt(p(1-p)/n_eff)``, worst case ``p = 0.5``, so ``SE <= 0.05`` needs
``n_eff >= 100``. P5 review finding P5-6. This is the bar the evidence label
is set against, and on a single session's tape nothing comes close to it: the
whole 104-episode run spans 566 minutes, which is about 10 blocks pooled.
"""


def effective_n(
    scored: list[tuple[Episode, object]],
    key,
    horizon: timedelta,
) -> dict[object, float]:
    """Independent horizon-length blocks a bucket's episodes could contain.

    Overlapping forward windows drawn from one tape are not independent
    samples, so the row count overstates what a bucket can resolve, and it
    overstates it worst exactly where episodes cluster in one move, which is
    where the largest lifts come from. The bound is the bucket's own span plus
    one horizon, over the horizon.

    Counts only the rows a lift is computed from, for the same reason
    ``neighbourhood_widths`` does: an unscorable row that happens to sit six
    hours away would otherwise hand its bucket resolving power drawn from a
    row that contributed nothing.
    """
    stamps: dict[object, list[datetime]] = defaultdict(list)
    for episode, score in scored:
        if reaches_a_lift(score):
            stamps[key(episode)].append(episode.resolved_at)
    return {k: (max(v) - min(v) + horizon) / horizon for k, v in stamps.items()}


def evidence_label(n_eff: float) -> str:
    """One of the manual's four labels, derived rather than typed.

    Derived so it cannot go stale against the counts printed beside it, which
    is the failure mode of a label written by hand into a table. Only two of
    the four are reachable here: a cell either has enough independent tape to
    resolve its lift or it does not. ``convention`` and ``mechanism`` describe
    where a number came from, and every number in this matrix came from the
    tape.

    The effective n alone decides it. A count of scored rows would be a second
    term that can never change the answer, because ``effective_n`` is built
    from exactly the rows the scored count counts, so a bucket with none of
    them is absent from it and reads zero.
    """
    return "measured" if n_eff >= RESOLVABLE_N_EFF else "not measured and it matters"


def neighbourhood_widths(
    scored: list[tuple[Episode, object]],
    samples: dict[tuple[str, str], list[tuple[datetime, bool]]],
    neighbourhood: timedelta,
) -> dict[tuple[str, str], tuple[int, timedelta, timedelta, int]]:
    """Per instrument and side: how narrow the worst neighbourhood got.

    Episodes counted, the narrowest backward reach, the narrowest forward
    reach, and how many of them stood in less than a full two-sided window.

    P5 review finding P5-4. Only the rows a published lift rests on are here,
    which is the same set ``tally`` puts in its hit and miss columns: a row
    with no control is already counted UNSCORABLE and contributes to no lift,
    so reporting it as zero-wide would flag a truncation nothing depends on.

    The reach is the narrowest rather than the mean on purpose. One episode
    scored against half a window is what a reader needs to know about, and an
    average over a bucket where the rest were fine hides exactly that.

    ``truncated`` carries one bar of tolerance, the same slack and the same
    reason as ``_window_complete``'s ``+ BAR``. Bars sit on minute boundaries
    and episodes do not, so an episode resolving mid-minute cannot reach a bar
    a full window away on both sides and is short by the resolution offset
    before any tape is missing. Without the tolerance the column fired on 290
    of the 290 rows reaching a lift, where 21 were genuinely short; the median
    shortfall was under 7 seconds. A column that flags the whole population is
    not a diagnostic, and it is worse than none: it reads as an alarm.
    """
    out: dict[tuple[str, str], list] = {}
    for episode, score in scored:
        if not reaches_a_lift(score):
            continue
        cell = (episode.instrument, episode.side)
        span = local_span(samples.get(cell, []), episode.resolved_at, neighbourhood)
        if span is None:
            continue
        back, forward = -span[0], span[1]
        row = out.setdefault(cell, [0, neighbourhood, neighbourhood, 0])
        row[0] += 1
        row[1] = min(row[1], back)
        row[2] = min(row[2], forward)
        row[3] += back < neighbourhood - BAR or forward < neighbourhood - BAR
    return {k: (v[0], v[1], v[2], v[3]) for k, v in out.items()}


def lift(hits: int, scored_n: int, expected: float) -> str:
    """Observed minus expected, in points of hit rate. The whole result."""
    if not scored_n:
        return "n/a"
    return f"{100.0 * (hits - expected) / scored_n:+.1f}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--horizon-minutes", type=int, default=60)
    parser.add_argument("--control-window-minutes", type=int, default=60)
    args = parser.parse_args()
    horizon = timedelta(minutes=args.horizon_minutes)
    neighbourhood = timedelta(minutes=args.control_window_minutes)

    episodes, bars = load()
    lo = min(e.resolved_at for e in episodes)
    hi = max(e.resolved_at for e in episodes)

    print(f"episodes: {len(episodes)}")
    print(f"window:   {lo.isoformat()} to {hi.isoformat()}")
    print(f"horizon:  {args.horizon_minutes} min")
    print("targets:  " + ", ".join(f"{i} T3={t3_distance(i):g}" for i in sorted(bars)))

    print("\n## Control: the hit rate of no information\n")
    samples = control_samples(bars, horizon, lo, hi, pad=neighbourhood)
    rows = [
        [inst, side, str(len(s)), str(sum(h for _, h in s)), rate(sum(h for _, h in s), len(s))]
        for (inst, side), s in sorted(samples.items())
    ]
    print(table(rows, ["instrument", "side", "minutes", "hits", "rate"]))
    print(
        "\nSession-wide, shown for context only. Every lift below is against"
        f" the +/-{args.control_window_minutes} min neighbourhood of the episode instead,"
        f"\nand the minutes sampled run {args.control_window_minutes} min past each end of"
        " the episode span so that neighbourhood is two-sided throughout."
    )

    scored = score_all(episodes, bars, horizon)

    def emit(title: str, key, headers: list[str], verdicts=DIRECTIONAL, *, label=False):
        """One table, biggest bucket first, with its lift over the control.

        Split by verdict, always. Every row says which claim it is counting.

        ``label`` adds the effective n and the evidence label 5.5 asks each
        cell to carry. On the matrix only, which is where the clause puts it.
        """
        counted = tally(scored, keyed(key), samples, neighbourhood)
        n_eff = effective_n(scored, keyed(key), horizon)
        shown = [kv for kv in counted.items() if kv[0].verdict in verdicts]
        ranked = sorted(
            shown, key=lambda kv: (-(kv[1][0] + kv[1][1]), kv[0].verdict, kv[0].key)
        )
        rows = [
            [
                *k.key,
                k.verdict,
                str(h + m),
                str(h),
                str(u),
                rate(h, h + m),
                lift(h, h + m, x),
                *(
                    [f"{n_eff.get(k, 0.0):.1f}", evidence_label(n_eff.get(k, 0.0))]
                    if label
                    else []
                ),
            ]
            for k, (h, m, u, x) in ranked
        ]
        print(f"\n{title}\n")
        print(
            table(
                rows,
                [
                    *headers,
                    "verdict",
                    "scored",
                    "hit",
                    "unscorable",
                    "rate",
                    "lift",
                    *(["n_eff", "label"] if label else []),
                ],
            )
        )
        return counted

    keys: list[tuple[str, object, list[str]]] = [
        ("## By instrument", lambda e: (e.instrument, e.side), ["instrument", "side"]),
        ("## By episode type", lambda e: e.episode_type, ["episode type"]),
        (
            "## By type and side",
            lambda e: (e.episode_type, e.side),
            ["episode type", "side"],
        ),
    ]
    for title, key, headers in keys:
        emit(title, key, headers)

    def matrix_key(e: Episode) -> tuple[str, ...]:
        return cell_key(
            episode_type=e.episode_type,
            confirmed_regime=e.confirmed_regime,
            session_bucket=e.session_bucket,
            value_position=e.value_position,
        )

    matrix = emit(
        "## The 5.5 matrix",
        matrix_key,
        ["type", "regime", "session", "value"],
        label=True,
    )
    directional = {k: v for k, v in matrix.items() if is_directional(k.verdict)}
    populated = sum(1 for v in directional.values() if v[0] + v[1])
    print(f"\ncells: {len(directional)}, of which scored: {populated}")
    print("lift is observed minus baseline-expected, in points of hit rate.")
    print(
        "Read a PROMOTED row the usual way: positive lift is the detector"
        " carrying information.\nRead an INVALIDATED row inverted. The row is"
        " scored on the side the candidate opened\non, and the verdict says a"
        " rule refused it, so lift BELOW the baseline is the refusal\nhaving"
        " been right. The two must never be added together."
    )

    print("\n## Neighbourhood widths behind those lifts\n")
    widths = neighbourhood_widths(scored, samples, neighbourhood)
    rows = [
        [
            inst,
            side,
            str(n),
            f"{back // timedelta(minutes=1)}",
            f"{forward // timedelta(minutes=1)}",
            str(short),
        ]
        for (inst, side), (n, back, forward, short) in sorted(widths.items())
    ]
    print(
        table(
            rows,
            ["instrument", "side", "scored", "back", "forward", "truncated"],
        )
    )
    print(
        f"\nMinutes reached each way, narrowest of the bucket, against the"
        f" {args.control_window_minutes} min asked for.\nA control minute"
        " survives only if its own forward window is complete, so the last"
        " usable\none sits about a horizon before the tape ends and padding"
        " cannot reach past it. An\nepisode resolving in that last hour is"
        " scored against minutes drawn from before it\nonly, at half the width,"
        " and its lift reads like any other. Truncated counts the rows\nwhere"
        " that happened."
    )

    print("\n## EXPIRED, held out of every table above\n")
    expired = tally(scored, keyed(lambda e: (e.instrument, e.episode_type)), samples, neighbourhood)
    rows = [
        [*k.key, str(h + m + u), str(h), str(m), str(u)]
        for k, (h, m, u, _) in sorted(expired.items(), key=lambda kv: kv[0].key)
        if not is_directional(k.verdict)
    ]
    print(table(rows, ["instrument", "episode type", "episodes", "hit", "miss", "unscorable"]))
    print(
        "\nThe deadline passing with nothing decided. Counted, not scored: the"
        " hit and miss\ncolumns are what price did afterwards, and the row makes"
        " no claim that it should have\ndone either. No lift column, because"
        " there is no claim for a baseline to beat."
    )


if __name__ == "__main__":
    main()

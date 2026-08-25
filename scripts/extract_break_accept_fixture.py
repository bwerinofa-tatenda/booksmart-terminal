"""Extract the BREAK_ACCEPT replay fixture from stored production tape.

Companion to ``extract_stop_run_fixture.py`` (same shape, same invocation
pattern), for the second P3 episode detector. BREAK_ACCEPT opens on the first
minute close outside the session's value area, promotes when a run of
consecutive outside closes reaches ``acceptance_min_closes`` (2, the
``VolumeProfileConfig`` default gold uses, no ``for_gold()`` override exists
any more) AND ``acceptance_min_volume`` (150), and invalidates when a close
comes back inside before that. This is the persistence-layer twin of the
already-shipped ``ValueAreaAcceptanceTracker``
(``src/booksmart/indicators/volume_profile/acceptance.py``). This fixture is
for the *episode* layer built on top of it.

Four episodes, two GCZ6 sessions, both sides, and the two verdicts a run can
earn from the tape. There is no EXPIRED case here, because expiry is the
dead-tape branch and needs a run that neither accepts nor rejects for half an
hour, which none of these windows holds:

    gcz6-2026-08-24-below-open    below  PROMOTED     session opens outside, promotes at the 2nd close
    gcz6-2026-08-24-below-reject  below  INVALIDATED  single-bar excursion, closes back inside next bar
    gcz6-2026-08-17-above-open    above  PROMOTED     inside lead-in, breaks out, promotes at the 2nd close
    gcz6-2026-08-17-below-reject  below  INVALIDATED  single-bar excursion, closes back inside next bar

The verdict column is the capture author's read of the tape and the fixture
itself carries no verdict field. What the test asserts was derived separately,
by replaying these bars through the real tracker and the real detector; see
``tests/episodes/test_break_accept.py``. The two agree, which is the point of
deriving them twice.

Session window. ``reset_delta_session`` (main.py) fires at 21:00 UTC when DST
is active (``_is_dst_active``), 22:00 UTC otherwise, and that is when
``volume_profile.snapshot(date=now.date(), ...)`` is written, so the
persisted row for date D covers trades from D-1 21:00 UTC through D 21:00 UTC
(the just-ended session), not calendar date D. Every session probed here
(2026-08-04 through 2026-08-24) falls inside US DST, so the boundary used
throughout is a flat 21:00 UTC. This was confirmed against real breaks in the
minute-bar tape, not assumed.

Two things worth stating plainly rather than smoothing over, because they
bear directly on whether the value area used here is a trustworthy reference.

First, ``public.volume_profile_snapshots`` is a SESSION-LEVEL snapshot, one
row per (instrument, date), with no intraday timestamp at all. There is no
"series" to resolve per bar, only a single flat value applied across the
whole session. That is also not what a live detector actually judges against:
``ValueAreaAcceptanceTracker`` is wired to ``VolumeProfileTracker.
_settled_value_area``, which recomputes the value area continuously from
that SESSION's own bins as of each minute close, gated by
``min_occupied_bins=16``. That live, continuously-updated quantity is never
persisted; only the end-of-session settlement is. So this fixture uses the
final settled value area as a constant reference for the whole captured
window, which is a real simplification of what the live tracker would have
judged against earlier in the session, and is worth remembering when this
fixture is read later.

Second, and this was measured while probing rather than assumed, the more
serious finding: ``volume_profile_snapshots.total_volume`` NEVER equals the summed
``minute_bars.volume`` for the same session window, across all 14 GCZ6
sessions sampled (2026-08-04 through 2026-08-24). Coverage (snapshot volume as
a percentage of the session's bar-total volume) ranged from 0.89% to 96.68%.
Two sessions (2026-08-06: 1.10%, 2026-08-13: 0.89%) are near-total collapses
into degenerate value areas (2026-08-13's is a single price, VAL==VAH==4406)
even though ``minute_bars`` shows a full, clean, contiguous session on both
dates (151,887 and 122,238 contracts respectively). ``VolumeProfileTracker.
snapshot()`` does not apply the ``min_occupied_bins`` participation floor that
``get_state()``/``_settled_value_area`` do, so a session where the in-memory
bin accumulator lost most of its input still persists a non-null value area.
The likely mechanism: ``_bins`` is pure in-process state with no
backfill/replay path, cleared only by ``reset_session``, so a mid-session
process restart would silently truncate it to whatever traded after the
restart, while ``minute_bars`` (persisted continuously, evidently from a
separate path) keeps the full session. Not fixed here: it is outside this
task's scope and worth a follow-up. The two sessions chosen below (2026-08-17:
79.37%, 2026-08-24: 96.68%) are the best-covered among the 14 sampled, which
is the closest available to "the value area actually reflects the session,"
not a guarantee that it does.

``public.trades`` (permanent RTH holes, per AGENTS.md) was not touched at
all: every bar and value area here comes from ``minute_bars`` and
``volume_profile_snapshots`` only.

Usage (host, against the running stack):

    python scripts/extract_break_accept_fixture.py > tests/fixtures/break_accept_tape.json
"""

from __future__ import annotations

import json
import subprocess
import sys

# (name, instrument, session_date, side, window_start, window_end)
EPISODES = [
    (
        "gcz6-2026-08-24-below-open",
        "GCZ6",
        "2026-08-24",
        "below",
        "2026-08-23 21:58:00+00",
        "2026-08-23 22:30:00+00",
    ),
    (
        "gcz6-2026-08-24-below-reject",
        "GCZ6",
        "2026-08-24",
        "below",
        "2026-08-24 01:57:00+00",
        "2026-08-24 02:05:00+00",
    ),
    (
        "gcz6-2026-08-17-above-open",
        "GCZ6",
        "2026-08-17",
        "above",
        "2026-08-17 14:10:00+00",
        "2026-08-17 14:45:00+00",
    ),
    (
        "gcz6-2026-08-17-below-reject",
        "GCZ6",
        "2026-08-17",
        "below",
        "2026-08-17 00:17:00+00",
        "2026-08-17 00:25:00+00",
    ),
]

QUERY = """
SELECT json_build_object(
  'value_area', (SELECT json_build_object(
      'date', s.date, 'poc_price', s.poc_price,
      'value_area_low', s.value_area_low, 'value_area_high', s.value_area_high,
      'session_high', s.session_high, 'session_low', s.session_low,
      'total_volume', s.total_volume)
    FROM public.volume_profile_snapshots s
    WHERE s.instrument = '{instr}' AND s.date = '{session_date}'),
  'bars', COALESCE((SELECT json_agg(json_build_object(
      'at', b.timestamp, 'open', b.open, 'high', b.high, 'low', b.low,
      'close', b.close, 'volume', b.volume, 'source', b.source) ORDER BY b.timestamp)
    FROM public.minute_bars b
    WHERE b.instrument = '{instr}'
      AND b.timestamp BETWEEN '{window_start}' AND '{window_end}'),
    '[]'::json)
);
"""


def fetch(instr: str, session_date: str, window_start: str, window_end: str) -> dict:
    sql = QUERY.format(
        instr=instr, session_date=session_date, window_start=window_start, window_end=window_end
    )
    proc = subprocess.run(
        [
            "docker", "compose", "--env-file", ".env.prod", "-p", "booksmart",
            "exec", "-T", "timescaledb",
            "psql", "-U", "booksmart", "-d", "booksmart", "-t", "-A", "-c", sql,
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0:
        raise SystemExit(f"psql failed for {instr} {session_date}: {proc.stderr.strip()}")
    return json.loads(proc.stdout.strip())


def main() -> None:
    episodes = []
    for name, instr, session_date, side, window_start, window_end in EPISODES:
        captured = fetch(instr, session_date, window_start, window_end)
        if captured["value_area"] is None or not captured["bars"]:
            raise SystemExit(f"{name} lost its value area or bars; re-probe before trusting this")
        episodes.append(
            {
                "name": name,
                "instrument": instr,
                "session_date": session_date,
                "side": side,
                "window_start": window_start,
                "window_end": window_end,
                **captured,
            }
        )
    json.dump(
        {
            "source": "production timescaledb, public schema, captured 2026-08-25",
            "tables": ["volume_profile_snapshots", "minute_bars"],
            "episodes": episodes,
        },
        sys.stdout,
        indent=2,
        sort_keys=False,
    )
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()

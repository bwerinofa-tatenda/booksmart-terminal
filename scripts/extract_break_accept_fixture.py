"""Extract the BREAK_ACCEPT replay fixture from stored production tape.

Companion to ``extract_stop_run_fixture.py``, same shape and invocation. Four
episodes over two GCZ6 sessions, both sides, PROMOTED and INVALIDATED. No
EXPIRED case: expiry needs a run that neither resolves for half an hour, and no
window here holds one. Bars come from ``minute_bars``, value areas from
``volume_profile_snapshots``; ``public.trades`` is never touched.

Two facts not derivable here: a profile row for date D covers D-1 21:00 UTC to
D 21:00 UTC, and its ``total_volume`` never matches the session's summed bar
volume (0.89% to 96.68% over 14 sessions), so the value area is a constant
end-of-session reference and not what a live tracker judged against. Method,
tables and episodes: docs/p3-fixture-probe-value-flow.md sections 2.1 to 2.5.
Usage: python scripts/extract_break_accept_fixture.py > tests/fixtures/break_accept_tape.json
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

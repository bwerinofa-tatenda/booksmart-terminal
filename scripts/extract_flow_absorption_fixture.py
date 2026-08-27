"""Extract the FLOW_ABSORPTION replay fixture from stored production tape.

Companion to ``extract_stop_run_fixture.py``, same shape and invocation. Six
episodes drawn from 302 ``booksmart_data.flow_absorption_events`` rows, both
detection methods in each of the three forward-outcome buckets. The fixture
adds the FORWARD side, what price did over the five minutes AFTER the event,
off ``minute_bars``; the row's own ``directional_return_points`` is trailing
and every row satisfies it by construction.

Each episode also carries a ``reference``, the last stored print at or before
the event, which is what the runner holds when the event reaches it. That is a
``public.trades`` read and ``main`` refuses the capture on an empty lookup. The
buckets are a SELECTION heuristic, NOT the expected verdicts. Method,
populations and episodes: docs/p3-fixture-probe-value-flow.md sections 3.1-3.7.
"""

from __future__ import annotations

import json
import subprocess
import sys

# flow_absorption_events.id, chosen to span both detection methods across
# F1 (against), F2 (with) and F3 (neither) — see docstring above.
EPISODES = [326, 72, 170, 177, 196, 77]

QUERY = """
SELECT json_build_object(
  'event', (SELECT json_build_object(
      'id', e.id, 'ts', e.ts, 'instrument', e.instrument,
      'detection_method', e.detection_method, 'timeframe', e.timeframe,
      'window_seconds', e.window_seconds, 'side', e.side,
      'returns_points', e.returns_points,
      'directional_return_points', e.directional_return_points,
      'returns_floor_points', e.returns_floor_points, 'delta', e.delta,
      'delta_threshold', e.delta_threshold, 'ft_volume_total', e.ft_volume_total,
      'originating_trade_id', e.originating_trade_id, 'signal_horizon', e.signal_horizon)
    FROM booksmart_data.flow_absorption_events e WHERE e.id = {eid}),
  'reference', (SELECT json_build_object('at', t.ts, 'price', t.price, 'source', t.source)
    FROM public.trades t
    WHERE t.instrument = (SELECT instrument FROM booksmart_data.flow_absorption_events WHERE id = {eid})
      AND t.ts <= (SELECT ts FROM booksmart_data.flow_absorption_events WHERE id = {eid})
      AND t.ts > (SELECT ts FROM booksmart_data.flow_absorption_events WHERE id = {eid}) - INTERVAL '30 minutes'
    ORDER BY t.ts DESC LIMIT 1),
  'bars', COALESCE((SELECT json_agg(json_build_object(
      'at', b.timestamp, 'open', b.open, 'high', b.high, 'low', b.low,
      'close', b.close, 'volume', b.volume, 'source', b.source) ORDER BY b.timestamp)
    FROM public.minute_bars b
    WHERE b.instrument = (SELECT instrument FROM booksmart_data.flow_absorption_events WHERE id = {eid})
      AND b.timestamp BETWEEN
        (SELECT date_trunc('minute', ts) FROM booksmart_data.flow_absorption_events WHERE id = {eid}) - INTERVAL '2 minutes'
        AND
        (SELECT date_trunc('minute', ts) FROM booksmart_data.flow_absorption_events WHERE id = {eid}) + INTERVAL '8 minutes'),
    '[]'::json)
);
"""


def fetch(eid: int) -> dict:
    sql = QUERY.format(eid=eid)
    proc = subprocess.run(
        [
            "docker", "compose", "--env-file", ".env.prod", "-p", "booksmart",
            "exec", "-T", "timescaledb",
            "psql", "-U", "booksmart", "-d", "booksmart", "-t", "-A", "-c", sql,
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0:
        raise SystemExit(f"psql failed for event {eid}: {proc.stderr.strip()}")
    return json.loads(proc.stdout.strip())


def main() -> None:
    episodes = []
    for eid in EPISODES:
        captured = fetch(eid)
        if captured["event"] is None or not captured["bars"]:
            raise SystemExit(f"event {eid} lost its row or bars; re-probe before trusting this")
        if captured["reference"] is None:
            raise SystemExit(
                f"event {eid} has no stored print in the half hour before it, so the "
                "reference a detector would open on cannot be recovered; drop the "
                "episode or pick another rather than substituting a bar close"
            )
        episodes.append(
            {
                "name": f"flow-absorption-{eid}",
                "event_id": eid,
                **captured,
            }
        )
    json.dump(
        {
            "source": "production timescaledb, booksmart_data and public schemas, captured 2026-08-25",
            "tables": ["flow_absorption_events", "minute_bars", "trades"],
            "episodes": episodes,
        },
        sys.stdout,
        indent=2,
        sort_keys=False,
    )
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()

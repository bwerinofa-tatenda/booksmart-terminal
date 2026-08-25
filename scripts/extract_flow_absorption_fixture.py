"""Extract the FLOW_ABSORPTION replay fixture from stored production tape.

Companion to ``extract_stop_run_fixture.py`` (same shape, same invocation
pattern), for the second P3 episode detector. ``booksmart_data.
flow_absorption_events`` already carries one-sided flow that price did not
reward AT DETECTION TIME (``directional_return_points`` is a TRAILING measure
over the event's own ``window_seconds``, computed by ``FlowAbsorptionDetector``
before the row is even written — every row satisfies
``directional_return_points < returns_floor_points`` by construction, so that
column cannot be reused to judge what happens next). What this fixture adds
is the FORWARD side: what price actually did over the five minutes AFTER the
event, read off ``minute_bars``, which is what a replay judges an episode on.

302 rows total (2026-07-08 to 2026-08-25), two independent detection methods
(FLOW_DELTA off delta-window thresholds, LARGE_TRADE_FT off large-trade
follow-through), four instruments (GCQ6, GCZ6, ESU6, NQU6). Every row's
``side`` is the ONE-SIDED FLOW's own direction (the aggressor: BUY = net
buying pressure price failed to reward with an up move, and the mirror for
SELL) — there is no separate "aggressor_side" column, unlike the sweep model
in the stop-run fixture.

Forward classification method: for each of the 302 events, take
``close`` at ``date_trunc('minute', ts)``, at +1 minute and at +5 minutes from
``public.minute_bars`` (zero rows were missing any of the three bars across
all 302 events — ``minute_bars`` has no gap around this table's dates), then
``fwd5_directional = (close_at_+5 - close_at_event) * (+1 if side='BUY' else
-1)``, using each event's OWN ``returns_floor_points`` as the bucket edge:

    F1 (against the aggressor)  fwd5_directional <= -returns_floor_points
    F2 (with the aggressor)     fwd5_directional >= +returns_floor_points
    F3 (neither)                otherwise

Population: F1 40 (35 FLOW_DELTA, 5 LARGE_TRADE_FT), F2 23 (21, 2),
F3 239 (218, 21). Six episodes, both detection methods in every bucket:

    id 326  2026-08-21T12:32:49  GCZ6  FLOW_DELTA     BUY   F1  fwd5 -9.2  (floor 5)
    id 72   2026-08-03T13:53:57  NQU6  LARGE_TRADE_FT SELL  F1  fwd5 -82.25 (floor 30)
    id 170  2026-08-11T05:26:12  GCZ6  FLOW_DELTA     SELL  F2  fwd5 +15.1 (floor 5)
    id 177  2026-08-12T12:35:03  GCZ6  LARGE_TRADE_FT BUY   F2  fwd5 +13.1 (floor 5)
    id 196  2026-08-13T12:35:23  GCZ6  FLOW_DELTA     BUY   F3  fwd5 -4.6 (floor 5, short of it)
    id 77   2026-08-04T08:08:46  GCZ6  LARGE_TRADE_FT BUY   F3  fwd5 -0.9 (floor 5, near flat)

The buckets above are a SELECTION heuristic and are NOT the replay's expected
verdicts. They read the reference off ``close`` at ``date_trunc('minute', ts)``,
which is the close of the bar CONTAINING the event and therefore lands up to a
minute after it. That is fine for choosing six episodes that span the outcome
space; it is not available to a detector, which fixes its reference at the
moment the event arrives. Derive the expectations from the design, per episode,
and expect them to disagree with these buckets.

Which is why each episode also carries a ``reference``: the last stored print at
or before the event, which is what the runner holds in ``_close_price`` when the
event reaches it. ``public.trades`` has permanent RTH holes (AGENTS.md), so this
is a lookup that can come back empty and ``main`` refuses the capture when it
does. Measured 2026-08-25: all six resolve, five of them to a print inside 50 ms
of the event and the sixth (id 77) at 5.2 s, all six ``source='live'``.

The reference matters more than its size suggests. Against the previous bar's
close, the stand-in a bar-only fixture would otherwise have to use, the true
print differs by 5.7 points on id 326 and by 31.25 on id 72 — and id 72's own
``returns_floor_points`` is 30, so the stand-in alone would have moved it a full
bucket.

Bars still come from ``minute_bars`` only.

Usage (host, against the running stack):

    python scripts/extract_flow_absorption_fixture.py > tests/fixtures/flow_absorption_tape.json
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

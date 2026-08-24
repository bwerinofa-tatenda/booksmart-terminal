"""Extract the STOP_RUN_RECLAIM replay fixture from stored production tape.

Section 5.4 of the workspace plan makes the replayed fixture the load-bearing
asset of the episode layer: every detector ships with one, captured from real
tape rather than synthesised, and it is the red test. This script is how the
committed fixture was produced, kept so the capture can be audited and repeated
rather than taken on trust.

The four episodes were chosen by probing every SELL sweep that landed on a
tracked support (and every BUY sweep on a resistance) for the ingredients
section 5.6 names, then reading the minute-bar closes around each one. They give
both directions and all three verdicts:

    1714  GCZ6 2026-08-21 06:44  LONG   PROMOTED    reclaim held, DEFENDED_LEVEL BUY
    1720  GCZ6 2026-08-21 08:04  LONG   INVALIDATED never reclaimed, bled 4620 -> 4616
    1799  GCZ6 2026-08-24 09:53  LONG   EXPIRED     reclaimed, nothing confirmed it
    1745  GCZ6 2026-08-21 12:05  SHORT  PROMOTED    the mirror, DEFENDED_LEVEL SELL

One measurement decided the shape of the detector and is worth stating here,
because reading it off the tape is what refuted the obvious implementation.
Section 5.6 says the reclaim is price CLOSING back above the level. Taken as a
trade tick instead, every one of these episodes reclaims and then loses the
level again within milliseconds: price oscillates tick by tick across a level it
is testing, so a tick rule invalidates every candidate almost immediately. The
reclaim is therefore read off a completed minute bar, which is also how a trader
reads it.

Usage (host, against the running stack):

    python scripts/extract_stop_run_fixture.py > tests/fixtures/stop_run_reclaim_tape.json
"""

from __future__ import annotations

import json
import subprocess
import sys

# (sweep id, instrument, side of the sweep, level price, level role, expected verdict)
EPISODES = [
    (1714, "GCZ6", "SELL", 4620.0, "support", "PROMOTED"),
    (1720, "GCZ6", "SELL", 4620.0, "support", "INVALIDATED"),
    (1799, "GCZ6", "SELL", 4700.0, "support", "EXPIRED"),
    (1745, "GCZ6", "BUY", 4654.0, "resistance", "PROMOTED"),
]

# How much tape to carry around each sweep. Wide enough that the confirmation
# deadline and the reclaim window both close inside the captured window, so a
# replay never runs off the end of its own fixture and reads that as an expiry.
BEFORE = "10 minutes"
AFTER = "20 minutes"

# Only the band around the level is captured. The book publishes markers across
# the whole depth, and a fixture carrying all of them would be mostly noise the
# detector filters out anyway.
BAND = 2.0

QUERY = """
SELECT json_build_object(
  'sweep', (SELECT json_build_object(
      'at', s.timestamp, 'price_level', s.price_level, 'volume', s.volume,
      'side', s.side, 'detection_method', s.detection_method,
      'displacement_ticks', s.displacement_ticks, 'outcome', s.outcome)
    FROM public.sweep_events s WHERE s.id = {sid}),
  'level', (SELECT json_build_object(
      'at', k.timestamp, 'price', k.price_zone, 'role', k.role,
      'zone_width_ticks', k.zone_width_ticks, 'max_volume', k.max_volume,
      'persistence_pct', k.persistence_pct, 'score', k.score)
    FROM public.liquidity_key_levels k
    WHERE k.instrument = '{instr}' AND k.role = '{role}'
      AND abs(k.price_zone - {lvl}) <= 0.5
      AND k.timestamp <= (SELECT timestamp FROM public.sweep_events WHERE id = {sid})
    ORDER BY k.timestamp DESC LIMIT 1),
  'regime', (SELECT json_build_object(
      'at', m.timestamp, 'instant', m.instant_regime, 'confirmed', m.flow_regime)
    FROM public.svi_metrics m
    WHERE m.instrument = '{instr}'
      AND m.timestamp <= (SELECT timestamp FROM public.sweep_events WHERE id = {sid})
    ORDER BY m.timestamp DESC LIMIT 1),
  'markers', COALESCE((SELECT json_agg(json_build_object(
      'at', d.timestamp, 'state', d.marker_state, 'price_level', d.price_level,
      'side', d.side, 'volume_delta', d.volume_delta,
      'at_key_level', d.at_key_level) ORDER BY d.timestamp)
    FROM public.liquidity_dynamics d
    WHERE d.instrument = '{instr}' AND d.marker_state IS NOT NULL
      AND abs(d.price_level - {lvl}) <= {band}
      AND d.timestamp BETWEEN (SELECT timestamp FROM public.sweep_events WHERE id = {sid}) - INTERVAL '{before}'
                          AND (SELECT timestamp FROM public.sweep_events WHERE id = {sid}) + INTERVAL '{after}'),
    '[]'::json),
  'absorptions', COALESCE((SELECT json_agg(json_build_object(
      'at', a.timestamp, 'price_level', a.price_level, 'volume', a.volume,
      'side', a.side, 'outcome', a.outcome, 'absorbing_side', a.absorbing_side,
      'aggressor_side', a.aggressor_side) ORDER BY a.timestamp)
    FROM public.absorption_events a
    WHERE a.instrument = '{instr}' AND abs(a.price_level - {lvl}) <= {band}
      AND a.timestamp BETWEEN (SELECT timestamp FROM public.sweep_events WHERE id = {sid}) - INTERVAL '{before}'
                          AND (SELECT timestamp FROM public.sweep_events WHERE id = {sid}) + INTERVAL '{after}'),
    '[]'::json),
  'bars', COALESCE((SELECT json_agg(json_build_object(
      'at', b.timestamp, 'open', b.open, 'high', b.high, 'low', b.low,
      'close', b.close, 'volume', b.volume) ORDER BY b.timestamp)
    FROM public.minute_bars b
    WHERE b.instrument = '{instr}'
      AND b.timestamp BETWEEN (SELECT timestamp FROM public.sweep_events WHERE id = {sid}) - INTERVAL '{before}'
                          AND (SELECT timestamp FROM public.sweep_events WHERE id = {sid}) + INTERVAL '{after}'),
    '[]'::json)
);
"""


def fetch(sid: int, instr: str, lvl: float, role: str) -> dict:
    sql = QUERY.format(
        sid=sid, instr=instr, lvl=lvl, role=role, band=BAND, before=BEFORE, after=AFTER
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
        raise SystemExit(f"psql failed for sweep {sid}: {proc.stderr.strip()}")
    return json.loads(proc.stdout.strip())


def main() -> None:
    episodes = []
    for sid, instr, side, lvl, role, verdict in EPISODES:
        captured = fetch(sid, instr, lvl, role)
        if captured["sweep"] is None or captured["level"] is None:
            raise SystemExit(f"sweep {sid} lost its sweep or level row; re-probe before trusting this")
        episodes.append(
            {
                "name": f"{instr.lower()}-sweep-{sid}",
                "instrument": instr,
                "sweep_id": sid,
                "sweep_side": side,
                "level_price": lvl,
                "level_role": role,
                "expected_verdict": verdict,
                **captured,
            }
        )
    json.dump(
        {
            "source": "production timescaledb, public schema, captured 2026-08-24",
            "tables": [
                "sweep_events", "liquidity_key_levels", "svi_metrics",
                "liquidity_dynamics", "absorption_events", "minute_bars",
            ],
            "episodes": episodes,
        },
        sys.stdout,
        indent=2,
        sort_keys=False,
    )
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()

"""Extract the LEVEL_RESOLUTION replay fixture from stored production tape.

Companion to ``extract_stop_run_fixture.py``, same shape and invocation. Four
GCZ6 episodes: a large print attacking a tracked key level while the tape
trends, resolved inside 15 minutes by the level breaking, holding, or neither.
Only two GCZ6 trending windows exist in the last 14 days, so episode 3 is the
best available hold-shaped candidate rather than a clean R2. The fixture
carries every fact it has and assigns no verdict.

``role`` is pinned per episode and NOT derived by nearest timestamp:
``liquidity_key_levels`` flickers support/resistance about once a minute at the
exact price under test, so nearest-match picks the wrong side. Probe method,
candidate table and the R2 caveat: docs/p3-fixture-probe-loading.md.
Usage: python scripts/extract_level_resolution_fixture.py > tests/fixtures/level_resolution_tape.json
"""

from __future__ import annotations

import json
import subprocess
import sys

_GC_TICK = 0.10

# (name, instrument, opening side, opening at, opening price, opening
# volume, level price, level role)
EPISODES = [
    ("gcz6-levelres-r1-break-sell-support", "GCZ6", "SELL",
     "2026-08-21T06:42:29.686495+00:00", 4620.0, 45, 4620.0, "support"),
    ("gcz6-levelres-r1-break-buy-support", "GCZ6", "BUY",
     "2026-08-25T02:53:00.139679+00:00", 4680.3, 33, 4680.0, "support"),
    ("gcz6-levelres-r2-hold-sell-support", "GCZ6", "SELL",
     "2026-08-25T02:47:40.992354+00:00", 4690.0, 24, 4690.0, "support"),
    ("gcz6-levelres-r3-neither-buy-support", "GCZ6", "BUY",
     "2026-08-25T02:50:20.907468+00:00", 4692.0, 84, 4692.0, "support"),
]

# The resolution window is 15 minutes (section 5.6); 10 minutes of lead-in
# and 30 minutes of trail keep both the resolution and its aftermath inside
# the captured tape without carrying an hour of unrelated noise.
BEFORE = "10 minutes"
AFTER = "30 minutes"

QUERY = """
WITH lvl AS (
  SELECT price_zone, role, zone_width_ticks, persistence_pct, score, timestamp
  FROM public.liquidity_key_levels
  WHERE instrument = '{instr}' AND role = '{role}' AND abs(price_zone - {lvl}) <= 0.5
    AND timestamp <= '{open}'::timestamptz
  ORDER BY timestamp DESC LIMIT 1
)
SELECT json_build_object(
  'level', (SELECT json_build_object(
      'at', timestamp, 'price', price_zone, 'role', role, 'zone_width_ticks', zone_width_ticks,
      'persistence_pct', persistence_pct, 'score', score) FROM lvl),
  'regime', (SELECT json_build_object('at', m.timestamp, 'instant', m.instant_regime, 'confirmed', m.flow_regime)
    FROM public.svi_metrics m
    WHERE m.instrument = '{instr}' AND m.timestamp <= '{open}'::timestamptz
    ORDER BY m.timestamp DESC LIMIT 1),
  'sweeps', COALESCE((SELECT json_agg(json_build_object(
      'at', s.timestamp, 'price_level', s.price_level, 'side', s.side, 'outcome', s.outcome,
      'one_sided', s.one_sided, 'displacement_ticks', s.displacement_ticks) ORDER BY s.timestamp)
    FROM public.sweep_events s, lvl
    WHERE s.instrument = '{instr}' AND abs(s.price_level - lvl.price_zone) <= ({tick} * lvl.zone_width_ticks / 2.0)
      AND s.timestamp BETWEEN '{open}'::timestamptz - INTERVAL '{before}'
                           AND '{open}'::timestamptz + INTERVAL '{after}'),
    '[]'::json),
  'absorptions', COALESCE((SELECT json_agg(json_build_object(
      'at', a.timestamp, 'price_level', a.price_level, 'volume', a.volume, 'side', a.side,
      'outcome', a.outcome, 'absorbing_side', a.absorbing_side, 'aggressor_side', a.aggressor_side)
      ORDER BY a.timestamp)
    FROM public.absorption_events a, lvl
    WHERE a.instrument = '{instr}' AND abs(a.price_level - lvl.price_zone) <= ({tick} * lvl.zone_width_ticks / 2.0)
      AND a.timestamp BETWEEN '{open}'::timestamptz - INTERVAL '{before}'
                           AND '{open}'::timestamptz + INTERVAL '{after}'),
    '[]'::json),
  'markers', COALESCE((SELECT json_agg(json_build_object(
      'at', d.timestamp, 'state', d.marker_state, 'price_level', d.price_level, 'side', d.side)
      ORDER BY d.timestamp)
    FROM public.liquidity_dynamics d, lvl
    WHERE d.instrument = '{instr}' AND d.marker_state IS NOT NULL
      AND abs(d.price_level - lvl.price_zone) <= ({tick} * lvl.zone_width_ticks / 2.0)
      AND d.timestamp BETWEEN '{open}'::timestamptz - INTERVAL '{before}'
                           AND '{open}'::timestamptz + INTERVAL '{after}'),
    '[]'::json)
);
"""


def fetch(instr: str, open_at: str, lvl: float, role: str) -> dict:
    sql = QUERY.format(
        instr=instr, open=open_at, lvl=lvl, role=role, tick=_GC_TICK, before=BEFORE, after=AFTER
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
        raise SystemExit(f"psql failed for {instr} {open_at} level {lvl} {role}: {proc.stderr.strip()}")
    return json.loads(proc.stdout.strip())


def main() -> None:
    episodes = []
    for name, instr, side, open_at, open_price, open_vol, lvl, role in EPISODES:
        captured = fetch(instr, open_at, lvl, role)
        if captured["level"] is None:
            raise SystemExit(f"{name}: lost its level row; re-probe before trusting this")
        episodes.append(
            {
                "name": name,
                "instrument": instr,
                "opening_print": {
                    "at": open_at, "side": side, "price": open_price, "volume": open_vol,
                },
                "level_price": lvl,
                "level_role": role,
                **captured,
            }
        )
    json.dump(
        {
            "source": "production timescaledb, public schema, captured 2026-08-25",
            "tables": [
                "liquidity_key_levels", "svi_metrics", "sweep_events",
                "absorption_events", "liquidity_dynamics",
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

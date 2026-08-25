"""Extract the LEVEL_RESOLUTION replay fixture from stored production tape.

Section 5.4 makes the replayed fixture the load-bearing asset of the episode
layer (see `extract_stop_run_fixture.py`, the P2.3 precedent this script
copies the shape of). LEVEL_RESOLUTION is a large print attacking a tracked
key level while the tape trends, resolved within 15 minutes by the level
breaking (a `sweep_events` row with `outcome='BROKEN'`) or holding (two
defensive `liquidity_dynamics`/`absorption_events` signals) or neither.

**Probe reasoning (P3, 2026-08-25).** GC's `svi_metrics.flow_regime` is
TRENDING_LONG or TRENDING_SHORT on only 29 of roughly 3,000 rows in the
trailing 30 days, so the trending precondition alone rules out almost the
entire tape. Within the last 14 days there are exactly two GCZ6 trending
windows: 2026-08-21T06:35-06:42 (TRENDING_LONG) and 2026-08-25T02:06-02:56
(TRENDING_SHORT, in two sub-bursts). Every >=20-lot print inside a tracked
level's band during those two windows was checked against
`sweep_events`/`absorption_events`/`liquidity_dynamics` in the following 15
minutes. See `docs/p3-fixture-probe-loading.md` for the full candidate
table.

**A break was easy to find; a hold was not, and episode 3 does not cleanly
satisfy R2's letter.** Every sweep in both trending windows resolved BROKEN
and every absorption resolved REJECTED - zero exceptions across all thirteen
>=20-lot prints checked in-band across both windows - which is the same
pattern `docs/absorption-sweep-audit-2026-08-25.md` measured for GC generally
(break bands sit inside ordinary sub-minute noise). The one HOLD-shaped
candidate below (episode 3) has exactly ONE `DEFENDED_LEVEL` marker inside
its own 15-minute window (`02:47:54`, three seconds after the opening print),
not two - R2 as the task defines it needs two defensive signals in that
window and this candidate has one - and it also carries a REJECTED
`absorption_events` row at the same price three seconds after the opening
print, which points the other way. It is reported anyway because it is the
best-available hold-shaped candidate in a window where nothing else even
comes that close: no other in-band opening print in either trending window
sits fewer than two BROKEN sweeps away from R2. The fixture carries every
fact it has (including the ones past the 15-minute cutoff, useful only as
context); the verdict, including whether this counts as a genuine R2, is not
assigned here.

**Level role flickers at the exact level being tested and must be pinned
explicitly, not derived by nearest-timestamp.** `liquidity_key_levels` for
price 4620 alternates support/resistance roughly once a minute through
06:34-06:59 on 2026-08-21 as price crosses it repeatedly (support at
06:40:31.396014, persistence 0.0; resistance 4 seconds later at 06:40:35.740811,
persistence 0.970). The already-committed `stop_run_reclaim_tape.json`
resolved this exact level as support for this exact episode (sweep 1714), so
episode 1 below pins `role='support'` rather than taking the row nearest the
opening print, which would silently pick resistance instead.

Four episodes, all GCZ6 (options fixtures for GC only exist per repo
convention; this stays consistent):

    1  06:42:29  SELL  45@4620.0   support  break   (sweep 1714, BROKEN, -6.0t)
    2  02:53:00  BUY   33@4680.3   support  break   (BROKEN sweep 11m later, -6.5/-9.0t)
    3  02:47:40  SELL  24@4690.0   support  hold?   (1x DEFENDED_LEVEL, no break, but REJECTED absorption too - see below)
    4  02:50:20  BUY   84@4692.0   support  neither (1x ABSORPTION marker, no break)

Episodes 2-4 share the 2026-08-25 TRENDING_SHORT window and its price ladder
(4698 -> 4690 -> 4692 -> 4685 -> 4680, GC selling off through a chain of
support levels while getting bought). GC tick size is 0.10 (ProductSpec,
`products/gc.py`); the price band around each level is derived from its own
`zone_width_ticks` (20 for all four here, so +/-1.0 point) rather than a
fixed constant, per the task's own definition of the band.

Usage (host, against the running stack):

    python scripts/extract_level_resolution_fixture.py > tests/fixtures/level_resolution_tape.json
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

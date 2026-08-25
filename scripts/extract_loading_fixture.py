"""Extract the LOADING replay fixture from stored production tape.

Section 5.4 makes the replayed fixture the load-bearing asset of the episode
layer (see `extract_stop_run_fixture.py`, the P2.3 precedent this script copies
the shape of). LOADING has two modes: aggressive (a campaign of same-side large
prints) and passive (repeated held absorption at one level).

**Candidates are selected with the detector's own primitive.** An earlier pass
chain-clustered same-side prints within 120s of each other and 1.0 point of
price and called each chain a burst. That is far looser than the production
`MetaOrderClusterer` the detector actually runs (5s timeout, 2 ticks, blind to
the opposite side), and none of the three aggressive episodes it picked survived
replay: two resolved INVALIDATED on an interleaved opposite-side print that the
loose clustering had never looked at, and the third was suppressed outright
because its confirmed regime was DRIFT_SHORT rather than quiet. Selection is now
done by running the real clusterer over 21 days of GCZ6 tape, counting a burst
START (the side's open burst reading `prints == 1` after an observe) and
applying the planned lifecycle continuously. That produced 186 episodes: 81
PROMOTED, 70 INVALIDATED, 35 EXPIRED. The five windows below were then each
replayed in isolation, because an episode replayed on its own begins at the
window's first print rather than at the timestamp that made it interesting in
the continuous run, and a lead-in print can open an earlier episode that
consumes the anchor. Twenty-two of the 35 EXPIRED anchors are lost that way.

**The source filter is not optional.** `public.trades` mixes real tape
(`source='live'`) with `backfill_vp` rows synthesised to fill RTH gaps
(`docs/market-dynamics-ledger.md` and prior session memory both warn about
this). 1,725 of 2,115 large prints in an unfiltered 14-day GC dump - 82% - were
synthetic, every one carrying a `vp:<epoch>:<price>:<side>` trade_id and a
to-the-second timestamp rather than the `{instrument}:{unix}:{seq}` shape real
ticks carry. Every query below filters `source='live'`.

**Passive mode is empty on GC**, so it is captured on ES. GC has only 19 HELD
absorptions with a non-null `absorbing_side` in the trailing 10 days, and none
pair up: the closest same-side, <=0.4pt, <=60min pair over 30 days is two rows
fired at one timestamp across two adjacent price buckets, which is a single
detection, not two absorptions. ES yields 17 genuine pairs over 14 days.

Each window asserts a SEQUENCE of outcomes, not a single episode. That is what
the detector really does: it resolves an episode and is immediately able to open
the next one, and several windows exercise that.

    l1  GCZ6  aggressive  suppressed on DRIFT_SHORT, then three PROMOTED
    l2  GCZ6  aggressive  INVALIDATED by an opposite burst, then suppressed
    l3  GCZ6  aggressive  EXPIRED at the campaign window, then PROMOTED
    l4  ESU6  passive     PROMOTED on a second held absorption in band
    l5  ESU6  passive     INVALIDATED by a BROKEN sweep in band

Regime freshness matters for the aggressive windows, so the fixture carries the
whole `svi_metrics` SERIES over the window plus the row in force at its start,
not one row held throughout. Capturing a single row is a fiction that changes
verdicts: l1's confirmed regime is DRIFT_SHORT at 19:42 and NEUTRAL by 19:45,
which is the difference between that window asserting nothing and asserting the
gate opening once the tape goes quiet. GCZ6's `svi_metrics` also has a real
35-hour hole (2026-08-19T01:15Z to 2026-08-20T12:00Z), so nothing in that span
is eligible.

Usage (host, against the running stack):

    python scripts/extract_loading_fixture.py > tests/fixtures/loading_tape.json
"""

from __future__ import annotations

import json
import subprocess
import sys

# (name, instrument, mode, side, anchor timestamp, anchor price). The anchor is
# the opening event of the sequence the window was chosen for; the window itself
# is what the replay asserts. Anchor price bands the absorption/sweep context.
EPISODES = [
    ("gcz6-loading-l1-gate-then-promote", "GCZ6", "aggressive", "SELL",
     "2026-08-24T19:42:13.533086+00:00", 4705.8),
    ("gcz6-loading-l2-invalidated", "GCZ6", "aggressive", "SELL",
     "2026-08-24T08:25:04.085716+00:00", 4695.0),
    ("gcz6-loading-l3-expired-then-promote", "GCZ6", "aggressive", "BUY",
     "2026-08-07T02:58:48.814672+00:00", 4309.8),
    ("esu6-loading-l4-passive-promoted", "ESU6", "passive", "SELL",
     "2026-08-20T18:28:39.581028+00:00", 7674.5),
    ("esu6-loading-l5-passive-invalidated", "ESU6", "passive", "SELL",
     "2026-08-17T15:17:06.777821+00:00", 7797.5),
]

# The campaign window is an hour (section 5.6). Ninety minutes after the anchor
# keeps a campaign and its resolution inside the tape; two minutes of lead-in
# gives the replay some context without handing it enough prints to open an
# episode ahead of the one the window was chosen for.
BEFORE = "2 minutes"
AFTER = "90 minutes"

# Generous band around the anchor for the absorption/sweep context arrays,
# matching the margin `extract_stop_run_fixture.py` uses for its marker band. It
# is deliberately WIDER than the detector's own 4-tick level identity band, so
# the replay gets the chance to reject an out-of-band row rather than being
# handed only rows that match. Large prints are not price-banded: an aggressive
# campaign drifts, so the window alone bounds that array.
BAND = 2.0

QUERY = """
SELECT json_build_object(
  'large_prints', COALESCE((SELECT json_agg(json_build_object(
      'at', t.ts, 'side', CASE WHEN t.side = 1 THEN 'BUY' WHEN t.side = 2 THEN 'SELL' ELSE 'UNKNOWN' END,
      'price', t.price, 'volume', t.volume) ORDER BY t.ts)
    FROM public.trades t
    WHERE t.instrument = '{instr}' AND t.volume >= 20 AND t.source = 'live'
      AND t.ts BETWEEN '{open}'::timestamptz - INTERVAL '{before}'
                    AND '{open}'::timestamptz + INTERVAL '{after}'),
    '[]'::json),
  'absorptions', COALESCE((SELECT json_agg(json_build_object(
      'at', a.timestamp, 'price_level', a.price_level, 'volume', a.volume, 'side', a.side,
      'outcome', a.outcome, 'absorbing_side', a.absorbing_side, 'aggressor_side', a.aggressor_side,
      'displacement_ticks', a.displacement_ticks, 'refill_ratio', a.refill_ratio) ORDER BY a.timestamp)
    FROM public.absorption_events a
    WHERE a.instrument = '{instr}' AND abs(a.price_level - {price}) <= {band}
      AND a.timestamp BETWEEN '{open}'::timestamptz - INTERVAL '{before}'
                           AND '{open}'::timestamptz + INTERVAL '{after}'),
    '[]'::json),
  'sweeps', COALESCE((SELECT json_agg(json_build_object(
      'at', s.timestamp, 'price_level', s.price_level, 'side', s.side, 'outcome', s.outcome,
      'one_sided', s.one_sided, 'displacement_ticks', s.displacement_ticks) ORDER BY s.timestamp)
    FROM public.sweep_events s
    WHERE s.instrument = '{instr}' AND abs(s.price_level - {price}) <= {band}
      AND s.timestamp BETWEEN '{open}'::timestamptz - INTERVAL '{before}'
                           AND '{open}'::timestamptz + INTERVAL '{after}'),
    '[]'::json),
  'regimes', COALESCE((SELECT json_agg(row_to_json(r) ORDER BY r.at) FROM (
      (SELECT m.timestamp AS at, m.instant_regime AS instant, m.flow_regime AS confirmed
         FROM public.svi_metrics m
        WHERE m.instrument = '{instr}'
          AND m.timestamp <= '{open}'::timestamptz - INTERVAL '{before}'
        ORDER BY m.timestamp DESC LIMIT 1)
      UNION ALL
      (SELECT m.timestamp AS at, m.instant_regime AS instant, m.flow_regime AS confirmed
         FROM public.svi_metrics m
        WHERE m.instrument = '{instr}'
          AND m.timestamp > '{open}'::timestamptz - INTERVAL '{before}'
          AND m.timestamp <= '{open}'::timestamptz + INTERVAL '{after}')
    ) r), '[]'::json)
);
"""


def fetch(instr: str, open_at: str, price: float) -> dict:
    sql = QUERY.format(instr=instr, open=open_at, price=price, band=BAND, before=BEFORE, after=AFTER)
    proc = subprocess.run(
        [
            "docker", "compose", "--env-file", ".env.prod", "-p", "booksmart",
            "exec", "-T", "timescaledb",
            "psql", "-U", "booksmart", "-d", "booksmart", "-t", "-A", "-c", sql,
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0:
        raise SystemExit(f"psql failed for {instr} {open_at}: {proc.stderr.strip()}")
    return json.loads(proc.stdout.strip())


def main() -> None:
    episodes = []
    for name, instr, mode, side, open_at, price in EPISODES:
        captured = fetch(instr, open_at, price)
        if mode == "aggressive" and not captured["large_prints"]:
            raise SystemExit(f"{name}: no large prints captured; re-probe before trusting this")
        if mode == "passive" and not captured["absorptions"]:
            raise SystemExit(f"{name}: no absorptions captured; re-probe before trusting this")
        if not captured["regimes"]:
            raise SystemExit(f"{name}: no regime rows captured; the quiet gate would be undefined")
        episodes.append(
            {
                "name": name,
                "instrument": instr,
                "mode": mode,
                "opening_side": side,
                "opening_at": open_at,
                **captured,
            }
        )
    json.dump(
        {
            "source": "production timescaledb, public schema, captured 2026-08-25",
            "tables": [
                "trades", "absorption_events", "sweep_events", "svi_metrics",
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

# Sweep and absorption emission audit, 2026-08-25

Operator prompt: an intuition that the sweep and absorption channels over-emit on ES and NQ and
that some emissions are questionable in general. Investigate the implementation and algorithms for
all products; downstream operations depend on these events. Investigation only; no code or config
was changed.

**Verdict: the intuition is right, but the defect is emission QUALITY, not raw rate.** Daily counts
are the same order of magnitude across the three products, so "ES emits far more than GC" is
refuted. What differs is what the events mean. A median ES "sweep" is balanced two-way flow
(volume-delta ratio 0.10, 19% one-sided) that drifted one point over 32 seconds: ambient churn at a
busy level, not a sweep. GC's sweep channel is healthy (91% one-sided, ratio 0.88, 8.5s bursts); its
questionable channel is REJECTED absorption. NQ sits between. The structural cause is shared: every
product's break band is deep inside ordinary sub-minute price noise, and sweep emission has no
one-sidedness gate.

All measurements below are over the last 10 days ending 2026-08-25 unless stated, from
`public.sweep_events` / `public.absorption_events` / `public.minute_bars` (note: these live in
`public`, not `booksmart_data`). Detector under audit:
`src/booksmart/indicators/absorption/detector.py` with per-product config in
`config/templates/{gc-default,es-draft,nq-draft}.yaml`.

## Probe 1: emission rate (prediction: over-emission shows ES/NQ at >2-3x GC daily)

```sql
SELECT 'sweep', left(instrument,2), "timestamp"::date, detection_method, count(*)
FROM public.sweep_events WHERE "timestamp" > now() - interval '10 days' GROUP BY 1,2,3,4
UNION ALL
SELECT 'absorption', left(instrument,2), "timestamp"::date, outcome, count(*)
FROM public.absorption_events WHERE "timestamp" > now() - interval '10 days' GROUP BY 1,2,3,4;
```

Daily totals (all event kinds): 08-24 ES 106 / GC 70 / NQ 62; 08-21 GC 95 / ES 35 / NQ 21;
08-20 ES 45 / NQ 20 / GC 10; 08-18 NQ 72 / ES 67 / GC 33. **Prediction refuted**: no stark
multiple; ES is most often highest but same order. 10-day sweep totals: ES 165, GC 159, NQ 131.
Duplicate persistence also ruled out: zero duplicate (instrument, timestamp, price, volume) rows.

## Probe 2: emission quality (the finding)

```sql
SELECT left(instrument,2), count(*),
  avg(CASE WHEN one_sided THEN 1 ELSE 0 END),
  percentile_cont(0.5) WITHIN GROUP (ORDER BY volume_delta_ratio),
  percentile_cont(0.5) WITHIN GROUP (ORDER BY abs(displacement_ticks)),
  percentile_cont(0.5) WITHIN GROUP (ORDER BY confirmation_window_s),
  percentile_cont(0.5) WITHIN GROUP (ORDER BY volume),
  percentile_cont(0.5) WITHIN GROUP (ORDER BY aggressor_trades)
FROM public.sweep_events WHERE "timestamp" > now() - interval '10 days' GROUP BY 1;
```

| prod | n | one-sided | med delta ratio | med disp (band) | med window | med vol | med trades |
|---|---|---|---|---|---|---|---|
| ES | 165 | **19%** | **0.10** | 4t (band 3t) | 31.9s | 645 | 457 |
| GC | 159 | 91% | 0.88 | 6.5t (band 5t) | 8.5s | 66 | 23 |
| NQ | 131 | 63% | 0.47 | 13t (band 12t) | 16.5s | 113 | 66 |

ES: 457 trades to reach 645 contracts is a 1.4-lot average over half a minute—ambient tape, not a
burst. Displacement medians are barely past the band on every product.

Absorption outcomes: ES HELD 105 / REJECTED 21; GC HELD 19 / **REJECTED 88**; NQ HELD 31 /
REJECTED 41. Median REJECTED displacement: GC 6.5t, NQ 13t—barely past band. `refill_ratio` is
NULL (book volume unavailable, gate passes by default) in 63-74% of HELD emissions, so the "level
refilled" half of HELD is unverified most of the time.

## Probe 3: noise floor (prediction: bands sit inside sub-minute noise)

```sql
SELECT left(instrument,2),
  percentile_cont(0.5) WITHIN GROUP (ORDER BY (high-low)/tick) FROM public.minute_bars
WHERE "timestamp" > now() - interval '7 days'
  AND ("timestamp" AT TIME ZONE 'America/New_York')::time BETWEEN '09:30' AND '16:00' GROUP BY 1;
```

Median RTH 1-minute range: ES 8t, GC 22t, NQ 50t (p25: 6t / 14t / 35t). Break bands: ES 3t, GC 5t,
NQ 12t. **Confirmed on all three**: even the QUIETEST quartile of minutes exceeds every break band,
and the confirmation window is 45s. Once a candidate opens, ordinary vibration alone crosses the
band, so resolution is dominated by break outcomes and HELD is nearly unreachable except in unusual
calm. GC's 88-vs-19 REJECTED-vs-HELD split is this: a 6t adverse wiggle inside a 22t-per-minute tape
is not evidence the level "pushed price back".

## Probe 4: burstiness and the adaptive floor

Sweeps within 5s of the prior sweep (same product): ES 38/165 (23%), NQ 44/131 (34%), GC 18/159
(11%). Cooldown is keyed per exact price level (`_cooldowns[price]`) and `_scan_impact` breaks every
open candidate on one mid move, so one push emits a burst across adjacent levels.

`threshold_used`: GC always exactly 50, NQ 100-109, ES median 523 / max 1510 against floors of
50/100/500. The adaptive floor (`mean + 2σ` over `_volume_history`) barely engages: the history is
fed every stale accumulator's total (any level touched by a few lots), which floods it with tiny
entries and pins the floor to the manual value. Effective selectivity is the static trigger alone.

## Root-cause chain (ES worst, mechanism shared)

1. **Promotion has no one-sidedness requirement** — `trigger_volume` alone opens a candidate
   (`_promote_if_triggered`). ES's thick book concentrates ambient two-way volume on few levels, so
   500 contracts at one level is routine churn (median ES RTH minute: 1,864 contracts across an
   8-tick range). GC's 50 at one level inside 45s genuinely requires a burst, which is why GC's
   emissions stay flow-backed.
2. **Break bands are noise thresholds at 45s scale** (Probe 3), so nearly every candidate breaks.
3. **Breaks emit sweeps regardless of sidedness**: a favourable break emits IMPACT whatever the
   delta ratio, and an adverse MIXED break also emits IMPACT ("legacy" branch, `_scan_impact`).
   `min_one_sided_ratio` (0.60) gates only REJECTED-vs-sweep classification and HELD. Chain 1+2+3 =
   ES's 81% mixed-flow sweeps.
4. **The RATIO sweep path is effectively dead**: 2 emissions in 10 days across all products. IMPACT
   is checked before RATIO in `on_trade`, the hold-to-break gap is 1-2 ticks, and RATIO is only
   evaluated on trades AT the candidate's own price, so IMPACT always preempts. The designed
   "one-sided flow overwhelmed the level" detector never speaks.

## Downstream blast radius

- `ai/context_engine.py:139-140, 292-300` ships the last 30 minutes of both event streams into
  specialist prompts and context.
- `signals/bias_tracker.py` `_eval_sweep` fires a mech-directive SWEEP trigger on ANY sweep near the
  trigger price—no `one_sided`, delta-ratio, or direction filter. Mixed-flow noise sweeps can fire
  live triggers. (`_eval_absorption` reads the liquidity-owned `absorption_at_levels` payload, a
  different producer, so it is less exposed.)
- `websocket` history/serializers surface both streams to the dashboard.

## Recommendations (not applied; detection semantics on the live path: operator decision)

1. **Gate sweep emission on one-sidedness** (reuse `min_one_sided_ratio` at `_emit_sweep`, or drop
   the mixed-flow legacy branch). Cheapest, directly removes the 81% ES noise class. Tradeoff: a
   genuine multi-party sweep with rotating aggressors could be missed; the data says that class is
   currently indistinguishable from churn anyway.
2. **Recalibrate break/hold bands from the measured 45s displacement distribution** (for example band at
   p80-p90 of ambient 45s movement) instead of ATR fractions—or make the band adaptive the way the
   volume trigger was meant to be. Without this, "BROKEN" stays the default outcome by construction.
3. **Fix `_volume_history` pollution** (append only accumulations above some fraction of the
   trigger) so the adaptive floor can engage.
4. **Cool a band of ticks, not one price**, to stop the 5-second bursts.
5. **Filter `_eval_sweep` on `one_sided` and side** so the mech path is protected even before the
   detector changes.
6. If RATIO should exist, check it before IMPACT and widen the hold-to-break gap; otherwise delete
   it as a dead path (decision-log entry either way).

## Ruled out

- Raw over-emission rate multiple on ES/NQ vs GC (Probe 1).
- Duplicate persistence (0 duplicate rows).
- Adaptive-trigger runaway (it barely engages; the defect is the opposite).
- A silently wrong config resolving (thresholds in emitted rows match each product's template:
  GC 50, NQ 100, ES 500 floors observed in `threshold_used`).

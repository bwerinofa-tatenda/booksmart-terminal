# Regime monitor and Axis R: measured, not broken, mis-anchored

Diagnosis 2026-08-06. Two operator reports ("the regime monitor is always balanced and quiet",
"Axis R has been dark for a while"). **Nothing was fixed** (project rule: no autonomous bug fixes).
Both are measurement-branch findings, so the probe and its numbers are recorded here in place of a
regression test.

## Retraction from the previous turn

I reported that ES and NQ resolve their draft templates but run a ladder byte-identical to GC's. That
was **wrong, and the fault was in my probe.** `load_template()` parses and returns; it is
`apply_template()` (`products/templates.py:480-481`) that overwrites the module dicts. The probe
called only the former, so it printed the module defaults three times, and the module defaults are
GC's numbers.

Corrected probe prints BEFORE/AFTER and a moved-window count, so an unchanged ladder can no longer be
misread as a pass:

```
GC  gc-default.yaml   windows MOVED by apply_template: 0 / 9   (template == module defaults, by design)
ES  es-draft.yaml     windows MOVED by apply_template: 9 / 9
NQ  nq-draft.yaml     windows MOVED by apply_template: 9 / 9
```

Each product runs its own ladder. NQ 5m drift is 35.0 against GC's 5.0.

## Probe

`scripts/calibrate_regime_cdf.py` is the tool that seeded the ladder, so it is the tool used to grade
it. It cannot grade ES/NQ on its own: it imports `PRICE_REGIME_THRESHOLDS` at module load, never
applies a template, and therefore gates validation with `validate_rungs = root == "GC"`. That gate is
deliberate and commented, **not a bug** — it is a coverage gap.

A scratch wrapper applies the running container's own template first, then lifts the gate on a copy in
`/tmp`. The repo script is unmodified. Run per product container:

```bash
docker compose -f docker-compose.yml --env-file .env.prod -p booksmart cp \
  scripts/calibrate_regime_cdf.py <svc>:/tmp/calib.py
docker compose ... exec -T -e CALIB_DAYS=30 <svc> python - < wrap_calib.py
```

**Prediction, stated before running:** the ladder was re-seeded 2026-07-28 (#129/D118) at TAPERED
anchors, drift p85@5m to p63@24h. So BALANCED near 85% at 5m is the DESIGN. A fault looks like
BALANCED materially above 85% at 5m, or a rung whose measured rank is far from its designed anchor.

## Measured: drift rung percentile rank vs its designed anchor

Positive means the rung sits ABOVE its design, i.e. quieter than specified.

| TF | anchor | GC (GCQ6, 30d) | GC (GCZ6, live) | ES (ESU6, 30d) | NQ (NQU6, 30d) |
|---|---|---|---|---|---|
| 5m | p85 | p91.3 **+6.3** | p89.8 **+4.8** | p89.5 +4.5 | p88.2 +3.2 |
| 10m | p82.3 | p89.7 **+7.4** | p86.9 +4.6 | p87.4 +5.1 | p85.7 +3.4 |
| 15m | p80.7 | p88.1 **+7.4** | p84.8 +4.1 | p87.5 +6.8 | p85.1 +4.4 |
| 30m | p78 | p86.0 **+8.0** | p81.0 +3.0 | p83.8 +5.8 | p81.2 +3.2 |
| 1h | p75.3 | p82.6 **+7.3** | p77.6 +2.3 | p80.9 +5.6 | p76.6 +1.3 |
| 4h | p70 | p78.9 **+8.9** | p70.7 +0.7 | p74.0 +4.0 | p72.0 +2.0 |
| 8h | p67.3 | p78.2 **+10.9** | p68.3 +1.0 | p69.3 +2.0 | p67.4 +0.1 |
| 12h | p65.7 | p80.8 **+15.1** | p66.7 +1.0 | p63.5 -2.2 | p69.2 +3.5 |
| 24h | p63 | p72.3 **+9.3** | p47.9 -15.1 | p51.1 -11.9 | p59.6 -3.4 |

## Measured: implied label frequency under each LIVE ladder

| TF | GC BALANCED | ES BALANCED | NQ BALANCED | GC QUIET |
|---|---|---|---|---|
| 5m | 90.8% | 88.3% | 88.0% | 92.5% |
| 10m | 89.3% | 86.5% | 85.5% | 91.5% |
| 15m | 87.7% | 86.8% | 85.0% | 90.8% |
| 30m | 85.7% | 83.1% | 81.1% | 87.2% |
| 1h | 82.4% | 80.3% | 76.5% | 86.5% |
| 24h | 72.2% | 50.9% | 59.6% | 83.0% |

(GC column is the GCQ6 30d run. On live GCZ6 the short windows read 89.4 / 86.5 / 84.5 / 80.7 / 77.4.)

## Verdict

**Not broken.** Every product resolves its own ladder, the classifiers run, labels are produced, and
the sanity invariants the tool checks (`anomalies: []`) all hold on all three roots.

The lower timeframes are quiet for two reasons that stack:

1. **The design says so.** The drift anchor is p85 at 5m. A 5m chip that reads BALANCED ~85% of the
   time is the specified behaviour, not a defect. Whether an 85%-constant chip is worth its panel row
   is a design question, and it is the operator's to answer.
2. **On top of that, GC sits above its own design at every rung** — +6 to +15 percentile points on
   GCQ6/30d, +3 to +5 on the live GCZ6 short windows. GC is measurably quieter than its own spec. ES
   is +4 to +7 on the short windows; NQ is the best calibrated, within ~4 points everywhere.

## The contract trap, hit live

The first GC run silently measured the **wrong contract**. `load_front_month_range` resolves ONE
volume-dominant contract across the whole window, and over 07-07..08-06 that is the retiring GCQ6,
whose bars stop at `2026-08-03T22:18Z`. The live product trades GCZ6.

Shortening the window to 10d resolves `GCZ6`, but GCZ6 holds only **4,735 minute bars (~3.3 days)**.
So on the live contract only the 5m..1h rungs have enough independent data. The GCZ6 12h/24h rows
above are built from massively overlapping windows over ~3 days — roughly three independent
observations — and must not be read as calibration evidence.

## Axis R

**Not broken. Every cell in the operator's screenshot is exactly what the code specifies.**

`axisRVerdict` (`frontend/src/features/flow/axisR.ts:35`) marks a timeframe low-signal ("·") when
`|delta| < AXIS_R_FLOORS[tf]`, and skips ("—") when `window_fill_pct < 0.5`. Against the screenshot:
5m |Δ|=3 vs floor 150; 10m 26 vs 200; 15m 90 vs 250; 30m 164 vs 300; 1h 369 vs 400; 4h 128 vs 800;
8h fill 30% so skipped. Seven of seven cells match the rule.

`AXIS_R_FLOORS` is **one flat set applied to three products** whose delta scales differ by ~4x.
Measured `|delta|` exceedance from `delta_metrics`, 30d, grouped by contract (never pooled):

| TF | floor | GCQ6 | GCZ6 | ESU6 | NQU6 |
|---|---|---|---|---|---|
| 5m | 150 | 4.96% | 10.5% | 31.9% | 19.2% |
| 10m | 200 | 5.30% | 13.6% | 36.1% | 22.1% |
| 15m | 250 | 5.10% | 14.3% | 35.9% | 21.4% |
| 30m | 300 | 7.68% | 21.8% | 39.9% | 27.2% |
| 1h | 400 | 9.13% | 19.1% | 41.9% | 30.1% |
| 4h | 800 | 9.56% | 26.3% | 38.2% | 24.0% |
| 8h | 800 | 19.5% | 35.3% | 45.9% | 37.8% |

The operator's GC deltas (3, 26, 90, 164, 369) sit near GCQ6's **median** (29, 45, 58, 83, 119). A
typical GC snapshot is all dots by construction, while the same floors admit 32-46% of ES rows.

`|delta|` p90 per contract, i.e. the floor that would yield a 10% hit rate:

```
GCQ6  5m 109  10m 151  15m 185  30m 269  1h 383  4h 786  8h 983
GCZ6  5m 154  10m 229  15m 292  30m 451  1h 540  4h 1235 8h 1638
ESU6  5m 404  10m 581  15m 700  30m 993  1h 1480 4h 3029 8h 4059
NQU6  5m 220  10m 326  15m 399  30m 557  1h 769  4h 1273 8h 1847
```

Second product-blind constant in the same function: `RETURNS_FLOOR = 2.0` points (`axisR.ts:27`). Two
points is a real move on GC and noise on NQ, whose 5m drift rung alone is 35 points.

## Docker: the watchdog has a blind spot

Found live while probing. `docker compose ps` returned **502 Bad Gateway** on the named pipe and
`docker version` timed out, but ten seconds later the auto-heal watchdog probed the same engine and
wrote `lastHealthyUtc`. Measured 10 probes at 3s: `1,0,0,0,0,0,0,0,0,0` — 9/10 ok, longest consecutive
failure run 1.

The engine **flaps**; it does not flatline. `docker_autoheal.ps1` requires `$Probes` (3) *consecutive*
failures `$ProbeIntervalSec` (20s) apart, so a single lucky probe resets the count and a flapping
engine is invisible to it while still breaking every `docker compose` call. All 8 services stayed
`running` throughout, consistent with the script's own note that the control plane dies and the data
plane does not.

Separately, `Get-ScheduledTaskInfo` reports `LastTaskResult 3221225786` (0xC000013A, process
terminated) on the last runs, with `DisallowStartIfOnBatteries=False`, `StopIfGoingOnBatteries=False`,
`ExecutionTimeLimit=PT72H`, on AC power at 100%. Not diagnosed. `wsl --shutdown` was NOT run.

## Open decisions for the operator

1. Regime: lower the drift/trend anchors so the short windows carry information, or accept that the
   5m chip is BALANCED ~85% by design? Separately, GC's rungs need a re-seed against GCZ6 once it has
   enough history (it has ~3.3 days).
2. Axis R: make `AXIS_R_FLOORS` and `RETURNS_FLOOR` product-scoped. p90 tables above are the input.
3. Whether the watchdog's confirmation guard should count failures in a window rather than
   consecutively, so a flapping engine is caught.

## RTH-only measurement (added after the operator asked for it)

RTH is **not defined in the repo** for the price path (`rth_only` exists only on the CBOE options
spec). Bounds used, and they are a judgement call: GC 08:20-13:30 ET (COMEX pit session), ES/NQ
09:30-16:00 ET (equity cash session), weekdays. The mask is applied to the RIGHT EDGE of each
matched-anchor sample, i.e. the observation time, because that is what the panel does.

**Prediction:** if the quiet is only a pooling artefact, RTH BALANCED falls well below the pooled
85-90%. If it stays near 85%, the anchors are the cause.

**5m BALANCED:**

| product | RTH | off-hours | pooled |
|---|---|---|---|
| GC | 84.1% | 92.8% | 90.8% |
| ES | 74.8% | 93.6% | 88.3% |
| NQ | 76.5% | 92.6% | 88.0% |

**The answer splits by product.** For ES/NQ the pooled figures were badly misleading: in session the
5m fires DRIFT or TREND ~25% of the time, and by 4h they are BALANCED only 45-50% and QUIET only
29-30%. Those are informative. For GC the filter barely moves the needle, so GC's short windows are
genuinely quiet in session too, consistent with GC's rungs sitting furthest above their design
anchors. Gold spreads activity across London and Asia, so the COMEX pit window is a weaker filter
than the equity cash session is for the indices.

**Axis R `|delta|` exceedance, RTH vs off-hours:**

| TF | floor | GCQ6 rth/off | GCZ6 rth/off | ESU6 rth/off | NQU6 rth/off |
|---|---|---|---|---|---|
| 5m | 150 | 7.2 / 4.0% | 16.3 / 9.0% | 66.6 / 24.0% | 40.7 / 12.7% |
| 15m | 250 | 8.2 / 3.7% | 18.5 / 13.0% | 67.6 / 28.6% | 41.9 / 15.2% |
| 1h | 400 | 16.8 / 5.7% | 45.5 / 12.4% | 62.3 / 37.2% | 48.0 / 24.6% |

The flat floor set is wrong for all three products **in opposite directions**: in session it admits
~2 of every 3 ES rows and only ~1 in 14 GC 5m rows. GCZ6's 4h/8h RTH figures (74.6% / 92.6%) come
from 6,602 RTH rows on a ~3-day-old contract and should not be used.

## NQ "MARKET CLOSED" while ES is open

**The badge does not read the market calendar.** `useMarketState` (`frontend/src/shell/
useMarketState.ts`) derives the whole tristate from the ARRIVAL of `KILLZONE_UPDATE` frames for the
active product: a frame newer than `STALE_AFTER_S` (90s) means open, a frame older than that means
closed, and no frame at all for `NO_FRAME_CAP_S` (40s) also means closed. "MARKET CLOSED" therefore
means "no killzone frame for this product", never "this product is shut".

Backend is correct for NQ. Measured in-container:

```
market_phase(now):  GC open   ES open   NQ open      (all three, extra_breaks 16:15-16:30 ET on ES/NQ)
ws_replay_state.json latest KILLZONE_UPDATE:
  GC 08:31:55Z LONDON open     ES 08:31:49Z LONDON open     NQ 08:32:03Z LONDON open
```

NQ was publishing a fresh `phase: "open"` frame seconds before the check. So the frames are produced
and not reaching the browser.

**Every container had restarted 25 minutes earlier** (`Up 25 minutes` on all 8 services) during the
Docker control-plane flap. A backend restart severs every open WS connection.

Ranked, and NOT yet distinguished (the deciding probe is browser-side: the `/ws/nq` socket's state in
devtools):

1. The tab's `/ws/nq` socket died with the restart and did not come back. `ConnectionManager` has
   exponential backoff, but it also has a terminal `unauthorized` state on close-before-open with
   **no retry** — an expired/rejected session JWT parks that product's socket permanently until a
   reload. Each product is a separate connection (`/ws/gc`, `/ws/es`, `/ws/nq` in `deploy/Caddyfile`),
   so one can be dead while another is fine.
2. Caddy holding a stale upstream IP for `booksmart-nq` after the recreate. Cannot be confirmed from
   logs: Caddy emitted **1 line in 500**, access logging is deliberately off in the Caddyfile, so the
   "no NQ errors" grep proves nothing.
3. A slow first load, which is the operator's own suspicion and is **confirmed as a real mechanism**:
   with no frame yet, `NO_FRAME_CAP_S` flips neutral to MARKET CLOSED after 40s, and
   `waitStartByProduct` is module-scoped so once a product has capped out, re-entering a section
   ADOPTS the expired epoch and stays closed rather than re-granting a neutral window.

(3) fully explains "sometimes ES and NQ show closed when they are open". It is by design, per the
hook's own comment, so that a never-served product surfaces MARKET CLOSED instead of hanging neutral.

## Not measured

- Which of the three NQ hypotheses above is the live one (needs browser devtools).
- Why the scheduled task reports 0xC000013A.
- Whether GCZ6's 3.3 days are representative enough to re-seed from.
- ES/NQ specialist-level degrade detail (the earlier diagnosis measured that for GC only; the root
  cause in `_select_regime` is code-level and product-independent).

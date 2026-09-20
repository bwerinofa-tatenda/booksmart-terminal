# Signal diagnosis, 2026-09-20: where the wrongness comes from

Operator ask, 2026-09-20: the signals are still mostly wrong. Pinpoint whether the fault is the
pipeline, the data analysis or the emission process. The aim is a win rate near 80% without
lowering the number of emissions. Token-efficient: Fable reasons, cheaper models measure.

## STATUS

**STATUS:** re-scoped by the operator on 2026-09-21 to the signals since the last major deploy.
Leg C is RUNNING. The full-population diagnosis below stands as context. No fix is started.
**LAST UPDATED:** 2026-09-21. Leg C dispatched; nothing from it is on disk yet.
**RUNNING:**
- Leg C, past-week forensic, an Opus leg reading the tree at `70195977`. Report path:
  `docs/signal-review/2026-09-20/past-week.md`; scripts `tasks/signal-diagnosis-2026-09-20/pastweek_*`.
  Scope: constructed signals with `generated_at >= 2026-09-14T16:35:00Z` (expected n = 30, ids 549
  to 590, 20 GC). Six items: what the deploy changed on the signal path, a per-signal table, loss
  mechanisms counted with ids beside the same counts for winners, the five T1-then-stop GC shorts
  and a breakeven-at-T1 measurement, the emission funnel per product per day, and EP emissions.
  Whether it left anything: `ls docs/signal-review/2026-09-20/past-week.md`.
**DONE:**
- Both legs returned, no agent left running. Leg A: `edge-decomposition.md`. Leg B:
  `feature-attribution.md`. Synthesis: `diagnosis.md`, same directory. Scripts and raw tables in
  `tasks/signal-diagnosis-2026-09-20/`. Ledger entry 8.63.
- Hypotheses: H1 confirmed and sharpened (no component beats a coin, the panel's side is 46.6%).
  H2 confirmed for NQ (fires against the prior hour on 64%; against-the-move tercile 29% T1-first).
  H3 ruled out as the driver (the adverse mirror beats the come-back 70% to 54%). H4 ruled out. H5
  ruled out as staleness, but 20 of 125 signals were born decided, which is a construction defect.
- Prior claim refuted for this window: the directive's inputs are not LLM output. 5,388 of 5,388
  findings since 09-01 are `provider='mech'` and `AI_SPECIALIST_ENABLED=false` on all three.
- Phase 0 record search. Prior classes that bear on this: 09-05 diagnosis classes D (the score
  restates the directive), G (the plan lives inside one hour of noise) and H (shorts lose in an up
  week); week-38 replay, 26.3% win rate, 23 of 38 stopped before T1, SHORT -$120.93 on 26 trades.
- Phase 1 probe, first number. `PYTHONPATH=src python scripts/score_week_signals.py --since
  2026-09-01T00:00:00Z`: 125 constructed, 67 EP. T1 before stop 51, stop first 74 (40.8%). Median
  MFE over 1440 minutes is 5 to 7 R and median MAE is 7 to 9 R on every product.
- Phase 2 premise. Image built 2026-09-14T16:34:44Z, containers created 16:34:57Z and restarted
  2026-09-19T05:08:48Z. So Monday 09-14 (20 of the week's 38) ran on the older image.
**NEXT:** when Leg C returns, write `docs/signal-review/2026-09-20/past-week-diagnosis.md`: the
past-week verdict in a table with a delta column against the full-population findings, then the
work order re-ranked for that window. The operator's pick from the work order still gates any fix.
Historical dispatch record follows; Legs A and B read the tree at `16dd6680`.
- Leg A, edge decomposition: `docs/signal-review/2026-09-20/edge-decomposition.md`. Scope: forward
  sign accuracy by horizon, random-walk expected hits against observed, stop distance in noise
  units, prior-trend alignment, what the tape did after each stop.
- Leg B, feature attribution: `docs/signal-review/2026-09-20/feature-attribution.md`. Scope: where
  the side comes from in code, which directive inputs each signal carried, hit rate by input value,
  and why ES and NQ emitted no constructed signal after Monday 09-14.
**DECIDED:**
- Operator ruling 2026-09-21: the question is the signals since the last major deployment, about a
  week back, and the full-population work is kept as context rather than discarded. The window is
  `generated_at >= 2026-09-14T16:35:00Z`, the first minute after the 16:34:44Z image build.
- Superseded by the line above as the headline population, kept as the comparison set: every
  constructed signal from 2026-09-01, split at the 09-14T16:35Z deploy.
- The null is a driftless random walk: a target at distance t with a stop at distance s is reached
  first with probability s / (s + t). A signal set has an edge only where it beats that.
**OPEN:**
- Whether 80% is reachable at the current ladder at all. At 1R stop and 2R target the no-edge rate
  is 33%, so 80% is a statement about geometry as much as about signal quality. Goes to the operator
  with the numbers.

## Hypotheses, ranked before testing

| # | Hypothesis | Prediction if true |
|---|---|---|
| H1 | The directive's side carries no directional information | Sign accuracy of the side is 48% to 52% at 15 to 240 minutes; observed hits equal the random-walk count within one standard error |
| H2 | The side is counter-trend by construction and there is no regime filter | Side is negatively correlated with the prior 60 and 240 minute return; losses concentrate where the prior move is large |
| H3 | The stop sits inside the noise, so a right call still loses | Stop distance is under one 60-minute sigma; a large share of stopped signals reach T1 or T2 afterwards |
| H4 | Re-emission multiplies one wrong call | Losses cluster in same-side runs; first-of-thesis and repeats differ |
| H5 | Entry is stale against the tape at emission | Entry differs from the emission-minute price by a material share of R; doubtful fills lose more |

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| 125 constructed signals since 09-01, 74 stop first | measured | `scripts/score_week_signals.py --since 2026-09-01T00:00:00Z` | 2026-09-20 |
| Running image built 2026-09-14T16:34:44Z | measured | `docker image inspect booksmart-booksmart --format '{{.Created}}'` | 2026-09-20 |
| Week 38: 10 of 38 net winners, SHORT 26 trades -$120.93 | measured | `tasks/signal-week-38-replay/README.md` | 2026-09-19 |

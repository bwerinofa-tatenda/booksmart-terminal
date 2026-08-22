# Why mech has never decided a signal

Diagnosis 2026-08-11. **Nothing was fixed** (project rule: no autonomous bug fixes, and a fix here
makes the system MORE active on the live emission path). This records the probes and their numbers so
the next session re-measures instead of re-arguing.

Supersedes one conclusion of `tasks/specialist-darkness-diagnosis-2026-08-06.md`. That document was
correct on its evidence and is still correct on most of it; the single claim that has since been
overturned is named in **What changed since 08-06** below.

## Verdict

**The reward-delta floors are calibrated to the p95 of the delta distribution, so by construction 95%
of timeframe windows produce no verdict.** The mechanical `cumulative_delta` classifier maps "no
verdict" to `BALANCED` with bias `NEUTRAL`. A NEUTRAL delta leg collapses the fusion flow vote, and a
coherent flow vote is the only door to a directional regime. So the directive is `NEUTRAL` / `WAIT`
on every cycle, and no signal is ever built from the mechanical path.

The LLM specialist did not have this problem because it received the same reward-check line as ONE
input among many and made its own STATE call from the raw per-timeframe deltas. The mechanical
classifier is strictly bound to the verdict line, so it inherits the p95 gate as an absolute.

This is a design defect in the collapse rule, not a crash, not a misconfiguration, and not a
regression in the floors. The floors are doing exactly what they were calibrated to do.

## The chain, each link measured

1. `docs/calibration-guide.md:114` defines the floor: "**Locks the reward delta floors := p95.**" So
   P(a given window clears its floor) is 0.05 by definition.
2. `prompt_builder._format_reward_check` emits a per-TF verdict only when the delta clears that floor.
3. `mech_dimensions.classify_cumulative_delta:407-409` maps "no verdict at all, and some timeframe was
   a complete read below the delta floor" to `BALANCED` / `NEUTRAL`.
4. `fusion.fuse_flow_vote:238-257` requires every present healthy flow leg to carry the SAME non-zero
   bias for `COHERENT`. A present-NEUTRAL leg collapses it to `INCONCLUSIVE`.
5. `mech_directive._select_regime:797` reaches a directional regime only via `CONTINUATION_UP/DOWN`
   (needs `COHERENT`) or the reversal gate. Otherwise `COILING` / `BALANCE`.
6. `BALANCE` maps to `bias=NEUTRAL` (`:663-668`), which forces `n=0` (`:671`) and `conviction=WAIT`
   (`:672`).

`classify_cumulative_delta`'s own docstring (`:387-390`) predicts link 4 in as many words: "a
present-NEUTRAL delta leg collapses the flow vote to INCONCLUSIVE". The consequence was written down;
the duty cycle it would run at was not.

## Measured

All queries against the production DB, approved by the operator. Note the shape, which the previously
recorded command got wrong in three places: the database is `booksmart`, `booksmart_data` is a
**schema**, signal fields live in a `payload` jsonb, and the time column is `generated_at`.

**Signals, all time.** 271 rows, providers `deepseek` and `openrouter` only. **Zero `mech`.** Newest
signal of any kind **2026-08-04**. No row has the provider field absent.

**Directives.** 1023 rows, 2026-07-19 to 2026-08-11. In `brief_mode=mech`, last 7 days: **337 rows,
337 NEUTRAL, 337 WAIT, `dimensions_aligned=0` on all 337.**

`dimensions_aligned=0` is NOT an independent finding: `:671` counts dims for the directive's own bias,
which is NEUTRAL, so 0 is definitional. The 08-06 document already ruled this out and was right.

**Rules fired.** 251 of 337 (74.5%) fired NO rule at all. This refutes, for this window, the recorded
belief that the WAIT rate is R3/R6 vetoing: three quarters of it is falling through to the BALANCE
default. Where a rule does fire it is R6 (61 of 86).

**Flow vote (the door), before vs during mech:**

| window | panels | `agreement=COHERENT` |
|---|---|---|
| LLM specialists, 07-19 to 08-05 | 728 | 26 (17 SHORT, 9 LONG) = 3.6% |
| mech dimensions, since 08-05 | 349 | **0** |

At the prior base rate, P(0 in 349) is about 3e-6.

**`cumulative_delta` bias, healthy (non-degraded) findings only:**

| era | directional | NEUTRAL |
|---|---|---|
| LLM | 336 / 623 = **53.9%** | 287 |
| mech | 6 / 230 = **2.6%** | 224 |

`svi` over the same split is 19.1% then 21.1% directional, so SVI is fine and slightly better. The
collapse is one leg.

**`cumulative_delta` STATE:**

| era | BALANCED | TRENDING | DIVERGENT | UNREWARDED |
|---|---|---|---|---|
| LLM | 110 (17.7%) | **195** | 303 | 15 |
| mech | **218 (94.8%)** | **0** | 6 | 6 |

94.8% BALANCED against a p95 floor that predicts 95%. `TRENDING` has never occurred.

**Control, per instrument, mech era.** This is the dose-response test:

| instrument | 5m delta floor | BALANCED |
|---|---|---|
| ES | 1750 `[p95 rule; M]` | 78 / 78 = 100% |
| NQ | 600 `[p95 rule; M]` | 71 / 71 = 100% |
| GC | 200 | 69 / 81 = 85.2% |

The product with the lowest floor is the only one that ever escapes BALANCED. GC's floors match its
own measured p95 (`docs/es-calibration-plan.md:48`, the GC baseline table: 5m 221 / 10m 344 / 15m 431
/ 30m 619 / 1h 866 / 4h 1554 / 8h 1839 against configured 200 / 400 / 500 / 600 / 800 / 1600 / 1600),
so all three are p95 by design and none is misconfigured relative to its own calibration.

ES and NQ at exactly 0 of 78 and 0 of 71 is a weaker observation than it looks: at a 5% escape rate
P(0 in 78) is 0.018, so they may be additionally over-floored relative to their own tape, but that is
NOT established here and should not be reported as if it were.

## Ruled out

- **A classifier is crashing.** `621416b` (2026-08-05) added `classifier_error` as a distinct failure
  class precisely so a crash could not hide as `no_own_input`. **Zero `classifier_error` rows** across
  all six dimensions in both eras.
- **The pipeline is stalled.** 2094 mech finding rows since the flip, all three products.
- **The floors regressed.** They match the calibration doc and the measured GC p95.
- **`dimensions_aligned=0` is a separate defect.** It is definitional downstream of NEUTRAL.
- **SVI starved the door.** SVI is marginally MORE directional under mech (21.1% vs 19.1%).

## What changed since 08-06

That document concluded mech was not a distinguishable regression, on P(0 non-WAIT in 82) = 0.054 at
n=82. That was sound at the time. At **n=337** the same test gives about 6e-6, and the flow-vote probe
localises it to one leg. The 08-06 verdict "they have never been directional" holds for the LLM era's
low rate; what is new is that the mechanical era's rate is not low, it is **zero**, and the mechanism
is now identified.

Its finding that `volume_profile` always DEFERs by construction is unchanged and is a SECOND dead
dimension, independent of this one.

## Candidate fixes, for the operator to rule on. None applied.

Each changes what the live system emits, so each needs the more-active flag before it ships.

1. **Separate the floors.** A p95 floor is right for "this delta is exceptional" and wrong for "this
   delta has a sign". Give the reward check a second, much lower significance floor (say p60 to p70)
   for the directional read, keeping p95 for the REWARDED/exceptional verdict. Largest change, and the
   most likely to be correct: it fixes the category error rather than tuning around it.
2. **Stop treating "no verdict" as balance.** Make `classify_cumulative_delta` return the majority
   delta sign when no timeframe clears the floor but the reads are complete, instead of BALANCED /
   NEUTRAL. Smallest diff. Weakens the spec's "never treat returns_points = n/a as flat-zero" guard,
   so it needs care that it does not manufacture direction from noise.
3. **Let a NEUTRAL leg abstain rather than veto.** Change `fuse_flow_vote` so a present-NEUTRAL leg
   does not collapse a coherent sibling. This contradicts the explicitly documented "all present legs
   must agree" doctrine, so it is a doctrine change, not a bug fix.
4. **Do nothing and revert to LLM briefs**, accepting that the mechanization sprint has not reached
   parity. Reversible in one env var.

Options 1 and 2 are testable offline before any deploy: replay the stored `staging_specialist_findings`
ctx through the classifier and count how many cycles would have produced a directional vote. That
measurement should come before the ruling, and it does not touch production.

### A neighbouring ruling already exists, and it is NOT any of the four above

`docs/tape-svi-sprint-2026-08-06.md:52` rules A, B and C: "take the bolded option in each row". Three
of those rows touch this surface, and all three are still unapplied in the tree:

- **A2**, "Keep `COHERENT` required for continuation?", ruled **(b) lower the bar to 'not
  INTERNAL_DISAGREE'**. This is the CONSUMER: `flow_agreement == "COHERENT"` at
  `mech_directive.py:824` and `:831`, the two continuation arms of `_select_regime`.
- **A3**, degraded SVI, ruled **(c) let SVI alone pass through in a degraded-but-usable state**.
- **A4**, `volume_profile`, ruled **(b) drop it from the six and re-weight**.

A2 is easy to mistake for option 3 above and it is not the same change. Option 3 rewrites the
producer, `fuse_flow_vote`'s "all present legs must agree" invariant, which feeds `dimensions_aligned`,
`alignment_score` and every consumer of the vote. A2 rewrites two lines in one consumer and leaves the
invariant standing. Option 3 is unruled; A2 is ruled.

**All three are now first-class Phase 10 items** in `docs/work-inventory.md` (operator, 2026-08-11;
D186), each with its own code sites, effort and sequencing. **The four options above are still
unruled**, and promoting A2 does not rule any of them.

**A2 alone cannot fix the symptom in this document.** `_select_regime` is "evaluated only when NO
WAIT-class rule fired" (`:812`), and R3 (`:531`) and R6 (`:568`) are WAIT-class and sit in front of it.
Lowering the continuation bar changes the outcome only for cycles that already survive R1 to R8. It is
worth applying on its own ruling, and it is not a substitute for ruling this one.

## The offline replay, run 2026-08-11 after the wedge was cleared

Replayed `fuse_flow_vote`'s doctrine over every stored panel of the last 7 days, reading `bias`,
`degraded` and `specialist_key` straight from `booksmart_data.staging_specialist_findings`, which
carries every input the vote reads. 411 panels: ES 136, GC 136, NQ 139. Two rules scored per panel,
the shipped one and "a present NEUTRAL leg abstains instead of vetoing" (option 3).

| Outcome | Shipped rule | Option 3 (NEUTRAL abstains) |
|---|---|---|
| WARMING (SVI absent or degraded) | 234 (56.9 %) | 234 (56.9 %) |
| INCONCLUSIVE | 173 (42.1 %) | 133 (32.4 %) |
| INTERNAL_DISAGREE | 4 (1.0 %) | 4 (1.0 %) |
| **COHERENT (a directional flow vote)** | **1 (0.24 %)** | **40 (9.7 %)** |

**The prediction this was run against was wrong in the way that matters.** I expected the binding
constraint to be the NEUTRAL veto, and option 3 does move the directional vote 40-fold, from 1 panel
in 411 to 40. But it is not the largest term. **The largest single bucket is WARMING at 56.9 %**, ES
93/136, GC 64/136, NQ 77/139, and **no version of options 1, 2, 3 or A2 touches a single one of those
panels**: they exit at `fusion.py:219-220` before any leg is read. Fixing the flow doctrine leaves
more than half the cycles exactly where they are.

**That makes A3 the highest-leverage ruled item on this surface**, not A2 and not option 3. A3 is
"let a degraded SVI pass through in a degraded-but-usable state", and WARMING is precisely the
degraded-SVI exit. A3 is also the one item sequenced behind T7/T11, because it is a workaround for a
degrade whose root cause is measured, so the sequencing is now carrying real weight rather than
caution.

⚠️ **This is a flow-vote rate, not a signal rate.** A directional flow vote still has to survive R1
through R8 and the regime cascade before anything is emitted, so 9.7 % is an upper bound on what
option 3 unlocks at this stage and not a prediction of emissions. The emitted-signal question below
stays open. The replay also scores the base doctrine only: `emerging_enabled` and
`emerging_counts_lone_leg` default False and were not modelled.

## The floor calibration, measured 2026-08-12

This answers the first "Not measured" item below, and it **refutes the premise of option 1**. Both
probes read `public.delta_metrics` over 30 days through
`docker compose -p booksmart exec -T timescaledb psql -U booksmart -d booksmart`, bucketed with
`time_bucket('5 minutes', timestamp)` and `last(delta, timestamp)` per bucket, so consecutive rows
are not the same rolling window resampled at the tracker's ~1.7 s cadence.

### 1. The floors are almost never cleared. The size of the gap is NOT established.

> ⚠️ **CORRECTED 2026-08-12, same day, before anything was built on it.** This section first claimed
> "ES and NQ are over-floored against their own tape by two to four times". **Withdraw the multiples.**
> They compare quantities in different units, and the correction is large enough to flip the sign of
> the claim. What survives is the clear rate, which is unit-free and is the operationally important
> half. Detail in "The units error" below. Nothing downstream was built on the withdrawn version.

All three templates label the `delta` block `[p95 rule]`, but only GC's was measured on GC. The other
two say how they were derived: `interim ADV x8.5` (`config/templates/es-draft.yaml:127`) and
`interim ADV x3.1` (`config/templates/nq-draft.yaml:134`), both scaled off GC's 200, and both label
themselves `interim`.

| tf | ES cfg | ES p95 | over | NQ cfg | NQ p95 | over | GC cfg | GCZ6 p95 | over |
|---|---|---|---|---|---|---|---|---|---|
| 5m | 1750 | 560 | 3.1x | 600 | 272 | 2.2x | 200 | 168 | 1.2x |
| 10m | 3500 | 795 | 4.4x | 1250 | 403 | 3.1x | 400 | 234 | 1.7x |
| 15m | 4250 | 966 | 4.4x | 1500 | 499 | 3.0x | 500 | 301 | 1.7x |
| 30m | 5000 | 1318 | 3.8x | 1750 | 687 | 2.6x | 600 | 461 | 1.3x |
| 1h | 7000 | 1843 | 3.8x | 2500 | 955 | 2.6x | 800 | 605 | 1.3x |
| 4h | 13500 | 4663 | 2.9x | 5000 | 1683 | 3.0x | 1600 | 1027 | 1.6x |
| 8h | 13500 | 5467 | 2.5x | 5000 | 2159 | 2.3x | 1600 | 1624 | 1.0x |

n = 3398 (ESU6), 3498 (NQU6), 1255 (GCZ6), 2058 (GCQ6). The non-5m rows are overlapping windows
sampled every 5 minutes, so their effective n is far below that; the percentile is still the right
quantity here, because the question is what the classifier reads at a random instant.

#### The units error, and why the `over` column is withdrawn

`docs/work-inventory.md:44-48` is the control I failed to run: **the tick tape reaching Python carries
25 to 31 percent of the volume `minute_bars` reports for the same instrument and window** (GC 31.1 %,
NQ 28.0 %, ES 25.0 %, measured over 24 h). `delta_metrics` is computed from that received tape.

So the `over` column compares two different things. GC's 200 was locked from `delta_metrics`, which
puts it in **received-tape** units. ES and NQ then took that number and scaled it by an **exchange
volume** ADV ratio. The measured p95 in the table is received-tape. The comparison is not valid, and
the direction of the correction is not small:

- Gross ES's 560 up by 1/0.25 and you get 2240 against a configured 1750, which is **under**-floored.
- Gross it up by 1/sqrt(0.25) instead and you get 1120, which is 1.6x **over**.

Which is right depends on whether the delta under sampling is signal-dominated (scales linearly) or
noise-dominated (scales as the square root), and **that is not measured**. GC's row is not a control
for the same reason. Separately, the per-product loss differential makes the ADV ratio itself wrong:
ES/GC by exchange volume is 8.5, but by received tape it is 8.5 x (0.250/0.311) = 6.83, so the ES seed
should have been about 1366 rather than 1750 even on the seed's own logic. That is a 1.28x correction,
not a 3.1x one, so it explains part of the gap and not all of it.

**What survives without any assumption**: the clear rate below. It is measured on exactly the series
the classifier reads, so no tape-loss factor touches it. Section 2 also survives intact, because
"does the received-tape delta's sign predict anything" is a self-contained question.

**The share of 5m windows that actually clear the floor**, which is the number the classifier turns
into a verdict: ES **0.29 %**, NQ **0.69 %**, GCQ6 **0.83 %**, GCZ6 **3.11 %**. That is the mechanism
behind the dose response recorded above (GC 69/81 BALANCED, ES 78/78, NQ 71/71): GC clears its own
floor four to ten times more often than the other two, so GC is the only product where the branch is
sometimes reached at all. It is not that all three are "p95 by design"; two of them are p99.7.

### 2. No |delta| magnitude carries a directional read, so a lower floor recovers nothing

Option 1 assumes a lower floor admits a delta that "has a sign". Tested two ways, and it does not.

**Sign persistence**, adjacent non-overlapping 5m windows, by |delta| decile: flat at 41.6 % to
61.0 % across all ten deciles on all four instruments, with no trend in decile. The top decile is the
worst cell for GCQ6 (50.3 %) and at chance for NQU6 (52.5 %).

**Sign against forward price**, `sign(delta)` vs `sign(close(t+h) - close(t))` joined to
`minute_bars` filtered `source='live'`, top decile against the rest:

| instrument | group | n | +5m | +15m | +30m | +60m |
|---|---|---|---|---|---|---|
| ESU6 | top decile | 308 | 48.9 | 48.9 | 50.0 | 52.9 |
| ESU6 | deciles 1-9 | 2781 | 50.8 | 50.5 | 51.3 | 52.6 |
| GCQ6 | top decile | 127 | 51.6 | 49.6 | 42.2 | 45.5 |
| GCQ6 | deciles 1-9 | 1150 | 49.7 | 48.0 | 49.1 | 50.7 |
| GCZ6 | top decile | 116 | 51.3 | 49.5 | 48.2 | 45.7 |
| GCZ6 | deciles 1-9 | 1052 | 48.0 | 47.9 | 51.3 | 48.6 |
| NQU6 | top decile | 249 | 47.1 | 44.2 | 43.0 | 41.5 |
| NQU6 | deciles 1-9 | 2241 | 50.6 | 51.1 | 49.9 | 49.6 |

The top decile is **no better than deciles 1 to 9 in 13 of 16 cells**, and on NQ it degrades
monotonically with horizon. Across the 40-cell decile table the chance-survivor expectation at 2 SE
is about 1.8 cells; one was observed (NQU6 decile 6). That is the expectation, not a signal.

**Caveats, stated so the next session re-measures rather than re-argues.** This tests one leg in
isolation against close-to-close price; a leg can be uninformative alone and informative conditioned
on the other five, and that is not tested here. The price join keeps only minutes with a live bar,
about 42 % of the window, which biases toward periods when the feed was up. Thirty days only, and
GCQ6 is thin post-roll tape.

### What this rules out, and what it leaves

- **Option 1 should not ship as framed.** Dropping ES from p95 to p65 moves it from clearing the
  floor 0.29 % of the time to about 35 %, and every sign it then admits is a coin flip at every
  magnitude measured. That converts a silent BALANCED artifact into an active directional one, which
  is the direction the no-shadow-launch rule flags hardest.
- **Option 2 is refuted by the same numbers**, and more directly: it returns the majority delta sign
  precisely in the case where the measurement says the sign is noise.
- **Re-deriving the floors is already planned, and it is gated. Do not start it.** The lock step is
  written down in three places: `docs/calibration-guide.md:114` ("Locks the reward delta floors :=
  p95"), `docs/es-calibration-plan.md:225` ("Interim seed = x8.5 ADV ratio; lock = measured ES p95
  from `delta_metrics`") and `docs/nq-calibration-plan.md:209`. Only the seed half ever ran. The lock
  half is **T1-gated**: `docs/work-inventory.md:44-48` rules that "T1 gates T5 through T11 and any
  recalibration done before it is fitting to a moving input", which is exactly what the units error
  above demonstrates. The measurement in this section is the *input* to that step, recorded so it does
  not have to be re-run, not a licence to run the step.
- The separate question of whether the below-floor branch should assert BALANCED **or DEFER** is
  still open, and the measurement leans toward DEFER, since there is no directional content to
  assert in either direction. **Untested here:** whether an absent `cumulative_delta` leg lets
  `fuse_flow_vote` cohere where a present-NEUTRAL one vetoes. Read `fusion.py` before assuming it.

## Not measured

- Whether ES and NQ are over-floored relative to their own tape. **PARTLY measured 2026-08-12, above,
  and it stays open.** What is now measured and unit-free: the floors are cleared on 0.29 % (ES),
  0.69 % (NQ) and 3.11 % (GCZ6) of 5m windows. What is NOT established, and cannot be until T1: the
  size or even the sign of the gap between the configured floor and a correctly-scaled one, because
  the configured ES/NQ values are in exchange-volume units and every measurement available is in
  received-tape units at 25 to 31 percent.
- **New, and not previously on any list:** how |delta| scales with tape sampling, linearly or as the
  square root. One measurement, and it is what converts the clear rates into a floor. It can be done
  by resampling the received tape at a further known fraction and re-measuring p95, which needs no
  answer from T1 and could be done now if this becomes the blocker.
- Whether `options`, BALANCE on 27 of 27 in the 08-06 window, is structurally dead like
  `volume_profile`.
- What the emitted signal RATE would become under each candidate fix. This is the number that decides
  whether a fix is safe to ship, and it is exactly what the offline replay above would produce.
  **Partly answered 2026-08-11**: the flow-vote stage is measured above, the emission stage is not.
  ~~BLOCKED~~ The operator cleared the Docker wedge and the replay ran through
  `docker compose -p booksmart exec -T timescaledb psql`. **The host DSN route stays broken and it is
  not the wedge**: `docker port booksmart-timescaledb-1` returns nothing, so the running container
  publishes no ports at all, though `docker-compose.yml:197-198` declares `"5432:5432"`. The container
  was created 2026-07-27 and has only ever been restarted since, which is the recorded auto-heal drift
  (it restarts, it never recreates, so a `ports:` block added later never lands). Any tool reaching
  the DB over `localhost:5432` will fail until the stack is recreated, and `exec` is the working route
  meanwhile.

## Operational note, same session

At 12:39:49Z on 2026-08-11 the entire stack restarted: all eight containers show a fresh `StartedAt`
against a `Created` of 28 hours (products) and 2 weeks (timescale), and `RestartCount` is 0, so this
was the engine bringing them back rather than a restart-policy loop. The Docker API returned 500 on
`/version` and `/containers/{id}/json` while it happened. This matches the recorded wedge signature.
It is not the cause of anything above (the directive pattern is 6 days old and spans many restarts),
but it is a live-stack outage and the specialists' warm-up gates re-arm on every one.

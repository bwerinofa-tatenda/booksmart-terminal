# Weekly signal review, 2026-09-05

The first run of a review that repeats every weekend: score every signal the pipeline emitted
since the last signal-and-brief sprint, diagnose each one on four questions, then group the
failures by mechanism and put improvement options in front of the operator.

## STATUS

**STATUS:** DONE. All six criteria met, nothing running, nothing deployed. The next run is next
weekend, from this file as the template.
**LAST UPDATED:** 2026-09-05 11:45Z, at the close.
**DONE:**
- Recon (this file's §2): population, boundary, tape coverage, live lifecycle counts. `2aa86bea`.
- Four legs dispatched and logged in §6. `52aa0f85`.
- Prior-findings digest (Haiku leg) landed at `8ffb8b6d`; 31 findings, 4 DE rows. Its en dashes
  swept in `8cf289ac`.
- Dossier leg (Sonnet): `scripts/signal_review_dossiers.py` at `e6904d4f`, report and index at
  `264b4fe1`. 76 dossiers, every join measured. Keys: `signal_attempts.signal_id` and
  `signal_events.signal_id` hold `signals.signal_code`, join on `(signal_code, instrument)`.
- Pipeline reference (Sonnet): `7a11e8ac`. E2 does not exist; the mode split lives in
  `config/profiles/*.yaml` (GC `enforce`, ES and NQ `shadow`); `archetype_construction: enforce`
  is refused by code for every product.
- Scorer leg (Opus): red `b1a427ff`, module `065de57e`, script `3e4d7eb1`, headings `c29f3528`,
  report and scores `f26af2a1`. T1 first 23 of 45; LONG 56% against SHORT 44%; tier LOW 50%
  against MEDIUM 53%; EP named side first 73% at 60 min. 19 tape-versus-live disagreements.
- Orchestrator probes, results in §7 of this file: the 09-04 feed lag, the shadow-floor split,
  the null-ATR rows, the trigger-side and re-emission splits.
- `docs/signal-review/2026-09-05/diagnosis.md` §1 to §6 drafted, `e258adc5`: the week in numbers, what made the pipeline confident, ten failure classes A to J with
  counts, the 45-row class table, options O1 to O9, new against prior. Its numbers were
  re-measured off `dossier-index.md` and the database after a first draft carried five figures
  from memory (219/195/1,176 for the window's 207/183/1,111; net 2.25 on 25 rows for 22; nine
  TRANSITION_ALIGN rows for eight; GC 4378 to 4490 for 4380 to 4480; "every MODERATE row is
  MEDIUM" when 420 and 478 are LOW).
- First assembly dispatch FAILED, nothing on disk (§6). Brief rewritten, three legs re-dispatched.
- Capture leg (Opus) dispatched for the operator's second ask, §3.6 and C6.
- Ledger entries 8.40 to 8.44 written from the diagnosis (lag consequence and tracker, T3 not
  terminal, score restates conviction, re-emission split, plan inside hourly noise with the side
  split), `85cb8d53`. 8.45 (capture: beyond-T3 travel, the reachable levels, the ladders, the
  clamp), `dd9e1ade`.
- ES-and-EP leg reported: `per-signal-es.md` at `779fd880` (7 blocks), `per-emission.md` at
  `7c2dd9bb` (31 rows). Checked against §7 and `scores.md`: lag values and bursts agree; 459's
  T1 stamp differs between tape (13:41) and live (13:44:52) and both are kept, which is the class
  A disagreement §7.5 already lists. One fix of mine: 459's heading read `A` and now reads
  `A-PAST-T1`, matching the class table. The brief's claim that the block heading form passes
  `Google.Headings` was wrong; the leg wrapped its headings in a scoped Vale off/on comment, and
  the GC and NQ legs were told to do the same.
- GC leg reported: `per-signal-gc.md` at `feff8bc2` (18 blocks). Checked against §4 of the
  diagnosis, §7 and `scores.md`: outcomes, MFE/MAE, stop stamps, and the five lag rows agree. One
  fix of mine: the headings of 479, 480, 482 and 485 omitted class F while their own outcome
  lines describe the tape-versus-live disagreement; the four headings now carry F, matching the
  class table.
- NQ leg reported: `per-signal-nq.md` at `7263ff7a` (20 blocks). Checked against §4, §7 and
  `scores.md`: outcomes, MFE/MAE, stop stamps, the three lag rows and 488's unexplained T2
  disagreement agree. One fix of mine: two headings carried a class D the table does not, 442
  (no trigger recorded at all) and 486 (an SVI-regime trigger with no large trade); both now
  match the table, and 442's body no longer labels the no-trigger case as class D.
- Capture leg reported: `capture-report.md` at `485c4199`; module `6a509bfd` after the red
  `00712e68` and the prefactor `1b986ea5`; arms `14a924c2`; driver `d70a02be` and `34de061e`;
  page `1f799fdc` and `865e47c1`. 19 mutants killed at the seam; the M11 survivor earned two
  boundary arms. The two `file.py:line` answers were re-read in the working copy and hold:
  `mech_directive.py:1045` formats `f.primary_level:.1f`, so the level set is a float until the
  format call; `geometry.py:375` `_target_prices` takes no levels while `orchestrator.py:3760`
  passes `structural_levels` into the same `plan_trade_geometry` call; the clamp at
  `orchestrator.py:3822` is one-directional at `:3897`. C6 is met by `capture.md`.
- Capture folded into `diagnosis.md`, `06fc848d`: the files table, two §1 rows, class K in §3,
  the §4 footnote, a line under O6, O10 with its tradeoffs, and the §6 row.
- Gates after the last code landed: `PYTHONPATH=src python -m pytest tests/research tests/scripts
  -q` 447 passed; `python -m ruff check --no-cache src scripts tests` clean; `python
  scripts/vale_changed.py` 0 on every commit. `signal_capture` is imported by the script and its
  test only.
- **D506** in `docs/work-inventory.md`: the calls taken on the operator's behalf, the ruled-out
  readings, the gates, and what comes back to the operator.
- The three operator messages registered in `tasks/operator-rulings.md` under 2026-09-05, with
  their destinations.
- Close against §5: C1 `scores.md`; C2 `diagnosis.md` §4 with the three per-signal files; C3
  `per-emission.md`; C4 `diagnosis.md` §3 and §6; C5 `diagnosis.md` §5, O1 to O10; C6
  `capture.md`. All six met.
**NEXT:** none. Next weekend: copy this file's shape, set the boundary at the last deploy that
shipped signal or brief changes, run `scripts/score_week_signals.py` and
`scripts/score_week_capture.py` with `--since <boundary>`, and dispatch the legs per §6.
**DECIDED:**
- C2 is satisfied by `diagnosis.md` §4 (class per signal) plus the three per-signal files,
  which hold the four-question blocks; the diagnosis file points at them rather than inlining 45
  blocks it would then have to keep in step.
- The assembly brief (rev 2) reads `dossier-index.md`, `scores.md` and §7, and opens a dossier
  JSON only for its payload block with `limit: 120`. Rev 1 sent each leg to read whole dossiers
  of 600 to 900 lines, which is what thrashed the GC leg; the JSON is a record, the index is the
  instrument.
- The capture measurement goes to Opus, not Sonnet: it is race arithmetic with a convention to
  hold (MFE before the stop, same-bar pairs, SHORT mirrored), the same reason the scorer went
  there. It gets its own module, `research/signal_capture.py`, red first, mutation at the seam.
- The boundary is the batched deploy of `5f29deb4`, stamped `2026-09-01T21:15:03Z`
  (`tasks/deploy-batch-2026-09-01.md`). It is the last window that shipped signal and brief
  changes; the 2026-09-04 evening deploy (`17:48Z`) carried heatmap work and directive
  instrumentation, and no signal has been emitted since it. Assumption stated to the operator;
  correctable in one line.
- Both populations are reviewed: the 45 constructed signals (entry, stop, three targets) get the
  full four-question diagnosis; the 31 `EP` emissions (a side and a level, no geometry) get a
  tape-scored directional outcome and a per-row line, because the trader receives both.
- Outcome is measured on the tape, not read off the live record. The live tracker forgets active
  signals on a process recreate (P8 review finding M1) and the containers were recreated inside
  the window, so the tape is the authority and the live record is a cross-check whose
  disagreements are themselves findings.
- Model routing: Fable orchestrates and synthesises; the scorer goes to Opus because the race
  arithmetic is where a control arm was needed last time (`tasks/lessons.md`, 2026-09-04, wrong
  join inside a legitimate verdict); extraction and code-fact transcription go to Sonnet; the
  digest of prior findings goes to Haiku.
- No code change to the pipeline in this task. Options go to the operator with tradeoffs; the
  product of this task is text a human reads.
**OPEN:**
- The 09-04 feed lag (§7.1) is upstream of the bridge and identical on all three products. Its
  root cause is not this review's subject; what is, is that nothing between the bridge and the
  Telegram send reads the feed age.
- The re-emission split (§7.4, first signal of a thesis 32% against repeats 70%) is one week of
  data. Whether it holds on the prior weeks is a research question for the options, not settled
  here.
- The capture figures are one week. Three of the fourteen T3 payers (446, 469, 472) were stopped
  hours after T3, so a fourth rung on them is a race against a stop the plan never moved; whether
  the +11.35 R holds on the prior weeks is a research question, not settled here.

Both items the block carried before are closed: the 48 against 45 is three duplicate attempt
pairs, each `suppressed_duplicate` true then false (`030926NY4` NQ, `040926NY2` NQ, `040926NY5`
GC), with zero orphans; and `signal_events.signal_id` holds `signals.signal_code`, so the join is
`(signal_code, instrument)`.

## 1. The ask

Operator, 2026-09-05, verbatim in substance: consider only signals after the last major signal and
brief improvement sprint. For each signal, diagnose what went wrong, what was overestimated and
what was underestimated, what was considered in the decision, and what made the mech pipeline
confident. Deep diagnosis first, then explore improvements, which can be simplifications. Token
efficient: Sonnet and Haiku for the simpler legs. This is to be done every weekend.

Second ask, 2026-09-05 about 10:15Z, verbatim in substance: it is also important to record how
much of the move the signal captured beyond the last target, meaning how much is being left on
the table, and to know whether there was a way to get those targets at the time the signal was
generated. Method in §3.6, criterion C6.

## 2. Population, measured 2026-09-05

All queries through `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql`.

| fact | value |
| --- | --- |
| Boundary | `generated_at > '2026-09-01T21:15:03Z'` |
| `booksmart_data.signals` rows | **76**: GC 28, ES 19, NQ 29 |
| Constructed signals (code `DDMMYY<session>N`) | **45**: 16 on 09-02, 12 on 09-03, 17 on 09-04 |
| `EP` emissions (`payload.episode_emission = true`, no entry/stop/targets) | **31** |
| Tier of the 45 | LOW 30, MEDIUM 15 on the `confidence` column (scorer report §8.6). This row read LOW 27, MEDIUM 18 until the scorer landed; that count is not reproducible from any column and is kept here only so the diagnosis file's 30/15 is not read as a drift |
| Live status of the 45 (`payload.status`) | INVALIDATED 40, ACTIVE 5 |
| `signal_events` in window | STOP_HIT 40 events on 30 signals; TARGET_HIT T1 20/18, T2 14/13, T3 11/10 |
| `signal_attempts` in window | NO_SIGNAL 1176, EMITTED 48, SKIPPED 9, GATED 2 (`SCORE_BELOW_FLOOR`) |
| `staging_mech_directives` in window | 219 rows, all `brief_mode=mech`; 12 carry `inputs_json` (post the 09-04 17:48Z deploy) |
| Directive regime/bias | BALANCE or COILING / NEUTRAL / WAIT on 195 of 219; directional on 24 |
| `rules_fired` | `[]` 140, R6 alone 52, R3 alone 10, R3+R6 5, R5 4, R8 3, others 5 |
| `public.minute_bars` | `history` source only, contiguous per day for GCZ6/ESU6/NQU6, ends 2026-09-04 20:59Z |
| Stop source | `structure` on all 45 |
| Trigger grammar | `LARGE_TRADE:<side>:<n> + STACKING_AT_LEVEL:<p> + PULLING_AT_LEVEL:<p>` dominates; `SVI_REGIME:TRENDING_SHORT` on three NQ rows |

Two shapes visible before any scoring, both to be tested rather than assumed:

- **Clusters.** GC emitted five LONGs between 14:10 and 15:00 on 09-04 and five signals between
  02:10 and 03:40 on 09-02; NQ three SHORTs between 15:10 and 15:40 on 09-04. Every row in those
  clusters is INVALIDATED. Whether they are one thesis re-emitted at the 10-minute cadence, or
  independent decisions, is a question for the dossiers.
- **Net score at the floor.** `emission_decision.net` reads 2.25 on 20 of the 27 LOW rows.
  Re-measured off `dossier-index.md` once it existed: 2.25 on 22 of the 30 LOW rows, 4.0 on 9,
  eleven distinct values over the 45. The attempt and directive counts in the table above run to
  the query time; `diagnosis.md` bounds them at the last emission (09-04 17:10Z) and reads 207
  directives, 183 WAIT, 1,111 NO_SIGNAL, 47 EMITTED.

## 3. Method

### 3.1 Score (Opus leg)

`src/booksmart/research/signal_outcomes.py` holds the pure arithmetic; `scripts/score_week_signals.py`
reads the tables and prints. Both reuse `research/episode_outcomes.py` (`Bar`, `forward_window`,
`first_touch_race`, `t3_distance`) and the `PSQL`/`query`/`load` shape of `scripts/score_directives.py`.

For a constructed signal, from the first bar strictly after `generated_at`, fill assumed at the
printed entry with no slippage: which of stop and T1 the tape touched first (AMBIGUOUS when one
minute holds both), then whether T2 and T3 were touched before the stop, and MFE and MAE in R
(`R = |entry - stop|`) at 60 minutes, 240 minutes and to the end of the tape capped at 24 hours,
with `window_complete` false where the horizon runs past the stored tape.

For an `EP` emission, reference is the close of the bar containing `generated_at`; race
`reference +/- t3_distance(instrument)` at 60 and 240 minutes; MFE and MAE on the named side in
points and in T3 units.

Cross-check: the tape verdict against `signal_events` and `payload.status` / `targets[].hit`, every
disagreement listed.

### 3.2 Extract (Sonnet leg)

One JSON dossier per row under `docs/signal-review/2026-09-05/dossiers/` (untracked, regenerable)
joining the signal row, its attempt row with `decision_json` parsed, the directive in force, the
fusion panel and specialist findings of that cycle, the episodes and ledger gate decisions around
it, and its lifecycle events. An index table with the score components, the gate results, the
directive and the panel, one row per signal.

### 3.3 Reference (Sonnet leg)

`docs/signal-review/2026-09-05/pipeline-reference.md`: what each gate `B1`, `H1` to `H11` tests and
when it is SKIPPED; what feeds each component `E1`, `E3`, `E4`, `P1` to `P4`, `FRESH_FLOW`,
`UOA_CONFIRM`, `TRANSITION_ALIGN`; the net-to-tier mapping and the floor; the construction statuses;
the trigger grammar; the dedup and cooldown between successive signals; the `EP` path and its
0.32 threshold; what sets `INVALIDATED` and what a process recreate does to active signals. Facts
with `file:line` citations, no judgement.

### 3.4 Prior findings (Haiku leg)

`docs/signal-review/2026-09-05/prior-findings.md`: one row per finding from ledger 8.29 to 8.39,
the D504 rulings, D494, and the post-deploy measurements of 09-01, with the number, what was
applied or deferred, and what it predicts for this week. So the synthesis names what is new.

### 3.5 Diagnose (Fable, on the four artefacts)

Per constructed signal, the operator's four questions, answered from the dossier and the score:

1. **What went wrong, or right.** Tape verdict, the race, MFE and MAE in R, the live record's
   agreement.
2. **Overestimated and underestimated.** Which components carried `net` against what the tape did;
   stop distance against the realised adverse excursion; target distance against the realised
   favourable excursion.
3. **What was considered.** Trigger, findings in force, directive regime, bias and rules, gates
   passed, failed and skipped.
4. **What made the pipeline confident.** The components that summed to `net`, the tier assignment,
   the skips.

Then the synthesis: failure classes with counts, each checked against §3.4 so a rediscovery is
labelled as one. Then options, each tied to the class it addresses and the count behind it, with
the simplification named where one exists.

### 3.6 Capture beyond the last target (Opus, `research/signal_capture.py`)

The second ask, per constructed signal:

1. **MFE before the stop.** Best excursion on the signal side over the bars strictly after the
   generation bar, up to but excluding the first bar that touches the stop, or to `tape_end` when
   nothing does. Points, R, and units of hourly ATR where `atr_points` exists (37 of 45), with the
   stamp. The scorer's `excursion_r` is unconditional over the window, so this is a new function.
2. **Last target reached** before the stop, 0 to 3, so the plan captured 1, 2 or 3 R, or -1 when
   T1 was `STOP_FIRST`. Verdicts from `score_constructed`, not re-raced.
3. **Left on the table:** `beyond_r = mfe_before_stop_r - last_target_r`, plus the same figure
   off the unconditional 1440-minute MFE, labelled as what the tape offered regardless of the stop.
4. **Targets available at generation.** Four candidate families, each level on the signal side
   beyond entry raced against the stop with the scorer's own race: the `## KEY LEVELS & TRIGGERS`
   list in `payload.macro_brief` (present on all 45; VAH, POC, VAL, call and put walls, liquidity
   levels), the trigger's `STACKING_AT_LEVEL` and `PULLING_AT_LEVEL` price, ATR multiples 1, 1.5,
   2 and 3 where ATR exists, and the prior day's and prior cash session's high and low from
   `minute_bars` before `generated_at`.
5. **Ladders scored the way the mechanical one is** (R of the last rung reached, -1 if none):
   mechanical 1R/2R/3R; the nearest three key levels; mechanical plus a fourth rung at the nearest
   key level beyond T3; ATR 1/2/3. Total R over the 45 and rung hits per index, split by side.
6. **The code half of "was there a way":** the function that prints the key-level block and the
   function that builds the mechanical targets, as `file.py:line`, and whether the level set is
   machine-readable where the targets are built.

Deliverables: the module red-first with a mutation pass at the seam, `scripts/score_week_capture.py`,
`docs/signal-review/2026-09-05/capture.md` (generated) and `capture-report.md` (the leg report).

## 4. Completion criteria

- **C1.** Every one of the 76 rows has a tape verdict or an explicit UNSCORABLE reason, in
  `docs/signal-review/2026-09-05/scores.md`, reproducible by
  `PYTHONPATH=src python scripts/score_week_signals.py --since 2026-09-01T21:15:03Z`.
- **C2.** Every one of the 45 constructed signals has a dossier and a written answer to the four
  questions, in `docs/signal-review/2026-09-05/diagnosis.md`.
- **C3.** The 31 `EP` emissions have a cohort score and a per-row line in the same file.
- **C4.** A synthesis section with failure classes and counts, each marked new or prior.
- **C5.** An options section with tradeoffs, no code change applied.
- **C6.** Every one of the 45 constructed signals has a beyond-last-target figure (R, points, ATR
  units where ATR exists, and the whole-day reading) and a list of the levels available at
  generation that lay beyond the mechanical T3 with a race verdict each, in
  `docs/signal-review/2026-09-05/capture.md`, reproducible by
  `PYTHONPATH=src python scripts/score_week_capture.py --since 2026-09-01T21:15:03Z`; a ladder
  table comparing the mechanical ladder against the key-level and ATR ladders; the two
  `file.py:line` answers.
- **Gates.** `python -m pytest tests/research tests/scripts -q`; `python -m ruff check --no-cache
  src scripts tests`; `python scripts/vale_changed.py`; the mutation pass on the scorer per
  `pin-the-defect`, at the seam (the verdict), not the named line.

## 5. Where the record goes

Reports under `docs/signal-review/2026-09-05/`, tracked by a `.gitignore` negation added with this
file; dossier JSON untracked. Market facts to `docs/market-dynamics-ledger.md`. A `Dnnn` row for
any call taken on the operator's behalf. Rulings to `tasks/operator-rulings.md` in the turn given.

## 6. Dispatch log

Filled in the turn each leg is dispatched. Four facts per leg: report path, the commit the leg
reads, the scope it was given, the one command that shows whether it left anything behind.

All four dispatched 2026-09-05 in one turn, reading `2aa86bea`. Another session was committing on
the tree at the time (`08b0afd0` landed between two of this task's commands), so every leg commits
path-scoped and touches only files it creates.

| leg | model | report path | scope | left anything behind? |
| --- | --- | --- | --- | --- |
| scorer | Opus | `docs/signal-review/2026-09-05/scorer-report.md` | §3.1: `research/signal_outcomes.py` red-first, `scripts/score_week_signals.py`, `scores.md`, `scores.json`, the live-record cross-check, a mutation pass at the seam | `ls docs/signal-review/2026-09-05/scorer-report.md src/booksmart/research/signal_outcomes.py` |
| dossiers | Sonnet | `docs/signal-review/2026-09-05/dossier-report.md` | §3.2: `scripts/signal_review_dossiers.py`, 76 JSON dossiers, `dossier-index.md`, the 48-vs-45 discrepancy | `ls docs/signal-review/2026-09-05/dossier-report.md docs/signal-review/2026-09-05/dossiers` |
| reference | Sonnet | `docs/signal-review/2026-09-05/pipeline-reference.md` | §3.3: gates, components, tier and floor, construction, trigger grammar, cadence and dedup, the EP path, live tracking, persisted shape | `ls docs/signal-review/2026-09-05/pipeline-reference.md` |
| prior findings | Haiku | `docs/signal-review/2026-09-05/prior-findings.md` | §3.4: ledger 8.29 to 8.39, D504 rulings, D494, post-deploy measurements | `ls docs/signal-review/2026-09-05/prior-findings.md` |

Phase 2 assembly, three legs dispatched 2026-09-05 in one turn after `6b4d46f7`, all reading
that commit's artefacts and the brief in the session scratchpad (`assembly-brief.md`, whose
content is the template in §3.5 plus the class codes from §7). Each writes only its own file and
commits path-scoped.

| leg | model | report path | scope | left anything behind? |
| --- | --- | --- | --- | --- |
| assemble GC | Sonnet | `docs/signal-review/2026-09-05/per-signal-gc.md` | 18 constructed blocks: 414, 415, 416, 418, 420, 421, 422, 443, 463, 471, 473, 474, 478, 479, 480, 482, 485, 489 | `ls docs/signal-review/2026-09-05/per-signal-gc.md` |
| assemble NQ | Sonnet | `docs/signal-review/2026-09-05/per-signal-nq.md` | 20 constructed blocks: 424, 439, 440, 441, 442, 444, 445, 446, 447, 452, 461, 464, 465, 466, 468, 469, 472, 486, 487, 488 | `ls docs/signal-review/2026-09-05/per-signal-nq.md` |
| assemble ES and EP | Sonnet | `docs/signal-review/2026-09-05/per-signal-es.md`, `per-emission.md` | 7 constructed blocks (423, 425, 426, 427, 451, 459, 470) and the 31-row EP table across all products | `ls docs/signal-review/2026-09-05/per-signal-es.md docs/signal-review/2026-09-05/per-emission.md` |

**All three FAILED with nothing on disk, 2026-09-05 about 10:10Z.** NQ and ES-and-EP died on
the Sonnet session limit (reset 10:10Z). GC died of autocompact thrash, and the cause was the
brief: it sent the leg to read the dossier JSON per signal, and each dossier inlines the whole
macro brief, 600 to 900 lines, times 18. The `ls` commands above return nothing. Brief rewritten
as rev 2 (index and `scores.md` first; a dossier opened only for its payload block with
`limit: 120`; the degraded flag by a counting `Grep`), and the three legs re-dispatched at
about 10:30Z with the same report paths and scopes, reading the same `6b4d46f7` artefacts; HEAD
at dispatch `87059f3a`. The `ls` commands above still show whether they left anything behind.

The capture leg for the second ask was dispatched in the same turn:

| leg | model | report path | scope | left anything behind? |
| --- | --- | --- | --- | --- |
| capture | Opus | `docs/signal-review/2026-09-05/capture-report.md` | §3.6: `research/signal_capture.py` red-first, `scripts/score_week_capture.py`, `capture.md`, `capture.json`, the four candidate families, the four ladders, the two `file.py:line` answers, a mutation pass at the seam. Reads HEAD `87059f3a` and the brief in the session scratchpad (`capture-brief.md`) | `ls docs/signal-review/2026-09-05/capture-report.md src/booksmart/research/signal_capture.py` |

## 7. Orchestrator probes, 2026-09-05

Run after the four legs reported, all through the same `psql` route as §2. These are the facts
the diagnosis turns on that no leg was scoped to measure.

### 7.1 Feed lag at send

`public.system_metrics`, `component='bridge'`, `metric_name='feed_age_seconds'`. The value is the
same on GC, ES and NQ to within a few seconds at every bucket, so the lag is upstream of any
per-product handling. `feed.last_tick_age_seconds` read 0.1 to 0.5 s throughout, so the tick
stream never stopped; it ran behind. `bridge.nats_dropped_ticks` was 0.

Two episodes touch signals. 09-03 13:35 to 14:50: 78 to 496 s. 09-04 13:30 to 16:20: climbing
about 100 s every five minutes from 102 s to 3,451 s, then snapping to 53 s at 16:25 and climbing
again to 570 s by 18:00. The 21:00 to 23:00 values on all three days are the CME break and the
Friday close, not lag.

| signal | sent (UTC) | feed age at send | exchange close at send against the plan |
| --- | --- | --- | --- |
| 459 ES LONG | 09-03 13:40 | 298 s | past T1 (close 7720.25, T1 7719.75) |
| 461 NQ LONG | 09-03 13:50 | 340 s | between stop and T1 |
| 478 GC LONG | 09-04 14:10 | 1,010 s | between; entry 4471.3 also printed at 13:55 to 13:57 |
| 479 GC LONG | 09-04 14:20 | 1,181 s | past T1 (close 4478.7, entry 4463.6) |
| 480 GC LONG | 09-04 14:30 | 1,329 s | past T1 |
| 482 GC LONG | 09-04 14:40 | 1,530 s | **through the stop** (close 4475.6, stop 4479.8) |
| 485 GC LONG | 09-04 15:00 | 1,790 s | **through the stop** (close 4473.0, stop 4477.8) |
| 486 NQ SHORT | 09-04 15:10 | 1,984 s | past T1 (close 29520, entry 29570) |
| 487 NQ SHORT | 09-04 15:30 | 2,364 s | past T1 |
| 488 NQ SHORT | 09-04 15:40 | 2,485 s | past T1 |
| 489 GC LONG | 09-04 17:10 | 275 s | between (marginal, under five minutes) |

EP emissions on 09-04 afternoon carried the same lag between the confirming episode and the
send: 475 4 min, 476 11, 477 13, 481 24, 483 29, 484 28; 460 on 09-03 7 min. Every other signal
in the window was sent with the feed under 60 s behind.

### 7.2 Why the ATR was missing on the same rows

`payload.atr_points` and `stop_floor_ticks` are null on exactly 478, 479, 480, 482, 485, 486, 487
and 488, and present on 489 and on every 09-04 morning row. `geometry.py:246` sets
`staleness_s = 180.0` and `:281-282` returns `None` when the newest live bar is more than that
behind the wall clock. So under a lag past three minutes the ATR provider correctly reports the
tape as stale, and `geometry.py:432-438` then drops the volatility floor rather than the signal.
The stops that resulted: 482 and 485 at 18 ticks (1.8 points of gold), 487 at 17 ticks (4.25
NQ points), 479 at 28, 486 at 44, 488 at 41. GC's floor when the ATR is present ran 28 to 70
ticks in the window.

### 7.3 The shadow floor on ES and NQ

`decision_json.emit` is false with `SCORE_BELOW_FLOOR` on 23 of the 27 ES and NQ rows (423, 424,
425, 426, 427, 441, 442, 444, 445, 446, 447, 451, 452, 461, 464, 465, 466, 468, 469, 470, 472,
487, 488), all sent because those profiles run `emission_decision: shadow`. ES and NQ emitted
with `emit=true` on 439, 440, 459, 486. All 18 GC rows are `emit=true`; GC's enforce mode blocked
two attempts, 18795 and 18798 on 09-04 07:50 and 08:00, both at net 2.25.

Tape outcome by the flag, from `scores.md`:

| cohort | n | T1 first | T3 first |
| --- | --- | --- | --- |
| `emit=false` (sent under shadow) | 23 | 11 (48%) | 7 (30%) |
| `emit=true` | 22 | 12 (55%) | 7 (32%) |

### 7.4 Trigger side and re-emission

Trigger side against signal side, from the `trigger` column: same 20, opposite 23, no large
trade in the trigger 2 (442, 486). T1 first: same 9 of 20 (45%), opposite 12 of 23 (52%).

Re-emission, a same-instrument same-side constructed signal in the previous 60 minutes: 23 of 45
(415, 416, 420, 422, 426, 427, 440, 442, 445, 446, 459, 461, 465, 468, 469, 472, 473, 479, 480,
482, 485, 487, 488). T1 first: first-of-thesis 7 of 22 (32%), re-emission 16 of 23 (70%).

### 7.5 The 19 tape-versus-live disagreements, resolved

Eighteen are the feed lag: the live tracker reads the same delayed stream, so on 09-04 afternoon
it was checking each level against prints 17 to 52 minutes old. 478's `STOP_HIT` at 14:18:52
matches the 13:59 to 14:03 bars, which printed 4459.8 and lower before the signal existed; 488's
T2 at 15:48 on the tape was 45 minutes ahead of what the tracker was reading; 486 and 487 were
stopped within 30 s of being sent on prints from about 14:38 and 14:51. The one remaining row is
426: the 09-02 11:43 ES bar low is 7636.75, exactly T1, and `main.py:6476-6482` samples one
print per exchange second, so a single-print touch can pass between samples. Not lag (feed age
was 4 s).

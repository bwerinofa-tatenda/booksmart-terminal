# Weekly signal review, 2026-09-05

The first run of a review that repeats every weekend: score every signal the pipeline emitted
since the last signal-and-brief sprint, diagnose each one on four questions, then group the
failures by mechanism and put improvement options in front of the operator.

## STATUS

**STATUS:** IN PROGRESS, phase 1 (scoring and extraction) dispatched.
**LAST UPDATED:** 2026-09-05, first pass.
**DONE:**
- Recon (this file's §2): population, boundary, tape coverage, live lifecycle counts. `2aa86bea`.
- Four legs dispatched and logged in §6. `52aa0f85`.
- Prior-findings digest (Haiku leg) landed at `8ffb8b6d`; 31 findings, 4 DE rows. Its en dashes
  swept in the commit that carries this line.
**NEXT:** three legs still running (scorer, dossiers, reference); see §6. On resume: run the
four `ls` lines, read whichever reports exist, then re-dispatch only the legs whose report is
missing. When all three are in, write `docs/signal-review/2026-09-05/diagnosis.md` per §3.5.
**DECIDED:**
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
- 48 `EMITTED` attempt rows against 45 signal rows in the window. The dossier leg names the three.
- `signal_events.signal_id` did not join on `signals.id`; the scorer leg measures what it keys on.

## 1. The ask

Operator, 2026-09-05, verbatim in substance: consider only signals after the last major signal and
brief improvement sprint. For each signal, diagnose what went wrong, what was overestimated and
what was underestimated, what was considered in the decision, and what made the mech pipeline
confident. Deep diagnosis first, then explore improvements, which can be simplifications. Token
efficient: Sonnet and Haiku for the simpler legs. This is to be done every weekend.

## 2. Population, measured 2026-09-05

All queries through `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql`.

| fact | value |
| --- | --- |
| Boundary | `generated_at > '2026-09-01T21:15:03Z'` |
| `booksmart_data.signals` rows | **76**: GC 28, ES 19, NQ 29 |
| Constructed signals (code `DDMMYY<session>N`) | **45**: 16 on 09-02, 12 on 09-03, 17 on 09-04 |
| `EP` emissions (`payload.episode_emission = true`, no entry/stop/targets) | **31** |
| Tier of the 45 | LOW 27, MEDIUM 18 |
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

## 4. Completion criteria

- **C1.** Every one of the 76 rows has a tape verdict or an explicit UNSCORABLE reason, in
  `docs/signal-review/2026-09-05/scores.md`, reproducible by
  `PYTHONPATH=src python scripts/score_week_signals.py --since 2026-09-01T21:15:03Z`.
- **C2.** Every one of the 45 constructed signals has a dossier and a written answer to the four
  questions, in `docs/signal-review/2026-09-05/diagnosis.md`.
- **C3.** The 31 `EP` emissions have a cohort score and a per-row line in the same file.
- **C4.** A synthesis section with failure classes and counts, each marked new or prior.
- **C5.** An options section with tradeoffs, no code change applied.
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

# Episode instrumentation - the second half of P8 - plan of 2026-09-01

Parent: `tasks/signal-redesign-implementation-plan-2026-08-22.md`, P8 item 2, which this plan
closes the NEXT of. Companion evidence: `docs/emission-threshold-recommendation-2026-09-01.md`
and market-dynamics ledger entries 8.31, 8.32 and 8.33.

## Effort boundary

- **Planned at `max` (Fable), on the operator's switch of 2026-09-01.** No code was written at
  this tier; the probes behind 8.31 to 8.33 are scratchpad-only and this file is the deliverable.
- **Implemented at `high` (Opus), per the operator's instruction of 2026-09-01.** The
  implementing session PAUSES before its first edit and confirms the switch happened; a model
  claim is checked against the model line in context, not assumed from a planned switch.
- **One `xhigh` checkpoint, at EI-5**, inherited from the parent plan's own ruling: migration
  0042 plus two writes on the live emission path. `xhigh` is an operator checkpoint, not
  self-service. The implementer stops at the EI-5 boundary, reports EI-1 to EI-4 closed, and
  asks for the switch.
- **Routing inside implementation** (operator instruction of 2026-09-01: Sonnet and Haiku take
  the simple mechanical legs, the complex work stays on the strong model, and quality is never
  compromised for tokens): each EI item below carries a routing line. When unsure whether a leg
  is simple enough for Sonnet, it is not.

## STATUS

STATUS: PLANNED, not started. Awaiting the switch to `high` for implementation.
LAST UPDATED: 2026-09-01, planning session (Fable, max).

DONE:

| sha | what |
|---|---|
| - | scoping probes (`probe_scope_v1.py`, scratchpad): M1 normalisation, M2 per-verdict races. Read-only |
| - | ledger 8.33 appended (committed with this plan; sha in the commit that carries both) |

NEXT: implementing session, at `high`, starts EI-1. First command:
`docker logs booksmart-booksmart-1 --tail 200` piped to a file per the AGENTS.md logs rule, then
widen only after confirming the newest stamp is near now; filter `episodes.emission_check`.
EI-1 is perishable (log rotation eats it), so it precedes everything, including tests.

DECIDED: ED-1 to ED-8 below, plus the scope split in section 1. A resume applies these rather
than re-arguing them.

OPEN:

- Whether `invalidated_fraction`, if it falls, lands as a template field or a `LedgerConfig`
  default (EI-3a decision rule fires first; the landing spot is confirmed at implementation).
- Whether the episode seeder rebuilds ledger state from the DB or from tape replay. EI-1's one
  named disagreement hypothesis; resolved there, not here.

## 1. What this plan owns, and what it does not

Owned, in execution order:

1. **EI-1** - validate the replay against the live gate log. Perishable; runs first.
2. **EI-2** - promote the replay to a tracked instrument. Named by the parent plan's close as
   the first item this plan should carry.
3. **EI-3** - the calibration questions ledger 8.33 opened. Folded in by the operator's
   instruction of 2026-09-01 that items 1 and 2 of the reply "deserve more attention" and fold
   into the instrumentation plan.
4. **EI-4** - the unread-streams census. The parent plan's headroom argument: the ledger reads
   1 of 5 stored event streams and not the largest.
5. **EI-5** - migration 0042 and the two write paths: `observed` on `pattern_episodes` (DE-2's
   penetration primitives, DE-7's acceptance margin - the original P8 item 2 scope) and the
   gate-decision table. The `xhigh` checkpoint sits on this item alone.

NOT owned:

- The four config recommendation items (half-life 1800 to 3600, ES 0.88 to 0.40, the two
  holds). Measured, written up in the recommendation doc section 9, and the operator's to
  ratify. Nothing here blocks on them and nothing here applies them.
- Detector re-tuning. 8.33 finding C localises the Nasdaq inversion to CONFIRMED verdicts,
  which makes it a detector question. It gets its own evidence file and its own high-effort
  session once EI-5's `observed` column has accumulated tape; folding it here would put
  detector logic changes under an instrumentation heading.
- The emission threshold itself, and any change to what a human-facing emission says.

## 2. The finding that reshaped the scope

**The code is not missing its instrument.** `runner.py:742-765` already logs the whole gate
decision per side per cycle: `conviction`, `raw_conviction`, `threshold`, `conviction_met`,
`emit`, `enabled`, `reason`, `fresh_type`, and the exchange stamp `at` it was computed at.
"Add gate logging" would duplicate shipped code. The real gaps are three, and none of them is
a logging gap:

- **G1 - the record is not durable.** The decision line goes to structlog on container stdout,
  which `docker logs` rotates. The AGENTS.md logs trap applies in full: past the current file's
  length the capture silently returns only the rotated file. Every gate decision older than the
  rotation window is gone, on an armed emission path whose audit trail that line is. A fired
  emission does persist its conviction (`signals/episode_emission.py:97-98`); the 1,400-plus
  evaluations that decided "no" persist nowhere, and those are what calibration needs.
- **G2 - the research instrument is unvalidated.** Every number in ledgers 8.31 to 8.33 comes
  from a scratchpad replay that reconstructs the ledger's arithmetic from stored
  `pattern_episodes` rows. Nobody has ever compared one replayed conviction against the value
  the live runner computed at the same instant. If the reconstruction drops or reorders
  anything - a cycle boundary, a seeding-window subtlety - every measured distribution is wrong
  in an unknown direction, and nothing can currently find that out.
- **G3 - the stored row records that a gate was met, not by how much.** DE-7's structural
  blocker, stated at parent plan lines 5333-5347: a BREAK_ACCEPT row's `priors` carries
  `acceptance_min_closes: 2, acceptance_min_volume: 150` and its `transitions` the stamps, so
  every row satisfies the gate by construction and nothing separates a marginal acceptance from
  a decisive one. This is the same defect class `flow_absorption.py`'s own docstring names.

The order below is G2 first (perishable evidence), then the instrument, then the analyses it
enables, then the schema work. The risky item is last, and everything before it is read-only
and reversible.

## 3. Work items

### EI-1 - validate the replay against the live gate log

**What.** Join replayed gate evaluations against `episodes.emission_check` log lines on
(instrument, side, `at`), and compare `conviction` at the 4 decimal places the log rounds to.
The log is the ground truth the live runner actually computed; the replay is the instrument on
trial.

**Why first.** Rotation makes the evidence perishable, and every later item leans on the
replay's validity: EI-3's verdicts are computed with it, and EI-2 would otherwise promote an
unvalidated instrument into `scripts/`.

**Prediction, stated before running** (diagnose, measurement branch): every joined evaluation
agrees to 4 decimal places, because replay and runner execute the same arithmetic over the same
rows. Anything else refutes the replay as an instrument and stops EI-2 and EI-3 until the
divergence is explained.

**The one named disagreement hypothesis.** If divergence clusters just after process starts,
check what the episode seeder rebuilds ledger state from. Stored rows are written with the
seeding guard on (`store.py:34`), so if the seeder re-derives episodes from tape rather than
reading the DB, the live ledger can hold contributions the DB never saw. That would be a real
finding about the record, not a replay bug, and it changes what EI-5b's table means after
restarts. Do not pre-resolve this; measure it if and only if the join disagrees.

**How.** Capture per the AGENTS.md rule: `cmd /c "docker logs <c> > file 2>&1"` at
`--tail 200` first, newest stamp confirmed near now, then widen; all three product containers.
Parse the JSON lines, filter `episodes.emission_check`, join to a replay run over the same
window. Fifty-plus joined evaluations is a meaningful verdict; take whatever rotation left.

**Deliverable.** The verdict (counts joined, counts agreeing, max divergence) written into this
file's STATUS and, if it disagrees, a ledger entry - a disagreement is a market-record finding.

**Routing.** Opus at high builds the join once. The harness is subtle (timestamp identity,
container-to-product mapping, rotation edges); the RE-RUN later in EI-6 is mechanical and may
go to Sonnet.

### EI-2 - promote the replay to `scripts/replay_ledger.py`

**What.** One tracked module consolidating the scratchpad machinery: event reconstruction from
`public.pattern_episodes` (via the documented `docker compose exec timescaledb psql` route),
the gate replay under an explicit `LedgerConfig`, the T3 first-touch race, the run-level
clustering and binomial test, and a `main()` that prints the standard report (conviction
distribution per product, session reach, per-verdict races). Read-only against the DB by
construction: it issues SELECTs and writes nothing.

**What it is not.** The parameter sweeps and (threshold, half-life) planes stay ad hoc
consumers that import this module; tracking every study would freeze exploration into API.

**Why.** Three ledger entries and a recommendation doc currently rest on files in a session
temp directory that will be deleted. The 300-hour re-measure (EI-6) must run this instrument,
not a re-derivation of it. The parent plan's close names this as the first item here.

**Red before green.** `tests/research/test_replay_ledger.py`, committed red first (precedent:
`0d30a5cf` for `research/episode_population.py`). The load-bearing test feeds one synthetic
episode sequence to a real `BiasLedger` and to the replay and asserts identical conviction at
every evaluation stamp - EI-1's validation in miniature, and the pin that keeps replay and
`ledger.py` from drifting apart when either changes. Then `pin-the-defect`: mutate the replay's
decay term, confirm this test is what fails, revert.

**Verification.** `PYTHONPATH=src python -m pytest tests -q` and
`python -m ruff check --no-cache src scripts tests`, output shown.

**Routing.** Opus at high. The consolidation looks mechanical and is not: the probes carry
session-specific constants (ARMED_AT, window bounds) that must become arguments, and a wrong
default silently changes every future measurement.

### EI-3 - the calibration analyses

Read-only analysis off EI-2 plus stored rows. Run once now to pin the pipeline; verdicts wait
for the sample gate. **The gate: no change is recommended off fewer than 300 active tape hours
(current window 103), which is roughly three more trading weeks.** 8.33 is scoping evidence,
labelled suggestive on its own page; acting on it now would repeat the D464-to-8.31 cycle of
fitting on a sample the next fortnight refutes.

Each question carries its decision rule, so the re-measure session checks instead of
re-arguing:

- **EI-3a - `invalidated_fraction` (0.5, uncalibrated, on 83% to 91% of evaluations).** Re-race
  INVALIDATED episodes on the ledger's bet side at 300 hours. Rule: null again (p > 0.2 at both
  anchor and run level, 800-plus episodes) recommends cutting toward 0; predictive
  (run-level p < 0.05) recommends keeping or raising. Either way the recommendation goes to the
  operator - it is a config change on the live path, same lane as the section 9 items.
- **EI-3b - EXPIRED on gold (`_signed_weight` returns None by design; 8.33 measured 36%
  own-side, run-level p = 0.058).** Rule: run-level p < 0.05 at 300 hours earns a drafted
  `_signed_weight` branch behind the same evidence, handed to the operator with the draft;
  anything weaker closes the question and the doctrine stands. Nothing is coded before the
  gate fires.
- **EI-3c - normalisation (five of six product-sides inside a 1.29x band once divided by
  supply).** Rule: refit per-product p99s at 300 hours; if raw thresholds drift again by more
  than 15% while normalised values hold inside about 1.3x, a score normalised by supply earns a
  design round (an online supply estimator is real design work, and it is deliberately NOT
  designed here). If normalised values drift too, the idea dies cheaply.
- **EI-3d - why the S&P short side alone fails to stack** (largest supply, second-lowest p99).
  Three candidate mechanisms, each one query: sign alternation between consecutive
  contributions, a higher invalidated share, or one detector refiling on the same level.
  Whichever dominates names the owner (detector versus ledger) for a later session.

**Deliverable.** A ledger entry per settled question, and a decision list for the operator
where a rule fired. **Routing.** Queries and table extraction to Sonnet; verdict prose and
anything touching the decision rules stays on Opus.

### EI-4 - the unread-streams census

**What.** The ledger consumes `pattern_episodes` (14 rows per active hour, 78% contributing)
and nothing else. Four stored streams sit unread: `public.liquidity_dynamics` (114/hr),
`booksmart_data.uoa_alerts` (47/hr), `public.absorption_events` (2.7/hr),
`booksmart_data.signals` (0.84/hr). Question per stream: does it carry, or imply, a
direction-bearing verdict, and does its occurrence predict the same T3 first-touch race the
episodes were raced on? Method: EI-2's race harness, which is why this follows EI-2. Schema
first via `information_schema.columns` - the schema split is not derivable from a table's
subject (AGENTS.md), so ask the catalog every time.

**What it is not.** No mapping is designed and no weight is proposed. The parent plan says
mapping is a design question this plan owns; the plan's answer is that the design is earned by
evidence, so the census produces the evidence and stops. A stream that predicts becomes a
design item for the operator; a stream that does not is closed with its numbers.

**Deliverable.** One census table plus a race verdict per stream, in a ledger entry.
**Routing.** Schema census and row counts to Sonnet or Haiku; race interpretation on Opus.

### EI-5 - migration 0042 and the two write paths  ⛔ `xhigh` CHECKPOINT

**Stop here.** Report EI-1 to EI-4 closed, then ask the operator for the `xhigh` switch. This
is the parent plan's own ruling for this migration and it is the only item that touches the
live path.

**EI-5a - `observed` on `pattern_episodes`, and the detectors that fill it.**

- Migration 0042 adds `observed JSONB` (nullable; legacy rows stay NULL, which is honest -
  nothing was observed for them). One column, mirroring `priors`: 0040's locked decision makes
  common fields columns but rules that per-pattern vocabulary has nothing to make a column out
  of, and observations are per-pattern vocabulary exactly as phase names are.
- `EpisodeEvent` gains `observed: dict[str, object] = field(default_factory=dict)` next to
  `priors` (`events.py:66`); `episode_event_to_row_dict` (`core/models.py:768`) and
  `EpisodeLogModel` carry it through.
- **Capture rule:** for each gate the detector's verdict rests on, record the observed quantity
  the gate compared, named after its prior (`acceptance_min_volume` prior, `acceptance_volume`
  observed). Committed scope, in order: `break_accept.py` records the observed closes and
  volume at acceptance - the exact fields parent plan line 5354 says turn DE-7 from a study
  into a query - and `stop_run_reclaim.py` records the sweep's `abs(displacement_ticks)` at
  entry, DE-2's penetration primitive, recorded now so the fit is possible when its
  still-thin sample (17 rows) matures. The other three detectors are populated only where the
  observed value is already in scope at the resolve site; where it is not, note it in this file
  and leave the detector alone rather than rethreading state through a live detector for a fit
  nobody is blocked on.

**EI-5b - `public.ledger_gate_decisions`, the durable form of the line the runner already
emits.**

- Migration 0042 also creates it, 0040's shape verbatim: `id BIGSERIAL PRIMARY KEY`, then
  `at TIMESTAMPTZ NOT NULL`, `instrument TEXT NOT NULL`, `side TEXT NOT NULL`,
  `conviction DOUBLE PRECISION NOT NULL`, `raw_conviction DOUBLE PRECISION NOT NULL`,
  `threshold DOUBLE PRECISION NOT NULL`, `conviction_met BOOLEAN NOT NULL`,
  `emit BOOLEAN NOT NULL`, `enabled BOOLEAN NOT NULL`, `reason TEXT`, `fresh_type TEXT`,
  `created_at TIMESTAMPTZ`; index on `at`, lookup index on (instrument, side, at). Plain
  table, not a hypertable, for 0040's stated reason - the rate (about 14 rows per active hour)
  is nothing like `trades`.
- Write path mirrors `store.py`: a `record_gate_decision(decision, instrument, *,
  batch_writer)` seam guarded by `runtime_flags.SEEDING_ACTIVE`, called from `_flush_ledger`
  right after the existing log line, through the `self._batch_writer` the runner already holds
  (`runner.py:132`). The seeding guard is load-bearing: the seeder replays a bounded window on
  every restart, so an unguarded write would mint phantom decision rows per restart - the exact
  double-count `record_episode`'s docstring warns about, on the table whose point is audit.
- The call is a queue append. Blocking, retry and failure isolation already belong to the
  recorder: a failed flush surfaces as `recorder.batch_write_failed`, never as
  `episodes.ledger_failed`, and the ledger path is not slowed or widened.

**Why persist at all, when EI-1 validates the replay.** Two reasons the replay cannot cover.
The replay computes what the current config would decide, so the moment any threshold or
half-life moves - and section 9's items are pending - it stops being able to say what the live
system decided before the change; the table is the only durable audit trail for an armed
emission path's "no" decisions. And EI-1 itself is only repeatable while the log survives,
which it does not; after 0042, re-validation joins replay against the table instead of against
rotation-bounded logs.

**Red before green.** Failing test first, committed alone: gate decision in, row dict out,
seeding guard suppresses, `ledger_failed` untouched on a raising writer stub. Then the code;
then mutations per `pin-the-defect` (drop the guard, swap a column, misroute the failure path),
each applied, killed, reverted.

**Deploy ordering, inherited verbatim from 0040/0038:** the migration is safe to apply EARLY,
alone, ahead of the image - it creates things nothing yet writes. The code lands with the
image; `deploy.ps1` builds, migrates from the fresh image, then recreates, and that ordering is
the script's own and is not taken apart. Until the table exists, a writer-first deploy would
drop batches invisibly (`recorder.batch_write_failed`), which is why writer-first is forbidden.

**Routing.** Opus at high throughout; nothing in EI-5 is simple enough for Sonnet. Migration
boilerplate may be drafted by Sonnet but is reviewed line-against-0040 by Opus before commit.

### EI-6 - close the loop after the next deploy

Once 0042 and the writers are live: confirm rows are landing (one SELECT per product), re-run
EI-1's join against the table instead of the logs (mechanical now - Sonnet), and record the
result here. This is the completion proof for the whole plan, and it is also the first entry of
the standing audit trail.

## 4. Decisions locked (DECIDED)

- **ED-1** `observed` is one JSONB column mirroring `priors`, not per-detector columns.
  Per-pattern vocabulary, 0040's own carve-out; one migration covers every detector.
- **ED-2** Gate decisions are a new table, not columns on `pattern_episodes`. Different grain:
  per (instrument, side, cycle) versus per episode; forcing one onto the other fabricates a
  join that does not exist.
- **ED-3** Plain table in `public`, 0040's shape and its stated hypertable reasoning.
- **ED-4** The write goes through the recorder batch path via a `store.py`-style seam, guarded
  by `SEEDING_ACTIVE`. Never an inline DB call in `_flush_ledger`.
- **ED-5** Failure isolation stays where it is: recorder failures surface as
  `recorder.batch_write_failed` and must not be swallowed into `episodes.ledger_failed`.
- **ED-6** Migration applies early and alone; writers ship with the image; writer-first is
  forbidden. 0040's inherited rule, unchanged.
- **ED-7** The replay instrument is read-only against the DB, and the tracked surface is the
  instrument, not the studies.
- **ED-8** No calibration change is recommended under 300 active tape hours, and every
  recommendation that moves live config goes to the operator. The structlog line at
  `runner.py:746` stays as-is - the table duplicates it on purpose (the line is the
  no-DB-dependency record; the table is the durable one).

## 5. Completion criteria, stated before starting

1. EI-1 verdict recorded (joined count, agreement count, max divergence), in this file.
2. `scripts/replay_ledger.py` tracked, its red test committed first, mutation pass reported.
3. EI-3 pipeline run once end to end; decision rules and re-measure date recorded; no config
   change proposed before the 300-hour gate.
4. EI-4 census table and per-stream race verdicts in a ledger entry.
5. After the checkpoint: migration 0042 plus both writers, red-first, suite green
   (`PYTHONPATH=src python -m pytest tests -q`) and
   `python -m ruff check --no-cache src scripts tests` clean, output shown.
6. EI-6 loop closed post-deploy: rows confirmed in `ledger_gate_decisions`, `observed`
   populating on new BREAK_ACCEPT and STOP_RUN_RECLAIM rows, EI-1 re-join green against the
   table.
7. Progress logged in this STATUS block as it goes; each item committed path-scoped and pushed.

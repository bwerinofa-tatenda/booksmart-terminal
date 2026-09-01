# Review: episode instrumentation plan (tasks/episode-instrumentation-2026-09-01.md @ 821489ca)

```
STATUS: complete
LAST UPDATED: full report on disk (verdict, 6 majors, 7 minors, 23-item clean list, working notes)
DECIDED: verdict NEEDS-FIXES, 0 blockers / 6 majors / 7 minors
OPEN: nothing
```

**VERDICT: NEEDS-FIXES. 0 BLOCKER / 6 MAJOR / 7 MINOR.**

Reviewer: Fable at max, adversarial pass over six axes (factual, executability-at-high, design,
trace-to-request, risk, internal consistency). Subject read whole; parent P8 region, ledger
8.31-8.33 and recommendation section 9 taken as given inputs per the dispatch; every mechanism
claim checked against the file it cites. No blocker: nothing in the plan disarms, shadows or darks
anything, the xhigh checkpoint is present at the right item, red-before-green is specified where
behaviour changes, and ED-8's 300-hour gate is applied consistently. The majors are one refuted
hypothesis, one unsatisfiable ordering, one underspecified capture path whose own criterion
excludes its committed scope, one recommendation lane that runs into a constructor refusal, one
internal effort-routing contradiction, and one schema omission that defeats the table's stated
purpose at the first config change.

---

## MAJOR findings

### M1. EI-1's named disagreement hypothesis is refuted by the code it cites past, and the real
### restart mechanism is missing - it will fire in any joined window containing a restart

Plan :126-130: *"Stored rows are written with the seeding guard on (`store.py:34`), so if the
seeder re-derives episodes from tape rather than reading the DB, the live ledger can hold
contributions the DB never saw."* And OPEN :47-48 defers "whether the episode seeder rebuilds
ledger state from the DB or from tape replay" to EI-1.

Evidence, all in files the plan already cites:

- `runner.py:637-638`: `_record` returns early, whole, when `SEEDING_ACTIVE`. `_feed_ledger` is
  called only from `_record` (`runner.py:650`; the only other references at :632, :658, :685, :782
  are docstrings and the definition). So during seeding the ledger is fed NOTHING - the "seeder
  re-derives from tape into the ledger but not the DB" branch cannot happen.
- `runner.py:617-630`: the docstring records that exactly this split ("the store dropped the row
  while the other two consumers did not") existed once and was CLOSED by moving the gate to
  `_record` as a whole. The plan's hypothesis describes the fixed defect.
- `main.py:2507`: `BiasLedger(active_symbol, config=...)` is constructed bare; the class
  (`ledger.py:303-539`) has no seed/hydrate/restore method, and `.observe(` has exactly one call
  site (`runner.py:703`). So the answer to OPEN item 2 is NEITHER: nothing rebuilds ledger state.
  Cases live in memory and die with the process.

Consequence: after every restart the live ledger starts empty while the DB keeps the pre-restart
rows, so a continuous replay OVER-counts relative to live for roughly one decay horizon
(`half_life * log2(weight/epsilon)`, about 2.2 h for a 0.10-weight contribution at shipped
values, `ledger.py:295-301`). The direction is the opposite of the plan's hypothesis. This is not
an edge case: the 2026-08-31 arming deploy restarted all three products inside any plausible log
window, and EI-6's re-join (plan :299-302, completion criterion 6 at :335-337) runs against a
table whose FIRST rows are all post-deploy-restart, so the criterion as written fails on schedule.
(The residual live-holds-what-DB-lacks direction does exist, but via write failures:
`episodes.record_failed` at `runner.py:643-649` and recorder drops - not via the seeder.)

**Fix.** Answer OPEN item 2 in the plan (nothing rebuilds it; cite `runner.py:637`,
`main.py:2507`). Replace the hypothesis with the amnesia mechanism. Add the decision rule EI-1 and
EI-6 both need: exclude evaluations whose decay horizon straddles a process start (boot lines in
the same captured log give the stamps; horizon = `decay_half_life_s * log2(max_weight / epsilon)`,
about 7,780 s at shipped values), keep the 4-decimal prediction on the filtered join, and treat
excluded-window divergence as expected rather than as refuting the replay.

### M2. EI-1-before-EI-2 is unsatisfiable as written: the join needs a replay, and the only
### replay implementation lives in a session scratchpad the plan itself says will be deleted

Plan :10 ("the probes behind 8.31 to 8.33 are scratchpad-only"), :154-156 (EI-2: "files in a
session temp directory that will be deleted"), :35-38 and :54 (EI-1 runs first, "precedes
everything, including tests"), :132-135 (EI-1 How: "join to a replay run over the same window").
The implementing session is a different session (different model, per the effort boundary), so the
planning session's scratchpad is not available to it. EI-1 therefore has no replay instrument to
join with, while EI-2 - the item that creates the tracked instrument - is ordered after it, and
EI-2's own text says the module "consolidat[es] the scratchpad machinery" that no longer exists
for the implementer, while also demanding the 300-hour re-measure "run this instrument, not a
re-derivation of it" (:157-158). Some re-derivation is forced; the plan should say from what
(the two evidence docs specify the arithmetic) and in which order.

**Fix.** Split EI-1. EI-1a, the perishable half, stays first and is exactly the NEXT block's
capture command: pull all three containers' logs to files before anything else. EI-1b, the join,
runs after EI-2's `scripts/replay_ledger.py` exists (red test first, as EI-2 already specifies),
and EI-1b's verdict becomes EI-2's validation gate: EI-2 is not "done" until the join agrees on
the filtered set from M1. This preserves both stated rationales - rotation eats the logs, not the
join, and the promoted instrument is validated before EI-3 consumes it.

### M3. EI-5a's capture path is underspecified, and its own in-scope criterion excludes the one
### detector DE-7 needs

Plan :244-252: capture committed for `break_accept.py` ("records the observed closes and volume
at acceptance") and `stop_run_reclaim.py`; the other three detectors "are populated only where the
observed value is already in scope at the resolve site; where it is not... leave the detector
alone rather than rethreading state through a live detector."

Evidence:

- `break_accept.py:124-138`: `on_acceptance(self, *, at, side)` - the closes and volume are NOT
  in scope anywhere in the detector. They live on the inbound event
  (`ValueAreaAcceptanceEvent.consecutive_closes` / `.volume_outside`, `core/types.py:575-576`),
  and the runner's dispatch forwards only `at` and `side` (`runner.py:474`). Capturing them
  requires widening the handler signature and the runner dispatch - a small rethreading, but
  rethreading by the plan's own criterion, which as written would exclude break_accept, the exact
  item DE-7 is blocked on.
- `stop_run_reclaim.py:142-199`: `displacement_ticks` is in scope at `on_sweep` (entry, :150) but
  is not retained on `TrackedBreak` (:192-198), and the row is built at RESOLVE
  (`base.py:127-154`), so the value must ride the candidate.
- `base.py:36-62` and :127-154: `EpisodeCandidate` has no `observed` field and `resolve` builds
  `EpisodeEvent` from candidate fields only. The carry design is forced: a mutable
  `candidate.observed` dict, filled at whatever lifecycle point the value exists (entry for
  stop_run_reclaim, acceptance for break_accept), copied into the event at `resolve`. A
  resolve-site kwarg cannot work for stop_run_reclaim. The plan names `events.py`, `models.py`,
  the migration and the two detector files (:241-252) but never `base.py` or `runner.py:474`,
  which are the load-bearing edits.

**Fix.** State the carry design (observed rides `EpisodeCandidate`, copied at `resolve`) and the
full touch set: `episodes/base.py` (`EpisodeCandidate.observed`, `resolve` pass-through),
`episodes/events.py`, `core/models.py`, `episodes/detectors/break_accept.py` (`on_acceptance`
gains `closes`/`volume` parameters), `episodes/runner.py:470-475` (forward
`event.consecutive_closes` / `event.volume_outside`), `episodes/detectors/stop_run_reclaim.py`
(write `penetration_ticks` into `candidate.observed` at `on_sweep`), migration 0042. Restate the
criterion for the other three as: in scope at the detector's own call sites or already on the
event the runner holds; anything needing new producer-side state is out.

### M4. EI-3a's "cut toward 0" recommendation lane dead-ends in a constructor refusal, and the
### failure mode on the live mount is a three-product crash-loop

Plan :185-189: EI-3a's rule - "null again... recommends cutting toward 0... it is a config change
on the live path, same lane as the section 9 items." OPEN :44-46 asks only whether the value lands
as a template field or a `LedgerConfig` default.

Evidence: `ledger.py:119-126` refuses `invalidated_fraction` outside `(0, 1]`, and its own message
rules that "an invalidation that should count for nothing is EXPIRED's semantics, which is a
weight of None" - a `_signed_weight` code change, not a config value. And the D457 coupling check
(`ledger.py:159-173`) refuses any value where
`half_life * log2(min_weight * fraction / epsilon) < freshness_window_s`; at shipped values
(min weight 0.05, epsilon 0.005, freshness 900) the floor is ~0.141 at 1800 s half-life and ~0.119
at the pending 3600 s. So "near zero rather than 0.5" (8.33's honest value) is unreachable in the
config lane, full stop. Worse, the refusal fires at CONSTRUCTION on boot: a template edit below
the floor on the `config/` live bind mount, with the watchdog restarting processes, is the exact
crash-loop shape AGENTS.md documents for that mount.

**Fix.** EI-3a's decision rule names the floor and the two lanes: null-again recommends either
config-to-the-floor (state the computed floor for whatever half-life is then live) or a drafted
code change (None semantics, same handover shape as EI-3b), operator's choice either way. The
OPEN item gains the constraint so the 300-hour session does not rediscover it.

### M5. EI-5's routing line contradicts the plan's own xhigh checkpoint and the parent ruling it
### inherits

Plan :14-17: "One `xhigh` checkpoint, at EI-5... The implementer stops at the EI-5 boundary...
and asks for the switch." Plan :294-295: "**Routing.** Opus at high throughout; nothing in EI-5 is
simple enough for Sonnet." The parent ruling (parent plan :8306-8309, :8399-8400) puts an xhigh
checkpoint AT the migration; the switch the checkpoint grants is TO xhigh. As written, the
per-item routing tells the implementer to run the one item behind the checkpoint at high, which is
the tier the checkpoint exists to escalate past. The checkpoint's stop-and-ask mechanics would
probably catch this at the operator conversation, which is why this is not a blocker, but the plan
must not carry both sentences.

**Fix.** EI-5's routing line reads: Opus at `xhigh` throughout, post-checkpoint. The
Sonnet-drafts-migration-boilerplate clause survives only with review by Opus at xhigh.

### M6. `ledger_gate_decisions` records the decision but not the config it was decided under,
### which defeats the table's stated purpose at the first half-life change - and one is pending

Plan :257-264 (column list: `threshold` is the only config value carried) against :275-281, the
plan's own justification: "the moment any threshold or half-life moves - and section 9's items are
pending - it stops being able to say what the live system decided before the change; the table is
the only durable audit trail." A threshold move is visible per row (the column exists); a
half-life move is not, and `decay_half_life_s` changes every conviction value in the row with no
trace. Section 9 item 1 (1800 to 3600 on all three templates) is explicitly pending, so the first
weeks of this table's life straddle exactly that change. Dating it externally does not work here:
`config/` is a read-once-cached live bind mount, so per-container activation is the next process
start, not the file edit, and three containers can cross at three different times (AGENTS.md,
config/ mount trap). Any later re-join (EI-6's own completion criterion) must replay each row
under the config in force for THAT row, which the table cannot say.

**Fix.** One column: `half_life_s DOUBLE PRECISION NOT NULL`, read off `ledger.config` at write
time (it is already in hand in `_flush_ledger` via `self.ledger.config`). Optionally
`freshness_window_s` and `invalidated_fraction` on the same argument; half-life is the mandatory
one because its change is scheduled. This does mean the table is the log line plus one field;
ED-8's "duplicates it on purpose" sentence gains the one-word caveat.

---

## MINOR findings

### m1. The seeding-guard justification asserts a mechanism the current code forecloses one layer up

Plan :266-271: "an unguarded write would mint phantom decision rows per restart - the exact
double-count `record_episode`'s docstring warns about." As the code stands it would not:
`_record` is gated whole at `runner.py:637-638`, so during seeding `_ledger_pending` never fills
and `_flush_ledger` iterates nothing - no decision is computed, so no row could be minted, guard
or no guard. The guard is still right, for `store.py`'s own stated reason ("a second caller is not
this function's to assume away", `runner.py:629-630`): keep it, and fix the stated reason to
defence-in-depth so the red test pins what is true.

### m2. The write path's touch set and failure containment are implied, not named

Plan :265-273 specifies the seam signature and caller but not: where `record_gate_decision` lives
(natural home: `episodes/store.py`, next to `record_episode`), the model class and row-dict
builder in `core/models.py`, or the `_TABLES` registration (`recorder/batch_writer.py:83-113`)
without which the queue key flushes nowhere. The red-test arm "`ledger_failed` untouched on a
raising writer stub" (:284-286) forces containment around the seam call inside `_flush_ledger`'s
try (:734-773) but does not say what a seam-side failure logs instead (suggest
`episodes.gate_record_failed`, mirroring `episodes.record_failed` at `runner.py:645`). One
paragraph fixes all four.

### m3. Join mechanics: duplicate keys, timestamp normalisation, and the EI-6 tolerance

The join key (instrument, side, `at`) is not unique by construction: two inbound events sharing an
exchange stamp, handled in different cycles, log two `episodes.emission_check` lines with the same
key and different convictions (`runner.py:712-714`, :733 - `_ledger_pending` is per cycle). Rare
but real; state the rule (keep the last line per key in log order, which is evaluation order).
State the comparison form too: parse both sides to UTC instants rather than comparing isoformat
strings (the log's `at` is tz-aware isoformat, the DB comes back in psql's format), and for EI-6
state the tolerance against the table (the table will hold full-precision floats while the log
rounds to 4 dp - :752, :758 - so "agrees to 4 dp" needs re-stating as round-both-then-compare).

### m4. Container-to-product mapping is named as a subtlety but never stated

Plan :140-142. The compose services are `booksmart`, `booksmart-es`, `booksmart-nq`
(`docker-compose.yml:2,:97,:154`), but the mapping does not actually need external knowledge: every
`episodes.emission_check` line carries `instrument` (`runner.py:748`), so the three captures can be
pooled and joined on the line's own field. Say that sentence and the invented step disappears.

### m5. EI-3a's decision rule has a dead zone

Plan :186-189: "null again (p > 0.2...)" and "predictive (run-level p < 0.05)" leave
0.05 <= p <= 0.2 firing neither branch. State the default (the constant stands, question re-gated
at the next re-measure) so the 300-hour session checks instead of re-arguing - the plan's own bar.

### m6. EI-5b is planner-initiated scope; say so where the checkpoint will read it

The parent's item 2 asks for DE-2's primitives and DE-7's margin via a migration on
`pattern_episodes` (parent :8306-8309, :8396-8400); the gate-decision table is additional,
motivated by the plan's own G1. Section 1 :62-64 marks 5a as "the original P8 item 2 scope",
which implies it, but EI-5b's own heading should carry one line saying it is additional and why,
so the xhigh checkpoint conversation ratifies it knowingly rather than by omission.

### m7. break_accept's docstring will read as forbidding the EI-5a capture

`break_accept.py:82-88`: "The event's own `closes` and `volume_outside` are deliberately not
taken... Adding a field to the row for a question nobody has is how the log stops being
queryable." That refusal is about the EXCURSION event's start/rejection values and it stands; the
acceptance-time values are now a question somebody has (DE-7, parent :5354). Tell the implementer
so they extend the acceptance path without either stalling on the apparent doctrine conflict or
"fixing" the excursion refusal, and update the docstring's blanket second sentence in the same
commit.

---

## Claims verified clean

Factual (axis A), each opened at the cited file:

1. `runner.py:742-765` logs the whole gate decision with exactly the fields the plan lists
   (conviction and raw_conviction rounded to 4 dp at :752/:758, `at` as the exchange-stamp
   isoformat at :764); ED-8's ":746 stays as-is" cite is exact.
2. `runner.py:132`: the runner holds `self._batch_writer`; constructed with it at main.py:2510-2520.
3. `store.py:25-36`: seam shape, `SEEDING_ACTIVE or batch_writer is None` guard at :34, docstring
   double-count warning at :27-32 - all as the plan describes.
4. `events.py:66`: `priors: dict[str, object] = field(default_factory=dict)`; the proposed
   `observed` mirrors it exactly. `episode_event_to_row_dict` at `core/models.py:767-794` and
   `EpisodeLogModel` at :265-302 (priors JSONB at :301) carry-through is as claimed.
5. Migration numbering: `alembic/versions/` head is 0041, so 0042 is the next number.
6. 0040's shape (`BIGSERIAL` id, TIMESTAMPTZ, nullable `created_at`), its not-a-hypertable
   reasoning ("the rate... is nothing like `trades`", 0040:22-24), and its apply-early rule
   (0040:26-33, "safe to apply EARLY... creates a table nothing yet writes"; writer-first drops
   batches as `recorder.batch_write_failed`) are all quoted faithfully by ED-3/ED-6 and EI-5b.
7. ED-1 against 0040's "queryable fields are columns" rule: observed keys are per-detector
   vocabulary exactly as `priors` is (which is itself JSONB, 0040:67), so the carve-out reading is
   sound; the DE-7 fit remains a JSONB-cast query, acceptable at research rates.
8. ED-2's grain argument holds: an evaluation is per (side, cycle) and aggregates N episodes;
   forcing it onto `pattern_episodes` would fabricate a join.
9. `batch_writer.add` (:209-223) is a non-blocking append with drop-on-full (`_enqueue`
   :186-207, `queue_max_rows` 50k, `rows_dropped` + `on_loss`); flush failures log
   `recorder.batch_write_failed` (:292, :387) and never `episodes.ledger_failed`
   (`runner.py:706, :769`) - ED-4/ED-5's isolation claims are true.
10. A fired emission persists its conviction: `signals/episode_emission.py:97-98`
    (`round(self.conviction, 4)` and the threshold in `to_signal`). G1's "the 1,400-plus
    evaluations that decided no persist nowhere" is consistent with 8.31's 1,451 evaluations and
    zero emissions.
11. G3 quotes DE-7's blocker faithfully (parent :5333-5347, priors example :5337-5341), and the
    "same defect class" cite is real: `flow_absorption.py:6-9` ("every row it writes satisfies
    that by construction... a BACKWARD measure").
12. `_signed_weight` returns None for EXPIRED (`ledger.py:522-523`); `invalidated_fraction`
    default 0.5 (:71); EI-3b's premise is accurate.
13. Only one `emission_check` evaluator exists in `src/` (`runner.py:742`); no other path
    evaluates the gate outside live cycles, so the `_flush_ledger` call site captures every
    evaluation (and `emission_check`'s C4 spending, :416-429, does not affect the conviction
    comparison EI-1 makes).
14. EI-4's census matches section 9.4's table exactly (streams, rates, schema qualifications),
    and the schema qualifications match AGENTS.md's measured split (`absorption_events` in
    `public`, `signals` in `booksmart_data`).
15. EI-5a's committed fields match parent :5354 (closes and volume) and :2850 (DE-2's gate is
    `abs(displacement_ticks) >= min_penetration_ticks`, so the observed side of that gate is the
    right primitive); the 17-row STOP_RUN_RECLAIM figure matches the census.

Rulings and consistency (axes D/F/E):

16. No product is disarmed, shadowed or darked anywhere in the plan; the section 9 config items
    are explicitly not owned and not applied. The no-disarm ruling is respected.
17. ED-8's 300-hour gate is applied to every EI-3 branch ("run once now to pin the pipeline;
    verdicts wait"), and "current window 103" matches 8.31.
18. Red-before-green with the failing test committed alone, plus named mutations, is specified
    for both code items (EI-2 :160-166, EI-5 :283-286); the EI-2 precedent sha `0d30a5cf` is real
    (parent :8358) and `tests/research/` exists.
19. `scripts/replay_ledger.py` is importable by tests and studies today: `pyproject.toml:59` sets
    `pythonpath = ["."]` and five tests already import `from scripts ...`. (It deviates from the
    precedent's src/booksmart/research + scripts split, but the asked scope literally says
    `scripts/`, so the location follows the request.)
20. EI-1's capture commands match AGENTS.md's docker-logs rules verbatim (tail 200 first, newest
    stamp check, `cmd /c` OS-level redirect); rotation on this host is established by AGENTS.md's
    own measurement, so G1's premise holds.
21. Deploy ordering: migration-early-alone is safe for both halves (the `observed` column is
    nullable, old writers omit the key); writer-first is forbidden and `deploy.ps1`'s
    build-migrate-recreate ordering enforces it; rollback (old image on new schema) is benign.
    Note in passing: a writer-first mistake would break the EXISTING `pattern_episodes` inserts
    (unknown-column on the model), not just the new table - one more reason ED-6 is right.
22. STATUS/NEXT/DECIDED/OPEN agree with the body (subject to M1's answer to OPEN item 2 and M5's
    routing line); the completion criteria map 1:1 onto EI-1..EI-6.
23. One source gloss noted, no action: 8.33 D's "second-lowest p99" for S&P short matches the
    normalised ranking (2.92, lowest), not the raw column (0.507, second-highest). The plan
    repeats the ledger's phrase; its use of the cell (the outlier is real) is unaffected.

## Working notes (kept per review procedure; superseded items marked)

- Parent P8 region: effort boundary :8300-8309, NEXT list :8387-8402, DE census :5325-5361,
  revised half :8559-8608. Ledger 8.31 :5523, 8.32 :5594, 8.33 :5657. Section 9 :320-497.
- Traced: `_record` (runner.py:614-651) is the sole feeder of both `record_episode` and
  `_feed_ledger`; `_flush_ledger` runs at every cycle exit (:670-683) over `_ledger_pending`.
- Ruled out: a BiasLedger DB-rehydration path (no method, one construction site, one observe call
  site); a second `emission_check` evaluator in src; blocking behaviour in `batch_writer.add`.
- The plan's hypothesis premise was checked against runner.py:617-638 before being called refuted;
  the docstring itself records the old split as a closed defect.
- D457 floor arithmetic: `half_life * log2(0.05 f / 0.005) >= 900` gives f >= 2^(900/HL)/10:
  0.1414 at 1800 s, 0.1189 at 3600 s.

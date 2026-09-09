# O4 re-emission split plan, rev 2 - Opus council leg

Subject: `tasks/o4-reemission-split-plan.md` at commit `532d8516`.
Role: one BLIND leg of a two-model council. The two rev 2 reports
(`docs/o4-plan-rev2-review-fable-2026-09-08.md`, `docs/o4-plan-rev2-review-codex-2026-09-08.md`)
are OFF LIMITS and have not been opened. No line from either has reached me.

```
STATUS: complete
LAST UPDATED: the review is finished and every finding is on disk. The final pass appended M-d
              (step 8b's `rule_agreement` counts every fail-open `unknown` row as a disagreement,
              against step 13's stated expectation of 0), M-e (the plan carries TWO non-identical
              STOP lists and the one the implementer is told to re-read before every step is the
              shorter one), M-f (step 6c, the edit that decides what a trader receives, is the
              only edit in the plan specified as floating fragments plus prose rather than as
              final text), the five MINORS, the VERDICT (REJECT), six new CLEAN entries including
              the completed 2 / 2Z quarantine sweep, the B-a docstring sharpening, and
              verification rows 36-50. Bash was probed a FIFTH time and is still dead; HEAD moved
              to 228213bd and the subject file was re-checked as unchanged from 532d8516.
TOOLS: Bash is DEAD on this session (D484 mode 1), measured FIVE times.
       Probe 1: `echo opusleg-4f7c2a91-o4rev2 > <scratchpad>/bashprobe-o4rev2-opus-4f7c2a91.txt`
       through Bash returned empty stdout AND the file was ABSENT under a PowerShell
       `Test-Path`. The same call ran `git rev-parse HEAD` and `wc -l AGENTS.md`, both of
       which have impossible-empty output, and both returned nothing.
       Probe 2 (fresh unique name, `bashprobe-9d31e7c4.txt`): same result, file ABSENT.
       Probe 3 (fresh unique name, `bashprobe3-b7e1f2a9.txt`, plus the same two
       impossible-empty commands): "Bash completed with no output", `Test-Path` False.
       Probe 4 (fresh unique name, `bashprobe4-3c9d51ef.txt`, content minted this turn, plus
       `git rev-parse HEAD` and `wc -l AGENTS.md`): "Bash completed with no output",
       `Test-Path` False.
       Probe 5 (fresh unique name, `bashprobe5-8e2f1a77.txt`, same two commands):
       "Bash completed with no output", `Test-Path` False.
       So the fault held for the whole session, across five probes and several hours, and a
       system-reminder asking for shell-first file work cannot be honoured.
       PowerShell is HEALTHY throughout: `git rev-parse HEAD` -> d56d72b9 at probe 1,
       6a180b0b at probe 2, 529f190e at probe 4, 228213bd at probe 5;
       `(Get-Content AGENTS.md).Count` -> 1047 every time;
       `$PSVersionTable.PSVersion` -> 5.1.26100.9444. ALL commands in this review ran through
       PowerShell. Files were read with `Read` and searched with `Grep` per AGENTS.md.
       NOTE: HEAD moved under me four times (other sessions share this tree). The subject
       commit 532d8516 is fixed, and I re-checked its invariance after the last move:
       `git diff --stat 532d8516 HEAD -- tasks/o4-reemission-split-plan.md` returns 0 lines,
       `git status --porcelain` on that path returns 0 lines, and the file is 3,139 lines. So
       the working copy I read IS 532d8516 and every line citation below resolves against it.
CHECKED: docs/o4-plan-review-adjudication-2026-09-08.md, docs/o4-plan-review-codex-2026-09-08.md,
         docs/o4-plan-review-fable-2026-09-08.md, tasks/o4-revision-brief.md (all in full);
         tasks/o4-reemission-split-plan.md lines 1-3139 (the whole file); tests/conftest.py;
         tests/test_config_golden_snapshot.py; tests/fixtures/golden_config_gc.json (ai block);
         src/booksmart/core/booksmart_data.py; src/booksmart/core/booksmart_data_models.py:280-349;
         src/booksmart/core/types.py:820-849; src/booksmart/signals/repository.py:1-80, :118, :339;
         src/booksmart/main.py:1-20, :800-840, :5028-5060, :5660-5689, :5755-5830, and every
         `specialist_live` / `_save_signal` / `slot_at` site;
         src/booksmart/ai/orchestrator.py:1692-1713, :1755-1824, and every `_active_signals` site;
         src/booksmart/websocket/serializers.py:380-459, :520-589;
         src/booksmart/websocket/server.py (the `_on_event` region);
         tests/test_broadcast_gates.py (whole); tests/websocket/test_signal_bias_keys.py (imports);
         frontend/src/features/intel/useSignalFeed.ts (SIGNAL_CREATED region);
         scripts/sql/signal_directive_lag.sql (whole); scripts/reemission_split.py:855-877;
         scripts/hooks/pre-commit; scripts/hooks/commit_msg_check.py (whole);
         pyproject.toml:50-119; src/booksmart/config.py (grep); docker-compose.yml (service names).
CONFIRMED: B-a, B-b, B-c, B-d, B-e, B-f, B-g, B-h, M-a, M-b, M-c, M-d, M-e, M-f,
           m-1, m-2, m-3, m-4, m-5.
OUTSTANDING: nothing. The four UNVERIFIED items below are recorded as open questions rather than
             as findings, and each one names the command that would settle it.
```

## VERDICT

**REJECT.** Eight blockers, six majors, five minors, from a single blind leg of a two-model council.
Rev 2 is a genuine rewrite and it fixes most of what rev 1 got wrong, but it reintroduces rev 1's own
worst defect class in three places: a step pair no implementation can satisfy (B-a), a success
criterion its own design section says is impossible (B-b), and a commit-discipline section that
asserts in writing that eight messages pass a gate which refuses five of them (B-h). Two more are
false STOPs on the exact gates that decide the ratified bound (B-e, B-f), and one inverts the
rollback route an operator would reach for under pressure (B-g). None of the eight needs new
measurement to fix; all eight are internal contradictions or wrong expected outputs, which is the
class this implementer cannot survive, because the plan is not merely silent there, it is
confidently wrong.

## BLOCKERS

### B-a (CONFIRMED). Step 3b's first `directive_run_start` arm can never go green against the code O4-4 hands the implementer

`tasks/o4-reemission-split-plan.md`, O4-4's `directive_run_start` body (`:711-753`) against step 3b's
`test_a_lone_directive_starts_its_own_run`.

The function, as written out in O4-4 ready to paste:

```python
    if not rows:
        return None
    current_bias = rows[0].bias
    run_start = rows[0].generated_at
    for row in rows[1:]:
        if row.bias != current_bias:
            return _as_utc(run_start)
        run_start = row.generated_at
    return None
```

The only non-`None` return is inside the loop. With a single scanned row `rows[1:]` is empty, so
control falls through to `return None`.

Step 3b arm 1:

```python
async def test_a_lone_directive_starts_its_own_run(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, "LONG"))
    assert await directive_run_start("GCZ6:COMEX", _T0 + timedelta(minutes=5)) == _T0
```

`None == _T0` is False, permanently. Arm 7,
`test_a_run_with_no_visible_flip_cannot_be_classified` (three rows, all `LONG`), asserts `None` for
the same shape. **The two arms contradict each other**: "one row" and "three rows all one bias" are
the same case for this algorithm, which cannot tell "I ran out of table" from "I ran out of scan
limit". O4-13's T0 row states both as separate arms ("one row returns its own time" ... "all-same-bias
returns `None`") without noticing they are the same input class.

⚠️ **The plan's own docstring is a third voice and it sides with the arm, not the code.** O4-4's
`Returns:` block (`:722-726`) says the function returns `None` "when there is no directive at or
before ``at``, when the store is not ready, or when the run is longer than the scan limit". A lone
directive at or before `at` is none of those three, so the contract the plan writes out says arm 1
should pass. The body returns `None` anyway. So the plan contains the requirement, an implementation
that violates it, a test that asserts the requirement and a test that asserts the violation, all
within one section, and nothing marks any of them as the odd one out. This is the sharpest evidence
in the review that the pasted code was never executed against the pasted tests.

Second, smaller defect at the same site: even if the lone-row path were made to return `run_start`,
it would return it **without** `_as_utc`, so on SQLite (which O4-4's own docstring says reads
`DateTime(timezone=True)` back naive) the comparison against the aware `_T0` fails anyway.

This is exactly the rev 1 T5/step-3 shape the revision existed to remove: a step pair no
implementation can satisfy, with nothing in the plan telling the implementer that the plan is wrong
rather than its own work. It is made worse by STOP S4 and by step 3's own
"⛔ If a test fails for any other reason, fix the test, not the plan, and do not proceed", which
instructs the implementer to hunt its own work for a defect that is in the plan.

**Promoted to CONFIRMED.** The one alternative explanation for arm 1 failing has been REFUTED rather
than confirmed, which leaves the algorithm as the sole cause: I suspected the arm's inserts (written
inside one `get_bd_session()` block) would be invisible to `directive_run_start`'s separate session.
They are not. `src/booksmart/core/booksmart_data.py` commits on successful exit of
`get_bd_session()` and the SQLite path builds the engine with `StaticPool` plus a
`schema_translate_map`, so the in-memory database is one shared connection across sessions. The rows
are visible. The arm fails on the algorithm and on nothing else.

**Fix.** Make the fall-through return the run start when the scan reached the end of the table, and
distinguish that from hitting `_DIRECTIVE_RUN_SCAN_LIMIT`, or delete arm 1 and change O4-13's T0 row
and the docstring with it. Either way the plan must not ship both arms against this body. The
smallest correct change is to return `_as_utc(run_start)` when `len(rows) < _DIRECTIVE_RUN_SCAN_LIMIT`
and `None` otherwise, and to restate arm 7 as an at-limit case so the two arms stop being the same
input.

### B-b (CONFIRMED). Success criterion 5 asserts the exact thing O4-6 says is impossible

`tasks/o4-reemission-split-plan.md` section 1, criterion 5 (`:286`), against section 3 O4-6 bullet 4.

Criterion 5: "The dashboard's signal list still contains that row (ruling 4), and the
`SIGNAL_CREATED` WebSocket frame for it carries `reemission_class`."

O4-6, fourth bullet: "It does **not** mark the live `SIGNAL_CREATED` frame in practice, because that
frame is serialized at publish time (P4) before the keys exist, and it does not mark
`normalize_signal_summary`, which does not read the tuple at all (P39, R6)."

Section 1 also says "Done and verified is the conjunction of all six". So the plan's own completion
criterion contains a clause its own design section states cannot hold.

**Promoted to CONFIRMED against the code, and the plan's design half is the correct half.**

- `_PASSTHROUGH_KEYS` is the nine-key tuple at `serializers.py:386-396`.
- `serialize_signal_generated` at `:400` sets `"eventType": "SIGNAL_CREATED"` at `:415` and applies
  the tuple at `:429-431`, reading from the event's `full_signal`.
- The publisher is `AIOrchestrator._generate_signal`: `self._active_signals[signal["id"]] = signal`
  at `orchestrator.py:1765` and then `await self.event_bus.publish(SignalGenerated(...,
  full_signal=signal))` at `:1768-1776`, both before `return signal` at `:1814`.
- `websocket/server.py:_on_event` serializes at publish time (`serialize(event)` at `:1066`,
  `json.dumps` at `:1067`) and buffers the resulting STRING at `:1071`, so the frame is frozen at
  publish and no later mutation of the dict can reach it.

The re-emission keys are written by `_mark_reemission` in `main.py`, after `generate_signal` has
returned. Criterion 5 is unsatisfiable as written, and it is the criterion, not the design note,
that has to change.

**Fix.** Rewrite criterion 5 to what is true and checkable: the row is still present in the
dashboard's signal list, and the persisted `signals.payload` carries `reemission_class`; state
explicitly that the live `SIGNAL_CREATED` frame does not carry it and why, with a pointer to O4-6.
If the frame really is wanted, that is a separate step that moves the marking ahead of the publish,
and it is not in this plan.

### B-c (CONFIRMED). Step 1 orphans an import that the pre-commit ruff gate refuses, and step 1's own verify block never runs ruff

`tasks/o4-reemission-split-plan.md` section 4, step 1a and step 1b, against
`src/booksmart/main.py`, `scripts/hooks/pre-commit` and `pyproject.toml`.

Step 1a adds a module-level `_persist_and_deliver_live_signal` whose first line is
`from .signals.repository import save_signal as _save_signal` (plan `:1262`). Step 1b then deletes
the delivery block from `specialist_live_signal_loop` and replaces it with a call.

What step 1b leaves behind, in `src/booksmart/main.py`:

- `specialist_live_signal_loop` is defined at `:5667`.
- Its function-local `from .signals.repository import save_signal as _save_signal` is at `:5670`.
- `_save_signal` is used at exactly one place, `:5805`, inside the block step 1b deletes.

Grep returns those two lines and nothing else in the file, so after step 1b the import at `:5670`
is unused. The plan never says to remove it. The plan's own P26 records the import as a premise and
still does not carry the deletion into the step.

That is gated in code:

- `pyproject.toml` `[tool.ruff.lint] select` includes `"F"`.
- `scripts/hooks/pre-commit` gate 2 pipes staged Python through `python -m ruff check` (`:68`) and
  fails the commit on a nonzero exit.
- Verified mechanically: a scratch file with a function-local unused import under
  `python -m ruff check --no-cache --isolated --select F <file>` returns
  `F401 [*] 'os.path.join' imported but unused` and exits 1. Function-local scope does not exempt it.

So the step 1 commit is refused by the hook. Step 1's verify block runs `git log --oneline -1`,
`git diff --stat`, two `Select-String` counts, an `ast` one-liner and `pytest` - **and no ruff**.
Every one of those passes on the orphaned tree. The implementer meets the failure for the first time
at a refused commit, about a line the plan never mentions, in a function the step has finished with.

For this implementer that is a blocker rather than an annoyance. Its one recorded failure mode is
exactly this: when the brief runs out and it has to read the codebase, it invents. The plan's rule 7
says no step may contain a decision, and here the implementer must decide, unprompted, whether to
delete a line in a function the step is done with, re-run the step, or reach for `--no-verify`.

**Refinement, added after checking the escape route rather than assuming there was none.** §0.2's
"what satisfies it" cell for gate 2 says `python -m ruff check --fix <files>` then re-stage, and
`F401` is autofixable (ruff printed it as `F401 [*]`), so an implementer that follows §0.2 literally
would have the line deleted for it. That does not retire the finding, for three reasons that all
bear on this implementer. The deletion then lands in a commit whose own message, written out in the
plan, claims "Same statements, same order, same log text", which is no longer true. The deletion is
in `specialist_live_signal_loop`, a function step 1b's written-out diff treats as finished with, so
the implementer has to decide whether an unplanned edit there is allowed. And `--fix` is being
pointed at a 6,000-line file on the live emission path to repair a one-line omission the plan could
have written out. It stays a blocker.

**Fix.** Two lines. Step 1b's written-out edit also deletes `main.py:5670`, with
`grep -n "_save_signal" src/booksmart/main.py` and the expected count before and after (2 then 1,
the survivor being the import inside the new function). And step 1's verify block gets
`python -m ruff check --no-cache src`, with its pass stated as empty output per the plan's rule 6.

### B-d (CONFIRMED). P86's evidence cell cites two premise numbers from the quarantined 2Z table, which the plan itself forbids citing

`tasks/o4-reemission-split-plan.md` section 2, row P86 at `:440`, against Appendix 2Z at `:472-552`.

P86: "**The `first` cohort is 40.3% of the calibration population**, being 71 rows of 176. This is
arithmetic over P30 and P40 and was not itself measured | derived | P30 (71 `first` rows) and P40
(176 rows in the population)".

Resolving those two references inside §2, which is where the row sits:

- §2's own P30 (`:354`) is "`on_signal_update` returns early on that gate and otherwise calls
  `bot.broadcast_signal_update(event)`".
- §2's own P40 (`:369`) is "P39 **refutes** the Fable leg's B1 and the adjudication's A1".

Neither says anything about 71 rows or 176 rows. The rows P86 means are in the quarantined table:

- 2Z P30 (`:521`): "First-loop count under `seconds < 603` is 71 ...".
- 2Z P40 (`:531`): "The script's bound is `ROUND(seconds/60, 1) <= 10.0` ... this leg: 71 under
  `< 603` on 176".

2Z's own header at `:474-479` says: "**Do not audit it as 2, do not implement from it, and do not
cite it: its `Pnn` numbers collide with 2's and mean different things.**" P86 does precisely that,
in an evidence cell, which is the load-bearing column.

This is worse than a dangling citation, because it is silently wrong rather than broken: both
references resolve to real rows, so nothing looks damaged to a reader checking the table. The whole
point of the rebuilt table is that a second reader can follow an evidence cell.

**It is not an isolated bookkeeping slip. Three things ride on it.**

1. P87 (`:441`) is derived from P86, so it inherits the leak.
2. Step 13's collapse detector (`:2675-2683`) is built on P86's 40.3% and its 30-50% band, and it is
   STOP S11. The one number in the plan that can halt a live rule after deploy rests on a citation
   the plan forbids.
3. The denominator disagrees with the only figure anyone measured. 2Z P40's own text says "leg 2:
   ... 70 on 175; this leg: 71 under `< 603` on 176", and the Fable leg measured the population at
   179. The plan's 40.3% is 71/176; on 179 it is 39.7%. Nothing in §2 reconciles them.

Also note the row's evidence is a pair of premise references rather than a command or a `file:line`,
which the revision brief rules out ("evidence is a command or a `file:line`, never a citation to
another document"). A citation to a quarantined row of the same document is the weakest form of it.

⚠️ **The sweep is now complete and P86 is the ONLY leak, which is what makes it worth fixing rather
than rebuilding the table.** I resolved every cross-reference in every `derived` row of §2 (33 rows:
P3, P10, P16, P21, P34, P40, P43, P46, P49, P53, P64, P66, P69, P71, P79, P86, P87 and R1 to R16).
All of them except P86 resolve inside §2 with §2's meaning. See the CLEAN section.

**Fix.** Give P86 the query that produces the numerator and the denominator, run against the live
table, and reconcile 176 against the measured 179 in the row itself. If it cannot be reconciled
without re-running the calibration, the row moves to OPEN, per the plan's own doctrine, and step 13's
band moves with it.

### B-e (CONFIRMED, mechanically). The PowerShell count idiom the plan uses for four of its gates prints NOTHING when the answer is 1, and two of those gates are STOP conditions

Plan lines `:1222`, `:2497`, `:2498`, `:2503`.

All four are of the form:

```powershell
($rows | Where-Object { ... }).Count
```

In Windows PowerShell 5.1, a pipeline that emits exactly **one** object is not an array, and a bare
`PSCustomObject` has no `Count` property, so `.Count` evaluates to nothing and the line prints an
empty string. Measured on this host (`$PSVersionTable.PSVersion` = 5.1.26100.9444):

| matches | what `(...).Count` prints |
|---|---|
| 0 | `0` |
| 1 | *(empty line)* |
| 2 | `2` |

The failure is at exactly the value each of these gates exists to catch.

- **`:1222` is step 0c**, the falsifier for O4-2's 660 s bound, and it is **STOP S1**. It runs before
  a line of code is written and it is the check that decides whether the ratified constant still
  holds. Its stated expected output is `0`. One row in the `(10.0, 11.0]` band - the smallest
  possible refutation, and the likeliest one, given P68 puts 64 of 176 rows in `[590, 603]` - prints
  an empty line.
- **`:2497` is step 8's `run_start` diff**, which is **STOP S6**.
- **`:2503` is step 8's `[603.0, 660.0)` band**, which the plan calls "success criterion 3's
  falsifier run exactly" and routes to STOP S1.
- **`:2498`** is the `rule_class` count, expected `0`.

Now read that against what the plan itself tells the implementer at step 9 (`:2542-2544`):
"**`ruff` clean is empty output and so is a dead shell**, which is why `git log --oneline -1` leads:
an empty answer there is impossible, so an empty answer proves the shell is not running anything."
So the plan has trained the implementer to read an empty answer as a dead shell, and then hands it
four gates that answer with an empty line when they should answer `1`. The two available readings
are both wrong: treat it as `0` and proceed on a bound the data has just refuted, or treat it as a
dead tool and go hunting a fault that is not there. This is the plan's own rule 6 violated in the
plan's own words ("prefer a check whose empty output is impossible where one exists").

**This is not ignorance of the idiom, which is what makes it a blocker rather than a nit.** Step 1's
verify at `:1316-1317` writes `@(Select-String ...).Count`, with the array subexpression that fixes
exactly this. The author knew the idiom in the step where a wrong count is harmless and dropped it
in the four steps where a wrong count is a STOP.

**Fix.** Wrap every one of the four in `@( ... )`:
`@($rows | Where-Object { ... }).Count`. Better, and cheaper for the implementer to check, make the
expected output impossible-to-be-empty by printing a labelled line, for example
`"band count: $(@($rows | Where-Object {...}).Count)"`, so a dead shell and a zero stop looking alike.

### B-f (CONFIRMED). Step 8's `run_start` diff reports every row the LEFT join adds as a changed classification, which is a guaranteed false STOP S6

Plan `:2493-2508`, and the same block's own stated expectations.

```powershell
$before = Import-Csv "$env:TEMP\lag-before.csv"     # step 0b, the OLD sql, INNER joins
$after  = Import-Csv "$env:TEMP\lag-after.csv"      # step 8a, the NEW sql, LEFT joins
"$($before.Count) rows before, $($after.Count) rows after"
$map = @{}; $before | ForEach-Object { $map[$_.id] = $_.run_start }
($after | Where-Object { $map[$_.id] -ne $_.run_start }).Count
```

Expected, in the plan's own words: "the after count **greater than or equal to** the before count
(LEFT joins can only add rows, never drop them); `0` differing `run_start` values".

Those two expectations cannot both hold. A row is added by the LEFT join precisely because the INNER
join found no directive at or before it, so the added row's `m.run_id` is NULL, `r` is NULL, and
`run_start` arrives in the CSV as an empty cell. Its id is absent from `$map`, so `$map[$_.id]` is
`$null`, and `$null -ne ''` is `$true`. Measured on this host: with two shared rows and one added
row, the added row is counted as a difference and the map miss is `$null`. **Every added row is
counted as a changed `run_start`, by construction, whatever the data says.**

STOP S6's instruction is then wrong twice over: it fires when nothing moved, and it tells the
implementer that "the timestamp change moved a classification, which O4-3 says it should not", which
is a diagnosis of a defect that does not exist.

Whether it fires at all depends on whether any mech row has no attachable directive. The plan itself
believes such rows exist, because it wrote "greater than or equal to" rather than "equal to", and
because P60 is the premise that the INNER joins drop them. There is a second reason to expect a
non-empty set: the plan's population is 176 while the Fable leg measured 179 on the same table, and
three dropped rows is exactly the shape of that gap. The directive scan is also floored at
`generated_at >= '2026-08-01'` (`signal_directive_lag.sql:17`) while the `s` CTE has no date floor
at all, so any mech signal with `entry_price` before 2026-08-01 is a dropped row today and an added
row after step 8a. The plan's own leg-3 probe (`:3103-3105`) says the earliest directive row is
`2026-07-19` and that the cutoff "drops about two weeks of rows".

⚠️ **B-e compounds this one.** If the LEFT join adds exactly one row, `.Count` prints an empty line
rather than `1`, so the false STOP is invisible instead of merely wrong.

**Fix.** Compare only the ids present in both files, and count the added ids separately as their own
line with its own expected value:

```powershell
$common = @($after | Where-Object { $map.ContainsKey($_.id) })
"run_start changed on shared ids: " + @($common | Where-Object { $map[$_.id] -ne $_.run_start }).Count
"ids added by the left join: " + @($after | Where-Object { -not $map.ContainsKey($_.id) }).Count
```

The first is the S6 gate. The second is expected to be non-zero, is the point of the change, and
should be reported rather than treated as a fault.

### B-g (CONFIRMED). Section 5.4's rollback route 2 does the opposite of what the section says it does

Plan `:2778-2780`: "**Revert and redeploy.** `git revert` the step 6 commit alone. That leaves the
classifier, the markers and the wire keys in place and removes only the withholding, which keeps the
cohort data accumulating while the delivery goes back to normal."

Read against what step 6 actually contains (`:2239-2292`), which I have now read in full:

- 6a: `get_tracked_signal` on the orchestrator.
- 6b: `_first_loop_broadcast_suppressed`, **`_mark_reemission`**, and the
  `_signal_update_broadcast_suppressed` rewrite.
- 6c: **the `await _mark_reemission(signal, ai_config.suppress_first_loop_delivery)` call** at
  `:2264` inside `_persist_and_deliver_live_signal`, plus the withheld branch at `:2268-2276`.
- 6d: the `on_signal_update` call-site change.

`_mark_reemission` is the ONLY writer of `reemission_class`, `reemission_seconds_since_flip` and
`reemission_suppressed`, and it is both added and called in step 6. Reverting step 6 therefore stops
the markers being written at all. What survives is step 4's `classify_reemission`,
`directive_run_start`, the config flag and the three wire keys - a classifier nothing calls and
three passthrough keys no payload ever carries.

So route 2 does not keep the cohort data accumulating; it is the one route that **stops** it. Step
13's weekly re-check reads `payload->>'reemission_class'` and `payload->>'reemission_suppressed'`
through `rule_agreement`, so after this rollback the re-check reports `rows carrying a rule class: 0`
for ever, and the collapse detector at S11 has nothing to detect with.

**Route 1 has the property the plan attributes to route 2, and O4-9 already says so in the section
5.4 does not read.** `:1047-1048`: "**Off still classifies and still stamps `reemission_class`**, so
the agreement check keeps getting rows during a rollback; only `reemission_suppressed` goes false."
That is exactly the "keeps the cohort data accumulating while the delivery goes back to normal"
property, correctly stated in the decision section and then attached to the wrong route in the
rollback section. Two sections of one plan disagree, and the one a reader reaches under time
pressure is the wrong one.

**Fix.** Swap the property onto route 1, citing O4-9's own sentence, and describe route 2 honestly:
it removes the rule and the measurement together, and it needs a full rebuild (P85,
`Dockerfile:15 COPY src/ src/`) rather than a recreate, so it is both slower and less informative. If
a revert that keeps the markers is wanted, it is a revert of 6c's two branch lines and 6d, not of the
whole commit, and the plan should say so with the lines named.

### B-h (CONFIRMED, mechanically). Five of the eight commit messages the plan writes out are REFUSED by `scripts/hooks/commit-msg`, and §0.7 states in writing that they all pass

Plan §0.7 `:239-240`: "`scripts/hooks/commit-msg` gates the mechanical half. **Every message in §4 is
written out and already passes it.**"

That sentence is false for five of the eight. I extracted each message from the plan's own fenced
blocks and ran it through the real gate, `python scripts/hooks/commit_msg_check.py <file>`:

| step | plan lines | verdict | failing body lines and their widths |
|---|---|---|---|
| 1 `refactor(signals)` | `:1344-1349` | **exit 1** | `:1346` 73, `:1347` 74, `:1348` 74 |
| 2 `test(signals)` | `:1463-1468` | **exit 1** | `:1465` 74, `:1467` 75 |
| 3 `test(signals)` | `:1789-1793` | exit 0 | - |
| 4 `feat(signals)` | `:1888-1892` | **exit 1** | `:1890` 74, `:1891` 75 |
| 5 `test(signals)` | `:2230-2234` | exit 0 | - |
| 6 `feat(signals)` | `:2299-2304` | **exit 1** | `:2301` 73, `:2302` 75, `:2303` 76 |
| 8 `feat(scripts)` | `:2523-2528` | **exit 1** | `:2525` 74, `:2527` 73 |
| 10 `docs(inventory)` | `:2583-2587` | exit 0 | - |

Every failure is the same rule: `rule 6: wrap the body at 72`. `commit_msg_check.py:30` sets
`BODY_MAX = 72` and `_too_wide` at `:78-95` refuses any body line over it that is not fenced and does
not carry an over-long URL. The widths above are not my transcription; they are
`(Get-Content <plan>)[n-1].Length` read straight off the plan file, so they are the bytes the
implementer will paste. Lines at exactly 72 pass, which is why step 2 fails on two of its three
body lines and not all three.

**Why this is a blocker and not a minor.** It fires at the very first commit, step 1, which is the
prefactor everything after it rests on. The implementer is a model whose one recorded failure is
improvising when the brief runs out. Here the brief does not merely run out, it is **actively
wrong**: §0.7 has told it the message passes, so a refusal reads as a broken hook or a broken
worktree rather than as a plan defect. Nothing in §0.6 or §5.2 covers a refused commit message, so
there is no STOP to take, and the two improvisations available are the two the repo most wants to
avoid - rewrite the message by hand (and now the plan's own record of what each commit says is
wrong) or reach for `--no-verify`, which `scripts/hooks/pre-commit` and the hook's own error text
both call out. Five refusals across eight commits is not a slip the implementer absorbs once.

It also directly breaks §0.4 rule 8 ("one commit per step, with the exact commit message written
out"), which §0.4 says is checkable, and §0.4's own instruction for that case is "**If a step breaks
one of them, that is a defect in the plan and it goes to §0.6 STOP**" (`:179`) - against a STOP list
that has no entry for it.

**Fix.** Re-wrap the five bodies at 72 and re-run
`python scripts/hooks/commit_msg_check.py` over all eight before the plan ships. Then replace §0.7's
claim with the command that proves it, so the next revision cannot re-introduce this silently:

```powershell
# for each message, written to a file:
python scripts\hooks\commit_msg_check.py <file>   # expected: exit 0, no output
```

Add a STOP for it as well: a commit-msg refusal on a message the plan wrote out is a plan defect,
never something to work around.

## MAJORS

### M-a (CONFIRMED). Step 5's expected-red table names assertions the tests never reach, on four of six arms

Plan `:2215-2225`, against the arms at `:1903-2100` and step 1a's contract at `:1249-1261`.

`_persist_and_deliver_live_signal` returns `"delivered"` or `"withheld_low"` after step 1, and gains
`"withheld_first_loop"` only at step 6. So at step 5 the six `tests/test_live_delivery.py` arms fail
like this:

| arm | first failing statement at step 5 red | what the plan says |
|---|---|---|
| `test_a_first_loop_signal_is_saved_and_not_sent` | `assert outcome == "withheld_first_loop"`, printing `'delivered' != 'withheld_first_loop'` | "the recorder is non-empty" |
| `test_a_later_loop_signal_is_saved_and_sent` | `payload["reemission_class"]` -> **`KeyError`** | not listed |
| `test_the_flag_off_delivers_a_first_loop_signal_but_still_marks_it` | `KeyError` | not listed |
| `test_a_non_mech_signal_is_never_marked` | **passes at red** | not listed |
| `test_a_failed_directive_read_fails_open` | `KeyError` | not listed |
| `test_a_low_tier_later_loop_signal_is_withheld_by_the_low_gate` | `KeyError`; its recorder IS empty at red, because the LOW gate already withholds | "the recorder is non-empty" |

The table's single row, "`test_live_delivery.py` withheld arms | the recorder is non-empty and the
persisted payload has no `reemission_*` key", is wrong about which arms fail, about the recorder on
the LOW arm, and about the exception type on four of them (a `KeyError` is not an `AssertionError`
and does not print a diff).

T1 in `tests/ai/test_mech_candidate.py` has the same defect: the table says "the 'recorder is empty'
assert fails", but `assert outcome == "withheld_first_loop"` sits above it and fails first.

This matters because of two other things the plan says. Rule 5 exists so the implementer can tell a
correct red from a broken test. And STOP S4 (`:2719`) is "a red test fails for a reason other than
the one tabulated -> fix the test, not the plan". Four arms failing with an untabulated `KeyError`
put the implementer under an instruction to rewrite correct tests, and one arm passing at red with
no note puts it under an instruction to hunt a test that is behaving properly. Step 3's table does
this correctly, including marking its two controls as green at red; step 5's does not.

**Fix.** Rewrite step 5's table per arm, in the shape step 3's already uses, naming the first
failing statement and its exception type, and mark `test_a_non_mech_signal_is_never_marked` as a
control that is green at red and must stay green.

### M-b (CONFIRMED). R10's stated mechanism is false, and the plan's own code and its own test arm are what refute it

Plan `:460`: "R10 | **No ordering test between the two lifecycle reasons.** Both are early returns
inside one function and neither can un-suppress, so there is no order to get wrong; the arm that
would have tested it instead pins that a withheld signal's ping stays withheld with
`broadcast_low=True` | derived | P29, and O4-7's final function text".

O4-7's final function text (`:933-939`):

```python
    if tracked_signal is not None and tracked_signal.get("reemission_suppressed"):
        return True
    if broadcast_low:
        return False
    ...
```

`if broadcast_low: return False` is an early return that **does** un-suppress, and it is the second
statement in the function. Move the first-loop check below it and a withheld signal's TARGET_HIT is
delivered whenever `broadcast_low` is true. The plan's own live-table probe (`:3023-3024`) records
`AI_BROADCAST_LOW_SIGNALS=true` in all three product containers, so this is the live configuration
and not a corner. There is an order to get wrong, it is the most likely single edit a weak
implementer makes when merging a new check into an existing gate, and its failure is silent.

The row then refutes itself in its own second clause: "the arm that would have tested it instead
pins that a withheld signal's ping stays withheld with `broadcast_low=True`" describes exactly an
ordering test, which is `test_the_low_broadcast_flag_does_not_release_a_withheld_signal` at `:1917`.

The conclusion survives; the reason does not. That still matters here, because §2.8 says these rows
"carry a decision as hard as any claim that supports work" and are held to the same evidence bar,
and because a reader who accepts "neither can un-suppress" has been told the wrong thing about the
function they are about to edit. It also puts the corresponding mutant at risk: a mutation that
moves the first-loop check below `if broadcast_low` must be in O4-13's table, and R10 is an argument
for leaving it out.

**Fix.** Rewrite R10 as: the order IS load-bearing because `if broadcast_low: return False`
un-suppresses; no separate ordering *test* is needed because
`test_the_low_broadcast_flag_does_not_release_a_withheld_signal` pins it; and name the reordering
mutant explicitly in O4-13.

### M-c (CONFIRMED). §5.4 states a rollback latency in adjectives and gives no command, and its one verify is an empty-output pass

Plan `:2767-2784`.

The section is right about the shape and says the surprising half plainly - "**neither is instant**",
"⚠️ **This is not a live kill switch.** A container reads `env_file` only at **create**, so the edit
sits inert until the three product services are recreated (D305)". Credit where it is due: that is
the D305 trap correctly stated, and it is the thing most rollback sections get wrong.

What is missing is everything the implementer would actually type at 3am.

1. **No latency figure, only "neither is instant" and "the faster of the two".** The real answer is
   worth writing down because it is not what "flag off" sounds like. Route 1 is: an operator edits
   `.env.prod` by hand (the plan forbids the implementer doing it, `:2775-2777`), then the D340
   discriminator, then a recreate of three containers. Route 2 is a `git revert` plus
   `scripts/deploy.ps1`, which builds the image, migrates from the freshly built image and then
   recreates (`deploy.ps1:477-559`), so it is a full rebuild. Neither is under a minute and route
   1's dominant term is human.
2. **No service names and no command.** `:2784` says "Limit the recreate to the three product
   services" and never names them. They are `booksmart`, `booksmart-es` and `booksmart-nq`
   (`docker-compose.yml:2`, `:97`, `:154`), and the whole of route 1's last step is one line:
   `docker compose --env-file .env.prod -p booksmart up -d --force-recreate booksmart booksmart-es booksmart-nq`.
   Leaving this to the implementer is a decision inside a step, which is rule 7, and it is the step
   where improvising is most expensive.
3. **No post-rollback verify at all.** Every other step in this plan states an expected output.
   §5.4 states none, so nothing tells the implementer how to confirm the rollback took. The check is
   the same `docker inspect` step 11 already uses.
4. **Step 11's own flag verify is an empty-output pass** (`:2620-2627`): the expected result of
   `(docker inspect ... ).Config.Env | Where-Object { $_ -like 'AI_SUPPRESS_FIRST_LOOP*' }` is
   **no line**, which is also what a failed `docker inspect`, a wrong container name and a dead
   shell all produce. Same class as B-e, in the step that confirms the rule is live. The
   `--format '{{.Created}}'` line above it is impossible-empty and partly covers it, but the flag
   assertion itself does not.

**Fix.** Write route 1 out as a numbered command list with the three service names, the D340
discriminator, the recreate line and a post-recreate verify with its expected output; state the two
latencies as "a container recreate" and "a full image rebuild plus a recreate" rather than as
"faster"; and make the flag check print a labelled count rather than pass on silence.

### M-d (CONFIRMED). Step 8b's `rule_agreement` counts every fail-open `unknown` row as a disagreement, and step 13 expects zero disagreements

Plan `:2429-2459` (the function), `:2667` (step 13's expectation), `:2745-2747` (§5.3's statement
that `unknown` rows are expected in production).

The function, as written out ready to paste:

```python
    classified = [r for r in rows if r.get("rule_class")]
    disagree = []
    for row in classified:
        secs = row.get("seconds_since_flip") or ""
        derived = "unknown" if not secs else (
            "first" if float(secs) < FIRST_LOOP_SECONDS else "repeat"
        )
        if derived != row["rule_class"]:
            disagree.append((row["id"], row["rule_class"], derived, secs))
    unknown = [r for r in classified if r["rule_class"] == "unknown"]
```

`rule_class` is `payload->>'reemission_class'` (step 8a's SQL, `:2380`), which is the class the LIVE
rule stamped. `seconds_since_flip` is computed by the SQL from the directive table (`:2392`). The two
are produced by different readers at different times, and the plan's whole design is that they
usually agree.

They cannot agree on an `unknown` row. `_mark_reemission` (`:810-816`) writes `cls = "unknown"` only
in its `except Exception` arm, that is, when the live directive read raised or the store was
degraded. The SQL, run days later against the same directive table, computes a perfectly good
`seconds_since_flip` for that row. So `derived` is `"first"` or `"repeat"` while `row["rule_class"]`
is `"unknown"`, and the row lands in `disagree`. **Every fail-open row with an attachable directive
is a guaranteed false disagreement.**

The reverse case is guaranteed too, and it is exactly the set B-f is about. A row the LEFT join adds
has an empty `seconds_since_flip`, so `derived` is `"unknown"`; if the live rule classified it (which
it can, because `directive_run_start` has no date floor while the SQL's directive scan is floored at
`2026-08-01`, `signal_directive_lag.sql:17`), the stored class is `"first"` or `"repeat"` and the row
disagrees. B-f and M-d fire on the same rows from opposite directions.

**The plan knows `unknown` rows exist and reports them separately three lines later**, in the same
function (`unknown = [...]`), and §5.3 `:2745-2747` says the fail-open is "the correct direction" and
"Step 13 counts them". So the plan expects them, expects them to be non-zero, and then counts them a
second time as evidence that the rule and the SQL disagree.

Step 13 (`:2667`) states "disagreements between `rule_class` and the SQL (**expected 0**; this is the
re-run of P70)". So at the first weekly review the number is non-zero, against an expectation of
zero, on the re-run of the premise that the two `run_start` definitions agree. The reviewer's two
readings are the ones this whole plan is built to avoid: conclude the in-process rule has diverged
from the published SQL and start a diagnosis, or learn to ignore the number, which retires the only
instrument the plan has for a real divergence.

⚠️ **And it is not even a STOP.** P71 (`:420`) claims "each has a step in §4 that re-runs it, and a
disagreement is a STOP rather than a silent divergence", and names step 8 (S6) and step 13 for P70.
§5.2 has S6 for step 8 and S11 for step 13's *share*, and no row at all for a step-13 disagreement.
So the one gate that would catch a genuine rule-versus-SQL divergence after deploy is guaranteed to
be non-zero, is compared against a stated expectation of zero, and has no STOP attached.

**Fix.** Exclude both unresolvable cases from the disagreement set and report them as their own
lines, which the function already half does:

```python
    comparable = [
        r for r in classified
        if r["rule_class"] != "unknown" and r.get("seconds_since_flip")
    ]
    # disagree over `comparable`; then report separately:
    #   - rule unknown, sql classified: N   (fail-open rows, expected non-zero)
    #   - rule classified, sql unknown: N   (rows outside the sql's 2026-08-01 directive floor)
```

Then step 13's "expected 0" is true of the comparable set, and add the missing STOP row for it.

### M-e (CONFIRMED). The plan carries two different STOP lists, and the one the implementer is told to re-read before every step is the shorter one

Plan §0.6 at `:216-235` (seven unnumbered stops) against §5.2 at `:2712-2726` (eleven numbered stops,
S1 to S11).

The two lists are not the same list, and neither says so.

| §0.6 | §5.2 equivalent |
|---|---|
| 1 an anchor does not resolve | S7 |
| 2 a test was already failing | S2 |
| 3 the prefactor forces an assert edit | S3 |
| 4 a second `return signal` path | S9 |
| 5 `BaseFeed` / `.env` / Rithmic | S8 |
| 6 a peer commit moved one of four named symbols | **none** |
| 7 about to delete implemented logic that is not yours | **none** |
| **none** | S1 the falsifier band is not empty |
| **none** | S4 a red fails for an untabulated reason |
| **none** | S5 a mutant survives |
| **none** | S6 `run_start` differs |
| **none** | S10 the post-deploy class column is all `unknown` |
| **none** | S11 the withheld share is outside 30-50% |

Six of §5.2's eleven are absent from §0.6, and two of §0.6's seven are absent from §5.2.

**The direction of the gap is what makes this a major rather than an editing nit.** `:124` tells the
implementer "Read this whole section before step 1, and **re-read §0.6 before every step**". `:179`
routes any plan defect to "§0.6 STOP". So §0.6 is the list the implementer actually holds in its
head, and it is the one missing S1, S4, S5, S6, S10 and S11 - which is every stop that fires on a
measurement rather than on a structural surprise, including both of the ones guarding the ratified
bound. Meanwhile every ⛔ in §4 cites the S-numbers, and a grep for `5.2` across the whole plan
returns the section heading and nothing else: **§5.2 is never cross-referenced from anywhere in §0
or §4.** An implementer that hits a `⛔ ... (S6)` marker in step 8 and goes to re-read the STOP list
it was told to re-read finds no S6 there.

The two lists also prescribe different actions: §0.6 says "write what you found into this file's
STATUS block under `OPEN`, and hand back", while §5.2 gives a per-row instruction ("report the count
and the offending ids", "do not weaken the mutant"). Neither says which governs.

**Fix.** One list. Give §0.6 the S-numbers and put all eleven in it, or delete §0.6's list and make
`:124` say "re-read §5.2 before every step". Add the two §0.6-only entries as S12 and S13, and add
the two this review found to be missing entirely: a commit message the plan wrote out being refused
by `commit-msg` (B-h), and a non-zero disagreement count at step 13 (M-d).

### M-f (CONFIRMED). Step 6c, the one edit that changes what a trader receives, is the only edit in the plan specified as floating fragments plus prose rather than as final text

Plan `:2260-2282`, against the plan's own §0.4 rule 3.

Rule 3 is one of the ten rules §0.4 calls "checkable rather than advisory": "**Write the code out.**
Not 'add a check for `delivery_suppressed`' but the complete final text of the function, ready to
paste, with the surrounding lines that locate it."

Every other edit in §4 honours it. Step 1a is a complete pasteable function. Step 4b says "exactly as
written in O4-4". Step 6a says "exactly as written in O4-7". Step 6c does not. It gives:

- a one-line snippet, placed "after the five `specialist_*` stamps and **before** the `try:` that
  saves";
- a nine-line branch, placed "before the LOW one";
- and "Update the docstring's `Returns:` line to name the third value", with no text given.

Three prose placements into a function whose final text is never shown, on the live delivery path.
The two placements are in one sentence and are different: the call goes before the `try:`, the branch
goes after it (because the LOW branch is after the save). An implementer that reads that sentence as
one instruction puts the withheld branch before the save, and a withheld signal is then neither
delivered NOR persisted - which silently breaks ruling O4-8b (the withheld rows are kept as input to
the next evaluation), success criterion 1, and step 13's entire measurement.

**The tests do catch it**, and that is why this is a major and not a blocker:
`test_a_first_loop_signal_is_saved_and_not_sent` (`:2030-2037`) asserts on `_persisted("T3-1")`, so a
branch above the save fails the arm. But step 6's stated expectation is "whole suite green" with no
red table at all, and STOP S4 covers steps 3 and 5 only, so the implementer meets an untabulated red
on the live-path step having pasted exactly what the plan told it to paste. That is the thrash
scenario §0.4 exists to prevent, arriving at the worst step to meet it.

O4-5 has the same shape one level down. Its written-out `_mark_reemission` (`:806-822`) is presented
as the function's text, and it does not contain the two function-local imports step 6b separately
tells the implementer to add (`:2256-2257`, given as a bare four-space snippet). Pasted as written it
raises `NameError` on `directive_run_start`, caught by its own `except Exception`, logged, and
classified `unknown` - the fail-open path, which is silent by design. Again the step 5 arms catch it,
and again the plan's "ready to paste" contract is what is broken.

**Fix.** Print `_persist_and_deliver_live_signal`'s complete post-step-6 text, docstring included,
the way step 1a prints its pre-step-6 text, and print `_mark_reemission` with its imports in place.
The diff between the two printed functions is then the whole of step 6c and there is nothing to
place by prose.

## MINORS

- **m-1. §2 defines four labels and two rows fit none of them.** R15's evidence is
  `tasks/o4-revision-brief.md:19-20` and R16's is "the ruling box at the top of this file", and both
  are labelled **mechanism**, which §2's own preamble (`:301`) defines as "the code forces the claim.
  Evidence is a `file:line`". No code forces either. Both are also document citations, which the
  revision brief rules out ("evidence is a command or a `file:line`, never a citation to another
  document"). These two rows are the only ones in §2 whose claim is genuinely a *ruling*, and the
  honest fix is a fifth label - `ruled`, evidenced by the ruling and its date - rather than forcing
  them into `mechanism` or dropping them. Note this is the opposite error to B-d: B-d is a citation
  that should have been a command, m-1 is a citation that is correct and is wearing the wrong label.
- **m-2. P75 carries three claims against one evidence cell that covers one of them.** "is 46 lines",
  "tests both gate functions directly with `SimpleNamespace` events", and "every
  `_signal_update_broadcast_suppressed` arm passes `broadcast_low=False`", evidenced by
  `tests/test_broadcast_gates.py:27-34`, which is only the two `_signal_update` arms. All three are
  TRUE - I read the file: 46 lines, six tests, three `_low_tier` arms and two `_signal_update` arms,
  both at `broadcast_low=False`. So this is bookkeeping rather than a false claim. It matters only
  because this is the row a reader uses to check that O4-7's keyword-only default really does leave
  the existing arms untouched, and §2's stated rule is one row, one claim, one evidence.
- **m-3. `:2786`'s closing claim is not true.** "**No blockers are open.** Every load-bearing claim in
  this plan has a row in §2, including the reasons for not doing work (R1 to R16)." P86's evidence
  cell does not resolve inside §2 (B-d), and its denominator disagrees with the only figure anyone
  measured. The sentence also conflates two different things: a status ("no blockers open") and a
  coverage claim ("every claim has a row"). Replace it with the coverage claim alone.
- **m-4. Step 8b anchors an edit by line COUNT, which §0.4 rule 1 forbids.** "Replace the four-line
  loader and the `print` that follows it with:" (`:2462-2463`). In `scripts/reemission_split.py` that
  region is `:866-877`: `lag: dict[int, float] = {}`, then `if args.lag_path:`, `with open(...)`,
  `for row in csv.DictReader(handle):`, `if row.get("mins_since_flip"):`, the assignment, and the
  `print`. That is five lines from the `if` and six counting the `lag` declaration the replacement
  block re-declares - not four. An implementer that deletes exactly four leaves
  `lag[int(row["id"])] = float(row["mins_since_flip"])` orphaned and gets an `IndentationError`, or
  leaves a duplicated `lag = {}` and `if args.lag_path:` above the pasted block. The step's own
  `Select-String` locates `FIRST_LOOP_MINUTES|def main` and not the loader, so it does not resolve
  the ambiguity either. Loud failure, cheap fix: anchor on `if args.lag_path:` through
  `print(report(`, and state the line count that region actually has.
- **m-5. Step 11's flag verify passes on silence** (`:2620-2627`). Folded into M-c item 4 and
  repeated here because it is a one-line fix in a different step: print a labelled count rather than
  expect no output.

## UNVERIFIED

- **Whether step 8's LEFT join actually adds rows on the live table.** B-f and M-d both hold as
  self-contradictions inside the plan regardless, but the size of the false STOP is a live-table
  question I did not run. The discriminator is one query:
  `SELECT count(*) FROM booksmart_data.signals WHERE payload->>'ai_provider' = 'mech' AND payload ? 'entry_price';`
  against the current CSV's row count.
- **How many `unknown` rows production will actually produce.** M-d's mechanism is certain; its
  blast radius is not. It depends on how often `directive_run_start` raises or `bd_ready()` is false
  at emission time, which nothing here measures. Step 12's `class` column is the first read on it.
- **Whether PowerShell `>` writes the CSV as UTF-8 with BOM on this host.** Step 8b's loader opens
  with `encoding="utf-8-sig"`, which is right for UTF-8 BOM and wrong for UTF-16LE, which is
  Windows PowerShell 5.1's documented default for `>`. The environment notes for this host say
  UTF-8 with BOM. I did not run the redirect, so this is unresolved rather than a finding.
- **The width of the residual marking window.** §5.3 calls it "a sub-second window" and no leg
  measured it. Its two `await` boundaries are `_record_attempt_safely` (a database insert, inside
  `generate_signal` after the tracked-dict write) and `directive_run_start` (measured at 9.6 ms
  execution plus 9.3 ms planning over three sequential scans, plan `:3106-3110`). Sub-second is
  plausible and unevidenced; the direction of the failure, which is the part that matters, is
  confirmed clean below.

## CHECKED AND CLEAN

- ⭐ **R8/R9's safety argument survives a direct attempt to refute it, and this was the single claim
  I was asked to break.** R9 says the residual window "can only over-deliver, never over-withhold".
  I could not produce the reverse case. Six routes tried, all dead ends, and each for a reason that
  is in the code rather than in the plan's prose:
  1. **The tracked dict and the marked dict are the same object.** `orchestrator.py:1765` stores
     `signal` itself, not a copy, and `:1814` returns that same object, so `_mark_reemission`'s
     mutation in `main.py` is visible through `get_tracked_signal` with no propagation step to fail.
  2. **`reemission_suppressed` truthy implies the initial broadcast was withheld**, because step 6c
     branches on the identical key on the identical dict, immediately after `_mark_reemission`
     writes it, and it branches *before* the LOW gate. The two cannot disagree.
  3. **Every fail-open path writes `False`, not `True`.** The `except` arm sets `cls = "unknown"`,
     and `_first_loop_broadcast_suppressed` only returns True for `reemission_class == "first"`.
  4. **The non-mech early return writes no key at all**, so `.get(...)` is `None`, which is falsy.
  5. **Nothing removes an entry from `_active_signals`**, confirmed by grep rather than taken from
     the plan: the only writes are `:1765` and `rehydrate_active_signals:4194`, and there is no
     `del`, `pop` or `clear` on it anywhere in the file. So the marker cannot be lost mid-life.
  6. **The loss cases that do exist all run the safe way.** A restart drops any signal older than
     the 24 h rehydration bound or not `ACTIVE`, and a lost entry makes `get_tracked_signal` return
     `None`, which *delivers*. That is the over-deliver direction again, not the reverse.
  The claim stands. The two sub-claims worth separating from it are that the window is "sub-second"
  (unevidenced, above) and that a rollback restores pings for already-withheld signals (it does not;
  see the note below, which is a property of rehydration and not a counterexample to R9).
- ⭐ **The §2 / §2Z quarantine holds everywhere except P86.** I resolved every cross-reference in
  every `derived` row of §2 - 33 rows: P3, P10, P16, P21, P34, P40, P43, P46, P49, P53, P64, P66,
  P69, P71, P79, P86, P87 and R1 to R16 - against §2's own numbering. All resolve inside §2 with §2's
  meaning except P86 (B-d). In particular P34's `P30` and R6's `P39`/`P42`/`P44`, which are the two
  most likely places for a rev 1 number to have survived, are correct. So B-d is a single repairable
  row and not evidence that the rebuild leaked generally.
- ⭐ **O4-9's flag default closes the `.env.prod` activation trap, and the plan reasons about it
  correctly.** I went looking for the failure where a rule ships defaulted off, `.env.prod` is on
  the do-not-touch list (`:200`) and §5.4 forbids the implementer writing it, so the rule deploys
  and never fires while step 12 and step 13 report on nothing. It is not there: `:1024` is
  `suppress_first_loop_delivery: bool = True`, and `:1036-1039` states exactly this reasoning,
  including that defaulting off would put activation behind D305's staged-deploy trap. Step 11's
  verify then expects **no** `AI_SUPPRESS_FIRST_LOOP_*` line in the container environment, which is
  the right assertion for a default-on flag. (The shape of that check is a separate minor, m-5.)
- **The bound direction agrees on both sides of the agreement check.** `classify_reemission`
  (`:1828`) is `"first" if seconds < FIRST_LOOP_SECONDS else "repeat"` and `rule_agreement`
  (`:2436`) is `"first" if float(secs) < FIRST_LOOP_SECONDS else "repeat"`. Same operator, same
  constant, so a row at exactly 660.0 s is `repeat` in both and there is no off-by-one at the
  boundary. I checked this specifically because B-a shows the plan's pasted code is not always right,
  and because a `<` against a `<=` here would have produced a false disagreement indistinguishable
  from M-d's.
- **Rule 7 is satisfied: no decision-shaped language survives from rev 1.** A case-insensitive grep
  over the whole plan for "the implementer decides / chooses / adds / picks / judges", "if in doubt",
  "use your judgement", "as you see fit" and "whichever" returns two hits, both the word "whichever"
  inside prose about deploy ordering (`:1057`, `:1100`), neither of them an instruction. Rev 1's
  worst class of defect is genuinely gone from the step text; what replaced it in three places is a
  step that is wrong rather than vague, which is B-a, B-e and B-f.
- **Every free name in step 1a's extracted function resolves at module scope.** `logger` is
  `logging.getLogger(__name__)` at `main.py:20`; `datetime` and `timezone` are imported at `:11`
  (which is what `_mark_reemission` needs too); `_low_tier_broadcast_suppressed` is module-level at
  `:805`; `ai_config`, `bot`, `snapshot` and `slot_at` are keyword parameters, so step 6c's
  `ai_config.suppress_first_loop_delivery` resolves; and at the call site `slot_at` is bound at
  `:5685` and `snapshot` is in scope. I checked this because a module-level extraction out of a
  closure is exactly where a missing name hides, and there is not one here.
- **Step 1's verify counts are correct and the pair distinguishes half-done from done.** The pattern
  `'"specialist_live"\] = True'` matches exactly one line today, `main.py:5799`;
  `main.py:860` is `"specialist_live": True,` and does not match. So the expected `1` after step 1
  is right, `2` really does mean 1b was skipped, and the second count
  (`_persist_and_deliver_live_signal`, expected `2`) is what catches the nothing-done state that the
  first count cannot see.
- **P42 is true including its second clause.** `frontend/src/features/intel/useSignalFeed.ts:121` is
  `ds.subscribe(product, 'SIGNAL_CREATED', (ev) => {` and `:123` is
  `if (card && belongsToProduct(card.instrument, root)) upsertCreated(product, card);`, so the frame
  really is consumed and really is upserted into the signal store. I checked because the row is
  labelled **measured** and its quoted grep output shows only the subscribe line, so the upsert half
  looked like an inference riding on a measurement. It is not; the evidence is two lines away.
- **A rollback does not restore lifecycle pings for signals already withheld, and that is correct
  rather than a defect.** `rehydrate_active_signals` writes persisted payloads into the dict
  verbatim (`:4194`), so a signal withheld before the rollback comes back carrying
  `reemission_suppressed=True` and its pings stay withheld with the flag off. I raised this as a
  candidate finding and then refuted it: the trader never received that signal, so continuing to
  withhold its target ping is the behaviour ruling 1 asks for, and delivering it would be the
  confusing case O4-7's docstring names. Recorded here rather than dropped.
- **`bd_session` cross-session visibility in step 3b is fine.** I suspected the arm's inserts would
  be invisible to `directive_run_start`. `src/booksmart/core/booksmart_data.py` commits on successful
  exit of `get_bd_session()` and the SQLite path uses `StaticPool`, so the in-memory database is
  shared. REFUTED, and recorded here rather than dropped.
- **`StagingMechDirectiveModel`'s NOT NULL set is satisfied by step 3b's `_rows` helper and by
  step 5b's `_seed_flip`.** `core/booksmart_data_models.py:280-349`.
- **O4-4 needs no import-block edit in `signals/repository.py`.** `:1-80` already imports everything
  the pasted function names, and `get_latest_signal` (the placement anchor) is at `:118`.
- **The delivery block step 1a reproduces is verbatim correct.** `main.py:5799-5827` matches.
- **"Five existing arms" in `tests/test_broadcast_gates.py` is correct.** Six tests, five gate arms
  (three `_low_tier`, two `_signal_update`), and the sixth is `_panel_block_with_age`.
- **P36 to P39 and P41 all resolve**, and rev 2's correction of adjudication A1 is right:
  `normalize_signal_summary` (`serializers.py:561-577`) applies `_PASSTHROUGH_KEYS` nowhere, its only
  passthrough being `if "episode_emission" in payload:` at `:575-576`.
- **O4-7's rewritten `_signal_update_broadcast_suppressed` preserves the existing body exactly.**
  `main.py:822-832` is reproduced statement for statement below the new first check, so the five
  existing arms do keep passing and the REVERSED and LOW semantics are unchanged. The new parameter
  is keyword-only with a default, as the plan claims.
- **P82, P83 and the golden-fixture insertion point are exact.**
  `config.py:221` is `broadcast_low_signals: bool = False   # env: AI_BROADCAST_LOW_SIGNALS`,
  `config.py:333` is `model_config = {"env_prefix": "AI_"}` with no `env_file`, and
  `tests/fixtures/golden_config_gc.json:52-53` is `"specialist_timeout_seconds": 110,` then
  `"value_reject_enabled": false,`. `test_config_golden_snapshot.py:184` serializes with
  `sort_keys=True`, and `specialist_timeout_seconds` < `suppress_first_loop_delivery` <
  `value_reject_enabled` alphabetically, so step 4d's insertion point is correct.
- **`_mark_reemission`'s `datetime.fromisoformat(signal["timestamp"])` is safe.**
  `orchestrator.py:1705` is `signal["timestamp"] = datetime.now(timezone.utc).isoformat()`, so the
  value is an offset-carrying string on every path. Premise P7 states it with that exact evidence.
  I went looking for the failure where the live dict holds a `datetime` and every test builds a
  string, which would make the rule fail open in production while every arm passes. It is not there.
- **Step 3d's mirror is real and its shapes resolve.** `serialize` is at `serializers.py:60`,
  `SignalGenerated` is at `core/types.py:824` with the five fields the helper passes,
  `normalize_signal_full(row)` reads `row["payload"]` at `:540`, and
  `tests/websocket/test_signal_bias_keys.py` really does define `_live_frame` at `:62` and
  `_history_frame` at `:74` with the same imports.
- **Step 3c's `_scrub_env` reasoning is correct.** `test_config_golden_snapshot.py:29-34` includes
  `"AI_"` in `_SCRUB_PREFIXES`, and both `AIConfig()` constructions are inside the test body.
- **Step 5b arm 5's monkeypatch target is right.** `_mark_reemission` imports
  `directive_run_start` inside the function, so patching
  `booksmart.signals.repository.directive_run_start` is resolved at call time; patching
  `booksmart.main` would raise `AttributeError`.
- **The `rule_suppressed` string comparison in step 8b is right.** psql writes booleans as `t`/`f`
  in CSV and `bool("f")` is `True`, which the plan calls out.
- **§0.5's do-not-touch list does not collide with any step.** The one entry a step comes close to
  is `orchestrator.py`, and §0.5 carves out `get_tracked_signal` explicitly and by step number; the
  golden fixture entry says "add the one key by hand", which is what step 4d does; `alembic/`,
  `frontend/`, `config/`, `skills/` and the three live-mount scripts are reached by nothing. Note
  that this is the audit answering "is anything forbidden actually required", not a claim that the
  list is complete.

## WHAT I VERIFIED AND HOW

| # | Command / read | Result |
|---|---|---|
| 0 | Bash probe 1 (unique file + `git rev-parse HEAD` + `wc -l`) | Bash DEAD: no file, no stdout |
| 0 | Bash probe 2 (fresh unique name) | Bash DEAD again: file ABSENT, no stdout |
| 0 | Bash probe 3 (`bashprobe3-b7e1f2a9.txt` + two impossible-empty commands) | Bash DEAD a third time; `Test-Path` False |
| 0 | Bash probe 4 (`bashprobe4-3c9d51ef.txt`, content minted this turn, + the same two commands) | Bash DEAD a fourth time; `Test-Path` False |
| 0 | Bash probe 5 (`bashprobe5-8e2f1a77.txt`, same two commands) | Bash DEAD a fifth time; `Test-Path` False |
| 0 | PowerShell `git rev-parse HEAD`, `(Get-Content AGENTS.md).Count`, `$PSVersionTable` | `d56d72b9` / `6a180b0b` / `529f190e` / `228213bd`, `1047`, `5.1.26100.9444` - PowerShell healthy throughout |
| 1 | PowerShell `git log --oneline -3 532d8516`, `git show --stat 532d8516` | rev 2 is `tasks(o4): rewrite the plan for a weak implementer` |
| 2 | PowerShell `git diff --stat 532d8516 HEAD -- tasks/o4-reemission-split-plan.md`, `git status --porcelain <path>`, line count | both empty, 3139 lines - the working copy IS the subject commit |
| 3 | Read `tests/conftest.py` (99 lines) | `bd_session` yields the MODULE; `pytest_collection_modifyitems` applies 30/300/900 s |
| 4 | Read `src/booksmart/core/booksmart_data.py` (190 lines) | `get_bd_session()` commits on success; SQLite uses `StaticPool` + `schema_translate_map` |
| 5 | Read `src/booksmart/core/booksmart_data_models.py:280-349` | `StagingMechDirectiveModel` NOT NULL set matches both seed helpers |
| 6 | Read `src/booksmart/signals/repository.py:1-80`, grep `get_latest_signal`/`get_signal_by_code` | `save_signal` `:41-67`, `payload=signal` `:60`; anchors at `:118` and `:339` |
| 7 | Read `src/booksmart/main.py:5755-5830` | delivery block `:5799-5827` matches step 1a verbatim |
| 8 | Read `src/booksmart/main.py:5660-5689` | loop at `:5667`, `_save_signal` import at `:5670` |
| 9 | Grep `_save_signal` in `src/booksmart/main.py` | exactly two hits, `:5670` (import) and `:5805` (only use, inside the deleted block) |
| 10 | Read `scripts/hooks/pre-commit` (84 lines) | four gates; encoding `:54`, Python early exit `:59`, ruff `:68`, comment budget `:78`, hygiene `:83` |
| 11 | Read `pyproject.toml:50-119` | `[tool.ruff.lint] select` includes `"F"`; size markers registered |
| 12 | PowerShell `python -m ruff check --no-cache --isolated --select F <scratch>` | `F401 'os.path.join' imported but unused`, exit 1 - function-local imports ARE flagged |
| 13 | Read `tests/test_broadcast_gates.py` (46 lines) | six tests, five of them gate arms |
| 14 | Read `src/booksmart/websocket/serializers.py:380-459`, `:520-589`; grep `^def serialize` | P36-P39, P41 confirmed; `serialize` at `:60`; `normalize_signal_full` reads `row["payload"]` |
| 15 | Read `src/booksmart/ai/orchestrator.py:1755-1824` and `:1692-1713` | tracked-dict write `:1765`, publish `:1768-1776`, return `:1814`; `signal["timestamp"] = ...isoformat()` at `:1705` |
| 16 | Grep `_on_event`/`serialize(event)` in `src/booksmart/websocket/server.py` | `serialize(event)` `:1066`, `json.dumps` `:1067`, `_buffer_message` `:1071` - the frame is frozen at publish |
| 17 | Read `src/booksmart/main.py:800-840` and `:5028-5060` | both gates verbatim; O4-7's rewrite preserves the existing body exactly |
| 18 | Read `tests/test_config_golden_snapshot.py` (279 lines) | `_serialize` uses `sort_keys=True` `:184`; `_SCRUB_PREFIXES` has `"AI_"` `:29-34`; four pre-existing tests |
| 19 | Grep the `ai` block of `tests/fixtures/golden_config_gc.json` | `:52` `"specialist_timeout_seconds": 110,` then `:53` `"value_reject_enabled": false,` - adjacent, so step 4d's insertion point is right |
| 20 | Grep `broadcast_low_signals`/`env_prefix` in `src/booksmart/config.py` | `:221` and `:333` exact, as P82 claims |
| 21 | Read `src/booksmart/core/types.py:820-849` | `SignalGenerated` five fields; `SignalUpdated` at `:833` with `signal_id` required |
| 22 | Read `scripts/sql/signal_directive_lag.sql` (53 lines) | both joins INNER (`:43`, `:50`), measurement instant `s.generated_at` (`:40`, `:46`), directive floor `:17`, `s` CTE selects no payload - the plan's whole-file replacement is justified |
| 23 | Read plan `:294-552` (section 2 and Appendix 2Z in full) | P86's `P30`/`P40` resolve to §2's own rows, which say something else entirely; 2Z's `P30`/`P40` are the intended ones |
| 24 | PowerShell: `(pipeline).Count` with 0, 1 and 2 matches; `$PSVersionTable` | `0`, **empty**, `2` on PS 5.1.26100.9444 - the N=1 hole is real |
| 25 | PowerShell: synthetic before/after CSV objects with one LEFT-join-added row | `$map[$_.id]` is `$null`, `$null -ne ''` is `True`, the added row is counted as a `run_start` difference |
| 26 | Grep `\)\.Count` in the plan | `:1222`, `:2497`, `:2498`, `:2503` unguarded; `:1316`, `:1317` correctly written `@(...).Count` |
| 27 | Read plan `:2789-3139` (the whole working-notes section) | W2.4 item 3 already records the pre-commit hook running ruff WITHOUT `--no-cache`; the leg-3 probe gives the 9.6 ms `directive_run_start` figure and the `2026-07-19` earliest directive row |
| 28 | Read `scripts/hooks/commit_msg_check.py` (193 lines) | `BODY_MAX = 72` `:30`; `_too_wide` `:78-95` exempts fenced blocks and over-long URLs only |
| 29 | PowerShell: all eight §4 commit messages written to files and run through `commit_msg_check.py` | **five exit 1**, all on `rule 6: wrap the body at 72`; steps 3, 5 and 10 exit 0 |
| 30 | PowerShell: `(Get-Content <plan>)[n-1].Length` over every commit-message line | widths read off the plan's own bytes, up to 76; confirms the refusals are not a transcription artefact |
| 31 | Read plan `:122-245` (§0 in full) | §0.7 `:239-240` asserts every §4 message "already passes"; §0.6 has seven STOPs and none covers a refused commit message |
| 32 | Read plan `:2691-2788` (§5 in full) and `:1019-1060` (O4-9) | §5.4 route 2 contradicts O4-9 `:1047-1048`; flag default is `True` at `:1024` |
| 33 | Read plan `:2239-2292` (step 6 in full) | `_mark_reemission` is added at 6b and called at 6c `:2264`, so a revert of step 6 removes the markers |
| 34 | Grep `_active_signals` across `src/booksmart/ai/orchestrator.py` | writes at `:1765` and `:4194` only; no `del`, `pop` or `clear` - R9's stated reason holds |
| 35 | Grep the service names in `docker-compose.yml` | `booksmart` `:2`, `booksmart-es` `:97`, `booksmart-nq` `:154` - the three §5.4 never names |
| 36 | Read plan `:2400-2530` (step 8b `rule_agreement` and its verify, in full) | the `derived` branch counts every fail-open `unknown` row as a disagreement |
| 37 | Read plan `:2662-2690` (step 13) and `:2712-2726` (§5.2) | disagreements "expected 0"; S6 covers step 8 only and S11 covers the share only, so no STOP covers a step-13 disagreement |
| 38 | Read plan `:795-844` (O4-5 `_mark_reemission` in full) | the `except Exception` arm writes `"unknown"`; the written-out body carries NO import for `directive_run_start` |
| 39 | Read plan `:2368-2405` (step 8a's SQL) | `rule_class` is `payload->>'reemission_class'` `:2380`; `seconds_since_flip` is computed from the directive table `:2392`; both joins LEFT |
| 40 | Read plan `:1813-1829` (`classify_reemission`) | `seconds < FIRST_LOOP_SECONDS`, the same operator `rule_agreement` uses - no boundary mismatch |
| 41 | Read plan `:194-245` (§0.5 to §0.7) and grep `5\.2\|0\.6` over the plan | `:124` says re-read §0.6 before every step, `:179` routes defects to §0.6; §5.2 is cited from nowhere in §0 or §4 |
| 42 | Grep the plan for decision-shaped language, case-insensitive | two hits, both "whichever" in deploy-ordering prose; no rule-7 survivor |
| 43 | Read `tests/test_broadcast_gates.py` in full | P75 true in all three claims: 46 lines, both gates, both `_signal_update` arms at `broadcast_low=False` |
| 44 | Grep `SIGNAL_CREATED` in `frontend/src/features/intel/useSignalFeed.ts` | `ds.subscribe(...)` `:121` and `upsertCreated(product, card)` `:123` - P42 true including its second clause |
| 45 | Grep `^logger =` and `^from datetime import` in `main.py`; grep `slot_at`/`snapshot.cycle_id` | `logger` `:20`, `datetime`/`timezone` `:11`, `slot_at` bound at `:5685` - every free name in step 1a resolves |
| 46 | Read `scripts/reemission_split.py:855-877` | the "four-line loader" is five lines from `if args.lag_path:` and six counting the `lag` declaration the replacement re-declares |
| 47 | Read plan `:1235-1350` (step 1 in full) | `ai_config` IS a keyword parameter, so step 6c's `ai_config.suppress_first_loop_delivery` resolves |
| 48 | Grep `specialist_live` in `src/booksmart/main.py` | one line matches the verify's pattern (`:5799`); `:860` is `"specialist_live": True,` and does not - the expected `1` is right |
| 49 | Read plan `:2020-2060` (step 5b arms 1-3) | arm 1 asserts on the persisted payload, so a withheld branch placed above the save fails the test - which is why M-f is a major, not a blocker |
| 50 | PowerShell: re-ran the subject-invariance check after HEAD moved to `529f190e` and again at `228213bd` | `git diff --stat` 0 lines, `git status --porcelain` 0 lines, 3139 lines - citations still resolve |

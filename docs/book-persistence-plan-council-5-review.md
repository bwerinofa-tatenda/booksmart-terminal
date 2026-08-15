# Council gate 5 - `tasks/book-persistence-plan.md` rev 6

```
STATUS: COMPLETE, 2026-08-15. Both council legs ran; neither was degraded or dropped.
        All four write points were written in order, and leg B's raw output was
        appended at write point 3 BEFORE the first finding from either leg was
        verified. Consolidation is write point 4, at the end of this file.
        This block was first written BEFORE any verification, so that an interruption
        would have left an artifact rather than nothing.
SUBJECT: tasks/book-persistence-plan.md, rev 6, AT COMMIT a7ed212.
         Every line number `plan:NNNN` in this report resolves against
           git show a7ed212:tasks/book-persistence-plan.md
         and NOT against the working copy. See INCIDENT below: the working copy drifted
         +45 lines during this gate.
GATE:   council gate 5, scope A-D33 plus the dispatch-time third axis.
        Axis 1: every section rev 5 and rev 6 changed.
        Axis 2: composition (C-before-A, red-before-green inside A3, schedule DAG).
        Axis 3: is the stale-reference sweep complete, and does every section that
                RESTATES a decision agree with the section that MAKES it.
LEGS:   A = opus (this agent, blind, first). Written at write point 2, below.
        B = codex gpt-5.6-sol at xhigh, read-only. Raw output appended VERBATIM at
            write point 3, before any finding from either leg was verified.
        Scratch: the pinned subject was extracted to
          C:\Users\TATEND~1\AppData\Local\Temp\gate5\plan-a7ed212.md
          (md5 7ab4eb6f92886629af3bbc312886313b, 3294 lines) and all citations
          re-derived against it.
VERDICT: two answers, one per release state.
         RELEASED (Part C C0-C3, Part A A0-A2)  = SHIP. One major (F10) and one minor
             (F15); neither touches schedule row 1, which is what starts today. Fix
             both alongside the contested list rather than holding row 1 for them.
             This departs from leg B, which returned FIX-FIRST on this half; the
             departure is argued in the disagreement table.
         CONTESTED (Part A A3-A7)               = FIX-FIRST. NOT RELEASED. Two
             blockers and nine majors. Both blockers sit inside the two decisions rev
             6 added: A3 step 5 cannot implement A-D34 (F1), and A-D32's own
             prescribed shutdown code can skip the flush it exists to guarantee (F2).
             Both legs reached FIX-FIRST here independently.
CULL:    leg A 24 raw -> 11 self-refuted -> 13 carried.
         leg B 17 raw ->  8 self-refuted ->  9 carried.
         22 combined -> 5 deduplicated -> 19 verified. One leg B sub-claim refuted by
         leg A; three severities changed by adjudication.
```

---

## INCIDENT: the subject file changed underneath this gate

Recorded first because it changes how every citation in this report must be read, and
because AGENTS.md makes an artifact-integrity problem a thing to raise in the turn it is
noticed rather than a schedule item.

Two probes issued in the **same message block** straddled a write to the subject file. ⚠️ *This line
first said "a write by the other session", which contradicts the correct attribution nine lines
below; corrected by the main session on receipt. The write was the MAIN session's, `0d62ce9`, and it
was announced in advance in the very block that drifted, so this is not a torn read between two
sessions and nothing was lost.* The probes:

| probe | line 1005 resolved to | file length |
|---|---|---|
| `grep -n` (ran first) | `` | `:353` | The C-before-A rationale … `` | 3294 |
| `Read` (ran second) | `` | `:204` | A2 phase header … `` | 3339 |

That is a live torn read, of exactly the shape `two-sessions-one-working-tree` describes.
`git status` then showed ` M tasks/book-persistence-plan.md`, +51/-6 against `a7ed212`.
The drift is the main session appending a `DONE` field and rewriting `STATUS`/`NEXT` to
record that gate 5 is in flight. It is benign in content, and the added text itself warns:

> ⚠️ EVERY LINE NUMBER IN THAT REPORT IS AGAINST a7ed212 … Resolve a citation with
> `git show a7ed212:tasks/book-persistence-plan.md`

**Handling.** The subject was pinned by extracting `a7ed212` to a scratch file and
re-deriving every citation against it. Findings below are against the commit the operator
named, not against the working copy. Nothing in the drift touches any section this gate
examines, so no finding changes.

---

## Write point 2 - LEG A (opus), blind, before any Codex output

Raw candidate count: 21. After self-refutation: **13 carried forward** (2 blocker, 5 major,
6 minor), **8 refuted by my own leg** and listed as such at the end of this section. Verified
by running: `git show` at three commits, `grep` over `alembic/versions/`, and `Read` of the
live `main.py`, `test_migrations_timescale.ps1`, `monitoring/service.py` and
`test_monitoring.py`.

### Leg A blockers

**A-B1 - `plan:2540-2542` (A3 step 5, third bullet) contradicts A-D34 three times over, and
it is gate 4's blocker B5 reopened in the same step.**

Step 5's opening at `plan:2526-2528` correctly commands the option-1 form:

> **Apply O2's four-part change exactly as written there, part 4 included**, which is the
> option-1 form: `$revertTo = '0021'`, `Invoke-Alembic @('downgrade', $revertTo)`,
> `Assert-HeadRevision $revertTo`.

Fourteen lines later the same step says:

> - Add `Assert-0035Reverted`: after `downgrade -1`, the table is gone, both jobs are gone, and
>   0022's objects are **still present**. Replace the `Assert-0022Reverted` call in the idempotence
>   block (`:348-372`) with this, keeping 0022's object assertions where they still hold.

Three separate inversions:

1. **`downgrade -1` is the operation option 1 deletes.** Under A-D34 the harness downgrades
   to `0021` by revision.
2. **"0022's objects are still present" is exactly backwards.** After `downgrade 0021` from
   head `0034`, migration 0022 has been unwound, so `staging_mech_directives` and
   `regime_transitions` are **gone** and `signal_attempts.decision_json` is **dropped**
   (`scripts/test_migrations_timescale.ps1:241-248` asserts precisely that they are absent).
   The sentence is true only of the `downgrade -1` world it was written for.
3. **"Replace the `Assert-0022Reverted` call … with this" deletes what A-D34 preserves.**
   A-D34 at `plan:2079` states as a property of option 1: "`Assert-0022Reverted` stays
   meaningful". Part 4 as written at `plan:531` keeps calling it. Step 5 instructs its removal.

An implementer following step 5 verbatim produces a harness that (a) asserts 0022's objects
are present at a revision where they cannot be, so it goes red on its own new assertion, and
(b) has lost the `Assert-0022Reverted` call that A-D34 sold as surviving. That is the same
step, the same bullet and the same failure mode as gate 4 blocker B5.

*Fix:* rewrite the bullet as: after `downgrade $revertTo`, `heatmap_columns` is gone and both
its jobs are gone; **keep** the existing `Assert-0022Reverted` call at `:350` unchanged, and
call `Assert-0035Reverted` **in addition to** it, not instead of it.

**A-B2 - `plan:2734-2741` (A-D32's prescribed shutdown code) can skip the final flush, which
is the exact outcome A-D32 exists to prevent.**

The prescribed block:

```python
if sampler_task:
    sampler_task.cancel()
    try:
        await sampler_task
    except asyncio.CancelledError:
        pass
```

It is inserted into the `finally:` at `src/booksmart/main.py:6194`, ahead of `:6226-6234`.
Three defects:

1. **A non-`CancelledError` exception propagates out of `finally:` and skips the flush.**
   `sampler_task` is created at startup and only awaited at shutdown. If the sampler died
   earlier (bad book, arithmetic error in the tier chain, a `writer.add` raising), the task is
   done and holds that exception; `.cancel()` on a done task is a no-op and `await` re-raises.
   The raise leaves the `finally:` block immediately, so `batch_writer.stop()` and the awaited
   `flush_once()` at `:6226-6234` never run. A-D32's stated purpose is that "the flush is the
   last thing to touch the queue"; its own code can make the flush not happen at all.
2. **No timeout.** The writer's await three lines below is
   `await asyncio.wait_for(batch_writer_task, timeout=5.0)` with a `TimeoutError` arm that
   falls back to `.cancel()`. The sampler's await is unbounded, so a sampler whose cleanup
   blocks hangs shutdown forever. The plan compares itself to the writer's pattern at
   `plan:2752-2757` and then does not adopt its hardening.
3. **No done-callback.** Every other background task here carries
   `add_done_callback(log_background_task_exception(...))` (`main.py:5786-5789`, and A-D28
   makes a point of that site being load-bearing). `sampler_task` is specified with none, so
   a sampler that dies is silent until shutdown, where per (1) it then kills the flush.

*Fix:* `except (asyncio.CancelledError, Exception): logger.warning(...)` around the await, or
`await asyncio.wait_for(asyncio.shield(...)…)`; simplest correct form is
`try: await sampler_task except asyncio.CancelledError: pass except Exception: logger.warning("heatmap.sampler_shutdown_error", exc_info=True)`,
plus a `timeout` and the done-callback. And the red test at `plan:2769-2777` should gain a
case where the sampler task is already failed, since the current one only drives a healthy
sampler.

### Leg A majors

**A-M1 - `plan:2077`, `plan:2742`, `plan:2752`: "thirteen producer tasks" is wrong against the
code and self-inconsistent inside one decision.**

Measured at HEAD by `Read` of `main.py:6193-6237`:

- The producer-cancel run starts at **`:6196`** (`feed_task.cancel()`), not `:6206`.
- `:6196-6220` cancels **22** tasks.
- `:6206-6220`, the range the plan actually cites, cancels **12**: `hedging`, `regime_ws`,
  `cob_ws`, `volume_profile_ws`, `killzone_ws`, `signal`, `placement_path_flush`,
  `regime_transition`, `monitoring`, `recorder`, `manual_brief`, `options_stream`.

A-D32 says "cancels thirteen producer tasks" and then, ten lines on, "why it AWAITS when the
other **twelve** do not". Those cannot both be true of the same set. Neither matches the code.
`docs/heatmap-feasibility.md` §70.5 carries the same "thirteen", so the error is in the
measurement record as well as the plan.

*Fix:* state the range as `main.py:6196-6220`, the count as twenty-two, and make the
"why it awaits" sentence say "the others".

**A-M2 - `plan:1938-1941`: success criterion 2 still names the leg A-D34 deletes, and still
says the ruling is pending.**

> **`scripts/test_migrations_timescale.ps1` passes with `public.heatmap_columns` in its expected
> table list**, including the `downgrade -1` and re-upgrade idempotence legs (M4, m10). This
> criterion cannot be met until the operator rules on the harness's pre-existing red state, which
> A0 surfaces and does not fix.

Both halves are stale after A-D34: there is no `downgrade -1` leg under option 1, and the
operator ruled on 2026-08-15. Criterion 2 is the definition of done for the whole of A3 and is
what schedule row 7g closes, so a stale definition of done is not cosmetic.

**A-M3 - `plan:695` and `plan:673`: rev 5's "every anchor re-derived at a named commit" is
false for at least three anchors, and one cell contradicts itself.**

Verified by `git show 27c3c4e:<file> | grep -n`, the commit rev 5 names:

| plan says | actual at `27c3c4e` (and at HEAD) |
|---|---|
| gauge loop `monitoring/service.py:728-740` | loop at `:754`, gauge name at `:766` |
| `_collect_recorder_metric` at `:675` | `:681` |
| `tests/test_monitoring.py` assertion "at `:1208`" | `size_keys` `:1238`, `assert len(size_keys) == 8` `:1242` |

`monitoring/service.py` last changed at `3152d00` (2026-08-15 07:39), which `git merge-base
--is-ancestor` confirms is an ancestor of `27c3c4e` (12:20). So the file was already in its
current shape when rev 5 claimed to re-derive against it: these were not correct-then-drifted,
they were wrong at the named commit.

Worse, `plan:673` gives **two different anchors for the same assertion in one cell**:
`tests/test_monitoring.py:1238-1242` (correct, introduced as the rev 5 correction) and then
"Re-verified at HEAD: the assertion is at `:1208`" (wrong). The correction and the
re-verification of the correction disagree.

This matters beyond tidiness because gate 4 blocker B4 was *about* stale anchors, minor 17 is
*the finding about stale monitoring anchors*, and the fix for it carries stale anchors.

**A-M4 - `plan:2075` and `plan:680`: A-D30's "blast radius A4 step 5 only" is contradicted by
the schedule, which strands six phases on a failed C2.**

A-D30 closes with "**blast radius A4 step 5 only**", restated at `plan:680` as "It blocks A4
step 5 only". Traced through the schedule at `plan:3262-3276`:

```
row 5  (C2, STOP GATE)
  └─ row 9a (A4 step 5)   blocked by "step 5 (C2) PASSING"
       └─ row 9b (A4 step 6)
            ├─ row 9w (A4 step 7)
            └─ row 10 (A5)  ─ row 11 (A6) ─ row 12 (A7)
```

A failed C2 therefore stalls A4 steps 5, 6 and 7 and the whole of A5, A6 and A7, six units,
not one step. A-D30's own body softens this ("the operator decides at that point whether to
switch it on"), but the blast-radius line is what an implementer reads when planning around a
STOP gate, and it understates the exposure by a factor of six.

Secondary, and possibly the real defect: **row 10 (A5, the read path) should probably not
depend on 9b at all.** A5 builds `get_heatmap_columns` with tests; it needs stored rows, which
a fixture supplies. Making the read path wait on a 24-hour three-product harvest is what
creates the transitive stall in the first place.

*Fix:* either restate the blast radius as "A4 step 5 and everything downstream of row 9a", or
decouple row 10 from row 9b and restate it as "A4 steps 5 to 7".

**A-M5 - the stated coverage cost of option 1 is wrong in three documents, and it overstates
the loss.**

`docs/heatmap-feasibility.md` §70.7 ("no migration's downgrade between `0023` and `0034` is
exercised, nor any future one"), `docs/implementation-order-2026-08-15.md` §D-A ("none of their
downgrades is exercised"), and A-D34 at `plan:2079` ("a defect in a later migration's own
downgrade is not covered by it").

Measured: `alembic downgrade 0021` from head `0034` **executes** every downgrade from 0034 down
to 0022 in order, and `upgrade head` re-applies them. I read all twelve downgrade bodies for
0023-0034; all are present and plain. So a later migration whose `downgrade()` raises **is**
caught by the harness, and loudly. What is genuinely lost is (a) per-revision assertion of the
intermediate state, and (b) the "roll back only the newest migration" property that made the
leg a targeted check of the head migration.

The direction is safe, since the record understates coverage rather than overstating it, but §70.7
frames itself as stating the cost precisely *because* "a harness that looks repaired is worse
than one that is visibly red", and it is imprecise in the one paragraph whose job is precision.

*Fix, in §70.7 first since it outranks the plan:* "every downgrade from 0034 to 0022 is now
executed on the way to `0021` and re-applied on the way back, so a downgrade that raises is
still caught; what is no longer covered is per-revision assertion of the intermediate state,
and the property that the leg exercised the head migration alone."

### Leg A minors

**A-m1 - `plan:2535-2542`: `Assert-0035Applied` is never called on the re-upgrade leg.**
`scripts/test_migrations_timescale.ps1:364-371` re-asserts 0015 through 0022 after
`upgrade head`. Step 5 says to add `Assert-0035Applied` and `Assert-0035Reverted` but never
says to add the former to that block, so 0035 alone is not re-verified after the round trip.

**A-m2 - `plan:2079`: "`Assert-0022Reverted` throws at `:243` instead of `:219`".**
`Assert-0022Reverted`'s own revision check is `:239-240`; `:219` belongs to
`Assert-0022Applied`, a different function. `:243` is correct only *after* O2's part 3 deletes
the revision check, which is true in the intended sequence, but the sentence attributes `:219`
to the wrong function.

**A-m3 - `plan:2730-2731`: two mutually exclusive insertion points in one sentence.**
"a NEW statement immediately before the `if writer:` block at `main.py:6226`, **and** inside the
existing producer-cancel run at `:6206-6220`". `await ws_server.stop()` (`:6221`),
`capture_recorder.disconnect()` (`:6223`) and `coverage_tracker.flush_final()` (`:6225`) sit
between the two locations. Both satisfy A-D32's stated invariant, so no wrong outcome follows,
but the step whose entire subject is ordering does not say where the statement goes.

**A-m4 - three further unswept restatements of the pre-A-D34 world.**
`plan:2638-2639` (A3 step 9: "including the `downgrade -1` and re-upgrade idempotence legs"),
`plan:3059` ("that criterion stays unmet until the ruling arrives" - the ruling arrived), and
`plan:3064` ("The harness exercises `downgrade -1` on a throwaway container"). With A-M2 that is
four places restating the mechanism O2 chose against, after rev 6's sweep reported "17 further
places reading O2 as open swept". **This is the direct answer to axis 3: the sweep swept the
open/closed STATUS of O2 and did not sweep the MECHANISM it closed on.**

**A-m5 - `plan:2653` vs `plan:3273`: effort banner mismatch.** A4's banner says the phase runs
at `xhigh` "because this phase edits the live startup and shutdown path … and then turns the
store on in production". Schedule row 9w gives A4 step 7 `high`. Defensible on the merits (step
7 is a read-and-record weekend test), but it is the same self-contradicting-banner shape gate 4
raised as B2, and neither section acknowledges the other.

**A-m6 - `plan:1005`: verdict cell still asserts O3 is open.** "**Keep, and now an open operator
item** | O3". O3 closed as A-D30. Mitigating: the cell sits in a table auditing rev 1 from rev
4's viewpoint, so it can be read as a historical verdict; the word "now" and the present-tense
"O3 puts that in front of the operator" push it the other way.

**A-m7 - `plan:3271`: "step 8 where it exists" is ambiguous.** Row 9a's blockers read
"**step 5 (C2) PASSING**, then step 9, and step 8 where it exists". In the schedule's own
namespace "step 8" is row 8 (C3 step 14, the harvest). In A3's namespace "step 8" is migration
0035, which row 9a already requires transitively through 7m. An implementer cannot tell which,
and the two have different meanings for whether C2 failing removes the blocker.

### Refuted by leg A itself (8 of 21 candidates)

| candidate | why it does not survive |
|---|---|
| C3 steps 1-7 are missing from the schedule | Part C numbers continuously across C0-C3, so C3 is steps 8-14; rows 4, 6a and 8 cover them |
| the schedule's dependency graph has a cycle | traced 1→{2,3,3p,4}→…→12; acyclic, and every row reachable from row 1 |
| `downgrade 0021` breaks `Assert-0020Applied` via 0025's instrument revert | 0025's `_TABLES` is `staging_specialist_findings`, `staging_fusion_panels`, `staging_market_briefs` - `market_briefs` and `brief_failures` are not in it |
| `downgrade 0021` breaks `Assert-0016Objects` via a later compression change | the 14-day `trades`/`minute_bars` widening and the `session_cvd`→`window_cvd` rename both live in migrations ≤0016; `grep` over `0023`-`0034` finds neither |
| `downgrade 0021` breaks the 0015/0017/0018/0019 assertions | `grep -l` over `0023`-`0034` for every asserted object returns only 0024 (a `system_metrics.value` type widening that leaves the PK alone) and 0025/0026 (staging-only) |
| `Assert-0022Reverted`'s `'0021'` literal breaks under option 1 | option 1 lands on exactly `0021`, so `:239-240` holds; option 1 works even *without* part 3 deleting the revision check |
| A-D34 reintroduces the staleness B5 was about | `'0022'` claimed to be the head and went stale when the head moved; `'0021'` names "the revision below 0022", a fact about chain history that cannot stop being true. The plan's own defence is correct |
| A-D28's `flush_once` anchors are stale | verified at HEAD: `flush_once()` called at `batch_writer.py:257`, `:259`, `:262`, defined at `:264`; `rg` finds no other caller. Correct as written |

### Leg A verdict, written before seeing leg B

- **RELEASED scope (Part C C0-C3, Part A A0-A2): SHIP.** No leg A finding lands inside it. A0's
  surfacing of the pre-existing harness red is intact, and the harness assertions A0 depends on
  were re-read directly.
- **CONTESTED scope (A3-A7): FIX FIRST.** Two blockers, both inside the released-by-this-gate
  path: A-B1 makes A3 step 5 unimplementable as written, and A-B2 makes A-D32's own code able to
  skip the flush it exists to guarantee.

---

## Write point 3 - LEG B (codex `gpt-5.6-sol`, effort `xhigh`), raw, appended before any verification

**Provenance.** Dispatched 2026-08-15 from this agent with the flags as separate ARGV tokens ahead of
the positional prompt: `task --model gpt-5.6-sol --effort xhigh "<prompt>"`. Read-only; no `--write`
was passed. Codex thread id **`01a00562-89c8-7332-8c3a-c586e9bc0715`**. One run only; there is no
second run and nothing was discarded.

- Dispatch prompt, verbatim: `C:\Users\TATEND~1\AppData\Local\Temp\gate5\prompt.txt`
- Untouched raw output including the harness log: `C:\Users\TATEND~1\AppData\Local\Temp\gate5\codex-leg-b.txt`

**A first dispatch failed and is recorded rather than hidden.** Background task `badwlpgsk` died with
`unexpected EOF while looking for matching quote` before Codex was reached: the prompt was passed
through a single-quoted heredoc and the background wrapper re-quotes the command, so the heredoc
delimiter broke the outer quoting. No model ran, no output was produced, and nothing was chosen
between two runs. The prompt was then written to a file and passed with a command substitution, which
is the run below.

**Three mechanical normalisations, declared, and no others. No wording is changed, nothing is
reordered and nothing is dropped:** the 227 `[codex]` harness progress lines (tool-call chatter,
carrying no review content) are omitted and remain in the untouched file named above; em dashes are
normalised to a spaced hyphen for this repo's punctuation rule; curly quotes and apostrophes are
straightened, which is the same normalisation gate 4's section 2A applied.

**Reading note, not a change to the output.** Every `##` heading between this line and
"Write point 4" is Codex's own, written by leg B. Its heading levels are left exactly as
it produced them rather than demoted, because demoting them would be a fourth normalisation
and only three were declared.

---

## Verdicts

- **RELEASED, Part C plus A0-A2: FIX-FIRST.** The implementation design remains startable, but A0 still contains an executable STOP and operator handoff that A-D34 explicitly discharged. A reader following the plan literally would stop immediately.
- **CONTESTED, A3-A7: FIX-FIRST.** Two blockers remain: A3's migration test combines incompatible downgrade boundaries, and A4's shutdown test does not deterministically pin the lost-row defect. This half also still requires a passing gate by A-D33.

All plan line numbers below refer to `a7ed212`.

## Findings

1. `tasks/book-persistence-plan.md:2540` - **Blocker** - A3 step 5 cannot implement A-D34 as written. It first requires the fixed `downgrade 0021` leg, then prescribes `Assert-0035Reverted` "after `downgrade -1`," requires 0022's objects to remain, and replaces `Assert-0022Reverted`. At revision 0021, 0022's objects must be absent; after `-1` from 0035, the database is at 0034 and `Assert-0022Reverted` is inapplicable. These are different boundaries collapsed into one block. **Suggested fix:** retain the fixed 0021/0022 leg and its assertion. Add a separate 0035/0034 leg: downgrade explicitly to 0034, assert head 0034 and `Assert-0035Reverted`, re-upgrade to head, assert the computed head and `Assert-0035Applied`. Do not replace `Assert-0022Reverted`.

2. `tasks/book-persistence-plan.md:2769` - **Blocker** - The prescribed B6 test does not deterministically force an enqueue after the writer's final flush. "Mid-period and would emit again" provides no barrier proving that the sampler reaches `emit` after `writer.stop()`; with `cancel()` removed, the assertions can run before the late emission. The plan even permits the drop-await mutation not to be killed at lines 2780-2783, contrary to the binding mutation requirement. **Suggested fix:** use events/barriers around the sampler's pre-emit point and the writer's final flush. Release the sampler only once the mutant shutdown has completed the flush, then assert that every sampler-produced row reached the fake session. Both removal of `cancel()` and removal of `await` must fail deterministically.

3. `tasks/book-persistence-plan.md:3265` - **Major** - The blocker graph omits the mutex the plan declares at lines 3216-3221. Row 6a performs C3's `config.py` and `main.py` edits; row 7 includes A3 steps 6 and 7 on those same files. Row 7 depends only on gate 5 and row 6b, so both rows may run concurrently. This contradicts the schedule's rule that blocker columns are authoritative and risks torn edits in the shared tree. **Suggested fix:** split row 7 into independent tests/model work and shared-file wiring. Block the shared-file row until row 6a has either completed or been formally skipped following a failed C2 gate.

4. `tasks/book-persistence-plan.md:2730` - **Major** - The exact shutdown block can prevent writer teardown. If `sampler_task` has already failed, or cancellation cleanup raises an ordinary exception, `await sampler_task` propagates past the `finally` block before `writer.stop()` and its final flush at `src/booksmart/main.py:6226-6234`. Unlike the writer task at `main.py:5786-5789`, the plan gives the sampler no done-callback or other early exception handling. Its insertion point is also contradictory: it cannot be both "inside" the cancel run ending at 6220 and "immediately before" the writer block at 6226. **Suggested fix:** place it explicitly after line 6220 and before `await ws_server.stop()`. Suppress `CancelledError`, log ordinary task failures, and guarantee writer teardown still runs.

5. `tasks/book-persistence-plan.md:2299` - **Major, RELEASED half** - A0 still instructs the implementer to run the known-red harness, STOP, hand the issue to the operator, and "Do not apply it" at lines 2300-2305. Schedule row 2 at line 3258 says a re-run still performs that handoff. That directly contradicts A-D34 and the "handoff is discharged" correction at line 2308. It also repeats the superseded diagnosis that the repair is simply two moving literals. **Suggested fix:** turn this into a historical baseline note, state that A-D34 discharged the STOP, and direct execution onward without another operator handoff.

6. `tasks/book-persistence-plan.md:354` - **Major** - The claimed stale-reference sweep is incomplete. Live assertions still state closed items are open:

 - O2: lines 131-133, 354-356, 679, 2299-2305 and 3258.
 - O1/R1: lines 764, 2027-2028, 3027-3030 and 3132-3133.
 - O3: line 1005.
 - Line 679 additionally says A-D34 contains "no literal" and still names only steps 5 and 9, despite `$revertTo = '0021'` and step 8 joining the dependency.

   The A7 instruction at line 3027 is operationally significant: it says to stop with no consumer, while D24 assigns the reader to POC Phase 3. **Suggested fix:** replace live open-state assertions with closed-state text; preserve old wording only where explicitly quoted as history. Make A7's terminal handoff point to D24.

7. `docs/heatmap-feasibility.md:7221` - **Major** - The authoritative coverage description is false, and the plan repeats it at lines 544-549 and 2079. A downgrade from head 0034 to 0021 necessarily invokes every downgrade from 0034 through 0022; after A3 it also invokes 0035's downgrade. Those downgrades are therefore *exercised*. What is missing is a migration-specific postcondition at each intermediate boundary. Exceptions and many re-upgrade collisions are already detected; silent semantic errors may not be. **Suggested fix:** amend the feasibility record, the implementation-order restatement, and A-D34 to say: "later downgrades are executed as a chain but are not individually postcondition-asserted or isolated." That is the precise residual gap.

8. `tasks/book-persistence-plan.md:239` - **Minor** - The sweep summary says five contested rows reach gate 5 directly and five through predecessors. The table has six direct rows: 7, 7h, 9, 10, 11 and 12; five inherited rows: 7m, 7g, 9a, 9b and 9w. **Suggested fix:** change "five directly" to "six directly."

9. `tasks/book-persistence-plan.md:673` - **Minor** - The same row first gives the corrected monitoring assertion at `tests/test_monitoring.py:1238-1242`, then claims it was reverified at `:1208`. **Suggested fix:** remove the stale `:1208` assertion and retain the verified 1238-1242 anchor.

## A-D34 answers

**(a) Does the four-part rewrite make the current harness pass?** Yes, considered independently from A3 step 5.

At head 0034:

1. `upgrade head` lands on 0034.
2. `Assert-HeadRevision $repo.Head` passes.
3. Existing object assertions through 0022 pass.
4. `downgrade 0021` executes downgrades 0034 through 0022 and lands on 0021.
5. `Assert-HeadRevision '0021'` passes.
6. `Assert-0022Reverted` sees 0022's objects absent, while `Assert-0021Applied` and the 0015-0020 assertions remain valid.
7. `upgrade head` reapplies 0022 through 0034.
8. The final object assertions pass.

A final `Assert-HeadRevision $repo.Head` after the re-upgrade would improve completeness, but its absence does not reproduce B5.

**(b) Is its stated coverage gap exact?** No. It is smaller than stated. Later downgrade functions are executed, and throwing failures or many non-idempotent reversions are detected. They lack individual semantic postcondition assertions.

**(c) Does A3 step 5 agree with A-D34?** No. Finding 1 is the direct contradiction.

## Candidate findings refuted

- **D24 missing or disagreeing with A-D31:** refuted. `docs/heatmap-poc-plan.md:994-1022` explicitly assigns the history reader to Phase 3 and identifies A7 as the producing half.
- **A-D30 expanding beyond A4 step 5:** refuted. Schedule row 9a alone gains the C2-pass dependency; A1-A3 and A4 steps 1-4 remain independent.
- **Migration running before its red assertion:** refuted at schedule level. Rows 7h → 7m → 7g correctly order the harness assertion, migration, then green run. The remaining defect is the contradictory assertion content.
- **A cycle in the schedule:** refuted. The named blocker graph is acyclic. Its defect is the missing shared-file mutex.
- **Gate 5's scope or numbering being incoherent:** refuted. A-D33 matches the requested three axes, and surviving "fourth gate" references are historical correction text.
- **A-D34 part 4 still reproducing gate 4 B5:** refuted by the statement-by-statement walk above.
- **A-D32's fundamental ordering being wrong:** refuted. Cancelling and awaiting the producer before stopping the writer is correct. The defects are exception-safe teardown, precise placement, and the non-pinning test.
- **The historical rev-5 O2 paragraph being a stale current assertion:** refuted. Where explicitly labelled as rev-5 history, it is legitimate; the live imperatives and status assertions listed in finding 6 are not.

## Open questions

- I did not execute the proposed migration rewrite because it does not yet exist and this review was report-only. The pass determination is a full static walk of the script and migration chain.
- I could not run the prescribed shutdown mutation because neither the sampler wiring nor the proposed test exists. The missing deterministic barrier is visible in the test specification itself.

No files were edited.

---

## Write point 4 - CONSOLIDATION

Every finding below, from **both** legs including my own, was tried against the actual code and the
actual documents before it was allowed to stand. Sources: `opus`, `codex`, `both`.

### The cull, stated per leg

| | raw candidates | self-refuted | carried into consolidation |
|---|---|---|---|
| leg A (opus) | 24 | 11 | 13 |
| leg B (codex) | 17 | 8 | 9 |
| combined | 22 | 5 deduplicated as the same finding | **19 verified** |

Nineteen findings survive. Nineteen were refuted (eleven by leg A against itself, eight by leg B
against itself), one leg B sub-claim was refuted by leg A during cross-check, and three findings had
their severity changed by adjudication. The refutations are listed in full at the end, because a
council that refutes nothing has not looked hard enough and a council that hides what it refuted
cannot be audited.

### Verdicts, one per release state

**RELEASED (Part C C0-C3, Part A A0-A2): SHIP.** No blocker lands in this half. It carries one major
(F10) and one minor (F15), and **neither touches schedule row 1**, which is what starts today. Fix
both in the same pass as the contested fix list; do not hold row 1 for them.

**CONTESTED (Part A A3-A7): FIX-FIRST. This gate does not release A3 to A7.** Two blockers and nine
majors, and the two blockers are both inside the two decisions rev 6 added. A3 step 5 as written
cannot implement A-D34, and A-D32's own prescribed code can skip the flush A-D32 exists to guarantee.
Both legs reached FIX-FIRST here independently.

**I depart from leg B on the released half**, which returned FIX-FIRST on the strength of its finding
5 (A0's live STOP imperatives). Adjudicated below as a minor: the correction sits four lines under the
imperative inside the same numbered step, and schedule row 2 already marks the handoff `RELEASED,
done`, so an implementer who follows the text literally records the throw and moves on. The practical
outcome is correct; the prose is muddled. That is not a reason to hold a released half.

### Findings

**F1 [both] BLOCKER - `plan:2540-2542` (A3 step 5, third bullet) - A3 step 5 cannot implement A-D34,
and it is gate 4's blocker B5 reopened in the same step.**
Step 5 opens by commanding the option-1 form (`plan:2526-2528`: `$revertTo = '0021'`) and then, in the
same step, specifies `Assert-0035Reverted` "after `downgrade -1`", requires 0022's objects to be
"**still present**", and instructs replacing the `Assert-0022Reverted` call. All three belong to the
world option 1 deletes. At `0021`, 0022's objects are absent, and
`scripts/test_migrations_timescale.ps1:241-248` asserts exactly that they are absent; A-D34 at
`plan:2079` sells "`Assert-0022Reverted` stays meaningful" as a property of the option chosen.
*Why it is wrong:* an implementer following step 5 verbatim produces a harness that goes red on its
own new assertion and has deleted the assertion the ruling preserved.
*Fix:* keep the `Assert-0022Reverted` call at script `:350` unchanged; add `Assert-0035Reverted`
**in addition to** it, asserting the heatmap table and both its jobs are gone after
`downgrade $revertTo`. Leg B's alternative (a second, separate `0035`-to-`0034` leg) also works and
buys back the head-migration-alone property; it costs one more downgrade/upgrade cycle.

**F2 [both] BLOCKER - `plan:2734-2741` and `:2730-2731` (A4 step 2, A-D32) - the prescribed shutdown
code can skip the final flush.**
The block goes into the `finally:` at `main.py:6194`, ahead of `:6226-6234`. If `sampler_task` already
failed, `.cancel()` on a done task is a no-op and `await sampler_task` re-raises the stored exception,
which leaves the `finally:` immediately, so `batch_writer.stop()` and the awaited final `flush_once()`
never run. The await is also unbounded, where the writer's own await three lines below is
`asyncio.wait_for(..., timeout=5.0)` with two `except` arms. And no `add_done_callback(
log_background_task_exception(...))` is specified for `sampler_task`, unlike every other background
task here (`main.py:5786-5789`), so a dead sampler is silent until it kills the flush.
*Why it is wrong:* A-D32's entire stated purpose is that the flush is the last thing to touch the
queue. Its own code can make the flush not happen at all, which is strictly worse than the tail loss
it replaces.
*Fix:* suppress `CancelledError`, log any other exception rather than propagating, bound the await,
and attach the done-callback. Then fix the placement: the step says both "immediately before the
`if writer:` block at `main.py:6226`" and "inside the existing producer-cancel run at `:6206-6220`",
and `:6221`, `:6223` and `:6225` sit between those. Name one. After `:6220` and before
`await ws_server.stop()` is the right one and is what the convention argument supports.

**F3 [codex] MAJOR - `plan:3216-3221` against schedule rows 6a (`:3263`) and 7 (`:3265`) - the plan
declares a mutex and does not put it in the binding column.**
`plan:3221` states the rule in one sentence: "A3 steps 6 and 7 and C3's Python steps do not run
concurrently", because both add fields to the same `Settings` class and edit the same startup region
of `main.py` (`:3210`, `:3216-3218`). Row 6a is C3 steps 10 to 13, blocked by step 5. Row 7 is A3
steps 1 to 4 **and 6 to 7**, blocked by gate 5 then row 6b. Neither names the other, and the table's
own semantics at `:3279` are "`Blocked by` binds, `Order` does not".
*Why it is wrong:* two sessions share this working tree with no branches, so a concurrent edit to that
pair gets no warning at all - which is the hazard `:3218` names. The document already made this exact
argument for row 7h: "a rule two hundred lines away does not correct a blocker column an implementer
reads as the answer" (`:3266`). It then left this one uncorrected.
*Fix:* split row 7 into a tests-and-model row and a shared-file wiring row, and block the shared-file
row on row 6a having completed or been formally skipped after a failed C2.
*Verified:* row 4 (C3 steps 8 to 9) is safely ordered, since 6b depends on it and 7 depends on 6b. The
collision is row 6a against row 7 alone, exactly as leg B stated.

**F4 [both] MAJOR - `docs/heatmap-feasibility.md:7221` (§70.7), `docs/implementation-order-2026-08-15.md`
§D-A, `plan:2079` (A-D34) and `plan:544-549` - the stated coverage cost of option 1 is false, and it
overstates the loss.**
*Settled mechanically rather than by argument.* Asking alembic itself:

```
HEADS: ['0034']
DOWNGRADE 0034 -> 0021 EXECUTES downgrade() FOR:
  ['0034','0033','0032','0031','0030','0029','0028','0027','0026','0025','0024','0023','0022']
COUNT: 13     LANDS ON: 0021
```

So thirteen `downgrade()` bodies run on the way down and are re-applied by `upgrade head` on the way
back. "None of their downgrades is exercised" is wrong; a later migration whose downgrade raises is
caught, loudly. What is actually lost is per-revision postcondition assertion at each intermediate
boundary, and the property that the leg exercised the head migration alone.
*Why it matters even though the direction is safe:* §70.7 outranks the plan and frames itself as
stating the cost precisely, because "a harness that looks repaired is worse than one that is visibly
red". It is imprecise in the one paragraph whose job is precision, and the error has propagated into
two further documents.
*Fix, in §70.7 first:* "later downgrades are executed as a chain but are not individually
postcondition-asserted or isolated." Then restate in the order document and in A-D34.

**F5 [codex, extended by opus] MAJOR - the sweep is incomplete, and the mechanism is the retired `R1`
label.** This is axis 3's answer, and it is mechanical rather than impressionistic.
`plan:440-441` says in its own words: "This item was `R1` in rev 2 and rev 3. **Every reference to
`R1` elsewhere in this document means O1.**" There are **15 `R1` hits** against 20 `O1` hits. Rev 6's
sweep counted and swept "O1 as open in 8 places"; the aliases were never in that count, because
`grep O1` cannot reach them. Three surviving sites are live assertions of the closed state, not
history:

- `plan:2027-2029` - "**What is not written down on either side is the HISTORY consumer**, which is R1
  ... and is **the one open item** ... until R1 is ruled, A ships as a data capability with no picture."
- `plan:3027-3030` - A7's terminal step: "**STOP. A ends here and draws nothing.** R1 ... is the ruling
  that gives these columns a consumer. **Until it lands**, A7's output has no caller." This is the last
  instruction in Part A and it is operationally significant.
- `plan:3132-3133` - A. Risks: "**R1 is unresolved and A ships with no consumer for its output.**"

All three are false: A-D31 closed it and `docs/heatmap-poc-plan.md:994-1018` (D24, committed at
`3bfde7f`) assigns the reader to POC Phase 3 outright.
Two further live stale assertions under the current labels:

- `plan:131-133`, inside the RELEASE block, which is the most-read part of the document: "Gate 4
  rejected the contested scope on three blockers; rev 5 closes two of them ... and **the third, B5, is
  O2 and is the operator's.**" B5 closed as A-D34.
- `plan:679` - "the change is written out in full, four parts, **with no literal in it**" and
  "**both** A3 step 5 and step 9 are blocked on the ruling". Option 1 reintroduces a literal, which
  A-D34 itself says and defends, and the count is three steps (5, 8, 9) since rev 5.
- `plan:1005` - verdict cell still reads "**Keep, and now an open operator item** | O3". Mitigating:
  it sits in a table auditing rev 1 from rev 4's viewpoint. Reported because the word "now" and the
  present-tense "O3 puts that in front of the operator" push it the other way.

*Fix:* sweep on `R1` as well as `O1`, and add the alias to the naming note as a sweep instruction so
the next revision does not repeat it.

**F6 [opus] MAJOR - four places still restate the `downgrade -1` MECHANISM after A-D34 replaced it.**
Distinct from F5, which is about item *status*. Rev 6 swept "17 further places reading O2 as open" and
did not sweep the mechanism O2 chose against:

- `plan:1938-1941`, **success criterion 2**, the definition of done for the whole of A3 and what
  schedule row 7g closes: "including the `downgrade -1` and re-upgrade idempotence legs ... This
  criterion **cannot be met until the operator rules** on the harness's pre-existing red state." Both
  halves stale; the ruling arrived on 2026-08-15.
- `plan:2638-2639`, A3 step 9: "including the `downgrade -1` and re-upgrade idempotence legs".
- `plan:3059`, A. Risks: "that criterion stays unmet **until the ruling arrives**".
- `plan:3064`, A. Risks: "The harness exercises `downgrade -1` on a throwaway container".

*Fix:* restate all four as `downgrade $revertTo` / `downgrade 0021`, and delete the two
ruling-pending clauses.

**F7 [opus] MAJOR - `plan:2077`, `:2742` and `:2752`; `docs/heatmap-feasibility.md:7104-7105` and
`:7129`; `docs/implementation-order-2026-08-15.md:317` - "thirteen producer tasks" is wrong against
the code and self-inconsistent inside one decision.**
Measured by reading `main.py:6193-6237`: the producer-cancel run starts at **`:6196`**
(`feed_task.cancel()`), not `:6206`; `:6196-6220` cancels **22** tasks; the cited range `:6206-6220`
cancels **12**. A-D32 says "cancels thirteen producer tasks" and ten lines later "why it AWAITS when
the other **twelve** do not", which cannot both be true of one set, and neither matches the code. The
order document's "cancels every other producer" is false for that range for the same reason: ten more
producers are cancelled at `:6196-6205`.
*Why it matters:* the ordering argument is A-D32's whole justification, and its anchor is off by ten
lines in the direction that hides the true start of the run. The decision's conclusion survives
untouched; only its evidence is wrong.
*Fix:* `main.py:6196-6220`, twenty-two tasks, "the others". Correct §70.5 first, since it outranks
the plan.

**F8 [both] MAJOR - `plan:695` and `plan:673` - stale anchors survive rev 5's "every anchor
re-derived at a named commit", and one table cell contradicts itself.**
Verified with `git show 27c3c4e:<file>`, the commit rev 5 names:

| the plan says | actual at `27c3c4e` and at HEAD |
|---|---|
| gauge loop `monitoring/service.py:728-740` | loop `:754`, gauge name `:766` |
| `_collect_recorder_metric` `:675` | `:681` |
| "Re-verified at HEAD: the assertion is at `:1208`" | `size_keys` `:1238`, `assert len(size_keys) == 8` `:1242` |

`monitoring/service.py` last changed at `3152d00` (07:39), which `git merge-base --is-ancestor`
confirms is an ancestor of `27c3c4e` (12:20), so these were wrong **at the named commit**, not
correct-then-drifted. `plan:673` gives two different anchors for the same assertion in one cell:
`:1238-1242`, which is the rev 5 correction and is right, and then `:1208`, which is the
re-verification of that correction and is wrong.
*Why it matters:* gate 4's blocker B4 was about stale anchors, minor 17 **is** the finding about stale
monitoring anchors, and the fix for it carries stale anchors. Third occurrence of the same class.
*Fix:* `:754`, `:766`, `:681`, and delete the `:1208` clause.

**F9 [codex] MAJOR - `plan:2769-2784` - the B6 red test does not deterministically pin the `await`,
and the plan pre-authorises shipping without that pin.**
The test drives the sampler "mid-period and would emit again" and then runs shutdown. There is no
barrier proving the sampler reaches `emit` **after** the writer's final flush, so with `cancel()`
present but `await` removed the assertions can run before the late emission. `plan:2780-2783` then
says that if the drop-the-await mutation cannot be made to fail reliably, say so in the phase report
rather than recording a kill.
*Adjudication, and I depart from leg B here.* Leg B calls this "contrary to the binding mutation
requirement" and grades it a blocker. Refusing to record a racy pass as a kill is **correct** and is
what `pin-the-defect` requires; the plan is being honest, not lax. The real defect is narrower and
survives: the `await` is the load-bearing half of A-D32 (the `cancel()` alone is the cheap half), a
deterministic barrier test **is** constructible, and the plan settles for an argument where it could
have a guard. Major, not blocker, because the missing guard does not itself lose a row.
*Fix:* an `asyncio.Event` at the sampler's pre-emit point and a second at the writer's post-flush
point; release the sampler only once the flush has completed, then assert every produced row reached
the session. Both mutations then fail deterministically.

**F10 [opus] MAJOR, RELEASED half - `plan:1882` (C. Risks) contradicts the rev 6 Part C banner at
`plan:1639-1640`.**
C. Risks: "**`xhigh` required for every C phase**, with `opus-reviewer`." The banner, rewritten in rev
6 to close gate 4's B2 / leg-B-of-record finding 1: "`high` for C0's baseline run and for C3 step 14's
transcription, reviewed with `opus-phase-reviewer`".
*Why it is wrong:* gate 4's §4.1 marks that finding "✅ Closed" on the strength of the banner alone.
The restatement in C. Risks was never swept, so the released half still carries two model-routing
instructions, which is the condition gate 4 graded a blocker.
*Practical exposure is bounded:* the schedule agrees with the banner (row 1 `high`, row 8 `high`), so
following C. Risks over-spends on two documentation-shaped steps rather than under-reviewing a live
one. That is why the released verdict stays SHIP.
*Fix:* one clause in C. Risks pointing at the banner's mapping.

**F11 [opus, contested by codex] MAJOR - `plan:2075` and `:680` - A-D30's "blast radius A4 step 5
only" understates the transitive stall by a factor of six.**
Traced through the schedule at `plan:3262-3276`: row 5 (C2) gates row 9a (A4 step 5), which gates 9b
(A4 step 6), which gates 9w (A4 step 7) **and** row 10 (A5), which gates 11 (A6), which gates 12 (A7).
A failed C2 therefore stalls six units, not one step.
*Adjudication.* Leg B refuted this: "Schedule row 9a alone gains the C2-pass dependency; A1-A3 and A4
steps 1 to 4 remain independent." Leg B is right about what *gains* the dependency and I was
imprecise to imply otherwise. The finding survives in a narrower form, because "blast radius" in this
document's own decision-row convention means what the decision affects, and the reader of that phrase
is planning around a STOP gate. A-D30's body already softens it ("the operator decides at that point
whether to switch it on"), which is exactly why the one-line summary should not say "only".
*Secondary, and possibly the real defect:* row 10 (A5, the read path) is blocked by row 9b, a 24-hour
three-product harvest. A5 builds `get_heatmap_columns` with tests, which a fixture serves. That
dependency is what creates the transitive stall in the first place and looks over-constrained.
*Fix:* restate as "A4 step 5 and everything downstream of row 9a", or decouple row 10 from row 9b.

**F12 [opus] MINOR - `plan:2535-2542` against `scripts/test_migrations_timescale.ps1:364-371` -
`Assert-0035Applied` is never called on the re-upgrade leg.** The script re-asserts 0015 through 0022
after `upgrade head`. Step 5 adds both new functions but never says to add `Assert-0035Applied` to
that block, so 0035 alone is not re-verified after the round trip. Leg B reached the same gap from the
other side, noting that a final `Assert-HeadRevision $repo.Head` after re-upgrade would also improve
completeness. *Fix:* add both to `:364-371`.

**F13 [opus] MINOR - `plan:2079` - A-D34's throw-site anchors pair two different functions.**
"so `Assert-0022Reverted` throws at `:243` instead of `:219`". `Assert-0022Reverted`'s own revision
check is script `:239-240`; `:219` belongs to `Assert-0022Applied`. `:243` is correct only once part 3
has deleted the revision check. *Fix:* `:240`, or name the function each line belongs to.

**F14 [codex] MINOR - `plan:239` - "five directly and five through a predecessor" should be six and
five.** Counted from the table: direct gate-5 rows are 7, 7h, 9, 10, 11, 12 = six; inherited are 7m,
7g, 9a, 9b, 9w = five. *Fix:* "six directly".

**F15 [codex, downgraded by opus] MINOR, RELEASED half - `plan:2299-2311` and schedule row 2
(`:3258`) - A0 step 2's STOP imperatives read as live.**
The step says "**STOP** ... Hand the operator the root cause and the exact repair ... **Do not apply
it**", then four lines later "✅ The operator chose option 1 on 2026-08-15 (A-D34), so O2 is closed and
this step's handoff is discharged". Row 2 says "The row stays because the handoff is still a real step
of A0 and a re-run of the plan performs it", while marking it `RELEASED, done`.
*Adjudication, and this is where the two legs' released verdicts diverge.* Leg B grades it a major and
returns FIX-FIRST on the released half on its strength, saying "a reader following the plan literally
would stop immediately". They would not: the correction is inside the same numbered step, marked ✅,
and row 2 is already marked done with `Runs at: operator`. An implementer records the throw and
proceeds, which is the correct behaviour. The prose is muddled and should be fixed; it is not a reason
to hold a released half.
*Fix:* rewrite the step in the past tense as a baseline observation, and say plainly that the STOP was
discharged by A-D34 and the repair is A3 step 5's to apply.

**F16 [opus] MINOR - `plan:2554` - A3 step 6's verification command names a file that does not
exist.** `→ verify: PYTHONPATH=src python -m pytest tests/test_config.py -q`. Run at HEAD: `ERROR:
file or directory not found: tests/test_config.py`. The config tests are five differently-named files
(`test_config_env_aliases.py`, `test_config_golden_snapshot.py`, `test_config_mech_flags.py`,
`test_config_shadow.py`, `test_config_specialist_live.py`). *Fix:* name a real target. Note that root
`Settings` is **deliberately excluded** from the golden snapshot
(`tests/test_config_golden_snapshot.py:94-97`), so no existing test reacts to the three new fields;
say that, rather than pointing at a file that is not there.

**F17 [opus] MINOR - `plan:2653` against schedule row 9w (`:3273`) - effort banner mismatch.** A4's
banner says the phase runs at `xhigh` "because this phase edits the live startup and shutdown path
... and then turns the store on in production"; row 9w gives A4 step 7 `high`. Defensible on the
merits, since step 7 is a read-and-record weekend test, but it is the same self-contradicting-banner
shape gate 4 raised as B2 and neither section acknowledges the other.

**F18 [opus] MINOR - `plan:3271` - "step 8 where it exists" is ambiguous.** Row 9a's blockers read
"**step 5 (C2) PASSING**, then step 9, and step 8 where it exists". In the schedule's namespace step 8
is row 8 (C3 step 14, which only exists if C2 passed); in A3's namespace step 8 is migration 0035,
which row 9a already requires through 7m. The "where it exists" clause resolves it in favour of row 8,
but only for a reader who notices. *Fix:* write "row 8".

**F19 [opus] MINOR - `plan:2078` (A-D33) - gate 5's scope reaches the released half and gate 5 does
not gate the released half.** A-D33 scopes gate 5 to "every section rev 5 and rev 6 changed", and rev
5 and rev 6 changed released-half sections (the Part C banner, the gate 2 provenance count, O1's
heading). It then defines gate 5 as "the gate that releases A3 to A7". So a released-half finding has
no defined disposition, which is live in this very run: F10 and F15 are released-half findings from a
gate that does not gate released scope. *Adjudication:* leg B refuted the scope as incoherent and it
is right that the three axes match what was asked. The narrow gap survives. *Fix:* one clause saying
released-half findings from this gate go on the fix list without holding the released half.

### Where the legs disagreed, and how it resolves

| # | leg A said | leg B said | adjudication |
|---|---|---|---|
| Released verdict | SHIP | FIX-FIRST | **SHIP.** Leg B's case rests entirely on F15, which is a minor once the ✅ correction four lines below the imperative and row 2's `RELEASED, done` marking are read together. Nothing in the released half blocks schedule row 1 |
| A-D30 blast radius (F11) | major, understates by six | refuted, "row 9a alone gains the dependency" | **Survives, narrowed.** Leg B is right about what gains the dependency; leg A is right that the phrase "blast radius ... only" is read as the total exposure and the transitive stall is six units |
| B6 test pinning (F9) | not raised | blocker, "contrary to the binding mutation requirement" | **Major.** Leg B's grading is wrong on the rule: refusing to record a racy pass as a kill is what `pin-the-defect` requires. Its substantive point, that the specified test cannot pin the `await` and a barrier test could, is right and stands |
| A0 STOP (F15) | not raised, judged benign | major, drives the released verdict | **Minor.** See above. Leg A under-weighted it, leg B over-weighted it |
| Gate 5 scope (F19) | narrow minor | refuted | **Narrow minor survives.** Leg B is right that the three axes match; the released-half disposition gap is a different question and is live in this run |
| `plan:764`, "R1's timing still open" | not raised | listed as an unswept O1 site | **Refuted.** The claim is TRUE: `plan:363-365` and `:389` keep the *timing* of POC Phase 3 operator-forced even though ownership closed. Only the retired label is stale, not the assertion |

### Open questions - neither confirmed nor refuted

- **Whether the harness passes end to end under option 1 has not been executed.** Both legs did a
  statement-by-statement static walk and both concluded yes. The chain traversal was confirmed
  mechanically against alembic's own `ScriptDirectory`, and every post-downgrade assertion target was
  checked against migrations 0023 to 0034 by grep. What was **not** done is running
  `scripts/test_migrations_timescale.ps1` against a scratch TimescaleDB container, which is the only
  thing that settles it. It needs Docker and about ten minutes, and it is A3 step 9's own job.
- **Whether the drop-the-`await` mutation (F9) can be made deterministic** cannot be settled from a
  plan; the sampler wiring and the test do not exist yet. The barrier design is sound in principle.
- **Whether A5 genuinely needs row 9b** (F11's secondary half) is a design question for the author,
  not a defect I can prove. It looks over-constrained.

### What I verified, by running rather than by reading

| check | result |
|---|---|
| `alembic` `ScriptDirectory`, chain and downgrade path | head `0034`, 34 revisions, linear; `downgrade 0021` executes 13 `downgrade()` bodies, lands on `0021`. **Settles F4** |
| `grep -rln` over `alembic/versions/0023..0034` for every post-downgrade assertion target | only 0024 (a `system_metrics.value` widening that leaves the PK alone) and 0025/0026 (staging-only). No assertion at script `:351-356` breaks at `0021` |
| `git show 27c3c4e:` on `monitoring/service.py` and `tests/test_monitoring.py` | `:681`, `:754`, `:1238`, `:1242`. **Settles F8** |
| `git merge-base --is-ancestor 3152d00 27c3c4e` | true; the anchors were wrong at the named commit |
| `Read` of `main.py:6193-6237` | run starts `:6196`; 22 cancels; 12 in `:6206-6220`. **Settles F7** |
| `Read` of `scripts/test_migrations_timescale.ps1` in full | `Assert-0022Reverted` `:238-250`, revision check `:239-240`, table-absent `:241-244`; call sites `:286`, `:349-350`; re-upgrade block `:358-371`. **Settles F1, F12, F13** |
| `pytest tests/test_config.py -q` | `ERROR: file or directory not found`. **Settles F16** |
| every file path the plan names, tested against the tree | all "missing" paths are files the plan creates, except `tests/test_config.py` |
| `git check-ignore -v` on this report | matched by `.gitignore:135` `!docs/*-review.md`, so tracked from creation |
| `git status` / `md5sum` / `wc -l` on the subject | drifted mid-gate; pinned at `a7ed212`, md5 `7ab4eb6f92886629af3bbc312886313b` |

**Not checked, and named rather than glossed:** the migration harness was not executed (no scratch
container brought up); no test in `tests/` was run beyond the config probe, because the subject is a
plan and no code under review exists yet; the C# bridge was not built; nothing was run against
production.

### Refuted, in full

**Leg A refuted 11 of its own 24 candidates:**

1. C3 steps 1 to 7 missing from the schedule - Part C numbers continuously, C3 is steps 8 to 14,
   covered by rows 4, 6a and 8.
2. The schedule graph has a cycle - acyclic, every row reachable from row 1.
3. `downgrade 0021` breaks `Assert-0020Applied` through 0025 - 0025's `_TABLES` is staging-only.
4. `downgrade 0021` breaks `Assert-0016Objects` through a later compression change - the 14-day
   `trades`/`minute_bars` widening and the `session_cvd` to `window_cvd` rename both live in
   migrations at or below 0016.
5. `downgrade 0021` breaks the 0015/0017/0018/0019 assertions - grep over 0023 to 0034 finds nothing.
6. `Assert-0022Reverted`'s `'0021'` literal breaks under option 1 - it lands on exactly `0021`, so the
   check holds even without part 3.
7. A-D34 reintroduces the staleness B5 was about - `'0021'` names a fact about chain history that
   cannot stop being true. The plan's own defence is correct.
8. A-D28's `flush_once` anchors are stale - `:257`, `:259`, `:262`, defined `:264`, no other caller.
   Correct as written.
9. Adding three fields to `Settings` drifts `tests/fixtures/golden_config_gc.json` - root `Settings`
   is **deliberately excluded** from the snapshot (`test_config_golden_snapshot.py:94-97`).
10. `HEATMAP_STORE_ENABLED` collides with `HeatmapSettings`'s `HEATMAP_` prefix - `HeatmapSettings`
    carries `"extra": "ignore"` (`config.py:660`), and A-D20 already names the hazard and states the
    standing guard.
11. The 8 MiB read cap exceeds the WebSocket frame limit - A-D15 already records that
    `max_size = 2 * 1024 * 1024` at `websocket/server.py:466` bounds **incoming** only, and that the
    A5 test must raise the client's 1 MiB default.

**Leg B refuted 8 of its own 17**, reproduced from its raw output: D24 missing or disagreeing with
A-D31; A-D30 expanding beyond A4 step 5; a migration running before its red assertion; a cycle in the
schedule; gate 5's scope or numbering being incoherent; A-D34 part 4 still reproducing B5; A-D32's
fundamental ordering being wrong; the historical rev-5 O2 paragraph being a stale current assertion.
Leg A independently reached the same conclusion on six of these eight.

**Cross-leg:** leg A refuted leg B's `plan:764` sub-claim (see the disagreement table).

### Things both legs confirmed as correct, stated because it is most of the document

- **A-D31 is sound and its cross-document half is real.** D24 is present at
  `docs/heatmap-poc-plan.md:994-1018`, committed at `3bfde7f`, tracked, and says what A-D31 says it
  says, including the same 2,400-columns-at-50-ms arithmetic and the explicit "this reverses the
  exclusions at `:248` and `:1690` for history only".
- **A-D34 is the right ruling and option 1 is mechanically sound.** `downgrade 0021` lands where
  `Assert-0022Reverted` expects, and every post-downgrade assertion at script `:351-356` still holds at
  `0021`. Both legs walked it independently and agreed.
- **A-D32's ordering is right.** Cancelling and awaiting the producer before stopping the writer is
  correct; the defects are the exception hole, the placement and the test, not the decision.
- **Red-before-green inside A3 composes.** Rows 7h to 7m to 7g put the harness assertion first, then
  the migration, then the green run. Rev 5's split of step 8 out of row 7 fixed a real green-before-red.
- **The schedule is acyclic and covers every step of every phase.** Its defects are two blocker-column
  omissions (F3, F11), not structure.
- **The delta from gate 4's leg B of record was applied.** B6 as A-D32, M6 at both sites, m1 (O1's
  heading), m2 (both provenance numbers printed with the discrepancy named), m3 (all four names
  initialised to `None` at `plan:2687-2689`), m4 (the banner's reviewer for its `high` half). Six for
  six.

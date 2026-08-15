# Council gate 6 on `tasks/book-persistence-plan.md` (rev 7)

**Pinned sha: `531d03b`.** Every line number below is against that revision. Resolve one with
`git show 531d03b:tasks/book-persistence-plan.md`. Source-file line numbers are against the same
working tree at that sha.

**Reviewer:** `opus-phase-reviewer` at `xhigh`, SINGLE LEG. Codex was unavailable, so the standing
two-model council ran as one leg. Nothing downstream reads this plan before an implementer does.

**Delta reviewed:** `a7ed212..531d03b -- tasks/book-persistence-plan.md`, 476 insertions and 89
deletions across `0d62ce9`, `ab69aba`, `ff1a375`, `cd75d25`, `fa40c49`, plus the STATUS dispatch
block at `5003922`/`531d03b`, which the dispatch excluded from review.

---

## Verdict

**FIX-FIRST**

Rev 8 is needed. **A3 to A7 stay CONTESTED.** Three blockers, four majors, five minors.

The header's claim that "rev 7 clears all 19" is not sustained. Four of gate 5's nineteen (F2, F7,
F8, F11) were applied to the ⚠️ annotations and not to the normative text they annotate, so the
document now contradicts itself inside single bullets. And the single most consequential sweep rev 7
did not do at all: the plan's own binding schedule still names **gate 5** as the gate that releases
A3 to A7, after gate 5 ran and returned FIX-FIRST.

**Note for the next dispatch, not part of the verdict line.** This plan contains an irreversible
operation (A3 step 8, a schema migration against a live Timescale volume) and a live-path change
(A4 step 5, a writer switched on inside a running product process). Gate 7 on rev 8 should be the
two-model council if Codex is back, or `opus-reviewer` at `max` if it is not. A single leg is what
let three of the blockers below through five previous gates.

---

## Cull

**23 raw findings → 12 verified → 11 refuted.**

The eleven refuted are listed in full at the end, with what refuted each, because four of them were
things I expected to be findings and the measurement said otherwise.

---

## Blockers

### G6-1 [blocker] `tasks/book-persistence-plan.md:3635, :3651, :3652, :3653, :3657, :3661, :3662, :3663, :2346, :2767-2768, :2771, :2826, :3542-3546, :3575, :800` — the release condition still names GATE 5, which has run and did not release anything

**Problem.** Gate 5 returned FIX-FIRST on the contested half. Rev 7's STATUS, NEXT and OPEN blocks
all say correctly that A3 to A7 now wait on **gate 6**. Nothing else in the document was swept.

- `:3635` states the rule the whole schedule runs on: *"A row marked CONTESTED does not start when
  its blockers clear; it starts when **gate 5** passes it."*
- All seven CONTESTED rows that carry a direct gate blocker (`7`, `7w`, `7h`, `9`, `10`, `11`, `12`)
  say **gate 5** in the `Blocked by` column, and five more inherit it. That is 12 of the table's 21
  rows.
- `:2346`, A-D33's own headline: *"The gate that releases A3 to A7 is GATE 5."*
- `:3545`, the escalation section: *"What these five phases wait on is a gate that PASSES, and that
  is gate 5."*
- `:2767-2768`, A3's release banner: *"It ships after **gate 5** passes it (A-D33)."*
- `:2771`: *"The whole phase now waits on **gate 5** and on nothing else."*

**Why it is wrong.** Open question 3 of this document rules that *"the `Blocked by` graph binds,
`Order` is display"*, so the schedule column is the binding artifact and it is wrong about twelve
rows. The error is bidirectional and both directions are bad. Before a passing gate it reads as
satisfied, because gate 5 is recorded in the GATE: block as having run and rev 7's header says its
FIX-FIRST is "discharged"; an implementer who reads the binding column and the discharge sentence
concludes row 7 is startable, which is exactly what A-D33 forbids (*"a rejected phase is released by
a gate that passes, not by its blockers clearing"*). After a passing gate 6 it reads as still
blocked, because gate 5 never passed them.

This is not a new class. Rev 6 renumbered seven instances of "a fourth council gate" for precisely
this reason and wrote the reasoning into A-D33: *"gate 4 has already run, so as written the release
condition read as satisfied by the event that did the opposite of satisfying it."* Rev 7 reproduced
the identical defect one number later, and did so while the OPEN block two hundred lines above says
the right thing. That is the "STATUS is not MECHANISM" shape gate 5's third axis was added to catch,
in rev 7's own sweep.

**Fix.** Sweep `gate 5` to `gate 6` at every site where it names a *pending release condition*, and
leave it alone at every site where it names a *past event* (the GATE: record, the F-number
attributions, the "gate 5 graded it" notes). The two are easy to tell apart: a pending condition is
in the Release/Blocked-by columns, the phase banners, A-D33's headline and `:3542-3546`. Rewrite
A-D33's headline as "the gate that releases A3 to A7 is the next gate that PASSES, currently gate 6"
so the next renumber does not have to happen again, and add the gate 6 record to the GATE: block.

---

### G6-2 [blocker] `tasks/book-persistence-plan.md:2345` (A-D32's decision cell) and `:3056-3059` (A4 step 2's lifecycle bullet header) — gate 5's blocker F2 and major F7 were applied to the annotation and not to the text being annotated

**Problem.** Both normative statements of A-D32 still carry, verbatim, all three defects F2 and F7
say are fixed.

A-D32's decision cell at `:2345` reads:

> `sampler_task` is initialised to `None` ahead of the construction block, assigned when the sampler
> starts, and at shutdown **cancelled and awaited with `CancelledError` suppressed**, inside the
> existing producer-cancel run at **`main.py:6206-6220`** and ahead of the `if writer:` block at
> `:6226`.

A4 step 2's lifecycle bullet header at `:3056-3059` reads:

> - **The sampler's cancellation**, a NEW statement immediately before the `if writer:` block at
>   `main.py:6226`, **and** inside the existing producer-cancel run at **`:6206-6220`**. ... Cancel
>   `sampler_task` and await it, **suppressing `CancelledError`**:

Each of those is contradicted 15 to 30 lines later in its own bullet by the rev 7 note: `:3086-3088`
says *"The site is immediately after `:6220`"* and *"the placement is now ONE site, not two"*;
`:3089-3091` says *"`main.py:6196-6220` ... rev 6 said thirteen over `:6206-6220`, which undercounts
the run and starts it ten lines late"*; `:3072-3076` says a bare `except asyncio.CancelledError` is
the blocker.

**Why it is wrong.** "Suppressing `CancelledError`" *is* blocker F2. F2's own words: `.cancel()` on
an already-failed task is a no-op, `await sampler_task` re-raises the stored exception, control
leaves the `finally:` and `batch_writer.stop()` never runs, losing the whole queue. An implementer
who reads A-D32 as the design authority, which the steps instruct them to do ("per A-D28 and
A-D32", `:3027`), writes the block F2 rejected. F7's own scope sentence claims it corrected "the
producer-cancel citation in **three** places here"; it reached the rev 6 header bullet, A-D32's
rationale half and A4 step 2's "why this is a lifecycle site" paragraph, and missed the two places
that actually instruct.

I verified the anchor independently. `src/booksmart/main.py:6196-6214` is nineteen unconditional
`.cancel()` calls, `:6215-6220` is three conditional ones (`recorder_task`, `manual_brief_task`,
`options_stream_task`), `:6221` is `await ws_server.stop()`, `:6222-6223` is the conditional
`await capture_recorder.disconnect()`, and `:6226-6234` is the writer block. So `:6196-6220` and
twenty-two are right and `:6206-6220` is wrong, exactly as F7 says, at every site F7 missed.

**Fix.** Rewrite A-D32's decision cell to the rev 7 form: one site, immediately after `:6220`;
`asyncio.wait_for(..., timeout=5.0)`; `except (asyncio.CancelledError, asyncio.TimeoutError)` plus a
broad `except Exception` that logs; a done-callback. Rewrite `:3056-3059` the same way and delete the
second insertion point from the bullet header rather than leaving it for the note below to retract.
While there, correct A-D32's *"Reversibility high, **four lines**"* (see G6-12).

---

### G6-3 [blocker] `tasks/book-persistence-plan.md:3013-3025` (A4 step 2) — the `ColumnSampler` is constructed at `main.py:1850-1862`, where `order_book` does not exist

**Problem.** A4 step 2 opens *"In `main.py:1850-1862`:"* and, inside that same instruction chain,
says *"Construct and start the `ColumnSampler` task when `heatmap_store_enabled and postgres_ready
and feed_mode == NATS`, binding it to `sampler_task` ... with its `emit` bound to
`heatmap_writer.add("heatmap_columns", row)`"*.

Measured at `531d03b`:

- `src/booksmart/main.py:1850` is `batch_writer = None` and `:1861` is
  `batch_writer = BatchWriter(get_pg_session, settings)`. The anchor for the writer block is correct.
- `src/booksmart/main.py:1900` is `order_book = OrderBook()`, imported at `:1898`. It is at the same
  4-space nesting level, thirty-eight lines *after* the block the step names.
- `event_bus = EventBus()` is at `:1894`, also after.

A-D27 fixes the sampler's signature as `ColumnSampler(order_book, tick_size, row_count=1024,
interval_ms=1000, ...)` with `OrderBook.get_resting_levels()` as the producer hook, so the sampler
cannot be constructed without `order_book`.

**Why it is wrong.** An implementer following the step verbatim writes `ColumnSampler(order_book,
...)` at roughly `:1862` and the process raises `NameError: name 'order_book' is not defined` at
startup, in the one configuration Part A exists to enable. This is the identical failure shape
A-D28 documents for its own site 2 (*"rename the producer alone and the very next statement raises
`NameError` before recorder startup"*), reappearing in the phase that decision governs. It is not a
new defect in rev 7, which makes it worse rather than better: it has survived gates 3, 4 and 5, and
the reason is that no gate opened `main.py` at the *sampler's* anchor, only at the writer's.

**Fix.** Split the step. The writer construction stays at `:1850-1862`. The sampler construction and
`asyncio.create_task` move to a named site after `:1900`, and the natural one is beside the writer's
own task creation at `:5783-5789`, which is where every other background task in this function is
started and where `log_background_task_exception` is in scope (see G6-4). Keep `sampler_task = None`
initialised at `:1850` with the other three names, which is correct as written. State the two
anchors separately so a reader cannot read one region as covering both.

---

## Majors

### G6-4 [major] `tasks/book-persistence-plan.md:3078-3082` — the done-callback instruction names the wrong step, an out-of-scope helper, and a convention that does not exist

**Problem.** Rev 7 wrote three claims into F2's fix and all three are wrong:

1. *"**(3) No done-callback**, unlike **every other background task here** (`main.py:5786-5789`)"*.
   Measured: `src/booksmart/main.py` holds **31** `asyncio.create_task` calls and **two**
   `add_done_callback` calls. One is `:5741`, `boot_task.add_done_callback(_BACKGROUND_TASKS.discard)`,
   a set-cleanup callback rather than an exception logger. The other is `:5787`, the batch writer's.
   Across the whole of `src/booksmart/` there is one further site, `news/calendar.py:688`, also a
   set-discard. So exactly **one** background task in `main.py` carries an exception-logging
   done-callback, not "every other" one. None of the twenty-two producer tasks A-D32 argues from
   carries one.
2. *"on `sampler_task` at the point it is created, **in step 1's construction block**"*. Step 1 is
   the red-test step (`:3061`, "Red test, committed alone"). No production code is written there.
   The construction block belongs to step 2.
3. *"alongside the other producers'"*. There are no other producers' done-callbacks to sit alongside.

And the instruction is not implementable at the site it names even after correcting the step number:
`log_background_task_exception` is a nested `def` at `src/booksmart/main.py:5695`, about 3,830 lines
after the construction block at `:1850-1862`. Calling it at `:1862` raises `NameError`.

**Why it matters.** The prescribed change is still the right change; adding the callback is good.
But the stated ground for it is a false claim about the codebase, in a plan whose whole method is
"no claim without a command", and the placement instruction sends the implementer to a line where
the name is unbound. A reviewer who checks the plan's reasoning finds it does not hold, which
weakens the one part of A-D32 that departs from convention.

**Fix.** Replace the ground with the true one: *"`main.py` installs an exception-logging
done-callback on exactly one background task, the batch writer at `:5786-5789`, and the sampler is
the second task whose silent death loses data, so it gets the same treatment."* Move the instruction
into step 2 and site it at the task creation point after `:5695`, per G6-3.

### G6-5 [major] `tasks/book-persistence-plan.md:2883` — A3 step 7's own instruction still carries the stale `tests/test_monitoring.py` anchor F8 exists to retire

**Problem.** `:2883`, inside the step an implementer executes, reads:

> **`tests/test_monitoring.py:1204-1208` changed in this same commit** from `assert len(size_keys)
> == 8` to an assertion on the exact **nine** expected keys

Eight lines later, `:2891` in the same step reads *"`tests/test_monitoring.py:1242` (⚠️ rev 5: rev 4
said `:1208`)"*. Rev 7's F8 corrected `:1208` to `:1242` in A-D21 and in the gate 3 blocker 5 table
row, and left this one.

Measured at `531d03b`: `tests/test_monitoring.py:1238` opens `size_keys = [` and `:1242` is
`assert len(size_keys) == 8`. Nothing at `:1204-1208` is related.

**Why it is wrong.** F8's own words in the plan: *"A row whose subject is 'stale citations' carrying
stale citations is the failure this table exists to prevent."* The step body is a stricter case than
the table row, because it is the line the implementer follows rather than the line they read for
history, and it now disagrees with a second citation in the same step. This is the fifth consecutive
revision at which this anchor has been wrong somewhere.

**Fix.** `:2883` becomes `tests/test_monitoring.py:1238-1242`. Then grep the file for `1204`, `1208`
and `1238` and confirm one number survives in each role.

### G6-6 [major] `tasks/book-persistence-plan.md:895` — F11's correction reached A-D30 and schedule row 10 and not O3's own section

**Problem.** `:895`, the last line of the O3 section, reads:

> **Blast radius.** A4 step 5 only. Nothing else in either part moves.

Gate 5's F11 ruled that formulation wrong and rev 7 corrected it in A-D30 at `:2337-2343`
(*"blast radius A4 step 5 and everything downstream of schedule row 9a ... a failed C2 stops step 5,
which blocks 9b, which blocks 9w, so success criterion 9's weekend test and the 24-hour
size-and-compression harvest both die with it"*). The identical claim survives verbatim 1,440 lines
earlier, in the section that owns the decision, with the additional sentence "Nothing else in either
part moves" that makes it stronger than the version rev 7 called wrong.

**Why it is wrong.** O3 is the item's home. A reader who opens the plan at O3 to learn what a failed
C2 costs gets the answer rev 7 established is false. This is the third distinct instance in this
review of the same rev 7 pattern: correct the annotation, leave the claim.

**Fix.** Rewrite `:895` to A-D30's corrected radius, and add the cross-reference so the two cannot
drift again.

### G6-7 [major] `tasks/book-persistence-plan.md:3652` versus `:3596` and `:3670` — rev 7 introduced a three-file collision set that the section owning the fact denies

**Problem.** New schedule row 7w at `:3652` says:

> These two steps are the whole of A3's intersection with the collision set
> `{src/booksmart/main.py, src/booksmart/config.py, src/booksmart/monitoring/service.py}`

`:3596`, under the heading "The file collision set, which is the part rev 2 got wrong", says:

> **Two files are touched by both parts: `src/booksmart/main.py` and `src/booksmart/config.py`.**
> Nothing else is shared.

and `:3599-3600` puts `src/booksmart/monitoring/service.py` on the list of files **Part A alone**
touches. `:3670`, the two-sessions section, repeats the two-file set.

**Why it is wrong.** The collision set exists because two sessions share one working tree with no
branches and no conflict warning; getting its membership wrong is the exact failure gate 2's BL5 was
raised about. Nothing in Part C touches `monitoring/service.py` by the plan's own account. Note that
row 7w's *conclusion* survives under the true set (A3 step 6 edits `config.py`, A3 step 7 edits
`main.py:1086-1106`, and A3 steps 1 to 5 and 8 to 9 touch neither), so the split into row 7w is
correct; only the stated set is wrong. Evidence that it misleads: the gate 6 dispatch itself
inherited the three-file set from this row.

**Fix.** Row 7w cites `{src/booksmart/main.py, src/booksmart/config.py}` and names `main.py`'s
`_retention_policy_targets` as step 7's member of it, or cites the section at `:3590-3607` instead of
restating the set.

---

## Minors

### G6-8 [minor] `tasks/book-persistence-plan.md:2140` versus `:3615-3617` — F10's narrowed rationale does not cover schedule row 4

`:2140` says *"Rows 3, 4, 5 and 6a are the `xhigh` ones and they are exactly C1, C2 and C3's live
steps"*, under a bullet now headed *"`xhigh` required for every C phase **that touches the live
subscription path**"*. Row 4 is C3 steps 8 and 9, which `:3615-3617` says *"touch neither the bridge
nor the subscription behaviour"* and are gate-independent for that reason. So the narrowed rule does
not justify row 4's `xhigh`, and the set equality at `:2140` is false against the document's own
text. No effort level changes and the schedule is declared authoritative, so the harm is documentary.
**Fix:** drop row 4 from the "exactly" clause and say why it is `xhigh` anyway (it edits `OrderBook`
state that every downstream consumer reads), or widen the rule back to "the live data path".

### G6-9 [minor] `tasks/book-persistence-plan.md:2847` — `Assert-0035Applied` has no named call site on the first upgrade leg

F12's fix says *"Add `Assert-0035Applied` to the **re-upgrade** block **as well** (`:364-371`)"*. The
"as well" presupposes a first-leg call that no bullet of step 5 instructs. The step's earlier bullet
only *defines* the function and adds `'public.heatmap_columns'` to `$expectedHypertables`, which is
checked at `scripts/test_migrations_timescale.ps1:290` and covers hypertable presence but not the
retention and compression jobs. As written, 0035's two policies are asserted only after the round
trip. **Fix:** add a bullet placing an `Assert-0035Applied` call in the head-side sequence beside the
`Assert-0022Applied` call at `:345`, as a new lettered check.

### G6-10 [minor] `tasks/book-persistence-plan.md:3644` — schedule row 2 still describes A0 step 2 as a STOP the operator receives

Row 2 reads *"**A0 step 2 STOP handed to the operator** (harness stale head) ... The row stays
because the handoff is still a real step of A0 and **a re-run of the plan performs it**"*. F15
rewrote A0 step 2 (`:2588-2601`) into a past-tense baseline observation whose instruction is *"Record
that and continue. Do not repair it here"*. A re-run therefore performs an observation, not a
handoff, and row 1 already carries *"plus A0 step 2's harness observation"*. **Fix:** row 2 becomes
historical in wording as well as in its `RELEASED, done` state, or is struck through the way the O1
row at `:3664` is.

### G6-11 [minor] `tasks/book-persistence-plan.md:3652` — row 7w's blocker "then step 7" collides with A3 step 7, which is row 7w's own subject

Row 7w's `Blocked by` reads *"**gate 5**, then step 7, and **step 6a**"*. Row 7w's content is A3
steps 6 and 7. So "step 7" in its own blocker column reads as A3 step 7, which is part of the row.
This is the referent collision F18 had just fixed for row 9a in the same revision (*"'step 8'
collides with A3 step 8"*), reintroduced two rows above the fix. **Fix:** write "row 7" and "row 6a",
or adopt F18's own resolution and say "schedule row 7".

### G6-12 [minor] `tasks/book-persistence-plan.md:2345` — A-D32's "Reversibility high, four lines" no longer describes the prescribed change

The rev 6 block was four lines. The rev 7 block at `:3060-3069` is eight, plus one
`add_done_callback` line at the creation site, plus the `sampler_task = None` initialisation. Same
class as F11: a size or radius claim left behind by its own correction. **Fix:** "ten lines across
two sites" or drop the count, which is what F7 did for the producer-cancel number and for the same
reason.

---

## Open questions

Neither confirmed nor refuted, listed so rev 8 can close them cheaply.

1. **Does option 1's `downgrade 0021` leave `Assert-0015Objects` through `Assert-0021Applied` true?**
   Those six calls at `scripts/test_migrations_timescale.ps1:351-356` carry comments saying the
   object "survives a 0022-only rollback", which stops being the operation performed. Reading
   `0023` to `0034` for ALTERs on objects those functions assert found nothing obviously fatal, but
   the harness has never been observed past its first throw at `:219`, so nothing between `:220` and
   `:372` has ever run at head `0034`. The plan does handle the consequence: A3 step 5's verify says
   *"Anything else red here is A0's pre-existing STOP and is the operator's."* Worth one sentence in
   step 5 noting that the six comments need rewording when the operation changes.

2. **Is F9's fixture actually deterministic for the drop-the-`await` mutant?** I traced it and it
   holds. With non-yielding doubles between the cancel and `writer.stop()`, the mutant reaches
   `writer.stop()` without giving the loop away, and the first yield is the writer's own
   `wait_for(batch_writer_task, ...)`, at which point the sampler is ahead of the writer in the ready
   queue but needs two more hops (park, releaser, resume) while the writer needs one, so the row
   lands after `run_returned`. What the plan does not specify is the **fake writer's** `run()` shape;
   if the fake returns immediately rather than parking on the flush event, `run_returned` is recorded
   before either path emits and both arms pass. One added sentence pinning the fake writer to
   "parks until `stop()` sets the event, then records `run_returned`" closes it.

3. **`downgrade 0021` runs thirteen bodies today and fourteen once 0035 lands.** A-D34 and the rev 7
   header both say thirteen as a present-tense measurement of head `0034`, which is correct and which
   I verified by counting the chain `0034` down to `0022`. A3 step 9 runs it at head `0035`. Not a
   defect, but the number is quoted as a property of the decision rather than of a moment.

---

## Which of gate 5's 19 are genuinely closed

Verified closed, by opening the cited source and reading it:

| # | Status | Evidence |
|---|---|---|
| **F1** (blocker) | **CLOSED** | `:2836-2846` now says ADD beside `Assert-0022Reverted`, does not replace it, and drops the "0022's objects still present" requirement. `scripts/test_migrations_timescale.ps1:241-248` does assert absence, and `:348-372` is the idempotence block, both as cited. |
| **F2** (blocker) | **PARTIALLY CLOSED — G6-2** | The code block at `:3060-3069` is correct and handles the already-failed task, the unbounded await and the single site. A-D32's decision cell and the bullet header above the block still prescribe the rejected form. |
| **F3** | **CLOSED** | Row 7w exists, row 7 is narrowed to steps 1 to 4, row 9 re-points to 7w. The mutex at `:3607` and the blocker columns now agree. The collision set it cites is wrong (G6-7) but the split is right. |
| **F4** | **CLOSED** | Verified independently: `alembic/versions/` holds `0022` through `0034`, so `downgrade 0021` executes thirteen `downgrade()` bodies. The correction is at `:783-788` and `:2361-2366`. |
| **F5** | **CLOSED** | The four `R1` state-assertions are swept (`:1006`, `:2287-2290`, `:3400-3405`, `:3512-3519`) and `:3477` relabels the risks bullet. The three surviving `R1` at `:993`, `:998`, `:1327` are section pointers covered by the declared alias at `:665-668`, not open-state claims. The standing sweep instruction is at `:671-683`. |
| **F6** | **CLOSED** | Success criterion 2 at `:2194-2199`, A3 step 9 at `:2959-2961`, the risks bullet at `:3441-3444` and `:3435-3437` all now say `downgrade $revertTo`. The one surviving `downgrade -1` instruction, at `:2937`, is explicitly defended at `:2938-2943` as the migration's own smoke test, and that defence is correct. |
| **F7** | **PARTIALLY CLOSED — G6-2** | `:3089-3090` and A-D32's rationale half are correct at `:6196-6220` and twenty-two. I verified the range: nineteen unconditional cancels at `main.py:6196-6214`, three conditional at `:6215-6220`. A-D32's decision cell and `:3057` still say `:6206-6220`. |
| **F8** | **PARTIALLY CLOSED — G6-5** | A-D21 and the gate 3 blocker 5 row are corrected. Verified: `monitoring/service.py:271-280` holds exactly eight tables, `:318-327` is `self._thresholds`, `:754` opens the gauge loop and `:766` builds the key, `:681` is `_collect_recorder_metric`, `:302` and `:312` are the `batch_writer` parameter and attribute. `tests/test_monitoring.py:1242` is the count assertion. A3 step 7 at `:2883` still says `:1204-1208`. |
| **F9** | **CLOSED** | `:3126-3145` specifies two events, a releaser task and non-yielding doubles, and both mutations now have stated deterministic failures. Traced against the real shutdown path and it holds. One unspecified fixture property, open question 2. |
| **F10** | **CLOSED** | `:2132-2140`. The narrowing agrees with the schedule and with the Part C banner at `:1888-1889`, which already carved C0 and C3 step 14 out at `high`. One false set-equality clause, G6-8. |
| **F11** | **PARTIALLY CLOSED — G6-6** | A-D30 at `:2337-2343` and schedule row 10 at `:3661` are both corrected, and row 10's decoupling is sound (7m reaches it transitively through row 9 → 7g → 7m). O3's own `:895` is not. |
| **F12** | **CLOSED** | `:2847-2851` adds the re-upgrade call at `:364-371` and closes the leg with `Assert-HeadRevision $repo.Head`. Verified `:364-371` is the re-assert sequence. One gap on the head-side call, G6-9. |
| **F13** | **CLOSED** | `:2356` names the functions with the lines. Verified: `Assert-0022Reverted`'s revision check is `scripts/test_migrations_timescale.ps1:239-240`, `:219` is inside `Assert-0022Applied`, `:243` is the first table throw. |
| **F14** | **CLOSED** | `:3236-3241`. Recounted against the table: twelve CONTESTED rows, seven direct (7, 7w, 7h, 9, 10, 11, 12), five inherited (7m, 7g, 9a, 9b, 9w). Arithmetic correct. |
| **F15** | **CLOSED** | A0 step 2 at `:2588-2601` is a past-tense observation with "Record that and continue". One residual in schedule row 2, G6-10. |
| **F16** | **CLOSED, mechanically** | Ran it. `PYTHONPATH=src python -m pytest tests/test_config_env_aliases.py tests/test_config_golden_snapshot.py -q` → **33 passed**. `tests/test_config.py` → "no tests ran", the file does not exist. The golden-snapshot exclusion of root `Settings` is at `tests/test_config_golden_snapshot.py:93-96`, so the plan's warning that this verification proves nothing on its own is correct. |
| **F17** | **CLOSED** | A4's banner at `:2974-2980` says `xhigh` steps 1 to 6 and `high` for step 7, matching schedule row 9w's `high`. |
| **F18** | **CLOSED** | Row 9a now says "row 8". The identical class reappears in row 7w, G6-11. |
| **F19** | **CLOSED** | A-D33 at `:2346-2353` states the rule: a finding against the released half goes on the fix list and does not return it to CONTESTED, and the one thing that would return it is a finding that the release decision itself was unsound. I applied that rule; none of my twelve findings is of that kind. |

**Score: 14 of 19 genuinely closed, 4 partially closed (F2, F7, F8, F11), 1 closed with a residual
that I graded a minor rather than a reopening (F15).** Both of gate 5's blockers are among the
partials.

---

## The three axes

### Axis 1: the rev 7 delta

The dispatch's premise held. Both of gate 6's most serious findings are inside text rev 7 wrote or
touched, and the pattern is now specific enough to name: **rev 7 corrected the annotations and left
the claims.** Four separate times (G6-2 twice over, G6-5, G6-6) rev 7 appended a ⚠️ note explaining
that the sentence above it is wrong, and did not change the sentence. In two of those the wrong
sentence is the normative one and the correct sentence is the gloss, which inverts the authority
order the document otherwise keeps. This is a mechanical failure mode with a mechanical fix: when a
correction is written as an annotation, the annotated text must be edited in the same pass, and a
grep for the retired string is what proves it. `rg '6206-6220' tasks/book-persistence-plan.md` would
have caught G6-2 in one command. The delta's positives are real too: F1, F3, F9, F13 and F14 are
carefully done, F4's refutation was measured rather than argued, and F16 was verified by running the
command, which is the standard the rest of the sweep did not meet.

### Axis 2: composition

The parts still compose, and the two composition defects I found are both documentary rather than
structural. The dependency graph is sound: row 10's decoupling from 9b does not orphan the schema,
because 7m is reachable through row 9 → 7g → 7m; row 7w's mutex against C3 is complete, because row
4 is reachable through row 7 → 6b → 4 even though 7w names only 6a; and the twelve CONTESTED rows all
reach a gate, which I recounted independently and confirmed. The file collision set is misstated in
one place (G6-7) but the conclusion drawn from it survives. What does **not** compose is the release
condition itself: the schedule's binding column names a gate that has run and returned FIX-FIRST
(G6-1), which is the third consecutive gate at which the blocker column has disagreed with the prose
two hundred lines away. Rev 4 fixed it for row 7h, rev 6 fixed it for "the fourth council gate", rev
7 reproduced it for gate 5. Rev 8 should fix the class rather than the instance, by writing the
release condition as a forward reference ("the next gate that passes") in one place and citing it
everywhere else.

### Axis 3: is the sweep itself complete

No, and it failed in both of the two shapes the dispatch named, plus a third. **The alias shape** did
not recur: the `R1` sweep is done and the standing instruction at `:671-683` is the right general
fix. **The status-is-not-mechanism shape did recur, at the top of the document's own hierarchy**: rev
7 swept every status line that said A3 to A7 wait on gate 5 in the STATUS, NEXT and OPEN blocks, and
left the mechanism, which is the schedule's `Blocked by` column, A-D33's headline and the phase
banners (G6-1). That is the same failure as rev 6's `downgrade -1` residue, one level up, and it is
larger because the mechanism it left is the binding artifact. The third shape is new and worth
recording for gate 7's dispatch: **a correction written as an annotation does not sweep the sentence
it annotates.** Four instances, listed under axis 1. A sweep for it is cheap and specific: for every
⚠️ note added in a revision, grep the retired string and confirm zero live hits outside the note
itself.

---

## What I verified

**Ran:**

- `git rev-parse --short HEAD` → `531d03b`. Pinned before reading anything.
- `git diff --stat a7ed212..531d03b -- tasks/book-persistence-plan.md` → 476 insertions, 89
  deletions. Read the full 827-line diff.
- `PYTHONPATH=src python -m pytest tests/test_config_env_aliases.py
  tests/test_config_golden_snapshot.py -q` → **33 passed** in 4.73s. Closes F16 mechanically.
- `PYTHONPATH=src python -m pytest tests/test_config.py -q` → no tests ran; the file does not exist.
- `git show 531d03b:tasks/book-persistence-plan.md` for every plan citation.

**Read and checked at `531d03b`:**

- `src/booksmart/main.py:1850-1862` (writer construction), `:1894`, `:1898-1900` (`order_book`),
  `:1086-1106` (twelve retention targets), `:3073-3080` (`MonitoringService` call),
  `:5695` (`log_background_task_exception`), `:5741`, `:5783-5789` (writer task and done-callback),
  `:6188-6242` (the whole shutdown run).
- `src/booksmart/monitoring/service.py:271-280` (eight tables), `:302`, `:312`, `:318-327`,
  `:681`, `:748-771` (the gauge loop).
- `src/booksmart/recorder/batch_writer.py:76`, `:159`, `:176`, `:184`, `:199`, `:236`, `:257-264`.
- `src/booksmart/core/models.py:386-398`.
- `src/booksmart/config.py:506`, `:535`, `:541-550`, `:551`, `:554`.
- `scripts/test_migrations_timescale.ps1:18-63`, `:66-210`, `:212-250`, `:286-314`, `:340-379`.
- `tests/test_monitoring.py:1238-1242`.
- `tests/test_config_golden_snapshot.py:88-100`.
- `tests/test_core_postgres_migration.py:11`, `:57`, `:65`.
- `alembic/versions/` listing, to count the chain `0022` to `0034`.

**Counted mechanically:** 31 `asyncio.create_task` against 2 `add_done_callback` in `main.py`; 3
`add_done_callback` in all of `src/booksmart/`; 19 unconditional plus 3 conditional cancels at
`main.py:6196-6220`; 9 entries in `$expectedHypertables`; 8 entries in `_HYPERTABLE_SIZE_TABLES`;
13 revisions from `0034` down to `0022`; 12 CONTESTED schedule rows, 7 direct and 5 inherited.

**Could not check:**

- The migration harness cannot be run here; it needs Docker and a scratch Timescale container on
  5439. Every claim about what `downgrade 0021` does past the first throw is read from the script and
  the migration chain, not executed. Open question 1.
- The full suite was not run. `python -m pytest tests -q` is A0 step 1's job and the plan's own
  baseline; running it here would have produced a number with no committed baseline to compare
  against.
- `docs/book-persistence-plan-council-5-review.md` was used only for the F-number mapping in the
  plan's own header. I re-derived each finding's closure from the source rather than from the report,
  so a wrong claim in the report would not have propagated into this gate.

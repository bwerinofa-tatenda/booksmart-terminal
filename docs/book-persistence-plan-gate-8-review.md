# Gate 8 review: tasks/book-persistence-plan.md rev 9

```
STATUS: complete
LAST UPDATED: full report written; verdict FIX-FIRST; A3 to A7 NOT released
LEGS: <fable: THE ONLY LEG, blind review complete, findings below>
      <codex: NOT DISPATCHED, per explicit dispatcher instruction: the provider is dead on this
       machine (58 min no log write, cancel=thread-not-found, result=no-job). SINGLE-MODEL GATE.>
CONFIRMED: G8-1 (major), G8-2 (minor), G8-3 (minor), G8-4 (minor), G8-5 (major), G8-6 (major),
           G8-7 (minor)
OUTSTANDING: nothing
```

## Frame

Reviewed subject: **rev 9 = `ce829c6:tasks/book-persistence-plan.md`** (blob `614b8d4`), delta
`149a364..ce829c6`, 247 insertions, 76 deletions. `git rev-parse --short HEAD` returned `ce829c6`
at review start; HEAD then moved to `3d39d23` mid-review via `d9bfbb7` (the sanctioned
dispatch-record commit, 15 net lines in the NEXT log field after `:370`, read in full, nothing else
touched). **All plan line numbers below are `@ce829c6`**; for lines past `:370` add 15 to resolve
against `3d39d23`. `src/booksmart/main.py` and `scripts/test_migrations_timescale.ps1` are
unchanged `0fd04f9..3d39d23` (measured), so every source anchor in the gate 7 documents carries.

**Single-model gate: Fable 5 at max effort. Not a council.** This line is the explicit statement
required by the reviewer protocol. There is no second leg, so the Disagreements section is
structurally empty, and every finding below carries source `fable`.

Scope per dispatch: (a) the rev 9 delta, hardest at A4 step 2's two new red tests; (b) the sweep
axis, multiline; (c) applied-or-annotated for gate 7's seven findings; (d) attack section 7 of the
gate 7 report. Composition only as a falsification target.

## Verdict

**FIX-FIRST. A3 to A7 are NOT released; they stay CONTESTED.** Single-model review, stated as
such. Three majors, four minors, no blocker. What forces the verdict: rev 9's one deliverable
change (the red test that pins the shutdown bound) does not work as specified in either possible
implementation (G8-1, demonstrated empirically); the release machinery itself carries a live stale
release condition that every sweep has missed (G8-5); and the binding cell that defines the
releasing gate prescribes an instrument (the two-model council) that the last two gates measurably
were not, so even a PASS today could not release cleanly until the operator reconciles it (G8-6).

## Cull

15 raw candidates entertained -> **7 confirmed** (3 major, 4 minor) -> **5 refuted** with the
refuting fact recorded below -> 2 declassified to notes (real observations, not defects; kept in
the Observations section, not silently dropped). Separately, the section 7 attack ran 12 rows of
the gate 7 verification table against source and **0 rows broke**, and the sweep axis re-ran every
retired string multiline and confirmed gate 7's findings 2 to 5 were **applied**, not annotated.

## Findings (verified, severity order)

### G8-1 [fable] [major] plan `:3612-3623` (A4 step 2, the new red test for the timeout bound): the stated mutation does NOT make the test red, and no implementation of the specified double makes the test work as specified. EMPIRICALLY DEMONSTRATED, both branches.

The test spec: sampler double "catches `asyncio.CancelledError` and then parks forever rather than
returning"; run the shutdown path inside the test's own `asyncio.wait_for(..., timeout=15.0)` and
"assert it returns"; mutation = replace `await asyncio.wait_for(sampler_task, timeout=5.0)` with a
bare `await sampler_task`; claim (`:3618`): "the shutdown never returns, the test's outer bound
fires and it goes red."

**That claim rests on a wrong model of `asyncio.wait_for`, and the mutant survives.** When the
outer 15 s bound fires, it cancels the shutdown task; a task awaiting another task delivers that
cancel INTO the awaited task (`Task.cancel` cancels `_fut_waiter`), so the second cancel kills the
parked sampler double, whose park sits outside any handler ("catches ... and THEN parks");
`await sampler_task` then raises `CancelledError` inside the shutdown site, where the mutation left
the surrounding `except (asyncio.CancelledError, asyncio.TimeoutError): pass` standing (plan
`:3492-3501`); the shutdown **continues and completes normally**, and the outer `wait_for` returns
the result instead of raising `TimeoutError` (both the 3.12 implementation and 3.11's
`try: return fut.result() / except CancelledError: raise TimeoutError` tail return the value when
the cancelled task completes normally). The test's "assert it returns" holds. **Green mutant.**

Measured, Python 3.12.10, timeouts scaled 10x down (5.0 to 0.5, 15.0 to 1.5), scratchpad
`repro_outer_bound.py` modelling the plan's own snippet verbatim:

```
mutated=False: outer wait_for RETURNED 'shutdown-returned'  -> test GREEN after 0.51s
mutated=True : outer wait_for RETURNED 'shutdown-returned'  -> test GREEN after 1.51s
```

**And the other double shape fails the other way.** A double that literally matches the test's
name (`while True: try/except CancelledError`, swallowing every cancel) makes the UN-mutated
positive arm hang forever: `wait_for` cancels the task and then waits for the task to actually
finish, the sampler swallows every cancel including the outer bound's, and nothing ever fires.
Measured: `repro_swallow_all.py`, un-mutated site, killed only by an 8 s hard subprocess timeout.
And `pyproject.toml` carries **no pytest-timeout** (measured), so in this suite that branch is a
wedged run, not a failure. So: cancellable double = mutant survives; faithful uncancellable double
= correct code hangs the suite. **There is no double shape under which the specified test pins the
constant.**

Two consequences:

1. **The test needs a different red mechanism, not a word fix.** The minimal sound design keeps
   the catch-once-then-park double (positive arm returns in about 5 s via the site's own
   `TimeoutError`) and adds an **elapsed-time assertion**: record `loop.time()` around the
   shutdown, assert it returned AND took under about 10 s. Un-mutated: about 5 s, green. Mutated:
   the outer bound's cascade rescues the return at about 15 s and the elapsed assertion goes red,
   or the run times out, also red. The 5.0 constant stays unpatched and stays the guard.
   (`asyncio.wait_for(asyncio.shield(shutdown()), 15.0)` would also make the outer bound a real
   `TimeoutError`, at the cost of a leaked pending task at loop close; the elapsed assertion is
   cleaner.)
2. **A-D32's "bounded" should be stated precisely, because the stronger reading is what produced
   this test.** `wait_for(task, 5.0)` bounds shutdown only against a sampler that honours
   cancellation at its next await point. Against a task that swallows `CancelledError`, or one
   wedged in a blocking sync call, the shutdown still hangs forever with the guard in place. For
   the real `ColumnSampler` the cancellable case is the realistic one, so the DESIGN stands; but
   "a shutdown that can hang forever is green" (`:3621-3623`) overstates what any arm can pin, and
   A-D32's cell should say "bounded against a cancellable task".

Why major and not blocker: the defect is self-revealing at the pin-the-defect step this repo
mandates (the implementer runs the mutation and finds it green after 15 s), so it cannot silently
ship a false guarantee, and it releases nothing on the irreversible path. Why major and not minor:
it is the only deliverable change in rev 9, both implementations of the spec fail (one
green-mutant, one suite-hang), and the repair is a design change to the test.

### G8-5 [fable] [major] plan `:852-861` (STATUS block, OPEN field): a live, present-tense release condition two generations stale, carrying the exact claim the release machinery exists to prevent, and it has now survived FOUR sweeps on a fourth distinct mechanism.

The OPEN field reads: "**What A3 to A7 wait on is GATE 6 over the rev 7 delta.** ... Rev 7
discharged the FIX-FIRST by clearing all 19 findings, so what is left is the confirmation, not the
work." Gate 6 ran and returned FIX-FIRST; rev 8 answered it; gate 7 ran and returned FIX-FIRST;
rev 9 answered that; gate 8 is running now. So the sentence names a completed gate as the live
blocker (the direction that authorises work), and "what is left is the confirmation, not the work"
reads today as "the release is a formality", which two consecutive FIX-FIRST gates have falsified.

Three things sharpen it past bookkeeping:

- **The line's own maintenance note proves it is maintained-current, not historical**: "This line
  said 'what A3 to A7 wait on is GATE 5' until the gate returned, and then 'REV 7' until rev 7
  landed. Kept visible because a plan that still names a completed gate as its blocker is exactly
  the stale cross-reference class..." (`:858-861`). The line became the very thing its own caption
  warns about, and it has missed two updates since the caption was written.
- **It falsifies rev 9's freshly restated completeness claim.** The G6-1 bullet (`:61`) says the
  surviving stale-release instances are exactly one past-tense narrative site. This is a second,
  present-tense, unquoted one.
- **Why every sweep missed it**: the sweep patterns cover the "ships / passes / released by"
  verb forms; this line's verb is "wait on". That makes the sweep axis positive for the fourth
  consecutive gate, each time by a new mechanism: alias (gate 5), status-not-mechanism (gate 6),
  line-straddle (gate 7), verb-not-in-pattern (gate 8). The pattern list is enumerable but the
  paraphrase space is not; the durable fix is to make the OPEN field carry the same pointer form
  the banner now carries ("what A3 to A7 wait on is **the releasing gate A-D33 names**") rather
  than a number that must chase the schedule.

Fix: replace the sentence with the pointer form, and delete or date the "discharged the FIX-FIRST
... confirmation, not the work" clause. Major and not blocker: it sits in a log field whose
sibling NEXT and GATE fields are correct and fresher, so a reader of the whole block gets the
current state; but it is the only field a reader checking "what is open" reads first.

### G8-6 [fable] [major] plan `:2715` (A-D33 cell) and `:3896`: the binding definition of the releasing gate still prescribes "the two-model council" while gates 7 and 8 both ran as a single leg, and the reconciliation lives only in narrative and log fields. G6-2's shape applied to the release instrument itself. OPERATOR DECISION REQUIRED.

A-D33's cell: "Its scope is unchanged and is still the two-model council over (a) every section
rev 5 and rev 6 changed, (b) the composition axis, and (c) ... whether the sweep itself is
complete." And `:3896` (effort routing, binding text): "the **plan-level re-gate is the two-model
council**, per the operator's ruling". Meanwhile the rev 9 header (`:31-35`) documents gate 7 as
"a SINGLE leg, Fable at max effort", and the STATUS log records gate 8 dispatched the same way
because Codex is dead on this machine and the Opus subagent path is quota-exhausted until
2026-08-19.

The contradiction is load-bearing on the release rule: A-D33 says "the gate that releases A3 to A7
is THE NEXT GATE THAT PASSES", and the gate now running is not the instrument the same cell
defines. Had gate 8 passed, the release would rest on a gate the binding cell does not recognise;
as long as the cell stands unamended, the next single-leg pass is contestable, and A3 is the
irreversible Timescale migration. The plan's own G6-2 lesson is that a correction (here: the
single-leg reality) recorded in annotations and logs has not been applied until the binding
sentence is edited. Both current sentences were true when written; the world moved.

Fix, and it is the operator's to take because it is plan text governing a release: either amend
A-D33's scope sentence to name the actually available instrument (single strong leg at max effort
while the council is unavailable, council restored when it is), or rule explicitly that a
single-leg pass releases. This round the contradiction is moot in practice, because the verdict is
FIX-FIRST on independent grounds; it stops being moot on the first gate that would otherwise pass.

### G8-2 [fable] [minor] plan `:75` (rev 8 header bullet, rev 9's own insertion): "G6-7 is the third major" is a wrong ordinal introduced by the fix for the attribution finding.

Gate 6's report (`docs/book-persistence-plan-gate-6-review.md:173,205,228,248`): the majors are
G6-4, G6-5, G6-6, G6-7 in that order, so G6-7 is the FOURTH major, and in the bullet's own
enumeration ("Four majors and five minors. G6-4 makes...") it is also the fourth item. The gate 7
report's loose phrase "G6-5 is :2883, G6-6 is :895, G6-7 is the collision set, all three majors"
(meaning: those three are all majors) was transcribed into an ordinal. Same shape as the G6-12
irony the plan itself names two cells later: a count defect introduced by the repair of a count
defect.

### G8-3 [fable] [minor] plan `:31` and `:345` (rev 9 header, LAST UPDATED): the exclusivity-claim finding is cited at "`:3022`" and the claim was never at `:3022` in any revision.

At `149a364` the "deliberately nowhere else" sentence is at `:3007` (measured; the gate 7 leg and
report both cite `:3007`); `:3022@149a364` is A3 step 1's mutation line, unrelated. At `ce829c6`
the repaired sentence sits at `:3140`. So `:3022` resolves to the wrong text in both the revision
the finding was raised against and the revision that cites it. Two occurrences, both rev 9
insertions, both unqualified by sha while the same header uses the `@531d03b` qualifier convention
four lines up.

### G8-4 [fable] [minor] plan `:61` (G6-1 bullet, rev 9's own insertion): "`:2586` is the whole of that list" was stale the moment it was committed, displaced by rev 9's own insertions.

The past-tense survivor ("released by gate 3 and gate 4") is `:2586@149a364`, and rev 9's roughly
133 inserted lines above it moved it to `:2719@ce829c6` (measured, `grep -n` on both blobs). The
bullet cites its own file's line number, unqualified, in the very commit that displaced it. A
reader auditing the sweep opens `:2586` of the file in front of them and finds an unrelated
golden-fixture sentence. Fix: the `@149a364` qualifier, or no number at all. (Content-wise the
claim is ALSO falsified by G8-5, which is a second surviving instance of the class; the two
findings are one defect in the claim and one in the citation.)

### G8-7 [fable] [minor] plan `:12-13` and `:3140` (both rev 9 insertions): "the first one committed inside the cell that documents G6-2" is false on both available readings.

The only cell that documents blocker G6-2 is **A-D32's** (`:2714`, which carries the full G6-2
narrative); the fifth instance of the annotate-do-not-apply shape was committed in the **A3
release banner**, roughly 426 lines away, which is not a cell and, at the time of the commit,
documented **G6-1**: the rev-8-era note reads "⚠️ **Rev 8 replaces the number with the pointer
here** (gate 6 blocker G6-1)" (measured at `149a364:3007`). The banner note only came to mention
G6-2 in rev 9, in the same edit that wrote the disputed sentence. What would be true: "the first
one committed inside an annotation about a gate blocker". A reader auditing the five instances
goes to A-D32's cell for the fifth and finds only the first. Same class as G8-2/G8-3/G8-4: rev 9's
fresh commentary about the defect record adds defects to the record. **"The newest text is the
weakest text" now holds for the fifth consecutive gate.**

## Observations (raised during review, declassified: not defects)

- **The banner's repaired pointer itself straddles a line break.** `:3136` ends "It ships after
  the" and `:3137` begins "releasing gate (A-D33) passes it". A single-line count of the full
  pointer phrase returns 11 and misses exactly the instance rev 9 added to fix gate 7's blocker;
  `rg -U` finds 12 (both measured). Not a defect, since the pointer is present and correct, but it
  is the sweep lesson demonstrated recursively: any future single-line count of the pointer will
  silently undercount, so the plan's instinct to make `rg -U` the only accepted sweep tool is
  right and should extend to VERIFICATION counts, not just defect sweeps.
- **Test 2's structural assertion has no public API.** "assert `sampler_task` carries a
  done-callback" (`:3627`) pushes an implementer at `Task._callbacks`, a private attribute. The
  functional arm (drive a raise, assert the ERROR record) carries the entire pin on its own, since
  the mutation deletes the attach and the record disappears. Drop or soften the structural clause
  at implementation.

## Refuted findings (the cull, with the refuting fact)

1. **"Test 2 is broken by the early return at `main.py:5697-5698`"** (dispatch-posed question,
   investigated as a candidate): REFUTED. The spec itself handles it: "the test must therefore
   drive a raise, not a cancel" (`:3632-3635`), and the early return plus the
   `"%s task failed"` ERROR log at `:5702-5706` are exactly as the plan describes (read in
   source). Test 2 is sound as specified, and its stated mutation (delete the attach at
   `:5783-5789`) genuinely goes red via the missing log record.
2. **"The rev 7 header `:93-95` is a live stale FIX-FIRST claim"**: REFUTED. It is
   historical-by-position, inside a dated revision-header sequence, and does not state a present
   release condition.
3. **"The DONE field entry at `:745` is stale"**: REFUTED. It is sha-dated (carries its commit),
   which is the log convention the STATUS block defines; a dated log line cannot be stale, only
   superseded.
4. **"'gate 4 passes' at `:826`/`:1284` are surviving retired-phrase instances"**: REFUTED. Both
   are the noun sense (a gate's review passes over the text), not the release-condition verb;
   `:283` is a negation ("has not been through a passing gate"), which asserts nothing stale.
5. **"`:2916`/`:3919` 'nowhere else' claims are further exclusivity defects"**: REFUTED. Both are
   about different subjects (fixture and harness scope), not the release pointer, and both are
   accurate where they stand (grep-checked).

## Scope (b): the sweep axis, re-run multiline

All sweeps run with `rg -U` (or equivalent multiline handling) over the `ce829c6` blob, per the
dispatch's instruction that a single-line grep is no evidence:

- "gate N passes it / ships after gate N": **zero live instances**; the banner now carries the
  pointer (line-straddled, see Observations). The one live stale release condition that DOES
  survive uses the verb "wait on" and is G8-5.
- "the fourth council gate": 7 sites, all historical narrative or quotation (`:51`, `:179`,
  `:392`, `:702`, `:2715`, `:4023`, `:4120`).
- "6206": 10 sites, count unchanged from gate 7, all quoted corrections or prohibitions.
- suppress-near-CancelledError: 4 sites, all quotes of the retired form or explicit prohibitions.
- "Codex is back": only inside the retraction sentence (`:363`). "GATE 7 IS DISPATCHED" / "FROZEN
  AGAIN": zero.
- Releasing-gate pointer: 12 instances multiline, 11 single-line (the straddle).

## Scope (c): applied or merely annotated, per gate 7 finding

1. Banner pointer (the blocker): **APPLIED** (`:3136-3137` edited sentence, retired phrase gone).
2. "48%" survival-rate label: **APPLIED** (survives only as a quoted correction).
3. A-D32 "two sites" vs three: **APPLIED** (cell enumerates three, correction inside the cell).
4. G6-5/G6-6 site numbers: **APPLIED** (corrected at the claim).
5. Exclusivity claims (`:3007`/A-D33): **APPLIED** (sentences edited to claim only what a sweep
   checks) - though the header's CITATION of this finding is wrong (G8-3).
6. Unexercised-region self-contradiction: **APPLIED** (definition-vs-call-site distinction now in
   the text, and it matches source: definition `:217-236`, first call `:345`, no earlier call).
7. The two red tests: **APPLIED in form** (both tests present in full) - but test 1's content is
   defective (G8-1).

Rev 9 is not an all-insertions revision: the delta deletes 76 lines, including the retired
phrasings themselves.

## Scope (d): the attack on gate 7's section 7 verification table

12 rows spot-checked against source; **0 rows wrong**. Verified directly: `main.py:5697-5698`
early return; `"%s task failed"` ERROR log `:5702-5706`; batch-writer precedent `:5783-5789`;
`batch_writer = None` at `:1850`; shutdown geometry `:6220` (last producer cancel) / `:6221`
(`ws_server.stop()`) / `:6226` (`if batch_writer:`); 31 `create_task` sites vs 2
`add_done_callback` (measured); harness `Assert-0022Applied` definition `:217-236` with the `:219`
throw, `Assert-0022Reverted` `:238-250`, `Invoke-Alembic @('upgrade','head')` at `:286`, head
asserts `:317-341`, first 0022 call at `:345` with none earlier, downgrade sequence and comments
`:349-356`. The gate 7 leg's self-correction of its own `:288` citation to `:421` also confirmed
right. The author's verification table held everywhere I pushed on it.

## Disagreements

None possible; single leg. The protocol's cross-model adjudication did not run, and this report
does not claim its strength. What a second leg would most usefully have contested here is G8-1's
severity and the G8-6 grading, both of which are judgment calls made by one model.

## Open questions

- **G8-1's green-mutant demonstration was measured on Python 3.12.10 only.** The container is
  python:3.11-slim; no local 3.11 exists and the Docker daemon was down during review (Saturday,
  stack presumably deliberately offline), so the 3.11 leg rests on the CPython 3.11 `wait_for`
  tail (`try: return fut.result() / except CancelledError: raise TimeoutError`), which returns the
  value when the cancelled task completes normally, i.e. the same green outcome. One command
  closes it when the daemon is up:
  `docker run --rm -i python:3.11-slim python - < repro_outer_bound.py`.

## What I verified

- `repro_outer_bound.py` (scratchpad): the plan's shutdown snippet verbatim, timeouts scaled 10x
  down, both arms; mutated arm GREEN (outer wait_for returns), un-mutated arm green at the site
  bound. Python 3.12.10.
- `repro_swallow_all.py` (scratchpad): swallow-all double, un-mutated site; process killed only by
  the 8 s hard subprocess timeout, proving the hang.
- `pyproject.toml`: no pytest-timeout (grep).
- `src/booksmart/main.py` and `scripts/test_migrations_timescale.ps1`: unchanged
  `0fd04f9..3d39d23`; all anchors listed under scope (d) read in source.
- Both plan blobs (`149a364`, `ce829c6`) materialised to scratchpad and diffed (CRLF-normalised);
  the 15-line `d9bfbb7` dispatch-record delta read in full.
- Gate 6 report, gate 7 report and gate 7 fable leg read whole; ordinals and citations checked
  against them.
- All sweeps under scope (b), multiline.
- NOT checked: nothing in `src/` beyond the anchors above changed behaviourally in this window
  (out of scope; the delta under review is a plan document); the Python 3.11 measurement (open
  question above); the running containers (daemon down).

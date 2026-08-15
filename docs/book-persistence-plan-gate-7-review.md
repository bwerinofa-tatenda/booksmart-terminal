# Gate 7 review: `tasks/book-persistence-plan.md` rev 8

```
STATUS: CLOSED. VERDICT FIX-FIRST. A3 to A7 STAY CONTESTED.
LAST UPDATED: Fable leg returned and was committed raw at a215a8c before any finding was acted
              on. All seven findings verified against source. Rev 9 applies all seven.
SUBJECT: tasks/book-persistence-plan.md at rev 8, unchanged since d19e826 and frozen for the gate
PINNED AT: 0fd04f9 for the verification pass; the Fable leg pinned itself at 149a364. The only
           commit between them, f30f9a1, touched tasks/lessons.md and this file, so every source
           anchor in both carries.
LEGS: <opus: NOT AN INDEPENDENT LEG, see the degradation note. Its verification pass is below.
       ⚠️ TWO OF ITS CONCLUSIONS WERE WRONG and the Fable leg caught both; see section 6.>
      <fable: THE INDEPENDENT LEG, RETURNED. `opus-reviewer` definition at effort max with the
       model overridden, read the tree at 149a364, 61 tool calls over 30 minutes. Raw leg is
       docs/book-persistence-plan-gate-7-fable-leg.md, committed UNEDITED at a215a8c.>
      <codex: DEAD, cancelled. Job task-msuq9f60-nfsi5b, session
       01a006bf-a025-7972-95c7-ac88c124c64b. Reported `running` for an hour on a thread the
       provider says does not exist; log untouched for 58 minutes. NOTHING RESTS ON IT.
       DO NOT RE-DISPATCH A CODEX LEG without a probe shaped like a long agentic review.>
      <codex scratch: C:\Users\Tatenda Bwerinofa\.claude\jobs\09cd7c48\tmp\codex_leg_raw.txt
       holds 16,227 bytes of PARTIAL transcript from the killed foreground pipe. It is NOT a leg
       and must never be consolidated as one.>
FINDINGS: 1 blocker, 0 majors, 6 minors. Cull 15 raw -> 8 verified -> 6 refuted -> 1 folded.
          Every one verified against source by this session before rev 9 applied it; the
          verification of each is in section 7, including the ONE anchor the leg got wrong.
NEXT: GATE 8 on rev 9, single Fable leg at max, scope narrowed to the rev 9 delta plus the sweep
      axis plus applied-or-annotated. Spec in the plan's NEXT field under "the gate 8 dispatch".
      REPORT PATH: docs/book-persistence-plan-gate-8-review.md (already trackable, .gitignore:136
      `!docs/*-gate-*.md`, verified empirically rather than read off the pattern).
      DID IT LEAVE ANYTHING BEHIND?  ls -la docs/book-persistence-plan-gate-8-review.md
```

## ⚠️ This gate is DEGRADED, and the degradation is recorded before any finding

**Gate 7 was first dispatched as the two-model council (`opus-reviewer`) at commit `d19e826` and it
DIED.** The Claude weekly limit was reached mid-run (`resets Aug 19, 11pm Africa/Harare`). Its own
last line said *"The Codex leg returned. Now verifying its findings against source rather than
accepting them."*, so a full Codex review was produced, was paid for, and **was lost**: the report
path did not exist and the agent transcript on disk is 0 bytes. That is a lost artifact, and it is
escalated here rather than silently repeated.

**What the loss cost, precisely.** `opus-reviewer`'s own durability protocol says to create this
file as a near-empty skeleton *before investigating anything*, and to append the Codex leg's raw
output verbatim *before verifying the first finding*. The dead run did neither. The rule exists
exactly for what happened, so this file is created first this time.

**Two things about this run are weaker than a council and must be read with every verdict below.**

1. **There is no independent Opus leg.** The Claude weekly limit means no second Opus context can be
   spawned. The Opus work here is done by the same session that WROTE rev 8. That is self-review,
   and self-review is precisely what gates 5 and 6 caught twice: their third axis, "is the sweep
   itself complete", returned positive on two mechanisms *neither of which a self-review would have
   caught*. So this session's contribution is scoped down honestly: it VERIFIES findings against
   source and adjudicates, and it does not claim to be an independent finding pass.
2. **Gate 7 is therefore ONE independent leg plus author verification**, not a council. Whatever
   verdict it reaches is weaker evidence than gate 5's council was.

## 🛑 THE OPERATOR WAS RIGHT: THERE IS NO CODEX. The probe measured the wrong thing.

This supersedes everything in the next section, which is kept because the reasoning is the record.

**What I claimed:** Codex was back, measured rather than assumed. **What I actually measured:**
`codex --version` returned `codex-cli 0.144.1`, and a 12,521-token `codex exec` probe round-tripped
with exit 0. **What that proves:** the CLI answers a one-shot call. **What it does not prove, and
what the gate needed:** that a long review thread survives to completion. It did not.

| Evidence, at 19:54Z on 2026-08-15 | Reading |
| --- | --- |
| Job log last written `18:56:48.798Z` | **58 minutes with zero activity** |
| `codex-companion.mjs cancel task-msuq9f60-nfsi5b` | `Codex turn interrupt failed: thread not found: 01a006bf-a025-7972-95c7-ac88c124c64b` |
| `codex-companion.mjs result task-msuq9f60-nfsi5b` | `No job found for "task-msuq9f60-nfsi5b"` |
| `codex-companion.mjs status task-msuq9f60-nfsi5b` | `Phase: running`, `Elapsed: 1h 6m` |

**The status file is not a liveness signal.** It reported `running` for an hour on a thread the
provider says does not exist. Two things had already said so and I recorded both without drawing the
conclusion: the same listing carries sibling jobs stuck `running` at 12h, 23h and 44h, and the first
gate 7 attempt's own Codex leg *"returned"* into an agent that then died leaving nothing, which is
consistent with a thread that never really completed either.

**The lesson, and it generalises past this tool.** An availability probe must exercise the same shape
of work as the task. A one-shot round trip and a fifty-minute agentic review are different products
of the same CLI, and only the first was tested. Where a probe cannot be shaped like the work, **check
liveness from something the tool cannot fake**: here, the mtime of its own log. `os.path.getmtime`
on the job log answered in one command what an hour of polling `status` never would have.

**Consequence for the instrument.** Operator ruling 2 was conditional, *"if codex is running"*, and
Codex is not running. So **ruling 1 governs and the independent leg is FABLE at max effort.** The
wedged job is cancelled. Nothing below rests on Codex.

---

⚠️ **The section that follows was written while I still believed Codex was the leg.** It is kept
because the instrument reasoning is the record, and struck through by the block above.

⚠️ **The independent leg is CODEX**, and the instrument was ruled twice in the same hour. Both
rulings are recorded, because the second one turns on a fact the first did not have.

**Ruling 1, 2026-08-15:** *"theres no codex, use fable at max effort instead."* A Fable leg was
dispatched on the `opus-reviewer` definition (which carries `effort: max`) with the model overridden.

**Ruling 2, minutes later:** *"if codex is running forget using fable."* Codex **was** running:
`task-msuq9f60-nfsi5b` reported `running` at 23m31s and was still issuing search commands. So the
Fable leg was stopped and Codex is the leg. **The Fable run produced nothing** in its roughly two
minutes: no file, no partial output, nothing lost by stopping it and no orphan left behind. Its
`.gitignore` un-ignore line was removed in the same change that removed the leg.

**Why both rulings are kept rather than the surviving one alone.** The pair is the record of an
instrument decision made against a moving fact, and the second ruling is conditional on that fact
(*"if codex is running"*), so a reader who sees only the outcome cannot tell whether the condition
was checked or assumed. It was checked, twice, by command. This is the same discipline the dispatch
block demanded of the original instrument choice.

The `opus-reviewer` definition's own rule still governs the shape of the result: *"If the Codex leg
fails or is unavailable, say so explicitly in your verdict and report as a single-model review. Never
silently degrade a council to one leg."* Gate 7 is a single-model review plus author verification,
and the verdict says so.

Both facts bear directly on the question this gate exists to answer, and the answer is given at the
end on the evidence actually gathered, not on the strength the dispatch intended.

## ⚠️ A COMPANION JOB OUTLIVES THE SHELL THAT LAUNCHED IT. Do not re-dispatch on a timeout.

Recorded here because it nearly cost a second lost leg in the same hour as the first one. The Codex
leg was launched in the foreground and the **Bash tool killed the pipe at its 10-minute ceiling**
(`exit 143`), leaving 16,227 bytes of partial transcript and every appearance of a failed run. It had
not failed. `codex-companion.mjs status --all` showed `task-msuq9f60-nfsi5b` still `running` at
10m 19s and still issuing `Select-String` commands: **the companion registers a job that survives its
launching process**, so the dead pipe is a dead pipe and nothing more.

Three consequences, and the second is the one that matters:

- **Launch with `--background` and poll `status` / `result`.** Then the 10-minute ceiling never
  arises. The same status listing shows sibling jobs at 17m, 26m and beyond, so **a review of this
  size does not fit inside one foreground call** and the timeout was structural rather than bad luck.
- **On a timeout, run `status --all` BEFORE re-dispatching.** Re-dispatching would have paid for a
  second full review, thrown away a running one, and been indistinguishable in the record from a
  retry that was needed. This is the same class of loss as the dead Opus run above, arrived at from
  the opposite direction: there, work existed and looked like nothing; here, work existed and looked
  like a failure.
- **The partial pipe capture is not the leg** and must not be consolidated as if it were. It is named
  in `LEGS:` as a scratch path precisely so it cannot be mistaken for one, per the protocol's own
  rule about a scratch file not discharging the append step.

Noted in passing, not part of this gate: that same listing carries jobs stuck `running` at 12h, 23h
and 44h, which look wedged rather than live.

## Verification pass, run while the Codex leg was still working

This is the half this session can honestly contribute: **every checkable anchor rev 8 asserts, checked
against the file it names rather than against the plan's description of it.** It is not a finding
pass. Commands were run at `0fd04f9`.

### Gate 6 blocker G6-3, the `NameError`: FIX CONFIRMED SOUND

The whole of this fix turns on one question the plan does not state outright, which is whether the old
site and the new site are in the same function. They are, and so are all five cited lines:

| Line | What is actually there | Enclosing function |
| --- | --- | --- |
| `main.py:1850` | `batch_writer = None`, first of three `= None` names (`capture_recorder`, `coverage_tracker`) | `async def main()` at `:1692` |
| `main.py:1894` | `event_bus = EventBus()` | same |
| `main.py:1900` | `order_book = OrderBook()` | same |
| `main.py:5695` | `def log_background_task_exception(task_name: str):`, nested | same |
| `main.py:5783-5785` | `batch_writer_task = (asyncio.create_task(batch_writer.run()) if batch_writer is not None else None)` | same |
| `main.py:5786-5789` | `if batch_writer_task: batch_writer_task.add_done_callback(log_background_task_exception("batch_writer"))` | same |

So all three of the plan's stated grounds hold: `order_book` (`:1900`) and `event_bus` (`:1894`) are
both bound well before `:5783`; `:5783-5789` is literally the writer's own task-creation block, which
makes it the site where the sibling background task is started; and the done-callback helper at
`:5695` is in scope. **Rev 8's claim that `sampler_task = None` joins "the other three names" at
`:1850` is exact**: there are exactly three.

### Gate 6 blocker G6-2, the retired `6206-6220` anchor: SWEEP CONFIRMED COMPLETE

Ten occurrences survive. **All ten are historical**, and I read each in context rather than counting
them: `:20`, `:312`, `:317`, `:429`, `:522` are past-tense narrative in the rev 8 header, the STATUS
block and the GATE block; `:108` and `:3390` are parenthesised ⚠️ corrections that say rev 6 was
wrong; `:3342` and `:3385` are the old text **quoted inside** the annotation that replaces it; `:2581`
is the A-D32 cell quoting its own superseded wording. The live claims beside them all read
`main.py:6196-6220`. The claim was edited, not merely annotated.

### The convention argument A-D32 rests on: CONFIRMED, to the exact count

`main.py:6196-6220` holds **nineteen unconditional `.cancel()` calls** (`:6196` to `:6214`) plus
**three conditional ones** behind `if recorder_task:`, `if manual_brief_task:` and
`if options_stream_task:` (`:6215-6220`). Twenty-two, exactly as the plan says, and the plan's own
`:109` phrasing "nineteen unconditional plus three conditional" is right to the number. `:6221` is
`await ws_server.stop()` and `:6223` is the conditional `await capture_recorder.disconnect()`, which
is precisely the "two awaits happen to sit in between, the second of them conditional" that A-D32
gives as its reason for awaiting rather than firing and forgetting. `:6226-6234` is the writer stop
block. `main.py` has **31 `create_task` against 2 `add_done_callback`**, exactly as G6-4 stated.

### Gate 6 blocker G6-1, the forward reference: SWEEP CONFIRMED COMPLETE

Eleven live instances of `the releasing gate (A-D33)`: seven in the schedule table (rows 7, 7w, 7h, 9,
10, 11, 12) and four in narrative. **The other five contested rows correctly inherit through a parent
rather than naming anything**: 7m to step 7h, 7g to step 7m, 9a to step 5 (C2) then step 9, 9b to step
9a, 9w to step 9b. Twelve contested rows, twelve accounted for. A filtered grep for a gate number
sitting near release language returns only past-tense narrative recording the defect itself, plus the
one permitted log field and two finding attributions (`gate 4 B1`, `gate 2 M3`). **No gate number
survives in a pending release position.**

### Open question 1, the `Assert-001x` comments: CONFIRMED EXACT

`scripts/test_migrations_timescale.ps1:351-356` holds exactly six `Assert-001x` calls and every one
carries the comment `survives a 0022-only rollback`. The line range, the count and the quoted string
are all right. The plan's supporting claim that the region is unexercised is also right:
`Assert-0022Applied` throws at `:219` on `if ($revision[0] -ne '0022')`, and head is `0034`.

### Open question 3, the migration count: CONFIRMED, AND THE DATING IS THE RIGHT FIX

`alembic/versions/` holds exactly thirteen revisions from `0022_runtime_persistence_schema` to
`0034_svi_composition_buy_pct`. Head is `0034`. So `downgrade 0021` executes thirteen `downgrade()`
bodies today, and rev 8 is right that A3 step 9, which runs after A3 step 8 has added `0035`, executes
**fourteen**. Dating the number rather than restating it is the correct fix, since this count moves on
every merge.

### One candidate finding I RAISED AND THEN REFUTED against the plan itself

A-D32 speaks of "the `if writer:` block at `:6226`", and `src/booksmart/main.py:6226` reads
`if batch_writer:`; `rg "if writer"` in `main.py` returns one unrelated hit. That looks like exactly
the class of stale literal this plan keeps producing. **It is not one.** A-D28 renames the object:
"the outer guard `if batch_writer:` becomes `if writer:` and the inner `if batch_writer_task:` becomes
`if writer_task:`". A-D32 is describing the post-change source, correctly. Recording the refutation
rather than dropping it silently, because the near-miss is the point: a literal can disagree with the
source and still be right when a sibling decision renames it, and checking the plan's own decisions is
part of checking the plan.

Similarly **not** a defect: A-D28 anchors the shutdown at `:6226-6232` while A-D32 anchors it at
`:6226-6234`. Both are correct for their own subject. The renamed lines span `:6226` to `:6232`;
`:6233-6234` are `except asyncio.CancelledError: pass` and reference neither name. The whole block an
implementer stops and awaits does run to `:6234`.

### What I could NOT check

The tests. A4's B6 fixture, A3's red tests and the `Assert-0035Applied` addition do not exist yet;
they are the plan's deliverables. Nothing here runs `pytest`, so no claim below rests on a suite
result. The live Timescale volume was not touched.


---

## 6. The independent leg, and what it did to the verification pass above

The Fable leg is preserved unedited at `docs/book-persistence-plan-gate-7-fable-leg.md`, committed
at `a215a8c` **before any finding in it was acted on**. It is not summarised in place of being kept:
the summary is below, the artifact is the file, and the file is the thing a later reader should open.

It returned **FIX-FIRST** on 1 blocker and 6 minors, from a cull of 15 raw to 8 verified, with 6
refuted and 1 folded. It reports itself as a single leg rather than a council, which is correct.

**It attacked the verification pass above, which is what it was asked to do, and it landed two hits.**

1. **"G6-1: SWEEP CONFIRMED COMPLETE" was wrong.** I verified that rev 8's *replacement* pattern was
   present at eleven sites. I did not re-run the sweep for the *retired* pattern across the whole
   document, which is the only check that can find a survivor. One did survive. **This is the exact
   error the plan itself names in A-D32: a correction is not applied until the annotated sentence is
   edited, and the grep for the retired string is the proof.** I checked the insertions and called it
   a sweep.
2. **The OQ1 confirmation endorsed a conclusion its own evidence refutes.** I wrote that the plan's
   unexercised-region claim "is also right" because `Assert-0022Applied` throws at `:219` and head is
   `0034`. Both facts are true and I had run the commands. The conclusion does not follow: `:219` is
   inside the function *body* defined at `:217`, and its first *call* is `:345`, so reaching that
   throw proves everything from `:252` to `:344` ran and passed. **A definition site and a call site
   are different places.** Two true facts, correctly measured, assembled into a false claim.

Both hits share a shape worth naming: neither was a measurement error. Every command I ran returned
what I said it returned. The failure was in what the measurement was taken to prove. **A verification
pass by the author of the text is evidence about effort, not about correctness**, which is why gate 8
carries a fifth instruction telling the next leg to attack it rather than inherit it.

**What held.** The leg attacked the rest of the pass and broke none of it: both refutations (the
`if writer:` rename and the `:6226-6232` versus `:6226-6234` anchors), every `main.py` anchor, the
thirteen migration files, the six `Assert-001x` comments, and `tests/test_monitoring.py:1242`. It
also independently traced B6's determinism argument, which I had flagged as fragile and could not
credibly review, and found it **sound**: the rev 8 pin of the fake writer's `run()` to the parking
form is genuinely load-bearing.

## 7. Verification of each finding, run by this session before rev 9 applied it

Nothing below was taken on the leg's word. Every anchor was opened.

| # | Finding | Verified how | Outcome |
| --- | --- | --- | --- |
| 1 | **BLOCKER.** A3 release banner still reads *"It ships after gate 5 passes it"* | Read the banner; then ran my own `rg -U` for release verbs near gate numbers over the whole plan | **CONFIRMED.** Exactly one survivor. `:2586` is past-tense and exempt |
| 2 | G6-5/G6-6 given the wrong sites; "six minors" demotes G6-7 | Grepped the gate 6 report: G6-5 is `:2883`, G6-6 is `:895`, G6-7 is the collision set, all three majors | **CONFIRMED** |
| 3 | "48% survival rate" is the refuted share | 12/23 = 52.2%, 11/23 = 47.8% | **CONFIRMED, but the leg's anchor is WRONG**: the line is `:421`, not `:288-289` |
| 4 | A-D32 says "two sites" then enumerates three | Read the cell | **CONFIRMED.** G6-3 is what made them three, by splitting `:1850` from `:5783-5789` |
| 5 | `:3007`'s "nowhere else" contradicted by siblings | Grepped: `:230` and `:262` both carry the number | **CONFIRMED** |
| 6 | The `:220`-to-`:372` region claim is self-contradictory | `Assert-0022Applied` defined `:217`, first called `:345`; `Assert-0022Reverted` defined `:238`, called `:350` | **CONFIRMED exactly.** True never-run region is `:220-236`, `:238-250`, `:346-372`; the bullet's conclusion survives because `:351-356` sits in the third |
| 7 | B6's mutation set leaves the `timeout=5.0` bound and the sampler callback unpinned | Read the snippet and both existing red tests; read `main.py:5695-5708` | **CONFIRMED.** Also found `main.py:5697-5698` returns early on a cancelled task, so the callback is silent on the normal shutdown path and the new test must drive a raise |

**One correction against the leg**, recorded because a review that grades a document on anchor
accuracy has to be held to it: finding 3's anchor is off by 132 lines. The substance is right and the
line is `:421`. Every other anchor it gave resolved exactly, including both function boundaries in
the PowerShell harness and all five `main.py` sites.

## 8. Verdict

**FIX-FIRST. A3, A4, A5, A6 and A7 stay CONTESTED.** Not because the design is unsound; the axes that
govern implementation safety came back clean, and that is the finding the operator should weigh
hardest. Composition passed over all 21 rows, no released row depends on a contested one, the graph
is acyclic, the C3 mutex holds transitively, and B6's determinism argument was traced and stands.

They stay contested because **A-D33 releases a rejected phase on a gate that PASSES**, and this one
did not pass. That rule is not ceremony here: the blocker it caught is a sentence authorising work on
the phase that runs an irreversible migration against the live Timescale volume.

**The trend across four gates is the useful signal.** Gate 5: 2 blockers, 9 majors, 8 minors. Gate 6:
3 blockers, 4 majors, 5 minors. Gate 7: 1 blocker, **0 majors**, 6 minors. Majors have gone to zero
and what remains is the document's bookkeeping about itself, not its design. **And that residue has a
single generator**: every new gate mints a number that must be swept into the document, which creates
a fresh opportunity to leave a stale one behind. A-D33's pointer form removes the generator, and rev 9
is the first revision in which it is actually applied everywhere rather than claimed.

**The released half is untouched.** Part C and A0 to A2 stay RELEASED; gate 7 found nothing that
returns them to CONTESTED. **Schedule row 1 is blocked by nothing and implementation can start on it
today**, while gate 8 runs against rev 9.

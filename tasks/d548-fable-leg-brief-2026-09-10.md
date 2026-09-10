# D548 fable council leg: the brief as sent, and every delta sent under it

**Why this file exists.** The report at `docs/d548-council-fable-2026-09-10.md` records what the leg
found. Nothing recorded what it was ASKED, and that lived in one session's context only. A brief is
not recoverable from its report: from findings alone you cannot tell whether the leg skipped
something because it judged it unimportant or because nobody told it to look. It also cannot be
audited for its own errors, and this one had an error, recorded at the bottom.

⚠️ **The first draft of this file was NOT verbatim, and its heading said it was.** It was written
after a compaction, from memory, under "verbatim as sent", and a check against the transcript found
the wrong delta count and both deltas paraphrased. It was never committed; `5f8e8139` holds the
template with its fences still empty, and the splice filled them afterwards. Everything inside the
fenced blocks below is extracted by script from the parent session's transcript,
`~/.claude/projects/C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal/f0715996-a3bf-4424-aad9-a9ba7cb00fa5.jsonl`,
reading the `input` of the one `Agent` call with `subagent_type` `fable-code-reviewer` and of the
`SendMessage` calls addressed to the leg. So "verbatim" is a measured claim rather than an
intention. **Do not retype these blocks; re-extract them.**

**Dispatched** 2026-09-10 08:35:52 local, `06:35:52Z` on the tool call. Subagent id
`a758632778265c51d`, description `D548 blind council leg`.
**Returned** 2026-09-10 08:59:50 local, `06:59:50Z` on the task notification (line 10017 of the
same transcript), which carries `duration_ms` 1434113 (23 min 54 s), `tool_uses` 45 and
`subagent_tokens` 106944. Dispatch plus duration lands at `06:59:46Z`, so the two agree.
**Agent** `fable-code-reviewer`, `model: claude-fable-5-1`.
**Effort** the tracked definition said `effort: max` at dispatch, raised at `760ae132` to honour
the operator's *"run the review using fable at max effort"*, and returned to `xhigh` at `c323ea7d`
on their later ruling. ⚠️ **Which effort the harness actually launched it with was never
established.** This session's agent listing was captured before the raise and still described the
leg at xhigh, and the subagent transcript carries no `effort` field, so the two available
instruments disagree and neither is authoritative. Do not cite this leg as a max-effort run.
**Report** `docs/d548-council-fable-2026-09-10.md`, committed at `544bbefa`, 122 lines.

---

## The brief, verbatim as sent

````text
You are the SECOND and BLIND leg of a two-model code council on package D548 in `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal`. A different model already reviewed this same range independently. The caller adjudicates the disagreements, so do not aim for a middle position and do not calibrate against what you imagine the other leg said. State what you find.

## Blindness, and it has two doors

1. **Do not open `docs/d548-council-opus-2026-09-10.md`.** That is the other leg's report. Reading it destroys the property this dispatch exists to create.
2. **Do not read the current working copy of `tasks/d548-floor-rejection-2026-09-10.md` either.** Its findings table now carries the other leg's nine findings by number and substance. Read the plan **as it stood at package close** instead:

   `git show 046272ed:tasks/d548-floor-rejection-2026-09-10.md`

   That revision has the design, the `## Premises` table, DECIDED and the requirements, and none of the other leg's output. It is the plan you review the code against.

Commit messages in the range do reference finding numbers. That is unavoidable and fine; what matters is that the other leg's reasoning is not in front of you.

## What D548 is

The mechanical geometry builds a target ladder at fixed R multiples off the entry and stop. A product-level `min_t1_ticks` floor can bind and lift T1 well off the 1R its label implies. D548 rules that when that floor binds, the signal's geometry is REJECTED (option b), and that the multiple each rung actually achieves is recorded alongside the one the ladder asked for (option a). The plan at `046272ed` states the design, the alternatives that were rejected, and why.

## Scope: exactly these 14 commits, in order

```
4db1a4e6 refactor(emission): return the h4 reason instead of a bool
a7225054 refactor(emission): carry min_t1_ticks on the inputs
75633a46 test(d548): pin the floored-geometry rejection red
f0f24a5a fix(emission): reject a ladder the min-t1 floor lifted off 1r
c6b9eef3 test(d548): pin the short arm and the adapter wiring
046272ed tasks(d548): close the plan with re-runnable gates
94eec315 fix(d548): read the forward SQL off the gate's own predicate
85a4719f test(d548): pin achieved_r's abs with a SHORT arm
4863d763 test(d548): pin the re-tier's geometry to a decision
caf7cc52 test(d548): pin H4's floor to the ladder's own tick
ca2d043d fix(d548): decide the geometry the re-tier re-planned
4437fc3f test(d548): pin the rung multiple the trader reads
eccf763f feat(d548): put the rung multiple on the signal card
10e613a3 test(d548): make the untouched-rung arm discriminate
```

The first six are the original implementation. `046272ed` also adds `scripts/sql/d548_forward_gates.sql`, which is in scope. The last eight are fixes made after the first review leg returned, and they are in scope on the same terms as everything else: a fix is not exempt from review because a reviewer asked for it.

⛔ **Do NOT review by a commit RANGE.** `34411885..HEAD` is contaminated with three other sessions' unrelated work (contract calendar, market holidays, options feeds, heatmap tests, options tests, an expiration ledger, a migration). Review the 14 shas named above and nothing else. Use `git show <sha>` per commit.

⚠️ **Citations resolve against the revision, not the working copy**, which has moved past all of these. Use `git show <sha>:<path>` when you quote a line number.

## Where the review is likeliest to pay

Your own seven axes govern. Four places in this package are worth disproportionate attention, and they are named as places to look, not as conclusions to confirm:

- **The re-tier path in `orchestrator.py`.** A confidence re-tier can re-plan the stop, and the question is whether the emission decision that gets recorded is the one belonging to the plan that shipped. There is a guard on whether the re-tier moves the risk CAP rather than the tier LABEL. Ask what happens when it moves neither, when it moves both, and whether a gated row records the tier that actually produced the geometry it is rejecting.
- **`achieved_r`, the per-rung multiple.** Written in `_apply_mechanical_geometry`, then `_clamp_targets_to_blocks` runs afterwards and rewrites `target["price"]`. The last three commits make the clamp recompute the multiple and drop it where risk is unknown. Ask whether the invariant "the multiple matches the price beside it, or is absent" actually holds on every path into and out of that function, including SHORT, including a second call on an already-clamped signal, and including targets the clamp declines to move on its never-move-away rule.
- **`scripts/sql/d548_forward_gates.sql`.** Three gates meant to be re-runnable against production. Ask whether each query's predicate is the same predicate the code gates on, whether the population it counts is the one the sentence around it claims, and whether a healthy system and a broken one return distinguishable results. A gate whose zero is ambiguous is worth a finding.
- **`_format_targets` in `src/booksmart/telegram/formatters.py`.** This renders to a trader on a phone. `eccf763f` puts the multiple in the Level column. Ask what a malformed or hostile target dict renders as, and whether the tests assert through the seam a user observes or through the structure.

## Test strength is the highest-yield axis here

This package's own claim is that 20 mutants were applied against it with 19 killed. Do not take that on trust and do not re-derive it wholesale. Pick the guards whose death would matter most and ask your axis-2 question of each: what single edit to production code makes THIS test fail? Two specific things to check, because the package asserts them about itself:

- One arm was changed on the grounds that it stored a value a recompute would have reproduced, so no mutant could have killed it (`10e613a3`). Check whether the replacement actually discriminates.
- One mutant is claimed to have SURVIVED and to be equivalent rather than a hole, with a four-step derivation in the plan at `046272ed`. Attack that derivation. If any step fails, the survivor is a hole and that is a finding.

## If you apply a mutant, restore it before you do anything else

⛔ Measured on this tree today. `docker build` copies the **working tree**, not `HEAD`, and `.dockerignore` excludes `tests` but not `src`. Another session may deploy at any moment. A mutant sitting in `src/` for the length of a suite run can be shipped to production with the test that kills it excluded from the image. So: apply, run, restore, verify the restore with `git status --porcelain -- src` returning empty, and never leave one on disk while you go and read something. If you would rather not take that risk at all, reason about the mutant analytically and label the finding as analytic at the claim itself.

## Environment

- `PYTHONPATH=src` is **mandatory** for pytest. Without it the editable install resolves `booksmart` to a different repo on this machine and a red suite is not necessarily this tree's. PowerShell: `$env:PYTHONPATH="src"`.
- `python -m pytest tests -q` takes about 4.5 minutes. Prefer targeted files.
- `python -m ruff check --no-cache src scripts tests`. The `--no-cache` is load-bearing; without it the check reports clean on a tree that is not.
- Four sessions share this working tree. A failure in an area unrelated to D548 is probably someone else's in-progress work, not a finding. Report the count and the names, do not revert anything, and do not read another session's uncommitted edits as part of this package.
- Run your toolset probe first. `Bash` on this host intermittently accepts a command, runs nothing, and reports success, which makes every empty-output gate read as a pass. Probe with a **uniquely named** file whose content you mint this turn and read the content back, plus a command whose empty output is impossible such as `git rev-parse HEAD`. A `bashprobe.txt` left by an earlier leg has produced a false positive here. `PowerShell` is the fallback.

## Your report

Write to **`docs/d548-council-fable-2026-09-10.md`**. The path is already un-ignored in `.gitignore`, so it will show up in `git status`. Create it with your status block before you investigate anything and append as you go; a report that exists only in my context dies at the next compaction. That file is the ONLY file you may write. Do not edit source, tests, the plan, the SQL, or anything else.

Open with a one-line verdict in the same vocabulary the other leg will have used: `SOUND`, `SOUND-WITH-FIXES`, or `REJECT`, then the counts by severity. For each finding give the file and line against the revision it lives in, what is wrong, the concrete failure it produces, and whether you verified it by executing something or by reading. Mark the difference explicitly at each finding rather than in a footer.

A finding you are unsure of is still worth reporting with your uncertainty stated. A council's value is in the disagreements, and a leg that only reports what it is certain of hands the adjudicator nothing to weigh.
````

---

## Deltas sent under the running leg, verbatim

The ownership rule is that a running leg's files and inputs are off-limits, and that a correction
ships as a MESSAGE rather than as an edit underneath it. **Two** were sent to `a758632778265c51d`
and neither edited a file. The transcript holds 18 `SendMessage` calls from this session and
exactly these two name the leg.

### Delta 1, 08:46:50 local: a third blindness door, and the `label` measurement

Sent because D548's row in `docs/work-inventory.md` carries a false premise plus adjudication text,
and a leg working its first axis can reach that row by following AGENTS.md. Process note N2 in the
report confirms the leg never opened the row, and that it verified the `label` fact at its own
revision rather than taking this message's word for it.

````text
A third door for your blindness, and one measured fact to go with it. Nothing else about your brief changes.

The door: do not use the D548 row in `docs/work-inventory.md` as evidence. It is a decision register rather than a specification, its D548 row is stale on at least one mechanical point, and it carries adjudication text that would compromise the property this dispatch exists to create. The plan as it stood at `046272ed` remains the authority you review against, and the code at the fourteen shas is the evidence.

The fact, in case you have already read that row. It states that mechanical targets carry no `label`. That is FALSE, and here is the measurement rather than my assertion:

    git show c6b9eef3:src/booksmart/ai/orchestrator.py | Select-String -Pattern '"label"' -Context 2,2

returns the ladder being built as `{"label": f"T{idx}", "price": price, "hit": False, ...}`, one match, with `_clamp_targets_to_blocks` returning 2 on the same object as an impossible-empty control so the single hit is readable rather than a silent no-op. So a mechanical target does carry a label, and any arrange block in the new tests that sets one is realistic production shape, not fabricated convenience.

Verify it yourself at whichever revision you are citing; do not take this on my word. I am telling you because a false premise in the project's own register is exactly the thing that manufactures a wrong finding, and I would rather you spend the effort on the code.

I have not touched any file you might be reading, and will not while you are running.
````

### Delta 2, 08:57:16 local: flush your progress now

Sent after the report had sat at 599 bytes from 08:36:12 to 08:56:25 with the leg alive, which
`ListAgents` confirmed. **The report reached 21,178 bytes by 08:59:02, under two minutes after this
message**, so the flush is what put the work on disk ahead of the return.

⚠️ **Read that as a defect in the brief, not as a save.** The brief already said to "append as you
go", and the leg wrote a header stub and stopped. What worked was naming WHAT to append, in what
order, and WHEN. A future brief should carry this delta's wording in place of the brief's.

````text
Flush what you have to `docs/d548-council-fable-2026-09-10.md` now, before your next investigation step, and keep flushing after every finding rather than at the end.

Your report has been 599 bytes since 08:36 and it is now 08:56, so twenty minutes of your work exists only in your own context. That is exactly the state the incremental-write clause in your brief exists to prevent: an interruption right now leaves a status block and nothing else, and the operator has asked specifically that this run be resumable.

What to write, in this order, and none of it needs to be polished:

1. Update your status block. `STATUS`, `TOOLS` (say what your three-part probe actually returned, including whether Bash executed and whether you could read its stdout), `RANGE`, `DONE`, `NEXT`.
2. Every finding you are currently holding, even at one line each, with its file, its line against the revision you read it at, and whether you verified it by executing something or by reading. A rough finding on disk beats a polished one in context.
3. Anything you have refuted, with what you checked. Those are worth as much as the findings and they are the first thing lost in a crash.
4. In `NEXT`, the single next thing you were about to do, written so a cold reader could pick it up.

Then carry on as you were. Nothing about your scope, your blindness doors or your off-limits paths changes. If you are mid-way through applying a mutant, restore it first and confirm with `git status --porcelain -- src` before you write anything.

Reply with nothing; just write the file.
````

---

## Errors in this brief, found by the leg

**N1, and it is mine.** The brief told the leg that a four-step equivalence derivation for a
surviving mutant sat in the plan at `046272ed`, and told it to attack that derivation. It does not
resolve: `046272ed` says "Seven mutants applied, killed and reverted. No survivors.", and the
20-applied, 19-killed figure with M12's derivation landed in the nine later plan commits
(`4fbda348`..`9d567cf0`) that the brief itself had placed out of scope. So the leg was sent to
attack a passage that the revision it was pinned to does not contain. It correctly declined to
open the later commits rather than breaking its own scope to find it, and produced an independent
equivalent-survivor derivation instead, its R4.

🔑 **The general shape: a blindness pin and a citation have to be checked against each other.**
Pinning a leg to revision X and then citing content that only exists at X+9 is a contradiction
that neither half reveals on its own, and it is invisible exactly when the brief is written from
the working copy while the pin points at history. The check is one command per citation, run
before dispatch: `git show <pin>:<path> | Select-String <the thing being cited>`.

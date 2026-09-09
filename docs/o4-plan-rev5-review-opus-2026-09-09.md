# O4 re-emission split plan - review round 5 (DELTA)

**SINGLE LEG DELTA REVIEW at Opus 5 xhigh. Not a council. Not a whole-plan round.**
An ACCEPT here means the six rev-5 fixes hold and the named regression checks are clean. It does
**not** mean all 5,397 lines were re-read.

Subject: `tasks/o4-reemission-split-plan.md` at `c9f9395d`.
Brief: `tasks/o4-rev5-review-brief.md`.

```
STATUS: in progress
LAST UPDATED: AXIS 1 COMPLETE. Eight findings confirmed and written: one MAJOR (step 7a's
       "exactly one extend") and seven MINORs, one of which is outside the delta. Axis 3's
       five named checks are all run and their clean results are tabulated. Next: axis 2,
       the closure audit, for which round 4's report is opened for the first time.
TOOLS: Bash is DEAD on this host this session. `Edit` is also unavailable this session, so
       this report is rewritten whole with `Write` on every append (round 4's leg hit the
       same and used `Add-Content`; `Write` is used here because PS 5.1 `-Encoding utf8`
       emits a BOM that `check_encoding` refuses).
       D484 three-part preflight, 2026-09-09:
       (1) did it run - a UNIQUELY named side-effect file
       `scratchpad/bashprobe-rev5opus-9f3ac1.txt` written through Bash was ABSENT when
       PowerShell checked it (content check, not existence-of-a-shared-name check);
       (2) can I read what it said - `git rev-parse HEAD` and `wc -l AGENTS.md` through Bash
       returned EMPTY in the same call, and an empty answer from those two is impossible.
       Both halves failed, so Bash executed nothing and reported success.
       PowerShell 5.1 WORKS: same two probes returned `bae31a88331d316d351a707078b0991b34ecd0db`
       and `1047`. Every command in this review is run through PowerShell.
       Files read with `Read`, searched with `Grep`/`Select-String`, per AGENTS.md.
CHECKED: revision pinned and byte-verified; report path not ignored (exit 1); the whole rev 5
       diff; header and round table; "What changed in rev 5"; STATUS / REV 5 ITEMS / LAST
       UPDATED / NEXT / OPEN; O4-13's T table and 17-row mutant table; step 7a whole;
       step 5a's five written arms; §0.5's new bullet; the whole §0.8 per-block table plus a
       mechanical re-extraction of all 46 blocks; §2's row census; §3's preamble; the §5
       heading chain and the 5.5 boundary; step 11a whole, including its block run live.
       CLEAN: §0.5's `docker compose config` bullet and its agreement with step 11a and with
       AGENTS.md; §0.8's five re-sited rows; b30's count; RB5's corrected "where" cell;
       §2's counts; the §5 heading chain; the "eight ordinal rows" claim and its eleven-hit
       grep warning; the M9 and M9b cell rewrites; step 11a's four D340 clauses.
CONFIRMED: A1-M1 (MAJOR); A1-m1 to A1-m7 (MINOR). All eight below.
OUTSTANDING: axis 2 only - the closure audit against
       `docs/o4-plan-rev4-review-opus-2026-09-09.md`, still UNOPENED at this write.
```

## Revision pinning and tree state

| fact | command | result |
|---|---|---|
| subject pinned | `git log --oneline -4 -- tasks/o4-reemission-split-plan.md` | `c9f9395d` is the newest commit touching it |
| HEAD | `git rev-parse HEAD` | `bae31a88` (`tasks(o4): brief round 5 as a delta review`) - the brief plus `.gitignore`, not the plan |
| extraction byte-exact | `git hash-object <extracted>` vs `git rev-parse c9f9395d:tasks/...` | both `1f601186108c0a1fae3c716ed47ae6baeb0e733a` |
| line count | `(Get-Content <extracted>).Count` | **5,397**, as the brief states |
| report path un-ignored | `git check-ignore -q docs/o4-plan-rev5-review-opus-2026-09-09.md` | exit **1** (not ignored). Prints nothing; read the code, not the silence (RB1) |
| block count | mechanical re-extraction of every ` ```powershell ` fence | **46**, matching §0.8's claim |

⚠️ **The working copy is 5,427 lines and carries 52 insertions / 22 deletions that are NOT
committed** (`git diff --numstat c9f9395d -- tasks/o4-reemission-split-plan.md`). I read the diff: it
is exactly the dispatch record the brief predicted - `STATUS`, `NEXT` item 0b and the rounds-3-4-5
single-leg note - and it touches nothing substantive. **It is not a commit, though.** The brief said
"one commit after `c9f9395d` is expected"; what exists is an uncommitted edit. AGENTS.md's own
progress-log rule is that the block is "committed with the step it describes", because "a progress log
that is accurate only in the working tree dies with the same interruption it exists to survive". An
observation on the workflow, not a finding against the plan. No other session touched the file during
this review. All findings cite `c9f9395d` line numbers plus a section anchor.

## Cull

To be stated at close. Running tally: 8 confirmed.

## Axis 1 - blind cold read of the six changed sites

Round 4's report was **not open** while these were written.

---

### [MAJOR] A1-M1 - step 7a, `c9f9395d:3943-3945` and `:3960` (§4 step 7a): "There is exactly one extend cited in the mutant table and it is `T4`" is FALSE, and the false S5 STOP it was written to remove still fires on four of the seventeen mutants

**RAN.**

Step 7a tells the implementer, per mutant, to collect arms from "the file from the T table", and then:

> `:3939-3947` ⛔ **The count you compare against depends on whether the T table calls that file NEW
> or EXTEND, and getting this wrong fires a false STOP.** ... For a **new** file the printed count
> must equal the arm count O4-13's table gives for that `T` ... **There is exactly one extend cited in
> the mutant table and it is `T4`** ... ⛔ **Only if the count matches neither the table's number
> (new) nor that number plus the pre-existing tests (extend), STOP (S5).**

> `:3960` `T4` is the only extend cited in the table and both of its rows, `M9` and `M9b`, now carry
> a **test NAME** instead.

**Both sentences are wrong.** Cross-reading O4-13's T table (`:2191-2203`) against O4-13's mutant
table (`:2214-2232`):

| mutant | T cited | how the T table labels that file | file |
|---|---|---|---|
| `M1`, `M1b` | `T1` | **`(extend; the harness at P76 ...)`** `:2196` | `tests/ai/test_mech_candidate.py` |
| `M8` | `T1b` | **`(extend; _orchestrator(), and a private arrange ...)`** `:2197` | `tests/ai/test_mech_candidate.py` |
| `M8b` | `T9` | **`(extend; the AST idiom ...)`** `:2203` | `tests/test_specialist_live_runtime.py` |
| `M9`, `M9b` | `T4` | `(extend; all six existing tests untouched, P101)` `:2198` | `tests/test_broadcast_gates.py` |

**Four distinct extends are cited, not one.** I then ran step 7a's own block, verbatim, against all
three files:

```
=== tests/test_broadcast_gates.py : 6 arms ===
arm 1 = tests/test_broadcast_gates.py::test_low_reversal_signal_not_suppressed
...
arm 6 = tests/test_broadcast_gates.py::test_panel_block_with_age_appends_age_line
=== tests/ai/test_mech_candidate.py : 29 arms ===
=== tests/test_specialist_live_runtime.py : 36 arms ===
```

**What the implementer does wrong.** Step 7a is explicitly per-mutant (`:3925` "Do this per mutant").
At `M1` it reads T1's file off the table, runs the block, gets **29**, and has just been told `T4` is
the only extend - so it takes the NEW branch, where the printed count must equal T1's arm count
(T1 at `:2196` describes one scenario). 29 does not match, nothing licenses the extend branch, and
**S5 fires**, whose stated meaning is *this is not the right file* and is false. Identically at `M1b`
and `M8` (29 against one) and at `M8b` (**36** against one). **4 of 17 mutants blocked on a false
STOP**, in the implementer's own step.

🔑 **This is the same defect A1-3 was raised for, generalised one step too narrowly.** Rev 5 fixed the
`T4` instance by naming `T4` rather than by making the rule read the T table's own `(new)`/`(extend)`
label, so every other extend inherits the original bug.

**Second-order, and it means the generic extend branch would not save a careful implementer either.**
The extend arithmetic offered is "the table's number **for that T** plus the pre-existing tests". Two
files receive more than one T. Confirmed from the step sub-markers:

```
Select-String '^\*\*5[a-e]\.' :
3483: **5c. `tests/ai/test_mech_candidate.py` (extend, medium) adds T1 ...
3591: **5d. `tests/ai/test_mech_candidate.py` (extend, small) adds T1b ...
3634: **5e. `tests/test_specialist_live_runtime.py` (extend, small) adds T9 ...
```

plus T5 and T7, which step 2 appends to `tests/test_specialist_live_runtime.py` (§0.8 `b08`, `:1150`).
After the plan's own steps those two files hold 29+2 = **31** and 36+3 = **39**, not 29+1 and 36+1.
The arithmetic is exact only for `T4`, which happens to be the one file receiving exactly one T.

**The query that would refute this**: if the T table did not label those files `(extend)`, or if no
mutant cited T1/T1b/T9, the claim would stand. It labels all three at `:2196`, `:2197` and `:2203`,
and `M1`, `M1b`, `M8`, `M8b` cite them at `:2216`, `:2217`, `:2227`, `:2228`.

**Fix**: delete both "only extend" sentences. Replace with the label-driven rule the plan already has
the data for: *read the `(new)` / `(extend)` word out of O4-13's T table row for that `T`; for an
extend the pass is the file's pre-existing count plus **every** arm this plan adds to that file, which
may come from more than one T.* Then give the three numbers the way `T4`'s is given: 6 for
`tests/test_broadcast_gates.py` (+5 = 11), 29 for `tests/ai/test_mech_candidate.py` (+2 = 31), 36 for
`tests/test_specialist_live_runtime.py` (+3 = 39).

---

### [MINOR] A1-m2 - step 7a, `c9f9395d:3961`: "`M8b`'s `T9` and `M8`'s `T1b`" are said to carry a test NAME, and neither cell contains one

**READ**, against the mutant table rows.

`:3960-3962`: "`M9` and `M9b`, now carry a **test NAME** instead. So do `M11`, `M8b`'s `T9` and
`M8`'s `T1b`. **Where a row gives a name, use the name and ignore the numbering.**"

The cells, `:2227-2232`:

- `M8` -> "**T1b**. ⚠️ Rev 2 named T4 arm 1 ..." - a T identifier, **no test function name**.
- `M8b` -> "T9, `found 0`. Nothing else in the suite reaches that line" - a T identifier and an
  assertion description, **no test function name**.
- `M11` -> "T8's `test_both_full_paths_forward_every_reemission_value_verbatim`" - this one **is** a name.

Two of the four rows the sentence sweeps up carry no name. **An implementer told to "use the name" at
`M8b` has neither a name nor an ordinal**, and step 7a offers no third route. `M1` and `M1b` are in
the same position and are not mentioned at all. Rev 4's wording was narrower and did not have this
defect: "**Two rows already carry a test NAME rather than an arm** (`M9b` and `M11`, plus `M8b`'s `T9`
and `M8`'s `T1b`, both of which the table **names outright**)" claims only that T9 and T1b are named
as whole T entries. Rev 5 rewrote the clause and lost the distinction.

**Fix**: say that `M1`, `M1b`, `M8` and `M8b` cite a `T` entry alone, and point at the sub-step that
writes that T's function (5c, 5d, 5e) so the node id is resolvable.

---

### [MINOR] A1-m1 - header, `c9f9395d:50-51` (§"What changed in rev 5"): "Five consecutive rounds" contradicts the four places in the same file that say four

**RAN.**

```
Select-String 'consecutive round|in all f|Four rounds|four rounds' plan-c9f9395d.md
 51: consecutive rounds now, and reading this plan has been the weaker instrument in all five.**
 79: plan has been the weaker instrument in four consecutive rounds.
261: read either verdict later as council agreement. Four rounds, four rejections.
876: carried **no blocker**, and the severity trend across four rounds is monotone: 9 blockers and
878: been measured weakest in all four rounds. ⚠️ **What argues the other way ...
888: 🔑 **And one thing is NOT open, because four rounds have measured it ...
```

`:51` is rev 5's own new sentence and it makes the **same claim** as `:878` with a different
denominator: "reading this plan has been the weaker instrument in all five" against "a whole-plan
re-read is the instrument that has been measured weakest in all four rounds". Four rounds had returned
a verdict at `c9f9395d` (`:237` "Four rounds, four rejections"); round 5 had not been dispatched. Note
`:79` is rev 4's sentence saying "four", so rev 5 incremented a number that was already counting
something other than review rounds, without saying which.

**Fix**: `four` at `:50-51`, or define the denominator once ("four review rounds plus rev 4's own
block run") and use it in both places.

---

### [MINOR] A1-m3 - §5.5, `c9f9395d:5040-5041`: the Status bullet rev 5 re-stated gives round 3's verdict as "one blocker and eight majors", and it was two blockers and two majors

**RAN.**

`:5039-5044`:

> - **Status.** The rev 2 council's nine blockers and ten majors are answered in the fourteen ordered
>   items of ... **Round 3 rejected rev 3 on one blocker and eight majors**, which rev 4 closed.
>   Round 4 was a SINGLE LEG, Opus 5 at `max`, and it rejected rev 4 on one major and five minors with
>   **no blocker**; rev 5 closes all six.

Both numbers are wrong, and the file contradicts itself four ways over:

| source | round 3's verdict |
|---|---|
| `docs/o4-plan-rev3-review-opus-2026-09-09.md:18` (the report itself) | `VERDICT:   REJECT. 2 blockers, 2 majors. Single leg at Opus 5 max, NOT a council.` |
| the plan's round table, `c9f9395d:26` | **REJECT, 2 blockers, 2 majors, 6 minors** |
| the plan's STATUS block, `c9f9395d:251-252` | **2 blockers, 2 majors, 6 minors** |
| `REV 4 ITEMS`, `c9f9395d:308` | "Ten findings from leg A's report" (2+2+6 = 10) |
| §5.5's Status bullet, `c9f9395d:5040-5041` | "one blocker and eight majors" |

`(Select-String '^\|\s*F\d+' docs\o4-plan-rev3-review-opus-2026-09-09.md).Count` returns **10**, which
is 2+2+6, not 1+8.

**The query that would refute this**: if the rev 3 report's own verdict line said one blocker and
eight majors, the plan's other three copies would be the wrong ones. It says two and two, quoted above.

The rev 2 figures in the same bullet ("nine blockers and ten majors") are correct against `:25`, and
round 4's are correct against `:29`. Only round 3's is wrong, and it is a sentence rev 5 wrote: the
A1-4 box at `:296-298` says the Status bullet was "also re-stated for rounds 3 and 4". **A wrong count
introduced while closing a finding about that same bullet.**

**Fix**: "Round 3 rejected rev 3 on two blockers, two majors and six minors, all of which rev 4 closed."

---

### [MINOR] A1-m4 - §3 preamble, `c9f9395d:1579-1580`: "this section cites P104 twice, at O4-13 and at step 1a" - step 1a is in §4, not §3

**RAN.**

`Select-String 'P104'` over the whole file returns exactly two citations outside §2 and the progress
log: `:2162` and `:2363`. Section boundaries from `Select-String '^#{2}\s'`: `## 3. Decisions` at
`:1574`, `## 4. Steps` at `:2234`.

- `:2162` sits under `### O4-13. Test strategy` (`:2156`) - inside §3. ✓
- `:2363` is `**1a. Add this function at module level ...**` - **129 lines inside §4**. ✗

So §3 cites P104 **once**, not twice. The fix itself still stands on the single O4-13 citation; the
supporting sentence is what is wrong.

**The query that would refute this**: a third P104 citation inside 1574-2233 would make "twice"
correct. `Select-String 'P104'` returns only `:2162` in that range.

**Fix**: "at O4-13, and step 1a in §4 quotes it too".

---

### [MINOR] A1-m5 - STATUS block, `c9f9395d:238`: STATUS calls round 5's shape "the one open call" while `NEXT` and `OPEN`, written in the same commit, both call it DECIDED

**RAN.**

- STATUS `:236-238`: "Four rounds, four rejections ... **What reviews rev 5 is the one open call; see
  OPEN.**"
- NEXT item 0b `:701`: "🚀 **ROUND 5 IS DECIDED AND NOT YET DISPATCHED.**"
- OPEN `:873`: "✅ **NOTHING IS BLOCKING, and round 5's shape is DECIDED here rather than left open.**"

STATUS is the odd one out, and it is the field a cold reader opens first. The brief flags this class
("a `STATUS` block that overstates closure"); here it *under*states it, which costs a resume a
re-argument of a decision the file says twice elsewhere is already taken. Low harm, but it is two
copies disagreeing inside one commit, which is the plan's own named failure mode.

**Fix**: "What reviews rev 5 is decided, not open; see OPEN and NEXT 0b."

---

### [MINOR] A1-m6 - step 11a, `c9f9395d:4560-4563`: rev 5 flipped "the table saves you the derivation, not the measurement" to its opposite, and the new form contradicts the sentence one clause earlier

**READ.** This is the weakest finding in the set and the charitable reading is stated below.

`:4560-4563`:

> ⚠️ **Re-run the comparison at step 11 anyway rather than quoting this table.** Three sessions share
> this working tree and any of them can append another key between now and the deploy ... What the
> table saves you is the **measurement**; the derivation you write out yourself, because this plan
> does not paste it.

The comparison **is** the measurement. So the reader is told, in one sentence, not to quote the
table's measurement, and in the next, that the measurement is the half the table saves them. The net
truth is that the table saves them **neither**: the measurement is stale by construction (three
sessions share the tree) and the derivation is absent (the ⛔ paragraph below says so outright).

Rev 5's stated justification for the flip, at `:4580-4582`, is a non-sequitur: from
"`Select-String 'sha256|Get-FileHash|fingerprint'` over the whole plan returned zero" it follows that
the table does **not** save you the derivation, which is all it shows. It does not follow that the
table saves you the measurement, and the ⚠️ above says it does not.

**Charitable reading, stated because a refutation is what nobody re-checks**: "saves you" could be
read as "supplies you with", in which case the sentence merely records that a measurement exists. Even
under that reading it misstates the workload, because the reader must redo both halves.

**Bounded harm, and why this is MINOR rather than higher**: the ⛔ paragraph immediately below
(`:4565-4574`) gives the correct operational instruction without ambiguity - "This plan gives NO
command for that comparison ... Write it from AGENTS.md's D340 bullet before you run anything." Step
11 is also explicitly not the implementer's (`:4496`), so the weak-model risk does not apply here.

**Fix**: "The table saves you neither half. Re-run the measurement, and write the derivation from
AGENTS.md's D340 bullet, which this plan does not paste."

---

### [MINOR, OUTSIDE THE DELTA] A1-m7 - step 11a, `c9f9395d:4519-4521`: the block's stated expected output is `env_prod_is_older_than_container = True`, and running it prints `False` - which the same step says, 19 lines later

**RAN**, live, on this host today.

`:4519-4521`:

> Expected: four labelled timestamps, then `env_prod_is_older_than_container = True`, and the check is
> a comparison rather than a value, so read them in this order. **1.** `.env.prod`'s write time is
> **earlier** than the container's `Created`.

I ran the block verbatim (read-only: `Get-Item` metadata, `docker inspect`, `docker image inspect`;
no `.env.prod` value read or printed):

```
env_prod_written                 = 2026-09-08T20:02:37.3419004Z
container_created                = 2026-09-07T06:29:11.7738412Z
container_started                = 2026-09-09T15:55:29.274691251Z
image_created                    = 2026-09-07T06:28:59.158852348Z
env_prod_is_older_than_container = False
```

`False`, not `True`, and the plan's own ⛔ at `:4538-4541` already says so: "**AS OF 2026-09-09 THE
WRITE TIME IS LATER, SO THE CHEAP DISCRIMINATOR DOES NOT CLEAR THIS STACK**", with `.env.prod` at
`2026-09-08T20:02:37Z` against containers created `2026-09-07T06:29:10Z` to `:11Z` - exactly the
stamps I measured. So the step states a pass condition that the step itself refutes 19 lines later.

**Attribution, since this is outside the rev 5 delta.** `git show` on both revisions puts both lines
in **rev 4** (`72c95950:4359` and `:4378`) and neither in `08dd02c4`. Rev 5's diff hunk for step 11a
starts at `:4559`, so rev 5 did not touch either. Round 4 missed it; I report it because the brief says
a finding outside the delta is still a finding, and because step 11a is one of the two sites axis 3
names.

**Why MINOR and not higher**: the failure direction is conservative. The reader sees `False`, reads the
step's own rule at `:4534-4536` ("If the write time is LATER, stop and diff before deploying"), stops,
reads on 4 lines, and finds the diff already run with one benign staged key. Correct behaviour is
reached, through a contradiction, immediately before `.\scripts\deploy.ps1` at 11b.

**Fix**: at `:4519`, "Expected: four labelled timestamps, then `env_prod_is_older_than_container`.
**On this stack today it prints `False`; read the ⛔ below before treating that as a stop.**"

---

## Axis 2 - closure audit

Not started at this write. Round 4's report is still unopened.

## Axis 3 - regression checks

All five named checks are run. Results:

| check | verdict | evidence |
|---|---|---|
| step 7a's arm block on `tests/test_broadcast_gates.py` | **CLEAN** | 6 arms, `arm 1 = test_low_reversal_signal_not_suppressed`. Matches "six existing tests (P101)"; 6 + T4's five = 11 is right |
| step 5a really writes five new arms, and rev 5's two new names resolve | **CLEAN** | `def test_` between `:3228` and `:3274` returns exactly five: `:3239`, `:3246`, `:3253`, `:3260`, `:3267`. `M9`'s `test_a_withheld_signals_target_ping_is_withheld_too` is `:3239`, the FIRST new arm; `M9b`'s `test_the_low_broadcast_flag_does_not_release_a_withheld_signal` is `:3253`, the THIRD new arm, exactly as `M9b`'s cell says |
| the "eight ordinal rows" claim | **CLEAN** | M2, M4, M4b, M4c, M5, M6, M7, M10 give an ordinal; all name T0 or T3; the T table labels both `(new)` |
| the eleven-hit grep warning | **CLEAN** | `T<n> arm <n>` also matches the retraction prose in M8, M9, M9b -> 11 rows. The prescribed discriminator ("text before the first ⚠️") resolves all three cells correctly: `**T1b**.`, `**T4**, <name>`, `**T4**, <name>` |
| §0.8 re-extraction | **CLEAN** | 46 blocks, matching the plan's claim |
| b08, b09, b12, b13, b14 site labels | **CLEAN** | all correct against the extraction: b08 under `### Step 2`, b09/b12/b13 under `### Step 3`, b14 under `### Step 4` |
| b12's note "3a writes the first, 3b the second" | **CLEAN** | `3a` = `tests/signals/test_reemission.py` (`:2680`), `3b` = `tests/signals/test_reemission_repository.py` (`:2719`), which is command 1's file order at `:3008` |
| `b30`'s count | **CLEAN** | block run verbatim: exactly 3 hits, `:866`, `:867`, `:872` |
| `RB5`'s corrected "where" cell | **CLEAN** | the exit-4 blocks are exactly b12, b13 (step 3's two verify commands) and b21 (step 5 verify). b08 (step 2) returned `36 passed` at exit 0, so step 2 never exhibited RB5, which is what the correction claims |
| §2's counts | **CLEAN** | 104 P-rows, P1 to P104, contiguous, zero duplicates, 16 R-rows. Closing line `:1465` states the range explicitly, so §3's new pointer resolves |
| stale `P1 to P103` | **CLEAN** | no live claim survives; every remaining hit is a dated retraction or a quotation of the finding |
| §5 heading chain | **CLEAN** | 5.1 `:4724`, 5.2 `:4743`, 5.3 `:4754`, 5.4 `:4804`, `#### Route 1` `:4846` and `#### Route 2` `:4960` nested under 5.4, `### 5.5` `:5022`, `## Working notes` `:5046`. Route 2's "how long it takes" (`:5011-5014`) and its rev-2 retraction (`:5016-5020`) stayed behind; nothing of route 2 was swept into 5.5 |
| §0.5 vs step 11a vs AGENTS.md on `docker compose config` | **CLEAN** | all three agree. §0.5 `:983-987` and step 11a `:4576-4579` both give AGENTS.md's own test verbatim in substance - "does this command read it on my behalf and print what it found" - and both carry the 940-transcript sweep with two full renders |
| step 11a's four D340 clauses, each really necessary | **CLEAN** | all four are in AGENTS.md's D340 bullet and each is load-bearing there: the cheap mtime-vs-`Created` discriminator; filter to services that DECLARE `env_file` (re-measured 2026-08-27, `timescaledb` and `nats` are false positives by construction); collapse `$$` to `$` (the `WS_AUTH_PASSPHRASE_HASH` case); clear remaining hits against the service's own `environment:` block (six of seven on 2026-08-21). None is a fourth added for symmetry |

The bounded probe defect the brief warned about was real and avoided: the 2Z appendix heading is
`## Appendix \`2Z\`: ...` at `:1493`, so `^## 2Z` matches nothing. I bounded §2 on the two `^## `
headings from a full heading enumeration instead, and the census returned 104/16 rather than zero.

## Refuted

None yet.

## What I verified

- D484 toolset preflight, three parts, 2026-09-09. Bash dead in both halves, PowerShell alive.
- `git hash-object` byte-identity of the extracted `c9f9395d` plan against the commit's blob.
- Step 7a's arm-collection block run verbatim against all three cited extend files.
- `b30`'s `Select-String` block run verbatim against `scripts/reemission_split.py`.
- Step 11a's four-read pre-deploy block run verbatim, live, against the running stack.
- A mechanical re-extraction of all 46 ` ```powershell ` fences with their enclosing headings.
- A row census of §2 (P and R numbering, contiguity, duplicates).
- A mechanical enumeration of every `^#{2,4} ` heading from §5 to EOF.
- `def test_` enumeration of step 5a's written arms.
- The rev 3 report's own verdict line, as the primary source for A1-m3.

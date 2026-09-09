# O4 re-emission split plan, revision 3: single-leg review (Opus 5, max)

```
STATUS: complete
LAST UPDATED: EVERYTHING, plus the mid-review drift note ("Two more commits landed on the
              plan file before I finished"), which is the last thing written. Both axes
              complete, all ten findings written, both refutation ledgers written, cull
              stated, verdict given. Nothing is outstanding.
SUBJECT: tasks/o4-reemission-split-plan.md at 08dd02c4
LEG: opus (this file) - single leg at Opus 5 max. THIS IS NOT A COUNCIL.
TOOLS: Bash DEAD (D484 three-part preflight, all three parts run, see below; re-probed
       mid-review and still dead). PowerShell WORKS. Read/Grep work. No Edit tool in this
       toolset, so the report is rewritten whole on each append.
AXIS 1 (blind cold read): COMPLETE. 4 findings (1 major, 3 minor), 10 refutations.
AXIS 2 (closure audit vs rev 2 adjudication): COMPLETE. 27 CLOSED, 2 PARTIAL (A18, A21).
CONFIRMED: F8 (BLOCKER), F9 (BLOCKER), F3 (MAJOR), F7 (MAJOR), then F1 F2 F4 F5 F6 F10
           (MINOR). Ten verified of 26 raw; 16 refuted (R1-R10 axis 1, R11-R15+R17 axis 2).
VERDICT:   REJECT. 2 blockers, 2 majors. Single leg at Opus 5 max, NOT a council.
REFUTED:   axis 1 R1-R10; axis 2 R11 R12 R13 R14 R15 R17 (R16 not used)
OUTSTANDING: nothing.
SUBJECT FILE MOVED MID-REVIEW: see "The subject file gained a commit while I was reading it".
```

**This is a SINGLE-LEG review at Opus 5 max. It is not a council.** Revision 1 and revision 2 each
went to a two-model council and each was rejected. Do not read this document's verdict as a council
verdict.

## Toolset preflight (D484), run before anything else

The brief flags that `Bash` was dead in the dispatching session. It is dead here too. All three
parts of the D484 probe were run.

| part | probe | result |
|---|---|---|
| 1. Did it run | Bash wrote `bashprobe-o4rev3-opus-9f2e.txt` (unique name, content `probe-o4rev3-opus-9f2e-a71c` minted this turn) into the session scratchpad; PowerShell `Test-Path` + `Get-Content` read back | **ABSENT.** Nothing ran. The trailing `echo "written"` in the same call also returned empty. |
| 2. Can you read what it said | Bash `git rev-parse HEAD` | **EMPTY.** Impossible output for that command. Failed. |
| 3. Is it still true | Re-probed mid-review with `echo probe-o4rev3-recheck-4b81`, then a third time at the close of the review with the full two-part form: a fresh unique file `bashprobe-o4rev3-final-c3d7.txt` and `git rev-parse HEAD` in the same call | **EMPTY both times, and the third probe's file was ABSENT** (`Test-Path` False) while the PowerShell control answered `dcd20f7b...`. Still dead at every point. Bash is used nowhere in this review. |

Control, through PowerShell, same tree, same moment:

```
git rev-parse HEAD            -> deb804a4dd131e969c1893a1a96506f7b691ddcf
git log --oneline -1 08dd02c4 -> 08dd02c4 tasks(o4): finish revision 3 of the re-emission plan
git check-ignore -q docs/o4-plan-rev3-review-opus-2026-09-09.md -> exit 1 (NOT ignored)
```

**Every command in this report was run through `PowerShell`, and every file read through `Read` or
`Grep`.** No claim here rests on Bash output. This matters for the specific reason D484 names: a
dead Bash makes a gate report false-clean, because a passing `ruff check` and a no-op are the same
empty string.

### How I read the subject revision, drift-free

`08dd02c4:tasks/o4-reemission-split-plan.md` was extracted once, through PowerShell, to
`<scratchpad>/o4-plan-08dd02c4.md`, and every plan line number in this report is a line number in
that file. It is byte-identical to the blob:

```
git rev-parse 08dd02c4:tasks/o4-reemission-split-plan.md  -> f7ebc783...
Length 309331 bytes, 4385 LF, 0 CR      (Get-Content -Raw, byte census)
git hash-object <scratchpad copy>       -> f7ebc783...   (same object id)
```

So a citation of the form `plan:NNNN` below resolves exactly against
`git show 08dd02c4:tasks/o4-reemission-split-plan.md`.

## The subject file gained a commit while I was reading it

The brief says to report this and keep reviewing `08dd02c4`. It happened.

```
git log --oneline -3 -- tasks/o4-reemission-split-plan.md
21d84ff7 tasks(o4): log the rev 3 review dispatch      (Wed Sep 9 16:43:25 2026 +0200)
08dd02c4 tasks(o4): finish revision 3 of the re-emission plan
d11efcf1 ...
```

I diffed `08dd02c4..21d84ff7` on that path. **The change is confined to the STATUS block.** The
plan body - every section from §0 through the end, including all fourteen execution steps, the
premises table, the mutant table and the STOP conditions - is byte-identical. Specifically
`21d84ff7`:

- flips `rev 3 COMPLETE and UNREVIEWED` to `UNDER REVIEW`,
- rewrites `NEXT` / `DONE` / `OPEN` to log this running review leg,
- corrects rev 2's recovery address from `08dd02c4^` to `532d8516`.

**Nothing in this report is affected**, and I continued against `08dd02c4` as instructed. Recorded
here because a later reader comparing my line numbers against the working copy would otherwise be
comparing against a file that moved.

---

# Axis 1: blind cold read of revision 3

Written **before** any earlier adjudication was opened. Nothing below was checked against a list
somebody else wrote.

The read was a full pass over all 4,385 lines of `08dd02c4`, in token-bounded `Read` chunks, in the
order the implementer is told to read them (§0 whole, then §4 step 0 onward). The attack axis is the
brief's: not "is this correct" but "can `muse-spark-1.3` read this and do something else while
believing it complied".

### Two more commits landed on the plan file before I finished

Re-checked at the close, per the brief's instruction to say so and keep reviewing `08dd02c4`:

```
git log --oneline 08dd02c4..HEAD -- tasks/o4-reemission-split-plan.md
  466f9366 tasks(o4): record leg B's death on the fable limit
  1a06e788 tasks(o4): log the second council leg
  21d84ff7 tasks(o4): log the rev 3 review dispatch
  d11efcf1 tasks(o4): record revision 3's sha in status
```

WARNING: **Every citation in this report still resolves, and that is measured rather than assumed.**
The four commits together are `105 +, 21 -`, and `git diff 08dd02c4 HEAD` puts all four hunks at old
lines `164-178`, `327-333`, `350-368` and `387-394`. **Nothing at or after old line 395 changed**, and
every plan citation in this report is either at `plan:83-95` (below the first hunk) or at `plan:404`
or later. So the drift touches the STATUS block and the dispatch log and no reviewed text.

STOP: **I did not read the content of those commits, and I opened neither off-limits path.** The
commit subjects name another leg, which arrived through `git log --oneline` while running the drift
check the brief requires. I stopped at the subject line: no `git show`, no diff body, no
`docs/o4-plan-rev3-review-fable-2026-09-09.md`, no `docs/o4-plan-rev3-review-codex-2026-09-09.md`. No
grep in this review returned a line from either path. This review's findings are mine and were
written to this file before any of it appeared.

## Findings

### F3 - MAJOR - `plan:3204-3221`, §4 step 7: the mutation pass is the only test-running step in the plan with no pasteable command, no `PYTHONPATH`, and a gate that a missing `PYTHONPATH` satisfies spuriously

This is the one I would fix before handing the plan to a weak model.

**What step 7 says, in full.** It is 18 lines. The instruction is:

> Apply each mutant from O4-13's table to the **shipped code**, run only the test named as its
> killer, confirm it fails, then revert with `git checkout -- <file>`.

Its only command block is:

```powershell
git log --oneline -1
git status --porcelain
```

**There is no pytest command anywhere in step 7.** Measured: `Grep "PYTHONPATH"` over the plan
returns 12 hits, at `plan:411, 604, 1640, 1824, 1981, 2334, 2362, 2509, 2985, 3184, 3511, 3986`.
Every other step that runs a test carries `$env:PYTHONPATH="src";` **inline on the command**. Step 7
is the only gap, and it is the step whose whole product is the seventeen-row mutation record that
`plan:3618` says the hand-back report must carry.

**Three things compound, and the third is what makes this MAJOR rather than MINOR.**

1. **It breaks the plan's own rule.** §0.4 rule 6 (`plan:468`) is *"Every verify is one pasteable
   command with its expected output."* §0.4's preamble (`plan:460-461`) says *"If a step breaks one
   of them, that is a defect in the plan and it goes to §0.6 STOP, not to your judgement."* So an
   implementer that actually follows §0.4 must STOP at the plan's central sufficiency gate.

2. **The killer identifiers are not runnable.** The mutant table names killers as `T0 arm 3`,
   `T3 arm 1`, `T4 arm 1`, `T0 arms 1 and 5, and T0 arm 7`. Only two of the seventeen rows name a
   test function (`M9b` -> `test_the_low_broadcast_flag_does_not_release_a_withheld_signal`, `M11`
   -> `test_both_full_paths_forward_every_reemission_value_verbatim`). The arms are **not numbered
   in the steps that write them**: `Grep -i "arm \d"` over the plan returns 24 hits and none of them
   is an inline `# arm 3` marker in a test body. Two more arms are named only in passing prose at
   `plan:1180-1181`. So for the other thirteen mutants the implementer must count `def test_`
   functions in a file it wrote itself and hope its ordinal matches the plan author's. That is a
   decision inside a step, which §0.4 rule 7 (`plan:470-471`) forbids by name.

3. ⛔ **The gate is satisfied by the failure mode the missing `PYTHONPATH` produces.** Step 7's pass
   criterion is *"confirm it fails"*, with no expected output given. Without `$env:PYTHONPATH="src"`
   the editable install resolves `booksmart` to a **different repository** - the plan says so itself
   at `plan:411-413`, and `AGENTS.md` says so - so the mutant applied to this worktree's
   `src/booksmart/...` is never imported and has **no effect on the code under test**. What the
   implementer gets instead is a collection error on the new modules, which is a non-zero exit and
   reads exactly like "the test fails". **Every one of the seventeen mutants then reports as killed
   while nothing was measured.** A surviving mutant is STOP S5; this failure path skips S5 for all
   seventeen at once, and it produces a mutation record that looks complete.

   That direction is the specific one the plan is otherwise careful about: it is the same shape as a
   ruff run without `--no-cache` (`plan:414-416`) and a dead shell (`plan:417-421`), both of which
   the plan calls out and defends against. Step 7 is where the defence is missing.

**Why the environment note does not save it.** `$env:PYTHONPATH` is process-scoped. The plan itself
demonstrates that it knows this, by repeating the assignment inline on all 12 commands rather than
setting it once in §0. An implementer whose shell tool starts a fresh `powershell.exe` per call - the
normal shape - carries nothing from step 6 into step 7.

- **Command that establishes it:** `Grep "PYTHONPATH" <plan>` -> 12 hits, none between `plan:3184`
  (step 6's verify) and `plan:3511` (step 9's). `Read plan:3204-3221` -> the whole of step 7, with
  no pytest invocation.
- **Query that would refute it:** a `PYTHONPATH` line inside step 7, or a step-7 expected-output
  block that distinguishes an assertion failure from a collection error, or a killer column carrying
  pytest node ids. Checked all three, case-insensitively and by reading the step whole: none present.
  I also checked whether the implementer could inherit the variable from a `.pth`, `pyproject`
  `pythonpath` ini option or `tox`-style config - `Grep "pythonpath"` in `pyproject.toml` returns
  nothing, so pytest adds no `src` root of its own.
- **Fix, and it is small:** give step 7 the command shape once, with the env assignment and an
  explicit expected output that separates the two failure kinds, for example
  `$env:PYTHONPATH="src"; python -m pytest <file>::<test> -q` then
  `Write-Output ("pytest_exit = " + $LASTEXITCODE)`, with *"exit 1 and a `1 failed` line. Exit 2 or
  the word `error` means the module did not import and the mutant was never executed - that is not a
  kill"*. Then put a pytest node id in the mutant table's `killed by` column, or number the arms in
  the steps that write them so `T0 arm 3` resolves mechanically.

### F1 - MINOR - `plan:1713`, §4 step 1a: "with nothing added" is false of the text it introduces

**The claim.** Plan line 1713, in step 1a, introduces the function to paste:

> It is the block that exists today, moved, with nothing added

**What is actually there.** `src/booksmart/main.py:5799-5827` (read verbatim, 29 lines; the tail is
what matters):

```python
5819                 if _low_tier_broadcast_suppressed(
5820                     signal, ai_config.broadcast_low_signals
5821                 ):
5822                     logger.info(
5823                         "LOW-tier signal id=%s not broadcast (AI_BROADCAST_LOW_SIGNALS off)",
5824                         signal.get("id"),
5825                     )
5826                 else:
5827                     await bot.broadcast_signal(signal)
```

Step 1a's function (`plan:1715-1759`) rewrites that as a guard clause and adds a return contract:
the `else:` is deleted, `return "withheld_low"` and `return "delivered"` are added, and the
signature gains `-> str` with a `Returns:` docstring section. The original block returns nothing at
all. So the extraction adds **two return statements, a return annotation and two docstring lines**,
and deletes an `else`.

**The harm, stated honestly, because my first reading of it over-claimed and I refuted myself.**
I initially wrote this up as breaking step 6c's comparison instruction. It does not. §0.4 rule 3
(`plan:465`) has new code written out in full, step 1a does write it out in full, and step 6c
(`plan:3106-3110`) compares its own block against *what step 1a left in the file*, not against
`main.py`'s original. That chain is sound and I withdraw it. What survives is narrower and still
real:

- **The prefactor's resilience argument rests on the false sentence.** O4-13 at `plan:1541` says
  *"Same statements, same order, same log lines, so it is behaviour-preserving by construction."*
  The statements are not the same. The transformation **is** behaviour-preserving - I traced both
  shapes and the call site at `plan:1769-1775` discards the return value, which `plan:3176` confirms
  - but "by construction" is not what establishes it, and the plan's own `pin-the-defect` doctrine
  (`plan:1547-1549`) is explicit that a prefactor must be **shown** behaviour-preserving before any
  test edit can be read as evidence. A weak implementer told the move is trivially safe has no
  reason to check the one thing that makes it safe.
- **STOP S7 (`plan:517`) fires on "an anchor resolves to code that does not look like what the step
  quotes".** An implementer that greps `main.py` for the block, compares it to step 1a's text and
  takes `1713` at its word has a discrepancy that S7 tells it to stop on. The correct answer is "the
  plan reshaped it deliberately", and the plan does not say so anywhere.
- The commit message at `plan:1876-1877` repeats it: *"Same statements, same order, same log text."*
  `plan:1808-1811` already defends that sentence against one objection (the 1c import deletion) and
  does not mention this larger one.

- **Command that establishes it:** `Read src/booksmart/main.py` offset 5795 limit 40, against
  `plan:1712-1759`.
- **Query that would refute it:** if step 1a's body kept the `if/else` intact, the sentence would be
  exact. It does not - `plan:1756` is `return "withheld_low"` and `plan:1758` is `return
  "delivered"`, and there is no `else:` in the block.
- **Fix:** one clause. *"It is the block that exists today, moved, with the `if/else` rewritten as a
  guard clause and a return value added; nothing else changes, and the call site discards the return."*
  Then say the same in O4-13 in place of "by construction".

### F2 - MINOR - `plan:3021-3025` and `plan:3035-3036`, §4 step 5: the expected-pass enumeration reverts to "five", 490 lines after §5a says "Six, not five"

**What §5a gets right, and it is worth stating first because it refutes the obvious version of this
finding.** `plan:2530-2535` is exact and careful:

> ⚠️ **Do not modify ANY of the six existing tests.** ... ⚠️ **Six, not five** (P101): five are gate
> arms and the sixth is `test_panel_block_with_age_appends_age_line` at `:37`, which tests
> `_panel_block_with_age` and has nothing to do with this plan. It is named here because rev 2 wrote
> "the five existing tests", which leaves the sixth outside the instruction.

Verified against the file: `tests/test_broadcast_gates.py` holds exactly six tests at `:11`, `:17`,
`:22`, `:27`, `:32`, `:37`, and the one at `:37` is `test_panel_block_with_age_appends_age_line`,
which calls `_panel_block_with_age` and touches neither gate. P101 and §5a are **correct**, and so is
the vocabulary they establish: in that file there are six tests and five *gate arms*.

**What is wrong.** Step 5's expected-output paragraph, 490 lines later, states what `<n>` covers:

> `<n>` covers the five existing `test_broadcast_gates.py` arms, the step-2 tripwires, and everything
> else in `tests/ai/test_mech_candidate.py` and `tests/test_specialist_live_runtime.py`, all of which
> stay green.

`<n>` is the **passed** count of the step-5 command (`plan:2985`), which runs four files. That
enumeration omits two tests that pass and are therefore inside `<n>`:

1. `test_panel_block_with_age_appends_age_line`. Six tests in that file pass at step 5, not five.
   The sentence says "`test_broadcast_gates.py` arms" rather than "gate arms", so it reads as a count
   of the file and is one short.
2. **The sixth `tests/test_live_delivery.py` arm**, which `plan:3022` itself calls "the control" and
   which passes. `tests/test_live_delivery.py` appears nowhere in the `<n>` enumeration at all.

The step-5 commit message at `plan:3035-3036` repeats the phrasing: *"The five existing
broadcast-gate arms are untouched."* That one is **defensible** under §5a's vocabulary and I do not
count it as an error; I list it only because it is where a reader meets the number a second time.

**Why it is MINOR and not more.** `<n>` is a placeholder the implementer does not have to match, and
the actionable instruction ("do not modify any of the six") is in §5a and is right. The realistic
failure is a weak model at step 5 counting six green tests in that file against a plan that says
five, and spending time deciding whether it broke something. But this is the plan's own named
recurring defect - `plan:2534` calls out rev 2's *"the five existing tests"* by name - reappearing in
the same revision that fixed it.

- **Command that establishes it:** `Read tests/test_broadcast_gates.py` (whole file, 46 lines, six
  `def test_`), against `plan:3021-3025` and `plan:2530-2535`.
- **Query that would refute it:** if `test_panel_block_with_age_appends_age_line` did not exist, or
  if the sixth delivery arm failed at step 5 rather than passing. Checked both: the test is at
  `tests/test_broadcast_gates.py:37`, and `plan:3022` states in as many words that the sixth delivery
  arm is the control, so it is green.
- **Fix:** make the enumeration complete - *"`<n>` covers all six existing `test_broadcast_gates.py`
  tests, the sixth `test_live_delivery.py` arm, the step-2 tripwires, and everything else in
  `tests/ai/test_mech_candidate.py` and `tests/test_specialist_live_runtime.py`."*

### F4 - MINOR - `plan:2384` says "four files", `plan:2392` says "three files, as rev 2 wrote it", about the same command

Step 3's retraction of rev 2's single-command expectation is otherwise the strongest passage in the
plan. It carries one internal count conflict:

- `plan:2324`: *"Step 3's four files fail in two structurally different ways."* Four is right: two in
  command 1 (`plan:2330`), two in command 2 (`plan:2359`).
- `plan:2384`: *"Rev 2 ran all four files in ONE command."* Four again.
- `plan:2392`, first row of the measurement table: **"all three files, as rev 2 wrote it"**.

The three comes from the **reproduction**, which `plan:2387-2388` describes as *"two files whose
import fails, and one file carrying two failing and six passing tests"* - three files standing in
for four. So the table's row label mixes the reproduction's file count with rev 2's command, and the
implementer reading straight through meets "four" and "three" for the same thing eight lines apart.

Nothing the implementer *does* changes either way: the table is a retraction narrative, not an
instruction, and both commands in step 3 are written out correctly. But this is the brief's
"a number or a count in the plan that is wrong" shape, and it sits in the one passage whose entire
purpose is that a count in rev 2 was wrong.

- **Command that establishes it:** `Read plan:2320-2400`.
- **Query that would refute it:** if rev 2's command had named three files. It named four - the plan
  says so itself at `plan:2384` and lists all four at `plan:2334` and `plan:2362`.
- **Fix:** label the row *"the reproduction, in the shape rev 2 wrote it"*, or say "all four" and note
  that the reproduction folded command 2's two files into one.

## Refuted in axis 1

Ten cold-read candidates that looked like defects and are **not**. Recorded because the cull is part
of the deliverable, and because a refutation is the verdict nobody re-checks.

| id | the candidate | what refutes it |
|---|---|---|
| R1 | The tests use `row["payload"]` where the repository might return a model attribute, so the assertions would `TypeError`. | `src/booksmart/signals/repository.py:367-376`, `_row_to_dict`, returns `"payload": row.payload if row.payload is not None else {}`. The plan's idiom is exactly right. |
| R2 | The plan writes through one session and reads through another, so an unflushed insert would be invisible. | `src/booksmart/core/booksmart_data.py:139-154`, `get_bd_session()`, **commits on success**; and the SQLite branch at `:97` uses `poolclass=StaticPool`, so all sessions share one connection. Both halves independently kill the candidate. |
| R3 | `bd_ready()` would be False under the `bd_session` fixture, so `save_signal` would no-op and every assertion would read an empty table. | `tests/conftest.py:78-98` calls `await bd.init_booksmart_data("sqlite+aiosqlite://")` before yielding; `booksmart_data.py:157-159` `bd_ready()` reads the engine that call sets. It is True. |
| R4 | `scripts/reemission_split.py` step edits cite `csv` usage and line spans that may not exist. | `import csv` is at `:14`; `FIRST_LOOP_MINUTES = 10.0` at `:462` consumed at `:479`; `main()` at `:854`; the cited `866..872` span is exactly 7 lines and each anchor line matches the plan's quoted text (`lag: dict[int, float] = {}` at `:866`, `if args.lag_path:` at `:867`, `print(report(pool, ...))` at `:872`). Every anchor exact. |
| R5 | M4b's killer list is incomplete, so the mutation pass would report an unexpected extra failure and read as a harness defect. | Traced: M4b kills T0 arms 1, 5 and 7, which are the three that return through the FINAL return; arms 2, 3 and 4 return from inside the loop and are untouched. The plan's list is correct. A **non-exhaustive** killer list is not a defect - the implementer's gate is "the named test fails", not "only the named test fails". |
| R6 | Step 4d's insertion point in `tests/fixtures/golden_config_gc.json` ("in the `ai` block, between `specialist_timeout_seconds` and `value_reject_enabled`") is arbitrary and could be wrong. | `tests/test_config_golden_snapshot.py:183-184` serialises with `json.dumps(snapshot, sort_keys=True, ...)`, so the fixture is alphabetically ordered, and `spe` < `sup` < `val`. Confirmed the two keys are physically adjacent: `golden_config_gc.json:52` `"specialist_timeout_seconds"`, `:53` `"value_reject_enabled"`. The insertion point is not only right, it is the only right one. |
| R7 | Step 3 command 2's expected `2 failed, 6 passed` is a made-up arithmetic. | It decomposes exactly: 3 websocket tests (1 new failing + 2 controls) + 5 config tests (1 new failing + 4 pre-existing). And the sub-claim it rests on - `tests/test_config_golden_snapshot.py` collects exactly four tests - is true; I read the file whole, 279 lines, four `def test_`. |
| R8 | Step 4c's `AI_SUPPRESS_FIRST_LOOP_DELIVERY` binding assumes an env prefix `AIConfig` may not have, and step 3c's scrubbed-env test may not scrub it. | `src/booksmart/config.py:133` `class AIConfig`, `:333` `model_config = {"env_prefix": "AI_"}`, so the name binds. `tests/test_config_golden_snapshot.py:29-34` `_SCRUB_PREFIXES` includes `"AI_"` and `_scrub_env` at `:58-61` applies it. Both halves hold. The anchor for 4c is unambiguous too: `broadcast_low_signals` appears exactly once in `config.py`, at `:221`. |
| R9 | Step 4f adds three keys to `_PASSTHROUGH_KEYS` and claims the summary path is deliberately excluded, which would be wrong if the summary path shared the tuple. | `src/booksmart/websocket/serializers.py:386` defines `_PASSTHROUGH_KEYS`; it is consumed at `:429` inside `serialize_signal_generated` (`:400`) and at `:555` inside `normalize_signal_full` (`:537`), and **not** inside `normalize_signal_summary` (`:561`). The R6 control test (`test_the_summary_path_carries_no_reemission_key_by_design`) is testing a real structural property, not a wish. |
| R10 | The `--directive-lag` CSV is produced by a PowerShell `>` redirect and read by Python as `utf-8-sig`; on Windows PowerShell 5.1 `>` writes **UTF-16LE**, so the script would die on `UnicodeDecodeError`. | Two independent refutations. (a) **The plan never feeds a redirected CSV to Python.** `Grep` over the plan shows `lag-before.csv` and `lag-after.csv` are consumed only by `Import-Csv`, at `plan:1655`, `plan:1667`, `plan:3435-3436`; the `--directive-lag` invocation is step 13, which `plan:3585-3587` and `plan:3623-3626` put outside the implementer's scope entirely. (b) **`encoding="utf-8-sig"` is pre-existing and unchanged**: `scripts/reemission_split.py:868` already reads it that way and the plan's replacement at `plan:3411` preserves it byte for byte. The encoding question is real - measured here, `powershell.exe -NoProfile -Command "git --version > f"` writes `ff fe ...` (UTF-16LE) while this harness's session writes `ef bb bf ...` because it sets `$PSDefaultParameterValues['Out-File:Encoding']='utf8'`, and `$PROFILE` does not exist on this host - but it is out of the plan's blast radius and not something rev 3 introduces. Recorded rather than dropped because the measurement is the only thing that settles it. |

## Counts and gates I re-ran rather than read

The brief flags "a number, a count or a line reference in the plan that is wrong" as its own class,
and "a gate whose PASS is empty output presented as evidence" as another. So I re-derived every
count rev 3 asserts, and ran the plan's own gate.

**The plan's §0.7 message-subject gate, run for real.** I transcribed its script (`plan:541-562`),
pointed it at the plan text at `08dd02c4`, and ran it in PowerShell:

```
messages checked: 8   failed: 0
```

Independently confirmed with a second instrument: a `Grep` for the subject pattern over the same
revision returns exactly 8 lines, at plan lines 1872, 1991, 2420, 2519, 3032, 3193, 3497 and 3574.
Those map one-to-one onto steps 1, 2, 3, 4, 5, 6, 8 and 10, which is exactly the list `plan:3606`
gives for the eight commits and exactly the list `plan:534-537` gives for the eight messages. **The
two lists agree**, which is the brief's "two lists that should be identical" trap checked and clear.
The gate's PASS is a **count**, not empty output, which is the right shape.

⚠️ One environment note, and it is **not** a plan defect. On its first run the script died on
`Get-ChildItem $out -Filter *.txt | Remove-Item -Force` with "Remove-Item on system path '\' is
blocked". That is this sandbox's path-protection guard reacting to an **empty** pipeline; in a real
PowerShell 5.1 an empty pipeline to `Remove-Item` is a silent no-op. I removed that one line and
used a fresh output directory. The implementer will not hit it.

**The STOP lists.** `plan:498-529` is a single fifteen-row table, and `plan:3790-3791` records §5.2
being reduced to a pointer. `Grep` for `S\d+` finds no second table anywhere in the file. Rev 2's
defect here (a seven-item prose list in §0.6 against an eleven-row table in §5.2, with five stops
unreachable) is gone. S1-S11 keep their rev 2 numbers, which is the right call for citation
stability.

**Step 1's pre-state counts, re-measured against `main.py`:**

| plan claim | measured | verdict |
|---|---|---|
| `specialist_live = True` appears once | 1 | exact |
| no delivery function exists yet | 0 | exact |
| `save_signal` imported once inside the loop | 1, at `main.py:5670` | exact (P90 is exact) |
| `save_signal` mentioned twice in the file | 2 | exact |
| the block to extract is 29 lines | `:5799`-`:5827` inclusive = 29 | exact |

**Every count the plan asserts about itself, re-counted:**

| plan claim | measured | verdict |
|---|---|---|
| "seventeen mutants" | 17 rows in the mutant table (`plan:1589-1605`) | exact |
| "eleven tests" | T0-T9 plus T1b = 11 (`plan:1566-1576`) | exact |
| 16 new premise rows | P88-P103 = 16 | exact |
| "fifteen decisions" (`plan:3558`) | O4-1..O4-13 plus O4-6b and O4-8b = 15 | exact |
| step 5's `13 failed` | 5 + 5 + 1 + 1 + 1 = 13 | exact |
| step 3 command 2's `2 failed, 6 passed` | decomposes exactly (see R7) | exact |
| step 10b's "eight commit lines" | 8, and they are steps 1,2,3,4,5,6,8,10 | exact, and agrees with §0.7 |
| step 3's "four files" | 4 | exact at `plan:2324` and `plan:2384`; **contradicted at `plan:2392`, see F4** |

**Mutant/killer pairs traced, all three held:** M4b (see R5); M9b is killed **only** by T4 arm 3,
exactly as the plan argues, because arm 3 is the only one passing `broadcast_low=True`; M8b is
killed by T9 with a message ending `found 0`.

**Axis 1 cull: 14 raw candidates, 4 verified, 10 refuted.**

---

## Axis 2: closure audit against the rev 2 council adjudication

Source list: `docs/o4-plan-rev2-council-adjudication-2026-09-09.md`, section **"Rev 3 scope, in
order"** at `:287`. It carries 9 blockers (A1-A9, A10 having been folded into A6), 10 majors
(A11-A20) and 10 minors (A21-A30). Every plan citation below is a line number in
`08dd02c4:tasks/o4-reemission-split-plan.md` as extracted above, and each verdict names the text
that establishes it rather than the STATUS tick that claims it.

Axis 1 was finished and written to this file before the adjudication was opened. Nothing above this
heading was edited afterwards.

### F5 (MINOR): rev 3's own "What changed in rev 3" mis-labels four of the `Annn` items

`plan:83-95` is the changelog paragraph covering the minors. The brief says its first draft had the
middle items mapped wrongly and was rewritten, and to verify rather than trust it. Verified: **four
of the ten minor labels are still wrong**, in two different ways.

| adjudication item (what it asks) | rev 3's changelog label | correct label |
|---|---|---|
| A22: §4's header vs `git diff --stat` naming one file | split across rev 3's **A22** *and* **A23** | A22 alone |
| A23: T1's size marker written out | labelled **A24** | A23 |
| A24: step 5c's "copy the current call shape" decision | **described nowhere in the changelog** | A24 |
| A26: W2.2's pre-commit line numbers | labelled **A30** | A26 |
| A30: step 8b's "four-line loader" anchor | labelled **A26** | A30 |

A21, A25, A27, A28 and A29 map correctly.

**Why this is a MINOR and not a MAJOR.** The substance behind every one of the four mislabels is
present in the plan and correct - I checked each rather than inferring closure from the label
(A22 at `plan:1613-1619` and `plan:1831-1835`, A23 at `plan:2798-2807`, A24 at step 5c, A30 at
`plan:3399-3403`). So the implementer, who reads §0 and then §4 and never reads this changelog
against the adjudication at all, does nothing wrong because of it. The cost falls on the **next
reviewer**, which is exactly the failure mode the brief was written to catch: a closure audit that
enumerates from this paragraph rather than from the adjudication would score A24 as unaddressed
and would check A26 and A30 against each other's evidence.

**The refuting query, and its result.** If the mapping were right, the changelog's A26 clause would
be about pre-commit and its A30 clause about the step 8 loader. `plan:90-95` reads
"step 8's loader anchor corrected from 'the four-line loader' to seven lines located by
`Select-String` (A26)" and "W2.2's pre-commit row corrected to the four real gate lines (A30)".
The adjudication at its own A26 and A30 entries says the opposite pairing. They are swapped.

### Per-item verdicts

Every verdict below names the text that establishes it. The two `PARTIAL` rows are written out as
findings F6 and F7 underneath.

#### Blockers

| # | what it asked | verdict | what establishes it |
|---|---|---|---|
| A1 | `directive_run_start` returns `None` on a single scanned row; arms 1/5/7 contradict; docstring sides with the arms | **CLOSED** | O4-4's body rewritten at `plan:1105-1189`: the loop falls through to `return _as_utc(run_start)`, `None` is returned only on an empty result or on `len(rows) == _DIRECTIVE_RUN_SCAN_LIMIT`, and the `Returns:` contract now matches the body. Every edge case traced by hand |
| A2 | criterion 5 required `reemission_class` on the live `SIGNAL_CREATED` frame O4-6 says cannot carry it | **CLOSED** | criterion 5 rewritten onto the persisted payload plus dashboard presence, with the live-frame exclusion stated and rev 2's version retracted in place |
| A3 | §0.7 claims every §4 commit message "already passes" `commit-msg`; five of eight are refused | **CLOSED, and mechanically verified** | I ran §0.7's own gate over the eight messages through `scripts/hooks/commit_msg_check.py`: `messages checked: 8   failed: 0`. Cross-checked with a `Grep` returning exactly 8 subject lines at plan `1872, 1991, 2420, 2519, 3032, 3193, 3497, 3574`, mapping one-to-one onto steps 1, 2, 3, 4, 5, 6, 8, 10 and agreeing with both `plan:534-537` and `plan:3606` |
| A4 | T3 arm 6 can never go green: `_signal()` has no `confidence_explicit` | **CLOSED** | `_signal()` gains the keyword with a `False` default (`plan:2622-2639`); arm 6 passes `confidence_explicit=True` (`plan:2739-2745`). Both new premises verified exact against the tree: P88's `main.py:816-819` is the conjunction, P89's `orchestrator.py:3582-3584` is `signal_type`, `confidence`, `confidence_explicit = True` on three consecutive unconditional lines |
| A5 | M8 unkillable and nothing pins step 6d | **CLOSED** | T1b at step 5d (`plan:2893`) executes `get_tracked_signal` for real and is M8's killer; T9 at step 5e (`plan:2936`) is the only thing that fails when 6d is skipped, and M8b is written for it with the message ending `found 0`. `plan:2974-2977` states why neither does the other's job |
| A6 | step 1b orphans `main.py:5670`; ruff `F401`; step 1's verify runs no ruff | **CLOSED** | step 1's verify now runs `python -m ruff check --no-cache src` (`plan:1823`), and `plan:1802-1806` gives the F401 mechanism and the double refusal. A10's folded half is answered at `plan:1808-1811` |
| A7 | step 3's expected red `2 failed, <n> passed, 2 errors` cannot occur; pytest aborts on a collection error | **CLOSED** | rewritten to the abort, `Interrupted: <k> errors during collection`, with `--continue-on-collection-errors` refused and the reason given. P94 and P95 |
| A8 | §5.4 route 2 wrong twice over | **CLOSED** | comparison table at `plan:3851-3860`, and `plan:4016-4020` retracts "route 2 keeps the cohort accumulating" as exactly backwards, citing O4-9's own sentence. Route 2 now reverts **two** commits, newest first, with the red-suite reason spelled out (`plan:3969-3973`) |
| A9 | four `(...).Count` gates print an empty line when the answer is 1, two of them STOPs | **CLOSED** | every count in steps 0b, 0c and 8 is `@( ).Count` behind a `Write-Output` label (`plan:1655`, `:1673`, `:1818-1821`, `:3441-3453`), and `plan:1681-1693` writes out the type-dependence **and** the naive re-check that refutes it. P93's host reading re-measured here: `$PSVersionTable.PSVersion` is `5.1.26100.9444`, exactly what the row claims |

#### Majors

| # | what it asked | verdict | what establishes it |
|---|---|---|---|
| A11 | step 5's expected-red table names assertions never reached; no control marked green at red; `KeyError` called an absent key | **CLOSED** | table at `plan:2991-3002` names the **first** failing statement and what it raises, per arm; `plan:3004-3007` marks `test_a_non_mech_signal_is_never_marked` green at red as the control; `plan:3015-3019` corrects the `KeyError`-versus-`None` framing explicitly |
| A12 | P86's evidence cites `P30`/`P40`, which resolve to unrelated rows | **CLOSED** | P86 (`plan:830`) now carries a runnable one-liner over the step 0b CSV and its result, `71 of 176`, and states that rev 2's citations resolved to unrelated claims and that the real counts are rev 1's, which §2Z forbids citing |
| A13 | `rule_agreement` counts every fail-open `unknown` as a disagreement | **CLOSED** | the count is split three ways with the reason each is separate (`plan:3384-3390`), and step 13's "expected 0" is re-scoped to agreement rather than coverage |
| A14 | step 8's `run_start` diff counts every LEFT-join-added row as changed, guaranteeing a false STOP S6 | **CLOSED** | `$changed` is computed over `$shared` and not over `$after` (`plan:3438-3440`), `added_ids` is counted on its own line, and `plan:3464` says a non-zero `added_ids` is **the change working**. `plan:3469-3474` writes out the `$null -ne '...'` mechanism that caused it |
| A15 | R10's stated mechanism is false | **CLOSED** | R10 rewritten at `plan:850`: the ordering is pinned as a consequence of arm 3, which is the only arm passing `broadcast_low=True` alongside `reemission_suppressed=True`. Mutant M9b makes it explicit |
| A16 | two non-identical STOP lists; the one re-read before every step is the shorter | **CLOSED** | one list, §0.6, S1 to S15; §5.2 reduced to a pointer (`plan:3784`) |
| A17 | step 6c given as floating fragments; O4-5's `_mark_reemission` printed without 6b's imports | **CLOSED** | step 6 written whole; 6b is three ordered edits printing both functions with their function-local imports inline; 6c prints `_persist_and_deliver_live_signal`'s complete post-step text and says to **compare**, not retype |
| A18 | §5.4 has no rollback command, names no service, states latency in adjectives, no post-rollback verify, never says `restart` does not re-read `env_file`. **Leg C's `m-5`, step 11's flag verify passing on silence, was folded into this item** | **PARTIAL: the §5.4 half CLOSED, the folded `m-5` NOT CLOSED** | §5.4 now names all three services and containers (`plan:3848-3849`), gives two numbered sequences with per-part justification tables, a five-check post-rollback verify down to the persisted row, the `restart`-does-not-recreate rule with P98's two live timestamps, and a measured latency instead of an adjective. **But step 11b's flag verify still passes on silence** - see F7 |
| A19 | P70 labelled **measured** for a body it never ran against | **CLOSED** | split into P99 (`plan:803`, `measured (rev 1 leg 3, not re-run here)`, carrying "This is the measurement and it is the whole of it") and P70 (the inference). P71 (`plan:804`) records that the plan depends on neither being true |
| A20 | nothing says where the branch goes, who runs steps 11 to 13, or that step 13 is the weekly review | **CLOSED** | new step 10b "hand back" at `plan:3583`, the implementer stops there, steps 11 to 13 marked not the implementer's, with **eight** expected commit lines counted rather than remembered |

#### Minors

| # | what it asked | verdict | what establishes it |
|---|---|---|---|
| A21 | §5.3's "sub-second window" is unmeasured | **PARTIAL: §5.3 CLOSED, one occurrence survives** | §5.3 withdraws the figure outright (`plan:3807-3813`) and replaces it with P100's content census, whose five line citations I checked one by one and all five are exact. **But `plan:4148` still reads "one-directional, sub-second"** - see F6 |
| A22 | §4's header vs `git diff --stat` naming one file | **CLOSED** | `plan:1613-1619` fixes the order: make the change, run the verify, update STATUS, commit both together, and "every `git diff --stat` expectation below is written for the moment the verify runs". `plan:1831-1835` scopes "nothing else" to `src`, `tests` and `scripts` |
| A23 | T1 called medium but no size marker written | **CLOSED** | `@pytest.mark.medium` written out at `plan:2798-2807`, with `plan:2804` noting T1b is deliberately small |
| A24 | step 5c's "copy the current call shape from the neighbouring tests" is a decision without a command | **CLOSED** | step 5c now writes T1 out in full, with a `Select-String` locator and three explicit shape rules. ⚠️ **Rev 3's own changelog describes this nowhere** - see F5 |
| A25 | step 9's `vale_changed.py` and step 11's container inspection have no expected output | **CLOSED** | step 9 gives the exact `vale_changed:` line form, names the two other normal answers, and says which number must be 0 (`plan:3516-3530`); step 11a gives all three reads an expected comparison and adds "None of the three may come back empty" (`plan:3642-3651`) |
| A26 | W2.2 cites the pre-commit gates at `:46` and `:58`; P84 has `:54` and `:68` | **CLOSED** | `plan:4087` corrected to `scripts/hooks/pre-commit:54,68,78,83` with the reason `:46` and `:61` are guard clauses and `:58` a comment. Verified against the hook: `check_encoding.py` at `:54`, ruff at `:68`, `comment_budget.py` at `:78`, `test_hygiene.py` at `:83`. Exact |
| A27 | §2 defines four evidence labels and R15/R16 fit none | **CLOSED** | a fifth label `ruled` defined at `plan:675` and `:684-685`, applied to R15 (`plan:855`) and R16 (`plan:856`), each carrying its own correction note, and bounded with "a claim about code may never take it" |
| A28 | P75 carries three claims against one evidence cell | **CLOSED, and it is the best-evidenced item in the set** | split into P75, P101, P102, P103 (`plan:813-816`). All four verified against the file, all four exact: six tests at `:11,17,22,27,32,37`; dicts at `:12-14,18-19,23-24` and `SimpleNamespace` at `:28,33,39`; 1,665 bytes, 45 LF, 45 CR. **P103 pre-empts the reader's own instrument**: it says a `split("\n")` reading returns 46 and both `(Get-Content).Count` and the LF count return 45, which is exactly the discrepancy my own `Read` produced. §2Z's P50 carries its retraction in its own cell at `plan:947` |
| A29 | "No blockers are open" conflates a status with a coverage claim | **CLOSED** | split at `plan:4022-4032` into Coverage (a property of the table, checkable here) and Status (a property of the review, marked as expiring) |
| A30 | step 8b anchors an edit by line count ("the four-line loader"), which is not four lines | **CLOSED** | `plan:3395-3403` replaces the count with a `Select-String` locator and states the expected hits. Verified: `scripts/reemission_split.py` gives hits at `:866`, `:867`, `:872`; `866` through `872` inclusive is seven lines, and the `if args.lag_path:` block is `867-871`, five. Exact |

**Axis 2 tally: 27 CLOSED, 2 PARTIAL, 0 NOT CLOSED, 0 CLOSED WRONG.** The two partials are F6 and F7.

### F6 (MINOR): "sub-second" is withdrawn in §5.3 and survives verbatim in W2.5

`plan:3807-3808` is explicit: *"Rev 2 called it 'a sub-second window' and nothing measured that, so the
figure is withdrawn rather than softened."* `plan:4148`, in the W2.5 rejected-options table, still
reads:

> | closing the residual marking window | three closures were considered and all three rejected in R8 and R9. The window is one-directional, **sub-second**, and each closure costs more than the failure it prevents |

**The command that establishes it, and the query that would refute it.** Rev 2 carried two
occurrences and rev 3 fixed one:

```
Select-String -Path <rev2 extract> -Pattern 'sub-second' -SimpleMatch  ->  L2739, L2902
Select-String -Path <rev3 extract> -Pattern 'sub-second' -SimpleMatch  ->  L86, L306, L715, L3807, L4148
```

L86, L306, L715 and L3807 are all rev 3 *quoting the withdrawn phrase in order to retract it*. L4148
is not: it asserts it. Rev 2's L2902 and rev 3's L4148 are the same line, character for character, so
the sweep changed one of two sites. If the fix were complete, no line outside a retraction would
carry the phrase; one does. A `sub.?second` regex returns the same five lines, so this is not a
word-form or hyphenation miss.

**What it costs.** Not the implementer: §0 sends them to §4 and W2 is a research record at the end of
the file. It costs the next reader of the record, and it is the same shape the adjudication objected
to in the first place - an unmeasured number sitting in a table cell as though it were a fact.
**MINOR.**

### F7 (MAJOR): step 11b's flag verify passes on silence, and its expected output names three containers while its command inspects one

`plan:3673-3680`:

```powershell
docker inspect booksmart-booksmart-1 --format '{{.Created}}'
(docker inspect booksmart-booksmart-1 | ConvertFrom-Json).Config.Env | Where-Object { $_ -like 'AI_SUPPRESS_FIRST_LOOP*' }
```

> Expected: a fresh `Created` on all three product containers, and **no** `AI_SUPPRESS_FIRST_LOOP_*`
> line, which means the default `True` is in force. A line appearing here means something set it in
> `.env.prod` and the rule may be off.

Two defects in one block, and both are on the deploy path for a rule that changes what a trader
receives.

**1. The pass is empty output, and the step does not say so.** This breaks the plan's own §0.4 rule 6
verbatim: *"Every verify is one pasteable command with its expected output. Where a pass is empty
output the step says so explicitly."* And §0.4's preamble says *"If a step breaks one of them, that is
a defect in the plan and it goes to §0.6 STOP, not to your judgement."* So on the plan's own terms
this block is a STOP. The failure direction is the dangerous one: a dead shell, a container renamed,
`docker` not running, or a typo in the wildcard all print exactly nothing, which is read as *the
default `True` is in force* - meaning first-loop withholding is believed ON when the deploy may have
turned it OFF. **§0.1 item 3 warns about precisely this**, and the plan applies the fix everywhere
else: `plan:1837-1840` says the labelled `@( ).Count` form *"must stay that way"*, `plan:3532-3535`
leads step 9 with `git log --oneline -1` for the same reason, and `plan:3649-3651` puts an outright
⛔ on an empty answer from step 11a's three reads, **twenty-two lines above this block**. §5.4's own
route-1 check is the correct polarity - `plan:3939` treats "nothing at all" as the *failure* - so the
plan has the right shape three times and does not use it here.

**2. The expected output cannot be produced by the command.** `docker inspect booksmart-booksmart-1
--format '{{.Created}}'` returns **one** stamp. The expected reads "a fresh `Created` on all three
product containers". §5.4 route 1 check 4 has the correct idiom at `plan:3929-3931`, a `foreach` over
the three container names with a `Write-Output` label, 250 lines later in the same file. This is the
brief's "expected output described but not obtainable" shape.

**The query that would refute it.** If `m-5` had been closed anywhere, the plan would mention the
silence or carry a label on that line. It does not:

```
Select-String -Path <rev3 extract> -Pattern 'AI_SUPPRESS_FIRST_LOOP'  ->  L1453,1458,1478,1573,2205,2211,3196,3675,3678,3894,3900,3932,3939
Select-String -Path <rev3 extract> -Pattern 'm-5|passing on silence|passes on silence'  ->  no hits
```

Of the three runtime gates in that list, `:3900` and `:3932` have the safe polarity and `:3675` does
not.

**Suggested fix**, matching the plan's own idiom rather than inventing one:

```powershell
foreach ($c in @("booksmart-booksmart-1","booksmart-booksmart-es-1","booksmart-booksmart-nq-1")) {
  Write-Output ($c + " = " + (docker inspect $c --format '{{.Created}}|{{.State.Status}}'))
}
Write-Output ("suppress_env_lines = " + @((docker inspect booksmart-booksmart-1 | ConvertFrom-Json).Config.Env |
  Where-Object { $_ -like 'AI_SUPPRESS_FIRST_LOOP*' }).Count)
```

Expected `suppress_env_lines = 0`. A blank line there is then a dead shell, not a pass. **MAJOR.**

### F8 (BLOCKER): step 10's `Dnnn` allocation command returns the wrong number, and D454 is already taken

`plan:3551-3556`:

> Allocate the next `Dnnn` by grepping `docs/work-inventory.md` for the highest existing number,
> **immediately before the edit and nowhere else**:
>
> ```powershell
> Select-String -Path docs\work-inventory.md -Pattern '\*\*D\d+\*\*' | Select-Object -Last 5
> ```

`Select-Object -Last 5` takes the last five matches in **file order**, not the five highest numbers.
Run verbatim against the current tree, it returns:

```
L2477: **D453** ...
L2990: **D117** ...
L3001: **D119** ...
L3014: **D120** ...
L3025: **D126** ...
```

The highest number visible to the implementer is therefore **453**, and they allocate **D454**.

```
true maximum: Select-String ... -AllMatches | max  ->  548   (at L576)
does D454 exist:  docs/work-inventory.md:483  ->  | **D454** | the P7 escalation council split ...
```

**D454 is a shipped decision.** The allocation collides, and AGENTS.md is explicit that this is
unrecoverable: *"renumbering a shipped decision breaks every reference to it; they are a known defect
in the record, not a cleanup task."* The plan would manufacture, by instruction, exactly the defect
that file records as permanent.

**Why the command fails, so the fix is not guesswork.** `docs/work-inventory.md` is 3,435 lines. The
allocator table runs to about `:576`; everything after it is narrative that **cites** older decisions.
So the file's last five `**Dnnn**` occurrences sit roughly 2,450 lines past the last allocation and are
citations of D117 to D453. Position and magnitude are unrelated in this file, and the command reads
position.

**Suggested fix** - read the maximum rather than the tail:

```powershell
$n = Select-String -Path docs\work-inventory.md -Pattern '\*\*D(\d+)\*\*' -AllMatches |
     ForEach-Object { $_.Matches } | ForEach-Object { [int]$_.Groups[1].Value }
Write-Output ("highest_existing = " + ($n | Measure-Object -Maximum).Maximum)
```

**This is not an adjudication item and it is not on anyone's list.** The command is byte-identical in
rev 2 (`532d8516`, its L2564) and rev 3, so two councils and this leg's own axis 1 all passed over it.
Step 10 is the implementer's step - step 10b is where they hand back - so they will run it.
**BLOCKER.**

### F9 (BLOCKER): step 1's AST verify command does not run in PowerShell, and its error looks like the implementer broke `main.py`

`plan:1822`, inside a ` ```powershell ` fence at `plan:1815`:

```powershell
python -c 'import ast; t=ast.parse(open("src/booksmart/main.py",encoding="utf-8").read()); d=[...]; print("defs",len(d),"calls",len(c))'
```

Expected output per `plan:1829` is `defs 1 calls 1`. **Run verbatim on this host it produces no such
line.** Measured, exit code 1:

```
  File "<string>", line 1
    import ast; t=ast.parse(open(src/booksmart/main.py,encoding=utf-8).read()); ...
                                                                              ^
SyntaxError: unterminated string literal (detected at line 1)
```

Windows PowerShell 5.1 strips the embedded double quotes when it hands a single-quoted argument to a
native executable, so `python` receives the code with every `"` removed. This is the only `python -c`
in the plan, and it is in a PowerShell fence, so nothing else masks it.

**Why this is a blocker rather than a typo.** Step 1 is the first step that produces code, and this is
its verify. The error is a **Python** `SyntaxError` naming `src/booksmart/main.py` in the offending
text, which is the file the implementer has just edited. Nothing in the message mentions PowerShell or
quoting. A model weaker than the plan's author reads it as *my extraction broke the module* and starts
undoing a correct 29-line move - and `plan:1802-1811` has already primed them to expect trouble
around step 1's imports. That is the brief's exact test: doing something other than what was meant
while believing it complied.

It also breaks §0.4 rule 6 the same way F7 does, which per §0.4's preamble makes step 1 a STOP.

**The refuting query, and its result.** If PowerShell quoting were not the cause, the same code with
the quote classes swapped would fail too. It does not:

```powershell
python -c "import ast; t=ast.parse(open('src/booksmart/main.py',encoding='utf-8').read()); d=[n for n in t.body if isinstance(n,(ast.AsyncFunctionDef,ast.FunctionDef)) and n.name=='_persist_and_deliver_live_signal']; c=[n for n in ast.walk(t) if isinstance(n,ast.Call) and getattr(n.func,'id','')=='_persist_and_deliver_live_signal']; print('defs',len(d),'calls',len(c))"
```

returns `defs 0 calls 0`, exit 0, which is the correct pre-step-1 answer because
`_persist_and_deliver_live_signal` does not exist yet. `python --% -c "..."` also works. **The fix is
to swap the quote classes**: PowerShell double quotes outside, Python single quotes inside. There is
no `$` in the snippet, so nothing interpolates. **BLOCKER.**

### F10 (MINOR): §5.4 route 1 step 2 is a Bash pipeline inside a ` ```powershell ` fence, and neither tool resolves on this host

`plan:3899-3901`:

````
```powershell
grep -n "AI_SUPPRESS_FIRST_LOOP_DELIVERY" .env.prod | sed 's/=.*/=<redacted>/'
```
````

Measured on this host:

```
(Get-Command grep).Source -> NOT FOUND
(Get-Command sed).Source  -> NOT FOUND
(Get-Command docker).Source -> C:\Program Files\Docker\Docker\resources\bin\docker.exe
```

So the block cannot run as fenced. This is the only one of the plan's five `grep` commands that sits
in a PowerShell fence; the other four (`plan:978`, `:1210`, `:1347`, `:1464`) are honestly fenced
` ```bash ` and are §3 evidence pointers rather than steps. Fence census for the whole file: 43
`powershell`, 28 `python`, 11 unlabelled, 4 `bash`, 2 `sql`.

**Why it is not merely cosmetic, and why it is not a MAJOR either.** It fails loudly, with
`The term 'grep' is not recognized`, so unlike F7 and F9 nothing is read as a pass. It is also on the
rollback path, which the implementer never reaches (`plan:3632`, step 10b hands back first). The
reason it survives as a finding at all is the register it sits in: this command is the redaction
idiom from the repo secrets rule, it runs under incident pressure, and a reader improvising a
replacement for a broken redaction pipeline is one plausible step from putting `.env.prod` values
into a transcript. The plan does say "Names only, never values" at `plan:3658` and "by NAME only"
here, so the guardrail exists. **MINOR.**

The PowerShell-native equivalent needs no external tool:

```powershell
Select-String -Path .env.prod -Pattern 'AI_SUPPRESS_FIRST_LOOP_DELIVERY' |
  ForEach-Object { ($_.Line -replace '=.*', '=<redacted>') }
```

## Refuted in axis 2

Six candidates were raised against rev 3 during the closure audit and did not survive. Each is
recorded with what killed it, because a refutation is the verdict nobody re-checks.

| # | the candidate | why it is REFUTED |
|---|---|---|
| R11 | The changelog and `plan:873` both say P50 is "retracted in place, carrying its retraction in its own cell", and §2's P50 at `plan:767` carries no retraction | **I was reading the wrong P50.** The plan has two, by design: §2's P50 is the `get_latest_signal` read idiom, and the one carrying rev 2's false `SimpleNamespace` half is **rev 1's** P50, quarantined in §2Z at `plan:947`, which does carry a full retraction naming P102. Its citations are exact against the file: import at `:4-8`, calls at `:14`, `:19`, `:24`, `:29`, `:34` |
| R12 | The STATUS block claims "P1-P103 contiguous, no duplicates" and a regex over `^\| P\d+ \|` returns 163 rows for 103 distinct numbers, so 60 are duplicated | **The 60 are §2Z's quarantined rev 1 table**, which reuses P1 to P60 deliberately and says so. Scoped to §2 (lines before 878): 103 rows, 103 distinct, min 1, max 103, nothing missing from 1..103, and 16 `R` rows. The measurement in the STATUS block is correct as stated |
| R13 | `plan:1686` asserts "§0 has told you to read one as a dead shell" and a grep for `dead shell\|Bash\|D484` returns no hit anywhere in §0 (lines 404-583) | **The rule is there under different words.** §0.1 item 3, `plan:417-421`: "A clean ruff run prints NOTHING, and so does a shell that accepted your command and ran nothing... Before you believe any empty result, run a command whose empty output is impossible: `git log --oneline -1`." This is the case the brief warns about: a confident REFUTED resting on the wrong word form. My first grep would have produced a false finding |
| R14 | P103 says `tests/test_broadcast_gates.py` is 45 lines; `Read` renders it as 46 | **P103 is right and pre-empts the instrument.** `[System.IO.File]::ReadAllBytes` gives 1,665 bytes, 45 LF, 45 CR, last byte a newline; `(Get-Content).Count` is 45. The row itself explains that a `split("\n")` reading returns 46 and warns the implementer not to read the one-line disagreement as drift |
| R15 | `plan:2765` calls `main.py:816-819` "the two-line `return`", and that return is four lines | **Not a defect the implementer can act on wrongly.** `816-819` is the citation and it is exact; "two-line" describes the boolean expression at `:817-818`. The check performed is whether `confidence_explicit` appears in that `Select-String -Context 3,1` output, and there is exactly **one** `confidence_explicit` in the whole of `main.py`, at `:818`, so the output is unambiguous. Too weak to grade |
| R17 | Five stops (S2, S5, S7, S8, S9) are cited nowhere outside §0.6's own table, so A16 has left them unreachable in the same way rev 2's §5.2 was | **Reachable in prose at their steps, and the table carries the index.** Step 0a: "A test already failing before your work starts is a STOP condition" (`plan:1636`) is S2. Step 7: "⛔ **A surviving mutant is a STOP.** Do not weaken the mutant" (`plan:3220-3221`) is S5. And the §0.6 table's own "where it fires" column is the missing pointer rev 2 lacked. A full census of every `S<n>` token in the file returns S1 to S15 and **nothing outside 1..15** |

## Counts and gates I re-ran in axis 2 rather than read

| claim in rev 3 | how I checked it | result |
|---|---|---|
| P88: `_low_tier_broadcast_suppressed` is a two-key conjunction at `main.py:816-819` | `Read main.py:806-819` | **exact** |
| P89: a mech candidate sets `confidence_explicit = True` on the same three lines as `signal_type` and `confidence`, `orchestrator.py:3582-3584` | `Read orchestrator.py:3570-3593` | **exact**, and unconditional at that point |
| P90: `main.py` holds exactly one `import save_signal as _save_signal` and two `_save_signal` in total, at `:5670` and `:5805`, tree clean at `980d56f8` | ran both `@(Select-String ...).Count` lines plus `git status --porcelain` and `git log -1` | **exact on all four facts** |
| P93: this host is PowerShell 5.1.26100.9444 | `$PSVersionTable.PSVersion` | **exact** |
| P100: five line citations for what sits inside the marking window | read all five: `orchestrator.py:1790-1808`, `main.py:5775-5784`, `:5793-5797`, `:3589-3594`, `:5799-5803` | **all five exact**, including "five in-memory stamps" being exactly `5799-5803` |
| P101: six tests at `:11,17,22,27,32,37`, five gate arms plus a panel test | read the file whole | **exact** |
| P102: dict shape at `:12-14,18-19,23-24`, `SimpleNamespace` at `:28,33` and a third at `:39` | read the file whole | **exact** |
| P103: 1,665 bytes, 45 LF, 45 CR, ends in a newline | `ReadAllBytes` byte census | **exact** |
| A26: pre-commit gates at `:54,68,78,83` | `Grep` over `scripts/hooks/pre-commit` | **exact**: `check_encoding.py:54`, ruff `:68`, `comment_budget.py:78`, `test_hygiene.py:83` |
| A30: three `Select-String` hits at `:866,867,872`, seven lines to replace, a five-line `if` block | `Read scripts/reemission_split.py:860-877` | **exact** |
| O4-13's "seventeen mutants, eleven tests" | counted the `\| M\d+[a-z]? \|` rows and the T-rows | **exact**: M1, M1b, M2, M3, M3b, M4, M4b, M4c, M5, M6, M7, M8, M8b, M9, M9b, M10, M11 = 17; T0-T9 plus T1b = 11 |
| every `S<n>` STOP citation resolves inside S1-S15 | full-file regex census | **no citation outside 1..15** |
| step 1's AST verify runs | ran it verbatim | **FAILS**, exit 1, `SyntaxError` - F9 |
| step 10's `Dnnn` command returns the highest number | ran it verbatim against `docs/work-inventory.md` | **returns 453 as its largest; the true maximum is 548 and D454 is taken** - F8 |
| §5.4 route 1 step 2's `grep`/`sed` resolve in PowerShell | `Get-Command` | **NOT FOUND** for both - F10 |

## Cull, and the verdict

**Cull: 26 raw candidates, 10 verified, 16 refuted.** Axis 1 contributed 14 raw for 4 verified and
10 refuted; axis 2 contributed 12 raw for 6 verified and 6 refuted. Three of the axis-2 refutations
(R11, R12, R13) would each have been a confident false finding, and R13 in particular rested on a
grep whose word form was wrong, which is the failure the brief names by example.

| id | grade | one line | axis |
|---|---|---|---|
| F8 | **BLOCKER** | step 10's `Dnnn` command returns the last five matches by file position, not the highest number; the implementer allocates **D454**, which already exists | 2 |
| F9 | **BLOCKER** | step 1's `python -c '...'` verify does not run in PowerShell; the `SyntaxError` names `main.py` and reads as the implementer's own edit having broken the module | 2 |
| F3 | **MAJOR** | step 7's mutation pass is the only test-running step with no pasteable command and no `PYTHONPATH`, and a missing `PYTHONPATH` satisfies its gate spuriously | 1 |
| F7 | **MAJOR** | step 11b's flag verify passes on silence and its expected output names three containers while the command inspects one; breaks the plan's own §0.4 rule 6 | 2 |
| F1 | MINOR | step 1a's "with nothing added" is false of the text it introduces | 1 |
| F2 | MINOR | step 5's expected-pass enumeration reverts to "five" 490 lines after §5a establishes six | 1 |
| F4 | MINOR | `plan:2384` says "four files" and `plan:2392` says "three files" about the same command | 1 |
| F5 | MINOR | rev 3's own changelog mislabels four of the ten minors; A24 is described nowhere and A26/A30 are swapped | 2 |
| F6 | MINOR | "sub-second" is withdrawn in §5.3 and survives verbatim at `plan:4148` | 2 |
| F10 | MINOR | §5.4 route 1 step 2 is a Bash pipeline in a PowerShell fence; neither `grep` nor `sed` resolves here | 2 |

### Verdict: REJECT

**2 blockers, 2 majors, 6 minors.** The brief defines a pass as no blocker and no major, and rev 3
carries four of those.

⚠️ **This is a SINGLE-LEG review at Opus 5 max. It is NOT a council, and it must never be read as
one.** Revision 1 and revision 2 each went to a two-model council and each was rejected. This
document is one Opus leg with no second model behind it. Its refutation rate is high enough (16 of
26) that a second leg would probably move some of these, in both directions.

### What is worth saying beyond the verdict

**Rev 3 is a large and mostly successful revision, and the rejection turns on two commands rather
than on its argument.** 27 of the 29 adjudicated items are properly closed, several of them
exceptionally well: A28's four premise rows are exact to the byte and pre-empt the reader's own
measuring instrument; A30, A26, A14 and A9 all replace a wrong number with a located, runnable check;
A11's expected-red table now names the first failing statement per arm. The two partials are small.

**The two blockers share a shape, and it is the one this round was least likely to catch.** F8 and F9
are both commands that were **never executed by anybody**, in either revision. F8 is byte-identical
in rev 2 and rev 3, so two councils and my own axis 1 read past it; F9 is the file's only `python -c`
and it is in a PowerShell fence. Neither is a reasoning error and neither is visible by reading. Both
took one paste to settle. **The plan's own §0.4 rule 6 already demands what would have caught them**
- "every verify is one pasteable command with its expected output" - and what is missing is that
nobody pasted them.

🔑 **So the cheapest fix for rev 4 is not more prose: it is to run every command the plan tells the
implementer to run, before shipping it.** There are 43 PowerShell blocks. The three defects found by
running them (F8, F9, F10) are exactly the three that reading them missed, and they are three of my
four highest-severity findings.

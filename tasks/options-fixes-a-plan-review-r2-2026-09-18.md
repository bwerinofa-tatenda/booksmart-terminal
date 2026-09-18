# Package A plan re-review, round 2 (leg 5)

**STATUS:** complete
**LAST UPDATED:** verdict written. All six red steps, all three mutation tables, both whole suites
and every CONTRACT done-check measured against a fully applied end-state copy.
**VERDICT:** **FIX-FIRST.** 3 blockers, 3 majors, 4 minors. Cull: 21 candidates -> 10 verified,
11 refuted.
**SHAPE:** single leg, Opus 5 at max effort, D252 (no second model, no council). PASS = no blocker
and no major, so this does not pass.
**SUBJECT:** `tasks/options-fixes-a-2026-09-18.md` revision 2 (3,120 lines) at HEAD `bb8d412a`
**ROUND 1:** `tasks/options-fixes-a-plan-review-2026-09-18.md` (F1-F12, Q1-Q4, FIX-FIRST)
**TOOLS:** Bash alive (unique side-effect file `bashprobe-leg5-9b1f.txt`, CONTENT read back =
`probe-g5r2-leg5-9b1f`; `git rev-parse HEAD` returned `bb8d412a4b2b77f7fa4863bf84c0fefcf87b8483`,
so the impossible-empty check passed). PowerShell alive and agreeing on the same sha.
⚠️ **Partial Bash fault observed mid-run and worked around:** a `for` loop piping pytest through
`grep | sed` produced the shell's own `echo` headers and **lost every byte of the subprocess
output**, twice, while the identical single command run without a pipeline printed normally
(`8 passed ... in 0.19s`). Every measurement below was therefore re-taken with no shell pipeline,
driving every subprocess from Python with `capture_output=True` and reading results back from a
file. This is the D484 third mode: the command ran and its stdout was lost.
**CONFIRMED:** G1, G7, G8 (blocker); G2, G3, G9 (major); G4, G5, G6, G10 (minor).
**REFUTED:** R1-R11, including one of my own findings (R9).
**Nothing was written in the tree except this file.** No `git stash`, no `git checkout --`, no
commit. Every mutation ran against a copy under the scratchpad and was reverted in a `finally`;
restoration was verified by comparison, not assumed.

**Write rule for this file:** nothing under `## Findings` is ever deleted. A finding that later
turns out to be wrong moves to `## Refuted` with the command that refuted it. R9 is mine.

---

## What I ran (instruments, not reasoning)

All from the repo root at HEAD `bb8d412a`, `PYTHONPATH=src`.

| # | instrument | result |
|---|---|---|
| 1 | `<scratchpad>/rule_r2.py` - the plan's S2a body, verbatim, with mutation knobs, against the real `GCContractCalendar` | the plan's 14-row anchor table reproduces with **0 mismatches**; decided vs revision 1 differ on **2026-09-25 only**; futures-LTD-on-or-after additionally breaks 2026-07-29 and 2026-09-28 |
| 2 | `<scratchpad>/finds_r2.py` - the plan's own FIND-block instrument, copied verbatim, re-run at current HEAD | 31 rows, 30 count exactly 1 across 11 files, S11 counts 0 with exactly 1 earlier plan block containing it, `not_resolved=0`, exit 0 - byte-identical to the table the plan prints |
| 3 | `<scratchpad>/apply_s1.py` - applies S1a/S1b/S1c to a `git show HEAD:` copy of `tests/options/test_rithmic_feed.py` | all three FIND blocks matched exactly once; 1,170-line copy produced |
| 4 | that copy run against **unmodified HEAD source** | `4 failed, 5 passed, 75 deselected` - the plan's claimed S1 red, and each first-failing case matches the plan's table |
| 5 | `<scratchpad>/conftest.py` - monkeypatches S2a's `settlement_contract` and S2c's `_underlying_for_root`, verbatim, with `S2_MUTANT` knobs | S2 green simulated with no tree write |
| 6 | the S1 copy + the S2 green patch, **whole file** | `1 failed, 83 passed` - G1 |
| 7 | `<scratchpad>/mut_drive.py` - the five S2 mutation rows | R2: every row reproduces |
| 8 | business-day vs weekday gap between `calculate_option_expiry` and `calculate_expiry` over all 12 cycle months of 2026-2027, using the repo's own `_is_business_day` | G3 |
| 9 | every `file:line` citation in the A1 Premises table, printed from `git show HEAD:<path>` | all resolve except one - G5 |
| 10 | `<scratchpad>/seq_apply.py` - applies all 31 FIND/REPLACE **in plan order**, counting each FIND in the state the implementer actually meets rather than against pristine HEAD | `pairs_not_unique_at_apply=0`; 11 applied files written to `<scratchpad>/applied/` |
| 11 | `<scratchpad>/end` - a whole-repo end state (`git archive HEAD` plus the 11 applied files); the plan's **own** CONTRACT done-check (`:117`) run there | **`1 failed, 108 passed`**, `AssertionError: assert 'GCZ6' == 'GCQ6'` - G1 survives to the end state |
| 12 | whole Python suite at that end state | `60 failed, 8176 passed, 2 skipped, 26 deselected in 239.92s` |
| 13 | `<scratchpad>/headcopy.py` - the identical copy rebuilt at HEAD, same command, failure sets differenced | HEAD twin `58 failed, 8170 passed`; **end minus head = exactly two tests**, `test_subscribe_options_underlying_command_shape` and `test_gc_underlying_for_root_unchanged`; head minus end = **empty**. R8 |
| 14 | `<scratchpad>/g8_check.py` - `tests/options/test_uoa_tap_wiring.py` at HEAD (real tree, read-only) vs the end state | HEAD `20 passed`; end state `1 failed, 19 passed`, `assert 'GCV6' == 'GCQ6'` at `:333` - G8 |
| 15 | `<scratchpad>/fe` - a frontend end-state copy, whole `npx vitest run` | **2,639 passed**; 3 file-level ENOENT failures that are artifacts of my copy (fixtures outside `frontend/`). Answers round-1 **Q2** |
| 16 | `<scratchpad>/tz_check.py` - S12's red against HEAD's `fmtTs`, then green, then S13's three mutants | R7: every string matches the plan exactly |
| 17 | `<scratchpad>/s34_check.py` + `s4_m2.py` - the exact state after S3, then S4's five mutants against the end state | R10: S3 red is `2 failed` for both stated reasons; all five mutants die by the named test **and the named assertion** |
| 18 | `<scratchpad>/s6d_probe.py` - a 14-line seam test through `_run_pipeline_blocking`, then the S6d call-site mutant | G9: passes at the end state, **fails on the mutant** with `0.0 != 0.3799`. The plan says no test can do this |
| 19 | `<scratchpad>/s911_check.py` - S10 red (S9 prefactor only), S11 green, then `npx tsc -b` | R11: `3 failed | 11 passed` with the plan's exact three values; green `14 passed`; `tsc -b` exit 0 |
| 20 | `<scratchpad>/s57_check.py` - the last two unverified reds at their own step boundaries | S5 `TypeError: ... unexpected keyword argument 'all_hedging'`; S7 `assert 'SPIKE' == 'OTM'`. Both as claimed |
| 21 | `<scratchpad>/gates.py` - every CONTRACT done-check, timed | ruff 0.5 s clean; three-file pytest 5.1 s (1 failed); S6 verify 5.3 s, 42 passed; two-file vitest 2.7 s, 22 passed; `tsc -b` 13.6 s |
| 22 | `grep -c` over the plan for the names of the two tests it breaks | **0** |

---

## Findings

### G1 - BLOCKER. S2 green breaks a pre-existing test, and the step says the suite will be green

**Plan:** `:1749-1756` (S2 Verify: "**Expected: all pass, 0 failed.**") and the CONTRACT check at
`:117`, which names this exact pytest run as a check that decides done.

**Measured** twice. With S1 applied and S2's green change applied verbatim (instruments 3, 5, 6):

```
1 failed, 83 passed
FAILED TestOptionsCommandPayloads::test_subscribe_options_underlying_command_shape
E   AssertionError: assert 'GCZ6' == 'GCQ6'
```

And at the **full end state**, running the plan's own done-check after all 31 FIND/REPLACE blocks
are applied in order (instrument 11): **`1 failed, 108 passed`**, same test, same assertion. It is
not an artifact of simulating S2 in isolation.

**Why.** `tests/options/test_rithmic_feed.py:1044-1073` pairs a **hardcoded root** with a
**relative expiry**:

```python
exp_date = datetime.now(timezone.utc).date() + timedelta(days=54)
exp = exp_date.strftime("%Y%m%d")
# Monthly root OGQ6 subscribes under its settlement contract,
# regardless of the expiry date.
expected_underlying = "GCQ6"
fake = self._FakeNats(expiration=exp)          # default symbol "OGQ6 C2650"
```

Today that expiry is 2026-11-11; the decided rule computes the anchor **from the expiry**, so it
answers `GCZ6`. The comment at `:1051-1052`, "regardless of the expiry date", is precisely the
property A1 abolishes. Not a wall-clock accident: over every run date in Sep-Dec 2026, **no** date
makes `today + 54` anchor back to `GCQ6` (`dates where today+54 anchors to GCQ6: []`).

**Why it is a blocker.**
1. The plan never names this test (instrument 22 returns 0). Round 1 never saw it either. The plan
   copies the same `days=54` idiom into its own new tests at `:1465`, `:1818` and `:1850`, and S1c's
   FIND block ends **on the last line of this very test**, so the step edits the two lines
   immediately below the assertion it breaks.
2. The implementer is GLM 5.3 Flash at `xhigh` following FIND/REPLACE. It reaches S2's verify, sees
   one red, and finds no instruction covering it. The nearest text is S2d's "**no `assert` line in
   this file is edited, which is the resilience evidence**" (`:1662-1663`) and anti-goal `:144`
   ("No edit to an existing `assert` or `expect` line") - both of which read as *do not touch it*.
3. The CONTRACT's own done-check at `:117` runs this file, so the plan cannot close.

**Fix (before dispatch).** Name the test and give it an exact FIND/REPLACE. Three options, smallest
first: pass the `symbol=` parameter S1a already adds so the root and the expiry agree; or give
`_FakeNats` an expiration that is OGQ6's real termination and keep `GCQ6` as a literal; or restate
the expectation. Do **not** compute the expected value from `settlement_contract`, which is
circular. Then amend anti-goal `:144` (or state why the edited lines are not `assert` lines) and
correct S2's "Expected: all pass". All of this is still allowed: `FROZEN:` is the `YYYY-MM-DD`
placeholder at `:89` and `scripts/contract_freeze.py:29` requires `\d{4}-\d{2}-\d{2}`, so the block
is genuinely unfrozen.

**Note on resilience, because it cuts the other way too.** Under `pin-the-defect`'s second axis this
breakage is *correct signal*: behaviour at the observed seam genuinely changed, so a test asserting
the old behaviour should fail. What is wrong is the claim that nothing existing moves. The honest
framing is "one existing fixture is incoherent under the new rule and is repaired in S2", not "all
pass".

---

### G8 - BLOCKER. A second pre-existing test breaks, in a file no declared check runs

**Measured** (instrument 14), the identical file in two trees:

```
===== HEAD (real tree, read-only)  (exit 0)
    20 passed in 1.82s

===== end state (applied copy)  (exit 1)
        def test_gc_underlying_for_root_unchanged():
    >       assert (
                feed._underlying_for_root("OGQ6", datetime(2026, 8, 25, 17, 30, tzinfo=timezone.utc))
    E       AssertionError: assert 'GCV6' == 'GCQ6'
    tests\options\test_uoa_tap_wiring.py:333: AssertionError
    1 failed, 19 passed in 2.19s
```

Attributed by difference, not by eye (instrument 13): across the whole 8,236-test suite, the end
state fails **exactly two** tests the HEAD twin does not, and this is one of them.

`tests/options/test_uoa_tap_wiring.py:330-342` constructs `NatsOptionsFeed(config=
RithmicOptionsConfig())` - **with no symbology**, so it is the one existing test that exercises the
S2b `_GC_SYMBOLOGY` fallback - then asserts, under the comment `# Monthly OG embed slice.`, that
`OGQ6` with a 2026-08-25 expiry resolves to `GCQ6`. The decided rule answers `GCV6`.

**Three things make this worse than G1 rather than a duplicate of it.**

1. **The plan names it nowhere.** Instrument 22 returns 0 for both the file and the test name.
2. **No declared check can see it.** `:117` selects `test_rithmic_feed.py`, `test_gex_buckets.py`
   and `test_uoa_contract.py`; `test_uoa_tap_wiring.py` is in none of them, and the CONTRACT has no
   whole-`pytest` check at all (`:125-130` hands only the whole-**vitest** run to the dispatching
   session). So once G1 is repaired, this goes red with **every declared check green**. That is the
   composition failure a final gate exists to catch: a step that passes its own verify while
   breaking something outside its selection.
3. **The test's name is the pin it violates.** `test_gc_underlying_for_root_unchanged` was written
   when the ES/NQ tap landed, to assert the GC path does not move while the equity path is added.
   Moving it may be right under the decided rule, but an assertion named `_unchanged` going red is
   the loudest possible signal that a deliberate decision is owed, and the plan does not take one.

**And it refutes the plan's stated resilience evidence, by measurement.** The CONTRACT at
`:123-124` says: "The six pre-existing assertions in `tests/options/test_rithmic_feed.py:560-620`
are unchanged in the diff. **That is the resilience evidence for A1 and it is a check, not a
hope.**" Measured, the two pre-existing assertions that must move are `test_rithmic_feed.py:1070`
and `test_uoa_tap_wiring.py:333`. The resilience check is scoped to a 60-line window of one file and
**both** regions that move are outside it - one by 450 lines, one by a whole file. The check is true
and simultaneously uninformative. (R1 separately confirms the `:560-620` window survives the edits,
so the arithmetic is right; it is the scope that is wrong.)

**Fix (before dispatch).** Three parts, all cheap while the block is unfrozen:
1. Add `tests/options/test_uoa_tap_wiring.py` to the `:117` selection. Measured: the four-file run
   takes 5.1 s, the same as the three-file run, against a 30 s implementer ceiling.
2. Add a named step that decides what happens to `test_gc_underlying_for_root_unchanged`, with an
   exact FIND/REPLACE, exactly as G1 requires for its own test.
3. Restate `:123-124` so the resilience evidence names what actually changes. The honest form is
   "the only two pre-existing assertions that move are `test_rithmic_feed.py:1070` and
   `test_uoa_tap_wiring.py:333`, both because their fixtures pair a root with an expiry that is not
   that root's, and both are repaired by name in S2."

---

### G7 - BLOCKER. A second unmeasured contract-lifecycle claim ships into `tests/`, inside the fix for F1

**Plan:** `:1691-1695`, S2d's second docstring REPLACE, landing in
`tests/options/test_rithmic_feed.py`:

```python
    """Weekly G1RM6 (expiry 2026-06-04) settles into GCQ6 (probe-pinned).

    GCM6 stopped trading 2026-05-27, so GCQ6 is the first listed contract
    still alive at the weekly's expiry. The seeded map is now inert here.
    """
```

**Measured** against the production tape, from PowerShell
(`docker compose ... exec -T timescaledb psql`, `public.minute_bars`, `instrument LIKE 'GCM6%'`):

| date | bars | volume |
|---|---|---|
| **2026-05-28** | **681** | **4,671** |
| 2026-05-29 | 188 | 1,131 |
| 2026-05-31 | 13 | 39 |
| 2026-06-01 | 48 | 262 |
| 2026-06-02 | 24 | 96 |
| 2026-06-03 | 47 | 211 |

GCM6 traded for **six** sessions after the date the docstring asserts it stopped, and the series
ends on 2026-06-03 only because this system stopped recording that instrument, not because the
contract died. `calculate_expiry("M", 2026)` returns 2026-05-27, which is the **roll-style**
3rd-to-last-business-day date - and the plan itself says at `:1554` that this function "is not the
exchange last trading day". So the docstring takes a number the plan knows is not a last trading
day and writes it into a test file as one.

**Why blocker.** This is round-1 **F1's class recurring inside the step whose disposition claims F1
closed.** F1 was a false claim about contract lifecycle written into source; the fix for F1 writes a
new one into `tests/`. The surrounding sentence compounds it: "so GCQ6 is the first listed contract
still alive at the weekly's expiry" states a rule (*first contract still alive*) that is **not** the
decided rule (*first contract whose `calculate_option_expiry` is on or after the option's expiry*),
and under its own stated rule the answer would be GCM6, contradicting the `GCQ6` the test asserts
three lines above. A reader checking the docstring against the assertion finds them inconsistent.

**Not a re-litigation of the anchor rule.** The assertion is right and the rule is not in question.
What is wrong is the justification shipped beside it.

**Fix (before dispatch).** Replace the middle sentence with the rule the code implements and a
number the repo can produce, for example: "GCM6's option termination
(`calculate_option_expiry('M', 2026)`) is before this weekly's expiry and GCQ6's is after, so GCQ6
is the anchor." Checkable from `contract_calendar.py` alone, and it cannot go stale.

---

### G9 - MAJOR. S6d substitutes a source-count for a mutation, on a premise that is measurably false

**Plan:** `:2268-2283`.

> ⚠️ **The call site (S6d) is NOT in that table ...** No unit mutant kills it ... So S6d is verified
> by presence instead ... `python -c "... .count('all_hedging=hedging')"` **Expected: `1`.** This is
> why the CONTRACT names the `_run_pipeline_blocking` call site as its own deliverable: it is the
> one edit in package A whose omission no test reports.

**Measured** (instrument 18). `_run_pipeline_blocking` is a plain synchronous method
(`engine.py:1265-1267`) that takes `oi_shift` as an ordinary argument and returns the hedging dict
and the persist payload. A 14-line test through it, using only fixtures S5b already defines
(`_engine()`, `_mixed_chain()`, `NOW`, `_OI_SHIFT`, `serialize_options_ladder`), asserting on the
same `OPTIONS_LADDER` seam the red test uses:

```
===== end state, S6d present  -> probe should PASS  (exit 0)
    2 passed, 12 deselected in 1.62s

===== S6d MUTANT: drop all_hedging=hedging  -> probe should FAIL  (exit 1)
    E  AssertionError: OPTIONS_LADDER bucket 'all' publishes oi_shift_score=0.0 while the
       composite the pipeline persists carries 0.3799
    1 failed, 1 passed, 12 deselected in 2.20s
```

So the premise "no unit mutant kills it" is false, and so is "the one edit in package A whose
omission no test reports". The test runs in 2.2 s, needs no running stack, and is not a mock
assertion on an internal call, so D497's objection to asserting on the call does not apply.

**Why major.** The CONTRACT's own first done-check (`:113-116`) is "**Every** deliverable has its
failing test committed alone and first ... and the test asserts at the seam the user observes: ...
the serialized `OPTIONS_LADDER` payload and the persisted `bucket_metrics` (A2)". A2's deliverable
(`:99-102`) is about what the `all` bucket **publishes and persists** - which is true in production
only if the call site passes the composite. S5b pins the function's behaviour *given* the parameter;
nothing pins that production supplies it. The count command is run once at implementation time, is
never committed, and leaves no guard behind, so the A2 deliverable ships unguarded against the one
edit that makes it true. The reasoning that justified this was careful and it was still wrong,
which is why it needs a command rather than a re-read.

**Fix (before dispatch).** Add the seam test to S5b (it belongs in the red commit, where it fails
with the same `TypeError`), and replace the S6d row in the mutation table with
`all_hedging=hedging` deleted at the call site, killed by that test. Keep the count command if you
like; it costs nothing, but it is not the guard.

---

### G2 - MAJOR. The comment S2b ships is false, and it invites exactly the wrong reuse

**Plan:** `:1599-1601` (S2b) and `:1651-1655` (S2c).

```python
# The settlement rule for a feed constructed with no symbology. Pure calendar
# arithmetic over the product's own contract_months, so it is right for any
# product; it lives on the GC symbology because GC is where it was needed.
_GC_SYMBOLOGY = GCOptionSymbology()
```

**Measured.** S2a's body against the ES calendar:

```
AttributeError: 'EquityIndexContractCalendar' object has no attribute 'calculate_option_expiry'
```

`calculate_option_expiry` exists on `GCContractCalendar` only. The rule is not "right for any
product"; it is right for any product whose calendar implements that method, and exactly one does.
S2c's replacement docstring repeats it as "the GC rule, **which is calendar-generic**" (`:1655`).

**Why major.** Round-1 F1's class - a false claim written into source - newly introduced by revision
2, in a plan whose round-1 verdict turned on that class. Not a live correctness bug today: both
`NatsOptionsFeed(` construction sites in `src/` (`options/feeds/factory.py:122-127` and `:261-274`)
pass a symbology, so the fallback is unreachable in production. The harm is the invitation, and G8
sharpens it: `test_uoa_tap_wiring.py:331` constructs exactly that bare feed, so the fallback is
reached by a test today, and it is the test the plan breaks without noticing.

**Fix.** One line, true: "Only the GC calendar implements `calculate_option_expiry`; this fallback
exists for a bare `NatsOptionsFeed()` in tests." Delete "right for any product" and
"calendar-generic".

---

### G3 - MAJOR. The round-2 self-correction counts weekdays and calls them business days

**Plan:** prose `:310-311`, Premises row `:686`, Command D at `:897-919`, S2a docstring at `:1549`.

The plan corrects a revision-1 `mechanism` row with a new `measured` row:

> | On the other three (`V6`, `J7`, `Z7`) the gap is 2, 3 and 3 business days ... | measured |
> command D below, rows `V6`, `J7`, `Z7` |

Command D computes `sum(1 for i in ... if (o+timedelta(days=i)).weekday() < 5)` (`:913`) and prints
the column as `bus_days` (`:907`). `weekday() < 5` is **weekdays**; this repo's business-day
predicate for these two functions is `GCContractCalendar._is_business_day`, which excludes US
holidays.

**Measured** with `_is_business_day`, all 12 cycle months of 2026-2027:

| contract | option termination | futures LTD | business days | weekdays | non-business dates between |
|---|---|---|---|---|---|
| GCV6 | 2026-09-24 | 2026-09-28 | **2** | 2 | - |
| GCJ7 | 2027-03-24 | 2027-03-29 | **2** | 3 | 2027-03-26 (Good Friday) |
| GCZ7 | 2027-11-23 | 2027-11-26 | **2** | 3 | 2027-11-25 (Thanksgiving) |
| other nine | - | - | 1 | 1 | - |

The true statement is "1 on nine of them and **2** on `V6`, `J7` and `Z7`", so the range is **1 to
2** business days, not 1 to 3. Rows `:685` and `:689` are both correct; only `:686` is wrong.

**Why major.** Two reasons, the second decisive.
1. A row labelled `measured` in a table whose purpose is that a second reader can check it, whose
   cited command establishes a different quantity from the one the row claims.
2. **It ships into source.** S2a's docstring (`:1549`) reads "lands 1 to 3 business days later
   depending on the walk-back" - a wrong number written into `products/base.py` by a plan that is
   in round 2 *because* it wrote a wrong number into source in round 1.

**Fix.** Either switch Command D to `calendar._is_business_day` and re-quote its output, or rename
the column `weekdays` and restate `:686` as "2, 3 and 3 weekdays, which is 2 business days on all
three". Correct the S2a docstring to "1 to 2 business days".

---

### G4 - MINOR. A stale docstring survives, and the CONTRACT forbids the only fix

**Source:** `src/booksmart/products/base.py:456-457`, inside
`EquityIndexOptionSymbology.settlement_contract`:

> Discovered via ``getattr`` by ``NatsOptionsFeed._underlying_for_root``; GC keeps its OG embed
> logic.

S2c deletes the `getattr` hook (`nats_options_feed.py:276`) and S2a abolishes the OG embed logic.
Both halves stop being true in the same step. Round-1 F8's class exactly, in the same package.

The plan cannot fix it as written: anti-goal `:136` is "no change to `EquityIndexOptionSymbology`",
and `:146` allows only "the one rename and four docstrings named in Step A1.2b", all of which are in
`tests/options/test_rithmic_feed.py`.

**Fix.** Add this docstring as the fifth allowance in the S2d list and widen `:136` to "no
**behaviour** change to `EquityIndexOptionSymbology`", before the freeze.

⚠️ **One neighbouring comment is NOT the plan's to fix and should not be swept in.**
`base.py:566-568` says both symbologies expose ".parse (the only method the tap consumes)". That is
already false at HEAD, because `_underlying_for_root:276` reaches `settlement_contract` through
`getattr` today and `EquityIndexOptionSymbology` has had it since `:443`. Pre-existing, so
AGENTS.md's rule applies: mention it, do not delete it.

---

### G5 - MINOR. One Premises citation does not resolve, and the code it quotes exists nowhere

**Plan:** `:700`.

> | `get_front_month` is not usable as the rule: it rolls at first notice ... | mechanism |
> `src/booksmart/core/contract_calendar.py:380-410` rolls on `as_of >= calculate_first_notice(...)`

**Measured** at HEAD, `:380` is `month = MONTH_CODE_TO_NUM.get(month_code)` and `:410` is
`next_month_code = NUM_TO_MONTH_CODE[next_month]`. `get_front_month` is at `:308` and the roll
condition is `:341`, `if as_of < contract.first_notice_date:`. The quoted form `as_of >=
calculate_first_notice(...)` appears nowhere in the file, so a reader cannot find it by scrolling
either.

**Only minor**, because the claim is true and the same row carries a second, measured piece of
evidence (command B's N2 row) that establishes the consequence the plan uses. But it is round-1
F12's class, in the table the plan says it fixed.

**Fix.** Cite `:308` and `:341` and quote the real condition.

---

### G6 - MINOR. "Never reads the discovery payload" is overstated at the wire seam

**Plan:** `:289-290`: "Calendar-derived, so it never reads the discovery payload and never depends
on which monthlies came back."

The second clause is the fix and it is true. The first is not true of the value that reaches
`rithmic.command`: `_underlying_for_root(root, expiry)` is called at three production sites and at
every one the `expiry` argument is read out of the discovery payload - `nats_options_feed.py:332`
then `:338`, `:430` then `:438`, `:959` then `:967`, all `expiry = self._expiry_by_root.get(root)`,
with `_expiry_by_root` seeded from the payload at `:1321` via `_populate_expiry_map` (`:1294`,
`:1300`).

That is fine and arguably right, but it bounds what
`test_underlying_for_root_is_independent_of_the_discovery_payload` can pin: it seeds `OGV6` and
`OGX6` and calls the helper directly with a literal expiry, so it pins independence from *other
roots'* entries, not from the root's own, which at the wire is the input.

**Fix.** Reword `:290` to "never depends on which monthlies came back: the only payload value it
reads is the expiring instrument's own expiration", and give the test a name that matches what it
proves. S2c's docstring already glosses it correctly at `:1652-1654`.

---

### G10 - MINOR. One edit is not a FIND/REPLACE, so the plan's own uniqueness instrument cannot see it

**Plan:** `:2547`, S10's second edit: "Then append at the end of the file:" followed by a fenced
`describe('zeroGammaY', ...)` block with **no FIND anchor**. It is the only one:
`grep -nEi "append|Insert|at the end of the file"` over the Steps returns exactly two hits, and the
other (`:2073`, S5b) is correctly anchored with "FIND the file's last assertion".

The plan's uniqueness table (`:2832`, "FIND-block uniqueness, counted at HEAD") enumerates 31
FIND/REPLACE pairs. My independent replay found the same 31 (instrument 10). This edit is in
neither count, so nothing in the plan's own verification reaches it.

**Measured consequence, by accident, which is the best evidence I have for it.** My first end-state
build followed FIND/REPLACE pairs only and therefore missed this block. The result:
`npx tsc -b` - a CONTRACT done-check at `:119` - failed with
`src/components/micro/micro.test.tsx(7,22): error TS6133: 'zeroGammaY' is declared but its value is
never read`, an error that names nothing about a missing test. With the block applied, `tsc -b`
exits 0 (instrument 19). An implementer that misses the append also sees S10's verify report **0
failures where the plan says 3**, which is a reasonable guard - but a weaker model reading "no
failures" as success proceeds to S11, and the defect then surfaces two steps later as an
unused-import error.

**Fix.** Give it a FIND anchor like S5b's - FIND the file's last line before the append and REPLACE
with that line plus the block - so it joins the 31 and the instrument covers 32.

---

## Refuted

Eleven candidates died against the code and the runtime, including one of my own confirmed
findings. Recorded with the command that killed them.

**R1. "The CONTRACT's `:560-620` line range breaks once S1 inserts 56 lines into that file."**
REFUTED. The six pinned assertions are at HEAD lines 573, 586, 601, 611, 616, 620. S1b's FIND
anchors on `def test_filter_weekly_rejected_beyond_weekly_cap` at `:622`, so the insert lands after
620, and all four S2d replacements are line-count neutral (2->2, 5->5, 6->6, 6->6). The same `def`
lines are unchanged in the applied copy. The arithmetic holds; the *scope* is wrong, which is G8.

**R2. "The S2 mutation table is argued rather than measured" (round-1 F6/F7 recurring).** REFUTED:

| mutant | plan says the killer is | measured |
|---|---|---|
| `>= target` -> `> target` | `..._serial_monthly_anchors_to_a_cycle_month` **and** `..._monthly_uses_settlement_contract` | both fail, and only those two |
| `calculate_option_expiry` -> `calculate_expiry` | `..._weekly_ignores_the_discovered_monthlies` | fails, and it is the **unique** killer |
| delete the `contract_months` guard | `..._serial_monthly_anchors_to_a_cycle_month` | fails (plus five others) |
| body -> `get_front_month(expiry.date())` | `..._weekly_back_half_of_monthly_window`, and explicitly **not** `..._weekly_past_monthly_boundary` | as stated: the first fails, the second **passes** |
| `month + 1` start (removed as equivalent) | - | `8 passed`: EQUIVALENT confirmed |

F6 and F7 are closed by measurement, not by the disposition table's claim.

**R3. "The FIND blocks still do not resolve" (round-1 F9 and F10).** REFUTED. The plan's own
instrument re-run at current HEAD returns 31 rows, 30 counting exactly 1 across 11 files; the single
0 is S11's, which the instrument explains as contained in one earlier plan block; `not_resolved=0`,
exit 0. S4a and S8a, the two round-1 failures, both count 1.

**R4. "The S1 red tests are not red, or are red for a different reason."** REFUTED. `4 failed, 5
passed, 75 deselected`, and each first-failing case matches the plan's table: `GCU6` for the serial
monthly, `GCX6` vs `GCZ6` at 2026-10-01, `GCZ6` vs `GCV6` for the independence property, and
`'U' in 'GJMQVZ'` on the wire.

**R5. "The FIND instrument counts against pristine HEAD, so a FIND unique at HEAD can be destroyed
or duplicated by an earlier REPLACE."** REFUTED, and this was my sharpest candidate against the FIND
set: eight blocks land in one test file and six in one source file, so the risk is real in
principle. `seq_apply.py` counts each FIND at the moment of application:
`pairs_not_unique_at_apply=0`. The order is safe as written.

**R6. "Round-1 F4 (the `>` vs `>=` boundary) is closed in the disposition table but not in the
plan."** REFUTED. The strictly-after form is withdrawn everywhere: the 14-row table reproduces under
`>=` with 0 mismatches, and the `> target` mutant sits in the S2 table with two named killers, both
of which fail when it is applied.

**R7. "S13's replacement `Africa/Cairo` mutant is argued, not measured" (the F11 class).** REFUTED:

| variant | plan claims | measured |
|---|---|---|
| S12 red vs HEAD `fmtTs` | fails | `expected '20:26:40' to be '02:26:40'` |
| green | passes | `Test Files 1 passed (1)` |
| delete the `timeZone` line | `20:26:40` | `expected '20:26:40' to be '02:26:40'` |
| `Africa/Harare` -> `UTC` | `00:26:40` | `expected '00:26:40' to be '02:26:40'` |
| `Africa/Harare` -> `Africa/Cairo` | `03:26:40` | `expected '03:26:40' to be '02:26:40'` |

Every string matches, and the `Africa/Cairo` mutant pins something the other two cannot, namely that
the chosen zone has no DST. F11 is closed.

**R8. "The 58 non-options failures in the end-state whole-suite run might not all be artifacts of my
copy."** REFUTED by difference rather than by eye. The HEAD twin fails 58; the end state fails 60;
`end - head` is exactly `test_subscribe_options_underlying_command_shape` and
`test_gc_underlying_for_root_unchanged`, and `head - end` is empty. The arithmetic closes too:
8,170 passing at HEAD, +8 new tests, -2 that now fail, = 8,176. The 58 all name a migration or
persistence test and my `git archive` list omitted the `alembic/` tree.

**R9 (MY OWN, and it was briefly a finding). "`npx tsc -b` fails at the end state with
`TS6133: 'zeroGammaY' is declared but its value is never read`."** REFUTED: that was **my
instrument's defect**, not the plan's. My end-state builder followed FIND/REPLACE pairs only and so
skipped S10's unanchored append. With the block applied, `tsc -b` exits 0. What survives is the
narrower G10, and the accident is its evidence.

**R10. "S3's red or S4's mutation table is argued rather than measured."** REFUTED, every row:

| state / mutant | plan says | measured |
|---|---|---|
| S3 red | 2 failed | `2 failed`; first test's first assertion `status reported healthy with reason=''`, second test `AttributeError: 'NatsOptionsFeed' object has no attribute '_missing_roots'` |
| S4 green | all pass | `2 passed` |
| `_missing_roots = []` | first assertion | first assertion |
| delete the status branch | first assertion | first assertion |
| drop the join from the reason | second assertion | second assertion |
| `not in` -> `in` | **second** assertion | second assertion: `assert 'OGV6' in 'Options chain incomplete: no listings for OGQ6'` |
| delete `if not self._trade_only:` | `test_trade_only_tap_never_reports_missing_roots`, first assertion | exactly that, with reason `Options chain incomplete: no listings for OGV6` on a tap |

The fourth row is the plan's round-2 correction of a revision-1 conditional escape hatch, and it is
measurably right. The fifth confirms the D-A1.10 scope is load-bearing rather than decorative.

**R11. "The remaining red steps are not red for their stated reasons."** REFUTED for all of them.
S5: `TypeError: OptionsEngine._compute_buckets() got an unexpected keyword argument 'all_hedging'`,
`1 failed, 12 passed`. S7: `assert 'SPIKE' == 'OTM'`, `1 failed, 9 passed`. S10: `3 failed | 11
passed` with the plan's exact three values (`160`->`200`, `null`->`50`, `70`->`150`). S11 green:
`14 passed`. S12: covered by R7. **All six red steps in the plan fail for the reason the plan
states.**

---

## Implementer fitness (GLM 5.3 Flash via Cline, 30,000 ms per-command kill)

| check | result |
|---|---|
| every implementer-facing command under 30 s | **yes**, measured: ruff 0.5 s, three-file pytest 5.1 s, S6's four-file pytest 5.3 s, two-file vitest 2.7 s, `npx tsc -b` 13.6 s cold. The whole-vitest run is correctly assigned to the dispatching session at `:125-130` |
| every FIND unique at HEAD | yes (31 of 31, instrument 2) |
| every FIND unique **at apply time** | yes (R5) |
| every FIND has an exact REPLACE | yes for all 31; **one edit is not a FIND/REPLACE at all** - G10 |
| no conditional instruction in a step body | yes. The four grep hits inside Steps are mutation-table prose or the plan describing what revision 1 did wrong, not instructions |
| red test committed alone and first | yes in structure (S1/S3/S5/S7/S10/S12 are separate red steps ahead of their green), and all six are genuinely red - **except** that S2's verify claims a green suite it does not produce (G1) and nothing covers G8 |
| ruff clean at the end state | yes, `All checks passed!` for both the CONTRACT's `src tests` and the repo standard `src scripts tests` |

---

## Open questions

**Q2 (round 1) is ANSWERED rather than open.** I ran the whole-vitest check the CONTRACT assigns to
the dispatching session: **2,639 tests passed** against the end state, the only failures being
file-level ENOENT on fixtures that live outside `frontend/` and so are absent from my copy. Pinning
the zone moves no rendered string anywhere else. Keep the check in the CONTRACT; its result is now
known in advance.

**Q1 is correctly handled and stays open by design.** The 2026-09-25 weekly's anchor is labelled
*not measured and it matters* at `:694`, the reason given is falsifiable (no instrument with that
expiry has an OI row or a trade), and follow-up **F-A1-Q1** at `:963` carries an owner (the
dispatching session), a window that closes 2026-09-25, and a written refuting query. That is the
shape the rule asks for. Nothing to fix.

**Q3 is answered and the scope is load-bearing.** The `not self._trade_only` guard is not
speculative: deleting it makes the tap report `Options chain incomplete: no listings for OGV6`
(R10, mutant 5). The mechanism rows behind it check out - `grep -rn "trade_only=True" src/` returns
exactly one hit, `factory.py:273`, and the symbology union at `base.py:569` names exactly the two
classes `:704` claims. I did **not** re-run command C's DB census (`['ESU6','ESV6']`,
`['NQU6','NQV6']`, `['OGV6']`), so those three `measured` rows are taken on the plan's own evidence.

**Q4 is satisfied.** S3's fixture uses a relative `+54 days` expiry and the plan explains why at
`:1901-1905`. Note the irony worth carrying into the fix for G1: the same idiom, applied to a
*hardcoded root*, is what breaks the two pre-existing tests.

**One thing I could not check.** Command C's ES/NQ/GC discovery census reads persisted chains from
the production database. I verified the code-side mechanism rows around it but not the three counts
themselves.

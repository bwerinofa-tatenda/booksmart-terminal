# O4 re-emission split: step 10b hand-back

STATUS: ✅ **STEPS 0 TO 10b ARE COMPLETE. THE WORK IS HANDED BACK.** Steps 11 and 12 are the
orchestrating session's, from `main` in the primary working tree, and step 13 is neither
session's: it is the weekly signal review (D506) on the first weekend after the deploy.

LAST UPDATED: 2026-09-10.

WRITTEN BY: the orchestrating session. **Both opencode implementer legs dispatched for this scope
were killed by the harness before writing a single byte**, so steps 7 to 10b were taken in-session.
Steps 0 to 6 were the first leg's, and its report is the tracked
`docs/o4-implementer-report-2026-09-09-part1.md`.

**Why this file exists rather than a pointer to the two reports.** Part 1 is tracked here and is
safe. Part 2 was written into the worktree's `docs/`, which is gitignored on the branch by design,
so it dies with the worktree; and the seventeen-row mutation table step 10b requires exists in
neither file on its own. Everything below is the merge, plus the six things step 10b's own table
says cannot be recovered once the implementing context is gone.

---

## 1. The four hand-back commands

Run 2026-09-10 against the worktree.

```text
branch    = o4-reemission-split
toplevel  = C:/Users/Tatenda Bwerinofa/Projects/booksmart-o4
commit_lines    = 7
porcelain_lines = 0
```

The worktree path is not the primary tree's path, and `git status --porcelain` is **empty**, which
is the result step 10b names as the one that must not be tidied away. The two implementer reports
sitting in that worktree's `docs/` are ignored, not untracked, so they do not dirty it.

⚠️ **SEVEN COMMIT LINES, NOT THE EIGHT STEP 10b EXPECTS, AND THE BRANCH IS NOT MISSING WORK.**
Step 10's commit is on `main`, at `e2f22feb`. That deviation is deliberate. It is recorded here and
in the plan's `NEXT` rather than repaired, and the reason is the allocator race: AGENTS.md requires the
`Dnnn` append committed "straight away, which shrinks the race to seconds", a collision is
explicitly not recoverable, and a row sitting on an unmerged branch shrinks nothing. The peer
session committed to `main` during this very step, so the race was live rather than theoretical.

## 2. The eight commits, in step order

| step | sha | subject | where |
|---|---|---|---|
| 1, prefactor | `3d9511b7` | `refactor(signals): extract the live delivery leg` | branch |
| 2, tripwires | `783010a6` | `test(signals): pin the rule out of generate_signal` | branch |
| 3, red A | `1565b5be` | `test(signals): add the failing re-emission plumbing tests` | branch |
| 4, green A | `c0fbfcbd` | `feat(signals): classify a mech re-emission cohort` | branch |
| 5, red B | `cb73ac38` | `test(signals): add the failing first-loop delivery tests` | branch |
| 6, green B | `d2a8087b` | `feat(signals): withhold a first-loop re-emission` | branch |
| 8, analysis | `1e3bb2e2` | `feat(scripts): read the rule verdict beside the sql` | branch |
| 10, record | `e2f22feb` | `docs(inventory): record the o4 re-emission split rule` | **`main`** |

Merge base is `402216be`. Steps 0, 7 and 9 write no commit of their own: step 0 is a gate, step 7 a
mutation pass that reverts everything it applies, and step 9's four gate outputs ride into step
10's commit. **The order is the red-before-green evidence, so do not rebase this branch.**

## 3. The two falsifier gates that passed

| gate | reading | verdict |
|---|---|---|
| step 0c, S1 | `has_mins_since_flip = True`, `falsifier_band_rows = 0`, over `rows_before = 192` | PASS, S1 did not fire |
| step 8 (S1 plus S6) | `falsifier_band_rows = 0`, `run_start_changed = 0` | PASS, neither fired |

🔑 **Step 8's `has_seconds_since_flip = True` and `has_rule_class = True` were printed AHEAD of the
falsifier, and that ordering is the whole of why the gate is readable.** `falsifier_band_rows` is
success criterion 3's falsifier and `0` is its pass value; a missing column returns `0` from the
same check, because `[double]$null` is `0.0` and fails `>= 603`. Without the two `has_` lines the
one gate that can refuse the task returns PASS while measuring nothing. Step 0c carries the same
shape in `has_mins_since_flip`.

Step 8's full verify, run against the **existing** `$env:TEMP\lag-before.csv` with no regeneration,
per DELTA 3:

| line | value | verdict |
|---|---|---|
| `rows_before` | 192 | matches DELTA 3 exactly |
| `rows_after` | 197 | `>= rows_before` |
| `shared_ids` | 192 | equals `rows_before` |
| `added_ids` | 5 | the LEFT joins working, not a fault |
| `run_start_changed` | 0 | S6 did not fire |
| `rule_class_present` | 0 | correct: nothing is deployed yet |

## 4. Step 7: the seventeen mutants, merged

Every mutant applied to the shipped code, its killer run alone with `$env:PYTHONPATH="src"` on the
command, then reverted with `git checkout -- <file>` and `dirty_files = 0` confirmed. **No mutant
survived, so no S-stop fired.**

M1 through M8b are the **first leg's claim**, against `d2a8087b`, recorded in
`docs/o4-implementer-report-2026-09-09-part1.md`. M9 through M11 are **this session's**, run
2026-09-10 between 03:09 and 03:11 local, also against `d2a8087b`.

| id | mutation | node id run | exit | dying test and assertion | by |
|---|---|---|---|---|---|
| M1 | `orchestrator.py:1765`, insert `return None` before the `_active_signals` insert | `tests/ai/test_mech_candidate.py::test_a_withheld_first_loop_signal_still_blocks_the_next_slot` | 1 | T1 fails at `assert signal is not None`, the head was never tracked | leg 1 |
| M1b | `orchestrator.py:1765`, append `del self._active_signals[signal["id"]]` after the insert | same T1 node | 1 | T1 fails at `failed_gate == "MECH_POSITION_OPEN"` (`None ==`); outcome withheld, recorder empty above it | leg 1 |
| M2 | `main.py`, early `return "withheld_first_loop"` after `_mark_reemission` and before `try:`/`_save_signal` | `tests/test_live_delivery.py::test_a_first_loop_signal_is_saved_and_not_sent` | 1 | outcome and recorder asserts pass, `_persisted` fails "signal T3-1 was not persisted" | leg 1 |
| M3 | `reemission.py`, `FIRST_LOOP_SECONDS = 600.0` | `tests/signals/test_reemission.py::test_a_signal_just_inside_the_bound_is_the_first_of_its_run` | 1 | `assert 'repeat' == 'first'` | leg 1 |
| M3b | `reemission.py`, `<=` for `<` | `tests/signals/test_reemission.py::test_a_signal_exactly_on_the_bound_is_a_repeat` | 1 | `assert 'first' == 'repeat'` | leg 1 |
| M4 | `repository.py`, filter `<= at` becomes `<= datetime.now(timezone.utc)` | `tests/signals/test_reemission_repository.py::test_an_earlier_at_reads_the_run_that_was_in_force_then` | 1 | returns the +20 m run (`8:20`) instead of +10 m | leg 1 |
| M4b | final `return _as_utc(run_start)` becomes `return None` | T0 arms 1, 5 and 7, all three node ids in one run | 1 | `3 failed`, `None ==` the expected run start in each | leg 1 |
| M4c | delete the `len(rows) == _DIRECTIVE_RUN_SCAN_LIMIT` guard | `tests/signals/test_reemission_repository.py::test_a_scan_that_fills_the_limit_cannot_be_classified` | 1 | guesses the oldest row instead of `None` | leg 1 |
| M5 | `_first_loop_broadcast_suppressed` drops the `suppress_first_loop` escape | `tests/test_live_delivery.py::test_the_flag_off_delivers_a_first_loop_signal_but_still_marks_it` | 1 | `assert 'withheld_first_loop' == 'delivered'` | leg 1 |
| M6 | `_mark_reemission` `except` sets `cls = "first"`, so it fails closed | `tests/test_live_delivery.py::test_a_failed_directive_read_fails_open` | 1 | `assert 'withheld_first_loop' == 'delivered'`, with the `reemission classify failed id=T3-5` log firing | leg 1 |
| M7 | `_mark_reemission` drops the `ai_provider != "mech"` guard | `tests/test_live_delivery.py::test_a_non_mech_signal_is_never_marked` | 1 | the control fails on its first assert, `'withheld_first_loop' == 'delivered'` | leg 1 |
| M8 | `get_tracked_signal` returns `None` unconditionally | `tests/ai/test_mech_candidate.py::test_the_orchestrators_accessor_is_what_withholds_a_lifecycle_ping` | 1 | `assert False is True` with `tracked_signal=None` from the gutted accessor | leg 1 |
| M8b | delete `tracked_signal=orchestrator.get_tracked_signal(event.signal_id)` from the `on_signal_update` call | `tests/test_specialist_live_runtime.py::test_the_lifecycle_gate_is_wired_to_the_orchestrators_accessor` | 1 | `found 0` | leg 1 |
| M9 | `main.py:861-862`, the `if tracked_signal is not None and tracked_signal.get("reemission_suppressed"): return True` pair deleted, so the gate ignores `tracked_signal` | `tests/test_broadcast_gates.py::test_a_withheld_signals_target_ping_is_withheld_too` | 1 | `AssertionError: assert False is True`, from `_signal_update_broadcast_suppressed(..., tracked_signal={'reemission_suppressed': True})` | this session |
| M9b | `main.py:861-864`, the same pair moved BELOW `if broadcast_low: return False`, nothing else changed | `tests/test_broadcast_gates.py::test_the_low_broadcast_flag_does_not_release_a_withheld_signal` | 1 | `AssertionError: assert False is True`, on the one arm of five that passes `broadcast_low=True` | this session |
| M10 | `main.py:890`, `await _mark_reemission(...)` moved from before the `try` to immediately after `signal_id = await _save_signal(signal)` | `tests/test_live_delivery.py::test_a_first_loop_signal_is_saved_and_not_sent` | 1 | `KeyError: 'reemission_class'` at `tests/test_live_delivery.py:104`, reading the persisted payload | this session |
| M11 | `serializers.py:398`, `"reemission_suppressed",` dropped from `_PASSTHROUGH_KEYS` | `tests/websocket/test_reemission_keys.py::test_both_full_paths_forward_every_reemission_value_verbatim` | 1 | `assert {'reemission_suppressed': None} == {'reemission_suppressed': True}`, on the LIVE frame assert | this session |

**7a killer resolution, this session's four.** Run at 03:09 with step 7a's own collect-only block
against `d2a8087b` with nothing applied. `tests/test_broadcast_gates.py` expected 11, collected 11;
`tests/test_live_delivery.py` expected 6, collected 6; `tests/websocket/test_reemission_keys.py`
resolved by name, 3 arms with the name present at arm 1. Every count matched, so there was nothing
to reconcile and **no S5 fired**. M10's killer is arm 1 of `tests/test_live_delivery.py` in
definition order, which resolved to `test_a_first_loop_signal_is_saved_and_not_sent`, the name the
kickoff predicted.

## 5. The decision number

**D556**, allocated at step 10 from `docs/work-inventory.md` and committed at `e2f22feb`.
`highest_existing = 555` over `d_mentions = 577`, taking the **max and not the tail**: `-Last 5` on
that file returns file-position order, which yields 453 and would have collided.

## 6. Step 9's four gates

All at `1e3bb2e2`, run in this session because DELTA 4b moved the whole-suite gates off any
implementer leg.

| gate | output | exit |
|---|---|---|
| `git log --oneline -1` | `1e3bb2e2 feat(scripts): read the rule verdict beside the sql` | 0 |
| `$env:PYTHONPATH="src"; python -m pytest tests -q -p no:cacheprovider` | `7849 passed, 1 skipped, 26 deselected, 242 warnings in 259.51s` | 0 |
| `python -m ruff check --no-cache src scripts tests` | `All checks passed!` | 0 |
| `python scripts/vale_changed.py` | `vale_changed: no changed Markdown lines` | 0 |

The `git log` line leads on purpose. It is the impossible-empty check: three of the four gates below
it have an empty output as their PASS value, so a shell that accepts a command and runs nothing
returns a clean sweep. A `git log --oneline -1` has to say something.

⚠️ **`7849` MINUS THE `7820` IN PLAN ITEM `0aaaaae` IS NOT THIS PLAN'S TEST COUNT, AND THAT
SUBTRACTION READS AS SIX TESTS HAVING VANISHED.** It is the wrong instrument. Measured instead with
`git diff --name-status` plus a per-file `def test_` count at base and at HEAD: the branch adds
**35** definitions over `402216be` and removes **0**, across nine files that all belong to this plan
(four added, five modified), with every file's collected count equal to or above its definition
count. Only `tests/ai/test_mech_candidate.py` differs, 29 definitions to 31 collected, from
parametrization. So 7820 was measured mid-branch rather than at step 0a, and step 9's "the same or a
higher count than step 0a" is met with the census as its evidence.

## 7. Refusals

**None against the plan, on either leg. Attempt count 0.** Three self-caused failures, each
recovered in the turn it happened, recorded because the honest count is the finding:

- Leg 1's first commit-message attempt passed the whole body as one `-m` line and the hook refused
  it (`rule 6: wrap the body at 72`). The plan's wrapped text exits 0 against
  `scripts/hooks/commit_msg_check.py`.
- This session's first `Edit` into `docs/work-inventory.md` was refused with "String to replace not
  found in file" on an anchor that a `Read` had just shown, because the anchor carried an emoji.
  **Anchor an `Edit` on ASCII, not on an emoji that a `Read` rendered.**
- This session's first run of the message gate passed a path containing `..`, which
  `commit_msg_check.py` could not open. A path bug, not a gate result.

`python scripts/vale_changed.py` returned one real alert on the D556 row,
`Google.OxfordComma` on `, PERSISTED and WITHHELD FROM TELEGRAM.`, which was fixed before the
commit. Note per D530 that the wrapper's forward-only filter is unsound on `work-inventory.md` in
**both** directions, so a clean result there would not have been proof.

## 8. Deviations from the plan text, none of them a failure

1. **Step 10's commit is on `main`, so step 10b shows seven commits rather than eight.** §1 above.
2. **M10's cell predicts the wrong assert, by one line.** O4-13 says M10 dies on "the persisted
   payload has no `reemission_suppressed`". The arm and the mechanism are right and the kill is
   real, but the assert that fires is the one above it, on `reemission_class`, because the mutant
   strips all three re-emission keys rather than only the suppression flag and the test reads
   `reemission_class` first. Recorded rather than corrected, because the mutant table is a shipped
   record.
3. **M9b is the mutant R10 argued could not exist.** It exists, it is reachable, and it dies on the
   one arm of five that passes `broadcast_low=True`, exactly as the M9b cell's own retraction
   predicts. That cell is right and R10 was wrong.
4. **Step 8's verify ran against the existing baseline and regenerated nothing**, per DELTA 3.
   `rows_before = 192` matched the DELTA's expected value exactly.
5. **`FIRST_LOOP_MINUTES = 10.0` and the split it drives are unchanged**, per R14: they reproduce
   the published D517 analysis. The new `FIRST_LOOP_SECONDS = 660.0` sits beside it and does not
   replace it.

## 9. Where the sources are

| file | state |
|---|---|
| `docs/o4-implementer-report-2026-09-09-part1.md` | tracked here: steps 0 to 6, plus mutants M1 to M8b |
| `docs/o4-implementer-report-2026-09-10-part2.md` | **worktree only, gitignored by design**, mutants M9 to M11; folded into §4 above, so it can go with the worktree |
| `tasks/o4-reemission-split-plan.md` | the plan, on `main`; its `STATUS` and `NEXT` carry the same record |
| `docs/work-inventory.md` | D556 |

⚠️ Part 2's own header points at `docs/o4-implementer-report-2026-09-09-part1.md` for the first
thirteen rows. That path is correct **here**; the copy inside the worktree is named
`o4-implementer-report-2026-09-09.md`, without the `-part1`, and the `.gitignore` negation matches
only the tracked name. That is why the worktree's status is clean and must stay that way.

## 10. What happens next

Step 11 (deploy) and step 12 (post-deploy check) are the orchestrating session's, from `main` in the
primary working tree, after this branch merges. Step 13 is the weekly signal review (D506) on the
first weekend after the deploy; nobody runs it on the day, and its expected numbers are not a gate
on step 12. **Do not open a seventh review round.**

The cheap revert, if the rule reads wrong once live, is `AI_SUPPRESS_FIRST_LOOP_DELIVERY=false`.
Nothing in this branch is live before `scripts/deploy.ps1` runs: every file it touches is inside the
Dockerfile-derived set, and it writes no `.env.prod` key.

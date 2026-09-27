# Plan: work-order item 3 - a floor on plan size in noise units

Work order: `docs/signal-review/2026-09-20/past-week-diagnosis.md:115`, item 3.
Repo HEAD at dispatch: `13f2a8e75a60454865965abc2afdbdd8fac3e7df`.

⚠️ **The title lost "and re-anchoring" in revision 3.** The work order asked for
a floor **and** for re-anchoring a plan whose entry the tape has already left.
Only the floor is built here. The re-anchor is withdrawn on measurement, not
deferred for time: decision C and P39 to P42 record why, with a re-open trigger.

⚠️ **HEAD has moved twice while this plan was being written**, because a second
session shares this working tree: `13f2a8e7` at dispatch, `f1e86cc5` when
revision 2 closed, `3136d050` as revision 3 closes. Checked at each move, and
again before closing revision 3: `git diff --stat f1e86cc5 3136d050 -- src tests`
returns **empty**, and `git diff --name-only 13f2a8e7..f1e86cc5` returned 6
files all under `docs/` and `tasks/`. **No file under `src/` or `tests/` has
moved since dispatch**, so every `file:line` citation and every
find-and-replace block below resolves against HEAD. Re-run that check before
implementing if more time has passed; `git show <sha>:<path>` resolves a
citation against the revision it was read at.

**This is revision 4.** Revision 1 was a planner leg that died at
2026-09-22T20:12:26Z composing the whole plan as one write; it left 52 lines of
working notes W1-W5, carried forward below and re-verified against the code.
Revision 2 was the first complete plan. **Revision 3 was a correction round on
four measured defects**, and it withdrew one of revision 2's four deliverables
rather than adding anything. **Revision 4 reverses one revision 3 decision,
decision E, on a measurement that refutes its premise**, and adds the
deliverable that decision had excluded. What each revision changed, and what
each change superseded, is recorded in place: no earlier decision is removed
silently, and the refuted text is quoted rather than deleted.

## CONTRACT

**FROZEN:** 2026-09-22

From here this block changes only through a ruling: the same commit adds
`**AMENDED:** Dnnn <reason>` inside it. `scripts/contract_freeze.py`, run by
`scripts/hooks/pre-commit`, refuses any other edit to the block's words and
refuses its removal. Everything learned later goes below the block or into
`docs/work-inventory.md`. The gate does not score a plan file that is deleted or
re-created, and git runs no pre-commit hook on a merge it commits itself, or on
a cherry-pick, rebase or revert (D564).

### Deliverables

1. **The volatility floor stops failing open.** `plan_trade_geometry` computes
   `floor_ticks` as `max(ATR_STOP_FLOOR_MULTIPLE * atr / tick, min_t1_ticks)`,
   so it carries a value even when `atr_points` is `None`.
2. **A minimum-size stop candidate.** `_stop_candidates` appends one last-resort
   candidate at exactly `min_t1_ticks` from entry, after the ATR candidate,
   built whether or not an ATR exists, appended **only when the list already
   holds another candidate**, and labelled with a new
   `STOP_SOURCE_MIN_SIZE = "min_size"` so a row with no ATR is never persisted
   as `stop_source = "atr"`. The invariant this preserves: every plan that
   exists today still exists after the change, with a stop at least as wide, and
   no plan exists that did not exist before.
3. **H4 compares in the same units, with the same slack, that geometry uses.**
   `emission.py`'s `_geometry_fails` gains one module constant,
   `_EPS_TICKS = 1e-6`, and its floor comparison becomes
   `risk < (min_t1_ticks - _EPS_TICKS) * tick`. Without it, a stop built at
   exactly `min_t1_ticks` by deliverable 2 is refused by H4 at GC prices that
   straddle a power-of-two binade edge, because `abs(entry - stop)` there is
   2.9999999999995453 rather than 3.0. That is a pre-existing latent defect
   which deliverable 2 would make reachable, and reaching it would lower the
   emission count.
4. **A `Dnnn` row** in `docs/work-inventory.md` recording the three rejected
   options that carry a measurement behind them: the fallback noise estimator
   (P32), the static per-product tick floor (P33) and the re-anchor withdrawn in
   revision 3 (P42), each with its re-open trigger. It also records the H4
   tolerance as a decision taken, with P60 to P66 behind it.

⚠️ **Revision 3 withdrew what was deliverable 3, the re-anchor**, on P39 to P42:
on the only path that has produced a signal this month, the price it would
re-anchor to is the price the entry was already set from, so it can never fire.
Decision C below records the withdrawal and its re-open trigger.

### The checks that decide done

- `PYTHONPATH=src python -m pytest tests/signals/test_geometry_trade_plan.py -q`
  is green and carries `test_the_floor_is_the_minimum_tradeable_size_when_no_atr`,
  `test_a_sub_minimum_stop_gets_a_proportional_ladder`,
  `test_the_minimum_size_outranks_a_level_that_only_clears_the_noise_floor` and
  `test_no_candidate_and_no_atr_still_yields_no_plan`.
- `PYTHONPATH=src python -m pytest tests/signals/test_emission_decision.py -q`
  is green and carries `test_h4_passes_at_a_binade_edge_where_risk_is_inexact`,
  `test_a_minimum_size_plan_from_geometry_clears_the_h4_floor` with its entry at
  a binade edge, so the seam is pinned where it can actually break, and
  `test_h4_still_refuses_a_stop_one_tick_under_the_floor`, which bounds the
  tolerance from below.
- `PYTHONPATH=src python -m pytest tests/ai/test_mechanical_geometry.py -q` is
  green. It carries no new test: `orchestrator.py` is touched for one false
  comment only, so this is a regression check.
- `python -m ruff check --no-cache src/booksmart/signals/geometry.py src/booksmart/signals/emission.py src/booksmart/ai/orchestrator.py tests/signals/test_geometry_trade_plan.py tests/signals/test_emission_decision.py`
  passes.
- Git history shows a red commit per behaviour, then its green commit.
  **There is no prefactor commit, and its absence is deliberate**: revision 2
  needed one only to let the withdrawn re-anchor rebuild a plan at a second
  price. No code has to move before this behaviour fits, so there is nothing to
  prefactor and nothing to measure resilience against.
- Every mutant in the mutation step is killed by the test named beside it.

### Anti-goals

- **Do not lower the emission count.** No deliverable here may add a path that
  returns `None`, raises, or refuses. If an implementation step appears to need
  one, stop and report it rather than shipping it.
- Do not change `ATR_STOP_FLOOR_MULTIPLE`, `ATR_STOP_MULTIPLE`,
  `TARGET_R_MULTIPLES`, `ATR_PERIOD`, `ATR_BUCKET_MINUTES` or
  `ATR_MIN_BUCKET_BARS`.
- Do not change `LOCKED_PRODUCT_PARAMS` - not `min_t1_ticks`, not
  `low_risk_cap_ticks`, not `entry_live_tolerance_ticks`, not `tick`.
- Do not touch anything under `config/` or `skills/`. Both are live bind mounts
  and an edit there is a deploy.
- Do not widen the ATR's `sources` tuple in `main.py`.
- Do not add a second noise estimator, a `sigma60`, or any new market-data read.
- **Do not build the re-anchor, and do not build a drift threshold or tolerance
  in its place.** Both are withdrawn (decision C, P42). If the implementation
  seems to need one, that is the signal to stop and report, not to design one.
- In `emission.py`, change `_geometry_fails` **only** in the one comparison
  deliverable 3 names, plus the one word of the D548 comment above it that the
  comparison makes false, and add the one constant. Change nothing else in the
  file: not the directional check, not `risk < tick`, not the monotonicity
  loop, not any other gate. `H4_RISK_UNDER_MIN_T1` keeps its place as the
  backstop it is: the tolerance narrows it by 1e-6 of a tick, which is five
  orders of magnitude finer than the 0.01-point grid GC quotes on, so no
  genuinely sub-floor plan passes it (P63).
- Do not remove `H5_ENTRY_NOT_LIVE` or the construction assessment, and do not
  wire either into the emission decision.
- No emoji in any source or test file. Comment blocks cap at 3 lines, docstrings
  at 15.
- Do not run the whole suite, `npm`, `npx`, `docker`, or a deploy. Every command
  in Steps finishes well inside 30 seconds; anything longer belongs to the
  dispatching session.

## Contract note

**The H4 deliverable was added in revision 4, before this file's first commit,
and the `**FROZEN:** 2026-09-22` line above is unchanged.** `contract_freeze.py`
scores the block against the version in the index; this file has never been
committed, so there is no earlier version of the block for it to score and no
`**AMENDED:**` line is due. The edit is legitimate for that reason and for no
other: the moment the file is committed, the block freezes as it now reads. The
reason it had to be added rather than deferred is that deliverable 2 makes a
pre-existing latent defect reachable - a `min_size` stop at a GC binade edge is
built by geometry and then refused by H4 - so shipping deliverable 2 without it
would LOWER the emission count, which the first anti-goal forbids. This note
sits under the block, not inside it, so it stays editable after the freeze.

## STATUS

```
STATUS: in implementation. Steps 0 to 4 are committed: D603 in main, the rest
  on `geometry-floor` (84ebeabb to 39d3f2b9). The session's Step 5 mutation
  pass is running; Step 6 follows it
LAST UPDATED: 2026-09-27T01:31:00Z, at the close of the apply leg and the start
  of Step 5.
  IMPLEMENTATION: the go in words is the operator's of 2026-09-26 ("start on
  implementing the first thing on the list. we are going to work down this list
  item by item"), which I read as covering this row, priority row 6 (D298, my
  reading). Step 0: D603 at 2f91dfe7 in the main tree. Worktree
  `C:\Users\Tatenda Bwerinofa\Projects\booksmart-geometry`, branch
  `geometry-floor`, cut at 2f91dfe7. Baselines there: trade_plan 39,
  emission_decision 66, geometry_atr 12, mechanical_geometry 17, all passing.
  The five red tests were run against that tree before dispatch in a throwaway
  file (deleted), and each failed on its own assertion as the plan predicts.
  FIRST LEG: Space Bunny at max (operator ruling 2026-09-26,
  tasks/operator-rulings.md), dispatched 2026-09-27T00:24:02Z with the brief
  `geometry-brief-s1-s4.md` (since deleted), log `scratchpad\geo-leg1.log`. It
  committed Step 1 at 84ebeabb. At Step 2 the trade_plan file went `16 failed,
  25 passed` against the plan's `41 passed`, so it stopped as the brief told it
  to and committed nothing more. The plan had five defects, found through that
  stop and by building the rest in the scratch worktree
  `C:\Users\Tatenda Bwerinofa\Projects\booksmart-geo-verify` (detached at
  84ebeabb and built forward). Each fix is mine (coding decisions):
  1. Fixtures in six test files arranged stops under min_t1_ticks with no ATR
     and relied on the floor failing open. Fixed by a commit ahead of the next
     red ("1b") that moves each level past the minimum size, or lifts the LOW
     cap where a plan has to stay servable. Every test in it passes on the old
     code, so what each one pins is unchanged.
  2. Step 2b's `out and` let a sub-tick candidate, which the loop then skips,
     license a min_size stop, so min_size could invent a plan out of nothing.
     The condition is `any(abs(entry - round(placed, 2)) / params.tick >= 1.0 -
     _EPS for _, placed, _ in out)`, pinned by the second half of C3
     (`test_a_sub_tick_stop_is_skipped_for_the_next_source`) and by mutant 5h.
  3. `tests/ai/test_mechanical_geometry.py`: test 5 becomes
     `test_an_absent_atr_records_the_minimum_size_floor_and_still_emits`, and
     `test_a_floored_target_records_the_multiple_it_actually_achieved` is
     deleted, because with every stop at or past min_t1_ticks T1 is never
     floored. The file goes from 17 tests to 16 and gains none, as the CONTRACT
     requires.
  4. Eight more failures outside Step 2's list, in the attempts, parse, wiring
     and fade tests. The arranges moved in 1b; wiring (6) and fade (9) pin the
     new behaviour in a second red ("red-2"), with the fail-open trade_plan
     test deleted there.
  5. Step 1's `decision["inputs"]["min_t1_ticks"] == 30` cannot pass: the
     decision snapshot (`emission.py` `_SNAPSHOT_FIELDS`) has no such field,
     and adding one breaks the emission anti-goal. Wiring (6) asserts the
     emission and `decision["gates"]["H4"] == "PASS"` instead.
  THE SERIES, in the scratch worktree: 84ebeabb red (the first leg's Step 1);
  0e2acf3e 1b, 6 test files, +129/-94; 091d7f9d red-2, 4 test files, +35/-73;
  c055c69e green, geometry.py and orchestrator.py, +29/-21; c2f5b93d the H4
  tolerance, emission.py and its test, +25/-4; 5d590c0a Step 4's guard, +17.
  Tree 9a2c501921baf77d41d4668704d8bdd03cc00d56. Full suite at 5d590c0a:
  `8568 passed, 1 skipped, 26 deselected` in 295.80 s; ruff clean.
  APPLY LEG: Space Bunny at max, dispatched 2026-09-27T01:26:14Z. Brief
  `geometry-brief-apply.md`, patches `geo-p1.patch` to `geo-p5.patch` and
  messages `geo-msg-p1.txt` to `geo-msg-p5.txt`, all untracked in the worktree
  root. It reads the branch at 84ebeabb, so its citations resolve with
  `git show 84ebeabb:<path>`. Scope: five `git apply --index` and
  `git commit -F` pairs with the hooks running, and no edits. Report:
  `geometry-report.md` in the worktree root. Log: `C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\2a305b44-2ea8-4bb4-826c-8303ab40c892\scratchpad\geo-leg2.log`.
  Check: `git -C <worktree> rev-parse "HEAD^{tree}"` equals the tree above,
  and the opencode refusal count stays at 193. The chain was applied to a
  temporary index just before dispatch and gave that tree.
  It ended 01:27:22Z, exit 0, report DONE: 3d691fbd 1b, 1f3bc9e7 red-2,
  0867d921 green, 2a29cf6d H4, 39d3f2b9 guard, each hook printing `All checks
  passed!`. Each commit's tree equals its scratch twin's (0e2acf3e, 091d7f9d,
  c055c69e, c2f5b93d, 5d590c0a), the branch's tracked tree is clean, the
  refusal count stayed 193, and every commit is devTate's with no attribution
  line.
  STEP 5, RUNNING since 01:30Z as a background job in the session: script
  `scratchpad\geo_mutants.py`, output `scratchpad\geo-mutants.txt` (the
  scratchpad is the one the log path above names). It checks
  `booksmart-geo-verify` out detached at 39d3f2b9, so no mutant is ever on disk
  in the branch worktree, and runs the twelve mutants of DECIDED G over the
  eight test files the series touches, then walks 2f91dfe7 to 39d3f2b9 running
  the same eight files at each commit, for the red-then-green record. Done
  when the output's last line reads `== back at 39d3f2b9 status=''`.
  Corrections the first brief made to Steps 1 to 4, mine (coding decisions): (a) the
  red's first test asserts `plan.stop_source == "min_size"` and imports no
  constant, because Step 1 imports `STOP_SOURCE_MIN_SIZE`, which Step 2a creates,
  so the red file would fail to collect, and a collection error is not a red;
  the literal is also the value a persisted row carries. (b) The emission test's
  two new imports merge into the existing construction import, because the
  plan's two lines fail ruff's import order. (c) 2e's comment is at
  `orchestrator.py:3971-3972`, moved by 6d933cb8; its text is unchanged.
  Before that, 2026-09-25: NEXT (1) and (2) are done: the plan is committed and
  both operator items were answered with my recommendations (D298). Before
  that: revision 4, and every part of it named here is on disk. What it
  changed, in file order: the CONTRACT gained deliverable 3 (the H4 tolerance)
  and a fifth done-check naming the test that decides it, and the anti-goal
  that banned an epsilon on H4 is GONE; a "Contract note" sits OUTSIDE the
  frozen block recording that the deliverable went in before this file's first
  commit, and why that is legitimate; P48 is rewritten as REFUTED with its
  superseded text kept visible and the refuting command pasted, P49 STANDS
  unchanged, and P60-P66 are added; decision E is REVERSED and rewritten as
  "### E. The H4 tolerance"; the "deliberately NOT in this plan" list and
  Step 0's rejections no longer carry the epsilon, and the Ruled-out table
  carries the two options that lost to it (import `geometry._EPS`, and divide
  rather than multiply); Step 1 gains a fifth red test at the binade edge and
  its seam test moves to an entry there; Step 3 is the H4 change, as 3a to 3f;
  Step 5 gains mutants 5f and 5g, and revision 3's `<` to `<=` mutant is
  replaced because the tolerance makes it EQUIVALENT; M15 is marked WRONG in
  place, with the reason, which is that it swept about 300 points around the
  current price rather than the domain; M18 records every measurement revision 4
  rests on. Revision 3 stands as written except where a line marks itself
  superseded, and nothing revision 2 or 3 recorded has been deleted.
DONE:
  - the plan: revisions 2 to 4, committed at 72541da7, which armed the
    CONTRACT's freeze; both operator items answered 2026-09-25 (wider stops
    accepted; the feed-age gate goes to A6 of
    tasks/ai-prompt-refresh-2026-09-06.md at 60 s)
  - Step 0: D603 at 2f91dfe7 in main
  - on `geometry-floor`: 84ebeabb red, 3d691fbd 1b, 1f3bc9e7 red-2, 0867d921
    green, 2a29cf6d the H4 tolerance, 39d3f2b9 the guard. Full suite on the
    same tree `8568 passed, 1 skipped, 26 deselected`; ruff clean
NEXT: read `scratchpad\geo-mutants.txt` once its last line is the `== back at`
  line. Every mutant with named killers must read KILLED and E1 and E2 must
  read SURVIVED; a surprise is a finding to fix, not to record. Then Step 6
  (its checks, with the deviations in DECIDED H), the D603 row brought up to
  date with the branch's shas and the consequences in DECIDED I (which then
  move there), and `git worktree remove ..\booksmart-geo-verify`. Then the
  branch joins the second batch (rows 4, 5 and 6) for one review before its
  deploy.
TOOLS: PowerShell answered the three-part probe on 2026-09-22 and is the shell
  revisions 3 and 4 both ran on. Re-checked at the close of revision 4 on
  2026-09-23: `git rev-parse HEAD` returned
  ecb4f21f11863021b9dddf3660976fa1de565754, non-empty, so stdout is readable.
  HEAD has moved twice since revision 3 opened (e04f9ab1 -> 3136d050 ->
  ecb4f21f) and every move is docs, tasks or compose:
  `git diff --stat f1e86cc5 HEAD -- src tests` returns NOTHING at ecb4f21f, so
  every `file:line` citation in this plan still resolves at HEAD.
  Bash ran in revision 3 (same `git rev-parse` value as that round) but MANGLED
  a psql heredoc ("unexpected EOF while looking for matching `'`"), so every
  database query went through PowerShell with a single-quoted here-string
  (`$sql = @'...'@; $sql | docker compose ... psql`). Record that pattern: it is
  what works here. Revision 4 needed no database; its measurements are `python
  -c` runs under `$env:PYTHONPATH="src"`, and each one is pasted in M18.
  Revision 2 recorded both shells answering the probe, Bash via
  `bashprobe-geomplan-7q2w.txt` carrying the token `geomplan-7q2w-2026-09-22`.
DECIDED (revision 2, still standing):
  A. The noise unit stays the existing 15-minute ATR. No sigma60, no second
     estimator, no static tick table. The gap-tolerant fallback is REJECTED on
     P32: its marginal catch is 3 rows of 41.
  B. The floor becomes max(0.5 * ATR / tick, min_t1_ticks), so it never fails
     open, and _stop_candidates gains a min-size candidate appended only when a
     real candidate already exists. Raises the emission count (P23, P24).
DECIDED (revision 3, measured that round and written into the sections):
  C is WITHDRAWN. The re-anchor is a no-op on the live path: every one of the
     141 month-to-date signals came from the mech path, where entry is set from
     the same context price the geometry then reads, so the predicate can never
     be true in production (P39-P42). REVISION 2's deliverable 3 (the
     re-anchor), decision C, revision 2's Steps 1, 5, 6, 7 and 8, their tests
     and their mutants are all out. Re-open trigger is in decision C and in
     Step 0's row 3. ⚠️ Do not confuse that dropped item with the deliverable 3
     the CONTRACT carries NOW, which is revision 4's H4 tolerance: the number
     was reused, the subject is unrelated.
  D is CORRECTED, not withdrawn. Born-decided is 11 of 141, not 20 of 140: M7
     classified against a bar that had not closed yet (P17, P18). The cause is
     feed lag upstream of Python (P43-P46), so this plan does not act on it; it
     states what it is worth. The "-3.6 points" figure is withdrawn and
     re-derived as -2.1 points (P50), and its 1.00 win premise is REFUTED at
     5 of 8 (P51).
  F. Step 1 gains a THIRD red test. Nothing on disk pinned the `max` half of the
     raised floor (P54), and revision 2's mutant for it was aimed at a test that
     survives it (P58). This was found by working the mutant, not by reading.
     Revision 4 then takes Step 1 to FIVE red tests.
DECIDED (revision 4, measured this round and written into the sections):
  E is REVERSED. Revision 3 decided it the other way, and its text is kept here
     rather than deleted: "NO epsilon is added to H4. The reported float hazard
     does not exist: 30 * 0.1 is exactly 3.0 in IEEE-754 double, and an
     exhaustive sweep found 0 trips in 680,006 cases (P48, P49)." The threshold
     half of that is still true and was never the hazard, so P49 STANDS and is
     not marked refuted. The hazard is in `abs(entry - stop)` where entry and
     stop straddle 2048, 4096 or 8192, because the float spacing changes at a
     binade edge; revision 3's sweep never reached one, because it swept about
     300 points around the current price rather than the domain (P61, M15's
     correction, M18). H4 refuses a 30-tick GC stop at 4096.4 TODAY, before
     anything in this plan ships (P60), so this is a pre-existing latent defect
     at the seam P56 names, and deliverable 2 is what would start reaching it.
     So deliverable 3 adds `_EPS_TICKS = 1e-6` to `emission.py` and compares
     `risk < (min_t1_ticks - _EPS_TICKS) * tick`. A LOCAL constant rather than
     an import of `geometry._EPS`, because `emission.py` has no runtime
     `booksmart` import at all and that is a property worth keeping (P66); the
     MULTIPLY form rather than `risk / tick`, because `_geometry_fails` reaches
     this line with `tick == 0` and a division would raise there (P65).
     `_target_prices` gets NO matching tolerance (P64, Step 3d), and one word of
     the D548 comment above the floor is corrected, because the clamp DOES bind
     at the binade edge, by 4.5e-13 points, so "fires exactly when" is no longer
     true in the strict sense (Step 3c). The cross-module boundary test that
     decision E already called for still goes in, and gains an arm at a binade
     edge, which is where the seam can actually break (P55, P56).
DECIDED (implementation, 2026-09-27, mine; coding decisions):
  G. Step 5's list changes with the code. 5c becomes "drop the `any(...)`
     clause", since 2b's condition is no longer `out and` (defect 2). 5h is
     new: `any(...)` back to `out`, killed by C3's second half. Two mutants
     join at the orchestrator seam: A1, the H4 tick taken from
     `product.tick_size`, killed by wiring (8)
     (`test_h4_measures_the_floor_in_the_tick_the_ladder_was_built_with`),
     and A2, the re-decision skipped, killed by wiring (7)
     (`test_enforce_re_decides_the_geometry_the_re_tier_re_planned`). Two run
     and are recorded as EQUIVALENT, because no public seam can see them
     after D603: E1, the adapter's `min_t1_ticks` forced to 0 (defect 5;
     every stop geometry builds already clears the floor, so H4's floor is a
     backstop the orchestrator cannot reach), and E2, `achieved_r` replaced
     by the rung's own multiple (T1 is never floored, so every rung sits at
     its label). Every mutant runs over the eight test files the series
     touches, so a kill is seen at the seam and not only in its own file.
  H. Step 6's shape. The branch holds six commits on top of 2f91dfe7 (the
     D603 row), where the plan named four: red, 1b, red-2, green, H4, guard.
     1b is a fixture repair, not a prefactor: it moves test arranges and no
     code, every test it touches passes on both sides of it, so it measures
     no resilience and is offered as evidence of none. Red-2 is a second red
     because defects 3 and 4 changed what existing tests must assert. The red
     tests name the stop source by the literal "min_size" rather than
     `STOP_SOURCE_MIN_SIZE`: the green creates the constant, so an import
     would turn the red into a collection error, and the literal is also the
     value a persisted row carries.
  I. The consequences of D603, to move into the D603 row after Step 5:
     - With the locked params every LOW plan has `cap_exceeded=True`: the LOW
       cap (GC 5, ES 2, NQ 12 ticks) sits under min_t1_ticks (30, 10, 75), so
       the cap-first pass never finds a candidate, and the tier can no longer
       change which candidate is chosen.
     - T1 is never floored, so every ladder is 1R/2R/3R and `achieved_r`
       always equals the rung's multiple.
     - The sub-tick `continue` in `plan_trade_geometry` is redundant whenever
       min_t1_ticks is at least 1, which holds for all three products: the
       floor's `continue` under it is stricter. Pre-existing; not removed.
     - `stop_floor_ticks` has no reader; F6 counts a missing ATR through
       `atr_points` (D377).
     - `H4_RISK_UNDER_MIN_T1` cannot fire through the orchestrator, so H4's
       floor is a backstop for any other caller.
     - A value-area fade recipe stop under the minimum size is widened to it,
       where before D603 H4 gated it in enforce mode (D548). How often GC and
       NQ fade stops sit under the minimum size is not measured.
     - The adapter's `min_t1_ticks` pass-through is unpinned (E1 above).
OPEN: two items, both the operator's, neither a deliverable and neither blocking
  the implementer.
  1. NEW. An emission gate on bridge feed age. It is the only thing measured
     that would have caught the born-decided rows, and it lowers the emission
     count, which the standing constraint forbids this plan from doing on its
     own authority. Cost measured at both thresholds in Risks escalation 4 and
     in P47. Owner of the underlying problem: tasks/feed-lag-2026-09-22.md,
     D591-D594.
  2. Unchanged from revision 2: admitting healed bars into the ATR sources
     (#153, P34), and any config/profiles mode flip (P24, P25, P28).
NOT OPEN, and recorded so it is not reopened: the re-anchor. It is withdrawn on
  a mechanism, not deferred for time or budget.
```

## Premises

Every row is one claim with one label. Evidence is a command with its output or a
`file:line` read during this run, never a citation to another document.

| claim | label | evidence | when |
|---|---|---|---|
| P1. A volatility floor already exists on the live construction path: `ATR_STOP_FLOOR_MULTIPLE = 0.5` | mechanism | `src/booksmart/signals/geometry.py:46` | 2026-09-22 |
| P2. That floor is applied by DROPPING candidates, not by widening one | mechanism | `geometry.py:517-518`: `if floor_ticks is not None and risk_ticks < floor_ticks - _EPS: continue` | 2026-09-22 |
| P3. The floor FAILS OPEN when no ATR is available: `floor_ticks` stays `None` | mechanism | `geometry.py:501-504`: `floor_ticks: float \| None = None` then `if atr is not None and atr > 0:` | 2026-09-22 |
| P4. Whenever an ATR exists the ATR candidate clears the floor, so the floor cannot cost an emission in that case | mechanism | `ATR_STOP_MULTIPLE = 1.5` (`geometry.py:41`) against `ATR_STOP_FLOOR_MULTIPLE = 0.5` (`:46`); the candidate is built at `_stop_candidates` `geometry.py:432-436` | 2026-09-22 |
| P5. Targets are R-multiples of the ACTUAL stop distance, so widening a stop widens the targets in proportion | mechanism | `geometry.py:451-457` `_target_prices`: `distance = multiple * risk` | 2026-09-22 |
| P6. T1 is clamped up to `min_t1_ticks * tick` when 1R is shorter, and T2/T3 are then pushed out by at least 1R each | mechanism | `geometry.py:449`, `:454`, `:456` | 2026-09-22 |
| P7. `min_t1_ticks` is 30 (GC), 10 (ES), 75 (NQ); `tick` is 0.10, 0.25, 0.25 | mechanism | `construction.py:69/77`, `:83/91`, `:99/107` | 2026-09-22 |
| P8. The ATR provider is constructed with `sources=(SOURCE_LIVE,)`, so healed/history bars are excluded | mechanism | `src/booksmart/main.py:2547-2551`, filtered at `geometry.py:336-337` | 2026-09-22 |
| P9. The ATR needs 15 CONTIGUOUS 15-minute buckets, each with >= 12 minute bars | mechanism | `geometry.py:260` (`count=period + 1`), `_trailing_contiguous` `:206-212`, `ATR_MIN_BUCKET_BARS = 12` `:37` | 2026-09-22 |
| P10. Over 30 days, 17.1% of signal attempts carry no ATR (1,332 THIN, 46 STALE, 42 GAP, 2 NO_BARS against 6,897 with one) | measured | `psql ... "select coalesce(atr_reason,'(has ATR)'), count(*) ... where created_at >= now() - interval '30 days' group by 1"` -> `(has ATR) 6897 82.9 / THIN 1332 16.0 / STALE 46 0.6 / GAP 42 0.5 / NO_BARS 2 0.0` | 2026-09-22 |
| P11. ATR availability is ZERO in UTC hours 22, 23 and 00 across 1,014 attempts, and 12.0% in hour 01, recovering to 81.5% in hour 02 | measured | `psql ... "select extract(hour from created_at), count(*), count(atr_points) ... group by 1"` -> hr22 360/0, hr23 330/0, hr00 324/0, hr01 324/39, hr02 324/264 | 2026-09-22 |
| P12. (inference from P9 + P11, NOT inherited from P11's label) The nightly hole is the 21:00Z CME break breaking the contiguous run, after which 15 fresh buckets take 3h45m | mechanism | `geometry.py:206-212` refuses a run with any `cur.epoch - prev.epoch != step`; 15 buckets x 15 min = 3h45m, which places recovery at 01:45Z against the measured hr01 12% / hr02 81.5% step in P11 | 2026-09-22 |
| P13. On 2026-09-14 the ATR was absent for every ES and NQ signal in the window; GC's first ATR landed in the 20:00Z hour, 3h45m after the 16:35Z restart | measured | `psql ... "select instrument, date_trunc('hour',created_at), count(*), count(atr_points), string_agg(distinct atr_reason,',') ... 2026-09-14T16:00Z..09-15T02:00Z"` -> ESU6 and NQU6 `with_atr` 0 in every hour; GCZ6 20:00 hour `n 6, with_atr 3` | 2026-09-22 |
| P14. All 10 ES/NQ signals of 2026-09-14 carry `atr_points` NULL, `atr_reason` THIN and `stop_floor_ticks` NULL, so the floor failed open on every one | measured | `psql ... "select id, instrument, payload->>'atr_points', payload->>'atr_reason', payload->>'stop_floor_ticks' from booksmart_data.signals where generated_at >= '2026-09-14T16:35:00Z'"` -> ids 549-557, 559 all blank/THIN/blank | 2026-09-22 |
| P15. Month to date, 41 of the 140 emitted plans carrying mechanical geometry had the floor fail open (29.3%); 99 had it active | measured | `psql ... "select case when payload->>'stop_loss' is null then 'no mech geometry' when payload->>'atr_points' is null then 'geometry, floor FAILED OPEN' else 'geometry, floor active' end, count(*) ... generated_at >= '2026-09-01'"` -> 99 / 84 / 41 | 2026-09-22 |
| P16. On a counterfactual ATR rebuilt from the stored tape, the floor WOULD have bound on 31 of those 41 rows, and on 9 of the 10 ES/NQ rows | measured | the 41-row lateral query in Working notes M6; among ids 549-557/559 only 557 (risk 245 ticks) clears. ⚠️ An earlier run of this counterfactual, differently scoped on the bucket-source window, returned **32**; the cross-tab in M9 that the design actually rests on returns **31** (28 + 3). Both are reconstructions and the one-row difference is a boundary case; nothing below turns on which is right, because the decisive column is `min_t1 floor binds` | 2026-09-22 |
| P17. 11 of the 141 month-to-date plans were born decided against the last COMPLETED bar: 8 past T1, against 3 past stop | measured | the two-reference cross-tab in Working notes M11 -> `live/live 120, live/past T1 1, past T1/live 3, past T1/past T1 7, past stop/live 7, past stop/past stop 3`; ids 459 479 482 485 486 487 488 495 506 507 508. ⚠️ **Supersedes revision 2's P17, which read "20 of the 140" and "10 past stop and 10 past T1".** That count came from M7, whose reference bar had not closed at emission | 2026-09-22 |
| P18. M7's reference bar had not closed when the signal was emitted, so it was a look-ahead | mechanism | `minute_bars.timestamp` is the bar OPEN and M7 took the last bar with `timestamp <= generated_at`; on the decided rows `generated_at` is 0.1 to 1.1 s past that open, so the bar closed about 59 s after emission. The corrected predicate is `timestamp + 60 s <= generated_at` (M11) | 2026-09-22 |
| P18a. Born-decided IS a stale-price artifact, which is the exact reverse of what revision 2's P18 claimed | measured | Working notes M13: all 11 decided rows carry `bridge`/`feed_age_seconds` of 140 to 2,484 s and `db`/`tape_live_age_seconds` of 145 to 2,483 s in the two minutes to `generated_at`. ⚠️ **Revision 2's P18 read "Born-decided is not a stale-tape artifact" and "the reference bar is at most 0.7 minutes old".** The reference BAR was fresh; the PRICE in it was not, and bar age cannot see feed age | 2026-09-22 |
| P19. The tier cap is a PREFERENCE, not a filter: when no candidate serves the cap the plan is still returned | mechanism | `geometry.py:524-531`: `if chosen is None: chosen = viable[0]` | 2026-09-22 |
| P20. The volatility floor is the ONLY filter that can empty `viable` and make `plan_trade_geometry` return `None` | mechanism | `geometry.py:515-522`: the loop's two `continue`s are the sub-tick drop and the floor, then `if not viable: return None` | 2026-09-22 |
| P21. `cap_exceeded` gates nothing; it reaches a log line and the payload only | mechanism | `Grep "cap_exceeded" src` -> `geometry.py:112,131,534,543` (definition), `orchestrator.py:3964` (payload), `:3970` (log). No other reader | 2026-09-22 |
| P22. The emission gate refuses a signal outright when `risk < min_t1_ticks * tick` | mechanism | `emission.py:225-226`: `if risk < min_t1_ticks * tick: return "H4_RISK_UNDER_MIN_T1"` | 2026-09-22 |
| P23. That refusal fired 11 times month to date, every one on GC | measured | `psql ... "select split_part(instrument,':',1), failed_gate, count(*) from booksmart_data.signal_attempts where created_at >= '2026-09-01' and failed_gate like 'H4%' ... group by 1,2"` -> single row `GCZ6 \| H4_RISK_UNDER_MIN_T1 \| 11` | 2026-09-22 |
| P24. The same code was evaluated as failing on 28 attempts, so 17 further refusals are suppressed only because ES and NQ run in shadow | measured | same call, `select count(*) ... where decision_json::text like '%H4_RISK_UNDER_MIN_T1%'` -> `28` | 2026-09-22 |
| P25. `emission_decision` is `enforce` on GC and `shadow` on ES and NQ; `archetype_construction` is `shadow` on all three | mechanism | `config/profiles/gc.yaml:22-23`, `es-draft.yaml:25-26`, `nq-draft.yaml:25-26` | 2026-09-22 |
| P26. An entry-staleness gate already exists, with a per-product tolerance of 5 / 2 / 12 ticks | mechanism | `construction.py:1776-1778` `if live is None or abs(entry - live) > tolerance + 1e-9: return "H5_ENTRY_NOT_LIVE"`; tolerances at `:71`, `:85`, `:101` | 2026-09-22 |
| P27. It has never fired: zero attempts month to date carry the code anywhere in `decision_json` | measured | same call, `select count(*) ... like '%H5_ENTRY_NOT_LIVE%'` -> `0` | 2026-09-22 |
| P28. The LOW-tier construction row is not evaluated either: zero attempts carry `H11_LOW_STOP_TOO_WIDE` | measured | same call, `select count(*) ... like '%H11_LOW_STOP_TOO_WIDE%'` -> `0` | 2026-09-22 |
| P29. Where the printed ladder is proportional its no-edge T1 rate is 50%, invariant in the stop width (n = 102) | measured | ladder query in Working notes M8 -> `ladder proportional / floor active: n 91, mean_null_t1 50.4` and `/ floor failed open: n 11, mean_null_t1 50.2`, `mean_t1_in_r 0.99` on both | 2026-09-22 |
| P30. Where T1 is clamped AND the floor failed open, the printed ladder's no-edge T1 rate is 29.6% on average and 7.4% at worst, with T1 sitting at 3.64R (n = 30) | measured | same query -> `T1 CLAMPED / floor failed open: n 30, mean_null_t1_pct 29.6, worst_pct 7.4, mean_t1_in_r 3.64` | 2026-09-22 |
| P31. 30 of the 41 fail-open rows are exactly the rows whose risk is under `min_t1_ticks` | measured | cross-tab in Working notes M9 -> `clamped` appears only with `min_t1 floor binds`, 28 + 2 = 30; `proportional` only with `min_t1 floor clears`, 8 + 3 = 11 | 2026-09-22 |
| P32. **Reason for not building a fallback noise estimator.** Beyond a `min_t1_ticks` floor, a counterfactual ATR floor catches 3 further rows of the 41 (2.1% of the 140 emitted) | measured | same cross-tab -> the only row with `ATR floor would bind` and `min_t1 floor clears` is `proportional ... 3` | 2026-09-22 |
| P33. **Reason for not replacing the ATR with a static per-product tick floor.** The 15-minute ATR's p90 is 2.12x to 2.81x its p10 within a single contract over 30 days | measured | dispersion query in Working notes M5 -> `ESU6 3.59/5.95/10.09 spread 2.81`, `ESZ6 2.88/5.24/8.10 2.81`, `GCZ6 6.06/8.56/13.70 2.26`, `NQU6 25.25/36.84/62.62 2.48`, `NQZ6 22.36/30.88/47.46 2.12` | 2026-09-22 |
| P34. **Reason for not admitting healed bars into the ATR.** The live-only source list is a recorded decision (#153) carried in the constructor comment | mechanism | `src/booksmart/main.py:2547-2551`: `LIVE TAPE ONLY (#153): it is the one consumer whose output reaches a live stop` | 2026-09-22 |
| P35. A candidate placed at exactly `min_t1_ticks` clears a floor of `max(0.5 * atr / tick, min_t1_ticks)` whenever `0.5 * atr / tick <= min_t1_ticks`, and the existing `1.5 * atr` candidate clears it otherwise, so a non-empty candidate list cannot be emptied by the raised floor | mechanism | the floor test is `risk_ticks < floor_ticks - _EPS` (`geometry.py:517`), so equality survives; `ATR_STOP_MULTIPLE = 1.5` > `ATR_STOP_FLOOR_MULTIPLE = 0.5` (`:41`, `:46`) covers the other branch | 2026-09-22 |
| P36a. 84 of the 224 month-to-date signals carry no mechanical geometry at all, so `plan_trade_geometry` returning `None` is a live and common state that must not be disturbed | measured | the P15 query -> `no mech geometry 84` beside `geometry, floor active 99` and `geometry, floor FAILED OPEN 41` | 2026-09-22 |
| P36. The born-decided groups differ in size as well as in sign: against the completed bar, past-T1 rows sit 1.05R to 14.33R from entry and past-stop rows 1.36R to 2.94R | measured | Working notes M11, `drift_r` column, read per row rather than averaged. ⚠️ **Supersedes revision 2's P36** (`past stop 1.96`, `past T1 4.84`), which averaged M7's superseded 10-and-10 split | 2026-09-22 |
| P37. `_apply_mechanical_geometry` is idempotent and re-derives the whole plan from `context`, so it is safe to call twice | mechanism | `orchestrator.py:3889-3891` docstring: `Idempotent, re-deriving from context every time, so it is safe to re-run after a tier change that moves the cap under a placed stop`. ⚠️ Still true, but it no longer carries a deliverable: revision 3 withdrew the re-anchor (P42) | 2026-09-22 |
| P38. The live price a re-anchor would use is already read inside that method | mechanism | `orchestrator.py:3913`: `entry = bias_tracker.current_price_from_context(ctx)`, the same helper the emission path uses at `:1963`. ⚠️ Revision 2 read this as the re-anchor being cheap. Revision 3 reads it as the reason the re-anchor is a no-op: see P40 | 2026-09-22 |
| P39. Every signal-bearing attempt month to date came from the mech path; the LLM micro path produced none | measured | `psql ... "select micro_provider, micro_model, count(*) as attempts, count(signal_id) as with_signal_id from booksmart_data.signal_attempts where created_at >= '2026-09-01' group by 1,2"` -> `mech \| mech-directive-v1 \| 5585 \| 156` and `(null) \| (null) \| 244 \| 0`. So 156 of 156 signal-bearing attempts are `mech`, and the 244 null-provider attempts produced zero signals | 2026-09-22 |
| P40. On the mech path the re-anchor's "live" price IS the entry, by construction | mechanism | `orchestrator.py:3726` sets `signal["entry_price"] = bias_tracker.current_price_from_context(context)`; `:3728` then calls `self._apply_mechanical_geometry(signal, context)` on that same `context`; `:3913` inside that method reads `bias_tracker.current_price_from_context(ctx)`. Same helper, same context, so the same value | 2026-09-22 |
| P41. The branch is not dead code in principle: `_apply_mechanical_geometry` has four call sites and one is the LLM path, where entry comes from model text | mechanism | `Grep "_apply_mechanical_geometry" src` -> `orchestrator.py:1504`, `:1636`, `:3728`, `:3771`. `:3771` sits in `_parse_signal_response` directly after `:3770 self._extract_trade_plan(text, signal)` | 2026-09-22 |
| P42. **Reason for withdrawing the re-anchor (revision 2's deliverable 3).** On the only path that has produced a signal this month, its input equals its output, so it can never fire | mechanism | P40's three lines give the identity; P39's query bounds it to the live path. Re-open trigger: `self._mech_candidate_enabled` going false, or `brief_producer` becoming anything but `"mech"` at `orchestrator.py:1398`, either of which routes emission through `:1452` and `:3771` where entry is model text | 2026-09-22 |
| P43. All 11 born-decided rows were emitted while the bridge's own feed was 140 to 2,484 seconds stale | measured | Working notes M13, `bridge`/`feed_age_seconds`, max over `[generated_at - 2 min, generated_at]`, instrument = the product code | 2026-09-22 |
| P44. The fresh-feed control has no overlap with it: the six small-stop rows sit at 11 s or less on both age metrics and drift 0.00 to 0.25 points | measured | Working notes M13, rows 490, 528, 529, 550, 554, 577 | 2026-09-22 |
| P45. `feed`/`last_tick_age_seconds` is blind to this: it reads 0.0 to 2.5 s on every row, including the 2,484-second one | measured | Working notes M13, `tick_age_s` column across all 21 rows | 2026-09-22 |
| P46. The lateness is present at the bridge, which is upstream of Python | measured | Working notes M13: the late metric is `component='bridge'`, the C# sidecar's own feed age, and it is late on all 11 simultaneously with the db-side `tape_live_age_seconds` | 2026-09-22 |
| P47. A bridge-feed-age emission gate would suppress 32 of 141 signals at 60 s and 25 at 300 s | measured | Working notes M14 -> `suppressed_at_60 32, suppressed_at_300 25, decided_caught_60 11, decided_caught_300 10, live_lost_60 21, live_lost_300 15` | 2026-09-22 |
| ~~P48~~. **REFUTED in revision 4, and the decision it carried is reversed.** Superseded text, kept visible: *"**Reason for not adding an epsilon to `H4_RISK_UNDER_MIN_T1`.** The reported float hazard does not occur: `30 * 0.1` is exactly `3.0`, and an exhaustive two-decimal sweep trips H4 zero times"* | ~~measured~~ REFUTED | Both halves of the old evidence were true and neither was the hazard. `30 * 0.1` **is** exactly `3.0`; the loss is in `abs(entry - stop)`, not in the threshold. And the sweep was not exhaustive over the domain - see P61 for why. Replaced by P60 to P64 | 2026-09-22 |
| P49. Nothing can land in the floor's epsilon band either, because stop prices are on a 0.01 grid and the slack is 1e-6 ticks | mechanism | `geometry.py:85` `_EPS = 1e-6`; `geometry.py:508` `stop = round(raw_stop, 2)`, so the coarsest possible risk step is 0.01 points, which is 0.1 GC ticks and 0.04 ES/NQ ticks. ⚠️ **Stands, and revision 4 reads it the other way round.** Revision 3 cited it as a reason an epsilon would be inert; it is in fact the reason an epsilon is SAFE, since the coarsest real step is 100,000 times the slack | 2026-09-22 |
| P50. The 11 born-decided rows reach T1 at 63.6% against 36.4% for the other 130, so removing them costs 2.1 points of headline | measured | Working notes M12 -> whole book `54/140 = 38.6%`, excluding the eleven `47/129 = 36.4%` | 2026-09-22 |
| P51. "A plan born past T1 is a win already recorded" is REFUTED: it is 5 of 8, and 2 of the 3 plans born past their stop also recorded a T1 hit | measured | Working notes M12 -> `born past T1 \| 8 \| 8 \| 5 \| 3 \| 62.5` and `born past stop \| 3 \| 3 \| 2 \| 1 \| 66.7`. ⚠️ This is the input revision 2's decision D priced at 1.00 | 2026-09-22 |
| P52. Deliverables 1 and 2 cover five of the six fresh-feed small-stop rows; the sixth already clears both floors | measured | Working notes M16 -> 490, 528, 529, 550, 554 carry `atr_reason THIN`, a null `stop_floor_ticks` and risk of 21, 14, 13, 5.04 and 6 ticks against `min_t1_ticks` of 75, 75, 75, 10, 75; row 577 has an ATR, a 43.82-tick floor, 50 ticks of risk, and T1 already at 1.00R | 2026-09-22 |
| P53. **Reason the new `stop_source` value needs no downstream work.** Nothing branches on `stop_source`: it is written twice and compared against a fixed set nowhere, and the frontend does not read it at all | measured | `Grep "stop_source\|stopSource"` over `src` -> 5 hits (`orchestrator.py:3957` writes the payload key, `:3977` logs it, `geometry.py:51` comment, `:126` field declaration, `:538` assignment) and over `frontend/src` -> **0 hits** | 2026-09-22 |
| P54. Nothing on disk pins the `max` half of the raised floor, so Step 1 needs a third red test | measured | ran `plan_trade_geometry` at HEAD on the `_nq_floor_case` params with `atr_points=31.5` and a level at `entry - 17.0`: returns `stop_source 'structure'`, `floor_ticks 63.0`, stop 29553.0 (18.0 points). The floors are 15.75 and 18.75 points, so the case sits between them. Both of revision 2's red tests pass `atr_points=None`, where there is nothing to take a maximum against | 2026-09-22 |
| P55. The exact-boundary H4 case is ALREADY pinned for GC, so a second hand-written boundary test would be a duplicate | measured | `tests/signals/test_emission_decision.py:359` `test_h4_passes_when_risk_is_exactly_the_floor`, entry 4462.1 stop 4459.1 tick 0.10 min_t1 30; measured `repr(4462.1 - 4459.1) = 3.0` and `repr(30 * 0.1) = 3.0`, and `risk == m*t` is `True`. Its own docstring at `:363` calls itself "the arm that separates `<` from `<=`, and the only one that pins the threshold at all" | 2026-09-22 |
| P56. What is NOT pinned is the seam: that a stop `plan_trade_geometry` produces survives `_geometry_fails` | mechanism | the two modules compute the distance in different expressions (`geometry._away` then `round(raw_stop, 2)` at `:508`, against `abs(entry - stop)` at `emission.py:219`) and could not meet at the boundary before deliverable 2, because the geometry had no minimum-size candidate to produce one | 2026-09-22 |
| P57. Revision 2's mutant 9d named a test that does not exist | measured | `Grep "test_the_floor_prefers_the_atr_candidate"` over `tests` -> `Found 0 total occurrences across 0 files`. The real test asserting `stop_source == STOP_SOURCE_ATR` on a lone sub-floor level is `test_a_lone_sub_floor_level_falls_through_to_the_atr_stop` at `tests/signals/test_geometry_trade_plan.py:472`, asserting at `:485` | 2026-09-22 |
| P58. Revision 2's mutant 9b was aimed at a test that survives it | mechanism | `test_a_stop_inside_the_volatility_floor_loses_to_a_further_level` (`:453`) uses `far_level = entry - 40.0`, which is 40 points out and clears both the 15.75-point and the 18.75-point floor, so `max` and `min` return the same plan and `assert abs(entry - plan.stop_loss) >= _FLOOR * atr - 1e-6` holds either way | 2026-09-22 |
| P59. Two of revision 2's Step 2 narrative figures were wrong | measured | ran the case at HEAD: today's no-ATR NQ plan has stop 29569.0, risk **2.0** points (not "about 1.5"), and ladder `[29589.75, 29591.75, 29593.75]`, so T2 sits **20.75** points out (not "about 20.25"). `stop_buffer_ticks` for NQ is **4**, not 2. Neither error changes which assertion fails, only the prose beside it | 2026-09-22 |
| P60. **H4 refuses a minimum-size GC plan at a power-of-two binade edge, today, at HEAD.** A GC LONG at 4096.4 with a 30-tick stop gives `risk = 2.9999999999995453` against a floor of `3.0`, and `_geometry_fails` returns `H4_RISK_UNDER_MIN_T1` | measured | Working notes M18, through the shipped `construction._away`, `locked_construction_params("GC")` and `emission._geometry_fails`: `entry 4096.4 stop 4093.4 risk 2.9999999999995453 m*t 3.0 verdict 'H4_RISK_UNDER_MIN_T1'`, beside the control `entry 4462.1 stop 4459.1 risk 3.0 m*t 3.0 verdict None` | 2026-09-22 |
| P61. It is not one price: on GC's own 0.1 grid from 1500.0 to 9000.0 it trips **36** times, in six-price clusters at 2048, 4096, and 8192 on each side | measured | Working notes M18, both directions: `LONG [2048.2, 2048.7, 2049.2, 2049.7, 2050.2, 2050.7, 4096.4 ... 4098.9, 8192.3 ... 8194.8]`, `SHORT [2045.2 ... 2047.7, 4093.4 ... 4095.9, 8189.3 ... 8191.8]`. A second sweep on the 0.01 grid across 4090.00-4100.00 trips **144** of 2,002 cases | 2026-09-22 |
| P62. ES and NQ are immune, so this is a GC-only defect | measured | Working notes M18, each product on its own tick grid over its own plausible range: ES tick 0.25 min_t1 10 over 1500-9000 gives `0 trips of 60002 cases`, NQ tick 0.25 min_t1 75 over 5000-30000 gives `0 trips of 200002 cases`. Mechanism behind it: 0.25 is an exact binary fraction and 0.1 is not | 2026-09-22 |
| P63. **Reason the tolerance does not weaken the gate.** Under `risk < (min_t1_ticks - 1e-6) * tick`, all 36 trips pass and every genuine 29-tick stop is still refused | measured | Working notes M18, both sweeps re-run under the proposed comparison: `GC 0.1-grid 1500-9000, min-size stops still refused under the fix: 0 (was 36)` and `genuine 29-tick stops still refused under the fix: 150002 of 150002` | 2026-09-22 |
| P64. **Reason `geometry._target_prices` needs no matching tolerance.** Its clamp does take the floor at the binade edge, but the lift is 4.5e-13 points, which vanishes under the 2-dp rounding, so the emitted ladder is the 1R/2R/3R ladder to every decimal anyone can see | measured | Working notes M18, at entry 4096.4: `lift = 4.547473508864641e-13 points = 4.5e-12 ticks`, targets `(4099.4, 4102.4, 4105.4)`, R-multiples `1.0000000000001517`, `2.0000000000003033`, `3.0000000000004547`. Where the clamp genuinely binds it binds by whole ticks, far outside a 1e-6-tick slack, so D548's mislabelled-ladder case is untouched | 2026-09-22 |
| P65. The tolerance cannot make `_geometry_fails` raise, because it introduces no division | mechanism | the form is `(min_t1_ticks - _EPS_TICKS) * tick`, a multiply. At `tick == 0` it is `0.0` and `risk < 0.0` is `False`, which is exactly what `risk < 30 * 0.0` returns today, measured as `today False` and `fix False`. `emission.py:5` declares the module TOTAL, so a `risk / tick` form would have been a contract break at `tick == 0` | 2026-09-22 |
| P66. **Reason the constant is declared in `emission.py` rather than imported from `geometry.py`.** `emission.py` has no runtime import from any `booksmart` module at all | measured | `Read src/booksmart/signals/emission.py:1-40`: the import block is `dataclasses.dataclass`, `dataclasses.field`, `typing.TYPE_CHECKING`, and `ConstructionAssessment` from `.construction` under `TYPE_CHECKING` only. `geometry._EPS` is private, and importing it would be this file's first runtime coupling to another module | 2026-09-22 |

## Design decisions

This was a design round before it was a plan, so the reasoning comes first. Four
questions were asked; all four are answered on measurement, and two of the
answers contradict the work order's own framing.

### Where the evidence refutes the work order

The work order asks for "a floor on plan size in noise units". Two things about
that turned out to be wrong.

1. **A noise-unit floor already ships** (P1, P2) and it is not the binding
   constraint. On the 41 month-to-date plans where it failed open, the floor
   that would have caught 30 of them is a floor in **ticks**, not in noise
   units, and it is already written down as `min_t1_ticks` (P31). A second
   noise estimator would reach 3 further rows (P32).
2. **The defect is not that the plans are "too small to trade".** It is that a
   plan whose stop is under `min_t1_ticks` gets its T1 clamped, so the printed
   ladder is labelled 1R/2R/3R while T1 actually sits at 3.64R (P30). Those
   plans are priced at a 29.6% no-edge T1 rate against the 50% a proportional
   ladder gives (P29). They are not small. They are **mispriced**, and they are
   mispriced downward, which is a hit rate given away for nothing.

That second point is the one that matters for the 80% target. The week printed
43% T1. A proportional ladder is a 50% coin. Restoring proportionality on the
30 affected rows is worth about **+4.4 points of headline T1 rate** with no edge
whatever - `30/140 x (50.0 - 29.6)` - because it stops handicapping the ladder.
It is not edge. It is the removal of a self-inflicted loss, and it is the only
mechanical route to a better number in this whole item.

### A. Noise unit: keep the existing ATR and add nothing

**Decided: the noise unit stays the existing 15-minute ATR. No `sigma60`, no
second estimator, no static per-product tick table.**

`sigma60` exists only in the analysis script (W4) and would be a second,
differently calibrated notion of noise on the live path for no measured gain.
A static per-product tick floor is refuted outright: the ATR moves 2x to 2.5x
inside one contract over 30 days (P33), so any single number is either inert in
a busy regime or binding in a quiet one.

The interesting option was a gap-tolerant fallback estimator for the 17.1% of
attempts with no ATR (P10), whose cause is structural: the 21:00Z CME break
breaks the contiguous bucket run every night (P11, P12) and a cold series costs
3h45m after every restart (P13). **It is rejected on measurement.** Once the
floor is raised as in B, the fallback's whole marginal contribution is 3 rows of
41, which is 2.1% of the month's emitted plans (P32). That does not pay for a
new estimator, a calibration constant, and a second blind-window surface to
reason about later. Recorded as rejected, with its trigger: if the fail-open
share rises materially above the measured 29.3% (P15), or if a future window
shows the proportional-regime fail-open rows losing to noise, re-open it.

Widening the ATR's source list to admit healed bars would also fix the blind
window, and it is explicitly not mine to take (P34): it reverses the decision
behind #153, whose product is doctrine rather than code.

**Emission count: unchanged. Nothing here adds or removes a rejection.**

### B. The floor: raise it to `max(0.5 ATR, min_t1_ticks)` and give it a reachable candidate

**Decided, two halves that must ship together:**

- The floor becomes `max(ATR_STOP_FLOOR_MULTIPLE * atr / tick, min_t1_ticks)`.
  Because `min_t1_ticks` is a locked product constant (P7), **the floor stops
  failing open**: it always has a value, even with no ATR at all.
- `_stop_candidates` gains one last-resort candidate at exactly
  `min_t1_ticks` from entry, after the ATR one. It is built whether or not an
  ATR exists, **and it is appended only when the list already holds another
  candidate.**

The second half is what protects the emission count, and it is provable rather
than hoped for (P35). If `0.5 * atr / tick <= min_t1_ticks` the floor is
`min_t1_ticks` and the new candidate clears it by equality, which survives
because the test is a strict `<` against `floor - _EPS`. Otherwise the floor is
`0.5 * atr / tick` and the existing `1.5 * atr` candidate clears it. With no ATR
the floor is `min_t1_ticks` and the new candidate clears it again. There is no
fourth case, so a candidate list that was non-empty stays non-empty through the
floor, and the floor is the only filter that can empty it (P20).

**The "only when another candidate already exists" clause is load-bearing and is
not defensive coding.** Without it the change would manufacture geometry for the
84 month-to-date signals that carry none (P36a), inventing a stop at
`min_t1_ticks` with no structure, no recipe, and no ATR behind it. That is a
different and much larger change than the one asked for, it would put an
unanchored stop on a live trade, and it is not what "do not lower the emission
count" licenses. With the clause, the invariant is exactly the constraint:
**every plan that exists today still exists after the change, with a stop at
least as wide.** Nothing new is emitted.

**The interaction the caller flagged as the trap, traced.** Widening a stop does
*not* push the targets further away in R: `_target_prices` derives every rung
from the actual stop distance (P5), so the no-edge rate `s/(s+t)` is invariant
at 50/33/25, and the data agrees exactly - 50.4% and 50.2% across 102
proportional rows (P29). The single place proportionality breaks is the T1
clamp (P6), and there the effect runs the **opposite** way to the one feared:
the clamp makes T1 further away in R precisely when the stop is *too tight*, so
widening the stop moves the ladder back toward 1R and the null back **up**
toward 50% (P30). The trap is real but inverted, and this design is the fix for
it rather than a victim of it.

Two further interactions checked and clear. The tier cap cannot drop a candidate
(P19) and `cap_exceeded` gates nothing (P21), so raising the floor above the LOW
cap cannot cost an emission; the LOW-tier construction row that would notice is
not even evaluated today (P28). And `H4_RISK_UNDER_MIN_T1` becomes unreachable,
because geometry now guarantees its precondition.

**Emission count: this RAISES it.** The 11 GC signals that H4 refused month to
date (P23) are refused because the geometry handed the gate a plan the gate was
always going to reject; with the floor raised, the geometry hands it a plan that
passes. 17 further attempts are in the same state on ES and NQ and are currently
invisible only because those products run in shadow (P24, P25). Nothing in this
decision rejects a plan: the floor changes **which** stop is chosen, never
whether one exists.

### C. Re-anchoring: WITHDRAWN, because it cannot fire on the live path

**Decided in revision 3: do not build it. Revision 2's decision C, and the
deliverable, the two steps, the two tests and the two mutants that served it,
are all withdrawn.** This reverses a decision a previous revision recorded, so
the reasoning is set out in full rather than summarised.

Revision 2 proposed re-running `_apply_mechanical_geometry` with `entry` set to
the live price whenever the plan was already decided. The mechanics were real
enough - the method is idempotent (P37) and the live price is read inside it
(P38) - but nobody checked what that live price *is* at the moment the method
runs.

**It is the entry.** On the mech path `orchestrator.py:3726` sets
`signal["entry_price"] = bias_tracker.current_price_from_context(context)`, and
`:3728` immediately calls `_apply_mechanical_geometry(signal, context)` on that
same context, where `:3913` reads `bias_tracker.current_price_from_context(ctx)`
again. Same helper, same context, so the same number (P40). The re-anchor would
compare a price with itself, find no difference, and return. `reanchored` would
be `False` on every signal the system has ever sent.

**And the mech path is the only path that produces signals.** Month to date, all
156 signal-bearing attempts carry `micro_provider = 'mech'` and
`micro_model = 'mech-directive-v1'`; the LLM micro path produced zero (P39).
There is a second call site at `orchestrator.py:3771`, inside
`_parse_signal_response`, where the entry comes from `_extract_trade_plan`
reading the model's text, and there a re-anchor genuinely could fire (P41). That
path has not run this month, so the branch would be dead code carrying a live
risk, which is the worst of both.

🔑 **The tell that should have caught this in revision 2, and the lesson worth
carrying:** the two tests written for it (revision 2's Step 7) had to *arrange* a
signal whose `entry_price` was far from the context's live price. That state
cannot arise on the path the tests were standing in for. A test that has to
construct a state the production path never produces is evidence about the
production path, not just about the test.

**Re-open trigger**, so this is a decision and not a dead end: build the
re-anchor if `self._mech_candidate_enabled` goes false, or if `brief_producer`
becomes anything other than `"mech"` at `orchestrator.py:1398`. Either routes
emission through `:1452` and `:3771`, where entry is model text and can sit
anywhere. Re-run P39's query before concluding it has not happened.

**Emission count: unchanged, because nothing is built.**

### D. The born-decided split: real, worth 2.1 points, and NOT a geometry defect

**Decided: this plan does not act on born-decided plans at all. It records what
they are, what causes them, what they are worth to the headline, and who owns
them.** Revision 2 decided to re-anchor both groups and predicted a 3.6-point
fall in the headline T1 rate. Both halves are withdrawn: the mechanism by C, and
the arithmetic by the measurements below.

**First, the count was wrong, because the measurement looked into the future.**
M7 classified each plan against the last minute bar at or before `generated_at`.
`minute_bars.timestamp` is the bar OPEN, and on the decided rows `generated_at`
sits 0.1 to 1.1 seconds past it, so that bar did not close until roughly 59
seconds *after* the signal was sent (P18). Re-classified against the last bar
that had actually closed, the split is **11 of 141, being 8 past T1 and 3 past
stop** (P17), not 20 of 140 at 10 and 10. Seven of M7's ten "born past stop"
rows were stops that hit inside the first minute after emission - an ordinary
losing trade, not a plan that was dead on arrival.

**Second, the cause is feed lag and it sits upstream of Python.** All 11 were
emitted while the bridge's own `feed_age_seconds` ran 140 to 2,484 seconds, with
the database-side `tape_live_age_seconds` late by the same amount (P43, P46).
The control is in the same table and does not overlap: the six small-stop rows
with a fresh feed, 11 seconds or less, drifted 0.00 to 0.25 points (P44). So the
entry was not a chosen level the tape was nowhere near, which is what revision 2
concluded; it was a **stale price**, and the plan was built correctly around a
number that was already old when it arrived.

⚠️ **`feed`/`last_tick_age_seconds` reads 0.0 to 2.5 seconds on every one of
those rows, including the 2,484-second one** (P45). The metric whose name
promises to answer this question is blind to it, which is the known trap, and it
is why this looked like a geometry problem in the first place.

**Third, what they are worth, measured directly rather than modelled.** The 11
reach T1 at 63.6% against 36.4% for the other 130. Removing them takes the book
from 54 of 140 resolved (38.6%) to 47 of 129 (36.4%), a fall of **2.1 points**
(P50). Revision 2's `10/140 x (1.00 - 0.50)` = -3.6 points is withdrawn, and
both of its inputs were wrong: the count (10, now 8) and the win probability.

⚠️ **That second input is worth naming on its own, because it was an assumption
presented as a fact.** Revision 2 asserted that a plan born past T1 is a win
already recorded, and priced it at 1.00. Measured, it is **5 of 8**; and 2 of the
3 plans born past their *stop* went on to record a T1 hit as well (P51). Being
decided against a stale reference is not the same as having an outcome already
determined - the outcome tracker reads its own live tape, and the price comes
back often enough to matter at this sample size.

**So the honest forecast for the headline changes.** Decision B's repricing is
still worth about **+4.4 points**. Nothing in this plan withdraws the 2.1 points,
because nothing in this plan removes the born-decided rows. If the feed-lag work
at `tasks/feed-lag-2026-09-22.md` (D591 to D594) closes the lag, or if the
operator takes the feed-age gate in the OPEN item below, **then** the headline
loses about 2.1 points, and that fall is the removal of a measurement artifact
rather than a regression. Recording it here is the point: it must not be read as
decision B having failed.

**Emission count: unchanged. Nothing here is built, gated, or dropped.**

### E. The H4 tolerance: a latent defect deliverable 2 would have made live

Revision 3 decided the opposite and the reasoning behind it was refuted in
revision 4. The superseded decision is quoted in full in STATUS above, its
premise is quoted in full in P48, and the old sweep is quoted in full in M15.
None of it is deleted, because the way it was wrong is the reusable part.

**What is true.** `emission._geometry_fails` refuses a stop of exactly
`min_t1_ticks` whenever entry and stop straddle a power of two, because IEEE-754
spacing doubles there and the subtraction loses the last place. For GC that is
2048, 4096 and 8192; measured, it trips at 36 prices on GC's own 0.1 grid across
1500 to 9000, and at 144 of 2,002 cases on a 0.01 grid across a 10-point window
at 4096 (P60, P61). ES and NQ never trip it, because 0.25 is an exact binary
fraction (P62).

**Why it belongs to this plan rather than to a separate one.** It is latent
today: nothing in the geometry produces a stop of exactly `min_t1_ticks`, so
nothing reaches the comparison at that distance. Deliverable 2 produces exactly
such a stop, deliberately, as the last-resort candidate. **So deliverable 2 is
what makes the defect reachable**, and shipping the two apart means shipping a
known refusal into the live emission path and calling it out of scope. The
autonomous-fix rule sends a bug found while doing a task to that task; the
contract bounds it; this is inside the contract because the contract's first
anti-goal is the thing the defect breaks.

**The asymmetry that produced it, which is the part worth remembering.**
`geometry.py` measures in **ticks** and carries `_EPS = 1e-6` at `:85`, applied
at `:515` and `:517`. `emission.py` measures in **points** and carries nothing.
So the same stop is viable on one side of the seam and refused on the other, and
the two modules have never met at that boundary because the geometry could not
produce a minimum-size stop until now (P56). Deliverable 3 gives the gate the
same slack in the same units. It does not give `geometry._target_prices` a
matching one, because there the clamp's effect at the edge is 4.5e-13 points and
the 2-dp rounding swallows it whole (P64, and 3c says it in full).

**Emission count: RAISES it, or at worst holds it.** The change can only turn a
refusal into a pass, never the reverse: `(min_t1_ticks - 1e-6) * tick` is
strictly below `min_t1_ticks * tick` for any positive tick, so every plan that
clears H4 today still clears it. Measured on the other side too - all 36 GC
trips pass under the new form and all 150,002 genuine 29-tick stops are still
refused (P63). ⚠️ **Without it, deliverable 2 would LOWER the emission count at
those prices**, which is the one thing this plan may not do, and it would do so
invisibly: the plan is built, the geometry is happy, and the signal dies at a
gate whose reason code reads as a legitimate sub-floor refusal.

### What is deliberately NOT in this plan

- No change to `ATR_STOP_FLOOR_MULTIPLE` itself. 0.5 is a calibrated number
  (D324) and nothing measured here disputes it.
- No fallback noise estimator (A, P32), and no change to the ATR source list
  (P34).
- No profile flip. Moving ES or NQ to `emission_decision: enforce`, or any
  product to `archetype_construction: enforce`, would activate refusals that are
  inert today (P24, P28) and costs emissions. It is also a `config/` live
  bind-mount change, which is a deploy. Operator's call, out of scope.
- No breakeven-at-T1. Measured and rejected already; it scratches 10 of the 13
  T1-first rows.
- No re-pricing of the ladder multiples. `TARGET_R_MULTIPLES` stays `(1, 2, 3)`.
- **No re-anchoring, and no drift threshold or tolerance standing in for one.**
  Withdrawn in revision 3: the live price the re-anchor would read is the entry
  it would compare against (decision C, P40, P42). Nothing about born-decided
  plans is built, gated or measured on the live path by this plan.
- **No emission gate on feed age.** It is the right instrument for the
  born-decided rows (decision D, P43), it costs emissions by construction, and
  the standing constraint forbids this plan from spending any. It is written up
  as an OPEN item for the operator with its measured cost, under
  "Escalations that are the operator's" below.
- No change to `emission.py` beyond the one comparison in deliverable 3. In
  particular no change to `geometry._target_prices`, whose clamp is consistent
  with the tolerated H4 to within 4.5e-13 points, which the 2-dp rounding
  swallows (P64). ⚠️ **Revision 3 listed the H4 epsilon here as excluded; it is
  a deliverable now.** See decision E and P60 to P66.

## Steps

Written to the level the weaker of the two possible implementers needs, so
either can run it. **Every command below finishes in a few seconds**, well
inside the 30,000 ms ceiling that the tighter of the two harnesses enforces.
Nothing here runs the whole suite, `npm`, `npx`, `docker`, or a deploy; those
belong to the dispatching session.

In PowerShell set the path once per shell with `$env:PYTHONPATH="src"` and drop
the `PYTHONPATH=src` prefix from the commands.

Commit after every step. The order of the commits is part of the deliverable.

---

### Step 0 - allocate the decision number

**Change.** Open `docs/work-inventory.md`, grep it for the highest `**Dnnn**`,
take the next number, and append one row recording this work: the raised floor,
the minimum-size candidate, the H4 tolerance, and the **three** options rejected
on measurement, each with its re-open trigger.

The three rejections, because a reason for not doing work is as load-bearing as
the work and this row is where it lives:

1. **The fallback noise estimator** (P32). Re-open if the ATR-blind share of
   emitted signals rises past 17.1% or the raised floor's catch drops.
2. **The static per-product tick floor** (P33). Re-open if a product's ATR p90
   stops running 2x its p10 inside one contract.
3. **The re-anchor**, which revision 2 of this plan specified and revision 3
   withdrew (P39 to P42): the live price it would re-anchor to is the price the
   entry was already set from. Re-open if `_mech_candidate_enabled` goes false
   or `brief_producer` stops being `"mech"` at `orchestrator.py:1398`.
⚠️ **A fourth rejection stood here in revision 3 and is now a deliverable.** It
read "an epsilon on H4's `risk < min_t1_ticks * tick` (P48, P49), an exhaustive
sweep of the reachable domain trips it zero times". P48 is refuted: the sweep
covered about 300 points around the current price, not the domain, and H4
refuses a 30-tick GC stop at 4096.4 today (P60, P61). **The row must record the
H4 tolerance as a decision TAKEN**, with P60 to P66 behind it and this re-open
trigger: revisit if GC's `tick` stops being 0.1, or if `stop` stops being
rounded to 2 decimals at `geometry.py:508`.

⚠️ **Grep for the number; do not carry one in your head.** Commit `f1e86cc5`
logged D591 to D594 on 2026-09-22, so the next free number is at least D595 -
but a second session shares this working tree and allocates from the same
counter, so the highest row can move between your grep and your commit. Commit
the append path-scoped (`git commit --only docs/work-inventory.md`) immediately,
which shrinks the race to seconds.

Call that number **Dnnn** everywhere below. Every comment this plan asks you to
write cites it, which is why it is allocated first.

**verify:** `git log --oneline -1` shows the commit, and
`grep -c "Dnnn" docs/work-inventory.md` returns at least 1 (substituting your
real number).

---

### Step 1 - RED: the five tests that must fail

⚠️ **There is no prefactor step, and the absence is deliberate rather than an
omission.** Revision 2 opened with one - it wrapped the `plan_trade_geometry`
call in `orchestrator.py` in a local `_build(at_price)` closure - and that
existed for exactly one reason, which was to let the withdrawn re-anchor build a
second plan at a second price. With the re-anchor gone (decision C), nothing in
this plan has to move before the new behaviour fits, so there is nothing to
prefactor. Do not add the closure back; it would be an unused indirection, which
is what the design principles call a speculative abstraction.

The cost of losing it is that this plan measures nothing on the resilience axis.
That is the correct trade: a prefactor invented to create a resilience signal is
not a prefactor, it is a refactor nobody needed, and it would touch the live
emission path for no behaviour.

**Five tests, across two files.** Three go in
`tests/signals/test_geometry_trade_plan.py` and two in
`tests/signals/test_emission_decision.py`. Commit all five together as one red
commit; they are one behaviour seen from two modules.

**File 1:** `tests/signals/test_geometry_trade_plan.py`. Append all three tests
at the end of the file. Import `STOP_SOURCE_MIN_SIZE` at the top of the file
beside the other `STOP_SOURCE_*` imports (`STOP_SOURCE_ATR` and
`STOP_SOURCE_STRUCTURE` are already imported there; you need no others).

`_nq_floor_case()` already exists in this file at line 443 and returns
`(NQ params, 29571.0, 29570.0, 31.5)`. **Every number below was measured by
running the real functions at HEAD, not derived on paper.** NQ's tick is 0.25,
its `min_t1_ticks` is 75 and its `stop_buffer_ticks` is 4, so:

| quantity | value |
|---|---|
| minimum-size stop, `29571.0 - 75 * 0.25` | 29552.25, which is 18.75 points |
| volatility floor on this case, `0.5 * 31.5 / 0.25` | 63 ticks, which is 15.75 points |
| the raised floor, `max(63, 75)` | 75 ticks, which is 18.75 points |
| today's no-ATR plan (structure at 29570.0 less 4 ticks) | stop 29569.0, risk **2.0** points |
| today's no-ATR ladder | `[29589.75, 29591.75, 29593.75]`, so T1 is 18.75 out and T2 is **20.75** out against a 2.0-point risk |

```python
def test_the_floor_is_the_minimum_tradeable_size_when_no_atr():
    params, entry, near_level, _atr = _nq_floor_case()

    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="LOW",
        params=params,
        structural_levels=[near_level],
        atr_points=None,
    )

    assert plan is not None
    assert plan.floor_ticks == 75.0
    assert plan.stop_source == STOP_SOURCE_MIN_SIZE
    assert plan.stop_loss == 29552.25


def test_a_sub_minimum_stop_gets_a_proportional_ladder():
    params, entry, near_level, _atr = _nq_floor_case()

    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="LOW",
        params=params,
        structural_levels=[near_level],
        atr_points=None,
    )

    assert plan is not None
    risk = entry - plan.stop_loss
    assert plan.targets[0] - entry == pytest.approx(risk)
    assert plan.targets[1] - entry == pytest.approx(2 * risk)
    assert plan.targets[2] - entry == pytest.approx(3 * risk)


def test_the_minimum_size_outranks_a_level_that_only_clears_the_noise_floor():
    params, entry, _near, atr = _nq_floor_case()
    between = entry - 17.0

    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="LOW",
        params=params,
        structural_levels=[between],
        atr_points=atr,
    )

    assert plan is not None
    assert plan.floor_ticks == 75.0
    assert plan.stop_source == STOP_SOURCE_ATR
```

⚠️ **The third test is the one that pins the `max`, and it is the one this plan
nearly shipped without.** The other two both pass `atr_points=None`, so they
exercise only the half of decision B that gives the floor a value when there is
no ATR. Neither can tell `max` from `min`, because with no ATR there is nothing
to take a maximum against. The third supplies an ATR and a level that lands
**between** the two floors: `entry - 17.0` becomes a stop at 29553.0 once the
4-tick buffer is applied, which is 18.0 points out - above the 15.75-point
volatility floor and below the 18.75-point minimum size. Measured at HEAD, that
case today returns `stop_source = 'structure'`, `floor_ticks = 63.0` and an
18.0-point stop.

**File 2:** `tests/signals/test_emission_decision.py`. Append, and add these two
imports at the top of the file beside the existing
`from booksmart.signals.construction import ConstructionAssessment`:

```python
from booksmart.signals.construction import locked_construction_params
from booksmart.signals.geometry import plan_trade_geometry
```

```python
def test_h4_passes_at_a_binade_edge_where_risk_is_inexact():
    """GC at 4096.4: the 30-tick stop measures 2.9999999999995453, not 3.0.

    Float spacing doubles at each power of two, so a subtraction that
    straddles 4096 loses the last place. The gate must read that as the
    minimum size it is.
    """
    d = _d(
        _inp(
            sig_type="LONG",
            entry=4096.4,
            stop=4093.4,
            targets=[4099.4, 4102.4, 4105.4],
            live_price=4096.4,
            tick_size=0.10,
            min_t1_ticks=30,
        )
    )
    assert d.gates["H4"] == "PASS"


def test_a_minimum_size_plan_from_geometry_clears_the_h4_floor():
    """The two modules must agree at the boundary geometry now lands on."""
    params = locked_construction_params("GC")
    entry = 4096.4

    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="MEDIUM",
        params=params,
        structural_levels=[4096.0],
        atr_points=None,
    )

    assert plan is not None
    assert plan.stop_loss == 4093.4
    d = _d(
        _inp(
            sig_type="LONG",
            entry=entry,
            stop=plan.stop_loss,
            targets=list(plan.targets),
            live_price=entry,
            tick_size=params.tick,
            min_t1_ticks=params.min_t1_ticks,
        )
    )
    assert d.gates["H4"] == "PASS"
```

⚠️ **The seam test was NQ at 29571.0 in revision 3 and is GC at 4096.4 now.**
Revision 3 put it on NQ because NQ is where the measured small-stop rows are,
and it would have passed the moment deliverable 2 shipped, which made it a
weak pin: measured, ES and NQ never trip this at all (P62), because 0.25 is an
exact binary fraction and 0.1 is not. At GC's binade edge the same test fails
for **two** independent reasons today, and only both fixes together turn it
green. NQ's minimum-size stop is still pinned, directly, by the three tests in
file 1. **Do not put it back on NQ.**

⚠️ **The two tests here are not duplicates of each other, and neither is a
duplicate of `test_h4_passes_when_risk_is_exactly_the_floor` at
`tests/signals/test_emission_decision.py:359`.** That one is GC at 4462.1,
where `4462.1 - 4459.1` is exactly `3.0`, so it pins the threshold on the
**exact** side. The first test here is the same boundary on the **inexact**
side, in one module, with literals a reader can check. The second is the
**seam**: that a stop `plan_trade_geometry` actually produces survives
`_geometry_fails`. Nothing on disk pins the seam, because until deliverable 2
the geometry could not produce a minimum-size stop at all.

**The GC case, every number measured by running the real functions at HEAD.**
GC's `tick` is 0.1, `min_t1_ticks` 30 and `stop_buffer_ticks` 2.

| quantity | value |
|---|---|
| minimum-size stop, `round(4096.4 - 30 * 0.1, 2)` | 4093.4 |
| that stop's risk, `abs(4096.4 - 4093.4)` | **2.9999999999995453**, against a floor of `30 * 0.1 = 3.0` |
| the same stop in ticks, `risk / 0.1` | 29.999999999995453, which clears geometry's own `floor_ticks - _EPS` at `geometry.py:517` |
| today's plan from `[4096.0]` at tier MEDIUM | stop 4095.8 (structure, 2-tick buffer), `risk_ticks` 5.999999999994543, `floor_ticks` `None` |
| tier MEDIUM rather than LOW | GC's `low_risk_cap_ticks` is 5, so a 30-tick stop cannot serve the LOW cap; MEDIUM has no cap and keeps the test about the binade edge |

**The assertions that must fail, and the reason each fails.**

| test | assertion | why it fails today |
|---|---|---|
| `..._the_minimum_tradeable_size_when_no_atr` | `plan.floor_ticks == 75.0` | `floor_ticks` is `None`: the floor is computed only when an ATR exists (`geometry.py:498-504`) |
| `..._a_proportional_ladder` | `plan.targets[1] - entry == pytest.approx(2 * risk)` | the structural stop is 2.0 points, so `risk` is 2.0 and 2R is 4.0, while T2 sits **20.75** points out because `_target_prices` dragged it past the clamped T1 |
| `..._outranks_a_level_that_only_clears_the_noise_floor` | `plan.floor_ticks == 75.0` | it is `63.0`: the floor is `0.5 * atr / tick` alone, with no `max` against `min_t1_ticks`. `plan.stop_source == STOP_SOURCE_ATR` fails on the next line for the same reason, returning `'structure'` |
| `..._at_a_binade_edge_where_risk_is_inexact` | `d.gates["H4"] == "PASS"` | it is `"FAIL"`, `primary_reason == "H4_RISK_UNDER_MIN_T1"`, every other gate `PASS`. `2.9999999999995453 < 3.0` is `True`, and `emission.py:225` has no slack |
| `..._clears_the_h4_floor` | `plan.stop_loss == 4093.4` | it is `4095.8`: with no ATR the floor fails open, so the 6-tick structural stop is viable and there is no minimum-size candidate to beat it. Once deliverable 2 ships, `d.gates["H4"] == "PASS"` fails next, for the binade reason above |

**verify:** `PYTHONPATH=src python -m pytest tests/signals/test_geometry_trade_plan.py -q`
reports **exactly 3 failed** and the rest passed, then
`PYTHONPATH=src python -m pytest tests/signals/test_emission_decision.py -q`
reports **exactly 2 failed**. Commit this red state on its own, touching only
the two test files.

---

### Step 2 - GREEN: raise the floor and add the candidate

**Files:** `src/booksmart/signals/geometry.py` (2a to 2d) and
`src/booksmart/ai/orchestrator.py` (2e, one comment).

**2a. The new source label.** Find exactly:

```python
STOP_SOURCE_ATR = "atr"
```

Replace with exactly:

```python
STOP_SOURCE_ATR = "atr"
STOP_SOURCE_MIN_SIZE = "min_size"
```

**2b. The candidate.** Find exactly:

```python
    atr = _finite(atr_points)
    if atr is not None and atr > 0 and params.tick > 0:
        stop = _away(direction, entry, ATR_STOP_MULTIPLE * atr / params.tick, params.tick)
        if _beyond(direction, stop, entry):
            out.append((STOP_SOURCE_ATR, stop, None))

    return out
```

Replace with exactly:

```python
    atr = _finite(atr_points)
    if atr is not None and atr > 0 and params.tick > 0:
        stop = _away(direction, entry, ATR_STOP_MULTIPLE * atr / params.tick, params.tick)
        if _beyond(direction, stop, entry):
            out.append((STOP_SOURCE_ATR, stop, None))

    # Only when a real candidate already exists: this widens a plan to a
    # tradeable size, it never manufactures one out of nothing (Dnnn).
    if out and params.min_t1_ticks > 0 and params.tick > 0:
        stop = _away(direction, entry, float(params.min_t1_ticks), params.tick)
        if _beyond(direction, stop, entry):
            out.append((STOP_SOURCE_MIN_SIZE, stop, None))

    return out
```

**2c. The floor.** Find exactly:

```python
    # The volatility floor, in ticks, or ``None`` when no ATR is available. An
    # absent ATR is a data-quality state rather than a reason to stop emitting,
    # so the floor fails open and the pre-floor behaviour stands.
    atr = _finite(atr_points)
    floor_ticks: float | None = None
    if atr is not None and atr > 0:
        floor_ticks = ATR_STOP_FLOOR_MULTIPLE * atr / params.tick
```

Replace with exactly:

```python
    # The floor never fails open: its minimum-size half needs no market data,
    # so an absent ATR costs the noise half only (Dnnn).
    atr = _finite(atr_points)
    floor_ticks = float(params.min_t1_ticks)
    if atr is not None and atr > 0:
        floor_ticks = max(floor_ticks, ATR_STOP_FLOOR_MULTIPLE * atr / params.tick)
```

Then find exactly:

```python
        if floor_ticks is not None and risk_ticks < floor_ticks - _EPS:
            continue
```

Replace with exactly:

```python
        if risk_ticks < floor_ticks - _EPS:
            continue
```

**2d. The superseded test.** `test_the_floor_fails_open_when_no_atr_is_available`
at `tests/signals/test_geometry_trade_plan.py:508` now fails, and it **should**:
its name and its assertions state the contract this step deliberately replaces.
Delete that whole test function, including its docstring. This is a behaviour
change the test is correctly objecting to, not a change detector, and Step 1's
`test_the_floor_is_the_minimum_tradeable_size_when_no_atr` is its replacement.
Note the deletion in the commit body.

**2e. The comment 2c makes false.** This is the only line `orchestrator.py`
needs, and it is required rather than optional: the comment states the
fail-open behaviour as the reason for the guard beneath it, and 2c removes that
behaviour. Leaving it is exactly the stale-mechanism failure this repo keeps
paying for.

**File:** `src/booksmart/ai/orchestrator.py`, at `:3965-3966`, inside
`_apply_mechanical_geometry`. **Find exactly:**

```python
            # None here means the volatility floor failed open for want of an
            # ATR, which is the one case where a sub-noise stop can still ship.
```

**Replace with exactly:**

```python
            # Never None for an emitted plan now: the floor's minimum-size half
            # needs no ATR. The guard covers the dataclass default only (Dnnn).
```

⚠️ **Leave the `if plan.floor_ticks is not None` guard itself in place.**
`TradePlan.floor_ticks` still defaults to `None`, so the guard is still doing
work; only the explanation above it changed. Removing the guard is out of scope
and would be a second behaviour change riding on a comment fix.

**verify:**
`PYTHONPATH=src python -m pytest tests/signals/test_geometry_trade_plan.py -q`
is fully green. Then
`PYTHONPATH=src python -m pytest tests/signals/test_geometry_atr.py tests/ai/test_mechanical_geometry.py -q`
is green as well. Then
`PYTHONPATH=src python -m pytest tests/signals/test_emission_decision.py -q`
reports **exactly 2 failed**, and they are the two from Step 1:
`test_h4_passes_at_a_binade_edge_where_risk_is_inexact` and
`test_a_minimum_size_plan_from_geometry_clears_the_h4_floor`. Step 3 is what
turns those green.

⚠️ **That second file is still red on purpose after this step, and its
`plan.stop_loss == 4093.4` assertion must now PASS while the H4 one fails.**
If `plan.stop_loss` is anything other than 4093.4 here, the minimum-size
candidate is not being chosen and the problem is in 2b or 2c, not in H4.

⚠️ **Stop and report it if any other test in those files fails.** Do not adjust
an assertion to make it pass. A failure there means the change reached behaviour
this plan did not intend to touch.

---

### Step 3 - GREEN: H4 compares with the slack geometry already uses

**File:** `src/booksmart/signals/emission.py`. Two edits, both in it.

This is deliverable 3. It is a **pre-existing** defect, not one deliverable 2
creates: `_geometry_fails` has always refused a 30-tick GC stop whose entry and
stop straddle 2048, 4096 or 8192, because `abs(entry - stop)` there is
2.9999999999995453 rather than 3.0 (P60, P61). What deliverable 2 changes is
that the geometry now **produces** such a stop, so the latent defect becomes a
live refusal, and a refusal lowers the emission count.

**3a. The constant.** ⚠️ **This file has no module-level constant before its
first `@dataclass`**, so there is no constants block to join; the insertion
point is given as a find-and-replace instead. At `:21-26`, **find exactly:**

```python
if TYPE_CHECKING:
    from .construction import ConstructionAssessment


@dataclass(frozen=True)
class EmissionInputs:
```

**Replace with exactly:**

```python
if TYPE_CHECKING:
    from .construction import ConstructionAssessment

# Geometry keeps 1e-6 ticks of slack (geometry._EPS); H4 keeps the same, so a
# stop geometry built at exactly min_t1_ticks is not refused here (Dnnn).
_EPS_TICKS = 1e-6


@dataclass(frozen=True)
class EmissionInputs:
```

⚠️ **Declare it here rather than importing `geometry._EPS`.** Measured: this
module has **no runtime import from any `booksmart` module at all** - its
imports are `dataclass`, `field`, `TYPE_CHECKING`, and `ConstructionAssessment`
under `TYPE_CHECKING` only (P66). Its own docstring calls it PURE. Importing a
private name from `geometry` would be this file's first runtime coupling, and
would buy nothing a shared value and a comment do not.

**3b. The comparison.** In `_geometry_fails`, **find exactly:**

```python
        if risk < min_t1_ticks * tick:
            return "H4_RISK_UNDER_MIN_T1"
```

**Replace with exactly:**

```python
        if risk < (min_t1_ticks - _EPS_TICKS) * tick:
            return "H4_RISK_UNDER_MIN_T1"
```

⚠️ **Multiply, never divide.** `risk / tick < min_t1_ticks - _EPS_TICKS` reads
more naturally and is wrong here: `_geometry_fails` reaches this line with
`tick == 0` (the guard above it is `risk < tick`, which is `False` when both are
0), and the module's docstring declares it TOTAL, so a `ZeroDivisionError` would
break its contract. The form above returns `0.0` at `tick == 0` and behaves
exactly as today (P65).

⚠️ **Change nothing else in this file except the one word in 3c.** Not the
directional check, not `risk < tick`, not the monotonicity loop, and nothing
about the D548 comment beyond that word.

**3c. One word in the D548 comment, at `emission.py:222`.** **Find exactly:**

```python
    # Fires exactly when geometry._target_prices took its max against this same
```

**Replace with exactly:**

```python
    # Fires when geometry._target_prices took its max against this same
```

That is the whole edit: the other two lines of the block stand verbatim. The
word has to go because after 3b it is false by 4.5e-13 points - there is now a
band where `_target_prices` took its max and H4 does not fire (3d measures it).
Everything the comment says about D548 is unchanged, and the slack itself is
explained at its own constant in 3a, so nothing is lost by dropping the word.
Leaving it is the stale-mechanism failure Step 2e exists to avoid, one file
over: a future reader hitting the binade case would find a comment asserting an
exact correspondence and conclude the tolerance is a bug.

**3d. Leave `geometry._target_prices` alone.** Its clamp does take the floor at
the binade edge, so the D548 correspondence the comment describes is broken
there in the strict sense. Measured, the break is 4.5e-13 points: at entry
4096.4 the clamp lifts T1 from 2.9999999999995453 to 3.0, and the emitted ladder
is `(4099.4, 4102.4, 4105.4)`, which is 1.0000000000001517R, 2.0000000000003033R
and 3.0000000000004547R. Every one of those rounds to the exact 1R/2R/3R price.
Where the clamp genuinely binds - the case D548 exists for, a ladder labelled NR
while sitting far further out - it binds by whole ticks, which no 1e-6-tick
slack can reach. So a matching tolerance in `_target_prices` would change no
emitted price and would widen the blast radius into the ladder. It is not built
(P64).

**3e. The guard on the gate's lower side.** Append to
`tests/signals/test_emission_decision.py`:

```python
def test_h4_still_refuses_a_stop_one_tick_under_the_floor():
    """The tolerance is 1e-6 ticks, so 29 ticks is still under the floor."""
    d = _d(
        _inp(
            sig_type="LONG",
            entry=4462.1,
            stop=4459.2,
            targets=[4465.1, 4468.1, 4471.1],
            live_price=4462.1,
            tick_size=0.10,
            min_t1_ticks=30,
        )
    )
    assert d.gates["H4"] == "FAIL"
    assert d.primary_reason == "H4_RISK_UNDER_MIN_T1"
```

Green on arrival, like Step 4's guard, and written with the code for the same
reason: it pins behaviour the change must NOT alter. Measured, `4462.1 - 4459.2`
is 2.9000000000005457 against a floor of 3.0, and the nearest existing
sub-floor arm is `test_h4_rejects_a_ladder_the_min_t1_floor_lifted_off_1r` at
`:337`, which is **3 ticks** against a 30-tick floor. Without this test
`_EPS_TICKS` could be widened to anything below 27 ticks and no test in the file
would notice. It is the test that kills mutant 5g.

**3f. One docstring this change makes false.** At
`tests/signals/test_emission_decision.py:362-363`, inside
`test_h4_passes_when_risk_is_exactly_the_floor`. **Find exactly:**

```python
    T1 is a true 1R, so there is nothing to reject. This is the arm that
    separates `<` from `<=`, and the only one that pins the threshold at all.
```

**Replace with exactly:**

```python
    T1 is a true 1R, so there is nothing to reject. It pins the exact side of
    the boundary; the inexact side is the binade test below (Dnnn).
```

⚠️ **The sentence it replaces stops being true at 3b, and that is worth
understanding rather than just applying.** Once the threshold is
`(30 - 1e-6) * 0.1 = 2.9999999`, **no input separates `<` from `<=`**: a risk
equal to the threshold to the bit cannot be produced by any price on a 0.01
grid. Measured, with the tolerance in place both `<` and `<=` return PASS on
this test's own 3.0. So `<`-to-`<=` becomes an **equivalent mutant**, unkillable
by construction rather than merely unkilled, which is why Step 5 replaces it
instead of keeping it as a survivor to explain. The test keeps its value and its
assertions; only the claim in its docstring moves.

**verify:**
`PYTHONPATH=src python -m pytest tests/signals/test_emission_decision.py -q`
is fully green, including
`test_h4_passes_when_risk_is_exactly_the_floor` at `:359`, whose assertions
must not move. Then
`PYTHONPATH=src python -m pytest tests/signals/test_geometry_trade_plan.py tests/ai/test_mechanical_geometry.py -q`
is green.

---

### Step 4 - GREEN: the guard that pins the "only when one exists" clause

**File:** `tests/signals/test_geometry_trade_plan.py`. Append:

```python
def test_no_candidate_and_no_atr_still_yields_no_plan():
    """The minimum-size candidate widens a plan; it never invents one."""
    params, entry, _near, _atr = _nq_floor_case()

    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="LOW",
        params=params,
        structural_levels=[],
        recipe_stops=[],
        atr_points=None,
    )

    assert plan is None
```

This one is green on arrival and is written with the code rather than before it,
because it pins behaviour the change must NOT alter: the standing constraint
says no deliverable may add a path that returns `None`, and this is the arm that
would catch it if the minimum-size candidate started manufacturing geometry out
of nothing. It is the test that kills mutant 5c.

**verify:**
`PYTHONPATH=src python -m pytest tests/signals/test_geometry_trade_plan.py -q`
is green.

---

### Step 5 - the mutation pass

Apply each mutant, run the named command, confirm the named test is what fails,
then revert it. Report the result of all seven. A mutant that survives is a
finding to report, not something to patch around.

Every mutant below is aimed at the seam a caller observes - the returned plan,
or the emission decision - rather than at the line a test names.

| # | Mutant | File | Test that must fail | Command |
|---|---|---|---|---|
| 5a | `floor_ticks = float(params.min_t1_ticks)` becomes `floor_ticks = 0.0` | `geometry.py` | `test_the_floor_is_the_minimum_tradeable_size_when_no_atr` | `PYTHONPATH=src python -m pytest tests/signals/test_geometry_trade_plan.py -q` |
| 5b | `max(floor_ticks, ...)` becomes `min(floor_ticks, ...)` | `geometry.py` | `test_the_minimum_size_outranks_a_level_that_only_clears_the_noise_floor` | same |
| 5c | `if out and params.min_t1_ticks > 0` becomes `if params.min_t1_ticks > 0` | `geometry.py` | `test_no_candidate_and_no_atr_still_yields_no_plan` | same |
| 5d | the `STOP_SOURCE_MIN_SIZE` append moves ABOVE the ATR append | `geometry.py` | `test_a_lone_sub_floor_level_falls_through_to_the_atr_stop` (the existing test at `:472`, asserting `stop_source == STOP_SOURCE_ATR` at `:485`) | same |
| 5e | `(min_t1_ticks - _EPS_TICKS)` becomes `(min_t1_ticks + _EPS_TICKS)` | `emission.py` | `test_h4_passes_when_risk_is_exactly_the_floor` (the existing test at `:359`). The new binade test dies with it | `PYTHONPATH=src python -m pytest tests/signals/test_emission_decision.py -q` |
| 5f | the tolerance is REMOVED: back to `risk < min_t1_ticks * tick` | `emission.py` | `test_h4_passes_at_a_binade_edge_where_risk_is_inexact`, and `test_a_minimum_size_plan_from_geometry_clears_the_h4_floor` with it | same |
| 5g | `_EPS_TICKS = 1e-6` becomes `_EPS_TICKS = 1.0` | `emission.py` | `test_h4_still_refuses_a_stop_one_tick_under_the_floor` (Step 3e) | same |

⚠️ **5b is the mutant that found a hole in this plan while it was being
written, so do not weaken it.** Revision 2 aimed it at
`test_a_stop_inside_the_volatility_floor_loses_to_a_further_level`, and that
test **survives** it: its far level is 40 points out, which clears both floors,
so the assertion reads the same either way. Working the mutant is what showed
that nothing tested the `max` at all, and Step 1's third test exists because of
it. If 5b survives against the new test, something is wrong with the test and
not with the mutant.

⚠️ **5d may survive, and revision 2 named a test that does not exist.** It said
`test_the_floor_prefers_the_atr_candidate`; `grep` returns nothing for that name
anywhere under `tests/`. The real candidate is `:472`. If it survives, the
priority order is unpinned, and the fix is an explicit assertion that an
ATR-backed plan whose ATR candidate clears the floor reports
`stop_source == STOP_SOURCE_ATR` and not `STOP_SOURCE_MIN_SIZE`. Report it
either way.

⚠️ **5e was `<`-to-`<=` in revision 3 and that mutant is now EQUIVALENT, which
is why it changed rather than moved.** Measured under the shipped tolerance:
`3.0 <= 2.9999999` is `False` and `3.0 < 2.9999999` is `False`, so both
operators return PASS on the `:359` arm, and no price on a 0.01 grid can land
exactly on the threshold to separate them. An equivalent mutant surviving proves
nothing about the tests, so it is replaced by the **sign flip**, which is the
realistic way to get this line wrong and is the direction that costs emissions:
`+` tightens the gate by 1e-6 ticks, which pushes the exact 3.0 case back to
FAIL. Both `:359` and the new binade test kill it.

⚠️ **5f and 5g are the pair that keeps deliverable 3 honest, in both
directions.** 5f asks whether the tolerance is load-bearing: remove it and the
two Step 1 emission tests must go red together. 5g asks whether it is too
loose. **The exact value 1.0 is not arbitrary and must not be rounded:**
measured, `29 * 0.1` is 2.9000000000000004 while the real 29-tick risk at entry
4462.1 is 2.9000000000005457, so `_EPS_TICKS = 1.0` does flip that case to PASS
by a hair, and anything smaller does not. Without Step 3e's guard, 5g would
survive at every value below **27 ticks**, since the nearest sub-floor arm on
disk is 3 ticks against a 30-tick floor. That is the finding Step 3e exists to
close, and it is why the plan does not rely on the existing file to bound the
constant.

---

### Step 6 - the close

**verify, in this order:**

1. `python -m ruff check --no-cache src/booksmart/signals/geometry.py src/booksmart/signals/emission.py src/booksmart/ai/orchestrator.py tests/signals/test_geometry_trade_plan.py tests/signals/test_emission_decision.py`
   prints `All checks passed!`. **The `--no-cache` is load-bearing**: the cache
   is keyed on mtime, so without it a file nobody has touched keeps returning
   whatever verdict was written for it, and this gate's pass is empty output.
2. `PYTHONPATH=src python -m pytest tests/signals/test_geometry_trade_plan.py tests/signals/test_geometry_atr.py tests/signals/test_emission_decision.py tests/ai/test_mechanical_geometry.py -q`
   is green. `tests/ai/test_mechanical_geometry.py` is in the list as a
   regression check on the one comment Step 2e changed, not because it gained a
   test.
3. `git log --oneline -6` shows five commits in this order: the `Dnnn` row, the
   red, the geometry green, the H4 green, the guard. **There is no prefactor
   commit** and Step 1 explains why; do not add one to make the history look
   like the usual shape.
4. Report which of the seven mutants in Step 5 were killed and which survived,
   by number. A survivor is a finding, not a failure of the step.

Then **stop and report**. Do not run the whole suite, do not deploy, and do not
touch `config/`. The dispatching session runs
`PYTHONPATH=src python -m pytest tests -q` and the full ruff sweep, because both
run past the harness command ceiling.

## Risks / escalation

### This plan touches a high-risk surface

⚠️ **`plan_trade_geometry` is the sole writer of the stop and targets on every
directional signal that reaches a trader, and this plan changes what it
returns.** Every emitted GC, ES and NQ signal goes through the two functions
Step 2 edits. That is the live emission path, and it is the reason this plan
spends as long as it does proving the emission-count invariant rather than
asserting it.

⚠️ **Revision 4 adds a second live-path surface, and it is a GATE rather than a
producer: `emission._geometry_fails` decides whether a signal is emitted at
all.** Step 3 edits one comparison in it. The direction of the change is the
safe one - the threshold moves 1e-6 of a tick **looser**, so no plan that passes
today can start failing - and that is provable from the expression rather than
from a sample: `(min_t1_ticks - 1e-6) * tick < min_t1_ticks * tick` for every
positive tick. It was also measured in both directions (P63). **But read the
direction carefully: a gate edit that went the other way would silently delete
signals**, and nothing downstream of H4 would report that anything was lost,
because a gated attempt writes no signal row. That is why Step 3 carries the
sign-flip mutant (5e) and the lower-side guard (Step 3e) rather than one test.

It is high risk for one more reason worth stating plainly: **the change makes
stops wider.** A wider stop is a larger loss when it is hit. The argument that
this is nonetheless right is decision B - the plans in question are currently
priced at a 29.6% no-edge T1 rate (P30) because their ladder is clamped, so they
combine a small loss with a badly priced win, and the fix trades a larger loss
for a proportional ladder. The R-multiple does not change; the currency amount
per R does. The dispatching session should put that sentence in front of the
operator before this ships, because it is a risk-appetite fact and not a coding
one.

**Put and answered 2026-09-25: accepted.** The operator went with my
recommendation (D298, `tasks/operator-rulings.md`). Size from the stop so that
a loss stays 1R; at a fixed size, each loss is larger.

What it does **not** touch: no schema migration, no concurrency, no purge or
rewrite of stored data, no `config/` or `skills/` bind mount, no `.env`, and no
deploy. The `signals` payload gains no new key; its existing `stop_source` gains
one new value, `min_size`. `payload` is JSONB, so no migration is involved.
**A new `stop_source` value is safe, and that was checked rather than assumed.**
`stop_source` occurs five times in `src` and zero times in `frontend/src`
(P53). Two of the five write it (`orchestrator.py:3957` onto the payload,
`:3977` into a log), and three are the declaration and the assignment inside
`geometry.py`. **Nothing compares it against a fixed set, and nothing branches
on it**, so `min_size` cannot fall through an unhandled case. Re-run
`grep -rn "stop_source\|stopSource" src frontend/src` before Step 2 anyway; it
costs seconds, HEAD moves, and a wrong answer here ships to a trader.

### What can force a hard stop during implementation

| Trigger | Why it stops the work | What to do |
|---|---|---|
| A test outside the four named files fails after Step 2 | The change reached behaviour this plan did not intend to touch | Stop and report. Do not adjust the assertion |
| Mutant 5b survives | The `max` in the floor is unpinned, which is half of deliverable 1. Step 5 explains why this mutant is the sharp one | Stop and report the test output. Do not weaken the mutant |
| Mutant 5d survives | The priority order of the candidate ladder is unpinned | Add the assertion named in Step 5 and report that it was needed |
| Mutant 5e survives | The sign of the tolerance is unpinned, so a tightening of the gate would ship unnoticed. That direction deletes signals | Stop and report |
| Mutant 5f survives | The tolerance is not load-bearing, which contradicts P60. Either the Step 1 emission tests are not running or the binade case is not what this plan measured | Stop and report the two tests' output, do not remove the tolerance |
| Mutant 5g survives | Nothing bounds `_EPS_TICKS` from below, so it could be widened later without any test objecting | Stop and report. Do not widen the constant to make a point; the finding is about the guard |
| Step 3b's comparison is not found verbatim in `emission.py` | The file has moved since this plan was written. The line is `:225-226` at commit `3136d050` | Stop and report the surrounding lines rather than guessing |
| `plan_trade_geometry` returns `None` in a case where it previously returned a plan | The emission-count invariant is broken, which is the plan's one absolute anti-goal | Stop immediately and report. This is the failure this whole design is built to make impossible |
| Step 2e's comment text is not found verbatim | `orchestrator.py` has moved since this plan was written. The comment is at `:3965-3966` at commit `3136d050` | Stop and report the surrounding lines rather than guessing at the right place |

### Escalations that are the operator's, not the implementer's and not mine

1. **Admitting healed bars into the ATR source list (#153).** It would close the
   nightly and post-restart blind windows directly, and it reverses a recorded
   decision whose product is doctrine (P34). Out of scope here, named so it is
   not rediscovered as a bright idea mid-implementation.
2. **Any profile mode flip.** Moving ES or NQ to `emission_decision: enforce`
   would activate 17 currently suppressed H4 refusals (P24); moving any product
   to `archetype_construction: enforce` would activate the entry-staleness gate
   and the LOW-tier construction row, neither of which has ever fired (P27,
   P28). Both cost emissions, and both are edits to a live bind mount, which is
   a deploy with nothing in front of it.
3. **The headline hit rate moves for one reason from this plan and a second
   reason from work this plan does not do.** From here, about **+4.4 points**
   from the repriced ladder, and nothing else. The born-decided rows are worth a
   further **-2.1 points** (P50), but only when something removes them, which
   this plan deliberately does not do - see item 4 and decision D. ⚠️ Revision 2
   of this plan predicted **-3.6 points** and netted the two together; that
   figure is withdrawn and both of its inputs were wrong (P17, P51). If a
   post-ship reading is compared against the revision 2 number it will look like
   an overshoot when it is not.
4. **An emission gate on bridge feed age. This is the new item, and it is the
   one that actually fixes the born-decided rows.** All 11 were emitted while
   `component='bridge'`, `metric_name='feed_age_seconds'` ran between 140 and
   2,484 seconds, against 11 seconds or less on the fresh-feed control (P43,
   P44). The price was already stale upstream of Python, so no in-process
   change - including the re-anchor revision 2 proposed - can see it.

   **It is the operator's and not mine because it lowers the emission count,
   which the standing constraint on this work forbids me from trading away.**
   Measured over the 141 month-to-date signals (P47):

   | threshold | signals suppressed | of the 11 born-decided, caught | live signals lost |
   |---|---|---|---|
   | 60 s | 32 of 141 (22.7%) | 11 of 11 | 21 |
   | 300 s | 25 of 141 (17.7%) | 10 of 11 | 15 |

   Neither is cheap. 60 s catches all 11 and costs 21 signals that were fine;
   300 s costs 15 and still lets one through. The owner of the underlying
   problem is `tasks/feed-lag-2026-09-22.md` (D591 to D594), and closing the lag
   there removes the need for a gate at all, which is why this is written as an
   item for the operator rather than as a recommendation to gate.

   **Decided 2026-09-25: 60 s**, the operator going with my recommendation
   (D298). It is planned as A6 of `tasks/ai-prompt-refresh-2026-09-06.md`, not
   here.

### The measurement that would falsify this plan

Decision B rests on the claim that the 30 clamped fail-open rows are mispriced
rather than merely small. The query that would refute it is the one in Working
notes M8: if the `T1 CLAMPED / floor failed open` cell had come back at 50%
rather than 29.6%, the ladder would already have been proportional and the whole
repricing argument would collapse, leaving only the risk argument, which the
diagnosis itself says does not create edge. It came back at 29.6% with a 7.4%
worst case, so the argument stands - but that is the number to re-run after the
change, and it should read 50% on every row.

## Working notes

Carried forward from revision 1 (the dead leg). **These are HYPOTHESES with a head
start, not findings.** Each is re-verified below under "Re-verification at HEAD"
before any decision is built on it.

- **W1. A volatility floor ALREADY EXISTS on the live path.**
  `src/booksmart/signals/geometry.py:46` is
  `ATR_STOP_FLOOR_MULTIPLE = 0.5`, applied at `:517`
  (`if floor_ticks is not None and risk_ticks < floor_ticks - _EPS: continue`).
  The unit is ATR (14 true ranges over 15-minute buckets, `:32-33`), not
  `sigma60`. **So half of work-order item 3 is already shipped.** The open
  question is why it did not bind on the ES/NQ rows.
- **W2. The floor FAILS OPEN when the ATR is absent.**
  `geometry.py:501-504`: `floor_ticks` stays `None` unless a finite positive
  `atr_points` arrives. Pinned by
  `tests/signals/test_geometry_trade_plan.py:508`
  (`test_the_floor_fails_open_when_no_atr_is_available`). This is the leading
  candidate mechanism for the 0.02-0.26 sigma60 ES/NQ stops, and it must be
  MEASURED against the rows before it is built on.
- **W3. The floor does not cost an emission, by construction.**
  `geometry.py:476-479` docstring, and `_stop_candidates` `:432-436`: the ATR
  candidate is `ATR_STOP_MULTIPLE = 1.5` ATRs from entry and
  `ATR_STOP_FLOOR_MULTIPLE = 0.5 < 1.5`, so whenever an ATR exists the ATR
  candidate clears the floor. Pinned by
  `tests/signals/test_geometry_trade_plan.py:528`. This is the property the
  emission-count constraint needs and it is already load-bearing.
- **W4. `sigma60` exists ONLY in the analysis scripts.**
  `tasks/signal-diagnosis-2026-09-20/decompose.py:99-112`: stdev of
  minute-to-minute closes over a 240-minute lookback (`:51`), needing at least
  30 diffs (`:52`), scaled by `sqrt(60)`. A grep for `sigma60|sigma_60` over
  the repo returns zero files under `src/`.
- **W5. The target ladder is derived from the ACTUAL stop distance.**
  `geometry.py:441-459` `_target_prices`: targets are `1R/2R/3R` of
  `abs(entry - stop)`, T1 floored at `min_t1_ticks`. So widening a stop widens
  the targets in the same proportion and the no-edge hit rate `s/(s+t)` is
  INVARIANT at 50/33/25. This is the answer to the trap the caller named; it
  needs to be traced against `min_t1_ticks`, which is the one place the
  proportionality breaks.

### Re-verification at `HEAD`

All five of revision 1's notes were re-read against the code at HEAD before any
decision was built on them. **All five hold**, which is worth recording: the dead
leg's reading was accurate, it simply never reached the measurements that decide
what to do about it.

| Note | Verdict | Lines read this run |
|---|---|---|
| W1 the floor already exists | holds | `geometry.py:46` (`ATR_STOP_FLOOR_MULTIPLE = 0.5`), applied at `:517-518` |
| W2 the floor fails open | holds | `geometry.py:501-504`; the guard is `if atr is not None and atr > 0` |
| W3 the floor cannot cost an emission | holds, **and is strengthened** | `geometry.py:41` vs `:46`, candidate at `:432-436`, docstring `:476-479`. It holds only *when an ATR exists*, which is exactly the hole this plan closes |
| W4 `sigma60` lives only in the analysis script | holds | `tasks/signal-diagnosis-2026-09-20/decompose.py:99-112`; nothing under `src/` |
| W5 targets derive from the actual stop distance | holds | `geometry.py:441-459`, `distance = multiple * risk` at `:452` |

Two things W1 to W5 did not reach, and they are what changed the plan: the
**clamp** is where proportionality breaks (P6, P30), and `min_t1_ticks` is
already the tick-denominated floor the work order was asking for (P31).

### Ruled out

Each of these was considered seriously and rejected on evidence, with the
evidence in the premise named. Recorded so a later run does not re-propose them.

| Option | Why not | Premise |
|---|---|---|
| A gap-tolerant fallback noise estimator for the 17.1% ATR-blind window | Once the floor is raised, its whole marginal catch is 3 rows of 41 (2.1% of the month) | P32 |
| A static per-product tick floor in place of the ATR | The ATR's p90 is 2.12x to 2.81x its p10 inside one contract, so one number is either inert or binding | P33 |
| `sigma60` as the live noise unit | A second, differently calibrated notion of noise on the live path for no measured gain | W4, P32 |
| Admitting healed bars into the ATR `sources` | Reverses the recorded decision behind #153; doctrine, so the operator's | P34 |
| Relaxing the ATR's bucket contiguity requirement | Addresses the nightly break only, which is the minority cause for emitted signals; the restart window is untouched | P11, P13 |
| Appending the minimum-size candidate unconditionally | Would manufacture geometry for the 84 signals that carry none, putting an unanchored stop on a live trade | P36a |
| Dropping the T1 clamp instead of raising the stop | `min_t1_ticks` exists because a target under it is not a tradeable target; this would fix the ratio by making T1 untradeable | P22 |
| **Re-anchoring a decided plan at all** (revision 2's deliverable 3, WITHDRAWN in revision 3) | The live price it reads is the entry it would compare against: `orchestrator.py:3726` sets the entry from `current_price_from_context(context)` and `:3728` calls the geometry on that same context, where `:3913` reads the same helper. It could never fire on the path that emits every signal | P39, P40, P42 |
| A drift tolerance in place of the decided boundary | Moot once the re-anchor is withdrawn, and it was already refuted: the live-at-birth plans average 0.33R of drift, so any loose threshold rewrites most of the book on no evidence | M7, P42 |
| Reject-and-rebuild for a decided plan | Costs an emission whenever the rebuild fails; the standing constraint forbids it. Also moot with the re-anchor withdrawn | P42 |
| ~~An epsilon on H4's `risk < min_t1_ticks * tick`~~ **NOT RULED OUT. This row is superseded in revision 4 and is kept only so the reversal is legible.** It read: *"Swept all 680,006 reachable `(entry, stop)` pairs on the real 0.01 price grid for all three products: zero trips. `30 * 0.1` is exactly `3.0` in IEEE-754, and `_EPS = 1e-6` at `geometry.py:85` is 10,000x smaller than the 0.01 grid anyway."* The sweep covered about 300 points around the current price, not the domain; on GC's full range it trips 36 times at the 2048, 4096, and 8192 binade edges. The epsilon is deliverable 3 | ~~P48~~ -> P60 to P66, M15's correction, M18 |
| A matching tolerance in `geometry._target_prices` | The clamp does bind at the binade edge, but by 4.5e-13 points, which the 2-dp rounding swallows: the emitted ladder is the exact 1R/2R/3R prices. Where the clamp genuinely binds it binds by whole ticks. So it would change no emitted price and would widen the blast radius into the ladder | P64 |
| Importing `geometry._EPS` into `emission.py` rather than declaring the constant | `emission.py` has no runtime import from any `booksmart` module at all, and its docstring calls it PURE. Importing a private name would be its first such coupling, for a dimensionless epsilon that a shared value and a comment carry just as well | P66 |
| `risk / tick < min_t1_ticks - _EPS_TICKS`, the division form | Reads better and breaks the module's TOTAL contract: `_geometry_fails` reaches that line with `tick == 0`, so it would raise `ZeroDivisionError` where today it returns a verdict | P65 |
| An emission gate on bridge feed age, inside this plan | It is the correct fix for the born-decided rows and it suppresses emissions by construction - 32 of 141 at 60 s, 25 of 141 at 300 s. The standing constraint forbids this plan from spending emissions, so it goes to the operator as an OPEN item rather than being built or quietly dropped | P43, P47 |
| Flipping ES/NQ to `emission_decision: enforce` | Activates 17 suppressed refusals, costs emissions, and is a live bind-mount deploy | P24, P25 |
| Breakeven at T1 | Already measured and rejected: saves 5 rows, scratches 10 of the 13 T1-first including 7 of the 8 that reached T2 | the diagnosis, not re-measured here |

### Measurement records

Commands are pasted as run, through
`docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart`
from PowerShell. ⚠️ `.env.prod` is passed to compose and never read.

**M5 - ATR dispersion per contract, 30 days.** 15-minute buckets with at least
12 bars, true range over the previous bucket's close, 14-period mean, only full
windows scored.

```
 sym  | buckets |  p10  |  p50  |  p90  | spread
------+---------+-------+-------+-------+--------
 ESU6 |    1659 |  3.59 |  5.95 | 10.09 |   2.81
 ESZ6 |     254 |  2.88 |  5.24 |  8.10 |   2.81
 GCZ6 |    1929 |  6.06 |  8.56 | 13.70 |   2.26
 NQU6 |    1646 | 25.25 | 36.84 | 62.62 |   2.48
 NQZ6 |     254 | 22.36 | 30.88 | 47.46 |   2.12
```

**M6 - the per-row counterfactual floor.** Superseded by M9, which asks the same
question as a cross-tab and is the one the design rests on. M6's row-level run
returned "would bind" on 32 of the 41; M9, scoped to a bucket-source window
starting 2026-08-30, returns 31 (28 + 3). Both are reconstructions of an ATR
that was never computed live, and nothing in the design turns on the difference.

**M7 - the born-decided split.** The reference bar is the last minute bar at or
before `generated_at`, within 15 minutes.

```
      grp       |  n  | mean_excursion_r | min_age_min | max_age_min
----------------+-----+------------------+-------------+-------------
 live at birth  | 121 |             0.33 |         0.0 |         0.7
 BORN past stop |  10 |             1.96 |         0.0 |         0.0
 BORN past T1   |  10 |             4.84 |         0.0 |         0.0
```

⚠️ The denominator moved from 140 to 141 during this run, because a signal was
generated while the plan was being written. The two born-decided groups did not
move. Figures quoted as "of 140" elsewhere in this file are from the earlier
run and are one row short of current; nothing turns on it.

🔑 **The control that makes this readable as a fault rather than as an artifact
of a stale tape:** the `max_age_min` column. The reference bar is at most 0.7
minutes old anywhere in the table and 0.0 on all 20 decided rows, so these plans
are not being classified against an old price. The price really was outside the
plan at the moment the plan was sent.

**M8 - the no-edge T1 rate of the printed ladder.** `mean_null_t1_pct` is
`s/(s+t)` per row, averaged; `mean_t1_in_r` is T1's distance in multiples of the
actual stop distance.

```
          regime          | floor_failed_open | n  | mean_null_t1_pct | worst_pct | mean_t1_in_r
--------------------------+-------------------+----+------------------+-----------+--------------
 T1 CLAMPED (1R < min_t1) | f                 |  8 |             44.2 |      35.9 |         1.28
 T1 CLAMPED (1R < min_t1) | t                 | 30 |             29.6 |       7.4 |         3.64
 ladder proportional      | f                 | 91 |             50.4 |      50.0 |         0.99
 ladder proportional      | t                 | 11 |             50.2 |      50.0 |         0.99
```

🔑 **This is the single most decision-relevant table in the file.** The bottom
two rows show the no-edge rate is exactly 50% and invariant in the stop width
wherever the ladder is proportional, which settles the caller's trap. The second
row shows where it is not: 30 plans priced at a 29.6% mean and a 7.4% worst
case, with T1 sitting at 3.64R while labelled as the mechanical ladder.

**M9 - which floor catches which fail-open row.** Over the 41 month-to-date
plans whose floor failed open, cross-tabulating the counterfactual ATR floor
against a `min_t1_ticks` floor.

```
    regime    |     atr_verdict      |    mint1_verdict    | n
--------------+----------------------+---------------------+----
 clamped      | ATR floor would bind | min_t1 floor binds  | 28
 proportional | ATR floor clears     | min_t1 floor clears |  8
 proportional | ATR floor would bind | min_t1 floor clears |  3
 clamped      | ATR floor clears     | min_t1 floor binds  |  2
```

🔑 **The row that killed the fallback estimator is the third one.** A
`min_t1_ticks` floor catches all 30 clamped rows; a counterfactual ATR floor
adds 3. Three rows in a month does not pay for a new estimator, a calibration
constant and a second blind-window surface.

**M10 - the gate counts.** Month to date, over `booksmart_data.signal_attempts`.

```
 sym  |     failed_gate      | n
------+----------------------+----
 GCZ6 | H4_RISK_UNDER_MIN_T1 | 11

         code          | n_attempts
-----------------------+------------
 H5_ENTRY_NOT_LIVE     |          0
 H11_LOW_STOP_TOO_WIDE |          0
 H4_RISK_UNDER_MIN_T1  |         28
```

🔑 The 11 against the 28 is the shadow-mode split: 11 refusals actually blocked
an emission, all on GC, and 17 more were evaluated and suppressed because ES and
NQ run in shadow. Raising the floor makes all 28 unreachable, which is why
decision B *raises* the emission count rather than holding it flat.

### Measurement records, revision 3 (the correction round)

Every figure below was re-run in this round rather than transcribed from the
report that prompted the correction. Where my run agrees with that report, the
agreement is stated as a reproduction; where it disagrees, the disagreement is
stated in full and my run is the one the plan uses.

⚠️ **Two schema facts cost time and are recorded so the next run does not pay
them again.** `booksmart_data.signals` has only eight columns and carries the
whole plan inside `payload` jsonb, so the geometry reads as
`payload->>'entry_price'`, `payload->>'stop_loss'` and
`payload->'targets'->0->>'price'`; there is no `targets` column and no
`provider` column. And `booksmart_data.signal_events` joins on
`signal_id = signals.signal_code`, **not** on `signals.id`, and that code is
reused across products on the same day (`220926NY1` appears on both `NQZ6:CME`
and `ESZ6:CME`), so the join must match `instrument` as well or outcomes are
attributed to the wrong product.

**M11 - the born-decided classification, re-derived against the last COMPLETED
bar.** M7's reference was the last bar at or before `generated_at`.
`minute_bars.timestamp` is the bar OPEN, and on the decided rows `generated_at`
sits 0.1 to 1.1 s past it, so that bar closed about 59 seconds AFTER the signal
was emitted. M7 was therefore reading the future. The corrected reference is the
last bar with `timestamp + 60 s <= generated_at`. Both classifications were run
in one query and cross-tabulated so the correction is legible rather than
asserted.

```
 m7_class  | done_class |  n
-----------+------------+-----
 live      | live       | 120
 live      | past T1    |   1
 past T1   | live       |   3
 past T1   | past T1    |   7
 past stop | live       |   7
 past stop | past stop  |   3
(6 rows)
```

🔑 **Read the third and fifth rows: 10 of M7's 20 born-decided rows were not
decided at all**, and seven of its ten "born past stop" rows were stops that hit
inside the first minute after emission - a real stop-out, but one that happened
*after* the trade was sent, which is an ordinary loss and not a defect in the
plan's geometry. The corrected totals are **live 130, past T1 8, past stop 3**,
so **11 of 141 plans were born decided, not 20 of 140**. This reproduces the
reported matrix cell for cell.

The eleven, with the drift of the reference price from the entry:

```
 id  | sym  |  dir  |  entry   |  stop   |    t1    | done_close | drift_pts | drift_r | done_class
-----+------+-------+----------+---------+----------+------------+-----------+---------+------------
 459 | ESU6 | LONG  |  7714.75 | 7709.75 |  7719.75 |  7723.0000 |    8.2500 |    1.65 | past T1
 479 | GCZ6 | LONG  |   4463.6 |  4460.8 |   4466.6 |  4480.3000 |   16.7000 |    5.96 | past T1
 482 | GCZ6 | LONG  |   4481.6 |  4479.8 |   4484.6 |  4476.5000 |    5.1000 |    2.83 | past stop
 485 | GCZ6 | LONG  |   4479.6 |  4477.8 |   4482.6 |  4474.3000 |    5.3000 |    2.94 | past stop
 486 | NQU6 | SHORT |  29570.0 | 29581.0 | 29551.25 | 29525.5000 |   44.5000 |    4.05 | past T1
 487 | NQU6 | SHORT | 29526.75 | 29531.0 |  29508.0 | 29506.7500 |   20.0000 |    4.71 | past T1
 488 | NQU6 | SHORT | 29520.75 | 29531.0 |  29502.0 | 29501.2500 |   19.5000 |    1.90 | past T1
 495 | ESU6 | LONG  |  7709.25 | 7703.75 |  7714.75 |  7701.7500 |    7.5000 |    1.36 | past stop
 506 | GCZ6 | LONG  |   4462.1 |  4461.8 |   4465.1 |  4466.4000 |    4.3000 |   14.33 | past T1
 507 | NQU6 | LONG  |  29516.5 | 29499.0 | 29535.25 | 29572.2500 |   55.7500 |    3.19 | past T1
 508 | GCZ6 | LONG  |   4461.2 |  4452.8 |   4469.6 |  4470.0000 |    8.8000 |    1.05 | past T1
(11 rows)
```

The id list matches the reported one exactly: 459 479 482 485 486 487 488 495
506 507 508.

**M12 - what born-decided is worth to the headline.** Outcomes from
`booksmart_data.signal_events`, joined on `signal_code` and `instrument`;
"reached T1" is any `TARGET_HIT`, whose `target_index` is 0-based so index 0 is
T1.

```
     birth      |  n  | resolved | reached_t1 | stopped_first | t1_rate
----------------+-----+----------+------------+---------------+---------
 born past T1   |   8 |        8 |          5 |             3 |    62.5
 born past stop |   3 |        3 |          2 |             1 |    66.7
 live at birth  | 130 |      129 |         47 |            82 |    36.4
```

⚠️ **This refutes the premise decision D was built on.** Revision 2 asserted
that a plan born past T1 is a win recorded before it was sent, and priced it at
1.00. Measured, it is **5 of 8**. Two of the three plans born past their *stop*
went on to record a T1 hit as well. So "born decided" is not the same thing as
"outcome already determined": the outcome tracker reads its own live tape and
the price can and does come back. The honest statement is the aggregate one -
the 11 decided rows reach T1 at 63.6% against 36.4% for the other 130.

The cost of removing them is therefore measured directly rather than modelled.
Whole book today: **54 of 140 resolved reach T1, 38.6%**. Excluding the eleven:
**47 of 129, 36.4%**. The difference is **2.1 points**, and revision 2's
`10/140 x (1.00 - 0.50)` = -3.6 points is withdrawn: both of its inputs were
wrong, the count (10, now 8) and the win probability (1.00, now 0.625).

**M13 - the cause is feed lag, and it is upstream of Python.**
`public.system_metrics` is keyed by `component` plus `metric_name` as two
columns, and its `instrument` is the PRODUCT (`GC`, `ES`, `NQ`), not the
contract. Maximum over the two minutes up to `generated_at`.

```
 id  | prod |  dir  |   birth   | drift_pts | bridge_age_s | db_age_s | tick_age_s
-----+------+-------+-----------+-----------+--------------+----------+------------
 480 | GC   | LONG  | live      |     4.000 |         1262 |     1264 |        0.0
 490 | NQ   | LONG  | live      |     0.000 |            6 |        1 |        0.1
 500 | NQ   | SHORT | live      |    34.500 |         1286 |     1289 |        0.1
 502 | ES   | LONG  | live      |     9.750 |         1230 |     1235 |        0.0
 528 | NQ   | LONG  | live      |     0.000 |            6 |        4 |        0.3
 529 | NQ   | LONG  | live      |     0.000 |            7 |        1 |        0.2
 545 | NQ   | SHORT | live      |    38.000 |          600 |      611 |        0.1
 550 | ES   | SHORT | live      |     0.250 |            5 |        1 |        0.1
 554 | NQ   | LONG  | live      |     0.000 |           10 |       11 |        0.2
 577 | GC   | SHORT | live      |     0.000 |            5 |        1 |        0.1
 459 | ES   | LONG  | past T1   |     8.250 |          140 |      145 |        2.5
 479 | GC   | LONG  | past T1   |    16.700 |         1144 |     1146 |        0.2
 486 | NQ   | SHORT | past T1   |    44.500 |         1946 |     1952 |        0.2
 487 | NQ   | SHORT | past T1   |    20.000 |         2323 |     2321 |        0.1
 488 | NQ   | SHORT | past T1   |    19.500 |         2484 |     2483 |        0.1
 506 | GC   | LONG  | past T1   |     4.300 |          898 |      902 |        0.2
 507 | NQ   | LONG  | past T1   |    55.750 |          889 |      892 |        0.3
 508 | GC   | LONG  | past T1   |     8.800 |          655 |      658 |        0.4
 482 | GC   | LONG  | past stop |     5.100 |         1489 |     1490 |        0.1
 485 | GC   | LONG  | past stop |     5.300 |         1738 |     1735 |        0.6
 495 | ES   | LONG  | past stop |     7.500 |          403 |      407 |        0.0
(21 rows)
```

🔑 **The control is in the same table and is what makes this readable.** The six
rows with a fresh feed (490, 528, 529, 550, 554, and 577; 11 s or less on
both age metrics) have a drift of 0.00 to 0.25 points. The eleven decided rows
and the four stale-but-undecided rows (480, 500, 502, 545) run 140 s to 2,484 s
on `bridge`/`feed_age_seconds` and 145 s to 2,483 s on `db`/`tape_live_age_seconds`,
with drift from 4.0 to 55.75 points. The split is clean and it has no overlap.

⚠️ **`feed`/`last_tick_age_seconds` reads 0.0 to 2.5 on every row in the table,
including the 2,484-second one**, so the metric that sounds like the right one
is blind to this entirely. That is the known trap, and it is why a diagnosis
that reaches for `last_tick_age_seconds` concludes the feed was healthy.

🔑 **The consequence for this plan is the whole reason the re-anchor dies**
(revision 2's deliverable 3; revision 4's deliverable 3 is a different thing
and the number was reused): the
price was late before it reached Python, so no in-process source is any fresher
than the one the geometry already used. A re-anchor cannot read a price that has
not arrived. The owner of this is `tasks/feed-lag-2026-09-22.md` and its
decisions D591 to D594, not this plan.

**M14 - what a feed-age emission gate would have cost.** Same metric, same
two-minute window, over all 141.

```
 n_total | n_with_metric | suppressed_at_60 | suppressed_at_300 | n_decided | decided_caught_60 | decided_caught_300 | live_lost_60 | live_lost_300
---------+---------------+------------------+-------------------+-----------+-------------------+--------------------+--------------+---------------
     141 |           140 |               32 |                25 |        11 |                11 |                 10 |           21 |            15
```

A 60-second gate suppresses **32 of 141 (22.7%)**: it catches all 11 decided
rows and costs 21 that were live at birth. A 300-second gate suppresses **25
(17.7%)**: it catches 10 of 11 and costs 15. One row of the 141 has no metric in
its window at all. Both settings lower the emission count, which is why this is
an OPEN item for the operator and not a deliverable.

**M15 - the H4 float boundary does not exist.** ⛔ **WRONG. Kept in full,
corrected below and in M18, because the way it was wrong is the finding.** Every
number in it is reproducible and the conclusion drawn from them is false: the
sweep covered the **current range**, not the **domain**. GC was 30,001 prices on
a 0.01 grid, about 300 points wide around the live price, so it never came near
2048, 4096 or 8192, which are the only places this can happen. Calling it
"exhaustive over the real domain" four lines below its own `30001 prices` line
is the specific error - the range was chosen to be plausible, and plausible is
not the domain. M18 re-runs it over GC's full range and gets 36 trips. Run
through the shipped
`construction._away` and the shipped `LOCKED_PRODUCT_PARAMS`, not a
reimplementation, reproducing emission's own expression `risk < min_t1_ticks * tick`.

```
repr(30*0.1) = 3.0   30*0.1 == 3.0 -> True
repr(10*0.25) = 2.5  repr(75*0.25) = 18.75
repr(3*0.1) = 0.30000000000000004
thresholds: {'GC': (30, 0.1, 3.0), 'ES': (10, 0.25, 2.5), 'NQ': (75, 0.25, 18.75)}

141 real month-to-date entries x 2 directions: H4 trips = 0 on every product.

Exhaustive sweep of every two-decimal price in range:
GC: 30001 prices x 2 dirs =  60002 cases, thresh=3.0,   H4 TRIPS=0
ES: 40001 prices x 2 dirs =  80002 cases, thresh=2.5,   H4 TRIPS=0
NQ: 270001 prices x 2 dirs = 540002 cases, thresh=18.75, H4 TRIPS=0
TOTAL TRIPS ACROSS ALL THREE PRODUCTS: 0
```

⚠️ **The reported hazard rests on an arithmetic claim that is false.**
`30 * 0.1` is exactly `3.0` in IEEE-754 double, not `3.0000000000000004`. The
famous case is `3 * 0.1`, which is `0.30000000000000004`; it does not
generalise, because `30 * 0.1` lands within half a unit in the last place of
3.0 and rounds to it. `10 * 0.25` and `75 * 0.25` are exact binary fractions and
cannot be affected at all.

The sweep is exhaustive over the real domain rather than a sample: entry is
`round(float(entry), 2)` at `orchestrator.py:3934`, so every possible entry is a
two-decimal number, and every two-decimal number in each product's trading range
was tested in both directions. 680,006 cases, zero trips.

⛔ **That last paragraph is the false one, and it is false in a way worth
naming.** "Every two-decimal number in each product's trading range" is true of
what ran, and the trading range is not the domain: 30,001 prices on a 0.01 grid
is a window **300.00 points wide**, which for GC cannot reach a binade edge from
anywhere near the current price. The paragraph below it, about `30 * 0.1`, is
**correct** and was never the hazard. The hazard is in
`abs(entry - stop)`, where the two operands straddle a power of two and the
float spacing changes between them. A sweep aimed at the threshold cannot see a
defect in the subtraction, whatever its range. See M18.

**M16 - the six fresh-feed small-stop rows against the proposed floor.**

```
 id  | prod |  dir  |  entry   |   stop   | atr_points | atr_reason | floor_ticks_now | stop_source | risk_ticks | min_t1_ticks |    t1    | t1_in_r
-----+------+-------+----------+----------+------------+------------+-----------------+-------------+------------+--------------+----------+---------
 490 | NQ   | LONG  | 29700.75 |  29695.5 |            | THIN       |                 | structure   |      21.00 |           75 |  29719.5 |    3.57
 528 | NQ   | LONG  | 29099.25 | 29095.75 |            | THIN       |                 | structure   |      14.00 |           75 |  29118.0 |    5.36
 529 | NQ   | LONG  | 29064.75 |  29061.5 |            | THIN       |                 | structure   |      13.00 |           75 |  29083.5 |    5.77
 550 | ES   | SHORT |   7636.5 |  7637.76 |            | THIN       |                 | structure   |       5.04 |           10 |   7634.0 |    1.98
 554 | NQ   | LONG  |  29285.5 |  29284.0 |            | THIN       |                 | structure   |       6.00 |           75 | 29304.25 |   12.50
 577 | GC   | SHORT |   4371.2 |   4376.2 |     8.7643 |            |           43.82 | structure   |      50.00 |           30 |   4366.2 |    1.00
```

🔑 **Five of the six are exactly the defect decision B describes, and the sixth
is not a defect at all.** 490, 528, 529, 550 and 554 have no ATR (`THIN`) and a
null `stop_floor_ticks`, so the floor failed open; their risk of 21, 14, 13,
5.04 and 6 ticks all sit under their product's `min_t1_ticks` of 75, 75, 75, 10
and 75, so the raised floor binds and the minimum-size candidate lifts each stop
to exactly `min_t1_ticks`, returning T1 from 3.57R, 5.36R, 5.77R, 1.98R and
12.50R to 1R. Row 554 at **12.50R** is the worst mispricing in the month.

Row 577 is the control inside the control: it HAS an ATR (8.7643), its floor was
active at 43.82 ticks, its risk is 50 ticks and its T1 already sits at 1.00R. It
clears both the old floor and the new one, and deliverables 1 and 2 correctly
leave it untouched. So the answer to "do the deliverables cover these six" is
**five of six, and the sixth needs nothing**.

**M17 - the Steps were re-derived by running the real functions, not on paper,
and that caught four errors in revision 2.** Run with `$env:PYTHONPATH="src"`.

```
tick 0.25 min_t1_ticks 75 stop_buffer_ticks 4
0.5*atr/tick ticks = 63.0 = 15.75 pts
min_t1 ticks = 75 = 18.75 pts

candidates for the between-level case:
    ('structure', 29553.0, 29554.0)  dist pts = 18.0
    ('atr', 29523.75, None)  dist pts = 47.25

TODAY  ->  stop_source structure | floor_ticks 63.0 | stop 29553.0 | risk pts 18.0

no-ATR case used by the other two red tests:
TODAY  ->  stop_source structure | floor_ticks None | stop 29569.0 |
           risk pts 2.0 | targets [29589.75, 29591.75, 29593.75]
```

```
existing test: entry 4462.1 stop 4459.1
  risk      = 3.0
  m*t       = 3.0
  risk < m*t -> False  (False means the test passes H4)
  risk == m*t -> True

GC LONG  entry 4462.1 stop 4459.1  risk 3.0   m*t 3.0   clears
GC SHORT entry 4462.1 stop 4465.1  risk 3.0   m*t 3.0   clears
ES LONG  entry 5000.0 stop 4997.5  risk 2.5   m*t 2.5   clears
ES SHORT entry 5000.0 stop 5002.5  risk 2.5   m*t 2.5   clears
NQ LONG  entry 5000.0 stop 4981.25 risk 18.75 m*t 18.75 clears
NQ SHORT entry 5000.0 stop 5018.75 risk 18.75 m*t 18.75 clears
```

The four errors, all in revision 2's Steps and none in its Premises:

1. **Mutant 9b was aimed at a test that survives it** (P58). Its far level is 40
   points out and clears both floors, so `max` and `min` return the same plan.
   Working the mutant is what exposed error 2.
2. **Nothing tested the `max` at all** (P54), because both red tests passed
   `atr_points=None`. Step 1's third test exists because of this, and it is the
   most load-bearing addition revision 3 makes to the Steps.
3. **Mutant 9d named a test that does not exist** (P57).
4. **Two narrative figures were wrong** (P59): the no-ATR risk is 2.0 points not
   1.5, T2 sits 20.75 points out not 20.25, and NQ's `stop_buffer_ticks` is 4
   not 2. These change no assertion, only the prose beside them.

🔑 **The pattern worth carrying: every one of the four is in the STEPS, and the
Premises table was clean.** The table is audited by two reviewers and the steps
are not, so an error that lives in a `find`/`replace` block or a mutant row has
nothing in front of it. Running the functions the step names is the cheapest
thing that catches this class, and it took two commands.

### Measurement records, revision 4 (M18)

**M18 - the H4 float boundary DOES exist, at GC's power-of-two binade edges.**
This is the measurement that refutes P48 and M15. Run through the shipped
`construction._away`, `locked_construction_params` and
`emission._geometry_fails`, on this host, this round, not transcribed.

```
entry 4096.4 stop 4093.4 risk 2.9999999999995453 m*t 3.0 verdict 'H4_RISK_UNDER_MIN_T1'
entry 4462.1 stop 4459.1 risk 3.0                m*t 3.0 verdict None

A. GC 0.01-grid 4090.00-4100.00, both sides: 144 trips of 2002 cases
B. GC 0.1-grid 1500.0-9000.0: 36 trips (LONG 18 / SHORT 18)
   LONG  [2048.2, 2048.7, 2049.2, 2049.7, 2050.2, 2050.7,
          4096.4, 4096.9, 4097.4, 4097.9, 4098.4, 4098.9,
          8192.3, 8192.8, 8193.3, 8193.8, 8194.3, 8194.8]
   SHORT [2045.2, 2045.7, 2046.2, 2046.7, 2047.2, 2047.7,
          4093.4, 4093.9, 4094.4, 4094.9, 4095.4, 4095.9,
          8189.3, 8189.8, 8190.3, 8190.8, 8191.3, 8191.8]
C. ES tick 0.25 min_t1 10, 1500-9000 on its own tick grid, both sides:
   0 trips of 60002 cases
C. NQ tick 0.25 min_t1 75, 5000-30000 on its own tick grid, both sides:
   0 trips of 200002 cases
```

The clamp question, run on the same case, which is what decides 3c:

```
entry 4096.4 stop 4093.4 risk 2.9999999999995453 floor 3.0
clamp bound? max(1*risk, floor) picked the floor: True
  lift = 4.547473508864641e-13 points = 4.547473508864641e-12 ticks
targets (4099.4, 4102.4, 4105.4)
   T1 distance 3.0  =  1.0000000000001517 R
   T2 distance 6.0  =  2.0000000000003033 R
   T3 distance 9.0  =  3.0000000000004547 R
```

The proposed comparison, checked in both directions:

```
A. GC 0.1-grid 1500-9000, min-size stops still refused under the fix: 0 (was 36)
B. GC 0.1-grid, genuine 29-tick stops still refused under the fix:
   150002 of 150002 (must be 150002)
C. tick == 0 is unchanged: today False | fix False
```

The seam case, through the real `plan_trade_geometry` at HEAD:

```
GC params: tick 0.1 min_t1_ticks 30 stop_buffer_ticks 2 low_risk_cap_ticks 5
MEDIUM -> stop 4095.8 source structure floor_ticks None
          risk_ticks 5.999999999994543 cap None targets (4099.4, 4100.0, 4100.6)
     H4 today: H4_RISK_UNDER_MIN_T1
min-size candidate once deliverable 2 ships:
  stop 4093.4  risk_ticks 29.999999999995453
  geometry floor filter  risk_ticks < 30 - 1e-6 : False (kept when False)
  emission H4 today                             : H4_RISK_UNDER_MIN_T1
```

And the red test run whole, through the shipped `decide_emission` by way of the
test file's own `_d` and `_inp` helpers:

```
H4 gate  : FAIL
primary  : H4_RISK_UNDER_MIN_T1
all gates: {'H1': 'PASS', 'H2': 'PASS', 'H3': 'PASS', 'H4': 'FAIL', 'B1': 'PASS',
            'H5'...'H11': 'SKIPPED_DISABLED'}
control H4: PASS
```

The mutant arithmetic, which changed two rows of the mutation table:

```
                                        ship  5e '<='  5f no-eps  sign-flip  eps=1.0
exact boundary :359 (risk 3.0)          PASS  PASS     PASS       FAIL       PASS
binade edge    new  (risk 2.9999999..)  PASS  PASS     FAIL       FAIL       PASS
sub-floor      :337 (risk 0.3)          FAIL  FAIL     FAIL       FAIL       FAIL

29-tick GC stop: 4459.2 risk 2.9000000000005457   (29 * 0.1 = 2.9000000000000004)
  _EPS_TICKS = 1e-06 -> 29-tick FAIL | exact-3.0 PASS | binade PASS
  _EPS_TICKS = 0.5   -> 29-tick FAIL | exact-3.0 PASS | binade PASS
  _EPS_TICKS = 1.0   -> 29-tick PASS | exact-3.0 PASS | binade PASS
how loose before :337 passes? eps must exceed 27.0 ticks
```

🔑 **Three things came out of this that a reader should not have to re-derive.**

1. **`<`-to-`<=` becomes an equivalent mutant** once the tolerance ships, so
   revision 3's mutant 4e would have survived and proved nothing. Replaced by
   the sign flip (5e), which is the realistic error and the one that costs
   emissions.
2. **Nothing on disk bounds `_EPS_TICKS` from below within 27 ticks.** The
   nearest sub-floor arm is 3 ticks against a 30-tick floor. Step 3e is the
   guard that closes it, and 5g is what proves the guard works.
3. **The right question was never "is the threshold exact".** It was "where does
   the subtraction lose precision", and a sweep aimed at the threshold cannot
   answer it at any range. M15 answered the first question three times.

⚠️ **And the lesson from M17 repeated itself, one level up.** Revision 3 found
four defects in its own Steps by running the functions those steps named.
Revision 4's refutation came from outside: the coordinator aimed a measurement
at the subtraction rather than at the threshold. Running the code the plan
names catches a wrong literal; it does not catch a premise that was never
tested because nobody thought to test it. The correction for that is the one
P48 now carries in its own row - a **reason for not doing work** gets the same
evidence bar as the work, and "an exhaustive sweep found zero" has to name what
it swept over.

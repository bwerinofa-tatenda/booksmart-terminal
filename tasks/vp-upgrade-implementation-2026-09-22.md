# Volume profile upgrade, layers 1 and 2: implementation plan

Source: `docs/vp-upgrade-design-2026-09.md` (sections 4, 5, and 10), committed in `ccc2cf13`, and the
research plan `tasks/vp-specialist-upgrade-2026-09-21.md`. Code anchors are read at HEAD `b0f306ea`,
whose code is identical to `ecb4f21f` (premise 44).

## STATUS

- **STATUS:** CLOSED. LAYERS 1 AND 2 ARE MERGED INTO `main` as `91e011f3`, 2026-10-05T11:15Z,
  on the operator's go ("go, lets push work here until its all finished and closed",
  `tasks/operator-rulings.md`). Nothing of this plan is left to run. What follows the verdicts
  is carried by `tasks/vp-go-live-2026-10-04.md`. Before that: LAYER 2 CLOSED AS FAR AS THE
  MERGE, 2026-10-05T08:41:45Z (D633). Every deliverable
  of the contract is on branch `vp-upgrade` at `ca70fac2`, the gates are green on the branch head
  and on a trial merge, and no reference kind passes the holdout. Nothing runs. The merge of
  `vp-upgrade` into `main` waits for the operator's go in words. Before that: RUNNING since
  2026-10-05, on the operator's word of that day ("ill go with your
  recommendations: continue", `tasks/operator-rulings.md`): parity leaves the queue overflow spans
  out (D626, OPEN item 5), then the fit, the holdout, and the two report-only phases run. The merge
  at the layer 2 close waits for its own go. Before that: IN DISCUSSION since 2026-10-04: the
  go-live is item 3 of the operator's order of that
  day, and its session's discussion, questions and decisions are in `tasks/vp-go-live-2026-10-04.md`.
  This plan's state is unchanged and nothing runs. Before that: PARKED 2026-09-28T07:44:06Z with the NQ parity failure diagnosed
  (`tasks/vp-acceptance-replay/nq-parity-diagnosis.md`), under the operator's usage ruling of that
  morning ("dedicate our remaining efforts to whats essential"). The cause is the live side: NQ's
  `NatsFeed` queue overflowed in 41.0% of its live minutes, so the live profile missed stored
  prints. Before that: DIAGNOSING, on the operator's go of 2026-09-28 (priority row
  16 of `tasks/priority-order-2026-09-25.md`). Until then: STOPPED at the parity phase, which
  fails on NQ. Layer 1 is done on the branch and layer 2's code
  is built. Contract frozen 2026-09-27 at `102db4a3`, the base every check names.
- **LAST UPDATED:** 2026-10-05T11:17:16Z, at the merge. Before that, 2026-10-05T08:41:45Z, at
  the layer 2 close: the trial merge's green gates,
  the decision row, and the ledger entry. Before that, 2026-10-05T08:29:17Z, at the branch head's
  green gates and the start of the trial merge's suite. Before that, 2026-10-05T08:22:30Z, at the end of the phase re-runs and the
  start of the full suite. Before that, 2026-10-05T07:48:18Z, at leg L2l's verification and the hold on the parity
  re-run. Before that, 2026-10-05T07:34:49Z, at the holdout re-run, leg L2k's verification, and the
  dispatch of leg L2l. Before that, 2026-10-05T07:17:32Z, at leg L2j's verification and the
  dispatch of leg L2k. Before that, 2026-10-05T07:04:19Z, at the fix brief for the two reviews and the dispatch of
  leg L2j. Before that, 2026-10-05T06:06:49Z, at the start of session e3's deploy and the dispatch of
  the request trace. Before that, 2026-10-05T05:57:43Z, at the R8 phase's result, the review's dispatch, and the
  hold on the bar phase. Before that, 2026-10-05T05:42:53Z, at leg L2i's verification and the
  second start of the R8 phase. Before that, 2026-10-05T05:35:05Z, at the R8 phase's first run and leg L2i's dispatch.
  Before that, 2026-10-05T05:19:31Z, at the holdout's result and the start of the R8 phase.
  Before that, 2026-10-05T05:15:09Z, at the fit's result and the start of the holdout. Before
  that, 2026-10-05T05:11:21Z, at the operator's "continue until finish" and the third
  start of the fit phase. Before that, 2026-10-05T01:22:10Z, at the stop of the second fit run for
  host memory. Before that, 2026-10-05T01:20:27Z, at leg L2h's verification and the second start of the
  fit phase. Before that, 2026-10-05T01:12:48Z, at the fit phase's crash and leg L2h's dispatch. Before
  that, 2026-10-05T00:55:20Z, at the parity result and the start of the fit phase.
  Before that, 2026-10-05T00:48:52Z, at leg L2g's verification and the start of the parity
  run. Before that, 2026-10-05T00:38:58Z, at leg L2g's dispatch. Before that,
  2026-10-04T20:01:34Z, at the go-live session's opening. Before that, 2026-09-28T07:44:06Z, at the diagnosis result. Before that, 06:45:04Z, at the diagnosis dispatch (first typed as 06:58Z). Before that, 2026-09-27T19:23:43Z,
  at the parity result, and before that, 19:15:34Z at leg
  L2e-fix's dispatch, 18:02:32Z at
  leg L2e's dispatch, 17:52Z at leg L2c's
  verification, and 17:39Z at the
  dispatch of legs L2b and L2c, and before that,
  17:18Z at leg L2a's dispatch (first written as 17:24Z, a typed stamp; the launch log's start
  stamp is 17:18:38Z), and 2026-09-25T06:30:28Z. The R7 screen is withdrawn: the operator ruled that
  the candlestick specialist's H12 deny covers R7 option 1's situation (`tasks/operator-rulings.md`,
  2026-09-25). Deliverables 6 and 8, check 9, legs L2d and L2f, and the screen's run are marked
  withdrawn in place, so the numbering holds. The 2026-09-23T18:59:54Z update: the signal diagnosis handoff is answered (I27 and its
  own section), and R7's screen judges net R after costs with 30 calls a group (I26, premises 55
  to 60, Q15 to Q17). The 18:34:55Z update before it brought the plan in line with the 2026-09-23
  rulings: legs run on DeepSeek V4.1 Flash through opencode Go and open with a shell check (I24,
  premises 49, 53, and 54), reviews run on `opus-code-reviewer` at critical points only (I25), and
  D589 no longer holds deploys, since D581 went live at the 09:48:25Z recreate (OPEN item 4).
- **DONE:** the contract freeze, `102db4a3` (pushed); the worktree
  `C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade`, branch `vp-upgrade`, cut at `102db4a3`.
  **S1b is already done on main by `80928a9b`** (2026-09-26, "docs(scripts): name both forced
  overrides in the scorer"), worded around the d581 arms `cfdc3e34` added, so this plan's S1b FIND
  line no longer exists and L1 skips it; deliverable 2 is met by that commit. Pre-verified in scratch
  at `102db4a3` and restored clean: S1 56 passed, S2 red 5 failed and 25 passed with the five
  `ValueError: unknown count rule 'beyond'` failures, S2 green 62 passed, ruff clean, and M0 to M6
  each killed by the test the mutation table names (M4 fails all 30). The plan's inputs: the design
  (`ccc2cf13`), the research plan's premises 53 to 59, and the premise queries below, run read-only
  at 22:08Z and 22:31Z on 2026-09-22 and between 18:52Z and 18:58Z on 2026-09-23.
  **Leg L1** (Space Bunny, `opencode/space-bunny-free --variant max`, the operator's 2026-09-27
  route), 17:09Z to 17:16Z, exit 0: `a887eda0` S1, `9c84223d` S2 red, `9fddd802` S2 green,
  `752a3116` report, `70df26a2` a report note (the report's own `git add`). M0 to M6 all killed,
  M5 by all five `beyond` tests. **Layer 1 close:** step 1, the red at `9c84223d` re-run in a
  detached worktree gives 5 failed, 25 passed, each `ValueError: unknown count rule 'beyond'`;
  step 3, contract check 10 prints 0; step 2, the full suite and ruff in a detached worktree at
  `70df26a2`, gives `8635 passed, 1 skipped, 26 deselected` (pytest rc 0) and ruff `All checks
  passed!`, ended 17:31:49Z; that worktree is removed. **Leg L2a**, 17:18Z to 17:31Z, exit 0:
  `abed7c7f` red, `9bd8b111` green, `bcff6b26` report. Its red re-run in a detached worktree gives
  23 failed, each on `NotImplementedError`; `bcff6b26` gives 23 passed. **Leg L2c**, 17:37Z to
  17:49:46Z, exit 0, on branch `vp-upgrade-l2c`: `09846b6d` red, `f9bd33f3` green, `3f11b9fd`
  report (27 tests: the plan's 12 rows as 15, plus 12 on clauses of the plan's own behaviour text).
  Its red re-run in a detached worktree gives 26 failed and 1 passed, each failure on
  `NotImplementedError` (the pass is `Tally.rate`, which the plan lets the red module carry); the
  session re-ran the six mutants at `3f11b9fd` with `<scratchpad>\l2c_mutants.py` (restores from
  saved bytes) and each is killed by the tests the report names (M1 3, M2 1, M3 4, M4 1, M5 1,
  M6 1), tree clean after. Its module defines its own `NEW_YORK`, a second copy of
  `acceptance_replay`'s; L2e's step B folds it into the import. **Leg L2b**, 17:37:27Z to
  17:58:03Z, exit 0: `2e506b94` red, `9bc32ca1` green, `8e2223c9` report. Its red re-run in a
  detached worktree gives 8 failed and 23 passed, each failure on `NotImplementedError`; the session
  re-ran the five mutants at `8e2223c9` with `<scratchpad>\l2b_mutants.py` (restores from saved
  bytes) and each is killed (M1 2, M2 1, M3 1, M4 1, M5 1), tree clean after. Verifying it found
  one defect: `near_matches` counts a replayed key one minute later but not one minute earlier,
  where the plan's line 744 says "one minute away"; L2e's step A fixes it, red then green.
  **Merge** `5d7b89ef` brings `vp-upgrade-l2c` onto `vp-upgrade`, clean; both research test files
  give 58 passed and ruff is clean. **Leg L2e**, 18:02:05Z to 18:21:21Z, exit 0,
  `28362def`..`bbd77c17` (steps A, B and C and the report); its reds re-run in the detached
  `bs-vp-verify` worktree fail as the report says. **The parity phase then crashed** against
  production: `TypeError: list indices must be integers or slices, not str` at
  `assemble_sessions`, because `_replay` wraps each row list in a second list. A read-only probe
  (`<scratchpad>\vp_probe.py`, patched in memory, output to the scratchpad, not a result) got past
  it and hit the cross-check: GC published 27 events where its judged minutes segmented into
  11001, because `assemble_sessions` iterates a `set`, so minutes reach the tracker in hash order
  and it drops the late ones. With both patched, the probe's parity prints GC 0.926/0.926, ES
  0.946/0.925, NQ 0.847/0.809 (recall/precision) and `PARITY: FAIL` on NQ; NQ's unmatched stored
  rows cluster on 09-25 (15) and 09-04 (10). A third finding: the refusal test calls `main` for
  real, so under mutant M4 it runs psql against production. **Leg L2e-fix**, 19:15:29Z to
  19:20:03Z, exit 0: `b1d111f8` red, `7e0a5fe5` green, `d390e13e` the refusal test's subprocess
  guard, `415530c0` report. It rewrapped step 2's commit body, whose lines ran 73 and 74 columns
  past the hook's 72. Its red re-run in `bs-vp-verify` gives 3 failed and 11 passed on the causes
  the brief names; at `d390e13e` the session's three mutants (`<scratchpad>\l2efix_mutants.py`,
  restores from saved bytes) are each killed: the sort removed (2 failed), the brackets back
  (`TypeError`), and M4 (the guard's "a subprocess ran" assert), tree restored. **Parity**, run
  19:19:37Z to 19:22:38Z at `d390e13e`, committed as `05924dde`
  (`tasks/vp-acceptance-replay/parity.md`, pushed): GC 0.926/0.926, ES 0.946/0.925, NQ
  0.847/0.809, `PARITY: FAIL`, exit 1, the same numbers as the probe. Against process restarts
  (the `seed`/`replay_rows` gauge in `system_metrics`, 09-01 to 09-26, read-only), the 8 CME days
  holding a restart (09-04, 09-09, 09-14, 09-15, 09-18, 09-22, 09-23, 09-25) carry GC 22 of 36
  unmatched stored episodes, ES 12 of 20 and NQ 38 of 59; on the other days NQ still misses 21,
  against GC 14 and ES 8. The restarts are the same on all three products. **Leg L2g**
  (`sonnet-implementer-high`, brief `tasks/vp-overflow-exclusion-brief-2026-10-05.md`, pushed in
  `e0a415aa` with the D626 contract amendment; D626's row is `a1a5f81c`), its commits stamped
  2026-10-05T00:45:03Z to 00:47:38Z: `c3a7c1c8` the prefactor (`parity_score`, no test file touched, 14 passed), `d46e613b`
  red, `ab158be9` green, `12fe1d46` report. Its red re-run in `bs-vp-verify` gives 3 failed and 14
  passed, each failure on `NotImplementedError`; `12fe1d46` gives 17 passed and ruff is clean. The
  session read the whole change. The wiring in `_parity_product` and `_phase_parity` (the query,
  the printed line, and the two report lines) has no test, so the first parity run is its check.
  **Parity under D626**, run 2026-10-05T00:49:45Z to 00:54:34Z at `12fe1d46`, exit 0, committed on
  the branch as `4fbc3627` (pushed): `PARITY: PASS`. Window 2026-09-01T21:00Z to 2026-10-04T21:00Z.
  Recall and precision: GC 0.958 and 0.945 on 623 of 665 stored keys (7 spans, 2,278 of 27,651 live
  minutes out); ES 0.972 and 0.958 on 471 of 549 (18 spans, 3,565 of 26,011); NQ 0.994 and 0.973
  on 332 of 533 (30 spans, 11,007 of 25,927). On every key: GC 0.922 and 0.923, ES 0.953 and 0.941,
  NQ 0.856 and 0.770. The wiring printed what the brief asked for. `feed.queue_overflow_drops`
  read 0 on each product before and after the run.
  **The fit phase crashed**, run 2026-10-05T00:55:49Z to 00:56:29Z at `4fbc3627`, exit 1:
  `KeyError: 'prior_va'` at `_score_grid`, after "12 sessions kept, 0 instrument-days dropped for
  volume". It wrote no `fit.json` and no `fit.md`, and the overflow counter read 0 before and after.
  Cause, read off the code: the replay's `judged` is keyed by the five replay kinds, and the fit,
  holdout, r8, and bar phases index it, and call `scored_runs` and `reclaims`, with the three
  verdict kinds; I13's pooling of a verdict kind's member levels was never written. Those four
  phases had never run, and no test reaches them (`prior_va` and `VERDICT_KINDS` appear in no test
  file). Reading the unrun phases found three more defects: the holdout and the bar re-score take
  their share-floor medians from their own window, where I14 says the fit window's, and nothing
  reads the medians `fit.json` stores; the bar re-score replays the trades table instead of the
  bars and scores each cell on both count rules' runs; and the holdout report prints each kind's
  heading twice. Baseline for the fix at `4fbc3627`, measured 2026-10-05T01:08:43Z: 17 passed, ruff
  clean.
  **Leg L2h**, the fix (`sonnet-implementer-high`, brief
  `tasks/vp-phase-wiring-fix-brief-2026-10-05.md`, report `tasks/vp-upgrade-legs/l2h-report.md`),
  nine commits on the branch, pushed: `0f00052b` red and `f138d432` green for the pooling,
  `9027cba1` red and `88056f99` green for the fit medians, `b976f8d7` the prefactor (no test file
  touched), `836c73ab` red and `caff12da` green for the bar re-score, `f74d2151` the holdout
  heading, `acb927e3` the report. Re-run in `bs-vp-verify` at 2026-10-05T01:19Z: `0f00052b` gives 2
  failed and 17 passed, both on `KeyError: 'prior_va'`; `9027cba1` gives 2 failed and 19 passed,
  both on `NotImplementedError`; `836c73ab` gives 2 failed and 21 passed, each on its own
  assertion (two `public.trades` queries sent; six rows where three are expected); `acb927e3`
  gives 23 passed and ruff is clean. The session read the whole change, and it is the brief's text.
  It touches no path under `src/`, `config/`, `skills/`, or `alembic/`.
  **The second fit run was stopped from outside**, not by the script: started 2026-10-05T01:21:00Z
  at `acb927e3`, and Claude Code killed it within 50 seconds because the host was critically low on
  memory. It got as far as the runner's first line, so the fixed scoring hasn't run yet. It left
  nothing: `tasks/vp-acceptance-replay/` on the branch holds `parity.md` alone, no
  `vp-phase-fit.rc` was rewritten (the file still holds the 1 of the first run), and no
  `vp_phase` process is alive. The overflow counter read 0 on each product before, and 0 at
  01:22:10Z. Host at 01:21:51Z: 1.76 GB of 15.7 GB physical memory free; the WSL machine that runs
  the stack holds 3.26 GB.
  **The fit**, run 2026-10-05T05:12:23Z to 05:14:19Z at `acb927e3`, exit 0, committed on the
  branch as `720eccee` (pushed): `fit.json` and `fit.md`. Window 2026-09-01T21:00Z to
  2026-09-17T21:00Z. GC is fitted on 12 sessions, ES and NQ on the 8 their September contract
  holds. Median judged-minute volume: GC 69, ES 212, NQ 130. A fitted cell exists for `session` on
  all three and for `prior_va` on GC and NQ; `prior_extremes` on all three and `prior_va` on ES
  have no cell that clears the fit's minimum of decided events, so the holdout scores those at 2
  closes and 150 contracts. The fitted `beyond` absolute cells: GC `session` 5 closes and 138, GC
  `prior_va` 8 and 552, ES `session` 6 and 1,696, NQ `session` 10 and 1,040, NQ `prior_va` 6 and
  520. In-sample spreads are in `fit.md` and aren't a verdict. The overflow counter read 0 on each
  product before and after.
  **The holdout**, run 2026-10-05T05:15:38Z to 05:18:57Z at `720eccee` (the commit of the
  `fit.json` it read, which `holdout.md` names: check 8), exit 0, committed on the branch as
  `1ad151fd` (pushed). The scored CME days start at 2026-09-18 and end before
  2026-10-04T21:00Z, with 12 sessions replayed per product. **Every kind fails** on the fitted `beyond` absolute cell. Accepted
  against rejected continuation, with the decided counts: `session` GC 63/108 against 132/214
  (fail), ES 42/85 against 135/220 (fail), NQ 42/76 against 162/259 (fail); `prior_va` GC 24/49
  against 56/110 (fail), ES 41/71 against 16/28 (pass, spread 0.006), NQ 20/35 against 35/63
  (pass, spread 0.016); `prior_extremes` GC 32/65 against 14/27 (fail), ES 32/51 against 13/21
  (pass, spread 0.008), NQ 16/33 against 5/7 (insufficient). On `session`, the rejected runs
  continued more often than the accepted ones on all three products. NQ's sensitivity rows at
  20.5 give the same three verdicts. The replacement tests are in `holdout.md`, report-only. The
  overflow counter read 0 on each product before and after. Nothing is tuned from here.
  **The R8 overlap phase ran, and its report is wrong**, so it isn't committed: run
  2026-10-05T05:20:13Z to 05:23:59Z at `1ad151fd`, exit 0, the report parked at
  `<scratchpad>\r8-overlap-before-fix.md`. The report and the code show three defects.
  `_standing` lets a run with no end stamp (one still open when its session ends) stand at every
  later WAIT: gold's one WAIT of 2026-09-24T01:00Z lists session acceptances of 2026-09-08,
  2026-09-16, and 2026-09-22, and an ES WAIT of 2026-10-05T04:00Z, after the replayed window's end,
  lists acceptances of 2026-10-01 and 2026-10-02. The signals query joins `signal_events` with an
  inner join, which drops the 159 of 362 signals since 2026-09-01 that have no outcome row. And the
  report states no total and no reason against the plan's 15 WAITs. Measured read-only at `6dd9afba`
  on 2026-10-05: 21 WAITs since 2026-09-01 (ESU6 2, ESZ6 2, GCZ6 1, NQU6 13, NQZ6 3); 15 of them at
  or before premise 12's stamp of 2026-09-22T22:08Z (ESU6 2, NQU6 13, which is premise 12 exactly)
  and 6 after it. Read from `booksmart_data.signals` alone, no signal lies within 30 minutes of any
  of the 21 WAITs; the nearest is 50 minutes away, and the same query at 120 minutes returns 9
  signals at 6 WAITs, so the report's empty signals tables are right. Baseline for the fix at
  `1ad151fd`, measured 2026-10-05T05:31:59Z: 23 passed, ruff clean. The overflow counter read 0 on
  each product before and after the run.
  **Leg L2i, the fix for the R8 report**, six commits on the branch, pushed at `47b1c8cd`:
  `65ed37b0` (the red for what stands at a WAIT), `052848a6` (its green), `64c5edc4` (the red for
  the signals join), `3b3c826d` (its green), `0d5888f5` (the WAIT count against premise 12), and
  `47b1c8cd` (its report, `tasks/vp-upgrade-legs/l2i-report.md`). Verified by the session in
  `bs-vp-verify` on 2026-10-05: at `65ed37b0`, 3 failed and 23 passed, each failure the stub's
  `NotImplementedError`; at `64c5edc4`, 1 failed and 27 passed, the failure being the left join's
  own assert; at `47b1c8cd`, 28 passed, ruff clean on both files, and `--help` exits 0. The diff
  `1ad151fd..47b1c8cd` touches the script, its test file, and the report, and matches the brief.
  Contract check 10 prints 0 at `47b1c8cd`. The leg's OPEN is empty.
  **The R8 overlap, second run**, 2026-10-05T05:43:48Z to 05:54:05Z at `47b1c8cd`, exit 0,
  committed on the branch as `3b514c8d` (pushed). It took 10 minutes 17 seconds against 3 minutes
  46 seconds for the first run, with 0.49 GB of physical memory free at its start, so it passed
  the foreground limit and Claude Code moved it to the background, where it ended on its own. The
  report counts 21 WAITs since 2026-09-01: 15 by premise 12's stamp, which is that premise's
  count, and 6 after it. 17 of the 21 fall on a replayed session (GC 1 of 1, ES 2 of 4, NQ 14 of
  16). At 2 closes and 150 contracts, a `session` acceptance stands at 16 of the 17, a `prior_va`
  acceptance at 11, and a `prior_extremes` acceptance at 8, and the two count rules give the same
  count at every WAIT. The four WAITs with no replayed session: ESU6 at 2026-09-18T05:00Z and NQU6
  at 2026-09-18T04:00Z and 05:00Z name a September contract on a CME day with no September
  session in the replay, and ESZ6 at 2026-10-05T04:00Z fired after the window's end of
  2026-10-04T21:00Z. No signal lies within 30 minutes of any WAIT, of 362 signals read (GC 99, ES
  133, NQ 130), which agrees with the read-only measurement above. The overflow counter read 0 on
  each product before and after. Mine, as a reading: R8's WAIT holds only while the profile state
  isn't CONTINUATION, so a state built on a standing `session` acceptance would have lifted nearly
  every replayed WAIT. The report doesn't check that the acceptance is on the side price was
  extended to, so that reading is an upper bound.
  **Session e3's deploy ended** at 2026-10-05T06:09:41Z (its message; D627 is live), and the
  review got its all-clear for pytest and ruff after it.
  **The bar phase ran once, on gold, before either review returned**: 2026-10-05T06:11:35Z to
  06:21:09Z at `3b514c8d`, exit 0, 9 minutes 34 seconds, with the overflow counter at 0 on both reads.
  It reads an agreement of 0.727: 2,350 runs from trades, 2,292 from bars, 1,708 shared. Both
  reviews then found that this figure counts every run that has a close, where I21 asks for the
  runs at 2 closes and 150 contracts, and that it is measured one way. So the report isn't
  committed; it is kept at `<scratchpad>\bar-tier-GC-before-fix.md`. ES and NQ haven't run.
  Session `booksmart-terminal-e0` then raised an alarm on NQ's `event_queue_depth` under the
  host's load, and I told it that I hold every heavy run (a bar run, a replay phase, the full
  suite), read free memory and that queue before each start, start only with the queue back in the
  tens, and run one at a time. Session e3's advice, checked against
  `scripts/graphify_autoupdate.sh`: the Stop hook's graph rebuild runs 8 workers and skips while
  the directory `graphify-out/.update.lock` exists and is younger than 30 minutes.
  **Both reviews returned and are committed on main as `f5b1f094`** (pushed):
  `docs/vp-upgrade-l2-review.md` and `docs/vp-upgrade-l2-trace-review.md`, both round one on
  `102db4a3..3b514c8d`. The code review finds no blocker for the merge: a differential run of the
  acceptance rule at the base and at the head gives the same events on 1,200 random tapes. It has
  five majors and nine minors, and nine mutants that every test survives (A1, A3, S1, S2, S8, S9,
  S10, S11, and S19). The trace has four misreadings, three missing items, and two unasked ones.
  The two reports agree on the two findings that touch a number: the bar tier's agreement, above,
  and `prior_extremes`, which the holdout judges at 2 closes and 150 contracts on all three
  products because the fit chose no cell for it, under a column headed "fitted beyond cell". ES's
  `prior_va` verdict is read the same way.
  **Measured 2026-10-05T07:04Z, read-only:** `public.minute_bars` since 2026-06-30T21:00Z holds
  592 minutes with a bar of both ESU6 and ESZ6, 52 with both GCQ6 and GCZ6, and 547 with both NQU6
  and NQZ6. Those are the minutes the bar tier's coverage counts twice, and the minutes where the
  bar re-score races a session on two contracts' bars at once.
  **The fix brief is written:** `tasks/vp-l2-review-fix-brief-2026-10-05.md`, three parts for
  three legs in order, L2j, L2k, and L2l. Every value its tests assert, and every red state it
  names, was measured at `3b514c8d` from `bs-vp-verify` with three scratch scripts that touch no
  database (`<scratchpad>\brief_check.py`, `brief_check_tracker.py`, and `brief_check_pins.py`);
  `bs-vp-verify` is clean after them. Baselines at `3b514c8d`: the script's test file 28 passed,
  the four VP test files 116 passed.
  **Leg L2j returned and is verified** (2026-10-05T07:17Z): five commits on `vp-upgrade`, pushed,
  head `0fb09101`. `9ebcb2b8` is the red for the holdout's labels and its replacement table (13
  failed and 28 passed, re-run by the session in `bs-vp-verify`), `7a9e0a9e` its green (41
  passed), `610c8dba` the red for the report lines and the `--out` path (3 failed and 41 passed,
  re-run), `510b24fb` its green, and `0fb09101` the leg's report,
  `tasks/vp-upgrade-legs/l2j-report.md`. At the head the script's test file has 44 passed, ruff
  passes on both files, `--help` exits 0, contract check 10 prints 0, and the range touches
  nothing under `src/` or `tasks/vp-acceptance-replay/`. The session read the whole diff against
  Part A of the brief and found nothing to send back. Three things the leg chose, which the
  session accepts: `_rescore` still returns the table alone, because its test helper reads the
  rows from a fixed offset, and `_phase_bar` prints the re-score's cross-check line from a new
  constant `CROSS_CHECK_LINE`, which the guard also returns; a relative `--out` is joined to
  `ROOT_DIR`; and `_fit_product` carries `_cross_check` and `_window` under keys that `_phase_fit`
  drops before it writes `fit.json`. The leg did not run the fit, so the fit re-run is what shows
  that `fit.json` is unchanged. The leg's OPEN has two items. The brief's A1.5 splits the 13
  failures as six and seven; the true split is eight on the stubs and five on assertions, with
  the total right. Lines over 100 columns that predate the leg stay.
  **Measured 2026-10-05T07:07Z, read-only, on the R8 caveat:** the WAIT at
  2026-09-11T07:00:00.418213Z on NQ counts a `prior_va` acceptance whose accepting minute is
  06:59. `public.trades` holds only `backfill_vp` rows for NQU6 from 06:57 to 07:02 that day, each
  stamped on the minute, and no `live` row. The stored tape can't say whether the first print of
  07:00 arrived before the WAIT, so the decision row carries both figures for `prior_va`: 11 of
  17, or 10.
  **Host at 2026-10-05T07:16:59Z:** `event_queue_depth` over five minutes at most 20 on NQ, 8 on
  GC, 0 on ES; `queue_overflow_drops` 0 on all three; 0.52 GB of physical memory free. A graphify
  rebuild holds `graphify-out/.update.lock` since 07:08:50Z, so no phase has started.
  **The holdout is re-run and committed on the branch as `2facc1f0`** (pushed): 2026-10-05T07:23:01Z
  to 07:31:28Z from `bs-vp-verify` at `0fb09101`, `-Product all`, exit 0, the overflow counter 0
  on both reads, 12 sessions kept per product. Before the start the rebuild had let go of the
  lock, 1.28 GB was free, NQ's queue depth peaked at 60 over three minutes, and session e0 was
  told. Read against the committed report with `git diff`: all 54 accepted and rejected tallies
  are the same, and so is every spread, base rate, verdict, and reclaim count. What changed is
  what leg L2j asked for: the cross-check line under each product, the `cell source` column, the
  heading that says a verdict was read at 2/150 with no fitted cell (GC `prior_extremes`; ES
  `prior_va` and `prior_extremes`; NQ `prior_extremes`), the replacement table's rows, and the
  second kind verdict. The kind table now reads: `session` fail and fail; `prior_va` fail and
  fail; `prior_extremes` fail as read, insufficient with an unfitted product counted as
  insufficient. The replacement rows, report-only: a fitted cell beats both spreads at 2/150 on
  GC `session` (both rules) and ES `session` (the `minute` rule), and nowhere else.
  **Leg L2k returned and is verified** (2026-10-05T07:34Z): nine commits, pushed, `f4d7abd5` to
  `83f97a7a`. The session re-ran the three reds in `bs-vp-verify`: 5 failed and 43 passed at
  `f4d7abd5`, 2 failed and 48 passed at `d882031c`, 1 failed and 50 passed at `db269994`. At
  `83f97a7a` the script's test file has 51 passed, ruff passes, `--help` exits 0, contract check
  10 prints 0, and the range touches nothing under `src/` or `tasks/vp-acceptance-replay/`. The
  session read the script's whole diff against Part B and found nothing to send back. One point
  it checked beyond the brief: `_coverage` builds one print per bar where the bar replay spreads
  a bar's volume over its ticks, and `prints_from_bar` keeps the bar's total, so
  `_busiest_by_day` picks the same contract for both. The leg's OPEN changes no result:
  `_session_races` pools bar entries whose bare names match, so `GCZ6` and `GCZ6:COMEX` count as
  one contract, as the brief asked; the test helper `_rescored` changed in two lines, not one.
  **A merge would bring three files under `src/` to main**:
  `src/booksmart/indicators/volume_profile/acceptance.py` (24 lines) and the two new modules
  `src/booksmart/research/acceptance_replay.py` and `acceptance_scoring.py`. Session e0 runs a
  deploy from main in the CME break, 21:00Z to 22:00Z on 2026-10-05 (its message, which carries
  no operator authority here), so the ask for the merge names that deploy. e0 asks for no heavy
  job between 20:55Z and its "deploy ended" message.
  **Leg L2l returned and is verified** (2026-10-05T07:48Z): five commits, pushed, `f86f33c1` to
  `7caf110c`. At `7caf110c` in `bs-vp-verify` the script's test file has 62 passed and
  `tests/test_value_area_acceptance.py` has 32, ruff passes, `--help` exits 0, contract check 10
  prints 0, and the range touches nothing under `src/`. The script changes in one place: the
  holdout's day filter is now the function `_held_out`, the same expression moved, with 57 passed
  before and after and no test file edited in that commit. `_holdout_product` is its only caller.
  The leg's table has nine mutants and nine kills. The session applied three of them itself in
  `bs-vp-verify`, one at a time, each a one-line diff, and each failed the test the table names:
  A3 (`p <= edge`) failed `test_beyond_excludes_a_print_at_the_low_edge`; S9 (the day filter
  removed) failed `test_the_holdout_scores_only_minutes_from_the_first_held_out_day`; S8
  (`_on_contract` returns `True`) failed the two contract tests. After each revert `git status`
  printed nothing, and the two files then gave 94 passed. The leg's OPEN is empty.
  **The phase re-runs are done** (2026-10-05T08:21Z). Each ran from `bs-vp-verify` in the
  foreground, with the overflow counter 0 before and after and session e0 told. (a) **Parity**,
  07:50:36Z to 07:57:22Z at `7caf110c`, exit 0, `PARITY: PASS`. Recall, precision, and every count
  inside the universe are the committed report's: GC 0.958 and 0.945 on 623 of 665, ES 0.972 and
  0.958 on 471 of 549, NQ 0.994 and 0.973 on 332 of 533. New are the cross-check line and the
  unmatched replayed episodes per day. One column moved, `stored out`: GC 5 to 18, ES 5 to 11,
  NQ 6 to 12. Measured at 07:58Z: the stored-episode query has no upper bound, and between the
  two runs the live system opened 13 GC, 6 ES, and 6 NQ `BREAK_ACCEPT` episodes, all after the
  window's end at 2026-10-04T21:00Z. Committed `dc12dbf8`. (b) **The fit**, 07:59:15Z to
  08:02:37Z at `dc12dbf8`, exit 0. `fit.json` is the committed file: `git diff --quiet` exits 0
  and `git hash-object` gives the blob at HEAD, `5cb13abe` (the working file carries CRLF under
  `core.autocrlf`). Its last commit is still `720eccee`, so the holdout's fit stands. `fit.md`
  changes in the run stamp, the cross-check line, the window line, and one heading, and in no
  figure. Committed `b480e9f0`. (c) **The bar tier**, three runs at `b480e9f0`, each exit 0: GC
  08:03:36Z to 08:07:01Z, ES 08:10:14Z to 08:13:27Z, NQ 08:13:43Z to 08:15:57Z, joined in product
  order into `bar-tier.md`, three parts that each keep their own header. Runs accepted at 2
  closes and 150 contracts: GC 1,312 from trades, 1,298 from bars, 977 shared, which is 0.745 of
  the trade tier's and 0.753 of the bar tier's, agreement 0.745. ES 1,154, 1,181, and 893, which
  is 0.774 and 0.756, agreement 0.756. NQ 1,225, 1,291, and 959, which is 0.783 and 0.743,
  agreement 0.743. Each is below 0.90, so no product is re-scored from bars. Before the fix GC
  read 0.727 one way on ungated runs (2,350, 2,292, and 1,708). The coverage table now names
  each day's contract, and no day holds more than 1,381 bar minutes. Committed `6e118c72`. Before
  the ES run NQ's queue read 234 at 08:06Z, and the run waited three minutes for it. (d) **The
  R8 overlap**, 08:16:38Z to 08:20:51Z at `6e118c72`, exit 0. Every WAIT row and every standing
  acceptance is the committed report's. The cross-check line is new, and gold's signals read
  grow from 99 to 101. Committed `ca70fac2`. **The branch is at `ca70fac2`**, pushed, 74 commits
  ahead of `main`, and contract check 10 prints 0 there. The five phase reports of deliverable 7
  are all on the branch.
  **The gates on the branch head are green** (contract check 5, 2026-10-05T08:27Z). Run in
  `bs-vp-verify` at `ca70fac23375bffd9e28120a7d70df0cecaf0f19` with `PYTHONPATH=src`, 08:22:09Z
  to 08:27:30Z. `python -m pytest tests -q` ended
  `8757 passed, 1 skipped, 26 deselected, 242 warnings in 310.63s (0:05:10)`, exit 0.
  `python -m ruff check --no-cache src scripts tests` printed `All checks passed!`, exit 0. The
  worktree was clean after it. During the run the feed queue spiked for one minute twice (GC 126
  at 08:22Z, ES 417 at 08:25Z), each back to 0 in the next minute, and the overflow counter
  stayed 0 on all three products.
  **The gates on a trial merge are green** (2026-10-05T08:33Z). The commit is
  `a4c15c94f8b444f96f07dd7f956aef91831f8427`, `git merge --no-edit main` made on the detached
  head of `bs-vp-verify`: its parents are `ca70fac2` (the branch) and `7d8a159e` (`main` at
  08:28Z), it merged with no conflict, and no branch names it. Run with `PYTHONPATH=src`,
  08:29:03Z to 08:33:55Z. `python -m pytest tests -q` ended
  `9223 passed, 1 skipped, 26 deselected, 242 warnings in 283.96s (0:04:43)`, exit 0.
  `python -m ruff check --no-cache src scripts tests` printed `All checks passed!`, exit 0. The
  worktree is back at `ca70fac2` and clean. Since `7d8a159e`, `main` has gained only commits
  under `tasks/` and `docs/`, and `git merge-tree --write-tree main vp-upgrade` exits 0 at
  `27b712ed`. Contract check 10 prints 0 on `vp-upgrade`.
  **The decision row is D633**, `67c8c306` on main (pushed): every product verdict with its
  counts, both readings of `prior_extremes`, parity, the fit, the bar tier, the R8 overlap, the
  readings ruled out, the gates, the reviews, and the script defects the legs fixed. **The
  market finding is entry 8.76 of `docs/market-dynamics-ledger.md`**, `ba67fa9d` (pushed). It
  files one thing as not measured: after a rejected break of the session's own edge, price went
  on in the break's direction about six times in ten on all three products (0.617, 0.614, and
  0.625 against base rates near 0.51). That wasn't the question I15 fixed, so it is a candidate
  and not a result.
  **Contract checks at the close:** deliverables 1 to 5 and 7 are on the branch. Deliverables 6
  and 8 are withdrawn. Deliverable 9 is D633. Check 5 is the two gate runs above. Check 6: every phase report
  carries "zero mismatches for every kind and rule". Check 7: parity passes on each product.
  Check 8: `fit.json` is at `720eccee`, and `holdout.md` names it. Check 10 prints 0. Check 11 is
  D633's second column.
  **The merge is `91e011f3`** (2026-10-05T11:15Z, pushed): `git merge --no-ff vp-upgrade` in
  the main tree, parents `a2dd534a` and `ca70fac2`. Its tree is the one
  `git merge-tree --write-tree main vp-upgrade` printed just before
  (`0ae5445cf3dc8fa6e284320a43663af223704bb5`). Since the trial merge's base `7d8a159e`, `main`
  had gained only paths under `tasks/` and `docs/`, so the suite wasn't run again. On the merged
  tree the four merged test files pass (`152 passed in 4.29s`, exit 0) and
  `python -m ruff check --no-cache src scripts tests` prints `All checks passed!`. Session e0
  was told before the merge and sent the sha after it. Reverting: `git revert -m 1 91e011f3`.
- **NEXT (2026-10-05T11:17:16Z):** nothing of this plan is left. The next work is in NEXT of
  `tasks/vp-go-live-2026-10-04.md`. One thing to check there, and not here: whether the deploy
  of 2026-10-05, 21:00Z to 22:00Z, ran, because the merge ships in the first deploy from `main`
  after it. Earlier text of this line (2026-10-05T08:41:45Z): nothing runs and nothing is
  dispatched. **The next step is
  the operator's: a go in words for the merge of `vp-upgrade` into `main`.** The ask is made in
  the session's reply of this time, with the verdicts in a table. It names the three `src/`
  files and session e0's deploy of 2026-10-05 (21:00Z to 22:00Z, from `main`). D627 no longer
  needs naming: it has been live since 06:09Z. Measured at 08:46Z, the image
  (created 2026-10-05T00:46:58Z) holds every commit on `main` under the paths the Dockerfile
  copies, so the branch's three `src/` files and its script would be the only code a deploy
  from `main` adds, unless another session merges first. **On that
  go, in this order:** (1) if it is before 21:00Z, tell session `booksmart-terminal-e0` before
  merging; between 20:55Z and e0's "deploy ended" message, don't merge. (2) In the main tree,
  `git fetch origin`, then `git merge-tree --write-tree main vp-upgrade` must exit 0. (3) Read
  what `main` gained since `7d8a159e` with `git diff --name-only 7d8a159e main`. If any path is
  outside `tasks/` and `docs/`, run the full suite and ruff on a new trial merge in
  `bs-vp-verify` first, by the host rules below. (4) `git merge --no-ff vp-upgrade` with a
  written message that passes `scripts/hooks/commit-msg`, then push. (5) Record the merge
  commit in D633's last column, in this STATUS, and in `tasks/vp-go-live-2026-10-04.md`.
  **Without that go the branch stays as it is.** Steps 5 to 8 of the go-live each wait for their
  own go, and `tasks/vp-go-live-2026-10-04.md` carries my reading of what the verdicts leave of
  them. Earlier text of this line (2026-10-05T08:29:17Z): the trial merge's suite ran in the
  background, and then the close as far as the merge: the decision row, both STATUS blocks, the
  verdict rows in the go-live file, and the ask. Before that (2026-10-05T07:48:18Z): nothing is dispatched and no leg runs. **The phase re-runs go on
  from `bs-vp-verify`, now at `7caf110c`**, the branch head, one at a time: parity, then the fit,
  then the bar phase for GC, ES, and NQ (one product per run, joined in product order into
  `bar-tier.md`), then the R8 overlap if the host allows. The only script change since `2facc1f0`
  is the `_held_out` move, which only the holdout calls, so the holdout isn't run again. **The
  first re-run waits on the host.** With no run of this session's going, NQ's
  `event_queue_depth` read 311 at 07:42Z, 141 at 07:44Z, and 544 at 07:46Z, each back to 0 a
  minute later, and the overflow counter stayed 0. A background poll waits for a three-minute
  maximum under 100; the session then reads free memory, tells session e0, and starts parity with
  `<scratchpad>\run_vp_phase_verify.ps1 -Phase parity -Product all`. A re-run's report stays a
  working-tree change in `bs-vp-verify`, with a copy in the scratchpad, until the session commits
  it on the branch, path-scoped. Each re-run is read against the committed report with
  `git diff`: parity's figures must be the same and `fit.json` must not change by a byte, or the
  run is reverted and looked into. **Before every re-run:** free memory; NQ's
  `event_queue_depth` in the tens; no rebuild holding `graphify-out/.update.lock`; no run between
  13:25Z and 20:00Z, or after 20:55Z until e0's deploy has ended; one run at a time, in the
  foreground; and a message to session e0. What an interrupted re-run left:
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-verify" status --short`, and the exit code in
  `<scratchpad>\vp-phase-<name>-<product>.rc`. Then the full suite and ruff in the worktree,
  contract check 10 on the final head, the decision row, both STATUS blocks, the verdict rows in
  `tasks/vp-go-live-2026-10-04.md`, and the ask for the merge, which the session doesn't make
  without the operator's go in words. No second review round runs (DECIDED, 10).
  Earlier text of this line (2026-10-05T07:34:49Z): RUNNING from the push of that line: **leg L2l**, Part C of the
  fix brief (lines 1 to 88 and 804 to the end of `tasks/vp-l2-review-fix-brief-2026-10-05.md`),
  `sonnet-implementer-high` (Sonnet 5.5 at high), dispatched with the Agent tool. It works in the
  worktree `bs-vp-upgrade` on branch `vp-upgrade` and reads the code at
  `2facc1f0ee1e86c8f1474265e52a272f3f12c219` (cite with `git show 2facc1f0:<path>`). Scope: tests
  only, plus one refactor of the script (`_held_out`), in five commits: two tests in
  `tests/test_value_area_acceptance.py` for the tracker's default count rule; the fit's and the
  holdout's refusals; the refactor; the holdout's wiring and contract filter; then the report. It
  applies each of the nine mutants the review found alive (A1, A3, S1, S19, S2, S9, S10, S8, S11)
  in that worktree, shows its test fails, and reverts it. No database query, no docker command,
  and no phase run. Report: `tasks/vp-upgrade-legs/l2l-report.md` on the branch. What it left:
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade" log --oneline 2facc1f0..HEAD`, and
  the same `git -C` with `status --short --untracked-files=no`, which must print nothing or a
  mutant is still applied. On its return the session runs the two test files and ruff at the
  head in `bs-vp-verify` (62 passed in the script's test file), reads the whole diff with its
  nine-row table, re-applies two of the mutants itself as a spot check, and pushes. **The phase
  re-runs go on from `bs-vp-verify` at `2facc1f0`**, one at a time: parity, then the fit, then
  the bar phase for GC, ES, and NQ (one product per run, joined in product order into
  `bar-tier.md`), then the R8 overlap if the host allows. The runner is
  `<scratchpad>\run_vp_phase_verify.ps1 -Phase <name> -Product <name>`. A re-run's report stays
  a working-tree change in `bs-vp-verify`, with a copy in the scratchpad; the session commits it
  on the branch, path-scoped, only while no leg runs in `bs-vp-upgrade`. Each re-run is read
  against the committed report with `git diff`: parity's figures must be the same and `fit.json`
  must not change by a byte, or the run is reverted and looked into. **Before every re-run:**
  free memory; NQ's `event_queue_depth` in the tens; no rebuild holding
  `graphify-out/.update.lock`; no run between 13:25Z and 20:00Z, or after 20:55Z until e0's
  deploy has ended; one run at a time, in the foreground; and a message to session e0. What an
  interrupted re-run left:
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-verify" status --short`, and the exit code in
  `<scratchpad>\vp-phase-<name>-<product>.rc`. Then the need check for a second review round on
  the fix range (DECIDED), the full suite and ruff in the worktree, contract check 10, the decision
  row, and the ask for the merge, which the session doesn't make without the operator's go in
  words. Earlier text of this line (2026-10-05T07:17:32Z): RUNNING from the push of that line: **leg L2k**, Part B of the
  fix brief (lines 1 to 88 and 507 to 803 of `tasks/vp-l2-review-fix-brief-2026-10-05.md`),
  `sonnet-implementer-high` (Sonnet 5.5 at high), dispatched with the Agent tool. It works in the
  worktree `bs-vp-upgrade` on branch `vp-upgrade` and reads the code at
  `0fb09101b4d4bbc5b12d7560e8b7a7841857e8a8` (cite with `git show 0fb09101:<path>`). Scope:
  `scripts/replay_value_area_acceptance.py` and its test file, in nine commits: a red and a green
  for the bar tier's gated runs and its two-way agreement; a refactor that hands the re-score its
  cells by kind; a red and a green that race each bar session on its own contract; a refactor,
  a red, and a green for the signals table; then the report. No database query, no docker
  command, and no phase run. Report: `tasks/vp-upgrade-legs/l2k-report.md` on the branch. What it
  left: `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade" log --oneline 0fb09101..HEAD`,
  and the same `git -C` with `status --short --untracked-files=no`. On its return the session
  re-runs the three reds in `bs-vp-verify` (5 failed and 43 passed at commit 1; 2 failed and 48
  passed at commit 4; 1 failed and 50 passed at commit 7), runs the file's tests and ruff at the
  head (51 passed), reads the whole diff, and pushes. It moves `bs-vp-verify` only while no phase
  runs from it. Then **leg L2l**, Part C (lines 1 to 88 and 804 to the end), the same way: 62
  passed in the script's test file, two tests added to `tests/test_value_area_acceptance.py`, and
  a table of nine killed mutants. **The phase re-runs, from `bs-vp-verify` at `0fb09101`**, start
  when the graphify rebuild lets go of the lock: the holdout with `-Product all` first, which
  must run before the CME day rolls at 2026-10-05T21:00Z; then parity; then the fit. After L2k:
  the bar phase for GC, ES, and NQ, one product per run, and the R8 overlap if the host allows.
  The runner is `<scratchpad>\run_vp_phase_verify.ps1 -Phase <name> -Product <name>`. A re-run's
  report stays a working-tree change in `bs-vp-verify`; the session copies it into
  `bs-vp-upgrade` and commits it there, path-scoped, only while no leg runs there. Each re-run is
  read against the committed report with `git diff`: the holdout's and parity's figures must be
  the same, and `fit.json` must not change by a byte, or the run is reverted and looked into.
  **Before every re-run:** free memory; NQ's `event_queue_depth` in the tens; no rebuild holding
  `graphify-out/.update.lock` (the runner makes that directory for the run and removes it after);
  no run between 13:25Z and 20:00Z; one run at a time, in the foreground; and a message to
  session e0. What an interrupted re-run left:
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-verify" status --short`, and the exit code in
  `<scratchpad>\vp-phase-<name>-<product>.rc`. Then the need check for a second review round on
  the fix range (DECIDED), the full suite and ruff in the worktree, contract check 10, the decision
  row, and the ask for the merge, which the session doesn't make without the operator's go in
  words. Earlier text of this line (2026-10-05T07:04:19Z): RUNNING from the push of that line: **leg L2j**, Part A of the
  fix brief, `sonnet-implementer-high` (Sonnet 5.5 at high), dispatched with the Agent tool on
  `tasks/vp-l2-review-fix-brief-2026-10-05.md`. It works in the worktree `bs-vp-upgrade` on branch
  `vp-upgrade` and reads the code at `3b514c8d` (cite with `git show 3b514c8d:<path>`). Scope:
  `scripts/replay_value_area_acceptance.py` and its test file, in five commits: a red then a green
  for the holdout's labels and its replacement table; the same pair for the cross-check line, the
  unmatched replayed episodes per day, the fit's window line, and a relative `--out`; then the
  report. No database query, no docker command, and no phase run. Report:
  `tasks/vp-upgrade-legs/l2j-report.md` on the branch. What it left:
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade" log --oneline 3b514c8d..HEAD`, and
  the same `git -C` with `status --short --untracked-files=no`. On its return the session re-runs
  the two reds in `bs-vp-verify` (13 failed and 28 passed at commit 1; 3 failed and 41 passed at
  commit 3), runs the file's tests and ruff at the head (44 passed), reads the whole diff, pushes
  the branch, and moves `bs-vp-verify` to that head with `git checkout --detach`. **Then two
  lines of work at once.** (a) **Leg L2k**, Part B, then **leg L2l**, Part C, one after the other
  in `bs-vp-upgrade`, each with its base sha in the dispatch line. L2k ends at 51 passed in the
  script's test file. L2l ends at 62 passed there, adds two tests to
  `tests/test_value_area_acceptance.py`, and reports a table of nine killed mutants. (b) **The
  phase re-runs, from `bs-vp-verify`**, with copies of the two runner files that point at it
  (`<scratchpad>\run_vp_phase_verify.ps1` and `vp_phase_verify.py`), so a phase never measures a
  leg's half-written code. After L2j: the holdout with `-Product all`, which must run before the
  CME day rolls at 2026-10-05T21:00Z, because after that its window holds one more day; then
  parity; then the fit. After L2k: the bar phase for GC, ES, and NQ, one product per run, and the
  R8 overlap if the host allows. A re-run's report stays a working-tree change in `bs-vp-verify`;
  the session copies it into `bs-vp-upgrade` and commits it there, path-scoped, only while no leg
  runs there. Each re-run is read against the committed report with `git diff`: the holdout's and
  parity's figures must be the same, and `fit.json` must not change by a byte, or the run is
  reverted and looked into. **Before every re-run:** free memory; NQ's `event_queue_depth` in the
  tens; no rebuild holding `graphify-out/.update.lock` (the session then makes that directory for
  the run and removes it after, and it goes stale at 30 minutes); no run between 13:25Z and
  20:00Z; one run at a time, in the foreground; and a message to session e0. Which legs are done:
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade" log --oneline 3b514c8d..HEAD`. What
  an interrupted re-run left:
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-verify" status --short`, and the exit code in
  `<scratchpad>\vp-phase-<name>-<product>.rc`. Then the need check for a second review round on
  the fix range (DECIDED), the full suite and ruff in the worktree, contract check 10, the decision
  row, and the ask for the merge, which the session doesn't make without the operator's go in
  words. Earlier text of this line (2026-10-05T06:06:49Z): three lines of work; (1) and (2) are as
  written at 05:57:43Z,
  with what changed since stated here. **Session e3's deploy STARTED at 2026-10-05T06:01:09Z** at
  head `dfc8d79a` (its message), so the hold in (2) is in force until its "finished" message. At
  06:05Z I told the review of (1) to run no pytest and no ruff until I say the deploy has ended,
  and to queue its mutants in its report's status block; **the session owes it that all-clear**
  (SendMessage to agent `a3f7b3ab19e097989`). **(3) RUNNING from the push of this line: the
  request trace**, `opus-code-reviewer` (Opus 5.5 at high), dispatched with the Agent tool on the
  brief `tasks/vp-upgrade-l2-trace-brief-2026-10-05.md`. It follows the `trace-to-request` skill
  and not its defect checklist, over the range `102db4a3...3b514c8d`, reading files in
  `bs-vp-upgrade` at `3b514c8d` (cite with `git show 3b514c8d:<path>`) and never in
  `bs-vp-verify`, where the review's mutants are. Scope: every hunk of the range against the
  operator's words, the contract, the decisions, the legs, and the three fix briefs; `git` read
  commands only. Report: `docs/vp-upgrade-l2-trace-review.md` in the main tree, which
  `!docs/*-review.md` un-ignores. What it left: `ls docs/vp-upgrade-l2-trace-review.md`, and
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade" status --short --untracked-files=no`,
  which prints nothing when it edited nothing. Its findings go into the same fix brief as the
  review's. **(1) RUNNING since 05:57:43Z:
  the layer 2 code review**, `opus-code-reviewer` (Opus 5.5 at high), dispatched with the Agent
  tool on the brief `tasks/vp-upgrade-l2-review-brief-2026-10-05.md`. It reads the range
  `102db4a3..3b514c8d` in `bs-vp-verify`, detached at `3b514c8d` (cite with
  `git show 3b514c8d:<path>`). Scope: the eight code and test files of layers 1 and 2 with their
  direct callers and callees (I25); file-scoped pytest and mutants in `bs-vp-verify` only, with no
  full suite, no docker command, no database read, and no phase run. Report:
  `docs/vp-upgrade-l2-review.md` in the main tree, which line 228 of `.gitignore`
  (`!docs/*-review.md`) already un-ignores. What it left: `ls docs/vp-upgrade-l2-review.md`, and
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-verify" status --short --untracked-files=no`,
  which prints nothing when no mutant was left behind. **(2) HELD: the bar phase**, for session
  `booksmart-terminal-e3`, whose deploy of the signal removal (D627, on the operator's go of
  2026-10-05T05:30:51Z) waits for host memory. I told it at 05:55Z that I start nothing heavy
  before its "finished" message, and that if its memory bar still isn't met at 06:20Z it tells me
  and I run the bar phase then. The runs, at `3b514c8d`:
  `<scratchpad>\run_vp_phase.ps1 -Phase bar -Product GC`, then `ES`, then `NQ`, one product per
  run because three in one run may pass the 600-second limit of a foreground command; each run
  rewrites `bar-tier.md`, so the session keeps each product's report and joins the three in
  product order. No phase between 13:25Z and 20:00Z. Which phases are done:
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade" log --oneline 3b514c8d..HEAD`. What
  an interrupted phase left: the same `git -C` with `status --short tasks/vp-acceptance-replay`,
  and the exit code in `<scratchpad>\vp-phase-bar-<product>.rc`. Then the full suite and ruff in
  the worktree (the same hold applies), the review's findings as one fix brief, the decision row,
  and the ask for the merge. Earlier text of this line (2026-10-05T05:42:53Z): RUNNING from the
  push of this line: **the R8 overlap phase, second start**, at `47b1c8cd`, with `<scratchpad>\run_vp_phase.ps1 -Phase r8`, in the
  foreground. It writes `tasks/vp-acceptance-replay/r8-overlap.md`, report-only, and the session
  commits it on the branch once the report reads right: the WAIT total against premise 12, one
  summary row per WAIT, and the signals tables with the count they compared. Then `bar`, one
  product per run (`-Phase bar -Product GC`, then `ES`, then `NQ`), because three products in one
  run may pass the 600-second limit of a foreground command; each run rewrites `bar-tier.md`, so
  the session keeps each product's report and joins the three in product order. No phase between
  13:25Z and 20:00Z. Free physical memory was 0.49 GB of 15.7 GB at 05:42Z. Which phases are
  done: `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade" log --oneline 47b1c8cd..HEAD`.
  What an interrupted phase left: the same `git -C` with
  `status --short tasks/vp-acceptance-replay`, and the exit code in
  `<scratchpad>\vp-phase-<name>-<product>.rc`. Then the layer 2 close, which stops before the
  merge and asks for its go. Earlier text of this line (2026-10-05T05:35:05Z): RUNNING from the
  push of this line: **leg L2i**,
  `sonnet-implementer-high` (Sonnet 5.5 at high), dispatched with the Agent tool on the brief
  `tasks/vp-r8-standing-fix-brief-2026-10-05.md`. It works in the worktree `bs-vp-upgrade` on
  branch `vp-upgrade` and reads the code at `1ad151fd` (cite with `git show 1ad151fd:<path>`).
  Scope: `scripts/replay_value_area_acceptance.py` and its test file, in six commits (a red then a
  green for what stands at a WAIT; the same pair for the signals join; the WAIT count against
  premise 12; the report), with no database query, no docker command, and no phase run. Report:
  `tasks/vp-upgrade-legs/l2i-report.md` on the branch. What it left:
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade" log --oneline 1ad151fd..HEAD`, and
  the same `git -C` with `status --short`. On its return the session re-runs the two reds in
  `bs-vp-verify` (3 failed at commit 1, 1 failed at commit 3), runs the file's tests and ruff at
  the head (28 passed), reads the whole diff, then runs `<scratchpad>\run_vp_phase.ps1 -Phase r8`
  in the foreground and commits `r8-overlap.md` on the branch. Then `bar`, and no phase between
  13:25Z and 20:00Z. Free physical memory was 0.61 GB of 15.7 GB at 05:32Z, so the session reads
  it again before each phase run. Then the layer 2 close, which stops before the merge and asks
  for its go. Earlier text of this line (2026-10-05T05:19:31Z): RUNNING from the push of this
  line: **the R8 overlap phase**,
  at `1ad151fd`, with `<scratchpad>\run_vp_phase.ps1 -Phase r8`, in the foreground. It writes
  `tasks/vp-acceptance-replay/r8-overlap.md`, report-only. Then `bar`, each report committed on
  the branch before the next phase, and no phase between 13:25Z and 20:00Z. Which phases are done:
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade" log --oneline 1ad151fd..HEAD`. What an
  interrupted phase left: the same `git -C` with `status --short tasks/vp-acceptance-replay`. Then
  the layer 2 close, which stops before the merge and asks for its go. Earlier text of this line
  (2026-10-05T05:15:09Z): RUNNING from the push of this line: **the holdout phase**, at
  `720eccee`, with `<scratchpad>\run_vp_phase.ps1 -Phase holdout`, in the foreground. It reads
  `fit.json` as committed in `720eccee` and writes `tasks/vp-acceptance-replay/holdout.md`. Then
  `r8` and `bar`, each report committed on the branch before the next phase, and no phase between
  13:25Z and 20:00Z. Which phases are done:
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade" log --oneline 720eccee..HEAD`. What an
  interrupted phase left: the same `git -C` with `status --short tasks/vp-acceptance-replay`. No
  tuning once the holdout is read. Then the layer 2 close, which stops before the merge and asks
  for its go. Earlier text of this line (2026-10-05T05:11:21Z): RUNNING from the push of this
  line, on the operator's "continue
  until finish" (`tasks/operator-rulings.md`, 2026-10-05): **the fit phase, third start**, at
  `acb927e3`, with `<scratchpad>\run_vp_phase.ps1 -Phase fit`, this time in the foreground, because
  Claude Code stops a background run when the host is short of memory and the session is idle
  (1.8 GB of 15.7 GB free at 05:11Z). Then `holdout`, `r8`, and `bar` as the text below says, each
  report committed on the branch before the next phase, and no phase between 13:25Z and 20:00Z.
  Which phases are done:
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade" log --oneline acb927e3..HEAD`. What an
  interrupted phase left: the same `git -C` with `status --short tasks/vp-acceptance-replay`. Then
  the layer 2 close, which stops before the merge and asks for its go. Earlier text of this line
  (2026-10-05T01:22:10Z): WAITING on the operator's word to start the fit phase again;
  nothing runs. Claude Code's notice says the session doesn't restart a run it stopped for memory
  until asked. The command, once asked: `<scratchpad>\run_vp_phase.ps1 -Phase fit`, at `acb927e3`,
  then the text below from "then `holdout`". Earlier text of this line (2026-10-05T01:20:27Z):
  RUNNING from the push of this line: **the fit phase again**, at
  `acb927e3`, then `holdout`, `r8`, and `bar`, each started by the session with
  `<scratchpad>\run_vp_phase.ps1 -Phase <name>` in the worktree `bs-vp-upgrade`, each report
  committed on the branch before the next phase starts (`fit.json` and `fit.md` before the holdout
  reads them). Which phases are done:
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade" log --oneline acb927e3..HEAD`. What
  an interrupted phase left: the same `git -C` with `status --short tasks/vp-acceptance-replay`,
  and the exit code in `<scratchpad>\vp-phase-<name>.rc`. No phase runs between 13:25Z and 20:00Z
  on 2026-10-05. No tuning after the holdout is read. A crash in a phase that has never run is
  handled as the fit's was: the cause first, then a red and a green through a brief. Then the layer
  2 close, which stops before the merge. Earlier text of this line (2026-10-05T01:12:48Z): RUNNING
  from the push of this line: **leg L2h**,
  `sonnet-implementer-high` (Sonnet 5.5 at high), dispatched with the Agent tool on the brief
  `tasks/vp-phase-wiring-fix-brief-2026-10-05.md`. It works in the worktree `bs-vp-upgrade` on
  branch `vp-upgrade` and reads the code at `4fbc3627` (cite with `git show 4fbc3627:<path>`).
  Scope: `scripts/replay_value_area_acceptance.py` and its test file, in nine commits (a red
  then a green for the pooling; the same pair for the fit medians; a prefactor; the same pair for
  the bar re-score; the holdout heading; the report), with no database query, no docker command, and no
  phase run. Report: `tasks/vp-upgrade-legs/l2h-report.md` on the branch. What it left:
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade" log --oneline 4fbc3627..HEAD`, and
  the same `git -C` with `status --short`. On its return the session re-runs the three reds in
  `bs-vp-verify` (2 failed each, at commits 1, 3, and 6), runs the file's tests and ruff at the
  head (23 passed), reads the whole diff, then starts `fit` again and goes on as the text below
  says. Earlier text of this line (2026-10-05T00:55:20Z): RUNNING from the push of
  this line: **the fit phase**, then `holdout`, `r8`, and `bar`, each started by the session with
  `<scratchpad>\run_vp_phase.ps1 -Phase <name>` in the worktree `bs-vp-upgrade`, each report
  committed on the branch before the next phase starts (`fit.json` and `fit.md` before the holdout
  reads them). Which phases are done:
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade" log --oneline 4fbc3627..HEAD`. What an
  interrupted phase left: the same `git -C` with `status --short tasks/vp-acceptance-replay`, and
  the exit code in `<scratchpad>\vp-phase-<name>.rc`. No phase runs between 13:25Z and 20:00Z on
  2026-10-05. No tuning after the holdout is read. Then the layer 2 close, which stops before the
  merge. Earlier text of this line (2026-10-05T00:48:52Z): RUNNING from the push of this line: **the parity phase**, at
  `12fe1d46` in the worktree `bs-vp-upgrade`, started by the session with
  `<scratchpad>\run_vp_phase.ps1 -Phase parity` (read-only against production; psql runs from the
  main tree, so `.env.prod` is never copied). It rewrites `tasks/vp-acceptance-replay/parity.md` on
  the branch. What it left: `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade" status
  --short tasks/vp-acceptance-replay`, and the exit code in `<scratchpad>\vp-phase-parity.rc`. The
  session commits the report on the branch, then goes on to `fit` only if the report ends
  `PARITY: PASS`. Under 0.90 on any product, the work stops at the report (check 7). Then `fit`,
  `holdout`, `r8`, and `bar`, each report committed before the next phase; no phase runs between
  13:25Z and 20:00Z on 2026-10-05. Then the layer 2 close, which stops before the merge. Earlier
  text of this line (2026-10-05T00:38:58Z): RUNNING from the push of this line: **leg L2g**,
  `sonnet-implementer-high` (Sonnet 5.5 at high), dispatched with the Agent tool on the brief
  `tasks/vp-overflow-exclusion-brief-2026-10-05.md`. It works in the worktree `bs-vp-upgrade` on
  branch `vp-upgrade` and reads the code at `05924dde` (cite with `git show 05924dde:<path>`).
  Scope: `scripts/replay_value_area_acceptance.py` and its test file, in four commits (prefactor,
  red, green, report), with no database query, no docker command, and no phase run. Report:
  `tasks/vp-upgrade-legs/l2g-report.md`, on the branch. What it left:
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade" log --oneline 05924dde..HEAD`. When
  it returns, the session re-runs its red in `bs-vp-verify`, then runs the phases in order with
  `<scratchpad>\run_vp_phase.ps1 -Phase parity`, then `fit`, `holdout`, `r8`, and `bar`, and commits
  each report before the next phase. Parity under 0.90 on any product stops the work at the parity
  report (check 7). No phase runs between 13:25Z and 20:00Z on 2026-10-05 (OPEN 11 of
  `tasks/queue-overflow-fix-2026-10-04.md`). Then the layer 2 close, which stops before the
  merge. The merge waits for the operator's go in words. Earlier text of this line
  (2026-10-04T20:01:34Z): the operator's answers to Q1 to Q4 of
  `tasks/vp-go-live-2026-10-04.md`. Q2 there is OPEN item 5 here, and D622's deploy of
  2026-10-04T09:47Z (`tasks/queue-overflow-fix-2026-10-04.md`) is new since this line was last
  written. Earlier text of this line (2026-09-28T07:44:06Z): nothing runs. The diagnosis (read-only, `bs-vp-verify` left
  clean) found: 57 of NQ's 59 unmatched stored keys and 68 of its 77 unmatched replayed keys fall
  inside `feed.queue_overflow_drops` spans that hold 41.6% of NQ's universe; the stored tape is
  complete there (tape over bar volume 1.006). Ruled out: backfill double counting, replay timing,
  NQ's 5-point bins alone, reconnects, and queue lag past the 21:00Z reset. Its proposed fix drops
  every key inside an overflow span from both sides of parity in
  `scripts/replay_value_area_acceptance.py`, with spans picked by the live counter; predicted NQ
  0.991 / 0.961 on 225 of 385 stored episodes; GC and ES rise too, and still pass. My recommendation
  (D298): take that exclusion, since parity tests replay code against live code and the overflow
  is lost data, not a code mismatch; and treat NQ's overflow as its own defect, read first by D594's
  step 5.5 after 16:00Z (`tasks/plan-bbo-sampling-2026-09-22.md`), since NQ still dropped 743
  events at 06:58Z today. The exclusion changes what contract check 7 counts, so it waits for the
  operator (OPEN item 5). Earlier text of this line (2026-09-28T06:45:04Z; first typed as 06:58Z): RUNNING from the push of this line: the NQ parity diagnosis, a
  read-only Opus 5.5 subagent dispatched by the session under the operator's go of 2026-09-28
  ("run items 1-5", `tasks/operator-rulings.md`; the go to diagnose and then continue is my reading,
  D298). It reads the code at `d390e13e` (`bs-vp-verify`, detached; cite with
  `git show d390e13e:<path>`) and the parity report `05924dde`. Scope: why NQ's recall and
  precision fall under 0.90 while GC's and ES's pass, by the `diagnose` skill (Phase 0 grep,
  a probe, 3 to 5 ranked hypotheses, the control), with read-only database reads and probes
  that write only to the scratchpad; no edit to any tracked file but its report, no commit, and
  `parity.md` not overwritten. Report `tasks/vp-acceptance-replay/nq-parity-diagnosis.md`.
  Shows what it left: `ls tasks/vp-acceptance-replay/nq-parity-diagnosis.md`. Then the session
  commits the report, turns the cause into a red-then-green fix brief on Space Bunny, re-runs
  parity, and continues the fit, holdout, R8, and bar phases. Earlier text of this line: nothing
  runs. The operator decides what follows the NQ parity failure; the plan's rule is that no fit
  runs. `bs-vp-verify` stays until then.
- **DECIDED:** the Decisions section, I1 to I27. **2026-09-27, mine:** the go is my reading of
  "continue down the list" with "i want these plans all done in 24 hours", and it reaches layers 1
  and 2 (OPEN item 1); layer 3 needs its own revision. So "Layer 1 close" skips steps 4 and 6, and
  the layer 2 close reviews and merges both layers. OPEN items 2 and 3 are design text for the
  operator and don't block layers 1 and 2. **Mine, 2026-09-27T19:15Z:** the phases run from
  `<scratchpad>\vp_phase.py`, which imports the worktree's code and points `replay_ledger.ROOT`
  at the main tree, so `docker compose --env-file .env.prod` finds the file where it lives and
  `.env.prod` is never copied into a worktree; `<scratchpad>\run_vp_phase.ps1 -Phase <name>`
  launches it. The committed script is unchanged by this. **2026-10-05:** parity leaves the queue
  overflow spans out, on both sides (D626; the operator went with a recommendation of mine, D298).
  **Mine, 2026-10-05:** the stored span that decides which replayed keys count toward precision is
  read off the unfiltered stored keys, because it says when the live code ran for an instrument and
  an overflow doesn't change that; the brief's third test pins it. The exclusion gets no review of
  its own: its commits lie inside the range the layer 2 close reviews before the merge, which is the
  critical point. The runner is rebuilt in this session's scratchpad with the same two files. The
  overflow counter is read before and after each phase run, since the phases now run with the
  market open, and a rise is reported. **Mine, 2026-10-05T01:12Z, the fix for the fit crash (leg
  L2h):** the pooling lives in the script, not in the research modules: a verdict kind's runs
  travel with the member level they were judged against, and `scored_runs` and `reclaims` are
  called per member, so each fixed level keeps its own away side. The r8 standing list and the bar
  tier's run keys take a fixed level's away-side runs only, since those are the runs the kind
  scores. The holdout and the bar re-score read the fit window's medians from `fit.json`, with the
  slot keys turned back into integers, and with no fallback to their own window; a product missing
  from `fit.json` is a `KeyError` in the holdout. The bar re-score replays from the bars and scores
  a cell only on its own count rule's runs. Measured 2026-10-05, read-only, behind that:
  `public.trades` on 2026-07-15 holds 29,536 GC rows, all of source `backfill_vp`, and no ES or NQ
  row, so a July re-score through the trades table would score synthetic prints or nothing. The
  medians' wiring into `_holdout_product` and `_phase_bar` has no test; the diff and the first real
  run are its check. These four defects are on a measurement script that isn't merged, so they get
  no `Dnnn` row of their own; the layer 2 close's row names them. The fix gets no review of its
  own, for the reason the exclusion got none. **Mine, 2026-10-05T05:35Z, the fix for the R8 report
  (leg L2i), which is my reading of I20:** an acceptance stands at a WAIT only inside the session
  it was accepted in, so a run with no end stamp stands to the end of that session and no further.
  A minute's close is known when the minute ends, so the accepting minute and the minute that ended
  the run are both read one minute on; every WAIT is stamped within seconds of the top of an hour,
  which is where that minute decides the answer. The report lists each WAIT with its standing
  acceptances on each kind and count rule, where the first version listed each run once. A WAIT
  whose contract had no replayed session on its CME day reads `no` and counts nothing, so its zero
  isn't read as "nothing stood". The signals query takes a left join, and the signals table says
  how many signals it compared. The report states the total against premise 12's 15. These three
  defects get no `Dnnn` row either, for the reason leg L2h's got none. **Mine, 2026-10-05T05:57Z:**
  the review goes out before the bar phase and the full suite, where the layer 2 close lists it
  after them, because the bar phase is held for another session's deploy and the review reads the
  same code either way. If the bar phase's first run needs a code fix, that fix lands after the
  reviewed head and gets a need check of its own. The reviewer applies mutants only in
  `bs-vp-verify`, because the phases run from `bs-vp-upgrade` and a mutant there would be
  measured. The bar phase and the full suite yield to session e3's deploy: it has the operator's
  go, it is gated on host memory, and a phase run takes memory and database time. **Mine,
  2026-10-05T06:06Z:** the request trace (`trace-to-request`) runs as a leg of its own and not in
  this session, because the skill prefers a context that doesn't hold the reasons each line was
  written, and the range is about 3,900 lines. No defined agent is for a trace, so it goes to
  `opus-code-reviewer`, which pins Opus 5.5 at high, on a brief that replaces its defect checklist
  with the skill. It runs beside the review so that one fix brief carries both sets of findings.
  While session e3's deploy runs, the review holds its pytest runs, and this session makes no
  commit that touches anything but `tasks/`; `scripts/deploy.ps1` reads the head once, at its
  start.
  **Mine, 2026-10-05T07:04Z, the fixes from the two reviews.** These are coding decisions on a
  measurement script that isn't merged, so the layer 2 close's row names the defects. (1) One
  brief, three parts, three legs in order in `bs-vp-upgrade`: L2j for the holdout's labels and the
  missing report lines, L2k for the bar tier and the cut in the R8 signals table, L2l for the pins
  on the nine live mutants. The phases re-run from `bs-vp-verify`, detached at the pushed code
  head, so a re-run goes on while a later leg codes. That reverses the 05:57Z rule on mutants: L2l
  applies and reverts its mutants in `bs-vp-upgrade`, because no phase runs from there any more.
  (2) The routing ruling of 2026-10-05 (`bab53de5`) binds the brief: it types the tests and the stubs
  and names each file, symbol, and behaviour; it doesn't write the implementation. (3) The race
  path of the fit and the holdout stays byte for byte: `_race_series` and `_races` don't change,
  and only the bar re-score races each session on its own contract. Gold's fit and holdout pool
  every gold contract (`None` in `FIT_CONTRACT` and `HOLDOUT_CONTRACT`). That stays, as a limit the
  row records, with a trigger: a fit or holdout window that holds two gold contracts, next at the
  roll off GCZ6 in late November 2026. L2l's pin on `_on_contract` covers the filter ES and NQ
  rely on. (4) The bar tier's agreement is the smaller of the two shares. That is my reading of
  I21 and the stricter one; the shipped figure was the trade tier's share alone. (5) The holdout
  gets labels and no change to any verdict. Each row says whether the fit chose its cell, and the
  kind table carries a second kind verdict that counts a product with no fitted cell as
  insufficient, because I15 names no verdict for that case. So `prior_extremes` has two readings,
  fail as shipped and insufficient under the strict one, and neither is a pass. (6) The replacement
  table now computes I15's test (a fitted cell against both the `minute` and the `beyond` spread at
  2 and 150), says "no fitted cell" where there is none, names a tie, and adds `minute` against
  `beyond` at their fitted cells. It stays report-only. (7) Not changed, each with its reason for
  the row. The first held-out day's prior levels come from thin Z6 tape (the review's m7, the
  trace's M4): no kind verdict can move on it, because gold fails `prior_va` and `prior_extremes`
  alone, and its trigger is the next plan revision's holdout. The hard stop on a cross-check
  mismatch (m2) is the design. `_parity_precision` can only lower precision, so parity's figure is
  a lower bound (m8). The trace's U2 is harmless and tested. (8) A report that can't be re-run
  before 21:00Z, or at all, stays as committed; the row then says that it predates the new lines
  and cites the mechanism, which is that the script exits 1 before it writes a report on any
  cross-check mismatch. (9) The fix lands after the reviewed head, so it gets a need check for a
  second and last review round once the three legs are in. **(10) 2026-10-05T07:48Z, mine: no
  second review round.** The need check on the fix range `3b514c8d..7caf110c`: it changes the
  measurement script, its tests, two tracker tests, and reports. It touches nothing under `src/`,
  so nothing in it reaches the running system, and a revert undoes it. Its correctness is shown
  without a reviewer: each behaviour change has its red commit before its green; the holdout
  re-run gave the same 54 tallies; each of the nine mutants the review found alive now fails a
  named test, and the session re-applied three; and the session read each leg's whole diff
  against the brief. What is still to show is the bar tier's new figures and `fit.json` byte for
  byte, and the re-runs show those, not a reviewer.
  **2026-10-05, mine: the merge is a merge commit, and the branch isn't rebased.** Step 6 of
  "Layer 1 close" says to rebase onto `main` and merge with `--ff-only`. It was written for a
  branch of a few commits. The branch now has 74 pushed commits and `main` is 463 ahead of
  their base, so a rebase would mint 74 new shas. The records cite the old ones: `holdout.md`
  names the `fit.json` commit `720eccee` (contract check 8), and D626, D633, the review report,
  and both STATUS blocks cite branch shas. After a rebase none of those would be reachable from
  `main`. The gates also ran on the tree a merge commit makes (`a4c15c94`), and a rebased
  branch would need them again. Need check for a review of the merge itself: not needed, because
  `docs/vp-upgrade-l2-review.md` covered the range and the merge had no conflict.
- **OPEN:**
  1. **The go, and how far it reaches.** Layer 1 alone, or layers 1 and 2. Layer 3 needs its own
     plan revision, and its deploy needs the operator's go.
  2. **The close source (I6) departs from the design's text.** Section 4.5 says each minute's
     close comes from the bars. This plan takes the last live trade, because that's the price the
     live rule judges and GC's bar close differs from it in one minute in five (premise 5). The
     design text is the operator's to change.
  3. Design section 9 items 5 (R8's wording and the ladder on the chart), 6 (the three texts),
     7 (D582's delete branch), and 8 (F8b as its own go). Item 4 was closed on 2026-09-25.
  4. **Corrected 2026-09-23:** this item said any deploy was held by D589's C1 and Q1. D581, the
     filing guard that hold existed for, went live at the 2026-09-23 09:48:25Z recreate with C1 and
     Q1 still unanswered, so the hold no longer blocks anything. Any deploy waits for the
     operator's go. Nothing in layers 1 and 2 deploys.
  5. **NQ fails parity (2026-09-27).** Recall 0.847 and precision 0.809 against the 0.90 bar
     (contract check 7). The fit, holdout, R8, and bar phases don't run until it passes. The
     operator's go of 2026-09-28 sends it to diagnosis and a fix (NEXT). **Diagnosed 2026-09-28:**
     the live queue overflow, not the replay. The operator decides whether parity excludes overflow
     spans (my recommendation, NEXT) or waits for post-D594 sessions. **Closed 2026-10-05:** parity
     excludes the spans (D626; the operator went with my recommendation). What stays open is
     whether the rerun reaches 0.90 on each product. **It does (2026-10-05):** GC 0.958/0.945,
     ES 0.972/0.958, NQ 0.994/0.973 (`parity.md` at `dc12dbf8`, `PARITY: PASS`). Item closed.
  6. **The merge of `vp-upgrade` into `main` (2026-10-05).** It waits for the operator's go in
     words. NEXT carries the procedure. Reverting it afterwards is `git revert -m 1` of the merge
     commit. **Closed 2026-10-05:** the go came, and the merge is `91e011f3`.
  7. **What follows the verdicts (2026-10-05).** No kind passes (D633), so each later step of
     the go-live reads differently from how it was written. My reading is in
     `tasks/vp-go-live-2026-10-04.md`, "What the holdout leaves of steps 5 to 8". Every choice in
     it is the operator's.

## CONTRACT

**FROZEN:** 2026-09-27

**AMENDED:** D626 check 7 judges parity on the episodes outside the live feed's queue overflow
spans, dropped from both sides; the 0.90 bar stays (2026-10-05).

**Deliverables**

1. S1: the acceptance tracker takes a count rule, defaulting to today's behaviour, with no test file
   touched.
2. S1b: `scripts/score_ledger_output.py` names both overrides it forces (D589 C5).
3. S2: the `beyond` count rule, red test committed first, then green, then the mutation pass M0 to
   M6.
4. `src/booksmart/research/acceptance_replay.py` with `tests/research/test_acceptance_replay.py`,
   red first.
5. `src/booksmart/research/acceptance_scoring.py` with `tests/research/test_acceptance_scoring.py`,
   red first.
6. Withdrawn 2026-09-25: R7 option 1 goes to the candlestick specialist's H12 deny (operator
   ruling), so `src/booksmart/research/repeat_calls.py` isn't built.
7. `scripts/replay_value_area_acceptance.py` with `tests/scripts/test_replay_value_area_acceptance.py`,
   and its five phase reports under `tasks/vp-acceptance-replay/`.
8. Withdrawn 2026-09-25 with deliverable 6: no `scripts/screen_repeat_calls.py` and no
   `r7-screen.md`.
9. A `Dnnn` row in `docs/work-inventory.md` carrying every verdict with its n.

**Checks that decide done**

1. After S1, `python -m pytest tests/test_value_area_acceptance.py tests/episodes/test_break_accept.py -q`
   reports 56 passed, and `@(git diff --name-only <S1>^ <S1> -- tests).Count` prints 0.
2. S2's red commit precedes its green commit. At the red commit the acceptance test file reports
   5 failed and 25 passed, and each failure is a `ValueError` naming the count rule.
3. Every mutant in every leg's table is applied, killed by the test named for it, and reverted,
   with the output pasted in that leg's report.
4. Each layer 2 module's red commit (its tests plus stubs raising `NotImplementedError`) precedes
   its green commit.
5. At each layer close the dispatching session runs `python -m pytest tests -q` and
   `python -m ruff check --no-cache src scripts tests`, with `PYTHONPATH=src`, and pastes both.
6. The parity phase's cross-check reports zero mismatches for every kind and rule.
7. Parity recall and precision are each at least 0.90 for each product, or the work stops at the
   parity report. Both are judged on the episodes outside the live feed's queue overflow spans
   (D626).
8. `fit.json` is committed before the holdout phase runs, and `holdout.md` names that commit.
9. Withdrawn 2026-09-25 with deliverables 6 and 8.
10. At each layer close,
    `@(git diff --name-only <base> HEAD -- src/booksmart/main.py src/booksmart/core src/booksmart/episodes src/booksmart/products src/booksmart/indicators/volume_profile/tracker.py src/booksmart/indicators/volume_profile/config.py config skills alembic).Count`
    prints 0.
11. The `Dnnn` row records each verdict with its n, and the readings ruled out.

**Anti-goals**

- No edit to `config/`, `skills/`, `alembic/`, `src/booksmart/main.py`, `src/booksmart/core/`,
  `src/booksmart/episodes/`, `src/booksmart/products/`, `VolumeProfileConfig`, or the tracker's
  construction site. No `BaseFeed` or `BaseOptionsFeed` edit. No `.env` write.
- No deploy, no image build, no container restart, and no bare `npm run build`.
- `scripts/score_ledger_output.py` changes only by S1b.
- No tuning once the holdout is read: no change to the grid, windows, distances, or floors after
  `holdout.md` exists. A change is a new plan revision with a new holdout period.
- No leg queries the database, and no leg command runs longer than 120 s.
- No layer 3 work, no F8b, no R7 filter, and no change to any shipped instance's behaviour.

## Premises

Labels are measured, mechanism, or observed. A query named `Qn` is written out in full under
"Premise queries". Row times are UTC on 2026-09-22.

| # | Claim | Label | Evidence | When |
| --- | --- | --- | --- | --- |
| 1 | Stored `BREAK_ACCEPT` episodes opened on or after 2026-09-02 number 1,025 | measured | Q1, Q1b | 22:08Z |
| 2 | Their verdicts are ES 1 EXPIRED, 141 INVALIDATED, 176 PROMOTED; GC 173 INVALIDATED, 218 PROMOTED; NQ 1 EXPIRED, 143 INVALIDATED, 172 PROMOTED | measured | Q1 | 22:08Z |
| 3 | EXPIRED decided 2 of those 1,025, so the deadline stays out of the fit grid | measured | Q1 | 22:08Z |
| 4 | By instrument and side (LONG/SHORT) they are ESU6 159/77, ESZ6 67/15, GCZ6 184/207, NQU6 137/127, and NQZ6 43/9 | measured | Q1c | 22:31Z |
| 5 | On CME day 2026-09-10 the bar close equals the last live trade's price in 1,045 of 1,059 ESU6 minutes, 858 of 1,074 GCZ6 minutes, and 1,044 of 1,060 NQU6 minutes | measured | Q2 | 22:08Z |
| 6 | That day no minute with a live trade lacked a bar | measured | Q2, last column 0 | 22:08Z |
| 7 | `minute_bars.timestamp` is the minute's start | measured | Q3: the bar high equals the same minute's trade maximum in 39, 35, and 39 of 41 minutes, and the previous minute's in 2, 1, and 0 | 22:08Z |
| 8 | `backfill_vp` rows carry 26.3% of ESU6, 35.4% of ESZ6, 14.5% of GCZ6, 25.2% of NQU6, and 34.6% of NQZ6 volume since 2026-09-01T21:00Z | measured | Q4 | 22:08Z |
| 9 | Aggregated (minute, price) rows since 2026-09-01T21:00Z: ESU6 101,812, ESZ6 24,729, GCZ6 367,169, NQU6 443,740, NQZ6 123,346 | measured | Q5 | 22:08Z |
| 10 | ESU6 fell from 641,802 contracts on 09-14 to 6,856 on 09-18, while ESZ6 rose from 1,859 on 09-17 to 1,258,401 on 09-18 | measured | Q6 | 22:08Z |
| 11 | NQU6 fell from 265,016 on 09-14 to 2,724 on 09-18, while NQZ6 rose from 1,324 on 09-17 to 479,526 on 09-18 | measured | Q6 | 22:08Z |
| 12 | R8's WAIT fired on 15 of 1,051 directive cycles since 2026-09-01: ESU6 2, NQU6 13, all others 0 | measured | Q7 | 22:08Z |
| 13 | On the key join, signals since 2026-09-01 with outcomes number 103 outside the in-sample week (44 repeats) and 38 inside it (13 repeats) | measured | Q8k | 22:31Z |
| 14 | Joining outcomes on `signal_code` alone attaches 176 STOP_HIT rows where the key join attaches 119 | measured | Q12b | 22:31Z |
| 15 | `signal_events` since 2026-09-01 holds only STOP_HIT and TARGET_HIT, 119 each | measured | Q12a | 22:31Z |
| 16 | `signal_events.target_index` is 0-based: TARGET_HIT rows carry 0, 1, and 2 in 55, 36, and 28 rows | measured | Q14 | 22:34Z |
| 17 | `signals.signal_type` since 2026-09-01 is LONG (121) or SHORT (104) only | measured | Q8b | 22:08Z |
| 18 | Rows 554 to 557 are NQU6:CME LONG signals on 2026-09-14 at 18:10, 18:30, 18:50, and 19:10 UTC | measured | Q9 | 22:08Z |
| 19 | Rows 577 to 580 are GCZ6:COMEX SHORT signals on 2026-09-16 at 14:10, 14:20, 14:40, and 14:50 UTC | measured | Q9 | 22:08Z |
| 20 | September's median stop and first-target distances are ES 5.375 and 5.375, GC 6.1 and 6.1, and NQ 20.5 and 20 | measured | Q11 | 22:31Z |
| 21 | None of the three product containers carries a `VOLUME_PROFILE*` variable | measured | Q10 | 22:08Z |
| 22 | The host has no `.env` at the repo root and no `VOLUME_PROFILE*` variable in its shell | measured | `Test-Path .env` returned False; `@(Get-ChildItem Env: \| Where-Object Name -like 'VOLUME_PROFILE*').Count` returned 0 | 22:35Z |
| 23 | `VolumeProfileSettings` reads `VOLUME_PROFILE_*` from the environment and from `.env` | mechanism | `src/booksmart/config.py:803` | 22:35Z |
| 24 | Every live `trade_id` since 2026-09-01T21:00Z has the shape symbol:epoch:sequence (12,349,410 of 12,349,410) | measured | Q13 | 22:31Z |
| 25 | The third field of a `trade_id` is a per-recorder sequence | mechanism | `src/booksmart/recorder/capture.py:365` | 22:20Z |
| 26 | The profile hands each print to the acceptance tracker before adding its volume, so a minute is judged against the value area through that minute | mechanism | `src/booksmart/indicators/volume_profile/tracker.py:140-148` | 22:33Z |
| 27 | The tracker's value area is the current session's, withheld below `min_occupied_bins` | mechanism | `tracker.py:319-329` | 22:33Z |
| 28 | `get_state` applies the same computation and the same floor | mechanism | `tracker.py:335`, `:359-361` | 22:33Z |
| 29 | `snapshot` applies no floor and returns `value_area_high`, `value_area_low`, `session_high`, and `session_low` | mechanism | `tracker.py:393-414` | 22:33Z |
| 30 | The live profile is built from the template with `tick_size` from the product spec | mechanism | `src/booksmart/main.py:2568-2572` | 22:35Z |
| 31 | The live daily reset runs the detector reset, then `snapshot`, then `set_prior_day`, then the profile reset | mechanism | `main.py:4608`, `:4613`, `:4616`, `:4620` | 22:20Z |
| 32 | The detector reset is stamped at the runner's last print | mechanism | `src/booksmart/episodes/runner.py:272`, `:543` | 22:34Z |
| 33 | The runner closes its minute on the next minute's first print and passes the end of the closed minute to `on_bar` | mechanism | `runner.py:529-531`, `:585-595` | 22:34Z |
| 34 | Excursion and acceptance events are dropped while `SEEDING_ACTIVE` is set | mechanism | `runner.py:450`, `:473` | 22:34Z |
| 35 | `publish_sync` schedules a task even for a sync handler, so events arrive only after the loop yields | mechanism | `src/booksmart/core/event_bus.py:88-98`, `:60-73` | 22:34Z |
| 36 | The tracker's side test is strict and a run's edge anchors at its first close | mechanism | `src/booksmart/indicators/volume_profile/acceptance.py:135-151` | 22:34Z |
| 37 | STARTED and REJECTED carry the anchored edge, while ACCEPTED carries the edge at the accepting close | mechanism | `acceptance.py:168`, `:186`, `:213` | 22:34Z |
| 38 | The volume gate counts every contract of the minute | mechanism | `acceptance.py:89`, `:153` | 22:34Z |
| 39 | `reset_session` drops the open minute without judging it | mechanism | `acceptance.py:91-96` | 22:34Z |
| 40 | `ValueAreaAcceptanceTracker` is constructed at one site in `src/` and two in `tests/`, so a keyword defaulting to today's rule leaves production unchanged | mechanism | Grep `ValueAreaAcceptanceTracker\(` over `src`, `tests`, and `scripts`: `tracker.py:91`, `tests/test_value_area_acceptance.py:89`, `tests/episodes/test_break_accept.py:560` | 22:35Z |
| 41 | The acceptance, detector, and ledger-output tests pass at HEAD: 59 passed (24, 32, and 3) | measured | `python -m pytest tests/test_value_area_acceptance.py tests/episodes/test_break_accept.py tests/scripts/test_score_ledger_output.py -q` | 22:31Z |
| 42 | No test asserts on the text `score_ledger_output.py:213` prints | measured | Grep `D565 fade is off` over `src`, `tests`, and `scripts` matches only `scripts/score_ledger_output.py:213` | 22:35Z |
| 43 | `forward_window` takes the close of the bar at or before `at` as the reference and the bars in `(at, at + horizon]` as the window; `first_touch_race` refuses a distance of zero or less | mechanism | `src/booksmart/research/episode_outcomes.py:210-238`, `:263-264` | 22:33Z |
| 44 | No file under `src`, `tests`, `scripts`, `config`, `skills`, or `alembic` changed between `ecb4f21f` and `b0f306ea` | measured | `@(git diff --name-only ecb4f21f b0f306ea -- src tests scripts config skills alembic).Count` printed 0 while `git diff --shortstat ecb4f21f b0f306ea` printed 2 files changed | 22:35Z |
| 45 | Each product spec carries `market_hours` | mechanism | `src/booksmart/products/base.py:667`, `gc.py:55`, `es.py:72`, `nq.py:70` | 22:33Z |
| 46 | Scripts reach `src` through `sys.path` and import sibling scripts as `scripts.<name>` | mechanism | `scripts/score_ledger_output.py:27-42` | 2026-09-22 |
| 47 | `scripts/replay_ledger.py` already provides `query`, `parse_stamp`, and `load_bars` | mechanism | `scripts/replay_ledger.py:66-83`, `:86`, `:124` | 22:35Z |
| 48 | `VolumeProfileTemplate` has no acceptance keys, so no product sets the gates | mechanism | `src/booksmart/products/templates.py:142-153` | 2026-09-22 |
| 50 | The live daily reset fires at 21:00 UTC under US daylight time and 22:00 UTC otherwise, which is 17:00 New York either way | mechanism | `main.py:4594-4597` | 2026-09-22 |
| 51 | The live template is loaded from the instance's profile, and `apply_template` touches no volume profile setting | mechanism | `main.py:2224-2225`; `src/booksmart/products/templates.py:583-597` | 2026-09-22 |
| 52 | The profile's own acceptance tracker publishes nothing when the profile is built with no event bus | mechanism | `acceptance.py:178-179`, `:206-207`; `tracker.py:91-93` | 2026-09-22 |
| 49 | opencode's bash tool gives a command 120,000 ms, unless the call asks for more, up to 600,000 ms. This row named Cline's 30,000 ms until the 2026-09-23 routing ruling | mechanism | `N0=120000,h0=600000`, exported as `DEFAULT_TIMEOUT_MS` and `MAX_TIMEOUT_MS` beside `BashTool`, in `npm\node_modules\opencode-ai\bin\opencode.exe` 1.18.32 | 2026-09-23 |
| 53 | DeepSeek V4.1 Flash on opencode Go offers the variants `low`, `high`, and `max` | measured | `opencode models opencode-go --verbose`, the `variants` block of `deepseek-v4.1-flash`, on opencode 1.18.32 | 2026-09-23 |
| 54 | The six most recent opencode legs on this host ran their commands in Windows PowerShell 5.1; one on 2026-09-04 ran in Git Bash | observed | `shell tool using shell` lines in `~/.local/share/opencode/log/opencode.log`, the latest at 2026-09-23T13:14:36Z | 2026-09-23 |
| 55 | The only `volume_profile` findings on record that aren't degraded are 601 BALANCE, 88 CONTINUATION, and 47 REVERSAL, dated 2026-06-29 to 2026-08-05T07:16:40Z. The 2,688 degraded rows are all BALANCE and run to 2026-09-23 | measured | Q15 | 2026-09-23T18:52Z |
| 56 | 147 signals since 2026-09-01 have outcome rows on the key join, and all 147 carry an entry, a stop that differs from it, and a first target price | measured | Q16 | 2026-09-23T18:54Z |
| 57 | Q8k re-run: 109 signals outside the in-sample week (45 repeats) and 38 inside it (13 repeats) | measured | Q8k | 2026-09-23T18:54Z |
| 58 | Round two's round-trip cost in R is `COST_TICKS * tick / stop points`, with `COST_TICKS = 2` and the tick from `LOCKED_PRODUCT_PARAMS`, reached through `cost_r(product, stop_t3)` | mechanism | `scripts/score_state_expectancy.py:50`, `:176-179`, committed in `f2afe831` | 2026-09-23 |
| 59 | `volume_profile` can't cast a vote while it's missing from `_DIM_OF_KEY`, so its count of scorable directional votes is zero by construction | mechanism | `src/booksmart/ai/specialists/fusion.py:33-37`; research plan premises 11 and 18 | 2026-09-23 |
| 60 | Of the 147 signals since 2026-09-01 with outcome rows, 90 carry a STOP_HIT only, 35 a STOP_HIT and a TARGET_HIT with index 0, and 22 that TARGET_HIT only. None carries neither | measured | Q17 | 2026-09-23T18:58Z |

### Premise queries

All run read-only from PowerShell as
`docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -At -F '|' -c "<query>"`.
The scripts that ran them are `premises_plan.ps1` and `premises_plan2.ps1` in the session
scratchpad; the text below is the text they ran.

- **Q1:** `SELECT left(instrument,2), verdict, count(*) FROM public.pattern_episodes WHERE episode_type='BREAK_ACCEPT' AND opened_at >= '2026-09-02T00:00Z' GROUP BY 1,2 ORDER BY 1,2;`
- **Q1b:** `SELECT min(opened_at), max(opened_at), count(*) FROM public.pattern_episodes WHERE episode_type='BREAK_ACCEPT' AND opened_at >= '2026-09-02T00:00Z';` returned 2026-09-02 00:02:59Z, 2026-09-22 20:51:53Z, and 1,025.
- **Q1c:** `SELECT instrument, side, count(*), min(opened_at), max(opened_at) FROM public.pattern_episodes WHERE episode_type='BREAK_ACCEPT' AND opened_at >= '2026-09-02T00:00Z' GROUP BY 1,2 ORDER BY 1,2;` The U6 spans end on 2026-09-18 and the Z6 spans begin on 2026-09-20.
- **Q2:** per instrument, minutes on CME day 2026-09-10 with a live trade, how many have a bar close equal to the last live trade's price, and how many have no bar:
  `WITH t AS (SELECT instrument, date_trunc('minute', ts) m, (array_agg(price ORDER BY ts DESC, split_part(trade_id,':',3)::bigint DESC))[1] live_close FROM public.trades WHERE source='live' AND ts >= '2026-09-09T22:00Z' AND ts < '2026-09-10T21:00Z' GROUP BY 1,2) SELECT t.instrument, count(*), count(*) FILTER (WHERE b.close = t.live_close), count(*) FILTER (WHERE b.close IS NULL) FROM t LEFT JOIN public.minute_bars b ON b.instrument = t.instrument AND b.timestamp = t.m GROUP BY 1 ORDER BY 1;`
- **Q3:** `WITH t AS (SELECT instrument, date_trunc('minute', ts) m, max(price) hi FROM public.trades WHERE ts >= '2026-09-10T13:59Z' AND ts < '2026-09-10T15:01Z' GROUP BY 1,2) SELECT b.instrument, count(*), count(*) FILTER (WHERE b.high = cur.hi), count(*) FILTER (WHERE b.high = prv.hi) FROM public.minute_bars b JOIN t cur ON cur.instrument=b.instrument AND cur.m=b.timestamp JOIN t prv ON prv.instrument=b.instrument AND prv.m=b.timestamp - interval '1 minute' WHERE b.timestamp >= '2026-09-10T14:00Z' AND b.timestamp < '2026-09-10T15:00Z' GROUP BY 1 ORDER BY 1;`
- **Q4:** `SELECT instrument, source, count(*), sum(volume) FROM public.trades WHERE ts >= '2026-09-01T21:00Z' GROUP BY 1,2 ORDER BY 1,2;`
- **Q5:** `SELECT instrument, count(*) FROM (SELECT instrument, date_trunc('minute', ts), price FROM public.trades WHERE ts >= '2026-09-01T21:00Z' AND volume > 0 GROUP BY 1,2,3) x GROUP BY 1 ORDER BY 1;`
- **Q6:** `SELECT instrument, date_trunc('day', ts)::date, sum(volume) FROM public.trades WHERE ts >= '2026-09-14T00:00Z' AND ts < '2026-09-20T00:00Z' AND left(instrument,2) IN ('ES','NQ') GROUP BY 1,2 ORDER BY 2,1;`
- **Q7:** `SELECT instrument, count(*) FILTER (WHERE rules_fired LIKE '%overextension from value%'), count(*) FROM booksmart_data.staging_mech_directives WHERE generated_at >= '2026-09-01T00:00Z' GROUP BY 1 ORDER BY 1;`
- **Q8k:** signals since 2026-09-01 with at least one outcome on the key join, split at the in-sample week [2026-09-13T21:00Z, 2026-09-18T21:00Z), with repeats counted as the same product and side within 30 minutes:
  `WITH s AS (SELECT DISTINCT s.id, left(s.instrument,2) p, s.signal_type side, s.generated_at FROM booksmart_data.signals s JOIN booksmart_data.signal_events e ON e.signal_id = s.signal_code AND e.instrument = s.instrument WHERE s.generated_at >= '2026-09-01T00:00Z'), l AS (SELECT *, lag(generated_at) OVER (PARTITION BY p, side ORDER BY generated_at) prev FROM s) SELECT (generated_at >= '2026-09-13T21:00Z' AND generated_at < '2026-09-18T21:00Z'), count(*), count(*) FILTER (WHERE prev IS NOT NULL AND generated_at - prev <= interval '30 minutes') FROM l GROUP BY 1 ORDER BY 1;`
- **Q8b:** `SELECT signal_type, count(*) FROM booksmart_data.signals WHERE generated_at >= '2026-09-01T00:00Z' GROUP BY 1;`
- **Q9:** `SELECT id, instrument, signal_type, generated_at FROM booksmart_data.signals WHERE id IN (554,555,556,557,577,578,579,580) ORDER BY id;`
- **Q10:** for each of `booksmart-booksmart-1`, `booksmart-booksmart-es-1`, and `booksmart-booksmart-nq-1`, `(docker inspect $c | ConvertFrom-Json).Config.Env | Where-Object { $_ -like 'VOLUME_PROFILE*' }`, names only, counted. All three returned 0.
- **Q11:** `SELECT left(instrument,2), count(*), percentile_cont(0.5) WITHIN GROUP (ORDER BY abs((payload->>'entry_price')::numeric - (payload->>'stop_loss')::numeric)), percentile_cont(0.5) WITHIN GROUP (ORDER BY abs((payload->'targets'->0->>'price')::numeric - (payload->>'entry_price')::numeric)) FROM booksmart_data.signals WHERE generated_at >= '2026-09-01T00:00Z' AND payload ? 'stop_loss' AND payload ? 'entry_price' GROUP BY 1 ORDER BY 1;`
- **Q12a:** `SELECT update_type, count(*) FROM booksmart_data.signal_events WHERE ts >= '2026-09-01T00:00Z' GROUP BY 1 ORDER BY 1;`
- **Q12b:** STOP_HIT rows for signals since 2026-09-01, joined on `e.signal_id = s.signal_code` alone and then with `AND e.instrument = s.instrument` added.
- **Q13:** `SELECT count(*), count(*) FILTER (WHERE trade_id ~ '^[A-Z0-9]+:[0-9]+:[0-9]+$') FROM public.trades WHERE source = 'live' AND ts >= '2026-09-01T21:00Z';`
- **Q14:** `SELECT update_type, target_index, count(*) FROM booksmart_data.signal_events WHERE ts >= '2026-09-01T00:00Z' GROUP BY 1,2 ORDER BY 1,2;`
- **Q15:** `SELECT state, degraded, count(*), min(generated_at), max(generated_at) FROM booksmart_data.staging_specialist_findings WHERE specialist_key='volume_profile' GROUP BY 1,2 ORDER BY 4;`
- **Q16:** `SELECT count(DISTINCT s.id), count(DISTINCT s.id) FILTER (WHERE (s.payload->>'entry_price') IS NOT NULL AND (s.payload->>'stop_loss') IS NOT NULL AND (s.payload->'targets'->0->>'price') IS NOT NULL AND (s.payload->>'entry_price')::numeric <> (s.payload->>'stop_loss')::numeric) FROM booksmart_data.signals s JOIN booksmart_data.signal_events e ON e.signal_id = s.signal_code AND e.instrument = s.instrument WHERE s.generated_at >= '2026-09-01T00:00Z';` returned 147 and 147.
- **Q17:** `WITH ev AS (SELECT s.id, bool_or(e.update_type='TARGET_HIT' AND e.target_index=0) AS t0, bool_or(e.update_type='STOP_HIT') AS st, string_agg(DISTINCT e.update_type, ',') AS types FROM booksmart_data.signals s JOIN booksmart_data.signal_events e ON e.signal_id = s.signal_code AND e.instrument = s.instrument WHERE s.generated_at >= '2026-09-01T00:00Z' GROUP BY s.id) SELECT t0, st, types, count(*) FROM ev GROUP BY 1,2,3 ORDER BY 4 DESC;` returned `f|t|STOP_HIT|90`, `t|t|STOP_HIT,TARGET_HIT|35`, and `t|f|TARGET_HIT|22`.

Q15, Q16, Q17, and the Q8k re-run were run inline from PowerShell on 2026-09-23, with the same command
prefix.

## Decisions

| # | Decision | Why | Not taken |
| --- | --- | --- | --- |
| I1 | A fixed reference L enters through the existing `value_area` callable as `(L, L)`, so a close exactly at L is inside | One class covers every reference, and the strict side test gives "beyond" for free (premise 36) | A `reference=` parameter, which would be a second path to the same comparison |
| I2 | `count_rule` is a keyword argument defaulting to `"minute"`, checked against a public `COUNT_RULES`. The live construction site isn't touched | Layer 1 then changes nothing in production (premise 40). A template key is layer 3's | A `VolumeProfileConfig` field, which the anti-goals forbid |
| I3 | `"beyond"` is strict, so a print at the edge isn't beyond, and it measures from the run's anchored edge | Matches the side test's strictness and the edge the episode records (premises 36, 37) | The edge at each close, which moves with the value area |
| I4 | `COUNT_RULES` is public | The replay imports the names rather than restating them | A private tuple and a copy in the replay |
| I5 | The replay drives real trackers on real `EventBus` instances with sync collectors, and yields to the loop once per minute before reading them | `publish_sync` schedules a task even for a sync handler (premise 35) | Calling private methods, or a fake bus |
| I6 | A minute's close is the last live trade by timestamp and then sequence; failing that, the bar close; failing both, the minute is profile-only and the arms skip it | It's the price the live rule judges (premises 24, 25), and GC's bar close differs from it in about one minute in five (premise 5). **This departs from design section 4.5 and is OPEN item 2** | The bar close |
| I7 | Minute M is judged against the value area through M. The cached value area refreshes after the arms are fed, and a profile-only minute doesn't refresh it | The live order (premise 26) | Refreshing before the arms are fed, which would judge M against M + 1 |
| I8 | Runs are re-derived from recorded minutes (`segment_runs`), and every score reads those runs. Before any score, a cross-check at 2 closes and 150 contracts requires the real trackers' events to equal the re-derived ones exactly under every rule, for every event kind | The share floor changes at every close and the events carry totals only, so the grid can't be scored from events. The cross-check keeps the re-derivation honest | Scoring tracker events directly, which can't express a per-close floor |
| I9 | At each CME-day boundary: detector reset, then `snapshot`, then profile reset, then arm resets, then the cached value area cleared. CME day = the New York date of `ts + 7 h` | The live order (premise 31) and the live hour (premise 50). 17:00 New York plus 7 hours is midnight | A UTC-date boundary |
| I10 | Per product and CME day, the active instrument is the one with the most volume. Prior-day levels come only from the immediately preceding replayed session on the same instrument | Section 4.5's roll rule (drop the old contract's references for the first session after a switch) follows without a roll mechanism (premises 10, 11) | A spread adjustment, which is R3's roll rule |
| I11 | Races use the frozen distances GC 6.1, ES 5.375, and NQ 20, a 60-minute horizon, and the product's hours. NQ at 20.5 is reported as a sensitivity line | Screen A's barrier. September's NQ median stop moved to 20.5 while its first target stayed 20 (premise 20) | Refitting the distances to September |
| I12 | GC fits CME days 2026-09-02 to 2026-09-17. ES and NQ fit U6 CME days 2026-09-02 to 2026-09-11. The holdout is every CME day on or after 2026-09-18 (Z6 for ES and NQ), through the last complete CME day at run time | The design's split, with ES and NQ kept off their thinning September contracts (premises 10, 11) | Fitting ES and NQ through 09-17 |
| I13 | Three verdict kinds: `session`; `prior_va` (the prior value area high scored above, the prior value area low scored below); and `prior_extremes` (the prior high above, the prior low below). Fixed levels score away-side runs only | Design Decision B names reference kinds, not single edges, and pooling both edges doubles n | Five separate verdicts, each on half the sample |
| I14 | Grid: closes n in {1, 2, 3, 4, 5, 6, 8, 10}. Absolute floors are `floor(q × m + 0.5)` for q in {0, 0.25, 0.5, 1, 2, 4, 8} plus 150, where m is the product's median judged-minute volume in the fit window. Share floors are q × the fit window's median volume for that New York minute of day. Objective: acceptance continuation minus rejection continuation, with at least 30 decided races on each side. Ties go to fewer closes, then the smaller floor | The design's grid. A tie-break toward the simpler rule | A single objective over all products |
| I15 | A kind's verdict for a product uses its fitted `beyond`, absolute-floor cell on the holdout: pass when acceptance continuation beats both rejection continuation and the base rate, with at least 20 decided on each side; fail when both counts reach 20 and either comparison doesn't hold; insufficient otherwise. The kind passes only when all three products pass, fails when any fails, and is insufficient otherwise. A fitted cell replaces 2 and 150 for a product only when its holdout spread beats both arm 0's and the same kind's `beyond` spread at 2 and 150. The share form replaces the absolute form only when it wins the holdout. `minute` against `beyond` is reported for each kind | The design's pass conditions, written before the run | A pooled verdict across products |
| I16 | Parity: arm 0's detector episodes against stored `BREAK_ACCEPT`, matched as a multiset on (bare instrument, side, verdict, opened minute). Recall is over stored episodes on CME days the replay ran on that instrument. Precision is over replayed episodes inside the instrument's stored span whose opening minute had a live trade. Pass mark 0.90 for each, for each product. A fail stops the work at the report | The design's control, with the mark fixed before the run | A perfect match, which restarts, seeding, and missing minutes rule out |
| I17 | Scoring is its own module, apart from the replay. The replay script runs in phases, and the holdout phase refuses to run until `fit.json` is committed and unchanged | Concerns stay separate, and the fit can't move after the holdout is seen | One script that fits and tests in a single run |
| I18 | No leg touches the database. The dispatching session runs every phase | Legs run under a 120-second command limit (premise 49), and production reads stay with the session that answers for them | Letting a leg run the phases |
| I19 | **Withdrawn 2026-09-25 with leg L2d.** R7 joins outcomes on (`signal_code`, instrument), chains repeats on the full instrument and side with gaps of 30 minutes or less, and counts a first target as a TARGET_HIT with `target_index` 0 strictly before the first STOP_HIT. `target_index >= 1` is reported beside it | The code-only join mixes products (premise 14). `target_index` is 0-based (premise 16). A chain across a roll would compare two contracts' prices | Chaining on the product |
| I20 | The R8 overlap is report-only. An acceptance stands at a WAIT when it was accepted at or before the WAIT and its run hadn't ended before it | F8b is its own go (design section 9 item 8) | Any directive change |
| I21 | The bar tier reports its coverage first, then its agreement with the exact tier at 2 and 150. Only a product with agreement of 0.9 or more is re-scored since 2026-07-01, and that re-score is report-only | Section 4.5 says the exact tier measures the approximation before the bar tier is trusted | Re-scoring every product regardless |
| I22 | The replay script refuses to run while any `VOLUME_PROFILE_` variable is set, and prints each product's loaded profile config in every report | The settings class reads the environment and `.env` (premise 23), and production has none (premises 21, 22) | Trusting the host environment |
| I23 | Reclaim is scored for the fixed levels, report-only | It needs no new numbers, and its sample is unknown until the replay runs | A reclaim verdict |
| I24 | Legs run on DeepSeek V4.1 Flash through opencode's Go subscription at `--variant max`, with `-m` named (premise 53). No fallback route exists: while Go refuses, the leg waits for the quota or goes back to the operator. A refused leg hangs rather than failing, so a silent leg is checked against `opencode.log` for `Go usage limit exceeded` | The project's implementation routing, ruled 2026-09-23. It replaced GLM 5.3 Flash through Cline with Muse Spark 1.3 as the fallback | Reading a silent leg as slow |
| I25 | One `opus-code-reviewer` pass per merge into `main`, scoped to the files the legs touched plus their direct callers and callees. When the go reaches layer 2, layer 1 isn't merged or reviewed on its own, and one pass at the layer 2 close covers both | The 2026-09-23 ruling holds reviews for critical points and lets phases be batched. A merge of product code into `main` is a critical point, and a layer that stays on the branch reaches nothing | A review at every layer close, and `opus-phase-reviewer`, which is no longer routed to |
| I26 | **Withdrawn 2026-09-25 with leg L2d; kept as the rule R7 would return with.** R7's screen judges net R per call. A call whose `t1` holds earns its payoff, the first target's distance over the stop's, less the round-trip cost; a call whose stop came first earns -1 less the cost; a call with neither isn't scored (none exists today, premise 60). The cost is round two's `cost_r` (premise 58). The verdict is `insufficient` when either group has fewer than 30 calls with a net R, `pass` when the flagged mean is strictly below the unflagged mean, and `fail` otherwise. The T1 rate stays in the report beside it | The ruling of 2026-09-23 judges a signal set on expectancy per trade after costs, and 80% was a figure of speech (`tasks/operator-rulings.md`, that day's entry on net expectancy). 30 is the weekly review's minimum n for expectancy (`tasks/operator-rulings.md:3972-3977`). Every call carries its prices (premise 56). With 45 repeats outside the in-sample week (premise 57), the two groups can't both reach 30, so the first run reads `insufficient`. The screen is re-run as calls accrue, which isn't tuning, because the rule is fixed here | The T1 rate as the pass condition, which the design wrote before the ruling. Re-racing each call over bars, since the stored outcomes already say which came first |
| I27 | The signal diagnosis handoff, `tasks/vp-handoff-from-signal-diagnosis-2026-09-23.md`, is answered in the section of that name below. In short: the deferral ends with F8b, the vote isn't planned, and F8b's states are screened on net R before any deploy | That session's ruling leaves the volume profile's design calls here | Planning any of it inside layers 1 and 2 |

## Steps

### How a leg is run

Every leg brief carries this section.

- Your first command is `$PSVersionTable.PSVersion.Major`. If it doesn't print `5`, your shell
  isn't PowerShell: run nothing else, write that into the leg report, commit it, and stop.
- Work in the worktree `..\bs-vp-upgrade` on branch `vp-upgrade`. In PowerShell, set
  `$env:PYTHONPATH="src"` before any Python command. Commit with `git commit -F <message file>`;
  never pass `--no-verify`. The pre-commit hook runs ruff, the comment budget, and the test
  hygiene gate on what you stage; fix what it reports.
- Every command you run must finish within 120 s. Run only the file-scoped commands a step names.
  Never run the whole test suite, and never run a script phase that reads the database.
- Commit messages follow the repo's style: a lowercase prefix such as `refactor(vp):`, a summary of
  50 characters or fewer, a blank line, a body wrapped at 72. No em dash. No attribution lines.
- Comments: at most 3 consecutive comment lines and 15 docstring lines. Default to none. No emoji.
- Tests: no nonzero literal `sleep()`, and no `assert` that reads another object's `_private`
  attribute. A test's name says what it pins.
- At the end, write the leg report named in the leg's section, commit it, and stop.

### Layer 1, leg L1: the count rule

Files: `src/booksmart/indicators/volume_profile/acceptance.py`,
`tests/test_value_area_acceptance.py`, `scripts/score_ledger_output.py`,
`tasks/vp-upgrade-legs/l1-report.md`. Nothing else.

#### S1: prefactor, no test file

In `acceptance.py`:

1. Find `_ValueArea = Callable[[], "tuple[float | None, float | None]"]` and add, below it with one
   blank line between: `COUNT_RULES = ("minute",)`. Two blank lines stay before `class`.
2. In `__init__`, after the line `        value_area: _ValueArea,` add `        count_rule: str = "minute",`.
3. Make these the first three lines of the `__init__` body, above `self._config = config`:

   ```python
           if count_rule not in COUNT_RULES:
               raise ValueError(f"unknown count rule {count_rule!r}")
           self._count_rule = count_rule
   ```

4. In `_close_minute`, replace `        self._volume_outside += self._minute_volume` with
   `        self._volume_outside += self._counted_volume(side, self._edge)`.
5. Add this method directly after `_close_minute` and before `_publish_excursion`:

   ```python
       def _counted_volume(self, side: str, edge: float) -> int:
           """The minute's volume that counts toward the run's floor."""
           return self._minute_volume
   ```

→ verify: `python -m pytest tests/test_value_area_acceptance.py tests/episodes/test_break_accept.py -q`
reports **56 passed**. `python -m ruff check --no-cache src/booksmart/indicators/volume_profile/acceptance.py`
passes. Commit only `acceptance.py`, subject `refactor(vp): route the run's volume through one helper`,
body: the tracker gains a count rule defaulting to today's behaviour, and the run's volume goes
through one helper so a second rule can land behind it. Then
`@(git diff --name-only HEAD~1 HEAD -- tests).Count` prints **0**.

#### S1b: the ledger tool names both overrides

In `scripts/score_ledger_output.py`, replace the line

```python
    print("the D565 fade is off in every regime; ba_flip_promoted reproduces it")
```

with

```python
    print("every regime forces the D565 fade off and break-accept filing on (D585)")
    print("so 'shipped' is the config the regimes were scored under, not the live one")
    print("ba_flip_promoted reproduces the fade")
```

This is output text with no behaviour to pin, so it has no red test.
→ verify: `python -m pytest tests/scripts/test_score_ledger_output.py -q` reports **3 passed**, and
`python -m ruff check --no-cache scripts/score_ledger_output.py` passes. Commit only that file,
subject `fix(ledger): name both overrides the tool forces`, body: D589 C5, the output named the
fade override and not the forced filing, so "shipped" read as the live configuration.

#### S2 red: pin counting only the volume past the edge

In `tests/test_value_area_acceptance.py`:

1. Replace `    def __init__(self, config: VolumeProfileConfig | None = None) -> None:` with

   ```python
       def __init__(
           self, config: VolumeProfileConfig | None = None, count_rule: str = "minute"
       ) -> None:
   ```

2. Replace `            config or _config(), self.bus, value_area=self._value_area` with
   `            config or _config(), self.bus, value_area=self._value_area, count_rule=count_rule`.
3. Append these six tests at the end of the file, exactly:

   ```python
   async def test_beyond_counts_only_volume_past_the_edge():
       h = _Harness(count_rule="beyond")
       await h.feed(
           _trade(0, _INSIDE, 100),
           _trade(0, _ABOVE, 50),
           _trade(1, _INSIDE, 100),
           _trade(1, 3316.0, 60),
           _trade(2, 3317.0, 40),
           _trade(3, 3318.0, 1),
       )
       assert [(e.consecutive_closes, e.volume_outside) for e in h.events] == [(3, 150)]


   async def test_beyond_excludes_a_print_at_the_edge():
       h = _Harness(count_rule="beyond")
       await h.feed(
           _trade(0, _VAH, 200),
           _trade(0, _ABOVE, 50),
           _trade(1, _ABOVE, 60),
           _trade(2, _ABOVE, 1),
       )
       assert [e.volume_outside for e in h.excursions if e.kind == "STARTED"] == [50]
       assert h.events == []


   async def test_beyond_measures_from_the_anchored_edge():
       h = _Harness(count_rule="beyond")
       await h.feed(_trade(0, _ABOVE, 10), _trade(1, _ABOVE, 100))
       h.value_area_result = (_VAL, 3320.0)
       await h.feed(_trade(1, 3325.0, 60), _trade(2, 3325.0, 1))
       assert [e.volume_outside for e in h.events] == [170]


   async def test_beyond_counts_below_the_low_edge():
       h = _Harness(count_rule="beyond")
       await h.feed(
           _trade(0, _INSIDE, 100),
           _trade(0, _BELOW, 50),
           _trade(1, 3284.0, 120),
           _trade(2, _BELOW, 1),
       )
       assert [(e.side, e.volume_outside) for e in h.events] == [("below", 170)]


   async def test_beyond_forgets_the_open_minute_on_reset():
       h = _Harness(count_rule="beyond")
       await h.feed(_trade(0, _INSIDE, 100), _trade(0, _ABOVE, 200))
       h.tracker.reset_session()
       await h.feed(_trade(1, _ABOVE, 60), _trade(2, 3316.0, 60), _trade(3, _ABOVE, 1))
       assert [e.volume_outside for e in h.excursions if e.kind == "STARTED"] == [60]
       assert h.events == []


   def test_unknown_count_rule_is_refused():
       with pytest.raises(ValueError, match="count rule"):
           ValueAreaAcceptanceTracker(
               _config(), value_area=lambda: (_VAL, _VAH), count_rule="bogus"
           )
   ```

The arithmetic each test turns on, with the value area at 3290 to 3310:

| Test | `beyond` gives | `minute` gives |
| --- | --- | --- |
| counts only volume past the edge | minute 0 counts 50, minute 1 counts 60, minute 2 counts 40: accepted at 3 closes with 150 | 150 then 160: accepted at 2 closes with 310 |
| excludes a print at the edge | 3310 isn't beyond 3310, so the run starts with 50 and reaches 110: no acceptance | starts with 250 |
| measures from the anchored edge | minute 1 closes against 3320 but counts from the anchored 3310: 10 + 160 = 170 | also 170, so this test pins the anchor, not the rule |
| counts below the low edge | 50 then 120: accepted with 170 | 150 then 270 |
| forgets the open minute on reset | the unjudged minute's 300 is dropped: starts with 60, reaches 120 | also 60 and 120, so this test pins the reset |

→ verify: `python -m pytest tests/test_value_area_acceptance.py -q` reports **5 failed, 25 passed**.
Each of the five failures is `ValueError: unknown count rule 'beyond'` raised while the harness is
built; `test_unknown_count_rule_is_refused` passes, since S1 already refuses an unknown rule.
Paste that output into the leg report. Commit only the test file, subject
`test(vp): pin counting only the volume past the edge`.

#### S2 green: the `beyond` rule

In `acceptance.py`:

1. `COUNT_RULES = ("minute",)` becomes `COUNT_RULES = ("minute", "beyond")`.
2. Directly below `        self._minute_volume: int = 0` in `__init__`, add
   `        self._minute_prices: dict[float, int] = {}`.
3. Replace the last three lines of `on_trade`:

   ```python
           self._close_price = trade.price
           self._close_ts = trade.exchange_timestamp
           self._minute_volume += max(0, int(trade.volume))
   ```

   with

   ```python
           volume = max(0, int(trade.volume))
           self._close_price = trade.price
           self._close_ts = trade.exchange_timestamp
           self._minute_volume += volume
           if self._count_rule == "beyond":
               self._minute_prices[trade.price] = self._minute_prices.get(trade.price, 0) + volume
   ```

4. In `on_trade`'s rollover branch, directly below `            self._minute_volume = 0` (the line
   indented 12 spaces, just above `elif minute < self._minute:`), add
   `            self._minute_prices.clear()`.
5. In `reset_session`, directly below `        self._minute_volume = 0` and above
   `        self._clear_run()`, add `        self._minute_prices.clear()`.
6. Replace the body of `_counted_volume` below its docstring with:

   ```python
           if self._count_rule == "minute":
               return self._minute_volume
           if side == "above":
               return sum(v for p, v in self._minute_prices.items() if p > edge)
           return sum(v for p, v in self._minute_prices.items() if p < edge)
   ```

→ verify: `python -m pytest tests/test_value_area_acceptance.py tests/episodes/test_break_accept.py -q`
reports **62 passed**, and ruff on the file passes. Commit only `acceptance.py`, subject
`feat(vp): add the beyond count rule to acceptance`.

#### Mutation pass

Run it after the green commit, so that `git checkout -- src/booksmart/indicators/volume_profile/acceptance.py`
restores the committed green code. For each mutant: apply it by hand, run
`python -m pytest tests/test_value_area_acceptance.py -q`, record which tests failed, revert, and
confirm the revert with `git diff --stat` printing nothing for that file.

| Mutant | Change | Must be killed by |
| --- | --- | --- |
| M0 | `_counted_volume` always returns `self._minute_volume` | counts only volume past the edge; excludes a print at the edge; counts below the low edge |
| M1 | `p > edge` becomes `p >= edge` | excludes a print at the edge |
| M2 | `_close_minute` passes the local `edge` instead of `self._edge` | measures from the anchored edge |
| M3 | the below branch's `p < edge` becomes `p > edge` | counts below the low edge |
| M4 | `if count_rule not in COUNT_RULES` becomes `if count_rule in COUNT_RULES` | every test in the file |
| M5 | drop the `.clear()` in the rollover branch | counts only volume past the edge |
| M6 | drop the `.clear()` in `reset_session` | forgets the open minute on reset |

A mutant that survives is a finding. Report it; don't change a test to kill it.

#### Leg report

Write `tasks/vp-upgrade-legs/l1-report.md`: each commit's sha and subject, the pasted output of
every verify command, and the mutation table with the tests that failed for each mutant. Commit
it alone, subject `tasks(vp): report leg L1`. Stop.

### Layer 1 close, in the dispatching session

1. `git -C ..\bs-vp-upgrade log --oneline <base>..vp-upgrade` shows S1, S1b, S2 red, S2 green, and
   the report, in that order. → verify: the red commit's parent run reproduces 5 failed, 25 passed
   (`git -C ..\bs-vp-upgrade stash` is never used; check out the red sha in a second detached
   worktree if it needs re-running).
2. In the worktree, `python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`
   with `PYTHONPATH=src`. → verify: both pass; paste both into the report.
3. Contract check 10 prints 0.
4. Reviews are held for critical points (ruling 2026-09-23), and a merge of product code into
   `main` is one. **If the go reaches layer 2, skip this step and step 6**: layer 1 stays on the
   branch, and the layer 2 close reviews and merges both layers in one pass. If the go reaches
   layer 1 alone, dispatch `opus-code-reviewer` over `<base>..vp-upgrade`, with this plan as the
   request and its scope the files leg L1 touched plus their direct callers and callees. Log the
   dispatch in STATUS in the same turn. Write its report to `docs/vp-upgrade-l1-review.md`, with
   the `!docs/vp-upgrade-l1-review.md` line in `.gitignore`, before acting on it.
5. Batch any findings into one fix brief for a DeepSeek leg, run as in "How a leg is run". Review
   stops at two rounds; after that a non-blocking finding becomes a `docs/work-inventory.md` row
   with a trigger.
6. Rebase `vp-upgrade` onto `main` if `main` moved, rerun step 2, then
   `git merge --ff-only vp-upgrade` on `main` and push. Layer 1 is inert in production by
   construction (premise 40), so reaching the next image build changes nothing.

### Layer 2, leg L2a: the replay's pure half

Files: `src/booksmart/research/acceptance_replay.py`, `tests/research/test_acceptance_replay.py`,
`tasks/vp-upgrade-legs/l2a-report.md`.

Red first: commit the test file together with a module whose functions all
`raise NotImplementedError`, and show every test failing on `NotImplementedError`, not on an import
error. Then commit the implementation. Then run the mutation pass.

The module's public surface:

```python
NEW_YORK = ZoneInfo("America/New_York")
KINDS = ("session", "pvah", "pval", "pdh", "pdl")
AWAY = {"pvah": "above", "pdh": "above", "pval": "below", "pdl": "below"}
VERDICT_KINDS = {
    "session": ("session",),
    "prior_va": ("pvah", "pval"),
    "prior_extremes": ("pdh", "pdl"),
}

@dataclass(frozen=True)
class Print:
    price: float
    volume: int                      # always > 0

@dataclass(frozen=True)
class TapeMinute:
    start: datetime                  # UTC minute start
    close: float | None              # None: profile-only
    live: bool                       # True when the close is a live trade's
    prints: tuple[Print, ...]

@dataclass(frozen=True)
class Judged:
    start: datetime
    close: float
    val: float | None
    vah: float | None
    prints: tuple[Print, ...]

@dataclass(frozen=True)
class Close:
    at: datetime                     # the judged minute's start
    edge_now: float                  # the edge on the run's side at this close
    cum_closes: int
    cum_volume: int

@dataclass(frozen=True)
class Run:
    session: int                     # index into the sessions passed in
    side: str                        # "above" or "below"
    edge: float                      # anchored at the first close
    closes: tuple[Close, ...]
    end: str                         # "inside", "flip", "gone", "reset", or "open"
    ended_at: datetime | None        # the minute that ended it; None for reset and open

@dataclass(frozen=True)
class ArmEvent:
    kind: str                        # "STARTED", "ACCEPTED", or "REJECTED"
    side: str
    edge: float
    closes: int
    volume: int
    minute: datetime

def cme_day(ts: datetime) -> date
def counted_volume(prints: Sequence[Print], side: str, edge: float, rule: str) -> int
def with_level(session: Sequence[Judged], level: float | None) -> list[Judged]
def segment_runs(sessions: Sequence[Sequence[Judged]], rule: str) -> list[Run]
def expected_events(runs: Sequence[Run], min_closes: int, min_volume: int) -> list[ArmEvent]
def accepted_at(run: Run, min_closes: int, floor_at: Callable[[Close], float]) -> Close | None
def prints_from_bar(low: float, high: float, volume: int, close: float, tick: float) -> tuple[Print, ...]
```

Behaviour:

- `cme_day(ts)` is `(ts.astimezone(NEW_YORK) + timedelta(hours=7)).date()`.
- `counted_volume`: `"minute"` sums every print. `"beyond"` sums prints with `price > edge` for
  `"above"` and `price < edge` for `"below"`. Any other rule raises `ValueError` whose message
  contains `count rule`. Import `COUNT_RULES` from the acceptance module rather than restating it.
- `with_level` returns the session's minutes with `val` and `vah` both set to `level`, or both
  `None` when `level` is `None`.
- `segment_runs` mirrors `ValueAreaAcceptanceTracker._close_minute` (read it before writing this):
  - The last minute of each session is never judged, so drop it before segmenting.
  - `val` or `vah` `None`: end any run with `"gone"` at this minute; start nothing.
  - `close > vah` is `"above"` with edge `vah`; `close < val` is `"below"` with edge `val`;
    anything else ends any run with `"inside"` at this minute.
  - A side different from the current run's ends it with `"flip"` at this minute, then starts a
    new run anchored at this minute's edge.
  - Each close appends `Close(at, edge_now, cum_closes, cum_volume)`, where `edge_now` is this
    minute's edge and the volume added is `counted_volume(prints, side, run.edge, rule)`, measured
    from the anchored edge.
  - A run still open at a session's end ends with `"reset"`, or `"open"` when that session is the
    last one passed in; `ended_at` is `None` for both.
- `expected_events`, for each run: STARTED at its first close, with `closes=1`, that close's
  cumulative volume, and the anchored edge. ACCEPTED at the first close where
  `cum_closes >= min_closes` and `cum_volume >= min_volume`, carrying that close's `edge_now`,
  `cum_closes`, and `cum_volume`. REJECTED, when the run never accepted and ended `"inside"`,
  `"flip"`, or `"gone"`, at `ended_at`, carrying the anchored edge and the run's final totals.
  Sort by minute; within one minute the order is REJECTED, STARTED, ACCEPTED.
- `accepted_at` returns the first close with `cum_closes >= min_closes` and
  `cum_volume >= floor_at(close)`, or `None`.
- `prints_from_bar`: the prices are `low + i * tick` for `i` in `range(k)`, with
  `k = round((high - low) / tick) + 1`, each rounded to 6 places. Each price gets
  `volume // k`; the remaining `volume - k * (volume // k)` contracts go one each to the prices
  nearest `close`, with a tie going to the lower price. Prices left at zero are omitted.

Tests, with the value area at 3290 to 3310 unless stated. Write a helper
`_j(minute, close, prints=(), va=(3290.0, 3310.0))` that builds a `Judged` at
`datetime(2026, 9, 10, 14, 0, tzinfo=timezone.utc) + timedelta(minutes=minute)`.

| Test | Input | Expected |
| --- | --- | --- |
| CME day, summer | 2026-09-10 21:00Z and 20:59Z | 2026-09-11 and 2026-09-10 |
| CME day, winter | 2026-11-10 22:00Z and 21:59Z | 2026-11-11 and 2026-11-10 |
| counted volume | prints 3309×10, 3310×20, 3311×30 | `minute` above 3310: 60; `beyond` above 3310: 30; `beyond` below 3310: 10; rule `"bogus"`: `ValueError` matching `count rule` |
| inside ends a run | closes 3315 (prints 3315×100), 3316 (3316×100), 3300 (3300×5), 3300 | one run: above, edge 3310, closes (1, 100) and (2, 200), end `"inside"` at minute 2 |
| flip | closes 3315 (3315×100), 3285 (3285×50), 3300, 3300 | run 1 above ends `"flip"` at minute 1; run 2 below, edge 3290, (1, 50), ends `"inside"` at minute 2 |
| gone | minute 0 closes 3315; minute 1 closes 3316 with `va=(None, None)`; minute 2 closes 3316 | one run, ends `"gone"` at minute 1; no second run |
| reset and open | session 1: 3315, 3316; session 2: 3300, 3315, 3316 | run 1 has one close and ends `"reset"`; run 2 starts at session 2's minute 1 and ends `"open"`; `Run.session` is 0 and 1 |
| close at the edge | closes 3310, 3310 | no runs |
| edge now | minute 0 closes 3315 at 3290 to 3310; minute 1 closes 3316 at 3290 to 3312; minute 2 closes 3316 | edge 3310; `closes[1].edge_now` 3312 |
| beyond from the anchor | minute 0 prints 3300×100 and 3315×50, close 3315; minute 1 prints 3300×100 and 3316×60, close 3316; minute 2 | cumulative (1, 50) and (2, 110) |
| events, accepted | the "inside ends a run" run with gates 2 and 150 | STARTED (minute 0, 1, 100, edge 3310), ACCEPTED (minute 1, 2, 200, edge 3310), and no REJECTED |
| events, order at a flip | the "flip" runs with gates 2 and 150 | STARTED m0, REJECTED m1 (1, 100, edge 3310), STARTED m1, REJECTED m2 |
| events, same-minute accept | the "inside ends a run" run with gates 1 and 0 | STARTED m0 then ACCEPTED m0 |
| events, no reject on reset | the "reset and open" runs | STARTED only |
| events, accepted edge | the "edge now" run with gates 2 and 0 | ACCEPTED carries edge 3312 |
| accepted at, boundary | cumulative (1, 100), (2, 150); n 2, floor 150 | the second close |
| accepted at, none | the same; n 3 | `None` |
| accepted at, varying floor | floor 100 at minute 0 and 1,000 after; n 1 | the first close |
| bar spread, even | 100.0 to 101.0, tick 0.25, volume 10, close 101.0 | 2 at each of five prices |
| bar spread, remainder | volume 13, close 101.0 | 100: 2, 100.25: 2, 100.5: 3, 100.75: 3, 101: 3 |
| bar spread, tie | volume 12, close 100.5 | 100: 2, 100.25: 3, 100.5: 3, 100.75: 2, 101: 2 |
| bar spread, sparse | volume 3, close 100.0 | 100: 1, 100.25: 1, 100.5: 1, others omitted |
| bar spread, one price | 100.0 to 100.0, volume 7 | 100: 7 |

Every bar-spread test also asserts that the volumes sum to the input.

→ verify each commit with `python -m pytest tests/research/test_acceptance_replay.py -q` and ruff
on both files. Mutants, each killed by the named test: `+ timedelta(hours=6)` (CME day, summer);
`>=` in the `beyond` above branch (counted volume); judging each session's last minute (inside
ends a run); `>=` in the side test (close at the edge); a flip that continues the run (flip);
ACCEPTED carrying the anchored edge (events, accepted edge); STARTED sorted before REJECTED
(events, order at a flip); the tie going to the higher price (bar spread, tie); `>` for the floor
in `accepted_at` (accepted at, boundary); `"gone"` not ending the run (gone).
Report: `tasks/vp-upgrade-legs/l2a-report.md`, as for L1.

### Layer 2, leg L2b: the replay driver and parity matching

Files: `src/booksmart/research/acceptance_replay.py` (append), `tests/research/test_acceptance_replay.py`
(append), `tasks/vp-upgrade-legs/l2b-report.md`. Red first, as in L2a.

```python
@dataclass(frozen=True)
class Session:
    instrument: str                  # bare, such as "GCZ6"
    day: date                        # the CME day
    minutes: tuple[TapeMinute, ...]  # ascending by start

@dataclass
class ReplayResult:
    judged: dict[str, list[list[Judged]]]           # kind to one list per session
    events: dict[tuple[str, str], list[ArmEvent]]   # (kind, rule) at 2 closes and 150
    episodes: list[EpisodeEvent]                    # booksmart.episodes.events; arm 0 via the detector
    levels: list[dict[str, float | None]]           # per session, the four fixed levels
    profile_only: int                               # minutes skipped for want of a close

class ReplayMismatch(Exception): ...

async def replay(
    sessions: Sequence[Session], profile_factory: Callable[[], VolumeProfileTracker]
) -> ReplayResult
def cross_check(result: ReplayResult) -> None

@dataclass(frozen=True)
class EpisodeKey:
    instrument: str
    side: str                        # "LONG" or "SHORT"
    verdict: str
    minute: datetime

def match_parity(
    stored: Sequence[EpisodeKey], replayed: Sequence[EpisodeKey]
) -> tuple[int, list[EpisodeKey], list[EpisodeKey]]
def near_matches(unmatched_stored: Sequence[EpisodeKey], unmatched_replayed: Sequence[EpisodeKey]) -> int
```

`replay` does exactly this, in this order:

1. Build one profile with `profile_factory()`. Build ten arms, one for each kind in `KINDS` and
   each rule in `("minute", "beyond")`: a fresh `EventBus`, sync (not `async def`) collector
   functions subscribed to `ValueAreaExcursionEvent` and `ValueAreaAcceptanceEvent`, and
   `ValueAreaAcceptanceTracker(VolumeProfileConfig(acceptance_min_closes=2, acceptance_min_volume=150), bus, value_area=<provider>, count_rule=rule)`.
   The session kind's provider returns the cached value area. A fixed kind's provider returns
   `(L, L)` for the session's level L, or `(None, None)` when L is `None`.
2. For each session: the levels are the previous session's snapshot levels when the previous
   session has the same instrument, otherwise all `None`. Append them to `levels`. When the
   instrument differs from the previous session's, or there is no previous session, create
   `BreakAcceptDetector(instrument=session.instrument)`.
3. For each minute: build `TradeEvent(instrument, exchange_timestamp=minute.start, price, volume, side=Side.BUY)`
   for each print and feed them all to the profile. If `minute.close` is `None`, add 1 to
   `profile_only` and go to the next minute. Otherwise:
   1. If an earlier minute of this session was fed to the arms, record
      `detector.on_bar(closed_at=<that minute's start> + 60 s)`.
   2. Feed every arm the same trades, then one more:
      `TradeEvent(..., exchange_timestamp=minute.start + 59 s, price=minute.close, volume=0, side=Side.BUY)`.
   3. `await asyncio.sleep(0)`.
   4. Pass arm (`"session"`, `"minute"`)'s new raw events to the detector in arrival order,
      mapped as `runner.py:446-484` maps them: an excursion to `on_excursion(at=event.timestamp, kind, side, edge_price, closes, volume_outside, min_closes, min_volume, instant_regime="UNKNOWN", confirmed_regime="UNKNOWN")`,
      an acceptance to `on_acceptance(at=event.timestamp, side, consecutive_closes, volume_outside)`.
      Record whatever they return.
   5. Set the cached value area from `profile.get_state(session.instrument)`'s
      `value_area_low` and `value_area_high`, then append a `Judged` for this minute to each kind:
      the session kind with the cached pair, a fixed kind with its level pair.
4. At the session's end: record `detector.reset(at=<last fed minute's start> + 59 s)`, or at the
   session's first minute when nothing was fed; take `profile.snapshot(session.day, session.instrument)`
   and keep `pvah`, `pval`, `pdh`, and `pdl` from its `value_area_high`, `value_area_low`,
   `session_high`, and `session_low` (all `None` when it returns `None`); call
   `profile.reset_session()`; call every arm's `reset_session()`; set the cached value area to
   `(None, None)`.
5. Each arm's collected events become `ArmEvent`s: an excursion carries its `kind`, `side`,
   `edge_price`, `closes`, and `volume_outside`; an acceptance becomes `"ACCEPTED"` with
   `consecutive_closes`. `minute` is the event timestamp floored to the minute.

`cross_check` compares, for every kind and rule,
`expected_events(segment_runs(result.judged[kind], rule), 2, 150)` with `result.events[(kind, rule)]`,
and raises `ReplayMismatch` naming `kind/rule`, the first differing index, both events, and both
lengths.

`match_parity` is a multiset intersection on the whole key and returns the matched count and both
unmatched lists. `near_matches` pairs an unmatched stored key with an unmatched replayed key that
agrees on everything but a minute exactly one minute away, using each key at most once.

Tests use the real profile:
`VolumeProfileTracker(bin_size=1.0, config=VolumeProfileConfig(min_occupied_bins=1), level_separation=1.0)`.

| Test | Input | Expected |
| --- | --- | --- |
| a prior-high run | session 1 (GCZ6): three minutes with one print each, 100×10, 101×10, 100×10, closes 100, 101, 100. Session 2 (GCZ6): 102×100 close 102; 103×100 close 103; 103×1 close 103 | `levels[1]["pdh"]` is 101.0 and `levels[0]` is all `None`; `events[("pdh", "minute")]` is STARTED (above, 101.0, 1, 100, session 2 minute 0) then ACCEPTED (above, 101.0, 2, 200, minute 1); `cross_check` returns `None` |
| a roll drops the levels | the same with session 2 on GCG7 | `levels[1]` all `None`; `events[("pdh", "minute")]` empty |
| the ordering | one session: minute 0 prints 100×100 close 100; minute 1 prints 103×10 close 103; minute 2 prints 103×1,000 close 103; minute 3 prints 100×1 close 100 | first assert the geometry with a second profile fed the same prints: `close_1 > vah` through minute 1 and `close_1 <= vah` through minute 2. Then the session arm (`minute` rule) holds STARTED at minute 1. Adjust the prints until both preconditions hold; never drop them |
| the detector sees arm 0 | the ordering input | `episodes` holds one INVALIDATED, side LONG, opened in minute 1 |
| a profile-only minute | a minute with `close=None` between two fed minutes | `profile_only` is 1, and no kind has a `Judged` for that minute |
| cross-check catches a difference | the prior-high result with one event removed from `events[("pdh", "minute")]` | `ReplayMismatch` matching `pdh/minute` |
| parity multiset | stored [a, a, b], replayed [a, c] | matched 1; unmatched stored [a, b]; unmatched replayed [c] |
| near matches | b and c equal but for a minute one minute later | 1 |

Mutants: refresh the cached value area before feeding the arms (the ordering); skip the detector
drain (the detector sees arm 0); take levels regardless of instrument (a roll drops the levels);
compare only lengths in `cross_check` (cross-check catches a difference, since that test removes
one event and inserts a different one in its place: write the test that way); match on the key
without `verdict` (parity multiset, with a key differing only by verdict added to the input).
→ verify with the file-scoped pytest and ruff, as in L2a. Report: `tasks/vp-upgrade-legs/l2b-report.md`.

### Layer 2, leg L2c: scoring

Files: `src/booksmart/research/acceptance_scoring.py`, `tests/research/test_acceptance_scoring.py`,
`tasks/vp-upgrade-legs/l2c-report.md`. Red first.

```python
DISTANCE = {"GC": 6.1, "ES": 5.375, "NQ": 20.0}
NQ_SENSITIVITY = 20.5
HORIZON = timedelta(minutes=60)
GRID_CLOSES = (1, 2, 3, 4, 5, 6, 8, 10)
GRID_Q = (0, 0.25, 0.5, 1, 2, 4, 8)

@dataclass(frozen=True)
class Tally:
    decided: int
    cont: int
    @property
    def rate(self) -> float | None: ...        # cont / decided, None at 0

@dataclass(frozen=True)
class Cell:
    rule: str
    form: str                                  # "absolute" or "share"
    min_closes: int
    q: float
    floor: int | None                          # the contracts, for "absolute"

def direction(side: str) -> str                # "above"/"LONG" to "UP", "below"/"SHORT" to "DOWN"
def race_table(series, stamps, minutes, distance, hours) -> dict[datetime, RaceVerdict]
def tally(events: Iterable[tuple[datetime, str]], races: Mapping[datetime, RaceVerdict]) -> Tally
def hourly_up_rate(races: Mapping[datetime, RaceVerdict]) -> dict[int, float]
def base_rate(events, hourly) -> tuple[float | None, int]
def ny_minute_of_day(ts: datetime) -> int
def minute_volume_medians(minutes: Iterable[Judged]) -> tuple[float, dict[int, float]]
def absolute_floors(median_minute_volume: float) -> tuple[int, ...]
def share_floor_at(q, by_minute_of_day, overall) -> Callable[[Close], float]
def scored_runs(runs, kind, min_closes, floor_at) -> tuple[list[tuple[datetime, str]], list[tuple[datetime, str]]]
def best_cell(scores: Mapping[Cell, tuple[Tally, Tally]], min_decided: int = 30) -> Cell | None
def product_verdict(acc: Tally, rej: Tally, base: float | None, min_decided: int = 20) -> str
def kind_verdict(per_product: Mapping[str, str]) -> str
def reclaims(runs: Sequence[Run], kind: str) -> list[tuple[datetime, str]]
```

Behaviour:

- `race_table`: for each minute, `forward_window(series, stamps, minute, HORIZON, hours=hours)`;
  `UNSCORABLE` when the reference is `None`, else
  `first_touch_race(reference, distance, window, window_complete=complete)`.
- `tally`: an event is decided when its race is UP or DOWN; it continues when the race equals its
  direction. A minute missing from `races` is not decided.
- `hourly_up_rate`: per UTC hour, UP over UP plus DOWN, over every minute in `races`; hours with
  nothing decided are absent.
- `base_rate`: the mean over events of P(the event's direction | its UTC hour), where P(DOWN) is
  1 − P(UP). An event whose hour is absent is left out and counted in the second return value.
- `ny_minute_of_day`: hour × 60 + minute in New York time.
- `minute_volume_medians`: each minute's volume is the sum of its prints. Returns the overall
  median and the median for each New York minute of day.
- `absolute_floors(m)`: the sorted distinct values of `math.floor(q * m + 0.5)` for q in
  `GRID_Q`, plus 150.
- `share_floor_at`: `q × by_minute_of_day[ny_minute_of_day(close.at)]`, falling back to
  `q × overall` for a minute of day the fit window never saw.
- `scored_runs`: a run of `kind` is scored only when its side is `AWAY[kind]` for a fixed kind, or
  on either side for `"session"`. Accepted: `accepted_at(run, min_closes, floor_at)` isn't `None`,
  scored at that close's minute in `direction(run.side)`. Rejected: not accepted and `end` is
  `"inside"` or `"flip"`, scored at `ended_at` in `direction(run.side)`. Runs ending `"gone"`,
  `"reset"`, or `"open"` without acceptance are neither.
- `best_cell`: among cells whose two tallies each have `decided >= min_decided`, the highest
  `acc.rate - rej.rate`; ties go to the smaller `min_closes`, then the smaller `floor` for
  `"absolute"` or the smaller `q` for `"share"`. `None` when no cell qualifies.
- `product_verdict`: `"pass"` when both tallies reach `min_decided`, `acc.rate > rej.rate`, and
  `acc.rate > base`; `"fail"` when both reach `min_decided` and either comparison doesn't hold;
  otherwise `"insufficient"`, including a `None` base.
- `kind_verdict`: `"pass"` when all three products pass; `"fail"` when any fails; otherwise
  `"insufficient"`.
- `reclaims`: within one session and one fixed kind, a run on the away side that accepted at 2 and
  150, followed later in the same session by a run on the other side that also accepted at 2 and
  150. Scored at the second run's acceptance minute, in that run's direction. Count only the first
  such run after each away acceptance.

Tests: hand-built races and runs with values chosen so each comparison is decided by one count.
At least these: the four directions; a tally over UP, DOWN, NEITHER, AMBIGUOUS, and a missing
minute (decided 2, cont 1); a base rate with a DOWN event in an hour whose UP share is 0.75
(contributes 0.25); `absolute_floors(100)` is `(0, 25, 50, 100, 150, 200, 400, 800)`; a share
floor for a seen and an unseen minute of day; `scored_runs` excluding a gone, a reset, and a
toward-side fixed run; `best_cell` breaking a tie on closes and then on floor; a cell with 29
decided excluded; `product_verdict` at `acc.rate == base` returning `"fail"`; each
`kind_verdict` combination; a reclaim inside one session and none across two; a `race_table` over
four bars where the first touch is UP at distance 6.1.
Mutants: the tie-break reversed; `>=` against the base; `min_decided` compared with `>`;
P(UP) used for a DOWN event; a reclaim allowed across sessions; `"gone"` counted as a rejection.
→ verify with the file-scoped pytest and ruff. Report: `tasks/vp-upgrade-legs/l2c-report.md`.

### Layer 2, leg L2d: the repeat-call screen

**Withdrawn 2026-09-25, and not dispatched.** The operator ruled that the candlestick specialist's
H12 deny covers R7 option 1's situation. The leg stays as written, as the design R7 would return
with (design section 5).

Files: `src/booksmart/research/repeat_calls.py`, `tests/research/test_repeat_calls.py`,
`tasks/vp-upgrade-legs/l2d-report.md`. Red first.

```python
IN_SAMPLE = (datetime(2026, 9, 13, 21, tzinfo=timezone.utc), datetime(2026, 9, 18, 21, tzinfo=timezone.utc))
GAP = timedelta(minutes=30)
KNOWN_FLAGGED = {555: True, 556: True, 557: True, 579: True, 580: True, 578: False}
KNOWN_FIRSTS = (554, 577)

@dataclass(frozen=True)
class CallRow:
    signal_id: int
    code: str
    instrument: str                  # "NQU6:CME"
    product: str                     # "NQ"
    side: str                        # "LONG" or "SHORT"
    at: datetime                     # generated_at
    p0: float | None
    p30: float | None
    t1: bool | None                  # None: no outcome rows
    t_idx1: bool | None
    payoff: float | None             # first target distance over stop distance
    cost: float | None               # round-trip cost in R

MIN_N = 30

@dataclass(frozen=True)
class Flags:
    first: bool                      # the run's first call
    primary: bool | None             # None when a price is missing
    secondary: bool | None

def price_at(series: list[Bar], stamps: list[datetime], t: datetime) -> float | None
def outcome(events: Sequence[tuple[datetime, str, int | None]]) -> tuple[bool | None, bool | None]
def net_r(row: CallRow) -> float | None
def chain(rows: Sequence[CallRow]) -> list[list[CallRow]]
def flags(runs: list[list[CallRow]]) -> dict[int, Flags]
def screen(rows, flag_by_id, *, in_sample=IN_SAMPLE) -> dict
def known_answer_mismatches(flag_by_id: Mapping[int, Flags]) -> list[str]
```

Behaviour:

- `price_at`: the close of the last bar whose `at + 1 minute <= t`, or `None`. Bars are stamped at
  the minute start (premise 7), so a bar still open at `t` is never read.
- `outcome`: `t1` is `True` when a TARGET_HIT with index 0 has a timestamp strictly before the
  first STOP_HIT, or any TARGET_HIT with index 0 exists and there is no STOP_HIT; `False` when there
  is a STOP_HIT but no such target; `None` when there is neither a TARGET_HIT with index 0 nor a
  STOP_HIT, including when there are no rows. So `False` always means the stop came first, which
  is what lets `net_r` charge it -1 (premise 60). A TARGET_HIT at the same timestamp as the first
  STOP_HIT doesn't count. `t_idx1` is `True` when any TARGET_HIT has index 1 or more, `None` when
  there are no rows.
- `net_r` (I26): `None` when `t1`, `payoff`, or `cost` is `None`; `payoff - cost` when `t1` is
  `True`; `-1.0 - cost` when `t1` is `False`.
- `chain`: group by (`instrument`, `side`), sort by `at`, and start a new run when the gap to the
  previous call exceeds `GAP`. A gap of exactly 30 minutes chains.
- `flags`: a run's first call gets `first=True` and `None` flags. For a later call, primary is
  `p0 < first.p0` for LONG and `p0 > first.p0` for SHORT; secondary is `p0 < p30` for LONG and
  `p0 > p30` for SHORT. A missing price makes that flag `None`.
- `screen`: over calls outside `IN_SAMPLE` that aren't first and carry a `net_r`: for
  primary-flagged calls and for unflagged calls, the n, the mean net R, and the T1 rate. `verdict`
  is `"insufficient"` when either n is below `MIN_N`, `"pass"` when the flagged mean net R is
  strictly below the unflagged mean, and `"fail"` otherwise. Also the same split on the secondary
  flag and on `t_idx1`, and the in-sample figures for context, all report-only.
- `known_answer_mismatches`: one line for each known id whose primary or secondary flag differs
  from `KNOWN_FLAGGED`, and for each of `KNOWN_FIRSTS` that isn't first. An id missing from the
  input is a mismatch.

Tests: `price_at` at the boundary (a bar at `t - 1 min` is read, a bar at `t` isn't); `outcome`
for target-before-stop, a same-timestamp tie, stop only, no rows, target after stop, an index 2
target, and rows holding neither a target nor a stop (`None`); `net_r` at payoff 2.0 and cost 0.1 for a hit (1.9) and a miss (-1.1), and `None` for each
missing input; `chain` at a 30-minute and a 30-minute-1-second gap and across two instruments;
`flags` for LONG and SHORT in both directions and with a missing price; `screen` on hand-built sets
of 30 flagged and 30 unflagged calls where the flagged mean net R is below the unflagged (`pass`),
then equal (`fail`), then 29 flagged (`insufficient`); a known-answer set that matches and one
that doesn't.
Mutants: `<=` for the price boundary; a same-timestamp target counted; rows with neither a target
nor a stop giving `False`; `net_r` adding the cost
instead of subtracting it; `>=` for the gap; the primary comparison flipped for SHORT; in-sample
calls kept in the screen; `<=` in the pass comparison; `MIN_N` compared with `<=`.
→ verify with the file-scoped pytest and ruff. Report: `tasks/vp-upgrade-legs/l2d-report.md`.

### Layer 2, leg L2e: the replay script

Files: `scripts/replay_value_area_acceptance.py`, `tests/scripts/test_replay_value_area_acceptance.py`,
`tasks/vp-upgrade-legs/l2e-report.md`. Red first for the pure helpers. The leg never runs a phase;
it runs only the tests and `python scripts/replay_value_area_acceptance.py --help`.

Imports follow `scripts/score_ledger_output.py:27-42`: `sys.path` gains `ROOT_DIR / "src"` and
`ROOT_DIR`, and `query`, `parse_stamp`, and `load_bars` come from `scripts.replay_ledger`.

Arguments: `--phase {parity,fit,holdout,r8,bar}` (required), `--product {GC,ES,NQ,all}` (default
`all`), `--out` (default `tasks/vp-acceptance-replay`).

At start: if any environment variable begins `VOLUME_PROFILE_`, print the names and exit 2 (I22).

The SQL, with `{root}`, `{start}`, and `{end}` filled by the script (`{end}` exclusive):

```sql
-- prints
COPY (SELECT instrument, date_trunc('minute', ts) AS minute, price, sum(volume) AS volume
      FROM public.trades
      WHERE ts >= '{start}' AND ts < '{end}' AND volume > 0 AND left(instrument, 2) = '{root}'
      GROUP BY 1, 2, 3 ORDER BY 1, 2, 3) TO STDOUT WITH CSV HEADER
-- live closes
COPY (SELECT instrument, date_trunc('minute', ts) AS minute,
             (array_agg(price ORDER BY ts DESC,
                CASE WHEN trade_id ~ '^[A-Z0-9]+:[0-9]+:[0-9]+$'
                     THEN split_part(trade_id, ':', 3)::bigint END DESC NULLS LAST))[1] AS close
      FROM public.trades
      WHERE source = 'live' AND ts >= '{start}' AND ts < '{end}' AND left(instrument, 2) = '{root}'
      GROUP BY 1, 2 ORDER BY 1, 2) TO STDOUT WITH CSV HEADER
-- bars
COPY (SELECT instrument, timestamp AS minute, high, low, close, volume
      FROM public.minute_bars
      WHERE timestamp >= '{start}' AND timestamp < '{end}' AND left(instrument, 2) = '{root}'
      ORDER BY 1, 2) TO STDOUT WITH CSV HEADER
-- stored episodes
COPY (SELECT instrument, side, verdict, opened_at FROM public.pattern_episodes
      WHERE episode_type = 'BREAK_ACCEPT' AND opened_at >= '2026-09-02T00:00Z'
      ORDER BY opened_at) TO STDOUT WITH CSV HEADER
-- R8 waits
COPY (SELECT instrument, generated_at FROM booksmart_data.staging_mech_directives
      WHERE generated_at >= '2026-09-01T00:00Z'
        AND rules_fired LIKE '%overextension from value%'
      ORDER BY generated_at) TO STDOUT WITH CSV HEADER
-- signals and outcomes
COPY (SELECT s.id, s.signal_code, s.instrument, s.signal_type, s.generated_at,
             s.payload->>'entry_price' AS entry, s.payload->>'stop_loss' AS stop,
             s.payload->'targets'->0->>'price' AS target1,
             e.ts, e.update_type, e.target_index
      FROM booksmart_data.signals s
      JOIN booksmart_data.signal_events e
        ON e.signal_id = s.signal_code AND e.instrument = s.instrument
      WHERE s.generated_at >= '2026-09-01T00:00Z'
      ORDER BY s.id, e.ts) TO STDOUT WITH CSV HEADER
```

Pure helpers, each tested with hand-built row dictionaries of strings:

- `assemble_sessions(print_rows, close_rows, bar_rows) -> list[Session]`: prints grouped by
  (instrument, minute); the close is the live close (`live=True`), else the bar close
  (`live=False`), else `None`; a minute with a close but no prints still becomes a `TapeMinute`
  with no prints. Per CME day, keep the instrument with the most print volume (a tie goes to the
  name that sorts last) and drop the rest, counting them. Sessions come out in day order.
- `assemble_bar_sessions(bar_rows, tick) -> list[Session]`: every minute's prints from
  `prints_from_bar`, its close the bar close, `live=False`; the same per-day instrument rule by bar
  volume.
- `current_cme_day_start(now) -> datetime`: the latest 17:00 New York time at or before `now`, in
  UTC. Phases end their windows there, so only complete CME days are read.
- `live_profile_factory(product_id) -> Callable[[], VolumeProfileTracker]`: exactly
  `main.py:2224` and `:2568-2572`: `get_product`, `load_template(template_path_by_product()[product_id])`,
  `load_heatmap_config(template, tick_size=spec.tick_size)`, `load_volume_profile_config(template)`,
  and `VolumeProfileTracker.from_heatmap_config(heatmap, vp_config=vp, event_bus=None)`.
- `parity_universe(stored, sessions) -> (stored_in, stored_out)`: stored episodes whose CME day
  has a replayed session on the same instrument are in; the rest are out and counted.
- `precision_eligible(key, spans, live_minutes) -> bool`: the replayed key's minute lies inside
  the instrument's stored span and that minute's `TapeMinute.live` is `True`.

Phases, each writing a Markdown report headed with the run time, `git rev-parse HEAD`, the loaded
profile config per product, and the window:

- **parity:** for each product, load all CME days on or after 2026-09-02 up to
  `current_cme_day_start(now)`, starting the load at 2026-09-01T21:00Z. `replay`, then
  `cross_check`; a mismatch prints it and exits 1. Match arm 0's episodes against the stored ones
  (`EpisodeKey` with `verdict` from the enum's value and the minute floored). Report per product:
  stored in and out of the universe, replayed, eligible, matched, recall, precision, near matches,
  unmatched counts per CME day, and profile-only minutes. The last line reads `PARITY: PASS` when
  every product reaches 0.90 on both, else `PARITY: FAIL`, and a fail exits 1. File: `parity.md`.
  **Since D626 (2026-10-05):** a key whose minute lies in a queue overflow span leaves both sides
  before the match. A span opens at the minute of the last sample before
  `feed.queue_overflow_drops` rises, and runs to the next process start or the CME day end. The
  report prints the excluded counts, and the figures on every key beside the judged ones.
- **fit:** refuse with exit 2 unless `parity.md` ends `PARITY: PASS`. Replay each product's fit
  window (I12). Build `race_table` over every judged minute with `DISTANCE[product]`, the
  medians, and every cell for each verdict kind, rule, and form. Score with `scored_runs`, pick
  `best_cell`, and write `fit.json` (per product: medians, and per verdict kind, rule, and form, the
  chosen cell or `null`, with its fit tallies) and `fit.md` (the top five cells per kind, and arm
  0's own tallies at 2 and 150).
- **holdout:** refuse with exit 2 unless `git log -1 --format=%H -- <out>/fit.json` prints a sha
  and `git diff --quiet HEAD -- <out>/fit.json` succeeds. Replay from the session before the
  holdout's first day, so the first holdout day has its priors, and score the holdout days only.
  Report per product and kind: `product_verdict` on the `beyond` absolute cell, the base rate and
  how many events it left out, `kind_verdict`, both replacement tests of I15, share against
  absolute, `minute` against `beyond` at the fitted cells and at 2 and 150, the NQ line again at
  20.5, and the reclaims. Name the `fit.json` commit. File: `holdout.md`.
- **r8:** replay every CME day on or after 2026-09-02 per product. For each WAIT: the accepted runs
  standing at 2 and 150 for each kind and rule on that instrument (I20), and the same product's
  signals within 30 minutes either side with their `t1`. File: `r8-overlap.md`.
- **bar:** first the coverage: bar minutes per product per CME day on or after 2026-07-01. Then
  replay the exact window twice, once from trades and once from bars, and report per product the
  share of runs at 2 and 150 matched on (kind, rule, side, first-close minute). For each product at
  0.9 or more, re-score it on or after 2026-07-01 at 2 and 150 and at its fitted cells, marked
  report-only. File: `bar-tier.md`.

Tests cover the pure helpers only: `assemble_sessions` choosing a live close over a bar close, a
bar close when there is no live trade, `None` when there is neither, a close-only minute, and the
volume rule for the instrument (with a tie); `current_cme_day_start` in summer and winter, and at
exactly 17:00 New York time; `parity_universe` and `precision_eligible` on hand-built keys; and the
exit-2 refusal with `VOLUME_PROFILE_X` set, through `monkeypatch.setenv` and calling `main([...])`.
Mutants: the bar close preferred over the live one; a tie going to the name that sorts first;
`current_cme_day_start` at 16:00; the environment refusal removed.
→ verify: the file-scoped pytest, ruff, and `python scripts/replay_value_area_acceptance.py --help`
exiting 0. Report: `tasks/vp-upgrade-legs/l2e-report.md`.

### Layer 2, leg L2f: the screen script

**Withdrawn 2026-09-25 with leg L2d, and not dispatched.**

Files: `scripts/screen_repeat_calls.py`, `tests/scripts/test_screen_repeat_calls.py`,
`tasks/vp-upgrade-legs/l2f-report.md`. Red first for the pure helper.

It loads the signals-and-outcomes query above and `load_bars(since="2026-08-31T00:00Z")`, builds
one `CallRow` per signal with `p0 = price_at(bars[bare], stamps, at)` and
`p30 = price_at(..., at - 30 min)`, where `bare` is the instrument before its colon and `t1` and
`t_idx1` come from `outcome`. Each call's `payoff` is `|target1 - entry| / |entry - stop|` and its
`cost` is round two's `cost_r(product_of(instrument), risk / t3_distance(product))`, where `risk`
is `|entry - stop|` (I26, premise 58). That is two ticks over the stop distance. `cost_r` comes
from `scripts.score_state_expectancy`, `t3_distance` from `booksmart.research.episode_outcomes`,
and `product_of` from `scripts.replay_ledger`. A missing price or a zero `risk` gives `None` for
both. It runs `chain`, `flags`, and `known_answer_mismatches`; any mismatch prints each line and
exits 2 before anything is written. Otherwise it writes `tasks/vp-acceptance-replay/r7-screen.md`:
the population, the out-of-sample split with n, mean net R, and T1 rate per group, a line reading
`VERDICT: PASS`, `VERDICT: FAIL`, or `VERDICT: INSUFFICIENT`, the secondary and `t_idx1` lines, and
the in-sample figures.

The pure helper is `rows_to_calls(rows, bars) -> list[CallRow]`. Test it on hand-built rows: one
signal with two outcome rows becomes one `CallRow`, a signal whose bars are missing gets `None`
prices, the bare-symbol lookup strips `:CME`, a GC call at entry 100, stop 99, and target 102
gets `payoff` 2.0 and `cost` 0.2, and a call whose stop equals its entry gets `None` for both.
Mutants: keying bars on the full instrument; the payoff inverted (stop distance over target
distance).
→ verify: the file-scoped pytest, ruff, and `--help` exiting 0. Report:
`tasks/vp-upgrade-legs/l2f-report.md`.

### Layer 2 runs, in the dispatching session

Each command below reads production through `docker compose exec` and can run past a leg's 120 s,
so none is a leg's. Run from the worktree with `$env:PYTHONPATH="src"`, and commit each report path-scoped
before the next phase.

1. `python scripts/replay_value_area_acceptance.py --phase parity` → verify: `parity.md` ends
   `PARITY: PASS`. **On `PARITY: FAIL` or a cross-check mismatch, stop and report to the operator;
   no fit runs.**
2. `--phase fit` → verify: `fit.json` and `fit.md` exist; commit both **before** step 3.
3. `--phase holdout` → verify: `holdout.md` names the `fit.json` commit.
4. `--phase r8` → verify: `r8-overlap.md` lists 15 WAITs, or states the count it found and why it
   differs.
5. `--phase bar` → verify: `bar-tier.md` opens with the coverage table.
6. Withdrawn 2026-09-25 with leg L2f: the repeat-call screen doesn't run.

### Layer 2 close

1. The full gates and contract check 10, as at the layer 1 close. Then `opus-code-reviewer`, as
   at the layer 1 close's steps 4 and 5, over `<base>..vp-upgrade` when layer 1 was never merged
   and over `<layer 1 merge>..vp-upgrade` when it was. Its scope is the files the legs touched plus
   their direct callers and callees, and its report goes to `docs/vp-upgrade-l2-review.md`.
2. Allocate the next `Dnnn` in `docs/work-inventory.md` immediately before the edit, and write one
   row: each kind's verdict per product with its decided counts, parity's figures, the replacement
   decisions, the R8 overlap, the bar tier's agreement, and the readings
   ruled out. Commit it path-scoped at once.
3. Update this STATUS and the research plan's, merge `vp-upgrade` into `main` as at the layer 1
   close, push, and **stop**. Layer 3 starts from its own plan revision.

## Layer 3 outline

Not planned here; each line becomes a step in a later revision, after layer 2's verdicts.

- Each passing reference kind switched on as a state-only instance for each product whose holdout
  passed, through new keys in `VolumeProfileTemplate`. The shipped instance stays exactly as it is.
- The episode payload gains the count rule, so a query splits the eras without a date. Decide
  whether its `edge_price` should be the anchored edge for ACCEPTED as it is for the other two
  kinds (premise 37); that's a change to what stored rows mean, so it needs its own row.
- The deadline docstring stops citing three to five closes (design W15).
- R3's table and migration, its opening types, and their backfill.
- Image before config: the template keys land in an image before any template names them, because
  `config/` is live on the next process start.
- Not R7 option 1: the operator's ruling of 2026-09-25 hands its situation to the candlestick
  specialist's H12 deny.
- F8b isn't layer 3. It follows layer 3's verdicts, on its own go, with the screen before deploy
  that the signal diagnosis handoff section names.
- Every deploy waits on the operator's go. D589's C1 and Q1 now decide only whether the shipped
  instance's filing comes back, which a template key does without a deploy.

## The signal diagnosis handoff

`tasks/vp-handoff-from-signal-diagnosis-2026-09-23.md` hands this work two items and three
recommendations (I27). The answers are mine, as the design calls are, under the operator's ruling
of 2026-09-23.

| Handoff item | Answer | Where it lands |
| --- | --- | --- |
| 1. `volume_profile` never votes | Two separate things. The **deferral** (`developing_va_unimplemented`) ends with F8b, after layer 3's verdicts and on its own go (design section 4.8, step 5). The **vote** isn't planned: design rule 2 keeps the profile out of fusion, and no measurement says a profile state carries a side, since its count of scorable directional votes is zero by construction (premise 59). A profile state still reaches the directive without a vote, through R8's escape and the reversal invalidation, which is why F8b is its own go | F8b's own plan revision |
| 2. D595's re-run on persisted states | Runs after an F8b deploy: `scripts/score_dimension_states.py` scores the persisted states the way it scored the other five dimensions | The weekly review after that deploy |
| Recommendation 1: screen before a state votes or lifts a gate | Taken, and moved ahead of the deploy. D595's re-run can only score persisted findings, so it measures after a deploy. F8b's plan revision adds a replay phase that writes the would-be state per minute from this plan's replay, then scores it with round two's method (`scripts/score_state_expectancy.py`): a trade on each state, in R after costs, against the same trade at nearby minutes, with a holdout. There's no base rate to borrow, because the only non-degraded states on record came from the LLM specialist before the mech switch (premise 55) | F8b's own plan revision |
| Recommendation 2: net expectancy, not the win rate | Taken. R7's screen judged net R per trade after costs (I26) until it was withdrawn on 2026-09-25. The R6 fit objective (I14, I15) stays as it is, because it measures whether an accepted state continues, not what a trade earns. F8b's screen above is in R after costs | I26 here; F8b's plan revision |
| Recommendation 3: two held plans share F8b's files | Layers 1 and 2 touch none of `ai/mech_dimensions.py`, `ai/mech_directive.py`, `ai/specialists/fusion.py`, or `signals/repository.py`, so neither held plan collides with them. F8b rebases on whichever of `tasks/divergence-gate-2026-09-22.md` and `tasks/panel-unblind-2026-09-22.md` lands first | F8b's own plan revision |

Measured facts 1, 2, 6, and 7 of the handoff were already premises here or in the research plan.
Fact 3 is premise 55. Fact 5 is premise 59's consequence.

## Risks

- **The holdout may well be insufficient.** GC has about four CME days on or after 2026-09-18, and
  ES and NQ have traded Z6 since 09-18 with their fixed levels starting a session later. The holdout phase
  can be re-run later on more sessions against the same committed `fit.json`, which isn't tuning.
- **Multiple comparisons.** About 720 cells per product are fitted, and the best is optimistic by
  construction. The holdout is the only guard, which is why nothing is tuned after it.
- **Parity can miss for reasons the replay can't reproduce.** Seeding drops events live
  (premise 34); a restart rebuilds the live profile from stored trades; about 2% of minutes are
  missing; `backfill_vp` minutes (premise 8) may never have reached the live process; GC's bar
  close differs from its last trade in one minute in five (premise 5); an outage inside an
  instrument's span removes stored episodes; and a recorder restart resets the `trade_id` sequence
  (premise 25), which can misorder two prints in the same second. The per-day unmatched counts
  exist to show where a miss concentrates.
- **Cost of `get_state` per minute.** It computes HVNs and LVNs as well as the value area. About
  83,000 calls across three products is expected to take minutes, not hours; if it doesn't, the
  fix is a public value-area accessor on the tracker, which is a code change for a later plan and
  not a private read here.
- **The bar tier before September.** `minute_bars` holds one contract per product with a roll
  inside it, migration 0037 re-based the table on 2026-08-20, and `backfill_vp` wrote synthetic
  rows. The coverage table comes first so a thin or mixed stretch is visible before it's scored.
- **Profile-only minutes are uncounted until the replay runs.** The parity report counts them.

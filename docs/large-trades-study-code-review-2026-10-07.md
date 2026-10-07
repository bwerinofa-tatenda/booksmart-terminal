# Large trades study: code review of `a5fdb344..e7561a3d` (2026-10-07)

## STATUS

- **STATUS:** complete
- **LAST UPDATED:** 2026-10-07T13:09:25Z (pasted from `date -u`; the interim block's "13:40Z" was typed and wrong)
- **TOOLS:** Bash alive (`git rev-parse HEAD` printed a 40-character sha on every check). The worktree HEAD moved during the review (`55501914`, `ced1728b`, last seen `6705c3d6`); every citation is against `e7561a3d` and resolves with `git show e7561a3d:<path>`. Mutants were applied in a scratch copy, `D:/bs-worktrees/lt-review-mut-7f3a` (`git archive e7561a3d src tests scripts pyproject.toml config`), never in the worktree, because the dispatching session runs the full suite there. The scratch copy is still on disk; it is mine and can be deleted.
- **RANGE:** `a5fdb344..e7561a3d`, worktree `D:/bs-worktrees/bs-large-trades`, branch `large-trades-study`
- **DONE:** plan read (CONTRACT, Premises, DECIDED 1 to 17, Steps, M1 to M10, result, Mutation); every changed `src/` file, the script and the tests read; readers of the `large_trades` context dict checked; 13 mutants applied (9 survived, 4 killed)
- **NEXT:** nothing. The caller adjudicates.

## Verdict

No blocker. The vote does what DECIDED 2 to 5 say, no reader under `src/` still expects an old state name, the seed and the live feed can't double count, and the measurement script implements M1 to M10 as written with no outcome leak. The result sentence ("no measured edge, defaults stay 3 and 0.33") follows from the tables and M7.

What I'd fix before merge is test strength: nine applied mutants survive, and three of them sit on guards the plan names as deliverables (bounded growth of the store, no lookahead in the measurement, selection on the discovery half only). One finding is about the evidence and belongs to the operator, not the implementer: the measurement's own table says the profit gate keeps the worse half of the leans.

All findings are **non-blocker**.

## Findings, ranked by cost if shipped

### F1. The profit gate selects the weaker leans, by the measurement's own table (axis 5; operator decision)

- **Where:** plan `tasks/large-trades-study-2026-10-07.md`, "The measurement's result", the M8 profit-gate table; code `src/booksmart/indicators/large_trades/study.py:219-226` and `:194`.
- **What:** the leans that are out of profit beat the leans that vote, in both halves: discovery +0.111 (z +1.62) against -0.038 (z -0.57), holdout +0.065 (z +1.33) against +0.039 (z +0.54). The plan reads this as "neither half reaches 1.65", which is true per half and understates two same-direction halves (about z 2.1 combined if the halves are independent; **analytic**, I did not recompute it from the rows).
- **Scenario:** large buyers are underwater; the study says ONE_SIDED BUY and casts no vote. On this sample that is the case with the better forward return, and the in-profit case that does vote has a negative discovery mean.
- **Why it is not a code defect:** the gate is DECIDED 4, and M8 says the gate is reported and not selected on. The code follows the plan.
- **Fix:** none in code. Record the reading in the plan's result as it stands ("out-of-profit leans outperform in both halves; candidate for the next discovery round"), instead of the sentence that only says neither reaches the bar.

### F2. The no-lookahead guard of the measurement is unpinned (axis 2, applied)

- **Where:** `scripts/large_trade_study_measure.py:187-239` (`reads_for`), the slice `prints[bisect_right(print_stamps, at - RETENTION) : bisect_right(print_stamps, at)]`; `tests/test_large_trade_study_measure.py`.
- **Mutant T6 (applied, survived):** upper bound of the slice removed, so each study holds prints after its read time. 178 passed.
- **Mutant T7 (applied, survived):** lower bound removed, so each study holds prints older than 24 hours.
- **Scenario:** a later edit to the slice lets a print stamped after the read time into the study. Every lean then partly knows the outcome, the table shows an edge, and the defaults get moved on it. This is the one way this script can produce a false pass, and nothing fails.
- **Fix:** one test with a print one minute after a grid read on the opposite side and large enough to flip the lean; assert the read's side. A second with a print 25 hours before the read.

### F3. `report()` has no test; the selection wiring is unpinned (axis 2 and 6, applied)

- **Where:** `scripts/large_trade_study_measure.py:408-549`; `select` `:304-307`, `verdict` `:310-318`.
- **Mutant T8 (applied, survived):** `report()` selects the cell on the holdout half instead of the discovery half.
- **Mutant T9 (applied, survived):** `defaults` always the fallback, so a passing cell never sets the defaults.
- **Scenario:** T8 is selection on the test set, the exact error M5 to M7 exist to prevent; with it, a later re-run reports a "pass" that is noise. `select` and `verdict` are tested as functions, but nothing checks which half `report()` hands them.
- **Fix:** one test that calls `report()` on a small synthetic row set where the best discovery cell and the best holdout cell differ, and asserts the selected pair and the defaults line through the returned or printed structure (the stable key, not the sentence).

### F4. Bounded growth of the 24-hour store is unpinned (axis 2, applied; CONTRACT deliverable 2)

- **Where:** `src/booksmart/indicators/large_trades/tracker.py:147-149` (prune in `on_trade`), `:57` (`_prints`, no `maxlen`); `src/booksmart/backfill/seeder.py:441-483`.
- **Mutant T1 (applied, survived):** `on_trade` never prunes.
- **Mutant T5 (applied, survived):** the seed query has no 24-hour bound.
- **Scenario:** `get_state` filters by age on read (`:186-192`), so a store that never prunes returns correct studies and every test passes while the deque grows for the life of the process. A week of GC large prints is small, so the cost is slow memory growth, not a wrong vote.
- **Related, by reading:** the prune runs only when a trade arrives, and a floor set very low makes `_prints` hold every trade for 24 hours. Neither is reachable with the shipped config.
- **Fix:** assert through the seam that already exists: feed prints 25 hours apart, then lower `now` cannot bring the old print back. Simplest form is `seed_prints` plus `on_trade` followed by `get_state(reference_time=<old>)` showing the old print gone; if no public seam shows it, a `# hygiene:` assert on the length is the honest exception here.

### F5. LEANING is never tested with different prices on the two sides (axis 2, applied; DECIDED 4)

- **Where:** `study.py:222-225`; `tests/test_large_trade_study.py`, `tests/ai/test_mech_dimensions_large_trades.py`.
- **Mutant T3 (applied, survived):** in profit judged against the other side's average price (`sell_avg_price` for a BUY lean).
- **Scenario:** buys average 2350, sells average 2340, last 2345, net share leans BUY. Correct: out of profit, no vote. Mutant: in profit, LONG vote. This is a wrong-side-of-the-gate vote on the signal path, and only ONE_SIDED pins the average.
- **Fix:** one LEANING case with the last price between the two averages, asserted on `read_study(...).votes` and on the classifier's bias.

### F6. The study's last price is not pinned to the contract filter (axis 2, applied)

- **Where:** `tracker.py:215-224` (`last_price=last_seen_trade.price`).
- **Mutant T4 (applied, survived):** last price taken from the last trade of any contract.
- **Scenario:** across a roll, the last trade seen is the old contract's; prints are filtered to the new contract. The profit gate then compares a new-contract average with an old-contract price, a GC calendar spread apart, and votes on the spread.
- **Fix:** a roll test with two contracts at prices far apart; assert the vote.

### F7. `seed_prints` order is unpinned (axis 2, applied)

- **Where:** `tracker.py:108-112`.
- **Mutant T2 (applied, survived):** seed inserted newest-first.
- **Why it survives:** `build_study` sorts (`study.py:152`), so the study is right either way. The break is in `on_trade`'s prune and in the "strictly older than the first held" test of the next seed, which assume oldest-first. Low cost; pin it with F4's test or leave it.

### F8. The reported holdout is not the shipped pair (axis 5)

- **Where:** plan result tables; `large_trade_study_measure.py:408-549` (`subject = selected or FALLBACK`).
- **What:** timing, profit gate, horizons and holdout are reported for the selected cell (5, 0.33); the shipped defaults are (3, 0.33). This is by rule (M6, M8, M9), and all nine discovery cells are negative, so the conclusion doesn't change. Premise 18's sentence reads as though it describes the shipped pair.
- **Fix:** one clause in the result: "holdout figures are for (5, 0.33), the discovery-selected cell; (3, 0.33) ships as the fallback and has no holdout row".

### F9. A session-window vote can rest on prints up to about 23 hours old (axis 1: follows the plan)

- **Where:** `study.py:205-208`, `:85-87`.
- **Scenario:** three buy prints at 18:05 New York, none since; at 16:30 the next afternoon the session window still decides and votes LONG if price is above their average. "In profit" then says only that price rose since. No recency bound exists.
- **Status:** this is DECIDED 2 as written and it is what the measurement scored, so the code is not the defect. Stated so the operator sees it; `seconds_since_buy` is already in the study if a bound is ever wanted.

### F10. Two files outside `src/` still name the old states (axis 6)

- `scripts/specialist_scenarios.py:98` and `:613-621` use ABSORBED, CLIMAX and the rest for `large_trades`. Not in the plan, not recorded. Run it and it either builds findings `validate_finding` rejects or scenarios that no longer mean anything (**analytic**, not run).
- `skills/specialists/large_trades.md:155` names the old states; that one is DECIDED 8 (left as written), so it is recorded.
- **Fix:** update the script's large-trades scenarios or record it in the plan's Open.

### F11. Fidelity mismatches between the script and production (minor)

- The script drops prints whose recorded `threshold_contracts` differs from the floor; production filters by `trade_volume >= current floor` (`tracker.py:186-192`). 112 rows differ per the plan's own count.
- The script's reference price is the close of the bar stamped at the read time, so the profit gate sees up to 60 seconds more price than a live read would. The outcome window starts strictly after, so this is not a leak.
- `get_state` now builds a full study on the 60-second observability call (`main.py:6643`), and replay mode reads wall-clock `now`.
- No fix asked; one line each in the plan is enough.

### F12. `test_a_large_trades_finding_moves_no_directive_rule` is sound

Reported because it looks like a test that cannot fail (it asserts equality of two calls). It has a positive control beside it (`test_the_large_trades_scenes_can_each_move_their_rule`) showing each scene is one finding away from its rule, and it asserts on the decision tuple, not on private state. Restoring the large arm in R7, the reversal counter or `_squeeze_watch` fails it (**analytic**; the plan's V-table claims the applied kill and I did not repeat it).

## Refuted suspicions

| Suspicion | Check | Result |
|---|---|---|
| A reader under `src/` still expects CONTINUATION, ABSORBED, CLIMAX, TWO_SIDED or NEUTRAL from large_trades | `git grep` at `e7561a3d` over `src/` | none; the hits are other dimensions. `fusion._COUNTER_STATES` holds only svi and cumulative_delta |
| Seed and live feed double count a print | `tracker.py:108-112` adds only prints strictly older than the first held; the seed is awaited (`main.py:6555`) before the stream loop (`main.py:6700+`) | fine; the existing test kills `<=` (analytic) |
| `reset_session()` empties the day or leaves a stale price voting | T10 applied, killed; `:71-80` sets `_last_seen_trade = None`, so no vote until the next trade | fine |
| A run-time floor change keeps prints under the new floor | T14 applied, killed | fine |
| A print stamped after `now` is counted | T11 applied, killed | fine |
| The cells pick a different deciding window than the vote | T13 applied, killed; `_large_trade_cells` calls `read_study` | fine |
| A malformed study breaks the cycle | `_run_classifiers` catches a raising classifier and the dimension becomes a typed DEFER; a missing study gives `_defer("large_trades", "study_missing")` | fine. An exception in `build_cells` is caught too, but drops every cell for that cycle, not only this one (minor) |
| A degraded finding renders the QUIET sentence | `mech_directive.py:169-187` | no; the defer sentence is used only for an unmapped state |
| The bulky `study` dict reaches an LLM prompt or the WebSocket | `adapters.py:310-399` reads `recent_alerts` and `recent_followthroughs`; `websocket/server.py:1569` reads the repository; `context_engine.py:151,316,628` read named keys | no leak found |
| Session start mishandles UTC or the weekend | `tracker.py:215-224` uses `day_bounds(trading_day(reference_time))[0]` in exchange time; Friday's prints age out of 24 h before the Sunday open | fine |
| The seeder's instrument form misses the DB column | `seeder.py:832-843` strips `:EXCHANGE`; the test stores the bare contract with a `GCZ6:COMEX` setting | fine |
| The outcome leaks into the vote in the measurement | reference is the close of the bar stamped at the read time, prints `<= at`, window strictly after | no leak; but see F2, nothing pins it |
| The comparison count, the halves or the clustering are wrong | read against M3 to M6: halves alternate by session date, z clustered by session date, 24 comparisons | as written |

## Mutants (scratch copy at `e7561a3d`, baseline 178 passed over six test files)

| Id | Mutation | Result | Finding |
|---|---|---|---|
| T1 | `on_trade` never prunes | survived | F4 |
| T2 | `seed_prints` inserts newest-first | survived | F7 |
| T3 | LEANING judged at the other side's average | survived | F5 |
| T4 | last price ignores the contract filter | survived | F6 |
| T5 | seed query without the 24 h bound | survived | F4 |
| T6 | measurement study holds prints after the read | survived | F2 |
| T7 | measurement study holds prints older than 24 h | survived | F2 |
| T8 | `report()` selects on the holdout half | survived | F3 |
| T9 | a passing cell doesn't set the defaults | survived | F3 |
| T10 | `reset_session` empties the day | killed | |
| T11 | a print after `now` not counted | killed | |
| T13 | cells use a different deciding window | killed | |
| T14 | floor filter reads the recorded floor | killed | |

There is no T12. None of T1 to T9 is in the plan's V1 to V21 table.

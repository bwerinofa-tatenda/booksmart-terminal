# Implementation report: bias backtest (2026-10-19)

**STATUS:** done; red, green and mutation-pin commits in the worktree branch
`worktree-agent-a199c75a1c23d386b`. Live script not run (no `.env.prod` in the worktree).
**LAST UPDATED:** 2026-10-19

**DONE:**
- Shell check: `git rev-parse HEAD` first printed `a9d5b72c...` (the worktree was created 25
  commits behind the brief's base). Fast-forwarded with `git merge --ff-only e6f5100e`; HEAD was then
  `e6f5100ea1ffe162f5e0bcff140bf3b12480b735`, which is the base the brief names.
- `17df6620` `test(bias): pin the 30m bias backtest rules`: tests plus a stub whose functions raise
  `NotImplementedError`, and this report.
- `7f71e711` `feat(bias): backtest the 30m bias and two-close entry`: `scripts/bias_backtest.py`.
- Mutation pinning: 73 mutants, 71 killed, 2 equivalent (below). It added 3 tests and 6 assertions to
  the test file, committed with this report (sha in the hand-back: `git log --oneline -4`).

**NEXT:** the caller runs `python scripts/bias_backtest.py --out <file>` from the repo root (it
needs `.env.prod` and the running stack), then the full suite.

**DECIDED:**
- Re-arm blocks are not counted as skipped signals (the pattern isn't a signal until re-armed).
- The re-arm requirement is tied to the permission episode (a run of constant permission, a new
  episode at every change) in which the exiting trade was filled; a flip exit therefore doesn't
  leave the new side re-arm-blocked.
- Exit-reason counts are per contract (two per trade).
- Profit factor and drawdown are in R everywhere.
- A run that is not `answered` counts as NONE; a bias that expires before the next run counts as
  NONE from its expiry.
- The bars query is limited to `timestamp >= 2026-10-06 22:00:00+00` and to one-contract-per-product
  tickers (`^(GC|ES|NQ)[A-Z][0-9]+$`), per the brief's premise that `minute_bars` holds one contract
  per product from that moment; `load` raises if a product has more than one.

**OPEN:**
1. The worktree was behind the brief's base; fast-forwarded (see DONE). No content conflict.
2. Not run: the live script, the full pytest suite, `npx tsc -b`, a whole vitest. The loader's SQL
   was proved by reading it against the brief (`tasks/bias-backtest-2026-10-19.md:105` for the news
   filter) and `scripts/score_directives.py` for the psql route; `query` and `load` have no test
   because they are the doors to the container.
3. The test file changed after the red commit, in the green stage. Two edits were corrections to my
   own tests (a signal count in the minus-three-R case, and an arithmetic slip in the holdout mean
   of `test_session_13_is_discovery_and_session_14_is_holdout`); the rest are additions from the
   mutation analysis.
4. Two equivalent mutants (M49, M68), derived below. Neither guards behaviour.
5. Part B's holdout trade count will be small (the holdout is sessions after 2026-10-13), so the
   edge bar will rarely pass; that is the brief's bar, unchanged.

## Red run

```
tests/scripts/test_bias_backtest.py ... 40 failed in 0.80s
(every failure is NotImplementedError from the stub)
```

## Green run

```
$env:PYTHONPATH="src"; python -m pytest tests/scripts/test_bias_backtest.py -q -p no:cacheprovider
54 passed in 0.57s
python -m ruff check --no-cache scripts/bias_backtest.py tests/scripts/test_bias_backtest.py
All checks passed!
```

## Mutation table

Each mutant was applied by text replacement to `scripts/bias_backtest.py`, confirmed on disk
(the harness re-reads the file and compares it with the mutant text), run against the whole
test file, and reverted; the file was byte-compared with the committed original at the end of each
pass (`RESTORED`). The whole set was re-run against the final tests, because a new guard can unpin an
old one. The first test named is the first failure; the count is how many tests failed.

| # | Mutant | Result | First failing test | Failed |
|---|---|---|---|---|
| M01 | fill does not wait for generated_at | killed | test_two_greens_before_generated_at_fill_at_the_first_open_after_it_rounded_up | 5 |
| M02 | generated_at rounds down | killed | same | 7 |
| M03 | horizon removed | killed | test_a_green_bucket_that_ends_before_the_horizon_close_does_not_count | 1 |
| M04 | horizon strict | killed | same | 2 |
| M05 | horizon not floored to 5m | killed | test_the_horizon_is_the_5m_boundary_at_or_before_as_of | 1 |
| M06 | expiry removed | killed | test_a_signal_after_the_60_minute_expiry_is_not_counted_at_all | 1 |
| M07 | target beats stop in one bar | killed | test_a_short_needs_two_reds_and_mirrors_the_long | 2 |
| M08 | no break-even move | killed | test_after_tp1_the_second_contract_exits_at_entry_on_a_later_bar | 1 |
| M09 | break-even live in the TP1 bar | killed | same | 1 |
| M10 | flip exit without slippage | killed | test_an_opposite_run_exits_at_the_next_open_with_one_tick_against | 4 |
| M11 | flip exit rounds down | killed | same | 3 |
| M12 | NONE exits in the base case | killed | test_a_none_run_holds_in_the_base_case_and_exits_in_the_variant | 4 |
| M13 | NONE never exits | killed | same | 4 |
| M14 | re-arm never required | killed | test_after_an_exit_two_with_bias_closes_do_not_re_enter_without_a_counter_close[no red] | 3 |
| M15 | permission change leaves re-arm | killed | test_a_permission_change_clears_the_re_arm_but_a_same_side_run_does_not | 1 |
| M16 | counter may precede the exit | killed | test_after_an_exit_two_with_bias_closes_do_not_re_enter_without_a_counter_close[red before the trade] | 1 |
| M17 | counter colour swapped | killed | test_a_counter_close_then_two_with_bias_closes_re_enter | 4 |
| M18 | news fill window removed | killed | test_no_fill_inside_five_minutes_of_an_event | 3 |
| M19 | news window ends exclusive | killed | test_the_five_minute_news_window_includes_both_ends | 2 |
| M20 | news exit removed | killed | test_an_open_position_exits_five_minutes_before_an_event | 2 |
| M21 | loss count off by one | killed | test_after_three_losing_trades_in_a_session_a_fourth_signal_is_skipped | 1 |
| M22 | net R limit removed | killed | test_a_session_net_of_minus_three_r_stops_entries_before_a_third_loss | 1 |
| M23 | limits never reset | killed | test_the_limits_reset_for_the_next_session | 1 |
| M24 | session date without the 6h shift | killed | same | 2 |
| M25 | stop floor removed | killed | test_when_1p5_atr_is_under_8_ticks_the_stop_is_8_ticks_and_targets_stay_on_the_atr | 1 |
| M26 | targets on the stop distance | killed | test_after_tp1_the_second_contract_exits_at_entry_on_a_later_bar | 2 |
| M27 | open beyond stop fills at the stop | killed | test_an_open_beyond_the_stop_fills_at_the_open_not_the_stop | 2 |
| M28 | entry without slippage | killed | test_two_greens_before_generated_at_fill_at_the_first_open_after_it_rounded_up | 6 |
| M29 | commission once per round trip | killed | test_a_short_needs_two_reds_and_mirrors_the_long | 3 |
| M30 | ATR read at the fill | killed | test_the_atr_is_read_as_of_the_signals_close_not_the_fill | 1 |
| M31 | missing ATR not skipped | killed | test_no_signal_is_taken_without_an_atr | 1 |
| M32 | position-open skip removed | killed | test_signals_while_a_position_is_open_are_skipped | 1 |
| M33 | permission-at-fill skip removed | killed | test_a_signal_whose_fill_finds_a_different_permission_is_skipped | 3 |
| M34 | bias life 120 minutes | killed | test_a_signal_after_the_60_minute_expiry_is_not_counted_at_all | 5 |
| M35 | gap between runs is not NONE | killed | test_a_bias_that_expires_after_60_minutes_counts_as_none[gap before next] | 1 |
| M36 | bucket needs 3 minutes | killed | test_a_bucket_with_four_of_five_minutes_exists_and_one_with_three_does_not | 1 |
| M37 | bucket open is the first close | killed | same | 1 |
| M38 | no-bar skip uncounted | killed | test_a_signal_with_no_bar_to_fill_on_is_counted | 1 |
| M39 | Part A SHORT unsigned | killed | test_part_a_signs_the_move_by_the_permission_and_measures_it_over_60_minutes | 1 |
| M40 | Part A NONE signed | killed | same | 1 |
| M41 | Part A reference is the close | killed | same (needed a reference bar with open != close) | 1 |
| M42 | Part A measures 61 minutes | killed | same | 1 |
| M43 | Part A accepts a stale bar | killed | test_part_a_skips_a_run_whose_hour_is_not_on_the_tape | 1 |
| M44 | Part A keeps unanswered runs | killed | test_part_a_signs_the_move_by_the_permission_and_measures_it_over_60_minutes | 1 |
| M45 | clustered t drops G/(G-1) | killed | test_session_clustered_t_uses_the_cluster_sums | 2 |
| M46 | edge t bar lowered to 0.5 | killed | test_edge_needs_t_two_and_a_positive_mean_in_both_halves (needed a t of 1.1 case) | 1 |
| M47 | holdout sign ignored | killed | same | 1 |
| M48 | discovery sign ignored | killed | same | 1 |
| M49 | pooled mean sign ignored | **equivalent** | none | 0 |
| M50 | discovery ends before the 13th | killed | test_session_13_is_discovery_and_session_14_is_holdout | 1 |
| M51 | discovery runs through the 14th | killed | test_edge_needs_t_two_and_a_positive_mean_in_both_halves | 2 |
| M52 | permutation ignores sessions | killed | test_a_slot_effect_that_is_only_a_session_effect_does_not_pass | 1 |
| M53 | slot needs more than 5 rows | killed | test_a_slot_under_five_rows_is_listed_and_not_tested | 1 |
| M54 | cash open starts after 09:30 | killed | test_general_buckets_and_slots_follow_the_new_york_clock[13-30-cash open-09:30] | 1 |
| M55 | slots of 15 minutes | killed | same | 4 |
| M56 | intrabar stop exit time is the bar open | killed | test_after_tp1_the_second_contract_exits_at_entry_on_a_later_bar | 1 |
| M57 | stop fill without slippage | killed | test_a_short_needs_two_reds_and_mirrors_the_long | 3 |
| M58 | P&L ignores the side | killed | same | 1 |
| M59 | R ignores the contract count | killed | test_a_bar_that_reaches_both_the_stop_and_tp1_is_a_stop_for_both_contracts | 5 |
| M60 | data-end exit labelled a stop | killed | test_a_none_run_holds_in_the_base_case_and_exits_in_the_variant | 4 |
| M61 | both-targets exit time is the bar open | killed | test_when_1p5_atr_is_under_8_ticks_the_stop_is_8_ticks_and_targets_stay_on_the_atr (assertion added) | 1 |
| M62 | scheduled exit may fire in the fill bar | killed | test_a_flip_that_lands_before_a_late_fill_bar_exits_on_the_bar_after_it (test added) | 1 |
| M63 | closes need not be adjacent | killed | test_two_greens_with_a_missing_bucket_between_them_are_not_adjacent (test added) | 1 |
| M64 | doji pairs count as a colour | killed | test_an_opposite_run_exits_at_the_next_open_with_one_tick_against | 2 |
| M65 | latest matching run credited | killed | test_a_bias_that_expires_after_60_minutes_counts_as_none[gap before next] | 1 |
| M66 | breakeven win rate inverted | killed | test_trade_stats_count_wins_losses_drawdown_and_the_breakeven_win_rate (test added) | 1 |
| M67 | drawdown measured upward | killed | same | 1 |
| M68 | Part A reference floors the minute | **equivalent** | none | 0 |
| M69 | data-end flag cleared | killed | test_a_none_run_holds_in_the_base_case_and_exits_in_the_variant (assertion added) | 2 |
| M70 | side_at left-continuous | killed | test_a_green_bucket_that_ends_before_the_horizon_close_does_not_count | 22 |
| M71 | episode_at left-continuous | killed | test_after_an_exit_two_with_bias_closes_do_not_re_enter_without_a_counter_close[no red] | 3 |
| M72 | zero-net trade counts as a win | killed | test_trade_stats_count_wins_losses_drawdown_and_the_breakeven_win_rate | 1 |
| M73 | slot statistic unweighted | killed | test_slot_permutation_passes_on_a_consistent_slot_effect (assertion added) | 1 |

Five of the rows (M41, M46, M61, M69, M73) survived the first pass until I added an assertion; five more
(M62, M63, M66, M67, M72) needed a new test. M63 first survived even with the new test, because the
missing bucket also left no ATR and the trade list was empty either way; the test now asserts that no
skip was counted, which separates "no signal" from "signal skipped".

**The two equivalent mutants, re-derived:**
- M49 (`and mean > 0` removed in `edge_verdict`): the pooled mean is a weighted average of the two
  half means, and the bar already requires both halves positive, so it can't be non-positive when the
  halves pass. If a half is empty its mean is None and the edge is already False. The clause stays as
  the brief's wording of the bar.
- M68 (`_ceil_minute` replaced by `int` in the Part A reference lookup): the lookup is
  `bisect_left` over bar epochs that sit on whole minutes, so a fractional time and its ceiling land
  on the same bar. The ceiling stays as the brief's wording.

# BOOK-1 census: implementation report

## STATUS

- **STATUS:** done; the caller runs the census from the main tree after merge. Brief `tasks/book1-census-brief.md`, base `7b1ade8a`, branch
  `book1-census`, worktree `C:\Users\Tatenda Bwerinofa\Projects\bs-book1-census`.
- **LAST UPDATED:** 2026-09-25
- **DONE:**
  - `e4a5cd43` the report file.
  - `1ee2c641` red: the test file and the script with every public function stubbed.
  - `e49df7e3` green: the implementation of `scripts/failed_auction_census.py`.
  - (this commit) the mutation table, and two tests that kill the pass-1 survivors.
- **NEXT:** none on this leg. For the caller: merge `book1-census`, then run
  `python scripts/failed_auction_census.py` from the main tree (it reads `.env.prod` through
  `docker compose exec` and writes `tasks/book1-census-results.md` and
  `tasks/book1-census-events.csv`).
- **DECIDED:**
  - The continuation run checked the red set against brief section 11: all 23 items have at
    least one test, so no test was added.
  - A `main` smoke run on synthetic bars with the loaders faked (scratchpad only, not committed)
    rendered all fourteen sections and the CSV, exit 0, in about 5 s for three products over 14
    days.
- **OPEN:** see "Open items" below.

## Red run

`PYTHONPATH=src python -m pytest tests/scripts/test_failed_auction_census.py -q --tb=line`, the
error lines tallied:

```
     64 NotImplementedError
64 failed in 1.58s
```

`python -m ruff check --no-cache scripts/failed_auction_census.py tests/scripts/test_failed_auction_census.py`:
`All checks passed!`

## Green run

`$env:PYTHONPATH="src"; python -m pytest tests/scripts/test_failed_auction_census.py -q`:

```
................................................................         [100%]
64 passed in 1.18s
```

`python -m ruff check --no-cache scripts/failed_auction_census.py tests/scripts/test_failed_auction_census.py`:
`All checks passed!`

## Open items

Line numbers are against the green commit.

1. **State between probes** (`scripts/failed_auction_census.py:415`). Brief section 5 names two
   transitions (an unreclaimed probe leaves OUTSIDE; a close strictly inside turns INSIDE) and
   defines the start state by the last close. It is silent on a bar that closes at or beyond the
   reference without reaching the penetration. I read the state after every bar as "its close is
   strictly inside", which makes both named transitions consequences and matches the start rule.
   The other reading (only an unreclaimed probe leaves INSIDE) would count a push that starts from
   a close already beyond the level as a probe from inside.
2. **Prior RTH and pit are checked against the calendar's session** (`:291`). The brief says to
   take `prior_cash_session_extremes` and check coverage over "that ET date". When a whole cash
   session is missing, that helper returns an older session with full coverage, so the reference
   would be a stale level passing the gate. The script requires the returned date to equal the
   latest prior ET date with open cash minutes (`_prior_cash_date`), and otherwise gives `None`,
   which lists the day under the references' None days.
3. **"Which references ship" is per reference name** (`:1070`), `prior_rth_high` and
   `prior_rth_low` separately, following the brief's names. The build is per window, so the
   caller may want the pair summed; the per-name counts in the table allow either reading.
4. **Outcome series** (`:853`): the forward window reads the day's contract's own bars, so a
   window never mixes contracts across a roll.
5. **17:00 to 18:00 ET buckets as `after_close`** (`:438`). Brief section 6 ends `after_close` at
   17:00 and starts `overnight` at 18:00; the hour between is the daily break and holds no bar.
6. **`slot_test` statistic with fewer than two tested slots** (`:625`) is `None`, like `p`: the
   variance of one mean carries nothing.

## Mutation table

Harness (scratchpad, not committed): each mutant is a single exact string replacement in
`scripts/failed_auction_census.py`, refused unless the old string occurs exactly once; the
`git diff --numstat` under the mutant read `1 1` on every row, so every mutant ran. After each run
the committed bytes were written back and the file-scoped suite rerun. The first pass (64 tests)
left two survivors, both on rows added beyond the brief's list; each got a killing test (below),
and the WHOLE set was then rerun on 66 tests. This table is that rerun. `git status` after it
showed only the test file modified.

| guard | change made | killing test(s) | mutant run | reverted run |
|---|---|---|---|---|
| trading-day boundary | +6 h to +7 h | `test_a_bar_at_1759_et_is_that_day_and_one_at_1800_is_the_next` | 1 failed | 66 passed |
| contract by volume | pick by bar count | `test_the_higher_summed_volume_picks_the_contract_not_the_bar_count_or_name` | 1 failed | 66 passed |
| contract by volume | pick by name only | `test_the_higher_summed_volume_picks_the_contract_not_the_bar_count_or_name` | 1 failed | 66 passed |
| window bounds | `<=` at the end | `test_a_window_includes_a_bar_at_its_start_and_excludes_one_at_its_end` (+1) | 2 failed | 66 passed |
| window bounds | `>` at the start | `test_a_window_includes_a_bar_at_its_start_and_excludes_one_at_its_end` (+1) | 2 failed | 66 passed |
| overnight not before 09:30 | `live_from` = start of D | `test_the_overnight_high_is_not_live_before_0930_so_a_0929_close_at_it_arms_nothing` | 1 failed | 66 passed |
| prior week only | week runs through the current week | `test_the_prior_week_ignores_a_higher_high_this_week_and_two_weeks_back` | 1 failed | 66 passed |
| prior week only | current week instead of the prior | `test_the_prior_week_ignores_a_higher_high_this_week_and_two_weeks_back` | 1 failed | 66 passed |
| 95% coverage | `>` against `>=` | `test_coverage_of_exactly_95_percent_gives_the_reference` | 1 failed | 66 passed |
| 95% coverage | gate removed (`_covered`) | `test_coverage_just_under_95_percent_gives_none` | 1 failed | 66 passed |
| 95% coverage | prior-week gate removed (its own sum) | `test_a_prior_week_missing_a_whole_session_is_none` (added, survivor in pass 1) | 1 failed | 66 passed |
| same contract | bars of every contract used | `test_another_contracts_higher_high_never_sets_the_reference`, `test_a_window_with_no_bar_of_the_days_contract_is_none` | 2 failed | 66 passed |
| penetration boundary | `>` against `>=`, tolerance dropped | `test_a_bar_exactly_at_the_penetration_starts_a_probe_and_one_tick_short_does_not` (+10) | 11 failed | 66 passed |
| penetration boundary | tolerance dropped, `>=` kept | `test_the_fractional_gate_holds_where_float_subtraction_lands_just_short` (added, survivor in pass 1) | 1 failed | 66 passed |
| strict close back inside | `<=` against `<` | `test_a_close_equal_to_the_reference_is_not_a_reclaim` (+1) | 2 failed | 66 passed |
| N bars, not N + 1 | `<= window_bars + 1` | `test_a_reclaim_on_bar_4_does_not_fail_the_probe` | 1 failed | 66 passed |
| N bars, wall clock | the 600 s clause removed | `test_a_gap_putting_bar_3s_close_past_600_seconds_is_no_event` | 1 failed | 66 passed |
| no event before the reference | the live check removed | `test_no_probe_starts_before_the_reference_is_live` | 1 failed | 66 passed |
| fade side | sides swapped | `test_a_high_reference_fades_short_and_a_low_one_long` | 1 failed | 66 passed |
| 60-minute joins | signal `<` at the far edge | `test_a_signal_at_exactly_60_minutes_joins_and_one_a_second_later_does_not` | 1 failed | 66 passed |
| 60-minute joins | liquidity `<` at the far edge | `test_a_liquidity_finding_joins_up_to_60_minutes_and_not_a_second_later` | 1 failed | 66 passed |
| 60-minute joins | 61 minutes | both join tests above | 2 failed | 66 passed |
| 60-minute joins | liquidity `<=` at the near edge | `test_a_liquidity_finding_at_exactly_the_event_does_not_join` | 1 failed | 66 passed |
| cash-session check | the check removed | `test_main_exits_2_naming_the_product_when_its_cash_session_differs` | 1 failed | 66 passed |
| bucket bounds | overnight edge typed as 09:30 | `test_bucket_edges_move_with_a_made_up_cash_session[9-59-overnight]` | 1 failed | 66 passed |
| firing-hours rule | the `n >= 10` clause removed | `test_a_bucket_of_nine_strongly_negative_events_stays_in` (+1) | 2 failed | 66 passed |
| firing-hours rule | an unclustered SE | `test_ten_negative_events_on_two_days_stay_in_because_clustering_widens_the_interval` | 1 failed | 66 passed |
| slot on the exchange clock | slot computed from UTC | `test_0930_et_is_slot_31_either_side_of_the_daylight_change` (+1) | 2 failed | 66 passed |
| permutation within a date | shuffle across all events | `test_the_permutation_keeps_each_trading_days_outcomes_on_that_day` | 1 failed | 66 passed |
| permutation within a date | slots under 10 kept | `test_a_slot_under_ten_events_is_outside_the_tested_set_and_one_tested_slot_has_no_p` | 1 failed | 66 passed |
| defending absorption (extra) | reach ends at the reclaim close, no deadline | `test_an_absorption_counts_until_the_confirmation_deadline_after_the_reclaim_close` | 1 failed | 66 passed |
| episode match (extra) | 5 ticks allowed | `test_an_episode_at_5_ticks_or_15_minutes_and_a_second_does_not_match` | 1 failed | 66 passed |

33 mutants: every guard in brief section 12 at least once, plus five extra rows. No survivor in
the final pass.

**The two tests added after green.** They pin guards the implementation already met, so they
passed on arrival; the evidence they bite is the mutant each one kills above.
`test_the_fractional_gate_holds_where_float_subtraction_lands_just_short` uses 5000.4 - 5000.0,
which is 0.39999999999964 in binary, so the 1e-9 tolerance is what admits the 1.6-tick ES gate.
`test_a_prior_week_missing_a_whole_session_is_none` gives four of five sessions (80%).

Final gates: `66 passed in 0.94s`; ruff `All checks passed!`.

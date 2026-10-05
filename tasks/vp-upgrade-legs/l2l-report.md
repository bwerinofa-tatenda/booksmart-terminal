# Leg L2l report

STATUS: done, report commit is the last commit of the leg
LAST UPDATED: 2026-10-05T07:43:00Z
DONE:
- f86f33c1 test(vp): pin the tracker's default count rule
- 671708fd test(vp): pin the fit and holdout refusals
- f1f821d1 refactor(vp): name the holdout's held-out filter
- ed63d873 test(vp): pin the holdout wiring and contract filter
NEXT: nothing; the dispatching session reviews
OPEN: none

Base `2facc1f0ee1e86c8f1474265e52a272f3f12c219` (HEAD matched at start). The brief's line numbers
were hints; every site was found by its text. The script has CRLF line endings, and the mutants
were applied and reverted through byte-preserving string replacement, so each diff was one line.

## Counts

| Point | Script test file | `tests/test_value_area_acceptance.py` |
| --- | --- | --- |
| Base | 51 passed | 30 passed |
| After C1 | 51 | 32 |
| After C2 | 57 | 32 |
| After C3 (prefactor, no test file touched) | 57 | 32 |
| After C4 | 62 | 32 |

Both test files together at C1: 83 passed. Ruff, `--no-cache`, on the script and both test files:
`All checks passed!` at C1, C2, C3 and C4. `--help` prints the usage with the five phases and the
script was not run in any phase.

C3 was behaviour-preserving: 57 passed before and after, no test file edited.

No red state exists, as the brief says: the code was right and each test's proof is the mutant it
kills. Each mutant was applied alone, the diff was confirmed (one line), the file-scoped tests ran,
the file was reverted with `git checkout --`, and `git status --short --untracked-files=no` showed
only the test file still uncommitted at the time (clean after each commit).

## Mutant table

| Mutant | Change | Test that failed | Result | Pass count after revert |
| --- | --- | --- | --- | --- |
| A1 | `count_rule` default `"minute"` to `"beyond"` | `test_the_default_count_rule_counts_the_whole_minute` | 1 failed, 31 passed | 32 passed |
| A3 | `_counted_volume` `p < edge` to `p <= edge` | `test_beyond_excludes_a_print_at_the_low_edge` | 1 failed, 31 passed | 32 passed |
| S1 | `_fit_commit` returns `logged` without the diff check | `test_the_fit_is_settled_only_when_committed_and_unchanged[abc123\n-1-None]` | 1 failed, 56 passed | 57 passed |
| S19 | `_phase_holdout` `if commit is None:` to `if False:` | `test_the_holdout_refuses_and_replays_nothing_without_a_settled_fit` | 1 failed, 56 passed | 57 passed |
| S2 | `_phase_fit` parity check to `if False:` | `test_the_fit_refuses_and_replays_nothing_unless_parity_passed[None]` and `[# Parity\n\nPARITY: FAIL\n]` | 2 failed, 55 passed | 57 passed |
| S9 | `_held_out` day filter removed | `test_the_holdout_scores_only_minutes_from_the_first_held_out_day` | 1 failed, 61 passed | 62 passed |
| S10 | `_holdout_kind` loop `"absolute"` to `"share"` | `test_the_holdout_verdict_is_read_at_the_absolute_cell` | 1 failed, 61 passed | 62 passed |
| S8 | `_on_contract` returns `True` | `test_the_race_series_holds_only_the_named_contract` and `test_replay_on_a_named_contract_drops_the_other_contract_tape` | 2 failed, 60 passed | 62 passed |
| S11 | `_target_one` `<` to `<=` | `test_a_target_stamped_with_the_stop_is_not_a_first_target` | 1 failed, 61 passed | 62 passed |

Nine mutants, nine killed, no survivor. The two files under `src/` and the script are clean after
every mutant.

## Decided without the brief

- The first S19 attempt did not match because the script uses CRLF; the anchor was redone with
  CRLF. No other effect.
- Commit messages carry no attribution line, per the brief's rule.

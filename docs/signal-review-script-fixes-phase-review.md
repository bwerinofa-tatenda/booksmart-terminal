# Phase review: signal-review script fixes (b06c1204..9b6c590a)

```
STATUS: in progress
LAST UPDATED: areas 2, 3, 5 analysed and written as clean; area 1 interval and holiday analysis written; area 6 and 7 candidate findings written as UNVERIFIED candidates (not yet executed)
TOOLS: Bash DEAD (echo token, git rev-parse and a unique side-effect file all returned nothing; file ABSENT via PowerShell Test-Path). PowerShell WORKS (token echoed, git log returned 4 commits). All commands run through PowerShell.
CHECKED: area 2 call-site census (clean); area 3 anti-goals (clean on the diff stat); area 5 M13 re-derivation (equivalent, mechanism); area 1 interval convention (mechanism, clean); area 1 holiday acceptance (mechanism, sound for this run); area 6 tape_coverage count-vs-containment (mechanism); area 7 old-rule prose sweep (grep, clean)
CONFIRMED: none yet executed; candidates C1 (copy overbreadth), C2 (5.4 labelling) pending a probe
OUTSTANDING: file-scoped pytest on the four test files; scratch no-open-minute probe for C1; scratch mutants (M7 variants, dropped hours at each call site, reversal original-window hours); red-at-9ee45f6b check; pin-the-defect and diagnose skills; verdict
```

Subject: branch `script-fixes-2026-09-14` in worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-script-fixes`, commits `9ee45f6b` (red), `c7ad4ae6` (green), `9b6c590a` (copy). Plan: `tasks/signal-review-script-fixes-2026-09-14.md` at `cb0d3d0b` in the main tree. All `file:line` citations resolve with `git show 9b6c590a:<path>`.

## Areas analysed so far

### Area 1: `_open_minutes_covered` and the hours branch

- **Interval convention (mechanism, traced against `episode_outcomes.py:188-238` at 9b6c590a).** `forward_window` selects bars with `at < bar.at <= at + horizon` via bisect. `_open_minutes_covered` walks from `floor(at) + 1 min` to `at + horizon` inclusive. On a boundary (`at = T:00`) that is `T+1 .. T+h`, exactly the selectable minute stamps. Off a boundary (`at = T:00:30`) it is `T+1 .. floor(T:00:30 + h)`, and the last selectable minute stamp is `T+h` (since `T+h+0:30` is not a minute), so both ends agree. A closed-minute bar in `held` is ignored (only open minutes are checked). No open minute returns False (DECIDED 2).
- **TZ/DST (mechanism, `products/base.py` `MarketHoursSpec.is_open`).** Converts UTC to `America/New_York` through zoneinfo, so DST transitions are handled by the tz database, not by a fixed offset.
- **Holiday acceptance, Premises 22-24 and DECIDED 9 (mechanism, sound for this run).** `CME_HOLIDAYS_2026` marks the whole ET date closed. On a real CME holiday Globex trades to an early halt and reopens 18:00 ET, so traded minutes on that date are not checked. The direction is false-COMPLETE (a missing bar in those minutes would not mark the window incomplete). Early-close days (11-27, 12-24) and 2027 dates are absent, so they read open, which is false-INCOMPLETE, the safe direction. Premise 24 re-checked (observed, `scores-fixed.json` in the implementer scratchpad): the first constructed signal is `2026-09-08T05:10Z`, after ET 09-07 ends at `09-08T04:00Z`, so no scored window reaches Labor Day. D567 carries the Thanksgiving trigger. Judged sound as a recorded, triggered acceptance.

### Area 2: hours on every call site (measured, `git grep` at 9b6c590a) - CLEAN

- Six `forward_window` calls in the three weekly scripts, all pass `hours=`: `score_week_signals.py:286` and `:334`; `score_week_capture.py:270`; `score_week_reversal.py:219`, `:237`, `:246` (the last via `_re_entry`).
- The five other `forward_window` consumers under `scripts/` pass none (anti-goal: other scripts unchanged).
- `run_date` is plumbed from `main` (`score_week_signals.py:1054`, `score_week_capture.py:871`, `score_week_reversal.py:557`) into `render(..., run_date=...)`; no other importer calls these `render` functions.
- DECIDED 5 lookup placement: `score_week_signals.py:301` sits after the three existing guards; `:331` sits after the `t3_distance` KeyError guard at `:326-329`.

### Area 3: anti-goals - CLEAN (diff stat)

`_window_complete` and `control_window` unchanged; test-file edits limited to the deliverable-4 arms plus one `render(..., run_date=...)` call at `tests/scripts/test_score_week_reversal.py:325`.

### Area 5: M13 equivalence (mechanism, re-derived) - CLEAN

`score_week_reversal.measure` reads only `original.stop_hit_at` (`:243`) and, when that is not None, `original.targets[0]` (`:260`). `stop_hit_at` comes from `_first_touch` (`signal_outcomes.py:98-110`), which takes no completeness flag. When `stop_hit_at` is not None, some bar in the ordered window touches the stop, so `_race_target` (`signal_outcomes.py:113-133`) returns at or before that bar and never reaches the `window_complete` read at `:131`. `load_rows` filters rows with no targets, so `targets[0]` exists. Therefore the `hours` passed to the original window at `score_week_reversal.py:237-239` cannot change any value `measure` reads: M13 (dropping it) is an equivalent mutant, not a gap.

### Area 6: the 5.4 finding (mechanism)

`scripts/tape_coverage.py:32-41` counts `count(*)` per UTC day and instrument, and `expected_open_minutes` (`:44-60`) counts `is_open` minutes in `[day, day+1)`. Cover is a ratio of counts, not containment. If count equals expected while an open minute is missing, some row that is not an open minute of that day must exist (a closed-minute bar, an off-minute stamp, or a duplicate). So "100% cover yet a false-incomplete window" is logically consistent. Candidate C2 below concerns only how the specific cause was labelled.

### Area 7: old-rule prose sweep (measured, `git grep` for `61`, `contiguous`, `CME break`, `daily break` in `scripts/score_week_*`) - no surviving wall-clock sentence

## Candidate findings (not yet verified; will move to Findings or Refuted)

- C1 [minor] copy overbreadth: "a scheduled closure never counts against it" at `score_week_signals.py:896`, `score_week_capture.py:757`, `score_week_reversal.py:390-391`; a window whose minutes are ALL scheduled-closed is incomplete by DECIDED 2. Probe pending.
- C2 [minor] 5.4 cause labelling: the specific "one bar stamped in a closed minute" is not named by any saved artifact; `probe_false_windows.py` prints `closed_held` only inside false windows. Pending re-read of the plan's 5.4 wording.
- C3 [minor, likely refute] lowercase instrument passes `t3_distance` (upper-cases) then raises in `get_product_for_symbol` (case-sensitive).

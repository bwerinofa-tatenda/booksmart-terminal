# Phase review: signal-review script fixes (b06c1204..9b6c590a)

```
STATUS: complete
LAST UPDATED: leg 2, 2026-09-14: verdict SHIP written with F1-F4 (minor), C3 refuted, tests and mutant results recorded
TOOLS: leg 2, 2026-09-14T10:07Z: Bash DEAD again (unique side-effect file bashprobe-q7z4k91m.txt ABSENT via PowerShell Test-Path, git rev-parse returned empty). PowerShell WORKS (git rev-parse returned 9b6c590af7d0f4872b6cbb4190b17f3a6ee5cd8c, token echoed). All leg-2 commands run through PowerShell. Leg 1 also had Bash dead. No docker and no DB by brief, so nothing here re-reads the tape.
CHECKED: (leg 1) area 2 call-site census (clean); area 3 anti-goals (clean on the diff stat); area 5 M13 re-derivation (equivalent, mechanism); area 1 interval convention (mechanism, clean); area 1 holiday acceptance (mechanism, sound for this run); area 6 tape_coverage count-vs-containment (mechanism); area 7 old-rule prose sweep (grep, clean). (leg 2) C1 probe; C2 against plan 5.4 at 63084198, tape_coverage.py and minute_bars PK; C3 loaders and guards in all three scripts; pytest on the four deliverable-4 files (9, 2, 25, 7 passed); mutants MA survived, MB survived, MC killed, worktree porcelain empty and HEAD 9b6c590a afterwards
CONFIRMED: F1 [minor] caveat copy overbreadth; F2 [minor] plan 5.4 inference stated as result; F3 [minor] reversal main run_date unpinned although main is already test-driven; F4 [minor] DECIDED 5 emission lookup placement unpinned
OUTSTANDING: none
```

Subject: branch `script-fixes-2026-09-14` in worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-script-fixes`, commits `9ee45f6b` (red), `c7ad4ae6` (green), `9b6c590a` (copy). Plan: `tasks/signal-review-script-fixes-2026-09-14.md` at `cb0d3d0b` in the main tree (leg 2 reads it at `63084198`). All `file:line` citations resolve with `git show 9b6c590a:<path>`. The worktree HEAD was `9b6c590a` with a clean `git status --porcelain` when leg 2 started, so worktree reads carry the same line numbers.

## Verdict

**Verdict: SHIP.** No blocker and no major. Four minor findings, all verified; none changes a number the three pages print for the 09-07 to 09-12 week. F3 and F4 are test arms inside deliverable 4's scope and cheap; F1 is copy (operator's wording call); F2 is plan text. No escalation: research scripts only, nothing reaches a running container (Premises 13-14).

**Cull:** 5 raw findings (C1, C2, C3 from leg 1; the MA and MB survivors from leg 2) -> 4 verified (F1-F4) -> 1 refuted (C3). MC was a check, not a candidate, and came back clean (killed).

## Findings (verified), most severe first

All four are minor. Ordered by what a reader of the pages could be misled by.

### F1 [minor] The new caveat says a scheduled closure "never counts against" a window, and a window lying wholly inside a closure is incomplete because of it

- **Where:** `scripts/score_week_signals.py:895-896`, `scripts/score_week_capture.py:756-757`, `scripts/score_week_reversal.py:389-391`.
- **Rule it contradicts:** DECIDED 2 and `src/booksmart/research/episode_outcomes.py:200-207`: `_open_minutes_covered` returns `any_open`, so an interval with no open minute is incomplete.
- **Measured** (scratch probe `<leg-2 scratchpad>/leg2/probe_c1.py`, run against the worktree's `src`, 2026-09-14): ES, with a synthetic bar on EVERY minute so only the schedule can decide:
  - `at = 2026-09-09T20:59:30Z`, 60 min: `open_minutes=0 bars=60 hours_complete=False legacy_complete=True`
  - `at = 20:59:00Z`, 60 min: same, `hours_complete=False`
  - `at = 20:58:30Z`, 60 min: `open_minutes=1 bars=60 hours_complete=True`
  - Friday `2026-09-11T20:59:30Z`, 240 and 1440 min: `open_minutes=0`, `hours_complete=False` (legacy True)
- **Reachability (mechanism):** a row emitted in the last open minute before the daily halt (20:59Z for ES in EDT) has a 60-minute window with no open minute; a row emitted in the last open minute on Friday has 240- and 1440-minute windows with none. 20:59Z is an open minute, so live tape does not prevent it. On real tape (no bars in the halt) the wall-clock rule also returns incomplete there, so this is not a regression in the flag, only in the sentence.
- **Did it occur in this run (measured):** no. Over the 50 rows in `scores-fixed.json` (35 constructed, 15 emissions), 0 were emitted in a closed minute and 0 windows have no open minute. The fewest open minutes in any window: constructed 60 min 60, 240 min 165, 1440 min 874; emissions 60 min 43 (EP 512), 240 min 165.
- **Why minor:** copy, true of every row this run printed, and the edge needs a row inside one specific minute. It is still a false general statement printed on three pages as the rule.
- **Proposed copy (text a human reads, so a proposal, not a ruling).** Replace ", so a scheduled closure never counts against it." in each script with:
  - signals `:895-896`: `"  complete when every minute its product's schedule calls open holds a",` / `"  bar, so a scheduled closure inside it does not count against it; a window"` / `"  with no open minute at all measured nothing and is incomplete. Completeness"`
  - capture `:756-757`: `"when every minute its product's schedule calls open holds a bar, so "` / `"a scheduled closure inside it does not count against it; a window with "` / `"no open minute at all measured nothing and is incomplete. Completeness changes no "`
  - reversal `:390-391`: `"its product's schedule calls open holds a bar, so a scheduled "` / `"closure inside it does not count against it; a window with no open "` / `"minute at all measured nothing and is incomplete. The flag moves no "`
  - Shorter alternative if the extra clause reads as noise on a weekly page: drop "so a scheduled closure never counts against it" and keep only the rule sentence, which is already exact.

### F3 [minor] Reversal's `main` passes `run_date` with no arm pinning it, and the plan's reason for leaving it unpinned is false for that script

- **Where:** `scripts/score_week_reversal.py:557-558`; plan §5.1 at `63084198`: "`main`'s `run_date` line is pinned by no arm, because `main` is the database door. Check 5's live run reads it."
- **Measured (mutant MA, applied in the worktree, restored byte-exact):** `run_date = datetime.now(timezone.utc).date().isoformat()` -> `run_date = "2026-09-05"`, which is the D568 defect moved from `render` into `main`. The page seam moved: driving `main` with the loaders monkeypatched printed `# What the opposite trade and the re-entry would have done, 2026-09-14` on the original and `..., 2026-09-05` on the mutant. `tests/scripts/test_score_week_reversal.py`: **25 passed, SURVIVED.**
- **Why the plan's reason fails (observed):** `tests/scripts/test_score_week_reversal.py:371-384` (`test_the_page_is_written_without_a_byte_order_mark`) already drives `S.main()` end to end by monkeypatching `load_rows` and `load_bars`, so reversal's `main` is not a database door in tests. Check 5's live run read the signals page title only (§5.4 item 1), so for reversal (and capture, whose `main` at `score_week_capture.py:871` no test drives) the `main` half of deliverable 3 is verified by nothing executed; leg 1 confirmed it by reading (area 2).
- **Fix (coding, in deliverable 4's scope: "new arms in `tests/scripts/test_score_week_reversal.py`"):** one arm beside the BOM test, same monkeypatches, plus a frozen clock so the test stays small (no wall clock):
  ```python
  def test_main_titles_the_page_with_the_utc_run_date(tmp_path, monkeypatch):
      class _Frozen(datetime):
          @classmethod
          def now(cls, tz=None):
              return datetime(2026, 9, 19, 23, 30, tzinfo=timezone.utc)
      out = tmp_path / "reversal.md"
      monkeypatch.setattr(S, "datetime", _Frozen)
      monkeypatch.setattr(S, "load_rows", lambda since: [_row()])
      monkeypatch.setattr(S, "load_bars", lambda rows, horizon: {"GCZ6": LOST_AT_ONCE})
      monkeypatch.setattr(sys, "argv", ["score_week_reversal.py", "--out", str(out), "--horizon-minutes", "5"])
      S.main()
      first = out.read_text(encoding="utf-8").splitlines()[0]
      assert first.endswith(", 2026-09-19"), first
  ```
  Kill check: MA must fail it. The same pattern should work for capture and signals `main` (mechanism, not run: both take their data through module-level loaders), which would also let §5.1's sentence be struck rather than corrected. If the arms are not added, correct §5.1 to: "`main`'s `run_date` line is pinned by no arm. Reversal's `main` is testable, as the BOM test shows, and is left unpinned by choice; check 5's live run reads the signals title only."

### F4 [minor] DECIDED 5's placement of the emission lookup after the `t3_distance` guard is unpinned

- **Where:** `scripts/score_week_signals.py:326-331`; DECIDED 5: "In `_score_emission_row` the lookup goes after the existing `t3_distance` guard, so an unrecognised product still reads as one."
- **Measured (mutant MB, applied in the worktree, restored byte-exact):** moved `hours = get_product_for_symbol(row.instrument).market_hours` from `:331` to above `try:` at `:326`. The page seam moved: an emission row for `CLZ6:NYMEX` with CLZ6 tape returned `reason = unrecognised product` on the original and raised `KeyError: No registered product root prefixes symbol 'CLZ6:NYMEX'` out of `score_all` on the mutant, which aborts the whole weekly run. `tests/test_score_week_signals.py`: **7 passed, SURVIVED.** (`Grep "unrecognised|KeyError" tests --glob *score_week*`: no match, so the guard's reason was already unpinned before this change; what this change adds is a crash path that depends on the ordering.)
- **Why minor (mechanism):** it needs an emission row whose root is outside GC, ES and NQ and which has tape; only those three products emit today. Leg 1's area 2 confirmed the placement by reading, so the shipped code is right; only its guard is missing.
- **Fix (coding, in deliverable 4's scope):** an arm in `tests/test_score_week_signals.py` next to the emission halt arm: an `EP` row with `instrument="CLZ6:NYMEX"` and a `{"CLZ6": [...]}` tape; assert `score_all` returns without raising, `emissions[0].races == {}` and `emissions[0].distance is None`. Kill check: MB must fail it.

### F2 [minor, plan text] §5.4 states the netting cause as a result, and nothing it cites measured it

- **Where:** plan at `63084198`, §5.4 prediction 3, the paragraph under the table: "On each of those days one open minute has no bar and one bar is stamped in a closed minute, so the count nets to 100.0%."
- **What the cited instruments show (mechanism, traced):** `scripts/tape_coverage.py:32-41` is `count(*)` per `(date_trunc('day', timestamp), instrument)`, and `:44-60` counts `is_open` minutes in `[day, day+1)`. `public.minute_bars` has primary key `(timestamp, instrument)` (`alembic/versions/0010_add_minute_bars.py:40`, re-added by `0037_minute_bars_opening_edge.py:159`), so a duplicate row is ruled out. `probe_false_windows.py` (the implementer's scratchpad, `:28-43`) reports `missing` open minutes and a `closed_held` count only inside the span of a FALSE window, and its whole-tape pass (`:65-91`) reports missing open minutes only, from the loaded tape's first bar (`lo = first signal - 1 h`, `score_week_signals.py:248`, so 09-08 04:10Z onward), and never counts closed-minute bars. Its stdout was not saved to disk (no output file in the scratchpad listing).
- **So:** count equal to expected with one open minute missing proves only that the day holds at least one row that is not one of that day's open minutes. The two candidates the key allows are a bar stamped in a closed minute and a bar stamped off the minute; nothing on disk separates them. The conclusion the paragraph draws (the prediction named a count instrument where containment was needed) holds either way, so nothing downstream moves. Under the Premises rule an inference drawn from a measurement is a separate claim and cannot inherit its label.
- **Exact corrected sentence (proposal):** "On each of those days one open minute has no bar while the day's row count still equals the schedule's open-minute count, so that day also holds a row that is not one of its open minutes: a bar stamped in a closed minute, or one stamped off the minute. Which of the two is not measured, and nothing here turns on it."

## Refuted

- **C3 [was minor, likely refute] lowercase instrument raises in `get_product_for_symbol`. REFUTED on reachability (mechanism, plus observed).** Each script builds `row.instrument` straight from the query's `instrument` column (`score_week_signals.py:221`, `score_week_capture.py:158`, `score_week_reversal.py:150`). Every new lookup sits behind a non-empty-tape guard keyed by the case-sensitive `bar_key(row.instrument)`: signals `:269` then `:294-295` (constructed) and `:324-325` (emission); capture `:864-869`; reversal `:550-555`. `minute_bars` keys the tape in upper case (`scores-fixed.json` `tape_end`: `ESU6`, `GCZ6`, `NQU6`), so a lowercase signal instrument finds no tape and exits as "no tape for this instrument" or is filtered out before the lookup is reached. It could reach the lookup only if `minute_bars` also stored the same lowercase root, and then a loud `KeyError` is the behaviour DECIDED 5 chose. Observed: all 50 rows of the live run carry an upper-case instrument (Grep count 50 for `"instrument": "[A-Z]`, 0 for `"instrument": "[^A-Z]`).

## Execution checks (leg 2)

- **Tests, file-scoped, worktree at `9b6c590a`, `$env:PYTHONPATH='src'`, `python -m pytest -p no:cacheprovider -q <file>` (measured):**
  - `tests/research/test_forward_window_schedule.py`: 9 passed in 0.16s, exit 0
  - `tests/scripts/test_score_week_capture.py`: 2 passed in 0.15s, exit 0
  - `tests/scripts/test_score_week_reversal.py`: 25 passed in 0.23s, exit 0
  - `tests/test_score_week_signals.py`: 7 passed in 0.17s, exit 0
- Full suite not re-run by brief (caller reports `8142 passed, 1 skipped, 26 deselected` on `9b6c590a`).
- **Mutants beyond plan §5.3 (measured; harness `<leg-2 scratchpad>/leg2/mutants_leg2.py`, applied in the worktree from bytes held in memory, `PYTHONDONTWRITEBYTECODE=1`, each confirmed `applied=True` then `restored=True`; afterwards `git -C <worktree> status --porcelain` printed nothing and `rev-parse HEAD` returned `9b6c590a...`):**

  | id | mutant | seam observed | result |
  | --- | --- | --- | --- |
  | MA | reversal `main` passes `run_date="2026-09-05"` | page title: `2026-09-14` -> `2026-09-05` | SURVIVED, reversal file 25 passed (F3) |
  | MB | emission `hours` lookup moved above the `t3_distance` guard | `reason` for a CLZ6 emission: `unrecognised product` -> uncaught `KeyError` | SURVIVED, signals file 7 passed (F4) |
  | MC | capture `measure` takes `GCZ6:COMEX` hours whatever the row | capture `complete` for the ES halt window | KILLED by `test_a_window_across_the_halt_is_complete` (`assert False is True`), 1 failed 1 passed |

  MC shows the arms pin the row's own product in the direction they can see (GC is open 20:15-20:29Z, so it demands minutes the ES halt tape lacks). No registered product closes more minutes than ES, so the false-COMPLETE direction of a wrong-product lookup has no plausible mutant to apply.
- **Not checked:** red at `9ee45f6b` (the plan's check 1 red half) was not re-run; `pin-the-defect` and `diagnose` not loaded (brief: not needed; the mutant seams were chosen at emitted title, reason and completeness flag).

## Areas analysed by leg 1

### Area 1: `_open_minutes_covered` and the hours branch

- **Interval convention (mechanism, traced against `episode_outcomes.py:188-238` at 9b6c590a).** `forward_window` selects bars with `at < bar.at <= at + horizon` via bisect. `_open_minutes_covered` walks from `floor(at) + 1 min` to `at + horizon` inclusive. On a boundary (`at = T:00`) that is `T+1 .. T+h`, exactly the selectable minute stamps. Off a boundary (`at = T:00:30`) it is `T+1 .. floor(T:00:30 + h)`, and the last selectable minute stamp is `T+h` (since `T+h+0:30` is not a minute), so both ends agree. A closed-minute bar in `held` is ignored (only open minutes are checked). No open minute returns False (DECIDED 2).
- **TZ/DST (mechanism, `products/base.py` `MarketHoursSpec.is_open`).** Converts UTC to `America/New_York` through zoneinfo, so DST transitions are handled by the tz database, not by a fixed offset.
- **Holiday acceptance, Premises 22-24 and DECIDED 9 (mechanism, sound for this run).** `CME_HOLIDAYS_2026` marks the whole ET date closed. On a real CME holiday Globex trades to an early halt and reopens 18:00 ET, so traded minutes on that date are not checked. The direction is false-COMPLETE (a missing bar in those minutes would not mark the window incomplete). Early-close days (11-27, 12-24) and 2027 dates are absent, so they read open, which is false-INCOMPLETE, the safe direction. Premise 24 re-checked (observed, `scores-fixed.json` in the implementer scratchpad): the first constructed signal is `2026-09-08T05:10Z`, after ET 09-07 ends at `09-08T04:00Z`, so no scored window reaches Labor Day. D567 carries the Thanksgiving trigger. Judged sound as a recorded, triggered acceptance.
- Leg 2 spot-check: `episode_outcomes.py:188-238` read directly; the loop and `any_open` return match the description, and the C1 probe exercised the no-open-minute branch. Stands.

### Area 2: hours on every call site (measured, `git grep` at 9b6c590a) - CLEAN

- Six `forward_window` calls in the three weekly scripts, all pass `hours=`: `score_week_signals.py:286` and `:334`; `score_week_capture.py:270`; `score_week_reversal.py:219`, `:237`, `:246` (the last via `_re_entry`).
- The five other `forward_window` consumers under `scripts/` pass none (anti-goal: other scripts unchanged).
- `run_date` is plumbed from `main` (`score_week_signals.py:1054`, `score_week_capture.py:871`, `score_week_reversal.py:557`) into `render(..., run_date=...)`; no other importer calls these `render` functions.
- DECIDED 5 lookup placement: `score_week_signals.py:301` sits after the three existing guards; `:331` sits after the `t3_distance` KeyError guard at `:326-329`.
- Leg 2 spot-check: `score_week_reversal.py:219`, `:237-239`, `:246` and `:557` read directly, all as described. Stands.

### Area 3: anti-goals - CLEAN (diff stat)

`_window_complete` and `control_window` unchanged; test-file edits limited to the deliverable-4 arms plus one `render(..., run_date=...)` call at `tests/scripts/test_score_week_reversal.py:325`.

### Area 5: M13 equivalence (mechanism, re-derived) - CLEAN

`score_week_reversal.measure` reads only `original.stop_hit_at` (`:243`) and, when that is not None, `original.targets[0]` (`:260`). `stop_hit_at` comes from `_first_touch` (`signal_outcomes.py:98-110`), which takes no completeness flag. When `stop_hit_at` is not None, some bar in the ordered window touches the stop, so `_race_target` (`signal_outcomes.py:113-133`) returns at or before that bar and never reaches the `window_complete` read at `:131`. `load_rows` filters rows with no targets, so `targets[0]` exists. Therefore the `hours` passed to the original window at `score_week_reversal.py:237-239` cannot change any value `measure` reads: M13 (dropping it) is an equivalent mutant, not a gap. Leg 2 spot-check: `:243-260` read directly. Stands.

### Area 6: the 5.4 finding (mechanism)

`scripts/tape_coverage.py:32-41` counts `count(*)` per UTC day and instrument, and `expected_open_minutes` (`:44-60`) counts `is_open` minutes in `[day, day+1)`. Cover is a ratio of counts, not containment. If count equals expected while an open minute is missing, some row that is not an open minute of that day must exist (a closed-minute bar, an off-minute stamp, or a duplicate). So "100% cover yet a false-incomplete window" is logically consistent. Leg 2: the duplicate is ruled out by the `(timestamp, instrument)` primary key; see F2.

### Area 7: old-rule prose sweep (measured, `git grep` for `61`, `contiguous`, `CME break`, `daily break` in `scripts/score_week_*`) - no surviving wall-clock sentence

## Candidate ledger

- C1 -> F1 (confirmed).
- C2 -> F2 (confirmed).
- C3 -> Refuted.
- MA survivor -> F3 (confirmed).
- MB survivor -> F4 (confirmed).

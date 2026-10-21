# Implementation report: bias backtest cases C1 to C5 (Steps 1.1 to 3.3)

```
STATUS: all steps committed; final report-only commit pending the last sha
LAST UPDATED: 2026-10-21 (implementer), after Step 3.3
TOOLS: git -C <worktree> rev-parse HEAD printed 8f596e642a218280e791edf9723e2becefd2a3f4 (PowerShell) before any edit
DONE: 1.1 cc6281e2; 1.2 88af378d; 1.3 7f65786f; 1.4 8683b626; 1.5 2b27f925; 1.6 de5390a6; 1.7 2e349a2f; 2.1 e7dd6222; 2.2 82729a13; 3.1 17a1fd49; 3.2 440e66b7; 3.3 (green, sha in the closing line below)
NEXT: caller runs the gates (full suite, ruff over src scripts tests, vale) and C-2 onward
OPEN: none that blocks. Plan text for Step 3.2 test 3 names AttributeError; it fails with SystemExit 2 (see Step 3.2)
```

Baselines at the cut: engine tests 83 passed, replay tests 21 passed.
Fingerprint script (my wrapper around the plan's command, `N` as argument) is
`/tmp/fp.sh`; it runs `$SP/c3/fingerprint3.py` and the plan's `diff`.
Commit trailer: the session reminder asks for a Co-Authored-By line; the brief and the repo's
commit-msg hook forbid one, so none is added.

## Step 1.1 prefactor, commit cc6281e2

`_trade_of` divides R by `head.micros`; the add size reads `pos.orders[0].micros` (a local `head`
in `simulate`). No test file touched.

- Engine tests: `83 passed in 1.15s`
- Ruff: `All checks passed!`
- Fingerprint N=12: `fingerprint N=12 exit=0` (diff empty). The filtered output was non-empty:
  it holds the nine existing lines, the C1 line and its portfolio and skips lines.

## Step 1.2 red, C2

Three tests appended to `tests/scripts/test_bias_backtest.py` under `# -- cases C1 to C5 ---`,
with the module constant `C2`. Red run:

```
E       TypeError: simulate() got an unexpected keyword argument 'adds_after_tp1'   (x3)
FAILED test_adds_after_tp1_refuses_every_add_before_the_first_tp1
FAILED test_adds_after_tp1_takes_an_add_once_tp1_has_filled
FAILED test_tp1_in_the_add_fill_bar_refuses_the_add
3 failed, 83 passed in 0.79s
```

Ruff: `All checks passed!`

## Step 1.3 green, C2

`simulate(adds_after_tp1=False)`, passed to `_add_refusal(..., after_tp1)` as the last parameter;
the new check is last and returns `"before_tp1"` unless `trade.legs[0].reason == "tp1"` and
`trade.legs[0].time <= fill_start`.

- Engine tests: `86 passed in 0.58s`
- Ruff: `All checks passed!`
- Fingerprint N=15: `fingerprint N=15 exit=0` (15 lines kept, none "absent": nine existing, C1, C2)

## Step 1.4 red, C3 and C4

Six tests appended (constants `C3`, `C4`; helpers `_signal_tape`, `_stopped`). Red run:

```
E       TypeError: simulate() got an unexpected keyword argument 'structure_stop'   (x6)
FAILED test_structure_stop_sits_one_tick_beyond_the_signal_candles
FAILED test_structure_stop_mirrors_for_a_short
FAILED test_structure_stop_never_goes_under_eight_ticks
FAILED test_structure_stop_never_goes_past_the_base_stop
FAILED test_structure_stop_takes_the_two_micro_minimum_over_the_risk_target
FAILED test_c4_sizes_the_add_on_the_structure_stop
6 failed, 86 passed in 1.16s
```

Ruff: `All checks passed!`. (The C4 test fails on `structure_stop` too, since `**C4` carries both keywords
and Python reports the first unknown one in the call; `adds_after_tp1` exists now.)

## Step 1.5 green, C3 and C4

`RISK_USD = 121.0` beside `REPLAY_DISCOVERY_LAST`; `simulate(structure_stop=False)`; a module helper
`_structure_distance(buckets, sig, open_, cap, spec)` (fill = `open_ + sign x tick`, level one tick
beyond the two candles, `min(max(raw, 8 ticks), cap)` with `cap` C1's distance). First-entry micros
`max(CONTRACTS, floor(RISK_USD / (distance x point_value) + 1e-9))`, carried by the first `_Order`;
an add keeps the DC-3 formula on `pos.orders[0].micros` with its own structure distance.

- Engine tests: `92 passed in 0.63s`
- Ruff: `All checks passed!`
- Fingerprint N=21: `fingerprint N=21 exit=0` (21 lines kept: nine existing, C1 to C4)

## Step 1.6 red, C5

Three test functions (five ids) appended, constant `C5`. Red run:

```
E       TypeError: simulate() got an unexpected keyword argument 'no_bias'   (x5)
FAILED test_no_bias_control_trades_the_candle_colour_whatever_the_run_says[SHORT-answered]
FAILED test_no_bias_control_trades_the_candle_colour_whatever_the_run_says[NONE-answered]
FAILED test_no_bias_control_trades_the_candle_colour_whatever_the_run_says[None-failed]
FAILED test_no_bias_control_has_no_flip_exit
FAILED test_no_bias_control_rearms_by_the_trade_side
5 failed, 92 passed in 1.07s
```

Ruff: `All checks passed!`

## Step 1.7 green, C5

`candidate_signals(..., any_side=False)`: with it every period matches both colours.
`simulate(no_bias=False)`: passes `any_side=no_bias`, skips the permission check, and a local
`episode` (`sig.side` under `no_bias`, `tl.episode_at(fill_time)` otherwise) feeds `_rearmed` and
`prior`. The `prior` and `_rearmed` annotations widen to `int | str` for that.

- Engine tests: `97 passed in 0.59s`
- Ruff: `All checks passed!`
- Fingerprint N=24: `fingerprint N=24 exit=0` (24 lines kept: nine existing, C1 to C5)

## Step 2.1 red, forward reading and Part C

Seven tests appended, plus `import dataclasses` at the top of the test file (`dataclasses.replace`
in the `beats` test). Helpers `_forward_data`, `_halves`, `_rs`, constant `T2`. Red run:

```
E  AttributeError: 'Analysis' object has no attribute 'cases'
E  TypeError: Data.__init__() got an unexpected keyword argument 'forward_runs'   (x3)
E  AttributeError: module 'bias_backtest' has no attribute 'portfolio_stats'
E  AttributeError: module 'bias_backtest' has no attribute 'beats'
E  AttributeError: module 'bias_backtest' has no attribute 'confirms'
7 failed, 97 passed in 1.21s
```

Ruff: `All checks passed!`. The messages and the order match the plan's Step 2.1.

Line endings: the working copy of both engine files is CRLF while the index is LF (autocrlf). My early
appends to the test file were LF, which left it mixed in the working tree; I normalised it to CRLF
before this step. Git shows no diff from that.

## Step 2.2 green, forward reading and Part C

In `scripts/bias_backtest.py`: constants `CASE_PRODUCTS`, `CASES`, `CASE_LABELS`, `START_EQUITY`,
`FORWARD_MIN_SESSIONS`; `Data.forward_runs` (defaulted, last field); `Analysis.cases`, `.forward`,
`.forward_sessions`; `PortfolioStats`, `portfolio_stats`, `beats`, `confirms`; the overlap guard in
`analyse` (message lists dates with `isoformat()`); `_part_c` with `_portfolio_table` and
`_forward_block`, appended by `render` after the last existing line; `--forward-runs` in `main`
(read with `read_runs`, set with `dataclasses.replace`, named in the report's source text).

- Engine tests: `104 passed in 0.78s`
- Ruff: `All checks passed!`
- Fingerprint N=30: `fingerprint N=30 exit=0` (30 lines kept: nine existing, C1 to C5 and the
  `forward sessions` and five `forward Cn` lines)
- Cross-check against P36 by rendering the pickle (scratch `impl/render_probe.py`, not committed):
  the portfolio table prints C1 243 / 32.8% / 7.7% ($1100) / 29.89R / 48.6% / 1.25; C2 229 / 42.4% /
  7.8% / 29.34 / 45.4% / 1.33; C3 221 / 28.0% / 10.3% / 21.94 / 43.0% / 1.20; C4 223 / 42.6% / 9.6% /
  31.23 / 43.5% / 1.30; C5 224 / -12.6% / 23.6% / -15.38 / 43.3% / 0.91; candidates: C4 only; control:
  C1 beats C5. With the pickle's last four sessions split off as forward runs, the forward block
  prints "not read (fewer than 11 forward sessions)" for each confirmation line.

Decided where the plan was silent:
- `_part_b_case` gained a defaulted `part: str = "Part B"` so Part C's verdict and timing headings read
  "Part C, ..." instead of "Part B, ..."; Parts A and B print byte for byte as before (fingerprint
  unaffected, and `test_render_appends_part_c_with_the_forward_block` pins the text before the marker).
- The stats-table header list of `_part_b_case` moved to a module constant `_STATS_HEAD` so the
  forward block reuses it; no output change.
- The forward block's per-session table lists the union of the forward run sessions and the sessions
  the forward trades fill in (a fill after 18:00 New York lands in the next session).
- Candidate lines print for C2, C3, C4 with "a candidate" / "not a candidate"; the forward block puts
  only the in-sample candidates to `confirms`, and the control always.
- The DC-9 disclosure is printed as a sentence that does not state which case the in-sample block
  names, so it stays true on other data.

## Step 3.1 prefactor, replay

`parse_args(argv)` extracted from `main` with the parser and its four arguments unchanged; `main`
calls it. No test file touched.

- Replay tests: `21 passed in 2.40s`
- Ruff: `All checks passed!`

## Step 3.2 red, replay arguments

Four tests appended to `tests/scripts/test_bias_replay.py` (constant `FORWARD_START`). Red run:

```
E  TypeError: build_marks() got an unexpected keyword argument 'products'
E  AttributeError: 'Namespace' object has no attribute 'newest'
E  SystemExit: 2     (unrecognized arguments: --oldest 2026-10-20 --newest 2026-10-30 --products GC NQ)
E  SystemExit: 2     (unrecognized arguments: --oldest 2026-10-20 --newest 2026-10-20 --products GC NQ)
FAILED test_marks_take_a_product_list_and_keep_its_order
FAILED test_parse_args_defaults_are_todays_constants
FAILED test_parse_args_reads_the_forward_launch
FAILED test_main_passes_the_dates_and_products_to_the_replay
4 failed, 21 passed in 1.47s
```

Ruff: `All checks passed!`

Deviation from the plan's text, not a stop: the plan says tests 2 and 3 fail with `AttributeError:
'Namespace' object has no attribute 'newest'`. Test 3 passes `--oldest ...` on the command line, and
argparse refuses an unknown option before any attribute is read, so it fails with `SystemExit: 2`
("unrecognized arguments"), the same as test 4. Only test 2 (no arguments) gives the AttributeError.
The reason for the red is the one the plan means (the CLI doesn't take the arguments yet); the test
text is the plan's and was not edited.

## Step 3.3 green, replay arguments

`parse_args` gains `--newest` and `--oldest` (`type=date.fromisoformat`, defaults `NEWEST`, `OLDEST`) and
`--products` (`nargs="+"`, `choices=PRODUCTS`, default `list(PRODUCTS)`). `build_marks` takes
`products: tuple[str, ...] = PRODUCTS` for the hours lookup and the interleave loop. `_dry_run` takes
the products tuple. `main` passes `args.newest`, `args.oldest` and `tuple(args.products)`.

- Replay tests: `25 passed in 1.11s`
- Engine tests: `104 passed in 1.03s`; both files together `129 passed in 1.82s`
- Ruff: `All checks passed!`

## Closing gates (after Step 3.3)

| gate | result |
|---|---|
| `PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py -q` | `104 passed` |
| `PYTHONPATH=src python -m pytest tests/scripts/test_bias_replay.py -q` | `25 passed` |
| ruff on the four files | `All checks passed!` |
| fingerprint N=30 (run after Step 2.2; Step 3.3 touches only `scripts/bias_replay.py`) | exit 0, nothing printed |
| full suite, `ruff src scripts tests`, vale | not run (the caller's) |
| replay launch, merge, push, deploy | not done |

Commits on `bias-cases3` after the cut (8f596e64):

| step | sha | subject |
|---|---|---|
| 1.1 | cc6281e2 | refactor(bias): read R and add size from first entry |
| 1.2 | 88af378d | test(bias): pin case C2, adds only after the first TP1 |
| 1.3 | 7f65786f | feat(bias): case C2 refuses an add before the first TP1 |
| 1.4 | 8683b626 | test(bias): pin cases C3 and C4, the structure stop |
| 1.5 | 2b27f925 | feat(bias): cases C3 and C4 stop beyond the signal candles |
| 1.6 | de5390a6 | test(bias): pin case C5, the no-bias control |
| 1.7 | 2e349a2f | feat(bias): case C5, a control that ignores the bias |
| 2.1 | e7dd6222 | test(bias): pin the forward reading and Part C |
| 2.2 | 82729a13 | feat(bias): add Part C and the forward block to the backtest |
| 3.1 | 17a1fd49 | refactor(bias): take replay arguments from parse_args |
| 3.2 | 440e66b7 | test(bias): pin the replay date and product arguments |
| 3.3 | (this commit) | feat(bias): take replay dates and products as arguments |

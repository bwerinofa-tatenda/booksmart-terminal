# Implementation report: bias backtest cases C1 to C5 (Steps 1.1 to 3.3)

```
STATUS: in progress, Phase 2
LAST UPDATED: 2026-10-21 (implementer), after Step 2.1
TOOLS: git -C <worktree> rev-parse HEAD printed 8f596e642a218280e791edf9723e2becefd2a3f4 (PowerShell) before any edit
DONE: 1.1 cc6281e2; 1.2 88af378d; 1.3 7f65786f; 1.4 8683b626; 1.5 2b27f925; 1.6 de5390a6; 1.7 2e349a2f; 2.1 (red, sha in the next update)
NEXT: Step 2.2 (green): Data.forward_runs, Analysis.cases/forward, portfolio_stats, beats, confirms, Part C, --forward-runs
OPEN: none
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

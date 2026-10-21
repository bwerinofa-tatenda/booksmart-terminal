# Implementation report: bias backtest cases C1 to C5 (Steps 1.1 to 3.3)

```
STATUS: in progress, Phase 1
LAST UPDATED: 2026-10-21 (implementer), after Step 1.4
TOOLS: git -C <worktree> rev-parse HEAD printed 8f596e642a218280e791edf9723e2becefd2a3f4 (PowerShell) before any edit
DONE: 1.1 cc6281e2; 1.2 88af378d; 1.3 7f65786f; 1.4 (red, sha in the next update)
NEXT: Step 1.5 (green, C3 and C4): RISK_USD and structure_stop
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

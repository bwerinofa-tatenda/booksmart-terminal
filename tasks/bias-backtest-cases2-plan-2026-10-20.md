# Bias backtest: two more cases ($400 on top, add-ons whose stops never loosen)

```
STATUS: complete
LAST UPDATED: 2026-10-20T10:23:06Z run; all sections written: CONTRACT, Premises, Decisions, Steps, Risks and escalation, Export, Draft Dnnn row, Working notes
TOOLS: Bash answered git rev-parse HEAD (65609dea94c57226f1b1c2f4b689fafca4d732ad) at 2026-10-20T10:23:06Z
DECIDED: E1 to E6 under Decisions (case A = simulate_account(daily_limit=True); case B = simulate(adds=True, never_loosen=True) with a per-entry stop; field names daylimit_on_top, touches_on_top, adds_tight; four steps red/green A then red/green B; no prefactor)
OPEN: none blocking. Caller: date FROZEN, allocate the Dnnn, add the AMENDED line to the parent CONTRACT, extend the dashboard export, dispatch the implementer
```

This is a **delta on `tasks/bias-backtest-studies-plan-2026-10-20.md`** (D650, "the D650 plan"
below). Everything not written here is as that plan says: its Decisions D1 to D12, its Steps
conventions (builders, `_legs`/`_add_legs`, ES prices, no `render` text asserts, no `_private`
asserts), its gates, and its Risks. Operator ruling: `tasks/operator-rulings.md`, 2026-10-20, "two
more bias backtest cases". Two phases: case A (steps 1 and 2), case B (steps 3 and 4).

## CONTRACT

**FROZEN:** 2026-10-20

Deliverables:
1. **Case A, $400 on top.** `simulate_account(..., daily_limit=True)` runs the $400 account day
   limit with the per-product 3 losses / -3R limit still on; `Analysis.daylimit_on_top` and
   `Analysis.touches_on_top`; a Part B section with its touched-sessions line.
2. **Case B, add-ons whose stops never loosen.** `simulate(..., adds=True, never_loosen=True)`: on
   each add, every older entry's stop becomes the tighter of its current stop (breakeven included)
   and the new shared stop; the newest entry takes the new shared stop; sizing unchanged;
   `Analysis.adds_tight`; a Part B section with its add table.
3. **Export.** Both cases are `dict[str, Simulation]` read exactly like `an.adds`, so the caller's
   dashboard export reads them under case keys `daylimit_on_top` and `adds_tight`.
4. **A draft Dnnn row and the parent AMENDED line**, in this file, for the caller.

Done when (each is yes or no):
- `PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py -q` prints `83 passed`, and
  no assert of the 76 baseline tests was edited.
- Each red commit changes only `tests/scripts/test_bias_backtest.py`, and its new tests fail at that
  commit with the failure named in its step.
- `python -m ruff check --no-cache scripts/bias_backtest.py tests/scripts/test_bias_backtest.py`
  prints `All checks passed!` at every commit.
- At every commit the fingerprint (Steps, gates) prints the five base, variant, hold, adds and
  day_limit lines and the touches line of Premises P2 byte for byte.
- The caller's live run renders seven Part B sections; base 353 / 27.10R, variant 337 / -12.68R,
  hold 347 / 11.02R, adds 306 / 9.40R, day limit 428 / -46.41R are unchanged.

Anti-goals:
- No stacking: neither new case combines with hold, and case B has no day limit beyond the base
  case's 3 losses / -3R; case A has no adds.
- No change to any existing case's result, no change to add sizing, add checks or the add cap.
- No trailing stop: in case B a stop moves only at an add (to the shared stop) or at TP1 (to
  breakeven), and only ever tighter.
- No new dependency, nothing under `src/`, `config/`, `skills/`, `frontend/`; no database write; no
  dashboard edit in the repo (the export lives in the caller's scratchpad).
- No tuning of $400, 3 losses, -3R, or any geometry constant.

## Premises

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P1 | The engine's file tests pass at 76 and ruff is clean at 65609dea, with both files clean in git | measured | `PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py -q` = `76 passed in 3.29s`; ruff `All checks passed!`; `git status --short` on both files printed nothing | 2026-10-20 |
| P2 | Fingerprint on the pickled replay input: base `trades 353, total R 27.10, total $ 3327, sha256 3924fb7e5bf9b59884b6110af20dc22eab42dbb6fcd20ba0855203416618461c`; variant `337, -12.68, -831, 8a4319a482bac6bc386ceb8a4384748f604e92e32b82807c251460dd17969a31`; hold `347, 11.02, 605, 8c80612afa64c19f5975a1845e1a578d2ce62daafeba46d922c23945bc0d043f`; adds `306, 9.40, 3091, fc38459f313c39baf98ac94f54a892a7bf34a1fb9717d51bf77641ccf5af5538`; day_limit `428, -46.41, -3875, a5c1656c242f311024273ea1b05e660229b1e9c921811045785acbf073573dbe`; touches `16 sessions, sha256 f35864b420a25a64e7878f59e1825a7807e10ead01d00e05b875991743be4f2b` | measured | `PYTHONPATH=src python "$SP/cases2_fingerprint.py" scripts/bias_backtest.py "$SP/studies_data.pkl"` (28 s; hashes cover add legs, leg micros and leg times) | 2026-10-20 |
| P3 | `simulate_account` hard-codes `daily_limit=False` into every `simulate` call, so case A needs only a pass-through keyword | mechanism | `scripts/bias_backtest.py:844` | 2026-10-20 |
| P4 | The fixed point stays exact with the per-product limit on: the per-product check reads only that product's own trades of the session, so given the blackouts the products are still independent (the D650 plan D9 argument holds unchanged) | mechanism | `scripts/bias_backtest.py:734-741` (`today` is that product's `trades`) | 2026-10-20 |
| P5 | The per-product check runs before the blackout check, so a signal refused by both counts as `daily_limit` | mechanism | `scripts/bias_backtest.py:735-744` | 2026-10-20 |
| P6 | Today every add disarms every entry and every open leg stops on the one shared stop, so an armed breakeven can loosen | mechanism | `scripts/bias_backtest.py:553-556` (`stop_of`), `:584-587` (disarm, shared reset) | 2026-10-20 |
| P7 | Case A tape 1 (`cycle_tape(T0, ["news"] * 4)`, `[run(T0 + 600)]`): with the per-product limit on, 3 trades of -17.0 and `daily_limit` 1; off, 4 trades; no $400 touch either way | measured | `PYTHONPATH=src python "$SP/cases2_tape_probe.py"`: `cycle daily_limit True 3 {'daily_limit': 1, 'permission': 1} [-17.0, -17.0, -17.0] {}` and `... False 4 ... {}` | 2026-10-20 |
| P8 | Case A tape 2 (`_account_tapes()`): with the per-product limit on, blackouts converge to `{DAY: T1 + 1200}` in one step; GC stop at 87.0 (-304.0), ES `account_limit` at 91.75 (-107.0) then a trade filled at `T1 + 4200`; ES `account_limit` skip 1 | measured | same probe: `with blackouts {'GC': [('stop', 87.0, 600, -304.0)], 'ES': [('account_limit', 91.75, 600, -107.0), ('data_end', 105.0, 4200, -4.5)]} ... True` | 2026-10-20 |
| P9 | Tape D (the existing `test_an_add_moves_an_armed_breakeven_to_the_looser_shared_stop`): first entry 101.25 (D 3.0), TP1 at 105.25 armed before the add; add entry 103.75, 1 micro, shared stop level 100.375; the bar at `T0 + 2400` has low 101.0 | mechanism | its asserts (`tests/scripts/test_bias_backtest.py:526-530`: stop fill 100.125, net -6.75, r -0.225) solved for the prices, and its `with_bar` lines `:521-523` | 2026-10-20 |
| P10 | Tape B (the existing `test_a_one_micro_add_has_a_tp1_leg_only_and_its_looser_stop_holds`): first entry 101.25, own stop level 98.25; add entry 102.25, 1 micro, shared level 97.75; bars at `T0 + 3000` (low 98.0) and `T0 + 3300` (low 97.5) | mechanism | its asserts (`:488-492`: net -64.25, 3 micros) solved for the prices; base stop at 98.0 at `T0 + 3060` per the D650 plan P12 tape probe; `with_bar` lines `:482-483` | 2026-10-20 |
| P11 | In tapes A and E the new shared stop is tighter than every older entry's stop at the add, so `never_loosen` must reproduce their current results exactly | mechanism | tape A: both entries stop at 99.0, the add's level (`:466-467`); tape E: the leg on breakeven 101.25 exits as `stop` 101.25, the tighter shared level 101.5 (`:542-543`) | 2026-10-20 |
| P12 | No test constructs `Analysis` positionally, so appending fields forces no assert edit | mechanism | grep: `S.Analysis(` has no hit in `tests/scripts/test_bias_backtest.py`; only `S.analyse` (`:580`, `:731`) | 2026-10-20 |

`$SP` is `C:/Users/TATEND~1/AppData/Local/Temp/claude/C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal/44364e19-e80a-4699-8b9c-3ea701a103a3/scratchpad`.

## Decisions

Local identifiers. The D650 plan's D1 to D12 stand; these add to them.

- **E1, each case alone.** Case A = the D650 `$400` case with `daily_limit=True`. Case B = the D650
  add-on case with `never_loosen=True`. Rejected: stacking with hold (ruling: each its own case).
- **E2, case A mechanism.** `simulate_account` gains a keyword `daily_limit: bool = False` and passes
  it to each `simulate`; nothing else changes (P3, P4). The existing $400 case keeps calling it with
  the default. Rejected: a second account function (duplicates the fixed point).
- **E3, case B: one stop per entry.** `simulate` gains `never_loosen: bool = False`, carried by
  `_Position` (new field `never_loosen: bool = False`) into `_walk` (new keyword `never_loosen: bool
  = False`) through `_trade_of`. When it is on, each entry holds its own stop level and stop reason
  (new `_Entry` fields), and `stop_of(e)` returns them; `armed` and the shared-stop rule of
  `stop_of` are not used. When it is off, `_walk` behaves exactly as today (fingerprint P2).
- **E4, the stop rules in case B,** inside the D650 D8 bar order:
  - first entry at its fill: its stop = its own shared stop (`price - sign x stop_distance`), reason
    `stop`;
  - at an add, step (c): every older entry whose stop is looser than the new shared stop (LONG:
    `stop < shared`; SHORT: `stop > shared`) takes the shared stop with reason `stop`; an entry whose
    stop is at least as tight keeps it and its reason (a breakeven stays `breakeven`); the add
    disarms nothing; the newest entry takes the shared stop, reason `stop`;
  - breakeven, step (f): when an entry's TP1 leg has just filled (once per entry, the existing
    `tp1_seen` guard), if its entry price is at least as tight as its stop (LONG: `price >= stop`),
    its stop becomes its entry price with reason `breakeven`, effective from the next bar.
  So a stop only ever tightens. Rejected: keeping the D650 disarm and comparing at stop time (it
  would still let a later add pull a breakeven down).
- **E5, Analysis and report.** `Analysis` appends, after `touches`: `daylimit_on_top: dict[str,
  Simulation]`, `touches_on_top: dict[date, int]`, `adds_tight: dict[str, Simulation]`. `analyse`
  fills `daylimit_on_top, touches_on_top` from `simulate_account(..., daily_limit=True)` over the
  same products, and `adds_tight[p]` from `simulate(p, runs, bars, data.events, adds=True,
  never_loosen=True)`. `render` appends, after the existing touch line and its blank line:
  `_part_b_case("$400 account day limit on top of 3 losses / -3R", analysis.daylimit_on_top, ...)`,
  `_touch_line(analysis.touches_on_top, sessions)`, `""`, then `_part_b_case("add-ons, stops never
  loosen", analysis.adds_tight, ...)` and `_add_table(analysis.adds_tight)`. Each section carries
  the edge verdict, halves and timing split through `_part_b_case`, as the D650 cases do.
- **E6, records.** A Dnnn for the record of what the study measures; research script only, nothing
  deploys (as the D650 plan D12).

## Steps

Files: `scripts/bias_backtest.py` and `tests/scripts/test_bias_backtest.py` only. Conventions as the
D650 plan's Steps preamble. New tests do not edit any existing test; a tape that lives inline in an
existing test is rebuilt in a new module-level helper (`_add_tape_b()`, `_add_tape_d()`,
`_add_tape_e()`), copying its lines exactly, and the existing tests stay as they are.

Implementer gates after every step:
- `PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py -q` (baseline `76 passed`;
  count per step below).
- `python -m ruff check --no-cache scripts/bias_backtest.py tests/scripts/test_bias_backtest.py`
  (`All checks passed!`).
- Fingerprint, about 30 s, read-only: `PYTHONPATH=src python "$SP/cases2_fingerprint.py"
  scripts/bias_backtest.py "$SP/studies_data.pkl"`. Its base, variant, hold, adds, day_limit and
  touches lines must equal P2. After step 2 it also prints `daylimit_on_top` and `touches_on_top`
  lines, after step 4 an `adds_tight` line; paste them in the step report (they are the new
  results, not checked against anything).

Caller gates at the end: as the D650 plan (full suite, repo-wide ruff with `--no-cache`,
`python scripts/vale_changed.py`, the live run on `D:/booksmart-data/research/bias_replay_2026-10-19.jsonl`).

### Step 1, red: pin case A

Add three tests:
1. `test_the_account_limit_can_keep_the_per_product_limit_on`: `bars, events = cycle_tape(T0,
   ["news"] * 4)`; `S.simulate_account({"ES": [run(T0 + 600)]}, {"ES": bars}, events,
   daily_limit=True)`: 3 ES trades, `skips["daily_limit"] == 1`, touches `{}`. The same call
   without the keyword: 4 trades (P7).
2. `test_the_account_limit_on_top_still_flattens_and_resumes_next_session`: `runs, bars =
   _account_tapes()`; `sims, touches = S.simulate_account(runs, bars, [], daily_limit=True)`:
   `touches == {DAY: T1 + 1200}`; GC trade 0 `_legs == [("stop", 87.0)] * 2`; ES trade 0 `_legs ==
   [("account_limit", 91.75)] * 2` and `net == -107.0`; `sims["ES"].skips["account_limit"] == 1`;
   ES trade 1 `fill_time == T1 + 4200` (P8).
3. `test_analyse_carries_the_day_limit_on_top_case`: `S.analyse(S.Data(runs={"ES": [run(T0 +
   600)]}, bars={"ES": bars}, events=events))` on the tape of test 1: `len(analysis.daylimit_on_top
   ["ES"].trades) == 3`, `len(analysis.day_limit["ES"].trades) == 4`, `analysis.touches_on_top ==
   {}`.

Must fail with `TypeError: simulate_account() got an unexpected keyword argument 'daily_limit'`
(1, 2) and `AttributeError: 'Analysis' object has no attribute 'daylimit_on_top'` (3).
-> verify: `3 failed, 76 passed`. Commit only the test file: `test(bias): pin the day limit on top`.

### Step 2, green: case A

`scripts/bias_backtest.py`: E2 in `simulate_account` (and its docstring line: say the per-product
limit is off unless asked); E5's case-A half in `Analysis`, `analyse`, `render`.
-> verify: `79 passed`; ruff clean; fingerprint P2 lines unchanged plus the two new lines. Commit:
`feat(bias): add the day limit on top case`.

### Step 3, red: pin case B

Add the three tape helpers (Steps preamble) and four tests, each calling `S.simulate("ES", runs,
bars, [], adds=True, never_loosen=True)` with the runs of the existing test the tape comes from:
1. `test_with_stops_that_never_loosen_an_add_keeps_an_armed_breakeven` (tape D, P9). Expect:
   `_legs == [("tp1", 105.25), ("breakeven", 101.0)]`, `_add_legs(t, 0) == [("stop", 100.125)]`,
   `exit_time == T0 + 2760`, `net == approx(-2.375)`, `r == approx(-2.375 / 30)`. The second
   leg's reason and price are the point (today: `("stop", 100.125)`, net -6.75).
2. `test_with_stops_that_never_loosen_a_looser_add_stop_leaves_the_first_entrys_stop` (tape B,
   P10). Expect: `_legs == [("stop", 98.0)] * 2`, `_add_legs(t, 0) == [("stop", 97.5)]`,
   `exit_time == T0 + 3360`, `net == approx(-59.25)`, `r == approx(-1.975)`, `micros == 3`
   (today: first legs at 97.5, net -64.25).
3. `test_with_stops_that_never_loosen_a_tighter_shared_stop_still_applies` (tapes A and E, P11).
   Tape A with `_ADD_RUNS_A`: trade 0 `_legs == [("stop", 99.0)] * 2`, `net == approx(-59.0)`.
   Tape E: `_legs == [("tp1", 105.25), ("stop", 101.25)]`, `_add_legs(t, 0) == [("stop",
   101.25)] * 2`, `net == approx(-16.5)`.
4. `test_analyse_carries_the_never_loosen_add_on_case`: `S.analyse` on tape D with its runs:
   `analysis.adds_tight["ES"].trades[0].legs[1].reason == "breakeven"` and
   `analysis.adds["ES"].trades[0].legs[1].reason == "stop"`.

Hand arithmetic, so the implementer can check a mismatch before reporting: tape D net = 20.0 (TP1,
1 micro) - 1.25 (breakeven 101.0 vs 101.25) - 18.125 (add 100.125 vs 103.75) - 3.0 commission
(3 micros x 2 x 0.50); tape B net = -32.5 (2 micros, 98.0 vs 101.25) - 23.75 (add 97.5 vs 102.25)
- 3.0. R divides by `3.0 x 5 x 2 = 30`.

Must fail with `TypeError: simulate() got an unexpected keyword argument 'never_loosen'` (1 to 3)
and `AttributeError: 'Analysis' object has no attribute 'adds_tight'` (4).
-> verify: `4 failed, 79 passed`. Commit only the test file:
`test(bias): pin add-on stops that never loosen`.

### Step 4, green: case B

`scripts/bias_backtest.py`: E3 and E4 in `simulate`, `_Position`, `_Entry`, `_trade_of`, `_walk`
(update the `_walk` docstring in one line); E5's case-B half in `Analysis`, `analyse`, `render`.
-> verify: `83 passed`; ruff clean; fingerprint P2 lines unchanged plus the `adds_tight` line.
Commit: `feat(bias): add add-on stops that never loosen`.

## Risks and escalation

- **High-risk surface: none.** A read-only research script; no live path, schema or production data.
  As the D650 plan, the committed red-then-green pair is the bar, no mutation routine.
- **Stop and report, don't improvise,** if: a red test fails for another reason than the one named;
  any P2 fingerprint line moves; a hand-computed value in step 3 disagrees with the engine after
  green (report tape, expected, actual: the plan's arithmetic may be wrong, and the caller decides).
- **The fingerprint script and pickle live in the session scratchpad.** If gone, the caller's live
  run is the fallback: the five existing sections must read the numbers in the CONTRACT.
- **Runtime:** `analyse` now runs the fixed point twice; the fingerprint run took 28 s with one
  (P2), so expect under a minute. Over 10 minutes: stop and report.

## Export (for the caller)

The dashboard export (`$SP/biasdash/export.py`, outside the repo) builds its rows from a `CASES`
tuple (line 24). Append `("daylimit_on_top", an.daylimit_on_top), ("adds_tight", an.adds_tight)`;
the row fields and the verdict row are as for `an.adds`, per the D650 plan's Export fields. Then
regenerate the artefact.

## Parent AMENDED line and draft Dnnn row (for the caller)

Inside the CONTRACT of `tasks/bias-backtest-2026-10-19.md`, under the D650 line, in the same commit
as the row:

```text
**AMENDED:** Dnnn Part B gains two more cases, each read alone on the same edge bar: the $400 account day limit with 3 losses / -3R still on, and add-ons whose stops never loosen (each older entry keeps the tighter of its own stop or breakeven and the new shared stop); rules and tests in `tasks/bias-backtest-cases2-plan-2026-10-20.md`.
```

```text
| **Dnnn** | ⚖️ **The 30m bias backtest gains two more cases beside the others: the $400 account day limit on top of 3 losses / -3R, and add-ons whose stops never loosen.** 📌 2026-10-20, operator ruling (`tasks/operator-rulings.md`, 2026-10-20, two more cases); both were my proposals, which the operator went with (D298); amends the frozen CONTRACT of `tasks/bias-backtest-2026-10-19.md`, after D650. 🔑 **Why**: D650's $400 case replaced the per-product limit and its add-on case let an add pull an armed breakeven down to a looser shared stop; these two read each change without that side effect. ⚖️ $400 on top: the D650 fixed point with the per-product check left on, still exact because that check reads only its own product. ⚖️ Never loosen: one stop per entry; an add moves an older entry's stop to the new shared stop only when that is tighter, a breakeven stays, and TP1 moves a stop to breakeven only when tighter; sizing and add rules as D650. ⚖️ **REJECTED**: stacking with hold; a second account function. | 📏 Results: from the caller's live run on `bias_replay_2026-10-19.jsonl` (existing cases unchanged: base 353 / 27.10R, variant 337 / -12.68R, hold 347 / 11.02R, adds 306 / 9.40R, day limit 428 / -46.41R). | **Research script only**, nothing deploys. Plan and tests: `tasks/bias-backtest-cases2-plan-2026-10-20.md`. |
```

## Working notes

- 2026-10-20 ~10:25Z, at 65609dea: read the D650 plan in full, the ruling (`tasks/operator-rulings.md:12185-12200`), `scripts/bias_backtest.py:479-854`, `:1031-1044`, `:1215-1322`, and the add-on and $400 tests (`tests/scripts/test_bias_backtest.py:417-733`).
- Wrote `$SP/cases2_fingerprint.py` (read-only; fingerprints every `Analysis` case present, add legs included, so it covers adds and day_limit, which `studies_fingerprint.py` does not) and `$SP/cases2_tape_probe.py` (case A tapes on the current engine). Outputs in P2, P7, P8.
- Case B values are hand-derived from the existing tests' asserts (P9, P10); no engine computes them yet.
- Coordinator asked for a delta plan citing the D650 plan; this file is that.

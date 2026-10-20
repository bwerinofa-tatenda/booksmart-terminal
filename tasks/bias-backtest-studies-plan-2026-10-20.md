# Bias backtest: three more studies (hold through the flip, add-ons, a $400 day limit)

```
STATUS: complete
LAST UPDATED: 2026-10-20T07:45:24Z, all sections written: CONTRACT, Premises, Decisions, Steps, Risks and escalation, Export fields, Parent amendment, Draft Dnnn row, Working notes
TOOLS: Bash answered (git rev-parse HEAD = 43f4144abd46e119b45ca74dd19b1140176c4dfc, 2026-10-20T06:56:55Z and 07:34:19Z)
DECIDED: D1 to D12 under Decisions (each case alone; hold = flip exit off only; one leg-by-leg walker; add checks and order; add size floor(2 x D_first / D_add) at least 1, split ceil/floor, 1 micro = TP1 leg only; shared stop to the newest entry's stop; per-entry breakeven, every add disarms; one position = one trade in first-entry R; $400 as an exact fixed point over sessions; touch at every open leg's extreme, flatten at extreme less a tick)
OPEN: none blocking. Caller: date FROZEN, allocate the Dnnn, apply the parent amendment and the row, dispatch the implementer on Steps 1 to 7
CALLER (2026-10-20): FROZEN dated; Dnnn is D650. Review need check: NO plan or code review. A read-only research script with every behaviour pinned red then green and the base and variant fingerprints held; nothing reaches the running system; the operator asked to save usage for implementation. Implementer: `sonnet-implementer-high` on `tasks/bias-backtest-studies-brief-2026-10-20.md`.
```

Phase count: 7 steps (hold red, hold green, prefactor, add-on red, add-on green, day-limit red,
day-limit green). Parent plan: `tasks/bias-backtest-2026-10-19.md`. Operator ruling:
`tasks/operator-rulings.md`, 2026-10-20 (the three studies and sizing option 1).

## CONTRACT

**FROZEN:** 2026-10-20

Deliverables:
1. **Hold through the flip.** `simulate(..., exit_on_flip=False)` turns the flip exit off and
   nothing else; `Analysis.hold`; a Part B report section for it.
2. **Add-ons.** `simulate(..., adds=True)`: at most 2 adds per position, each on a different
   same-side run; every open contract's stop moves to the newest entry's stop; each entry keeps its
   own TP1/TP2; each add is sized to about 1R of the first entry; `Analysis.adds`; a Part B report
   section for it with the add counts.
3. **A $400 account day limit.** `simulate_account(...)` across GC, ES and NQ, counting closed plus
   open session P&L; at -$400 every position is flattened and no new trade is taken until the next
   CME session; it replaces 3 losses / -3R for this case only; `Analysis.day_limit` and
   `Analysis.touches`; a Part B report section for it with the touched sessions.
4. **Export fields.** Every trade of the three new cases carries `product, side, fill_time,
   exit_time, session, net, r, legs[0].reason, legs[1].reason`, plus `entries` and `micros` on
   every trade of every case, so the dashboard export can read the new cases the way it reads
   `an.base`.
5. **The parent amendment and a draft Dnnn row**, written in this file for the caller to apply.

Done when (each is yes or no):
- `PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py -q` passes, and no assert
  of the 57 baseline tests was edited.
- Each red commit changes only `tests/scripts/test_bias_backtest.py`, and its new tests fail at
  that commit with the failure named in its step.
- `python -m ruff check --no-cache scripts/bias_backtest.py tests/scripts/test_bias_backtest.py`
  prints `All checks passed!` at every commit.
- At every commit from step 2 on, the fingerprint tool prints the base and variant sha256 values in
  Premises P2 and P3; from step 3 on it also prints the hold sha256 that step 2 printed.
- The caller's live run on `D:/booksmart-data/research/bias_replay_2026-10-19.jsonl` renders five
  Part B sections, and its base and variant sections still read 353 trades / total R 27.10 and 337
  trades / total R -12.68.

Anti-goals:
- No stacking: each study is its own case beside the base case; none combines with another.
- No sizing rule other than option 1 (the other options are DE-82); no cap on add size.
- No third add, and no add on the opposite side or on a run already in the position.
- No change to the base or variant results; no new dependency; no dashboard edit.
- Nothing under `src/`, `config/`, `skills/`, `frontend/`; no database write.
- No time stop, no session-end exit, no trailing stop. The add stop move is the operator's rule,
  and the $400 flatten is a loss limit.
- No tuning: $400, 2 adds, 1.5 ATR, 8 ticks, TP1 2 ATR and TP2 3 ATR stay as given.

## Premises

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P1 | The engine's file-scoped tests pass at 57 and ruff is clean at 43f4144a | measured | `PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py -q` = `57 passed in 0.46s`; `python -m ruff check --no-cache scripts/bias_backtest.py tests/scripts/test_bias_backtest.py` = `All checks passed!` | 2026-10-20 |
| P2 | Base case on the pickled replay input: 353 trades, total R 27.10, total $3,327, sha256 `655d17a85a971db1a54487e876d108c87419731c28a73169137f734c331619b9` | measured | `python <scratchpad>/studies_fingerprint.py scripts/bias_backtest.py <scratchpad>/studies_data.pkl` | 2026-10-20 |
| P3 | Variant on the same input: 337 trades, total R -12.68, total $-831, sha256 `e10828f1ce8327b893ed29851b744466213beed74957c6fa92460366a1977b54` | measured | same command | 2026-10-20 |
| P4 | Hold through the flip on the same input: 347 trades, total R 11.02 | measured | `studies_probe_measure.py`, `_scheduled_exit` replaced by its news half | 2026-10-20 |
| P5 | That prototype is the same rule as `exit_on_flip=False` with `exit_on_none=False` | mechanism | `scripts/bias_backtest.py:431-441`: the timeline loop and the news loop are independent and the earlier of the two wins | 2026-10-20 |
| P6 | One position per product: a signal while a position is open is skipped as `position_open`, so an opposite signal in the hold case is already ignored | mechanism | `scripts/bias_backtest.py:540-542` | 2026-10-20 |
| P7 | A trade's whole outcome is computed at its fill and appended then, so a daily-limit check at an add would read the open position's own future result (reason the daily limit is not applied to adds) | mechanism | `scripts/bias_backtest.py:548-552`, `:560-584` | 2026-10-20 |
| P8 | `_rearmed` called with the open position's `prior` refuses every same-episode add, because it looks for a counter close after an exit that lies in the future (reason the rearm is not applied to adds) | mechanism | `scripts/bias_backtest.py:493-508`, `:585` | 2026-10-20 |
| P9 | The scheduled exit computed once at the first fill is the one an add would compute: it is the first opposite change or news window after the fill, and one that fell before the add's fill bar would have closed the position first | mechanism | `scripts/bias_backtest.py:431-441`, `:461` | 2026-10-20 |
| P10 | With the flip exit on, an opposite-side signal passes the permission check only at or after the flip's minute, so it finds the position closed or is `position_open` either way (reason the opposite-side add guard gets no test of its own) | mechanism | `scripts/bias_backtest.py:433-436`, `:531`, `:537`, `:540` | 2026-10-20 |
| P11 | ATR is a simple mean of true range over the newest 14 contiguous 5m buckets, so a test tape's ATR is computed by hand | mechanism | `src/booksmart/signals/geometry.py:215-264`, called from `scripts/bias_backtest.py:409-416` | 2026-10-20 |
| P12 | Every red-test tape in Steps gives, on the current engine, the signals, ATRs and base-case trades quoted there (ATR 2.0, 3.0, 1.25, 2.25, 2.0 at the add signals of tapes A to E) | measured | `python <scratchpad>/studies_tape_probe.py` (loads the test module's builders, runs the current engine) | 2026-10-20 |
| P13 | Potential adds on the base positions: GC 52, ES 58, NQ 40; add size 1 micro 58 times, 2 micros 86 times, 3 micros 6 times; `2 x D_first / D_add` from 1.32 to 3.65 | measured | `studies_probe_measure.py` section 4 | 2026-10-20 |
| P14 | No cap on add size is needed beyond the ruling: the largest add was 3 micros | observed | held on the 150 potential adds measured in P13 (base positions, not add-case positions) | 2026-10-20 |
| P15 | A later entry depends on earlier exits (one position at a time and the rearm `prior`), so cutting a merged no-limit run at a touch is not the same as running with the limit (reason truncation is rejected) | mechanism | `scripts/bias_backtest.py:540-544`, `:585` | 2026-10-20 |
| P16 | With no daily limit, 19 of 900 trades fill in one session and exit in another | measured | `studies_probe_measure.py` section 2 (session of `exit_time - 1`, so a weekend gap counts) | 2026-10-20 |
| P17 | With no daily limit, closed trades alone reach -$400 in 15 of 23 sessions, so the account rule binds in most sessions | measured | `studies_probe_measure.py` section 2; a lower bound on touches under the no-limit rule | 2026-10-20 |
| P18 | `simulate_account` needs at most one pass per touched session plus one, because each pass fixes the earliest new touch | mechanism | the algorithm in Decision D9 (not yet code) | 2026-10-20 |
| P19 | Three `simulate` calls on the replay input take 0.72 to 0.78 s | measured | `studies_probe_measure.py` section 1 | 2026-10-20 |
| P20 | No test asserts `Leg` or `Trade` equality or constructs `Analysis`; they read `.reason`, `.price` and call `S.analyse`, so new fields with defaults force no assert edit | mechanism | `tests/scripts/test_bias_backtest.py:209-369` (leg reads), `:611`, `:659` (only `S.analyse`), `:620-621` (`S.Leg(100.0, reason)`) | 2026-10-20 |
| P21 | `trade_stats` and `_part_b_case` count one exit reason per leg | mechanism | `scripts/bias_backtest.py:736`, `:946-950` | 2026-10-20 |
| P22 | Constants: STOP 1.5 ATR, TP1 2 ATR, TP2 3 ATR, 8-tick floor, 2 contracts, $0.50 commission per micro per side, 3 losses, -3R, news guard 300 s | mechanism | `scripts/bias_backtest.py:95-101` | 2026-10-20 |
| P23 | The parent CONTRACT is frozen (2026-10-19, one AMENDED line D649), and an AMENDED line needs a numbered D, so a `Dnnn` placeholder in this file cannot satisfy the gate by accident | mechanism | `tasks/bias-backtest-2026-10-19.md:108-137`; `scripts/contract_freeze.py:30` | 2026-10-20 |
| P24 | The highest decision row is D649 | measured | grep of `docs/work-inventory.md` for `**D6`: D649 at `:597`, none above | 2026-10-20 |

## Decisions

These are local identifiers for this plan, not decision-log numbers.

- **D1, the cases.** Five Part B cases: base and variant unchanged, plus hold, add-ons and the
  $400 limit. Each new case is the base case with one rule changed: hold changes the flip exit,
  add-ons add entries (flip exit on, 3 losses / -3R on), and the $400 case swaps the daily limit
  (flip exit on, no adds). Rejected: stacking (the ruling asks for each study alone).
- **D2, hold.** New keyword `exit_on_flip: bool = True` on `simulate` and on `_scheduled_exit`. When
  False, `_scheduled_exit` ignores changes to the opposite side; `exit_on_none` still decides NONE,
  and news stays. Nothing else changes: an opposite signal is already `position_open` (P6), and the
  3 losses / -3R limit stays. Rejected: a separate simulate function (duplicates the loop).
- **D3, the walker (prefactor).** `_play` is replaced by `_walk`, which keeps a list of open legs,
  each with its own entry price, target, micros and reason on target, against one stop. `Leg` gains
  `micros: int = 1` and `time: int = 0`. `time` is when the leg closed: the bar epoch for an exit
  at the open, epoch + 60 for an exit inside the bar, and the last bar's epoch + 60 for data_end.
  The position's exit time is the latest leg time. Net is the sum over legs of
  `sign x (price - leg entry) x point value x micros`, less `COMMISSION x total micros x 2`.
  A new public helper `contract_reasons(trades) -> Counter` counts reasons weighted by micros, and
  `trade_stats` and `_part_b_case` use it. The base, variant and hold results stay byte-identical.
  Rejected: a second walker for adds (two copies of the exit logic).
- **D4, which signal is an add.** While a position is open (`fill_time < trades[-1].exit_time`), a
  signal that passes the permission check is tried as an add only when `adds=True`; otherwise it is
  `position_open` as today. Checks in this order, first failure wins:
  1. opposite side to the position: `position_open` (P10);
  2. its run is already in the position (compare `run.generated_at` with every run that opened or
     added to the position): `same_run`;
  3. the position already has 3 entries: `add_cap`;
  4. its fill bar is not after the latest entry's fill bar, or `fill_start >= trades[-1].exit_time`:
     `position_open`;
  5. news window at `fill_start`: `news`;
  6. no ATR: `no_atr`.
  The rearm rule and the daily limit are not applied to an add (P7, P8): the rearm rule applies to
  each new position, which is what "as it applies" in the ruling reads as. Rejected: applying them
  (P8 makes the rearm refuse every add; P7 makes the limit read the future).
- **D5, add size and split.** `add_micros = max(1, floor(CONTRACTS x D_first / D_add + 1e-9))`,
  where `D_first` is the first entry's stop distance and `D_add` is the add's own
  `max(1.5 x ATR, 8 ticks)`. So the add's loss to the new shared stop is at most about 1R of the
  first entry, rounded down, and at least 1 micro. The TP1 leg takes `ceil(n / 2)` micros and the
  TP2 leg `floor(n / 2)`; a 1-micro add has a TP1 leg only; 3 micros split 2 and 1. No cap (P14).
  Rejected: rounding to nearest (it would let an add risk more than 1R).
- **D6, the shared stop.** When an add fills (at its fill bar's open, entry = open + sign x tick),
  the stop of every open leg moves to `add entry - sign x D_add`, looser or tighter, a breakeven
  stop included. TP1 and TP2 of each entry stay its own (`entry + sign x 2 ATR` and `3 ATR`, with
  that entry's ATR).
- **D7, breakeven with a shared stop.** Breakeven is per entry. An entry is armed at the end of the
  bar in which its own TP1 leg filled. Every add disarms every entry, and a disarmed entry does not
  re-arm; an entry whose TP1 fills after the add arms as usual. A leg's effective stop is its
  entry's price when that entry is armed and the price is at least as tight as the shared stop
  (LONG: entry >= shared stop), with reason `breakeven`; otherwise the shared stop, with reason
  `stop`. Rationale: the ruling says every open contract moves to the new stop, breakeven included,
  so an add cancels breakeven; a later TP1 earns it back only where it is tighter. Rejected: keeping
  breakeven through an add (contradicts the ruling).
- **D8, order inside one bar** (all cases): (a) the scheduled exit at the open closes every open
  leg at `open - sign x tick`; (b) a leg whose effective stop the open has passed closes at
  `open - sign x tick`; (c) an add fills at the open and moves the stop (D6, D7); (d) a leg whose
  effective stop the bar reaches closes at `stop - sign x tick`, stops before targets; (e) targets
  fill at their price; (f) breakeven arming (D7). For the $400 flatten bar see D10. For one entry
  this is exactly the order of `_play` (`scripts/bias_backtest.py:470-488`).
- **D8a, R and the limits for a multi-entry position.** One position is one trade:
  `r = net / (D_first x point value x 2)`, net over every leg of every entry. The loss count and
  -3R count it once. `tp1_hit`, `tp2_hit` and `floor_bound` describe the first entry; the exit
  reason rows count contracts over all legs (D3). The scheduled exit is computed once, from the
  first fill (P9). On an applied add, `prior` keeps its episode and takes the new exit time.
- **D9, the $400 architecture: an exact fixed point, not a joint loop.** Products interact only
  through the account rule, and its only effect is a blackout per session: from the touch minute,
  flatten and take no entry until the next session. Given the blackouts, the products are
  independent. `simulate_account` starts with no blackouts, runs the three products, computes the
  touches with `account_touches`, adds the earliest session whose touch is not yet a blackout, and
  repeats until every touch is a blackout. Why exact: a touch in session D depends only on
  blackouts before D (they are final when D is added, because sessions are added in increasing
  order), and adding D's blackout changes nothing before D's touch minute, and at that minute the
  flatten only makes the mark worse, so D's touch stays put. Rejected: cutting a merged no-limit run
  at the touches (P15, P16); a full joint event loop over three products (a rewrite of `simulate`
  for the same answer).
- **D10, the $400 touch and flatten.**
  - Session P&L at minute m in session D is account equity at m, valued at the worst price, less
    account equity just before D's first minute, valued at the close. So a position carried into D
    counts only what it lost in D, and commission is charged in full at the fill.
  - Worst value of an open leg in the bar starting at m: the bar's low (LONG) or high (SHORT). A leg
    counts at its own price if it closed at or before m (`time <= m`), or if it closed inside this
    bar on a stop, breakeven or account_limit (`time == m + 60`); a target filled inside the touch
    bar counts at the extreme. Every open leg in every product is taken at its extreme in the same
    minute. This is conservative and stated in the report.
  - The touch is the first minute of D (any product's bar) where session P&L <= -400.
  - Flatten: a position whose fill bar epoch is at or before a blackout minute is flattened in its
    first bar with epoch >= that minute. In that bar: (a) and (b) of D8, then (d), then every leg
    still open closes at the bar's low - tick (LONG) or high + tick (SHORT), reason
    `account_limit`, time epoch + 60. No target fills in that bar.
  - Entries: a new entry with `fill_start > blackout[session]` is skipped as `account_limit`. One
    filling exactly on the touch minute is taken and flattened in its fill bar, because its own
    mark was part of the touch.
  - Rejected readings: realized P&L only (the ruling says closed plus open); P&L of trades by fill
    session (misses a carried position's loss); the bar close as touch price (not conservative).
- **D11, report.** `Analysis` gains `hold`, `adds`, `day_limit` (each `dict[str, Simulation]`) and
  `touches: dict[date, int]`, in that order after `variant`. `render` appends three
  `_part_b_case` sections after the variant: "hold through the flip (flip exit off)", "add-ons (up
  to 2 adds, shared stop)", and "$400 account day limit (replaces 3 losses / -3R)". The add-on
  section adds one table per product: positions, positions with 1 add, with 2 adds, and add counts
  by micros. The $400 section adds one line: touched sessions out of all sessions, and the list of
  touched session dates. No test asserts the rendered text.
- **D12, records.** The parent CONTRACT gets the AMENDED line below, with the Dnnn the caller
  allocates; the draft row is below too. This changes a research script only, so the Dnnn is for
  the record of what the study measures, not a system behaviour change; nothing deploys.

## Steps

Files: `scripts/bias_backtest.py` (the engine) and `tests/scripts/test_bias_backtest.py` (its
tests), nothing else. Tests use the file's own builders (`tape`, `bucket`, `flat_buckets`,
`with_bar`, `run`, `cycle_tape`, `T0`, `B`, `GREENS`) and call `S.simulate(...)` directly with the
new keywords; do not change the `sim` helper. All tests are small (no DB, no sleep). Assert through
returned trades, skips and dicts, never on `render` text and never on a `_private` attribute.
Prices are ES (tick 0.25, $5 a point) unless a test says GC (tick 0.1, $10 a point).
`L(t)` below means `[(leg.reason, leg.price) for leg in t.legs]`; `A(t, k)` means the same over
`t.adds[k].legs`. Compare prices with `pytest.approx`.

Gates for the implementer, after every step:
- `PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py -q` (baseline 57 passed;
  the expected count is given per step).
- `python -m ruff check --no-cache scripts/bias_backtest.py tests/scripts/test_bias_backtest.py`
  (expect `All checks passed!`).
- From step 2 on, the fingerprint (read-only, about 3 s), where `SP` is
  `C:/Users/TATEND~1/AppData/Local/Temp/claude/C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal/44364e19-e80a-4699-8b9c-3ea701a103a3/scratchpad`:
  `PYTHONPATH=src python "$SP/studies_fingerprint.py" scripts/bias_backtest.py "$SP/studies_data.pkl"`.
  It must print the base and variant sha256 of P2 and P3. Paste its output in the step report.

Gates for the caller, at the end: `PYTHONPATH=src python -m pytest tests -q`,
`python -m ruff check --no-cache src scripts tests`, `python scripts/vale_changed.py`, and the live
run of `scripts/bias_backtest.py` with `--runs D:/booksmart-data/research/bias_replay_2026-10-19.jsonl`.

### Step 1, red: pin the hold case

Add three tests:
1. `test_with_the_flip_exit_off_an_opposite_run_neither_exits_nor_enters`. Tape:
   `tape(greens=GREENS, tail=0) + flat_buckets(T0 + 600, 2, 101.0) + bucket(T0 + 1200, 101.0, 100.5)
   + bucket(T0 + 1500, 100.5, 100.0) + flat_buckets(T0 + 1800, 8, 100.0)`; runs
   `[run(T0 + 600), run(T0 + 1230, as_of=T0 + 1200, perm="SHORT")]`. With `exit_on_flip=False`:
   one trade, LONG, `L == [("data_end", 100.0)] * 2`, `exit_time == T0 + 4200`, `net == -14.5`,
   `skips["position_open"] == 1`. In the same test, the default call gives the LONG trade exiting
   `("flip", 100.75)` at `T0 + 1260` with net -7.0 and a SHORT trade filled at `T0 + 1800` at entry
   99.75 (P12), so the test shows the keyword is what changed the result.
2. `test_with_the_flip_exit_off_the_news_exit_still_fires`: `[run(T0 + 600)]`, `tape()`, events
   `[T0 + 1500]`, `exit_on_flip=False`: `L == [("news", 100.75)] * 2`, `exit_time == T0 + 1200`.
3. `test_analyse_carries_the_hold_case`: `S.analyse(S.Data(runs={"ES": runs}, bars={"ES": bars},
   events=[]))` on the tape and runs of test 1: `analysis.hold["ES"].trades[0].legs[0].reason ==
   "data_end"` and `analysis.base["ES"].trades[0].legs[0].reason == "flip"`.

Must fail with `TypeError: simulate() got an unexpected keyword argument 'exit_on_flip'` (tests 1
and 2) and `AttributeError: 'Analysis' object has no attribute 'hold'` (test 3).
-> verify: pytest prints `3 failed, 57 passed`. Commit only the test file:
`test(bias): pin the hold-through-the-flip case`.

### Step 2, green: the hold case

`scripts/bias_backtest.py`:
- `_scheduled_exit` gains a parameter `exit_on_flip: bool`; the timeline condition becomes "an
  opposite change when `exit_on_flip`, or a NONE change when `exit_on_none`" (D2).
- `simulate` gains the keyword `exit_on_flip: bool = True` and passes it.
- `Analysis` gains `hold: dict[str, Simulation]`; `analyse` fills it with
  `simulate(p, runs, bars, data.events, exit_on_flip=False)`; `render` appends
  `_part_b_case("hold through the flip (flip exit off)", analysis.hold, n_perm, discovery_last)`
  after the variant; update `render`'s docstring to say Part B has more than two cases.
-> verify: `60 passed`; ruff clean; the fingerprint prints base and variant hashes of P2 and P3 and
a hold line with `trades 347, total R 11.02` (P4). Record the hold sha256 it prints in the step
report: steps 3, 5 and 7 must reproduce it. Commit: `feat(bias): add the hold-through-the-flip case`.

### Step 3, prefactor: walk positions leg by leg

Touch no test file. In `scripts/bias_backtest.py`:
- `Leg` gains `micros: int = 1` and `time: int = 0` (after `reason`).
- Replace `_play` with `_walk` (D3, D8): the same inputs and return shape as `_play` for one entry,
  but it keeps a list of open legs, each with entry price, target price, micros (1 each), and the
  reason it gets on its target (`tp1`, `tp2`), and it sets each closed `Leg`'s `time` (D3). Delete
  `_play`.
- In `simulate`, net is the sum over legs of `sign x (leg price - entry) x point_value x
  leg.micros`, less `COMMISSION x (sum of leg micros) x 2`.
- Add `contract_reasons(trades: list[Trade]) -> Counter`: reason counts weighted by `leg.micros`.
  Use it in `trade_stats` (the `reasons` field) and in `_part_b_case` (the reason table and its
  column set).
-> verify: `60 passed` with no test edited; ruff clean; the fingerprint prints exactly the step 2
lines for base, variant and hold. If any test needs an edit, stop: the prefactor changed behaviour.
Commit: `refactor(bias): walk positions leg by leg`.

### Step 4, red: pin the add-on case

Every tape starts `tape(greens=GREENS, tail=0)` and uses `[run(T0 + 600), run(G, as_of=AS)]`. The
base-case side of each is measured (P12); the add-case side is computed by hand from D4 to D8a.
Add these tests, each calling `S.simulate("ES", runs, bars, [], adds=True)`:
1. `test_an_add_on_another_run_moves_every_stop_to_the_new_entrys_stop` (tape A). Tape: base +
   `flat_buckets(T0 + 600, 4, 101.0) + bucket(T0 + 1800, 101.0, 101.5) + bucket(T0 + 2100, 101.5,
   102.0) + flat_buckets(T0 + 2400, 2, 102.0) + bucket(T0 + 3000, 102.0, 101.5) + bucket(T0 + 3300,
   101.5, 102.0) + bucket(T0 + 3600, 102.0, 102.5) + flat_buckets(T0 + 3900, 6, 102.5)`, then
   `with_bar(..., T0 + 2700, 102.0, 102.0, 99.0, 99.5)`; second run `run(T0 + 1830, as_of=T0 +
   1800)`. Expect: 2 trades. Trade 0: `entries == 2`, `micros == 4`, `adds[0].entry == 102.25`,
   `L == [("stop", 99.0)] * 2`, `A(t, 0) == [("stop", 99.0)] * 2`, `exit_time == T0 + 2760`,
   `net == -59.0`, `r == approx(-59.0 / 30)`. Trade 1 fills at `T0 + 3900`. Also, with
   `adds=False` on the same tape: 1 trade, `L == [("data_end", 102.5)] * 2`, `entries == 1`,
   `micros == 2`.
2. `test_a_one_micro_add_has_a_tp1_leg_only_and_its_looser_stop_holds` (tape B). Base +
   `flat_buckets(T0 + 600, 5, 101.0, rng=4.0) + bucket(T0 + 2100, 101.0, 101.5, rng=4.0) +
   bucket(T0 + 2400, 101.5, 102.0, rng=4.0) + flat_buckets(T0 + 2700, 8, 102.0)`, then
   `with_bar` at `T0 + 3000` `(102.0, 102.0, 98.0, 98.5)` and at `T0 + 3300` `(102.0, 102.0, 97.5,
   98.0)`; second run `run(T0 + 2430, as_of=T0 + 2400)`. Expect one trade: `len(adds[0].legs) == 1`,
   `adds[0].legs[0].micros == 1`, `L == [("stop", 97.5)] * 2`, `A(t, 0) == [("stop", 97.5)]`,
   `exit_time == T0 + 3360`, `net == -64.25`, `micros == 3`. (Base: stop at 98.0 at `T0 + 3060`.)
3. `test_a_floor_bound_add_takes_three_micros_split_two_and_one_with_its_own_breakeven` (tape C).
   Base + `flat_buckets(T0 + 600, 5, 101.0, rng=0.5) + bucket(T0 + 2100, 101.0, 101.25, rng=0.5) +
   bucket(T0 + 2400, 101.25, 101.5, rng=0.5) + flat_buckets(T0 + 2700, 8, 101.5, rng=0.5)`, then
   `with_bar` at `T0 + 3000` `(101.5, 104.5, 101.5, 101.5)` and at `T0 + 3300` `(99.0, 99.0, 98.5,
   98.5)`; second run `run(T0 + 2430, as_of=T0 + 2400)`. Expect: `adds[0].floor_bound is True`,
   `adds[0].stop_distance == 2.0`, `[(l.reason, l.price, l.micros) for l in adds[0].legs] ==
   [("tp1", 104.25, 2), ("breakeven", 101.25, 1)]`, `L == [("stop", 98.75)] * 2`,
   `exit_time == T0 + 3300`, `net == -7.5`, `r == -0.25`, `micros == 5`.
4. `test_an_add_moves_an_armed_breakeven_to_the_looser_shared_stop` (tape D). Base +
   `flat_buckets(T0 + 600, 1, 101.0) + bucket(T0 + 900, 101.0, 102.5) + flat_buckets(T0 + 1200, 1,
   102.5) + bucket(T0 + 1500, 102.5, 103.0) + bucket(T0 + 1800, 103.0, 103.5) + flat_buckets(T0 +
   2100, 8, 103.5)`, then `with_bar` at `T0 + 1320` `(102.5, 107.0, 101.5, 102.5)`, at `T0 + 2400`
   `(103.5, 103.5, 101.0, 101.5)` and at `T0 + 2700` `(103.5, 103.5, 100.0, 100.5)`; second run
   `run(T0 + 1830, as_of=T0 + 1800)`. Expect: `L == [("tp1", 105.25), ("stop", 100.125)]`,
   `A(t, 0) == [("stop", 100.125)]`, `exit_time == T0 + 2760`, `net == -6.75`, `r == -0.225`.
   (Base: `[("tp1", 105.25), ("breakeven", 101.0)]` at `T0 + 2460`, net 16.75.)
5. `test_breakeven_armed_after_an_add_stays_on_a_tighter_shared_stop` (tape E). Base +
   `flat_buckets(T0 + 600, 1, 101.0) + bucket(T0 + 900, 101.0, 102.5) + flat_buckets(T0 + 1200, 1,
   102.5) + bucket(T0 + 1500, 102.5, 103.75) + flat_buckets(T0 + 1800, 1, 103.75) + bucket(T0 +
   2100, 103.75, 104.0) + bucket(T0 + 2400, 104.0, 104.25) + flat_buckets(T0 + 2700, 8, 104.25)`,
   then `with_bar` at `T0 + 3000` `(104.25, 104.25, 101.4, 101.6)`; second run `run(T0 + 2430,
   as_of=T0 + 2400)`. Expect: `L == [("tp1", 105.25), ("stop", 101.25)]`, `A(t, 0) == [("stop",
   101.25)] * 2`, `exit_time == T0 + 3060`, `net == -16.5`, `r == -0.55`. The second leg's reason
   is the point: `stop`, not `breakeven`. (Base: `[("tp1", 105.25), ("data_end", 104.25)]`, net
   33.0.)
6. `test_at_most_two_adds_per_position`. Base + `flat_buckets(T0 + 600, 1, 101.0) + bucket(T0 +
   900, 101.0, 101.5) + bucket(T0 + 1200, 101.5, 102.0) + flat_buckets(T0 + 1500, 1, 102.0) +
   bucket(T0 + 1800, 102.0, 102.5) + bucket(T0 + 2100, 102.5, 103.0) + flat_buckets(T0 + 2400, 1,
   103.0) + bucket(T0 + 2700, 103.0, 103.5) + bucket(T0 + 3000, 103.5, 104.0) + flat_buckets(T0 +
   3300, 6, 104.0)`; runs `[run(T0 + 600), run(T0 + 930, as_of=T0 + 900), run(T0 + 1830, as_of=T0
   + 1800), run(T0 + 2730, as_of=T0 + 2700)]`. Expect: one trade, `entries == 3`,
   `skips["add_cap"] == 1`. (Base: one trade, `position_open` 3.)
7. `test_a_second_signal_from_the_same_run_is_not_an_add`: `tape(greens=((100.0, 100.5), (100.5,
   101.0), (101.0, 101.5), (101.5, 102.0)))`, `[run(T0 + 600)]`. Expect `entries == 1`,
   `skips["same_run"] == 2`, no `position_open` key. (Base: `position_open` 2.)
8. `test_analyse_carries_the_add_on_case`: `S.analyse` on tape A and its runs:
   `analysis.adds["ES"].trades[0].entries == 2` and `analysis.base["ES"].trades[0].entries == 1`.

Must fail with `TypeError: simulate() got an unexpected keyword argument 'adds'` (1 to 7) and
`AttributeError: 'Analysis' object has no attribute 'adds'` (8).
-> verify: `8 failed, 60 passed`. Commit only the test file: `test(bias): pin the add-on case`.

### Step 5, green: the add-on case

`scripts/bias_backtest.py`:
- Constant `MAX_ENTRIES = 3`.
- New frozen dataclass `Add(fill_time: int, entry: float, stop_distance: float, atr: float,
  floor_bound: bool, legs: tuple[Leg, ...])`, defined before `Trade`.
- `Trade` gains `adds: tuple[Add, ...] = ()` (last field) and properties `all_legs` (`legs` then
  each add's legs), `entries` (`1 + len(adds)`) and `micros` (sum of `micros` over `all_legs`).
  `contract_reasons` counts over `all_legs`.
- `_walk` takes the first entry plus a list of adds, each given as its fill bar index, ATR, stop
  distance and micros; it applies D6, D7 and D8 and returns, per entry, the entry price and its
  legs, plus the exit time and data_end.
- `simulate` gains `adds: bool = False`. In the `position_open` branch, when `adds` is on, apply D4
  in its order with skip keys `position_open`, `same_run`, `add_cap`, `news`, `no_atr`. For a
  candidate that passes: size it (D5), re-walk the position from the first fill with every entry,
  keeping the scheduled exit computed at the first fill, rebuild the `Trade` (net and r per D8a)
  and replace `trades[-1]`; set `prior = (prior[0], new exit_time)`; add the run to the position's
  run list. A new position starts a fresh run list.
- `Analysis` gains `adds`; `analyse` fills it with `simulate(..., adds=True)`; `render` appends
  `_part_b_case("add-ons (up to 2 adds, shared stop)", ...)` and the add table of D11.
-> verify: `68 passed`; ruff clean; the fingerprint prints the step 2 lines unchanged. Commit:
`feat(bias): add the add-on case`.

### Step 6, red: pin the $400 account day limit

Use `T1 = int(datetime(2026, 10, 14, 21, 0, tzinfo=timezone.utc).timestamp())` for tests 7 and 8;
`T0 + 600` and `T1 + 600` are in session 2026-10-14, `T1 + 3600` is in session 2026-10-15. For
the hand-built trades use `S.Trade(...)` with keyword arguments and `S.Leg(price, reason,
time=...)`, `S.Simulation(trades, Counter())`, and bars built with the file's `_bar`.
1. `test_a_blackout_flattens_open_legs_at_the_bars_adverse_extreme`: `[run(T0 + 600)]`,
   `with_bar(tape(), T0 + 1200, 101.0, 101.5, 100.0, 100.5)`, `S.simulate("ES", runs, bars, [],
   daily_limit=False, blackouts={date(2026, 10, 14): T0 + 1200})`: `L == [("account_limit",
   99.75)] * 2`, `exit_time == T0 + 1260`, `net == -17.0`. (Base: data_end 101.0 at `T0 + 3600`.)
2. `test_no_entry_after_the_touch_in_the_same_session`: same, blackout `T0 + 300`: no trades,
   `skips["account_limit"] == 1`.
3. `test_an_entry_on_the_touch_minute_is_flattened_in_its_fill_bar`: same, blackout `T0 + 600`:
   `L == [("account_limit", 100.75)] * 2`, `exit_time == T0 + 660`.
4. `test_daily_limit_off_drops_three_losses_and_minus_three_r`: `cycle_tape(T0, ["news"] * 4)`,
   `[run(T0 + 600)]`, its events, `daily_limit=False`: 4 trades and no `daily_limit` key in skips.
   (Base: 3 trades, `daily_limit` 1.)
5. `test_the_account_touch_sums_products_in_the_same_minute`: GC trade LONG, entry 2000.0, fill
   `T0`, legs `S.Leg(2000.0, "news", time=T0 + 240)` twice, `exit_time = T0 + 240`, net -2.0; GC
   bars at `T0` (2000, 2000, 2000, 2000), `T0 + 60` (2000, 2000, 1990, 1995), `T0 + 120` (1995,
   1995, 1987.5, 1990), `T0 + 180` (1990, 2000, 1990, 2000), `T0 + 240` (2000, 2000, 2000, 2000).
   ES trade LONG, entry 6000.0, fill `T0`, legs `S.Leg(6000.0, "news", time=T0 + 240)` twice,
   net -2.0; ES bars at the same minutes with lows 6000, 5985, 5984, 6000, 6000 (open, high and
   close 6000). Worst marks: GC -202 then -252, ES -152 then -162, so the sum is -354 then -414.
   Expect `S.account_touches({"GC": gc_sim, "ES": es_sim}, {"GC": gc_bars, "ES": es_bars}) ==
   {date(2026, 10, 14): T0 + 120}`; GC alone and ES alone each return `{}`.
6. `test_a_carried_position_counts_only_its_loss_since_the_session_start`: `S0 = T1 + 3600`
   (session 2026-10-15 starts). GC trade LONG, entry 2000.0, fill `S0 - 600`; GC bars every minute
   from `S0 - 600` to `S0 - 120` at 2000 (flat), `S0 - 60` (2000, 2000, 1985, 1985), `S0` (1985,
   1985, 1978, 1980), `S0 + 60` (1980, 1980, 1965, 1970), `S0 + 120` (1970, 1970, 1970, 1970); legs
   `S.Leg(1970.0, "news", time=S0 + 120)` twice, `exit_time = S0 + 120`. Baseline is the close mark
   at `S0 - 60`, -302; at `S0` the session P&L is -442 + 302 = -140; at `S0 + 60` it is -702 + 302
   = -400. Expect `{date(2026, 10, 15): S0 + 60}` (a reading from zero would touch at `S0`, and
   session 2026-10-14 never touches).
7. `test_a_target_filled_in_the_touch_bar_counts_at_the_extreme`: GC trade LONG, entry 2000.0,
   fill `T1`; bars `T1` (2000, 2000, 2000, 2000), `T1 + 60` (2000, 2010, 1980, 2005), `T1 + 120`
   (2005, 2005, 2005, 2005); legs `S.Leg(2010.0, "tp1", time=T1 + 120)` and
   `S.Leg(2005.0, "news", time=T1 + 120)`, `exit_time = T1 + 120`. At `T1 + 60` both legs mark at
   1980: -402. Expect `{date(2026, 10, 14): T1 + 60}` (at the target price it would be -102).
8. `test_simulate_account_flattens_every_product_and_resumes_next_session`. GC bars:
   `tape(rng=10.0, greens=((100.0, 101.0), (101.0, 102.0)), tail=30, start=T1)` with
   `with_bar(..., T1 + 1200, 102.0, 102.0, 85.0, 86.0)`; GC runs `[run(T1 + 600, as_of=T1)]`. ES
   bars: `tape(rng=10.0, greens=((100.0, 101.0), (101.0, 102.0)), tail=0, start=T1) +
   flat_buckets(T1 + 600, 3, 102.0, rng=10.0) + bucket(T1 + 1500, 102.0, 101.0, rng=10.0) +
   bucket(T1 + 1800, 101.0, 102.0, rng=10.0) + bucket(T1 + 2100, 102.0, 103.0, rng=10.0) +
   flat_buckets(T1 + 2400, 4, 103.0, rng=10.0) + bucket(T1 + 3600, 103.0, 104.0, rng=10.0) +
   bucket(T1 + 3900, 104.0, 105.0, rng=10.0) + flat_buckets(T1 + 4200, 6, 105.0, rng=10.0)` with
   `with_bar(..., T1 + 1200, 102.0, 102.0, 92.0, 93.0)`; ES runs `[run(T1 + 600, as_of=T1),
   run(T1 + 3630, as_of=T1 + 3600)]`. Call `sims, touches = S.simulate_account({"GC": gc_runs,
   "ES": es_runs}, {"GC": gc_bars, "ES": es_bars}, [])`. Expect: `touches == {date(2026, 10, 14):
   T1 + 1200}` (GC -304 closed on its stop plus ES -104.5 at its low: -408.5); GC trade 0
   `L == [("stop", 87.0)] * 2`; ES trade 0 `L == [("account_limit", 91.75)] * 2`, `exit_time ==
   T1 + 1260`, `net == -107.0`; ES `skips["account_limit"] == 1`; ES trade 1 `fill_time == T1 +
   4200` and `session == date(2026, 10, 15)`; `S.account_touches(sims, {"GC": gc_bars, "ES":
   es_bars}) == touches`. Then `S.analyse(S.Data(runs=..., bars=..., events=[]))` on the same input:
   `analysis.touches == touches` and `analysis.day_limit["ES"].trades[0].legs[0].reason ==
   "account_limit"`. (Base: ES holds to data_end at 105.0 with `position_open` 2; do not assert
   trade 1's geometry, its ATR is not 10.)

Must fail with `TypeError` on `daily_limit` / `blackouts` (1 to 4) and `AttributeError: module
'bias_backtest' has no attribute 'account_touches'` or `'simulate_account'` (5 to 8).
-> verify: `8 failed, 68 passed`. Commit only the test file:
`test(bias): pin the $400 account day limit`.

### Step 7, green: the $400 account day limit

`scripts/bias_backtest.py`:
- Constant `DAY_LIMIT_USD = 400.0`.
- `simulate` gains `daily_limit: bool = True` (False skips the 3 losses / -3R check) and
  `blackouts: dict[date, int] | None = None`. After the daily-limit check, a new entry whose
  `fill_start > blackouts[session]` is skipped as `account_limit`. Each new position gets
  `flatten_at = min(v for v in blackouts.values() if v >= fill_start)`, or None.
- `_walk` gains `flatten_at: int | None = None` and applies D10's flatten bar.
- `account_touches(sims: dict[str, Simulation], bars: dict[str, list[Bar]]) -> dict[date, int]`
  (D10). One way to do it in one pass: give each trade, at each of its product's bars from its fill
  bar up to but not including `exit_time`, a worst value and a close value (both net of the full
  commission), and at `exit_time` the value `net` for both; process every update in time order,
  keeping a running worst sum and close sum over all trades. At the first bar minute of each
  session, take the baseline as the close sum before that minute's updates. After applying all
  updates at a bar minute m, if the worst sum less the baseline is `<= -DAY_LIMIT_USD` and the
  session has no touch yet, record m. The $400 case has no adds, so it reads `t.entry` and
  `t.legs`.
- `simulate_account(runs: dict[str, list[Run]], bars: dict[str, list[Bar]], events: list[float])
  -> tuple[dict[str, Simulation], dict[date, int]]`: the fixed point of D9, each product run with
  `daily_limit=False, blackouts=blackouts`.
- `Analysis` gains `day_limit` and `touches`; `analyse` fills them from `simulate_account` over its
  products; `render` appends `_part_b_case("$400 account day limit (replaces 3 losses / -3R)",
  ...)` and the touched-sessions line of D11.
-> verify: `76 passed`; ruff clean; the fingerprint prints the step 2 lines unchanged. Commit:
`feat(bias): add the $400 account day limit`.

## Risks and escalation

- **High-risk surface: none.** This is a read-only research script under `scripts/`; it touches
  no live trading or emission path, no schema, no production data. It runs without a go once
  planned (AGENTS.md, narrowed hold of 2026-09-23). No mutation routine is required; the committed
  red-then-green pair is the bar.
- **The fingerprint tool and its pickle live in the session scratchpad** and vanish with it. If
  they are gone, the fallback is the caller's live run: its base and variant sections must read
  353 trades / total R 27.10 / total $3,327 and 337 / -12.68 (P2, P3), and its hold section 347 /
  11.02 (P4). Stop and report if either differs.
- **Stop and report, do not improvise,** if: a step's red tests fail for a reason other than the
  one named; the prefactor needs any test edit; the fingerprint hashes move at steps 3, 5 or 7; a
  hand-computed add-case or $400 value in Steps disagrees with the engine after green (report the
  tape, the expected and the actual: the plan's arithmetic may be the wrong side, and the caller
  decides).
- **Runtime of the $400 case.** P18 and P19 bound the passes and the per-pass `simulate` cost, but
  `account_touches` has no measured cost. If the caller's live run takes over 10 minutes, stop and
  report the time per pass rather than optimising inside this task.
- **Conservatism is stated, not hidden.** The touch uses every open leg's extreme in the same
  minute and charges full commission at the fill, so the $400 case flattens at least as often as a
  real account would. The report section says so in one line.

## Export fields

The dashboard export (`<scratchpad>/biasdash/export.py`, not in this repo and not edited by this
plan) iterates `an.base` and `an.variant`. After step 7 the engine exposes:
- `an.hold`, `an.adds`, `an.day_limit`: each `dict[str, Simulation]`, read exactly like `an.base`
  (`sim.trades`, and per trade `product, side, fill_time, exit_time, session, net, r,
  legs[0].reason, legs[1].reason`). `legs` is always the first entry's two legs.
- `t.entries` and `t.micros` on every trade of every case (base: 1 and 2).
- `an.touches: dict[date, int]`: session to touch minute (epoch seconds, UTC) for the $400 case.
- New exit reason values: `account_limit` (the $400 flatten). Exit reasons of add legs are in
  `t.adds[k].legs`; `exit_1` and `exit_2` stay the first entry's.
- The verdict rows use `edge_verdict([t.r ...], [t.session ...], REPLAY_DISCOVERY_LAST)` per case,
  unchanged.

## Parent amendment (for the caller)

The caller allocates the Dnnn (next after D649, P24) and adds this line inside the CONTRACT block of
`tasks/bias-backtest-2026-10-19.md`, under the D649 line, in the same commit as the Dnnn row:

```text
**AMENDED:** Dnnn Part B gains three cases beside the base case, each read alone on the same edge bar and halves: hold through the flip (the flip exit off), add-ons (up to 2 adds on a different same-side run, every stop moved to the newest entry's stop, each add about 1R of the first entry), and a $400 account day limit across GC, ES and NQ that flattens and stops for the session and replaces 3 losses / -3R; the add stop move is the operator's rule and not a trailing stop, and the $400 flatten is a loss limit and not a time stop; rules and tests in `tasks/bias-backtest-studies-plan-2026-10-20.md`.
```

## Draft Dnnn row (for the caller)

```text
| **Dnnn** | ⚖️ **The 30m bias backtest gains three studies, each its own case beside the base case: hold through the flip, add-ons, and a $400 account day limit.** 📌 2026-10-20, operator ruling (`tasks/operator-rulings.md`, 2026-10-20), sizing option 1; amends the frozen CONTRACT of `tasks/bias-backtest-2026-10-19.md`. 🔑 **Why**: the operator asked what holding through the flip, adding on later same-side runs and an account-level loss limit each do on the same replay, read on the same edge bar. ⚖️ Hold turns the flip exit off and nothing else. ⚖️ Add-ons: at most 2 adds on a different same-side run; every open contract's stop moves to the newest entry's stop, breakeven included; each entry keeps its TP1/TP2; add size floor(2 x first stop / add stop), at least 1; one position counts as one trade, R in the first entry's R. ⚖️ $400: account-wide, closed plus open from session start, touch at every open leg's adverse extreme, flatten at the extreme less a tick, no entry until the next CME session; found by a fixed point over sessions, exact given that products interact only through the limit. ⚖️ **REJECTED**: stacking the studies; DE-82's other sizing options; cutting a merged no-limit run at the touches; a joint event loop. | 📏 **Measured** before the change: hold prototype 347 trades, total R 11.02 (base 353, 27.10); 150 potential adds on base positions, sizes 1 micro 58, 2 micros 86, 3 micros 6; closed trades alone reach -$400 in 15 of 23 sessions with no daily limit. Results: from the caller's live run. | **Research script only**, nothing deploys. Plan and tests: `tasks/bias-backtest-studies-plan-2026-10-20.md`. |
```

## Working notes

Established (at main 43f4144a unless stated):
- Baseline: `PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py -q` = 57 passed in 0.46s;
  `python -m ruff check --no-cache scripts/bias_backtest.py tests/scripts/test_bias_backtest.py` = All checks passed (2026-10-20).
- Engine is 1,114 lines, tests 663 lines (`wc -l`).
- One position at a time per product: `simulate` skips with `position_open` when
  `fill_time < trades[-1].exit_time` (`scripts/bias_backtest.py:540-542`).
- The flip exit is scheduled once, at fill, by `_scheduled_exit` (`:422-441`): the first timeline
  change after the fill to the opposite side (or NONE in the variant), and the first news event
  whose guard start is after the fill bar; the earlier of the two wins.
- `_play` (`:444-490`) walks 1m bars for one entry with two legs; order in a bar: scheduled exit at
  open, gap beyond stop at open, stop touch (stop first, conservative), then targets; the BE move
  after TP1 takes effect from the next bar (`:487-488`).
- Daily limit (`:548-552`): per product per session, 3 losing trades or summed R <= -3, checked at
  each candidate fill.
- R = net / (stop_distance x point value x 2) (`:580`).
- The rearm rule (`_rearmed`, `:493-508`) keys on `prior = (episode at fill, exit_time)` (`:585`).
- `candidate_signals` (`:389-406`) attaches the EARLIEST matching run (`first = min(matches, ...)`)
  whose horizon/expiry window contains the pair.
- The dashboard export is `<session scratchpad>/biasdash/export.py` (session 44364e19): it calls
  `read_runs`, `load`, `analyse`, then iterates `an.base` / `an.variant` -> `sim.trades` and reads
  `t.side, t.fill_time, t.exit_time, t.session, t.net, t.r, t.legs[0].reason, t.legs[1].reason`,
  plus `edge_verdict(..., REPLAY_DISCOVERY_LAST)` for the verdict rows. So a new case is exported
  if `Analysis` carries it as `dict[str, Simulation]` and its `Trade` keeps those fields.
- Phase 0 record search: `tasks/lessons.md` has no hit for backtest / day limit / add-on (the file
  is searchable: 10,817 lines, hits on "signal"); `tasks/` hits for "$400" / "hold through" are only
  this plan, the parent plan and the ruling (two unrelated hits on "$400": a data-vendor price and a
  VEX figure). No prior claim competes.

Design directions under consideration (not yet decided):
- $400: an exact joint simulation is reachable without a joint loop: products interact ONLY through
  the account rule, whose only effect is a blackout [touch, session end) per session (flatten, no
  entries). Given the blackouts, the products are independent. Find blackouts chronologically: run
  the three products with the blackouts found so far, merge, take the EARLIEST session with an
  un-blacked touch, add it, repeat. A touch in session D depends only on blackouts before D, which
  are final by induction. Needs measurements: simulate runtime per product, touches per run, and how
  many trades cross a session boundary (accounting of carried positions).
- Add-ons: one position walker for every case (replace `_play`), so the exit logic exists once.

Measured 2026-10-20 ~07:05Z with two scratchpad probes (`studies_probe_load.py` pickles the input
once; `studies_probe_measure.py` measures; both read-only, session scratchpad 44364e19):
- Input: replay file 2,852 lines, 0 dropped; runs GC 964, ES 944, NQ 944; bars GC 29,511, ES 29,226,
  NQ 29,225; 22 events; last bar 2026-10-20T07:02Z (bars keep growing; runs end 10-19).
- The current engine on that input reproduces the results file's base exactly: 353 trades, total R
  27.10, total $3,327, 0 data_end; variant 337 trades, total R -12.68.
- Runtime: three `simulate` calls (one per product) take 0.72 to 0.78 s.
- No 3-loss / -3R limit (monkeypatched `MAX_LOSSES`, `R_FLOOR`): 900 trades (GC 326, ES 267, NQ 307),
  total -$5,344; 19 of 900 trades fill in one session and exit in another (base: 1 of 353).
- Closed-trade-only account P&L in that no-limit run reaches -$400 in 15 of 23 exit-sessions (a
  lower bound on touches; marks only add loss). So the $400 rule binds in most sessions.
- Hold-through-flip prototype (`_scheduled_exit` monkeypatched to news only): 347 trades, total R
  11.02, 2 cross a session boundary, hold median 0.58 h, max 4.7 h; reasons stop 376, tp1 159,
  tp2 109, breakeven 48, news 2.
- Potential adds on the base positions (same side, a run not yet in the position, permission at
  fill, outside news, ATR present, at most 2): GC 43 of 125 positions (52 adds), ES 47 of 110 (58),
  NQ 34 of 118 (40). `2 x D_first / D_add` ranged 1.32 to 3.65, so the add size was 1 micro 58
  times, 2 micros 86 times, 3 micros 6 times. The 1-micro and 3-micro splits are real cases.
- ATR is a SIMPLE mean of true range over the newest 14 contiguous 5m buckets, `period + 1` buckets
  needed, `None` on a gap (`src/booksmart/signals/geometry.py:215-237`, `:240-264`). Not Wilder.
  So a test tape's ATR at a bar is exactly the mean TR of the 14 buckets before it.

Design taken in reasoning before the 07:10Z compaction, saved here so a resume does not re-derive it
(it moves into `## Decisions` as each section is written):
- Six steps: prefactor (one position walker replaces `_play`, single entry, no test file touched),
  then red/green for hold-through-flip, red/green for add-ons, red/green for the $400 limit. Each
  green wires its case into `Analysis`, `analyse` and `render`.
- Hold: `simulate(..., exit_on_flip=True)` keyword; off = `_scheduled_exit` ignores side changes,
  keeps news. The opposite signal is already skipped as `position_open`.
- Walker: `Leg` gains `micros: int = 1` and `time: int = 0` (fill epoch of that leg: bar epoch at
  the open, epoch + 60 inside the bar); `Trade` gains `adds: tuple[Add, ...] = ()` and properties
  `entries`, `micros`. `Add(fill_time, entry, stop_distance, atr, floor_bound, legs)`.
- Adds: `simulate(..., adds=False)`, `MAX_ENTRIES = 3`. Skip order while a position is open:
  not adds / opposite side / fill bar not after the last entry's fill bar -> `position_open`; run
  already in the position -> `same_run`; 3 entries -> `add_cap`; news -> `news`; no ATR -> `no_atr`.
  Otherwise re-walk the whole position with the candidate appended; if it was not applied (the
  position closed at or before that bar's open) skip `position_open`; else replace `trades[-1]`.
  Rearm and the daily-limit check are not applied to adds. `prior` = (episode at the latest
  entry's fill, exit).
- Add size `max(1, floor(CONTRACTS * D_first / D_add + 1e-9))`; split TP1 leg ceil(n/2), TP2 leg
  floor(n/2); a 1-micro add has a TP1 leg only.
- Shared stop: every applied add moves it to `add_entry -/+ D_add`, looser included. Breakeven per
  entry, armed the bar after its own TP1 fill; every add disarms all; a leg's effective stop is its
  entry price when armed and the entry is at least as tight as the shared stop, else the shared stop.
- Net over all legs minus `COMMISSION x total micros x 2`; R = net / (D_first x pv x 2); one position
  is one trade for the loss count and -3R.
- $400: `DAY_LIMIT_USD = 400.0`; `simulate(..., daily_limit=True, blackouts=None)`; flatten at the
  first bar with epoch >= the touch minute, legs exit at the bar's adverse extreme -/+ 1 tick, reason
  `account_limit`; `account_touches` settles the session P&L (closed net + worst open mark against a
  baseline at session start); `simulate_account` iterates to a fixed point, earliest new session per
  iteration. Rejected: truncating the merged no-limit run (19 trades cross sessions).

After the compaction (2026-10-20 ~07:15Z), re-read the engine and tests in full at 43f4144a:
- Order of checks in `simulate` (`:530-556`): no_bar, permission, position_open, re-arm (skipped
  silently, no counter), news, daily_limit, no_atr. `prior` is set after every append (`:585`), so
  while a position is open `prior` describes THAT position, whose exit is in the future. So the add
  path must not call `_rearmed` with it (it would always refuse: the scan from the add's index
  finds no bucket ending after a future exit). SUPERSEDES the summary's "prior = episode at this
  add's fill": on an applied add `prior` keeps its episode (the first entry's) and takes the new
  exit time. Reason: that is exactly the base rule applied to the position, which opens at its
  first fill; the latest-entry episode would be a new rule.
- `trade_stats.reasons` (`:736`) and `_part_b_case` (`:946-950`) count `leg.reason` per leg, one
  per contract. `test_trade_stats_count_wins_losses_drawdown_and_the_breakeven_win_rate` asserts
  `reasons == {"stop": 6, "tp1": 1, "breakeven": 1}` with `S.Leg(100.0, reason)` legs, so a
  micros-weighted count with `micros` defaulting to 1 keeps it green.
- Parent CONTRACT block: `tasks/bias-backtest-2026-10-19.md:108-137` (FROZEN 2026-10-19, one
  AMENDED line D649). Its Rules say "Products are independent" (`:141`), below the block.
- Highest decision row is D649 (`docs/work-inventory.md:597`; a grep for `**D65x`..`**D69x` found
  none). The caller allocates the next one.
- Fingerprint tool (read-only, session scratchpad): `studies_fingerprint.py <engine file> <pickle>`
  prints per case the trade count, totals, skips and a sha256 over the stable trade fields. At
  43f4144a (blob bee7c835, identical to the working tree):
  - base: trades 353, total R 27.10, total $ 3327, sha256 655d17a85a971db1a54487e876d108c87419731c28a73169137f734c331619b9
  - variant: trades 337, total R -12.68, total $ -831, sha256 e10828f1ce8327b893ed29851b744466213beed74957c6fa92460366a1977b54
  - skips base: GC daily_limit 525, news 3, no_atr 42, position_open 216; ES 458, 3, 26, 198;
    NQ 527, 4, 42, 170. No `permission` skips on the replay input.

Tape probe, 2026-10-20 ~07:30Z (`<scratchpad>/studies_tape_probe.py`, read-only, loads the test
module's builders and runs the current engine): every red-test tape in Steps gives the signals,
attached runs, ATRs (A 2.0, B 3.0, C 1.25, D 2.25, E 2.0 at the add signal) and base-case trades
and skips quoted there; the $400 integration tape gives GC stop at 87.0 (net about -304) and ES
data_end at 105.0 with `position_open` 2; ES signals 2 and 3 there have ATR 10.357, so trade 2's
geometry is not asserted. The add-case and $400-case values in Steps are hand-computed from the
Decisions and re-checked by hand at 07:40Z; no engine computes them yet.

Superseded: the "Six steps" line above (prefactor first) is replaced by seven steps with the hold
red/green first and a prefactor of the walker second, so the hold case lands before the walker
moves and the fingerprint can then pin the hold result through the prefactor.
Wrap-up: the coordinator asked at ~07:30Z to finish with what was measured; no further measurement
was run after the tape probe.

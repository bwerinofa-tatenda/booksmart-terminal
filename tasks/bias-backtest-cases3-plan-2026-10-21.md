# Plan: bias backtest cases C1 to C5 and a forward replay (2026-10-21)

```
STATUS: plan complete and frozen; implementation dispatched
LAST UPDATED: 2026-10-21 03:10Z (caller)
TOOLS: Bash answered git rev-parse HEAD with 3477ef0258d14d69261ac822585df07dbbfccf0e at 2026-10-21T00:24:53Z, and 448879c2122d1049e3024d67852c8f63e051adee at 00:47:20Z, 00:51:46Z, 00:55:03Z and 01:03:29Z
DONE: the planner wrote every section, the CONTRACT last at 01:04Z, then stopped on the account's
      session limit before closing STATUS; the caller read the plan whole and closed it.
NEXT: sonnet-implementer-high carries out tasks/bias-backtest-cases3-brief-2026-10-21.md in the
      worktree booksmart-terminal-wt-bias-cases3 (branch bias-cases3); its report is
      tasks/bias-backtest-cases3-impl-report-2026-10-21.md on that branch; check with
      git -C ../booksmart-terminal-wt-bias-cases3 log --oneline main..bias-cases3
DECIDED: inputs fixed by the brief's "Decided before the plan"; DC-1 to DC-17 below.
         Review need check (caller): no plan review and no code review. Research code under
         scripts/ with no path to the running system, and every case is pinned by red tests and
         by the reference engine's fingerprint (DC-17).
OPEN: G1 (the pre-09-21 replay) waits on the operator's yes
```

Brief: `tasks/bias-backtest-cases3-planner-brief-2026-10-21.md` (operator go of 2026-10-21,
"proceed with all steps"). Parent plan: `tasks/bias-backtest-2026-10-19.md`. Delta-plan model:
`tasks/bias-backtest-cases2-plan-2026-10-20.md`.

## CONTRACT

**FROZEN:** 2026-10-21

Deliverables:
1. `scripts/bias_backtest.py`: three new `simulate` keywords (`adds_after_tp1`,
   `structure_stop`, `no_bias`) implementing cases C2, C3 and C5 as Decisions DC-3 to DC-7 define
   them, with C4 as C2 plus C3 and C1 as the base on GC and NQ.
2. `scripts/bias_backtest.py`: `Analysis.cases` (C1 to C5 on the in-sample runs) and
   `Analysis.forward` (C1 to C5 on a second replay file given with `--forward-runs`); both on GC
   and NQ only; plus `portfolio_stats`, `beats` and `confirms`, and a Part C in the report (DC-8 to
   DC-11).
3. `scripts/bias_replay.py`: `--newest`, `--oldest` and `--products` arguments with today's
   defaults (DC-12).
4. Tests under `tests/scripts/`: the 21 engine test ids (19 functions, one parametrized three
   ways) and the 4 replay tests named in Steps.

Checks that decide done (each is yes or no):
- `PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py -q` prints `104 passed`.
- `PYTHONPATH=src python -m pytest tests/scripts/test_bias_replay.py -q` prints `25 passed`.
- Each red commit exists on its own before its green commit, and its tests failed with the
  message Steps names.
- `python -m ruff check --no-cache scripts/bias_backtest.py scripts/bias_replay.py
  tests/scripts/test_bias_backtest.py tests/scripts/test_bias_replay.py` prints
  `All checks passed!`.
- The fingerprint comparison of Steps, with `N = 30`, prints nothing and exits 0: the seven
  existing cases and both touch lines are byte-identical to HEAD, and C1 to C5 equal the
  reference (P2, P14).
- The full suite and `ruff --no-cache src scripts tests` pass for the caller (C-1).
- The in-sample run (C-3) prints Part C with all five cases on GC and NQ.

Anti-goals:
- No change under `src/`, `config/`, `skills/`, `frontend/`, `alembic/`; no prompt change; no
  database write.
- No change to Parts A and B, their cases, or their numbers.
- No dynamic loss limit; no breakeven before TP1, time stop, or looser or per-phase limit.
- No re-tuning: `STOP_ATR`, `TP1_ATR`, `TP2_ATR`, `MIN_STOP_TICKS`, `CONTRACTS`,
  `MAX_ENTRIES`, `MAX_LOSSES` and `R_FLOOR` keep their values; `RISK_USD` is fixed at 121.0 here
  and not searched.
- No DE-82 add-sizing rule, no stop-and-reverse, and no extra case beyond C1 to C5.
- No time buckets, slots or halves on the forward block, and no confirmation read before 11
  forward sessions.
- No pre-09-21 replay without the operator's yes, and no engine change to read those sessions in
  this plan.

## Premises

`$SP` is `C:/Users/TATEND~1/AppData/Local/Temp/claude/C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal/44364e19-e80a-4699-8b9c-3ea701a103a3/scratchpad`.
The brief's own premises table (base 243 trades +32.8%, add legs after TP1, structure stop 0.88,
$121 fractional, the bias's 60-minute move) stands and is cited, not repeated.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P1 | Baseline: engine tests 83 passed, replay tests 21 passed, ruff clean on the four files, all four clean in git | measured | `PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py tests/scripts/test_bias_replay.py -q` = `104 passed`; replay file alone `21 passed`; `python -m ruff check --no-cache scripts/bias_backtest.py scripts/bias_replay.py tests/scripts/test_bias_backtest.py tests/scripts/test_bias_replay.py` = `All checks passed!`; `git status --short` on the four printed nothing | 2026-10-21 |
| P2 | Fingerprint at HEAD on `$SP/cases3_data.pkl`: base `trades 353, total R 27.10, total $ 3327, sha256 3924fb7e5bf9b59884b6110af20dc22eab42dbb6fcd20ba0855203416618461c`; variant `337, -12.68, -831, 8a4319a482bac6bc386ceb8a4384748f604e92e32b82807c251460dd17969a31`; hold `347, 11.02, 605, 8c80612afa64c19f5975a1845e1a578d2ce62daafeba46d922c23945bc0d043f`; adds `306, 9.40, 3091, fc38459f313c39baf98ac94f54a892a7bf34a1fb9717d51bf77641ccf5af5538`; day_limit `428, -46.41, -3875, a5c1656c242f311024273ea1b05e660229b1e9c921811045785acbf073573dbe`; daylimit_on_top `287, -8.68, 10, a5599e894791ee8db51f716c039e2ef9d3f998a803f6e0f62a86e0ad4257ec94`; adds_tight `306, 8.27, 3001, d4d2958a3a3cceb4c01a9ae022a6fdb7e19052de8f7f4bd405a83811bc492063`; touches `16 sessions, sha256 f35864b420a25a64e7878f59e1825a7807e10ead01d00e05b875991743be4f2b`; touches_on_top `7 sessions, sha256 02407295e3eb3a8252bd80dc95cb163bfe9509d2ec7757382c0e15c6d6f4e742`; C1 `243, 29.89, 3284, 3ed1d0a1d10b5466c8e06b1cbba4f1ccfeeed9c652e39015dd3a21d097374a24` | measured | `PYTHONPATH=src python "$SP/c3/fingerprint3.py" scripts/bias_backtest.py "$SP/cases3_data.pkl"` (about 35 s), output `$SP/c3/head_fingerprint3.txt`; C1 printed by the HEAD run from the plan's case table | 2026-10-21 |
| P3 | Today R divides by `CONTRACTS` and an add is sized from `CONTRACTS`; every first entry is built with `CONTRACTS` micros, so reading the first entry's own micros instead changes no number | mechanism | `scripts/bias_backtest.py:678` (R), `:769` (add size), `:780` (`_Order(..., CONTRACTS)`), the only first-entry constructor | 2026-10-21 |
| P4 | The fill price of every entry is `bars[fill_i].open + sign x tick`, and every stop is placed at `price - sign x stop_distance` from it | mechanism | `scripts/bias_backtest.py:593-594` | 2026-10-21 |
| P5 | A signal's two candles are `buckets[sig.index - 1]` and `buckets[sig.index]` | mechanism | `scripts/bias_backtest.py:429-441` (`prev, cur = buckets[i - 1], buckets[i]`, `Signal(side, i, ...)`) | 2026-10-21 |
| P6 | When an add is considered, `trades[-1]` is the position walked without the add, and its `legs[0]` is the first entry's TP1-or-exit leg with the leg's minute-end time | mechanism | `scripts/bias_backtest.py:737-744` (refusal reads `trades[-1]`), `:614` (TP leg time `b.epoch + 60`), `:772` (re-walk only after acceptance) | 2026-10-21 |
| P7 | `_walk` is causal: a leg closed before an add's fill bar can't change when the add is walked in, so the TP1 leg read at refusal time is the leg the accepted trade keeps | mechanism | `scripts/bias_backtest.py:579-621` (one forward pass; a filled slot's `leg` is never reassigned, `:569-571`, `:611-614`) | 2026-10-21 |
| P8 | The structure distance is at most C1's distance on the same signal, because C1's distance `max(1.5 ATR, floor)` is the cap; so a C3 trade taken at the 2-micro minimum risks no more than C1's 1R on that signal | mechanism | `scripts/bias_backtest.py:767` (C1 distance) and decision C3-2 (cap = that value) | 2026-10-21 |
| P9 | C1's 1R at 2 micros on the 243 base GC+NQ trades: GC median $111.0, NQ median $118.2, both mean $121.0 | measured | `PYTHONPATH="src;scripts" python "$SP/cases3_sizing_probe.py"`, output `$SP/cases3_sizing_probe.md` lines 1-3 | 2026-10-21 |
| P10 | A single $121 target with floor rounding on the structure stop gives realised risk mean $116.9, median $110, micros mean 3.0, max 13; the 2-micro minimum exceeds $121 on 61 of 243; nearest rounding gives mean $129.0; per-product 111/118 gives $113.4 (floor), $124.4 (nearest) | measured | same output, lines 8-11 | 2026-10-21 |
| P11 | The structure distance is a median 88.3% of C1's; the raw distance is over the cap on 93 of 243 and under the floor on 0 | measured | same output, lines 4-5 | 2026-10-21 |
| P12 | No in-sample trade of base, adds_tight or hold exits after 2026-10-19 22:00Z, and the last in-sample run was generated at 2026-10-19T21:02Z | measured | same output, lines 12-15 | 2026-10-21 |
| P13 | The replay of 2026-10-19 cost $7.965 for 2,852 rows, all answered; GC $0.1289 a session (964 rows), NQ $0.1294 a session (944 rows), 21 sessions each, 45 to 46 rows a session; GC plus NQ about $0.258 a session | measured | Python sum of `cost_usd` and count of `status` per `instrument` over `D:/booksmart-data/research/bias_replay_2026-10-19.jsonl` (Working notes) | 2026-10-21 |
| P14 | The planner's reference engine (`$SP/c3/engine_ref.py`, scratch, HEAD plus this plan's design) passes the 83 existing tests, reproduces every P2 line, and prints C2 `229, 29.34, 4241, 34c88ae66874e6bd87f5cba3d4ddab2576c925d6df5122a83d5319b6cbfbc2b5`; C3 `221, 21.94, 2796, 49128c597432a04555b23826b123cf6f79b165a9722f2a4343760fc0f71a0cb7`; C4 `223, 31.23, 4257, ea7cccf429ff8c63d636d9d844ba4535b353a643a0090e8d7a6b307a539c178d`; C5 `224, -15.38, -1261, 5101ac362be66aa9505675948903146e14a4db0587a43a2a27752dbccee1064c` | measured | `PYTHONPATH=src python -m pytest "$SP/c3/test_ref_engine.py" -q -p no:cacheprovider` = `83 passed`; `PYTHONPATH=src python "$SP/c3/fingerprint3.py" "$SP/c3/engine_ref.py" "$SP/cases3_data.pkl"`, output `$SP/c3/ref_fingerprint.txt` | 2026-10-21 |
| P15 | C2 tapes on the reference engine: tape A with `_ADD_RUNS_A` gives one trade, `skips == {"before_tp1": 2}`; tape D with `_ADD_RUNS_D` gives the `adds_tight` result exactly (`tp1` 105.25, `breakeven` 101.0, add `stop` 100.125, net -2.375); tape D with the TP1 spike moved to the bar at `T0 + 2040` takes the add (2 entries), moved to `T0 + 2100` (the add's fill bar) refuses it (`before_tp1` 1, 1 entry) while `adds_tight` takes it | measured | `PYTHONPATH=src python "$SP/c3/tape_probe.py"`, output `$SP/c3/tape_probe.txt`, the C2 blocks | 2026-10-21 |
| P16 | C3 tapes: `tape()` gives distance 2.25, 10 micros; with the bar at `T0 + 900` set to (101.0, 101.0, 98.9, 100.0) C3 stops both legs at 98.75 (5 and 5 micros), exit `T0 + 960`, net -135.0, r -1.2, where C1 does not stop; the SHORT mirror gives entry 98.75, legs at 101.25, net -135.0; the narrow tape gives distance 2.0 (floor), 12 micros; the deep tape gives C1's distance 3.857142857 (cap), 6 micros; `tape(rng=30.0)` gives distance 16.25, 2 micros, r -4.5 / 162.5 | measured | same output, the C3 blocks | 2026-10-21 |
| P17 | C4 on tape D: first entry 10 micros at distance 2.25, add 10 micros at distance 2.25, TP1 5 micros at 105.25, every other leg `stop` at 101.25, exit `T0 + 2460`, net -45.0, r -0.4 | measured | same output, "C4 tape D" | 2026-10-21 |
| P18 | C5 tapes: `tape()` under one run that is SHORT, NONE, or `status="failed"` gives one LONG trade at 101.25 where C1 gives none; `_hold_tape()` with `_HOLD_RUNS` gives the hold case's trade (data_end 100.0, net -14.5, `position_open` 1); after a LONG stop-out on `doji_stop_tape`, two reds give a SHORT at `T0 + 1500` (entry 99.75), two greens give nothing, a red then two greens give a LONG at `T0 + 1800` | measured | same output, the C5 blocks | 2026-10-21 |
| P19 | Forward split on synthetic data: in-sample GC run at `T0 + 600` (session 2026-10-14) and forward GC run `run(T2 + 30, as_of=T2)` with `T2 = T0 + 9 x 3600` (session 2026-10-15) give in-sample C1 one fill at `T0 + 600`, forward C1 one fill at `T2 + 600` entry 102.1, `forward_sessions == [2026-10-15]`, base unchanged | measured | `PYTHONPATH=src python "$SP/c3/fwd_probe.py" "$SP/c3"` | 2026-10-21 |
| P20 | At HEAD the new keywords fail as `simulate() got an unexpected keyword argument '<name>'` for `adds_after_tp1`, `structure_stop`, `no_bias`; `Data.__init__() got an unexpected keyword argument 'forward_runs'`; `build_marks() got an unexpected keyword argument 'products'`; the module has no `portfolio_stats`, `beats`, `confirms`, and the replay no `parse_args` | measured | `PYTHONPATH="src;scripts" python -c ...` (Working notes) | 2026-10-21 |
| P21 | `build_marks` with start 2026-10-21 00:00Z lists 46 GC and 45 NQ marks for session 2026-10-20 | measured | `build_marks` call in the planner's probe (Working notes, marks) | 2026-10-21 |
| P22 | Session 2026-10-20 has the fact sheet's inputs: 23 book-snapshot hours and 29 (GC) / 204 (NQ) large prints | measured | `$SP/cases3_bookprints.txt` lines 66 and 132 | 2026-10-21 |
| P23 | Before 2026-09-21 the inputs exist on most sessions: bars at 99 to 101% on every weekday session except GC 07-29 (90.4%), 07-30 (40.3%), 07-31 (3.6%) and the roll days; snapshot hours under 12 on 5 of 44 GC and 4 of 44 NQ sessions; large prints 0 on GC 07-31, 08-03 and NQ 09-18 | measured | `PYTHONPATH=src python scripts/tape_coverage.py --since 2026-07-19 --until 2026-09-22` (`$SP/cases3_tapecov.txt`); `$SP/cases3_bookprints.txt` | 2026-10-21 |
| P24 | Two contracts per product inside 07-20 to 09-20: GC rolls Q6 to Z6 on 08-02/03 and NQ U6 to Z6 on 09-17/18 | measured | same tape coverage output | 2026-10-21 |
| P25 | The engine can't read bars before `BARS_FROM` (2026-09-20 22:00Z), and `load` exits when a product has more than one contract, so sessions before 09-21 need an engine change before they can be read | mechanism | `scripts/bias_backtest.py:53` (`BARS_FROM`), `:72` (query bound), `:1442-1444` (SystemExit), `:1397-1399` (`read_runs` drops runs before it) | 2026-10-21 |
| P26 | Marks before 09-21 under today's skip lists: GC 1,978 over 43 sessions, NQ 1,845 over 41; at P13's mean row cost of $0.00279 that is about $10.67 | measured (marks); the cost is arithmetic on P13 | `build_marks` count in the planner's probe (Working notes) | 2026-10-21 |
| P27 | The replay budget is cumulative over the output file: a resumed launch starts from the spend already in the file | mechanism | `scripts/bias_replay.py:273` (`done, spent = read_output(path)`), `:280`, `:307` | 2026-10-21 |
| P28 | Since the replay's source commit `8c65588b` the only change under `src/booksmart/outlook`, `src/booksmart/products` and `scripts/bias_replay.py` is `68429179`, which changes only how a dropped connection fails over; nothing under `skills/`, `config/templates` or `config/profiles` changed since 2026-10-18 | measured | `git log --since=2026-10-18 -- src/booksmart/outlook scripts/bias_replay.py src/booksmart/products` and the same for the three config paths; `git show --stat 68429179` | 2026-10-21 |
| P29 | No test constructs `Analysis`; every `Data` in the tests is built with keywords, so a defaulted `Data` field and appended `Analysis` fields force no assert edit | measured | `grep -c "S.Analysis(" tests/scripts/test_bias_backtest.py` = 0; `grep -n "S.Data("` = 7 sites, all keyword | 2026-10-21 |
| P30 | The dashboard reads a $10,000 account moved by each trade's net at its exit, in exit order; max drawdown is the largest fall from a running high in dollars and as a fraction of that high; win rate counts net > 0; profit factor is gross winning over gross losing dollars | mechanism | `$SP/biasdash/index.html:231-282` | 2026-10-21 |
| P31 | The reference C1 portfolio line reproduces the brief's measured base (243 trades, +32.8%, max DD 7.7%, +29.89R, halves +30.56 / -0.67), so the P30 definitions as coded in `$SP/c3/fingerprint3.py` match the optimise file's | measured | `$SP/c3/ref_fingerprint.txt`, "C1 portfolio" | 2026-10-21 |
| P32 | Discovery has 10 sessions (09-21 to 10-02) and holdout 11 (10-05 to 10-19) on the replay | mechanism | `REPLAY_DISCOVERY_LAST = date(2026, 10, 2)` (`scripts/bias_backtest.py:105`) over the 21 weekday sessions of P13 | 2026-10-21 |
| P33 | Highest decision number is D651; DE-82 lists three add-sizing rules not run, none named for C2 | measured | `grep -o "\*\*D6[5-9][0-9]\*\*" docs/work-inventory.md \| sort -u` = D650, D651; `docs/work-inventory.md:902` | 2026-10-21 |
| P34 | Every engine test this plan specifies (Steps 1.2, 1.4, 1.6, 2.1) passes on the planner's phase-2 reference and fails on HEAD for the stated reason: reference `104 passed`; HEAD `21 failed, 83 passed`, failures 4 x `unexpected keyword argument 'adds_after_tp1'` (three C2 tests plus C4, whose first unknown keyword it is), 5 x `'structure_stop'`, 5 x `'no_bias'`, 3 x `Data.__init__() got an unexpected keyword argument 'forward_runs'`, and one each of `'Analysis' object has no attribute 'cases'` and no attribute `portfolio_stats`, `beats`, `confirms` | measured | `$SP/c3/test_plan.py` (the existing 83 plus `$SP/c3/planned_tests.py`), run with `ENGINE_PATH=<engine> PYTHONPATH=src python -m pytest "$SP/c3/test_plan.py" -q -p no:cacheprovider` on `$SP/c3/engine_ref2.py` (written by `$SP/c3/make_engine2.py`) and on `scripts/bias_backtest.py` | 2026-10-21 |
| P35 | On the reference, the guard's message must format dates with `isoformat()`: with a `repr` of the dates the guard test failed (`Regex pattern did not match`), with `isoformat()` it passed | measured | the first and second runs of P34's command on `engine_ref2.py` | 2026-10-21 |
| P36 | The reference `portfolio_stats` gives, on the pickle: C1 243 trades, 32.8%, DD 7.7% ($1100), 29.89R, 48.6%, PF 1.25; C2 229, 42.4%, 7.8% ($1210), 29.34, 45.4%, 1.33; C3 221, 28.0%, 10.3% ($1403), 21.94, 43.0%, 1.2; C4 223, 42.6%, 9.6% ($1227), 31.23, 43.5%, 1.3; C5 224, -12.6%, 23.6% ($2523), -15.38, 43.3%, 0.91; `beats` gives C2 False, C3 False, C4 True over C1, and `beats(C1, C5)` True | measured | `PYTHONPATH=src python "$SP/c3/portfolio_check.py" "$SP/c3/engine_ref2.py" "$SP/cases3_data.pkl"` | 2026-10-21 |
| P37 | The fingerprint comparison works as specified: at HEAD, filtered output against `head -12` of the reference exits 0 and against `head -13` exits 1; the phase-2 reference against `head -30` exits 0 | measured | the `diff --strip-trailing-cr` command of Steps "Conventions" on `$SP/c3/head_fingerprint3b.txt` and `$SP/c3/ref2_fingerprint.txt` | 2026-10-21 |
| P38 | Every replay test this plan specifies (Step 3.2) passes on the planner's reference copy and fails on HEAD; the existing 21 replay tests pass on the reference copy | measured | `REPLAY_MODULE_PATH=<module> PYTHONPATH=src python -m pytest "$SP/c3/test_ref_replay.py" -q -p no:cacheprovider`: `$SP/c3/replay_ref.py` 4 passed, `scripts/bias_replay.py` 4 failed (`build_marks() got an unexpected keyword argument 'products'`, two `no attribute 'parse_args'`, `SystemExit: 2`); `$SP/c3/test_existing_replay_on_ref.py` 21 passed | 2026-10-21 |

## Decisions

Each decision names what it rejected, so a later run doesn't re-propose it. The brief's "Decided
before the plan" list is settled and not repeated.

**DC-1. Scope of "ES is dropped".** Part C (the five cases) and the forward replay cover GC and NQ
only, through one constant `CASE_PRODUCTS = ("GC", "NQ")`. Parts A and B stay as they are, three
products, because they are the record of D649 to D651 and their pins must stay green (brief,
line 96). *Rejected:* dropping ES from Parts A and B, which changes every P2 line and re-opens three
recorded decisions for no question asked.

**DC-2. Prefactor: R and the add size read the first entry's own micros.** `_trade_of` computes R
as `net / (head.stop_distance x point_value x head.micros)` and `simulate` sizes an add from
`pos.orders[0].micros` instead of `CONTRACTS`. Today every first entry carries `CONTRACTS` micros
(P3), so no number moves; C3 then needs no second R definition. *Rejected:* a separate R formula for
C3, which would make "R" mean two things inside one report.

**DC-3. C2 in code terms.** A new keyword `adds_after_tp1: bool = False` on `simulate`, passed to
`_add_refusal` as a new last parameter `after_tp1: bool = False`. It is checked **last**, after the
existing four refusals, so every existing skip count is unchanged and the new refusal key is
`"before_tp1"`. The add is refused unless the first entry's first leg (`trade.legs[0]`) has reason
`"tp1"` **and** its time is at or before the add's fill bar start (`fill_start`).
- *"After TP1" in bars:* a TP leg's time is the end of the minute it filled in (`b.epoch + 60`,
  P6), and `fill_start` is the open of the add's fill bar. So TP1 must have filled in a bar that
  closed by the time the add's bar opens; TP1 in the add's own fill bar refuses the add, because
  the 1m bar can't say which came first (P15 shows both sides of that boundary).
- *Reading `trades[-1]` at refusal time is sound:* `_walk` is causal (P7), so the TP1 leg the
  refusal reads is the leg the accepted position keeps.
- *Add sizing:* D650's rule unchanged: `max(1, floor(head.micros x head.stop_distance /
  add.stop_distance + 1e-9))`. Under C2 `head.micros` is 2, so it is today's `adds_tight` sizing.
- *Stops:* `never_loosen=True`, as the brief names.
- *Rejected:* DE-82's three add-sizing rules (one micro per add, two micros per add, a 2R cap on
  the whole position; `docs/work-inventory.md:902`), because none is named for C2 and adding one
  turns one case into four; breakeven before TP1 (brief: out).

**DC-4. C3's stop level.** New keyword `structure_stop: bool = False`. For a LONG the level is the
lower of the two signal candles' lows (`buckets[sig.index - 1]` and `buckets[sig.index]`, P5) minus
one tick; for a SHORT the higher of their highs plus one tick. The raw distance is measured from the
fill price (`bars[fill_i].open + sign x tick`, P4), because the stop is placed from the fill and
the risk is the distance from the fill. Distance = `min(max(raw, floor), cap)` with
`floor = MIN_STOP_TICKS x tick` and `cap = max(STOP_ATR x ATR, floor)`, which is C1's own distance
on the same signal. An add under C3 or C4 uses the structure distance of its own two candles.
*Rejected:* measuring from the signal close (the fill differs from it, so the dollar risk would be
wrong); a cap of exactly 1.5 ATR when that is under the floor (a cap below the floor is
contradictory; the floor wins, as in C1).

**DC-5. C3's sizing.** One constant `RISK_USD = 121.0`, C1's mean 1R at 2 micros across GC and NQ
(P9). First-entry micros = `max(CONTRACTS, floor(RISK_USD / (distance x point_value) + 1e-9))`.
- *Rounding down:* realised risk mean $116.9, never above the target except at the minimum (P10).
- *Minimum 2, taken rather than skipped:* TP1 and TP2 each close at least one micro, so a position
  needs 2. Where 2 micros risk more than $121 (61 of 243, P10) the trade is taken at 2, and it risks
  at most C1's 1R on that signal, because the distance never exceeds C1's (P8).
- *R in C3* is the trade's own risk (`head.micros` from DC-2), so a C3 R is about $117 on average
  and a C1 R about $121; dollars carry the size difference, and Part C prints both.
- *TP1 and TP2 stay in ATR* (2.0 and 3.0 ATR), so in R they move when the stop moves. With C1's
  1.5 ATR stop, TP1 is 1.33R and TP2 2.0R. At C3's median distance (88.3% of C1's, P11) TP1 is
  about 1.51R and TP2 about 2.27R; at the 8-tick floor they are further out still. This is a
  consequence of the brief's "TP1 and TP2 stay in ATR", not a re-tuning.
- *`floor_bound`* keeps its meaning (C1's floor bound this signal), so "floor binds" counts the
  same thing in every case.
- *Rejected:* rounding to the nearest micro (mean $129.0, overshoots the target, P10); per-product
  targets $111 / $118 (mean $113.4, and two constants where the brief asked comparability);
  skipping a trade whose minimum is over the target (changes the trade set, so C3 would mix a
  stop change with a filter); fractional micros (the account trades whole micros).

**DC-6. C4.** `C2 + C3`: the keywords of both. The first entry is sized by DC-5; an add by DC-3's
rule with both distances being structure distances, so each entry risks about the same dollars.
Measured on tape D (P17).

**DC-7. C5 in code terms.**
- *Which runs count:* every run in the file, whatever its status and permission (directional,
  NONE, failed), through a new parameter `any_side: bool = False` on `candidate_signals` under
  which every period matches both sides. The horizon and expiry test is unchanged, so C5 trades
  only at the moments C1 could have traded: "the same marks".
- *Side:* the two candles' colour (green LONG, red SHORT), which is what `candidate_signals`
  already derives.
- *Permission check:* skipped under `no_bias=True`.
- *Re-arm:* the episode passed to `_rearmed` and stored in `prior` is the trade's own side under
  `no_bias`, so a same-side re-entry after an exit needs a counter-colour close first (as in C1
  inside one bias episode) and an opposite-side entry doesn't.
- *What replaces the flip exit:* nothing. C5 runs `exit_on_flip=False` with `exit_on_none` off,
  the hold case's management; a trade ends at its stop, its targets, a news exit, or data end. The
  news exit and the daily limit stay. Adds stay off (C1 has none).
- C1 against C5 therefore measures the bias's whole contribution: its side and its flip exit
  together. That is the question "does the bias add anything", which is the control's job.
- *Rejected:* stop-and-reverse on an opposite trigger (a new management rule nobody named);
  exiting on the real bias flip (it leaks the bias into the control); a random side (needs a seed
  and a distribution of controls; the brief named the colour rule); counting only answered
  directional runs (that is the bias's own filter, so the control would not be bias-free).

**DC-8. The forward replay is its own file, read beside the first.** `main` gains
`--forward-runs PATH`, read by the unchanged `read_runs` into a new `Data` field
`forward_runs: dict[str, list[Run]]` (default empty). `analyse` simulates the five cases on
`data.runs` into `Analysis.cases` and on `data.forward_runs` into `Analysis.forward`, separately,
and lists the forward session dates in `Analysis.forward_sessions`. The in-sample block is
byte-identical whether or not forward runs are given (P19). `analyse` raises `ValueError` naming
the shared dates when a forward session is also an in-sample session, across all products.
*Rejected:* one combined file (the halves and the forward block would be separated by date
arithmetic inside the reader, and an accidental re-run of an in-sample date would silently join
the forward block); appending to the 10-19 file (it would move `REPLAY_DISCOVERY_LAST`'s halves'
meaning and every recorded number).

**DC-9. Candidate and control rules, fixed before the forward data exists.**
- `beats(a, b, discovery_last) -> bool`: True when case `a`'s total R is strictly above case
  `b`'s pooled **and** in each half. A case `Ck` (k = 2, 3, 4) with `beats(Ck, C1)` is a
  candidate. The control holds when `beats(C1, C5)`.
- `confirms(a, b, sessions) -> bool | None` on the forward block: None (printed "not read")
  while fewer than `FORWARD_MIN_SESSIONS = 11` forward sessions exist; otherwise True when `a`'s
  forward total R is strictly above `b`'s and `a`'s forward mean R is above zero. 11 is the
  holdout half's size (P32), the smallest block the in-sample reading treats as a half.
- *Disclosure, carried into the report:* the candidate rule was drafted before the planner's
  reference run but written to this file after it; on the in-sample block it names C4 a candidate
  and the control holds (P14 with P2). That is why only the forward block confirms.
- *Rejected:* a significance bar (session-clustered t of 2) on confirmation, because the brief
  names none and choosing one now, with the in-sample numbers seen, is choosing a bar with
  knowledge of the data; the forward block prints the clustered t so a reader sees it.

**DC-10. Portfolio metrics as the dashboard defines them** (P30, P31). A new frozen dataclass
`PortfolioStats` and `portfolio_stats(trades) -> PortfolioStats | None` (None for no trades), with
`START_EQUITY = 10_000.0`. Trades are sorted by `exit_time`, stable (input order is GC before NQ,
the `SPECS` order); equity moves by each trade's net; the peak moves when equity is at or above
it, otherwise drawdown in dollars and as a fraction of the peak take their maxima; return is
`(end - START_EQUITY) / START_EQUITY`; win rate counts net > 0; profit factor is gross winning
dollars over gross losing dollars (net < 0), None without a loss. Fields: `trades`, `return_pct`,
`max_dd_usd`, `max_dd_pct`, `total_r`, `win_rate`, `profit_factor`. *Rejected:* reusing
`trade_stats` (its drawdown and profit factor are in R, not on a $10,000 account).

**DC-11. Part C of the report.** Appended after the existing last section, so Parts A and B print
exactly as today. Heading `## Part C: cases C1 to C5 on GC and NQ`.
- One `_part_b_case` per case (stats, exit reasons, skips, halves, edge verdict, and `_timing` by
  fill time, which is the 2026-09-24 timing ruling), then `_add_table` for C2 and C4.
- A portfolio table, one row per case: trades, return, max DD ($ and %), total R, win rate,
  profit factor ($), R discovery, R holdout.
- The candidate lines (`beats(Ck, C1)` for k = 2, 3, 4), the control line (`beats(C1, C5)`), and
  the DC-9 disclosure.
- The forward block: its session span and count; per case the pooled stats row, the portfolio
  row, and the session-clustered t of R (`clustered_t`); one table of total R per forward session
  per case; and the `confirms` line per candidate and for the control. **No time buckets, slots,
  or halves** on the forward block: a confirmation round is not re-sliced (`AGENTS.md`, the
  2026-09-24 ruling).
- Without forward runs the block is one line saying none were given. Without GC or NQ runs
  (the ES-only tests) Part C is the heading and one line saying there is nothing to read.
- *Rejected:* a separate report file (one input, one report, as D649 did); slicing the forward
  block by time (forbidden by the ruling above).

**DC-12. The replay script takes dates and products as arguments.** A prefactor extracts
`parse_args(argv) -> argparse.Namespace` from `main` (no behaviour change). Then `--newest` and
`--oldest` (`type=date.fromisoformat`, defaults `NEWEST` and `OLDEST`) and `--products`
(`nargs="+"`, `choices=PRODUCTS`, default all three). `build_marks` gains
`products: tuple[str, ...] = PRODUCTS` and interleaves in the given order; `_dry_run` gains the same
list. `DEFAULT_OUTPUT`, `is_peak`, `may_start` and `read_output` don't change. *Rejected:* a second
script or a `--forward` mode (two code paths for one loop); a default output that names the date
range (it would change where a resumed 10-19 run writes).

**DC-13. The forward replay's budget cap is $5.00, on its own file.** GC plus NQ cost about $0.258
a session (P13). The budget is cumulative over the file (P27), and `may_start` holds back $0.02 per
slot (0.08 at concurrency 4), so $5.00 covers about 19 sessions in total across every resumed
launch; 11 sessions (10-20 to 11-03) cost about $2.84. *Rejected:* the default $17 (a 65-session
allowance nobody asked for); a cap per launch (the script has none; P27).

**DC-14. Sessions before 2026-09-21 are usable as a further holdout on most days, but not by this
plan.** The inputs exist on most sessions (P23), so the replay would mostly answer. Reading them
needs an engine change this plan doesn't make: bars before `BARS_FROM` aren't loaded and `load`
exits on a product with two contracts, which both GC and NQ have in that window (P24, P25). So the
plan carries one **gated** caller step (G1: the replay, about $10.67, P26, on the operator's yes),
and the engine's reading of those sessions is a separate delta plan written after the yes.
*Rejected:* folding the pre-09-21 reading into this plan (a fourth phase, spending money the go
didn't cover, on a `load` change with its own contract-roll questions); calling the window unusable
(P23 measures otherwise).

**DC-15. Records.** The work amends the frozen parent CONTRACT
(`tasks/bias-backtest-2026-10-19.md`) with one `**AMENDED:** Dnnn` line, as D650 and D651 did,
because Part C and the forward reading are new deliverables of that script and its CONTRACT
freezes Part B "under the Rules below" and "no tuning". The amendment needs a number, so one
new `Dnnn` row is allocated in `docs/work-inventory.md` by the caller at commit time (the next free
number at planning time is D652, P33; take the next free one then). The draft row and line are in
"Records" below (not yet written; see STATUS). *Rejected:* standing alone (the frozen CONTRACT
would then say the script does less than it does); a new CONTRACT in the parent file.

**DC-16. Phase count: three.** Phase 1 engine cases (DC-2 to DC-7), phase 2 the forward reading
and Part C (DC-8 to DC-11), phase 3 the replay arguments (DC-12). The launches (DC-13, DC-14) are
the caller's, not phases. This stays in the high tier.

**DC-17. No review need check is skipped silently.** This is research code with no path to the
running system; the change reaches no container, no database write, and no product output. Per
`AGENTS.md` ("When a review runs"), a review isn't needed for read-only investigation code whose
guards are pinned. The caller records that line in its STATUS when it closes.

## Steps

### Conventions for every step

- Files: engine `scripts/bias_backtest.py`, its tests `tests/scripts/test_bias_backtest.py`;
  replay `scripts/bias_replay.py`, its tests `tests/scripts/test_bias_replay.py`. Nothing else is
  edited by the implementer.
- `$SP` means the scratchpad path written at the top of Premises. Every file named under `$SP`
  is the planner's scratch, read-only for the implementer.
- Engine test command, from the repo root (Git Bash):
  `PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py -q`.
- Replay test command: `PYTHONPATH=src python -m pytest tests/scripts/test_bias_replay.py -q`.
- Lint, after every commit:
  `python -m ruff check --no-cache scripts/bias_backtest.py scripts/bias_replay.py tests/scripts/test_bias_backtest.py tests/scripts/test_bias_replay.py`,
  passing output `All checks passed!`.
- Fingerprint (engine green steps, about 35 s):
  `PYTHONPATH=src python "$SP/c3/fingerprint3.py" scripts/bias_backtest.py "$SP/cases3_data.pkl" > "$SP/c3/impl_fingerprint.txt"`,
  then
  `diff --strip-trailing-cr <(grep -v -E "absent|^\(Part C|^(real|user|sys)|^\s*$" "$SP/c3/impl_fingerprint.txt" | head -N) <(head -N "$SP/c3/ref_fingerprint.txt")`
  with the `N` each step names. Until `Analysis.cases` exists the tool builds the cases from the
  plan's table and prints "absent" for a case whose keywords `simulate` doesn't take yet; the
  filter drops those lines, so `N` grows by 3 per case that exists (9 existing lines, then 3 per
  case). Passing output: nothing, exit 0 (measured at HEAD with `N = 12`: exit 0; `N = 13`,
  the negative control: exit 1). A difference is a **stop**: report the differing lines; do not
  edit the code toward the hash. If `$SP` no longer exists, say so in the report and go on with
  the tests; the caller then owns this check.
- New tests are small: synthetic bars and runs, no database, no socket, no sleep. Each `assert`
  carries a message naming what was expected, where the subject isn't obvious from the test name.
  Assert through return values (`Simulation`, `Trade`, `Analysis`, the dataclasses below), never
  on private state.
- Every name below that starts with `T0`, `B`, `run`, `tape`, `mirror`, `bucket`, `flat_buckets`,
  `with_bar`, `doji_stop_tape`, `_add_tape_a`, `_ADD_RUNS_A`, `_add_tape_d`, `_ADD_RUNS_D`,
  `_hold_tape`, `_HOLD_RUNS`, `_trade` is an existing helper in the engine test file.
- Commit messages: conventional prefix `test(bias):` for a red commit, `feat(bias):` for a green
  one, `refactor(bias):` for a prefactor; no em dash.

### Phase 1: the engine cases

**Step 1.1 (prefactor).** In `_trade_of`, R divides by `head.micros` instead of `CONTRACTS`. In
`simulate`, the add size reads `pos.orders[0].micros` instead of `CONTRACTS`. Touch no test file.
-> verify: engine tests `83 passed`; lint clean; fingerprint diff empty with `N = 12` (the nine
existing lines and C1).

**Step 1.2 (red, C2).** Add three tests to the engine test file, in a new section
`# -- cases C1 to C5 ---`. Use a module constant `C2 = {"adds": True, "never_loosen": True,
"adds_after_tp1": True}` in the test file.
1. `test_adds_after_tp1_refuses_every_add_before_the_first_tp1`: `S.simulate("ES", _ADD_RUNS_A,
   _add_tape_a(), [], **C2)`. Assert one trade, `trade.adds == ()`, and
   `result.skips["before_tp1"] == 2`.
2. `test_adds_after_tp1_takes_an_add_once_tp1_has_filled`: `S.simulate("ES", _ADD_RUNS_D,
   _add_tape_d(), [], **C2)`. Assert one trade; `trade.legs[0].reason == "tp1"`; one add with
   `fill_time == T0 + 2100` and its leg price `== pytest.approx(100.125)`; `trade.net ==
   pytest.approx(-2.375)`.
3. `test_tp1_in_the_add_fill_bar_refuses_the_add`: a local helper `_tape_d_tp1_at(epoch)` returns
   `_add_tape_d()` with the bar at `T0 + 1320` replaced by (open 102.5, high 102.5, low 101.5,
   close 102.5) through `with_bar`, and then the bar at `epoch` replaced by itself with its high set
   to 105.5 (open, low and close kept). With `epoch = T0 + 2040`: one add, at
   `fill_time == T0 + 2100`. With `epoch = T0 + 2100` (the add's own fill bar): no add and
   `skips["before_tp1"] == 1`.
-> verify: engine tests `3 failed, 83 passed`, each failure
`TypeError: simulate() got an unexpected keyword argument 'adds_after_tp1'` (P20). Commit the
test file alone.

**Step 1.3 (green, C2).** Behaviour per DC-3: `simulate` keyword `adds_after_tp1: bool = False`,
passed to `_add_refusal` as a new final parameter `after_tp1: bool = False`. The new check comes
after the existing four and returns `"before_tp1"` unless `trade.legs[0].reason == "tp1"` and
`trade.legs[0].time <= fill_start`.
-> verify: engine tests `86 passed`; lint clean; fingerprint diff empty with `N = 15`.

**Step 1.4 (red, C3 and C4).** Add six tests. Test-file constants `C3 = {"structure_stop": True}`
and `C4 = {**C2, **C3}`. A local helper `_signal_tape(rng)` returns
`flat_buckets(T0 - 16 * B, 16, 100.0) + bucket(T0, 100.0, 100.5, rng=rng) + bucket(T0 + B, 100.5,
101.0, rng=rng) + flat_buckets(T0 + 2 * B, 10, 101.0)`. Every C3 test runs with
`[run(T0 + 600)]` unless it says otherwise.
1. `test_structure_stop_sits_one_tick_beyond_the_signal_candles`: bars `with_bar(tape(), T0 + 900,
   101.0, 101.0, 98.9, 100.0)`. Under C3: `stop_distance == pytest.approx(2.25)`, both legs reason
   `"stop"` at price `98.75` with 5 micros each, `exit_time == T0 + 960`, `net ==
   pytest.approx(-135.0)`, `r == pytest.approx(-1.2)`. Under C1 (no keywords) the same bars give
   leg reasons `("data_end", "data_end")`, so the test also shows the stop moved.
2. `test_structure_stop_mirrors_for_a_short`: `mirror(` the bars of test 1 `)` with
   `[run(T0 + 600, perm="SHORT")]` under C3: `entry == pytest.approx(98.75)`, both legs `"stop"` at
   `101.25`, `net == pytest.approx(-135.0)`.
3. `test_structure_stop_never_goes_under_eight_ticks`: `_signal_tape(0.5)` under C3:
   `stop_distance == pytest.approx(2.0)` and `trade.micros == 12`.
4. `test_structure_stop_never_goes_past_the_base_stop`: `_signal_tape(6.0)`; C3's
   `stop_distance` equals C1's on the same bars (`pytest.approx(3.857142857)`) and
   `trade.micros == 6`.
5. `test_structure_stop_takes_the_two_micro_minimum_over_the_risk_target`: `tape(rng=30.0)` under
   C3: `stop_distance == pytest.approx(16.25)`, `trade.micros == 2`, `r ==
   pytest.approx(-4.5 / 162.5)`.
6. `test_c4_sizes_the_add_on_the_structure_stop`: `S.simulate("ES", _ADD_RUNS_D, _add_tape_d(), [],
   **C4)`: `trade.legs[0]` is `"tp1"` at `105.25` with 5 micros; one add with `stop_distance ==
   pytest.approx(2.25)` and two legs of 5 micros each, reason `"stop"` at `101.25`;
   `trade.micros == 20`; `exit_time == T0 + 2460`; `net == pytest.approx(-45.0)`; `r ==
   pytest.approx(-0.4)`.
-> verify: engine tests `6 failed, 86 passed`, each failure
`TypeError: simulate() got an unexpected keyword argument 'structure_stop'`. Commit the test file
alone.

**Step 1.5 (green, C3 and C4).** Behaviour per DC-4 and DC-5: module constant
`RISK_USD = 121.0` beside `REPLAY_DISCOVERY_LAST`; `simulate` keyword
`structure_stop: bool = False`. When set, after the C1 distance is computed: level, raw
distance, `min(max(raw, floor), C1 distance)`, and for a first entry
`micros = max(CONTRACTS, floor(RISK_USD / (distance x point_value) + 1e-9))`; the first entry's
`_Order` carries those micros instead of `CONTRACTS`. An add keeps DC-3's sizing formula, now on
`pos.orders[0].micros` (Step 1.1), with the add's own structure distance.
-> verify: engine tests `92 passed`; lint clean; fingerprint diff empty with `N = 21`.

**Step 1.6 (red, C5).** Add three test functions (five test ids). Test-file constant
`C5 = {"no_bias": True, "exit_on_flip": False}`.
1. `test_no_bias_control_trades_the_candle_colour_whatever_the_run_says`, parametrized over
   `(perm, status)` in `("SHORT", "answered")`, `("NONE", "answered")`, `(None, "failed")`: with
   `[run(T0 + 600, perm=perm, status=status)]` on `tape()`, C5 gives one LONG trade with
   `entry == pytest.approx(101.25)` and `net == pytest.approx(-4.5)`, while C1 on the same input
   gives no trade.
2. `test_no_bias_control_has_no_flip_exit`: `S.simulate("ES", _HOLD_RUNS, _hold_tape(), [], **C5)`
   gives one trade with both legs `"data_end"` at `100.0`, `exit_time == T0 + 4200`, `net ==
   pytest.approx(-14.5)`, and `skips["position_open"] == 1`.
3. `test_no_bias_control_rearms_by_the_trade_side`: after the LONG stop-out of `doji_stop_tape`,
   (a) `doji_stop_tape([(101.0, 100.5), (100.5, 100.0)])` under C5 gives two trades, the second a
   SHORT with `fill_time == T0 + 1500` and `entry == pytest.approx(99.75)`;
   (b) `doji_stop_tape([(101.0, 101.5), (101.5, 102.0)])` gives one trade;
   (c) `doji_stop_tape([(101.0, 100.5), (100.5, 101.0), (101.0, 101.5)])` gives two trades, the
   second a LONG with `fill_time == T0 + 1800`.
-> verify: engine tests `5 failed, 92 passed`, each failure
`TypeError: simulate() got an unexpected keyword argument 'no_bias'`. Commit the test file alone.

**Step 1.7 (green, C5).** Behaviour per DC-7: `candidate_signals` gains
`any_side: bool = False` (every period matches both sides when set); `simulate` keyword
`no_bias: bool = False` passes `any_side=no_bias`, skips the permission check when set, and uses
`sig.side` as the episode for `_rearmed` and for `prior` when set (`tl.episode_at(fill_time)`
otherwise, as today).
-> verify: engine tests `97 passed`; lint clean; fingerprint diff empty with `N = 24`.

### Phase 2: the forward reading and part C

**Step 2.1 (red).** Add seven tests.
1. `test_analyse_carries_the_five_cases_on_gc_and_nq_only`: `S.Data(runs={"GC": [run(T0 + 600)],
   "ES": [run(T0 + 600)]}, bars={"GC": tape(), "ES": tape()}, events=[])`. Assert
   `list(analysis.cases) == ["C1", "C2", "C3", "C4", "C5"]`, every value's keys are `["GC"]`,
   `analysis.cases["C1"]["GC"].trades == analysis.base["GC"].trades`, every
   `analysis.forward[name] == {}`, and `analysis.forward_sessions == []`.
2. `test_forward_runs_are_simulated_apart_from_the_in_sample_runs`: `T2 = T0 + 9 * 3600`; bars
   `tape(tail=0) + flat_buckets(T0 + 600, 106, 101.0) + bucket(T2, 101.0, 101.5) + bucket(T2 + 300,
   101.5, 102.0) + flat_buckets(T2 + 600, 6, 102.0)` for both GC and ES; runs
   `{"GC": [run(T0 + 600)], "ES": [run(T0 + 600)]}`; `forward_runs={"GC": [run(T2 + 30,
   as_of=T2)]}`. Assert, for C1 and C5: in-sample GC fill times `[T0 + 600]`; forward GC fill
   times `[T2 + 600]` with entry `pytest.approx(102.1)`; `forward_sessions ==
   [date(2026, 10, 15)]`; base GC fill times `[T0 + 600]` (P19).
3. `test_forward_runs_on_an_in_sample_session_are_refused`: runs `{"GC": [run(T0 + 600)]}`,
   `forward_runs={"GC": [run(T0 + 900)]}`, bars `{"GC": tape()}`: `S.analyse` raises
   `ValueError` whose message contains `2026-10-14`.
4. `test_portfolio_stats_follow_the_dashboard`: trades `_trade(300, -100.0, -1.0)`,
   `_trade(100, 200.0, 2.0)`, `_trade(200, -50.0, -0.5)`, `_trade(400, 0.0, 0.0)`. Assert
   `trades == 4`, `return_pct == pytest.approx(0.005)`, `max_dd_usd == pytest.approx(150.0)`,
   `max_dd_pct == pytest.approx(150.0 / 10200.0)`, `total_r == pytest.approx(0.5)`,
   `win_rate == pytest.approx(0.25)`, `profit_factor == pytest.approx(200.0 / 150.0)`; and
   `S.portfolio_stats([])` is None. (Exit order is 100, 200, 300, 400: the peak is 10,200 after
   the first and the low 10,050 after the third.)
5. `test_beats_needs_more_total_r_pooled_and_in_each_half`: build `Simulation`s from `_trade`
   with `dataclasses.replace(..., session=date(2026, 9, 22))` for discovery and the default
   session 2026-10-14 for holdout. Arms, each `beats(a, b, S.REPLAY_DISCOVERY_LAST)`:
   a (discovery +2.0R, holdout +1.0R) over b (+1.0, +0.5) is True; a (+3.0, -1.0) over b
   (+0.5, 0.0) is False (pooled higher, holdout lower); a over itself is False (strict).
6. `test_confirms_reads_only_from_eleven_forward_sessions`: `sessions` lists of 10 and of 11
   distinct dates. With 10, `confirms(a, b, sessions) is None` whatever the trades. With 11:
   a = two trades of +0.5R, b = one trade of +0.5R gives True; a total +1.0R against b total
   +2.0R gives False; a total -0.5R against b total -1.0R gives False (a's mean is not above 0).
7. `test_render_appends_part_c_with_the_forward_block`: render the analysis of test 2's data with
   `n_perm=20, discovery_last=S.REPLAY_DISCOVERY_LAST`. Assert `"## Part C" in text`, that the
   text before `"## Part C"` equals the render of the same data without `forward_runs` up to the
   same marker (forward runs leave Parts A and B unchanged), and that `"2026-10-15"` appears after
   the marker.
-> verify: engine tests `7 failed, 97 passed`. Failures: test 1
`AttributeError: 'Analysis' object has no attribute 'cases'`; tests 2, 3, 7
`TypeError: Data.__init__() got an unexpected keyword argument 'forward_runs'`; tests 4, 5, 6
`AttributeError: module ... has no attribute 'portfolio_stats'` (and `'beats'`, `'confirms'`).
Commit the test file alone.

**Step 2.2 (green).** Behaviour per DC-8 to DC-11:
- Constants beside `RISK_USD`: `CASE_PRODUCTS = ("GC", "NQ")`; `CASES`, an ordered tuple of
  `(name, keywords)` pairs exactly as in `$SP/c3/fingerprint3.py` `PLAN_CASES` (C1 `{}`; C2 the
  three add keywords; C3 `structure_stop`; C4 both; C5 `no_bias` with `exit_on_flip=False`);
  `START_EQUITY = 10_000.0`; `FORWARD_MIN_SESSIONS = 11`.
- `Data` gains `forward_runs: dict[str, list[Run]] = field(default_factory=dict)` as its last
  field. `Analysis` gains, after `adds_tight`, `cases: dict[str, dict[str, Simulation]]`,
  `forward: dict[str, dict[str, Simulation]]`, `forward_sessions: list[date]`.
- `analyse`: first, the overlap guard (DC-8) over the session dates (`session_date` of
  `generated_at`) of every run in `data.runs` and in `data.forward_runs`; its `ValueError`
  message lists the shared dates with `date.isoformat()` (a `repr` of a `date` doesn't contain
  `2026-10-14`, and test 3 then fails; measured on the planner's reference); then the existing
  work unchanged; then `cases` and `forward` per
  `CASES` over the `CASE_PRODUCTS` present in `data.runs` and in `data.forward_runs`
  respectively; `forward_sessions` sorted.
- `PortfolioStats` and `portfolio_stats` per DC-10; `beats` and `confirms` per DC-9, both taking
  the per-product `Simulation` dicts and pooling every product in them.
- `render` appends Part C per DC-11 after the last existing line, before the final join. Parts A
  and B are not edited. Case labels: "C1 base", "C2 adds only after TP1, stops never loosen",
  "C3 structure stop, $121 risk", "C4 C2 and C3", "C5 no-bias control (candle colour, no flip
  exit)".
- `main` gains `--forward-runs PATH`; when given, it reads that file with `read_runs`, sets it on
  the loaded data with `dataclasses.replace(data, forward_runs=...)`, and names the file in the
  report's source text.
-> verify: engine tests `104 passed`; lint clean; fingerprint diff empty with `N = 30` (the tool
now reads `Analysis.cases`, prints no "absent" line, and adds `forward sessions: []` and five
`forward Cn: trades 0` lines, which are the reference's lines 25 to 30).

### Phase 3: the replay arguments

**Step 3.1 (prefactor).** Extract `parse_args(argv: list[str] | None = None) ->
argparse.Namespace` from `main`, holding the parser and its four arguments unchanged; `main`
calls it. Touch no test file.
-> verify: replay tests `21 passed`; lint clean.

**Step 3.2 (red).** Add four tests to the replay test file (all measured on the planner's
reference copy, `$SP/c3/replay_ref.py` with `$SP/c3/test_ref_replay.py`: 4 passed there, 4 failed
on HEAD).
1. `test_marks_take_a_product_list_and_keep_its_order`:
   `replay.build_marks(datetime(2026, 10, 21, 0, 0, tzinfo=UTC), date(2026, 10, 20),
   date(2026, 10, 20), products=("GC", "NQ"))` gives 46 GC marks, 45 NQ marks and no ES mark, and
   the first mark time carries `["GC", "NQ"]` in that order.
2. `test_parse_args_defaults_are_todays_constants`: `replay.parse_args([])` gives `newest ==
   date(2026, 10, 19)`, `oldest == date(2026, 7, 20)`, `tuple(products) == ("GC", "ES", "NQ")`,
   `output == replay.DEFAULT_OUTPUT`, `budget_usd == 17.0`.
3. `test_parse_args_reads_the_forward_launch`: `["--oldest", "2026-10-20", "--newest",
   "2026-10-30", "--products", "GC", "NQ", "--output", "fwd.jsonl", "--budget-usd", "5"]` gives
   those dates as `date` objects, `list(products) == ["GC", "NQ"]`, `output == "fwd.jsonl"`,
   `budget_usd == 5.0`.
4. `test_main_passes_the_dates_and_products_to_the_replay`: `monkeypatch.setattr(replay.models,
   "_chat", replay.models._chat)` (so `main`'s assignment is undone after the test), and
   `monkeypatch.setattr(replay, "_replay", fake)` where `fake` is an `async def` that records its
   `marks` argument. `replay.main(["--oldest", "2026-10-20", "--newest", "2026-10-20",
   "--products", "GC", "NQ"]) == 0`; the recorded marks hold products `{"GC", "NQ"}`, sessions
   `{date(2026, 10, 20)}`, and 91 marks. (`main` reads the clock for its start time; every
   session-10-20 mark is in the past on 2026-10-21 and after, so the result is fixed.)
-> verify: replay tests `4 failed, 21 passed`. Failures: test 1
`TypeError: build_marks() got an unexpected keyword argument 'products'`; tests 2 and 3
`AttributeError: 'Namespace' object has no attribute 'newest'` (after the prefactor); test 4
`SystemExit: 2` (argparse refuses the unknown arguments). Commit the test file alone.

**Step 3.3 (green).** Behaviour per DC-12: `parse_args` gains `--newest` and `--oldest`
(`type=date.fromisoformat`, defaults `NEWEST`, `OLDEST`) and `--products` (`nargs="+"`,
`choices=PRODUCTS`, default `list(PRODUCTS)`); `build_marks` gains
`products: tuple[str, ...] = PRODUCTS` and uses it for the hours lookup and the interleave loop;
`_dry_run` takes the products tuple and loops over it; `main` passes `args.newest`,
`args.oldest`, `tuple(args.products)` to `build_marks` and the tuple to `_dry_run`.
-> verify: replay tests `25 passed`; lint clean.

### Caller steps (not the implementer's)

- **C-1, gates.** `PYTHONPATH=src python -m pytest tests -q` against the pre-change baseline,
  `python -m ruff check --no-cache src scripts tests`, and `python scripts/vale_changed.py` for
  this plan and the records.
- **C-2, records.** Allocate the next `Dnnn` and write the row and the parent `**AMENDED:**` line
  from "Records" below, in one path-scoped commit (the contract-freeze hook checks the parent
  file).
- **C-3, in-sample run.** `PYTHONPATH=src python scripts/bias_backtest.py --runs
  D:/booksmart-data/research/bias_replay_2026-10-19.jsonl --out <results file>`; Part C's
  in-sample numbers must equal the reference (P14) except where bars stored after the pickle was
  frozen differ, which P12 bounds; a difference in a C line is investigated before it is read.
  The results file is the caller's (`tasks/bias-backtest-cases3-results-2026-10-21.md` by the
  cases2 precedent). The dashboard export (`$SP/biasdash/export.py`, a scratch file) needs its
  `CASES` tuple to read `an.cases` with `sims.get` for the missing ES.
- **C-4, forward launch** (the go covers it). Copy and launch as in
  `tasks/bias-replay-impl-report-2026-10-19.md` lines 106 to 127, with this launch line instead:
  `... python /tmp/replay/scripts/bias_replay.py --oldest 2026-10-20 --newest <last completed
  session> --products GC NQ --budget-usd 5 --concurrency 4 --output
  /app/data/research/bias_replay_forward_2026-10-20.jsonl >>
  /app/data/research/bias_replay_forward_2026-10-20.log 2>&1`. Launch outside `is_peak` hours.
  A later launch with a later `--newest` on the same file resumes and adds only the new marks.
- **C-5, forward reading.** Once 11 forward sessions exist (2026-11-03 on today's calendar): C-3's
  command plus `--forward-runs D:/booksmart-data/research/bias_replay_forward_2026-10-20.jsonl`.
  Before then the forward block prints "not read" and is not a result.
- **G1, gated on the operator's yes: the pre-09-21 replay.** Not covered by the go (DC-14).
  Launch line `... --oldest 2026-07-20 --newest 2026-09-18 --products GC NQ --budget-usd 11.50
  --output /app/data/research/bias_replay_pre_2026-09-21.jsonl`. Its reading needs a delta plan
  (bars before `BARS_FROM`, the two-contract `load` exit) written after the yes.

## Risks and escalation

**High-risk surface: none.** Both files are research scripts under `scripts/`. They don't touch
the live trading or emission path, a schema, a migration, concurrency in the product, or
production data; the engine reads Postgres through `psql` and writes only its report. The replay
spends API budget, which DC-13 caps per file. The full mutation routine therefore doesn't apply;
the committed red-then-green pairs are the bar.

Stops for the implementer (report, don't work around):
- A fingerprint difference at any step. The hashes are the reference engine's, so a difference
  means the code doesn't do what DC-2 to DC-11 say, or the reference is wrong; either way the
  planner or the caller decides, not the implementer.
- An existing engine or replay test fails at any step, or any existing test needs an edit to an
  assert. The prefactors (Steps 1.1, 3.1) touch no test file by design (P3, P29).
- A red test passes before its green step, or fails with a message other than the one Steps
  names.

Risks for the caller:
- **The scratchpad can vanish** (it is session storage). The fingerprint check, the reference
  engines and the pickle live there. If it is gone, the tests still decide done; the fingerprint
  check is then lost, and the in-sample run (C-3) is compared with P14 and P36 by its printed
  numbers instead of by hash.
- **A contract roll inside the forward window** makes `load` exit ("more than one contract on the
  tape", `scripts/bias_backtest.py:1442-1444`). Nothing in this plan measures when the next GC or
  NQ roll lands in `minute_bars`; if C-5 exits with that message, the forward reading needs the
  same `load` change as G1's delta plan, and that is a new plan, not a patch here.
- **The forward replay runs the tree's `src` at launch** (the copy into `/tmp/replay`). Since the
  10-19 replay's source the only change on that path is `68429179`, failure handling only (P28).
  A later commit under `src/booksmart/outlook`, `src/booksmart/products`, `skills/` or
  `config/templates` before a resume would mix two prompt versions in one forward file; check
  `git log --since=2026-10-18 -- <those paths>` before each resumed launch.
- **The candidate rule was written after the reference run** (DC-9). The forward block is the
  only confirmation, and it is not sliced by time.
- **A session in progress** is replayed in part if `--newest` names it; use the last completed
  session (C-4).

Escalation: none of the decisions needs the operator except G1 (the pre-09-21 spend). If the
forward block, once read, confirms a candidate, adopting it in the live strategy is a separate
decision that changes what the trader receives, and that decision is the operator's.

## Records

Drafts for the caller (C-2). Nothing here is written by the implementer.

**Decision row** (`docs/work-inventory.md`, next free number at commit time; D652 at planning
time):

> **Dnnn** The 30m bias backtest gains Part C: five pre-named cases on GC and NQ (C1 the base;
> C2 adds only after the first entry's TP1, stops never loosen; C3 a structure stop one tick
> beyond the two signal candles, floor 8 ticks, cap the base stop, sized to $121 a trade rounded
> down with a 2-micro minimum; C4 both; C5 a no-bias control that takes the candle colour's side
> with the flip exit off), a forward reading of a second replay file (sessions 2026-10-20 and later,
> confirmed only from 11 sessions), and date and product arguments on the replay. 2026-10-21,
> operator go ("proceed with all steps") on my plan; ES dropped by the operator. Rejected: DE-82's
> add-sizing rules, nearest-micro rounding, per-product risk targets, skipping trades over the
> risk target, stop-and-reverse and the real bias flip in the control, and a significance bar on
> confirmation. Rules and tests: `tasks/bias-backtest-cases3-plan-2026-10-21.md`.

**Parent CONTRACT line** (`tasks/bias-backtest-2026-10-19.md`, under the D651 line, same
commit as the row):

> **AMENDED:** Dnnn Part C reads five pre-named cases on GC and NQ only (C1 base, C2 adds after
> TP1 with stops that never loosen, C3 a structure stop sized to $121 risk, C4 both, C5 a no-bias
> control), on the in-sample replay and, separately, on a forward replay file starting 2026-10-20 that
> only confirms; Parts A and B are unchanged; rules and tests in
> `tasks/bias-backtest-cases3-plan-2026-10-21.md`.

## Working notes

`$SP` below is `C:/Users/TATEND~1/AppData/Local/Temp/claude/C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal/44364e19-e80a-4699-8b9c-3ea701a103a3/scratchpad`.

- Read at 3477ef02: the brief; `tasks/bias-backtest-optimise-2026-10-21.md`;
  `tasks/bias-backtest-optimise-2026-10-21/optimise_probe.py`; `scripts/bias_backtest.py` (all);
  `scripts/bias_replay.py` (all); `tasks/bias-backtest-cases2-plan-2026-10-20.md`;
  `tasks/bias-replay-impl-report-2026-10-19.md`; `tasks/bias-backtest-2026-10-19.md` (CONTRACT,
  Rules); DE-82 (`docs/work-inventory.md:902`) and D650 (`:598`); `src/booksmart/outlook/loader.py:78-243`.
- Engine facts: `simulate` sizes the first entry at `CONTRACTS` (2) and an add at
  `floor(CONTRACTS x first stop / add stop)`, at least 1 (`scripts/bias_backtest.py:767-770`); R is
  `net / (head.stop_distance x point_value x CONTRACTS)` (`:678`), so a variable first-entry size
  needs R in `head.micros`. `_walk` places every stop as `price - sign x stop_distance` from the
  fill price `b.open + sign x tick` (`:593-594`). `Signal.index` is bucket k, so the two signal
  candles are `buckets[index - 1]` and `buckets[index]` (`:425-442`). `_slots` gives TP1
  `ceil(m/2)` micros and TP2 `floor(m/2)` (`:527-532`).
- The `same_run` and `add_cap` refusals, the D650 add rule, and the `never_loosen` stop rules
  (D651) are already in the engine; C2 needs only a new "TP1 first" refusal.
- Fill can be later than the signal's end: `fill_time = max(sig.end, ceil(run.generated_at))`
  (`:727`), and `candidate_signals` accepts a pair that closes before the run was generated
  (`:437`, the run's `as_of` bound only). So the fill price can be away from the two candles.
- Replay file 2026-10-19 (measured below in Premises): 2,852 rows, $7.965, $0.00279 a row; GC
  $0.1289 and NQ $0.1294 a session, 45 to 46 rows a session each.
- Marks before 09-21 under the current skip lists: GC 1,978 over 43 sessions, NQ 1,845 over 41,
  $10.67 at the measured mean row cost. Marks for session 10-20: GC 46, NQ 45.
- Tape before 09-21 (`$SP/cases3_tapecov.txt`, `scripts/tape_coverage.py --since 2026-07-19
  --until 2026-09-22`): front-contract bars at 99 to 101% on every weekday session except GC
  07-29 (90.4%), 07-30 (40.3%), 07-31 (3.6%), the GC roll 08-02/03 (GCQ6 to GCZ6), NQ 09-17
  (91.1%) and 09-18 (NQU6 43.1%, NQZ6 since 09-17). Two contracts per product inside the window.
- Book snapshot hours and large prints per session (`$SP/cases3_bookprints.txt`): in the 21
  replayed sessions, 22 to 23 snapshot hours on 41 of 42 product-sessions (GC 10-14 at 20, NQ
  09-21/22 at 22) and prints on every one. Before 09-21: snapshot hours under 12 on GC 07-31,
  08-03, 08-12, 08-19 (4), 08-20 (9) and NQ 08-03, 08-12, 08-19, 08-20; GC prints 0 on 07-31 and
  08-03, 1 on 07-30; NQ prints 0 on 09-18.
- Baselines at 3477ef02 (HEAD later 448879c2, which adds only `tasks/bias-formation-2026-10-21.md`):
  engine tests 83 passed, replay tests 21 passed (104 together); ruff clean on the four files; last
  engine commit 925d8607.
- Fingerprint at HEAD on `$SP/cases3_data.pkl` (runs ES 944, NQ 944, GC 964; bars to
  2026-10-21T00:31Z; 22 events): the seven existing cases and both touch lines equal the cases2 P2
  hashes (Premises P2 below). The bars run a day past the cases2 pickle and nothing moved, because no
  in-sample trade exits after 2026-10-19 22:00Z (`$SP/cases3_sizing_probe.md`, last 4 lines).
- C3 sizing probe on the 243 base GC+NQ trades (`$SP/cases3_sizing_probe.py`, output
  `$SP/cases3_sizing_probe.md`): C1's 1R at 2 micros median $111.0 GC, $118.2 NQ, mean $121.0
  both; structure distance median 88.3% of C1's, raw over the cap 93 of 243, under the floor 0;
  single $121 target with floor rounding gives realised risk mean $116.9, median $110, micros mean
  3.0, max 13, and the 2-micro minimum is above $121 on 61 of 243; nearest rounding gives mean
  $129.0; per-product targets 111/118 give mean $113.4 (floor) and $124.4 (nearest).
- Reference engine (scratch only, never in the repo): `$SP/c3/make_engine.py` writes
  `$SP/c3/engine_ref.py`, HEAD plus this plan's design. It passes all 83 existing tests
  (`$SP/c3/test_ref_engine.py`, the test file pointed at it) and reproduces the nine existing
  fingerprint lines byte for byte (`$SP/c3/ref_fingerprint.txt`). Its Part C lines are Premises
  P14. `$SP/c3/fingerprint3.py` is the cases3 fingerprint: existing cases, then C1 to C5 (from
  `Analysis.cases` when present, otherwise built from the plan's case table for each case whose
  keywords `simulate` accepts), each with a portfolio line in the dashboard's definitions.
- Red-test tapes on the reference engine: `$SP/c3/tape_probe.py`, output `$SP/c3/tape_probe.txt`
  (Premises P15 to P19).
- Dashboard metric definitions (`$SP/biasdash/index.html:231-282`): $10,000 start; trades sorted by
  exit; equity moves by each trade's net at its exit; max drawdown is the largest fall from a running
  high, in dollars and as a fraction of that high; win rate is net > 0; profit factor is gross
  winning dollars over gross losing dollars; return is end equity over start less one.
- Record: the highest decision number in `docs/work-inventory.md` is D651 (grep of `**D6[5-9][0-9]**`
  printed D650 and D651 only); DE-82 (`:902`) holds three add-sizing rules not run, none pre-named
  for C2.
- `68429179` (2026-10-20, after the replay's source commit `8c65588b`) is the only change since
  2026-10-18 under `src/booksmart/outlook`, `src/booksmart/products` and `scripts/bias_replay.py`; it
  changes only how a dropped connection fails over. Nothing under `skills/`, `config/templates` or
  `config/profiles` changed since 2026-10-18.
- Ruled out: a structure stop on `tape()`-style tapes with the minimum binding at ES prices needs
  `rng=30` (16.25 points); smaller ranges size above 2 micros (probe lines "C3 rng 30").

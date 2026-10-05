# Leg L2e report: the replay script, and the two fixes before it

Worktree `bs-vp-upgrade`, branch `vp-upgrade`, started at `5d7b89ef`. Plan:
`tasks/vp-upgrade-implementation-2026-09-22.md`, lines 947 to 1065, under
"How a leg is run" at lines 246 to 263 with the brief's overrides.

## 1. The shell check

First command run, per the brief:

```
PS C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade> $PSVersionTable.PSVersion.Major
5
```

The shell is PowerShell 5, so the leg ran. The second precondition also held: `git rev-parse --short HEAD`
printed `5d7b89ef`, and `git status --short` listed only the four briefs and the four L1 message files, all
untracked.

## 2. The two small fixes, steps A and B

### Step A, `near_matches` counts one direction only

The plan at line 744 says a near match is a key that "agrees on everything but a minute exactly one
minute away". `_one_minute_apart` accepted only a replayed key one minute LATER than the stored one, so
a replayed key one minute earlier was missed.

Red, after adding `assert near_matches([c], [b]) == 1` to
`test_a_key_one_minute_away_is_a_near_match_and_its_partner_answers_once`:

```
..............................F                                          [100%]
1 failed, 30 passed in 0.47s
```

The failing line, exactly as the brief predicted:

```
>       assert near_matches([c], [b]) == 1
E       AssertionError: assert 0 == 1
E        +  where 0 = near_matches([EpisodeKey(instrument='GCZ6', side='LONG', verdict='PROMOTED', minute=datetime.datetime(2026, 9, 10, 14, 6, tzinfo=datetime.timezone.utc))], [EpisodeKey(instrument='GCZ6', side='LONG', verdict='PROMOTED', minute=datetime.datetime(2026, 9, 10, 14, 5, tzinfo=datetime.timezone.utc))])

tests\research\test_acceptance_replay.py:524: AssertionError
```

Green, after wrapping the delta in `abs()`:

```
...............................                                          [100%]
31 passed in 0.24s
```

### Step B, one `NEW_YORK`, not two

`acceptance_scoring.py` defined its own `NEW_YORK = ZoneInfo("America/New_York")` beside a copy it
already imported from `acceptance_replay`. The `from zoneinfo import ZoneInfo` line and the
`NEW_YORK = ...` line came out and `NEW_YORK` joined the existing
`from .acceptance_replay import ...` line in sorted position. Nothing else changed.

The count was taken first, and is the same after:

```
...........................                                              [100%]
27 passed in 0.27s     before
27 passed in 0.20s     after
```

```
PS> python -m ruff check --no-cache src/booksmart/research/acceptance_scoring.py
All checks passed!
```

## 3. The commits

| sha | subject |
| --- | --- |
| `28362def` | `test(vp): pin a near match a minute earlier` |
| `84408328` | `fix(vp): count a near match in either direction` |
| `b48e6cc1` | `refactor(vp): import the scoring module's New York zone` |
| `469fa87d` | `test(vp): pin the replay script's helpers` |
| `693d5dfe` | `test(vp): correct the tie and bar spread expectations` |
| `e7eeb155` | `feat(vp): add the acceptance replay script` |

Full shas: `28362def95034ad5246bfe29c5454e0fb2da5eeb`,
`84408328937c937fc5ea2b203e787f0d5d54112e`, `b48e6cc16c274f34eb3f09ef3b8a7da9fde10a1c`,
`469fa87dd5c845c1f47dd3a5568af20897dd7665`, `693d5dfe954cc9b8021c2d8e23977523466406cf`,
`e7eeb155cf264226f19a6d291fcd8a5127b9141c`.

`693d5dfe` is not a commit the brief asked for. See section 6.

No mutant survived, so no fourth-form `test(vp): kill the ... mutant` commit was written.

## 4. Verify output

Every command was run from the worktree root in the brief's form, with `PYTHONPATH` unset:
`python -m pytest -o pythonpath=src <test file> -q -p no:cacheprovider`, and
`python -m ruff check --no-cache <the files changed>`.

### Red, before `469fa87d`

Eleven tests, one per plan row at lines 1056 to 1060 plus the bar helper, and the module was the
stub with every pure helper's body `raise NotImplementedError` and the refusal not wired up.

```
FFFFFFFFFFF                                                              [100%]
11 failed in 0.38s
```

The names:

```
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_a_live_close_is_preferred_over_the_bar_close
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_a_minute_with_no_live_trade_closes_on_the_bar_close
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_a_minute_with_neither_close_is_profile_only
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_a_close_only_minute_still_becomes_a_tape_minute
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_the_busiest_instrument_keeps_the_day_and_a_tie_goes_to_the_last_name
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_a_bar_minute_becomes_prints_with_no_live_close
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_current_cme_day_start_reads_summer_and_winter
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_current_cme_day_start_keeps_the_boundary_minute_inclusive
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_parity_universe_splits_on_the_replayed_cme_day_and_instrument
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_precision_eligible_needs_the_stored_span_and_a_live_minute
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_main_refuses_to_run_with_a_volume_profile_variable_set
```

Ten end at the stub they called, which is the whole of the red module's new behaviour:

```
    def assemble_sessions(
        print_rows: list[dict[str, str]], close_rows: list[dict[str, str]], bar_rows: list[dict[str, str]],
    ) -> list[Session]:
        """One CME day per kept instrument, with every minute of its tape."""
>       raise NotImplementedError
E       NotImplementedError

scripts\replay_value_area_acceptance.py:37: NotImplementedError
```

The eleventh, the refusal, fails on the refusal not happening, as the brief allows:

```
>           assert main(["--phase", "parity", "--product", "GC"]) == 2
E           AssertionError: assert 0 == 2
E            +  where 0 = main(['--phase', 'parity', '--product', 'GC'])
```

None of the eleven is an import error. The red commit's imports are narrowed to the signatures, so
ruff's `F401` would have refused them otherwise; the full set arrived with `e7eeb155`.

### Green, after the two corrections and before `e7eeb155`

```
...........                                                              [100%]
11 passed in 0.60s
```

```
PS> python -m ruff check --no-cache scripts/replay_value_area_acceptance.py tests/scripts/test_replay_value_area_acceptance.py
All checks passed!
```

### The other two files, on the final tree

```
PS> python -m pytest -o pythonpath=src tests/research/test_acceptance_replay.py -q -p no:cacheprovider
31 passed in 0.24s
PS> python -m pytest -o pythonpath=src tests/research/test_acceptance_scoring.py -q -p no:cacheprovider
27 passed in 0.20s
```

```
PS> python scripts/replay_value_area_acceptance.py --help
usage: replay_value_area_acceptance.py [-h] --phase
                                       {parity,fit,holdout,r8,bar}
                                       [--product {GC,ES,NQ,all}] [--out OUT]

Replay the value-area acceptance tracker over stored tape. READ-ONLY.

options:
  -h, --help            show this help message and exit
  --phase {parity,fit,holdout,r8,bar}
  --product {GC,ES,NQ,all}
  --out OUT
help exit: 0
```

### After the mutation pass, on the restored tree

```
...........                                                              [100%]
11 passed in 0.45s
```

`git diff --stat` printed nothing after every one of the four restores, and
`git status --porcelain -- src scripts tests` printed nothing after the last.

### The prose gate could not run

`python scripts/vale_changed.py` stops with `E100 [loadStyles] Runtime error: style 'Google' does not
exist on StylesPath`, which is the `vale sync` step of the install in AGENTS.md not having been run on
this host. It is not a finding about this report, and it is not something this leg can fix without a
network install, so it is recorded here rather than left unmentioned.

## 5. The mutation pass

Run after `e7eeb155` was committed, all four mutants from the plan's lines 1061 and 1062, each applied
with one `Edit` to the committed script, each followed by the file-scoped pytest, then restored with
`git checkout HEAD -- scripts/replay_value_area_acceptance.py`.

| Mutant | Change | Tests that failed | Verdict |
| --- | --- | --- | --- |
| M1 | `assemble_sessions` writes the bar close after the live one, so the bar close wins where both exist and every live close reads `live=False` | `test_a_live_close_is_preferred_over_the_bar_close`, `test_a_minute_with_no_live_trade_closes_on_the_bar_close` (2 failed, 9 passed) | killed, and by one test more than the plan predicted |
| M2 | the tie in `_busiest_by_day` goes to the name that sorts FIRST, as `max` keyed on `(volume, negated ords)` | `test_the_busiest_instrument_keeps_the_day_and_a_tie_goes_to_the_last_name` (1 failed, 10 passed) | killed, as predicted |
| M3 | `current_cme_day_start` at 16:00 New York | `test_current_cme_day_start_reads_summer_and_winter`, `test_current_cme_day_start_keeps_the_boundary_minute_inclusive` (2 failed, 9 passed) | killed, by both of the function's rows |
| M4 | the `VOLUME_PROFILE_` refusal removed from `main` | `test_main_refuses_to_run_with_a_volume_profile_variable_set` (1 failed, 10 passed) | killed, but not by the assert it carries |

**No mutant survived.** No test was changed or weakened to kill one, and no test was added.

Two of the four are worth a note, because the plan predicted a smaller blast radius than the tests
delivered, and because M4's kill is not the one its assert would have produced.

- **M1's second failure is the `live` flag, not the close.** The mutant swaps which row is written
  last, so a minute with both closes now takes the bar's price AND carries `live=False`. The plan's row
  is about the close, so the test named for the close is the one that also caught the flag going with
  it. `test_a_minute_with_no_live_trade_closes_on_the_bar_close` is the row that pins `live=False` on
  a bar-only minute, and it holds under the mutant because the bar close was already the answer there;
  it fails on the flag, which the bar-only case does reach. Both rows are the plan's.
- **M4 was killed by the mutant walking into the database, not by `assert main(...) == 2`.** The
  failure text was
  `E SystemExit: psql failed (1):`, raised from `scripts/replay_ledger.py:83` inside `query`, because
  with the refusal gone `main` went on to dispatch the parity phase. The brief's shape puts the
  refusal ahead of the return value, so the return-value assert is never reached under this mutant. The
  one database-touching moment of the leg is therefore this probe, and it was a read: the six queries
  are `COPY (...) TO STDOUT`, the exec returned non-zero, and `docker ps` after the restore shows every
  container still up on its pre-leg start time (13 hours, 2 hours for the bridge). The brief's
  instruction to put the refusal first is what makes the shipped `main` safe; the mutant shows the test
  detects its absence for a partly incidental reason, and that is recorded here rather than papered
  over.

## 6. Deviations from the plan and the brief

Ordered by how much they matter to whoever runs the phases.

- **The plan's `live_profile_factory` line numbers had drifted, as the brief said.** `template_path_by_product()`
  keys on `instance.product.upper()` read from each shipped profile (`src/booksmart/products/templates.py:424`),
  so the keys are `GC`, `ES` and `NQ`, which is what `--product` passes and what `get_product` is keyed
  by. The brief asked for the key to be read and not guessed: `config/profiles/gc.yaml` declares
  `product: GC`, `es-draft.yaml` declares `ES`, `nq-draft.yaml` declares `NQ`, and
  `template_path_by_product()` raises on a duplicate, so a fourth profile for one of the three is a
  loud failure rather than a silent one. The drifted lines are `src/booksmart/main.py:2257-2258` for the
  template load and `:2602-2606` for the profile build, both confirmed by reading them.
- **The fit and holdout windows are contract-scoped for ES and NQ only**, per I12's "U6" and "Z6":
  `FIT_CONTRACT` and `HOLDOUT_CONTRACT` filter the rows before assembly, since the SQL filters on
  `left(instrument, 2)` and cannot express a month code. GC is `None` on both, so it reads every gold
  contract in its window and lets the per-day volume rule choose.
- **`_day_start(day)` is 17:00 New York on `day - 1`,** which makes the parity load start
  `2026-09-01T21:00Z` in summer, the instant the plan's line 1027 names. The holdout window opens one
  CME day early, on `_day_start(HOLDOUT_FIRST_DAY - 1 day)`, so the session before the holdout's first
  day is replayed and carries its priors; scoring filters to
  `cme_day(minute.start) >= HOLDOUT_FIRST_DAY`.
- **The plan's "counting them" on the per-day volume rule is a stderr line, not a return value.**
  `assemble_sessions` and `assemble_bar_sessions` both have the plan's `-> list[Session]` signature, so
  the dropped instrument-days are printed (`"{n} sessions kept, {m} instrument-days dropped for
  volume"`) rather than returned. This is `scripts/replay_ledger.load_events`'s own convention for a
  load step. The two share `_busiest_by_day`, so the bar tier's rule is the same rule and a bar
  minute's prints carry its own volume, which is why the bar total needs no separate reading.
- **`Cell.q` is 0.0 on the fixed 150 rung.** `absolute_floors` returns the grid's floors deduped, and
  150 is a rung with no `q` of its own. `Cell.q` is typed `float` and has no way to say "not read off a
  q", so the extra rung is recorded at `q=0.0`; `best_cell` and `_cell_text` both key an absolute cell
  on `floor`, so the value is never read. A q is recovered for the other rungs by asking which `q` in
  `GRID_Q` produced the floor.
- **A product verdict is taken from the `beyond` absolute cell only,** which is I15's sentence, and the
  five "I15 replacement tests" are rendered as a table of spread pairs rather than as one verdict
  each. The fitted-cell replacement needs TWO comparisons (arm 0's spread and the same kind's `beyond`
  spread at 2 and 150), and a table shows both sides of each comparison, which a single verdict column
  cannot. The two rows for `minute` against `beyond` are the fitted cell and the 2/150 cell.
- **The "top five cells per kind" are the eligible ones,** ranked by the same objective `best_cell`
  uses and held to the same 30-decided floor, so the report and the choice cannot disagree about which
  cells were on the table. A cell with an undecided side has no spread and cannot be ranked.
- **`t1` in the R8 phase is read mechanically** off the signal's own outcome rows: a `TARGET_HIT` with
  `target_index` 0 at or before the first `STOP_HIT` is `True`, a stop with no such target is `False`,
  and no outcome rows at all is `None`. I19, which spelled this rule out, was withdrawn with leg L2d,
  and R7 is not dispatched, so the plan's "`t1`" has no other definition to take. The R8 phase is
  report-only (I20, I27), so the reading changes a number nobody acts on.
- **WAITs and signals are grouped by product root, not by raw instrument.** `public.trades.instrument`
  and `public.minute_bars.instrument` are bare (`GCZ6`), while `booksmart_data.signals.instrument` is
  mostly `GCZ6:COMEX` (measured, `tasks/placement-path-parse-plan.md` P28). `product_of` from
  `replay_ledger` maps both forms to the same two letters, and the WAIT's instrument is matched to the
  run's session through it, so a WAIT that names either form reaches the same runs. The report says so
  in its own preamble.
- **`load_bars` is the race series, so it reads every product's bars for the window,** not just the
  one being scored, and `_race_series` filters by `product_of` and by the window's contract. The plan's
  import list names `load_bars`, and its SQL has no volume and no root, so a second read is what that
  shape implies.
- **One test beyond the plan's list.** The plan names tests for five of the six pure helpers and not
  for `assemble_bar_sessions`, yet the bar tier's whole premise is that the approximation agrees with
  the exact tier, and nothing else covers a bar minute's prints. `test_a_bar_minute_becomes_prints_with_no_live_close`
  is that row: it pins `live=False`, the bar close as the close, the remainder contract landing on the
  price nearest the close, and the zero-volume price dropped. `live_profile_factory` is the one helper
  still with no test of its own, and it is not testable as a pure helper: I22 is the requirement that
  its output is printed in every report, and that is where its two loader calls are exercised.
- **Eleven tests, not eight.** The plan's list is five rows for `assemble_sessions`, two for
  `current_cme_day_start` read as one function with three cases, one each for `parity_universe` and
  `precision_eligible`, and the refusal. Splitting "in summer and winter" from "at exactly 17:00 New
  York", and the four close sources from the volume rule, gives eleven names.
- **`693d5dfe` corrects two expectations of mine, committed on its own.** `GCZ6` sorts AFTER `GCG7`
  (the month letter decides, `Z` above `G`), so the first tie row named the wrong winner, and
  `prints_from_bar` puts the remainder contract on the price nearest the close, which for that bar IS
  the close, so the bar row expected it elsewhere. Both were wrong in the red commit and neither was
  visible there, because a test that raises `NotImplementedError` never reaches its own arithmetic. The
  row was rewritten to be decided by the rule and not by a contract name: the volume day now has its
  winner sorting EARLIER than the loser, so volume and the tie-break cannot both produce the same
  answer. Keeping the correction out of `e7eeb155` is what lets that commit be the script alone.
- **The refusal returns 2 from `main`** rather than raising `SystemExit`, and `--help` is parsed before
  the refusal is read, so `--help` exits 0 with a dirty environment. The brief allows either shape; a
  return is the one that makes the test a value comparison.
- **The R8 acceptance list is capped at 20 rows and the signal table at 200** per kind/rule, so a
  product with a long WAIT history produces a report a person can read. The count of everything found
  is printed above each table and is not capped.
- **The bar tier replays the parity window, not the fit window,** for the agreement figure: the exact
  tier is what every other phase used, so that is the window "the exact window" can mean. The re-score
  then runs from `2026-07-01`, the coverage window.

## 7. The tree at the end

Taken after the mutation pass and before this report was committed, which is the only state at which
the report's own commit does not appear in the log.

```
PS> git log --oneline 5d7b89ef..HEAD
e7eeb155 feat(vp): add the acceptance replay script
693d5dfe test(vp): correct the tie and bar spread expectations
469fa87d test(vp): pin the replay script's helpers
b48e6cc1 refactor(vp): import the scoring module's New York zone
84408328 fix(vp): count a near match in either direction
28362def test(vp): pin a near match a minute earlier
```

```
PS> git status --short
?? BRIEF-L1.md
?? BRIEF-L2a.md
?? BRIEF-L2b.md
?? BRIEF-L2e.md
?? l1-msg-1.txt
?? l1-msg-2.txt
?? l1-msg-3.txt
?? l1-msg-4.txt
```

The untracked files are the four briefs and the four L1 message files, which arrived with the dispatch
and were never mine to commit. This leg's message files were deleted after their commits, as the brief
asks. Nothing under `src` or `tests` is outstanding.

## 8. What the dispatching session still owes

- **The five phases.** I18 keeps production reads with the session that answers for them, and the
  brief's override is that this leg never runs one. The only run of the script itself was `--help`.
  Order matters, because each phase refuses on the last one's verdict:
  `parity` (exit 1 on a mismatch, on a product below 0.90, and on a `cross_check` failure),
  `fit` (exit 2 unless `parity.md` ends `PARITY: PASS`, and it writes `fit.json`),
  then **commit `fit.json`**, then `holdout` (exit 2 unless `fit.json` is committed and unchanged),
  then `r8` and `bar`, which are independent of the other three.
- **The full suite.** This leg ran only the three test files its steps named, never the whole tree.
- **`fit.json` committed before the holdout.** That is I17 and the holdout's own refusal, and it is
  the one ordering step the phases cannot do for themselves.

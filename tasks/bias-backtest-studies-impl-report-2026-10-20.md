# Implementation report: bias backtest studies, Steps 1 to 7 (D650)

```
STATUS: complete, Steps 1 to 7 committed; this report is the last commit
LAST UPDATED: 2026-10-20
DONE: step 1 red 8c79fb84; step 2 green ae6487cc; step 3 prefactor 3b7699dd;
      step 4 red d745556e; step 5 green f2fc19fd; step 6 red 92ba006e; step 7 green 166c5b7f
NEXT: caller's gates: full pytest, ruff over src scripts tests, vale_changed, the live run on
      D:/booksmart-data/research/bias_replay_2026-10-19.jsonl
OPEN: none blocking; see "Decided beyond the plan" below
```

Worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal-wt-bias-studies`, branch
`bias-studies`, base `94d34d7670f4245933dc4f8b1a09ec39501de35d` (the first shell check printed this
sha). Files changed: `scripts/bias_backtest.py` and `tests/scripts/test_bias_backtest.py` only.
`git diff 94d34d76 -- tests` has no removed line, so no assert of the 57 baseline tests was edited.

Fingerprint reference printed at step 2 and reproduced unchanged at steps 3, 5 and 7:

```
base: trades 353, total R 27.10, total $ 3327
base: sha256 655d17a85a971db1a54487e876d108c87419731c28a73169137f734c331619b9
variant: trades 337, total R -12.68, total $ -831
variant: sha256 e10828f1ce8327b893ed29851b744466213beed74957c6fa92460366a1977b54
hold: trades 347, total R 11.02, total $ 605
hold: sha256 6b8a9d288a7e77e20d877f3b9cb199ab74a826f6898b8ac635506e77502c8957
```

## Step 1, red: pin the hold case (8c79fb84, `test(bias): pin the hold-through-the-flip case`)

```
test_with_the_flip_exit_off_an_opposite_run_neither_exits_nor_enters
E  TypeError: simulate() got an unexpected keyword argument 'exit_on_flip'
test_with_the_flip_exit_off_the_news_exit_still_fires
E  TypeError: simulate() got an unexpected keyword argument 'exit_on_flip'
test_analyse_carries_the_hold_case
E  AttributeError: 'Analysis' object has no attribute 'hold'
3 failed, 57 passed in 1.54s
ruff: All checks passed!
```

## Step 2, green: the hold case (ae6487cc, `feat(bias): add the hold-through-the-flip case`)

```
60 passed in 0.59s
ruff: All checks passed!
base / variant / hold lines: as in the fingerprint reference above (hold 347 trades, total R 11.02)
```

## Step 3, prefactor: walk positions leg by leg (3b7699dd, `refactor(bias): walk positions leg by leg`)

No test file touched.

```
60 passed in 1.47s
ruff: All checks passed!
base sha256 655d17a8...619b9, variant sha256 e10828f1...7b54, hold sha256 6b8a9d28...c8957 (identical)
```

## Step 4, red: pin the add-on case (d745556e, `test(bias): pin the add-on case`)

```
7 x E  TypeError: simulate() got an unexpected keyword argument 'adds'
1 x E  AttributeError: 'Analysis' object has no attribute 'adds'
8 failed, 60 passed in 1.51s
ruff: All checks passed!
```

## Step 5, green: the add-on case (f2fc19fd, `feat(bias): add the add-on case`)

```
68 passed in 0.93s
ruff: All checks passed!
fingerprint: base, variant and hold sha256 unchanged
```

All eight add-on tests passed on the first green run, so the plan's hand arithmetic for tapes A to E
and the cap test agreed with the engine.

## Step 6, red: pin the $400 account day limit (92ba006e, `test(bias): pin the $400 account day limit`)

```
4 x E  TypeError: simulate() got an unexpected keyword argument 'daily_limit'
3 x E  AttributeError: module 'bias_backtest' has no attribute 'account_touches'
1 x E  AttributeError: module 'bias_backtest' has no attribute 'simulate_account'
8 failed, 68 passed in 1.69s
ruff: All checks passed!
```

## Step 7, green: the $400 account day limit (166c5b7f, `feat(bias): add the $400 account day limit`)

```
76 passed in 0.72s
ruff: All checks passed!
fingerprint: base, variant and hold sha256 unchanged
```

All eight $400 tests passed on the first green run, including the hand-computed touches (-354 then
-414 across GC and ES; the carried position at -400 from the session start; the target filled in the
touch bar at -402) and the fixed-point integration test.

## Smoke on the pickled replay input (not the caller's live run)

`analyse` plus `render(n_perm=20)` on `studies_data.pkl` took 24 s in total, so the 10-minute stop
is far off; the caller's run adds the 10,000-permutation timing sections.

| case | trades | total R |
|---|---|---|
| add-ons, GC / ES / NQ | 106 / 95 / 105 | +14.31 / -10.71 / +5.80 |
| $400 limit, GC / ES / NQ | 154 / 124 / 150 | -0.19 / -26.39 / -19.83 |

Add counts pooled: 306 positions, 73 with 1 add, 28 with 2 adds; adds of 1, 2, 3 micros: 50, 72, 7.
The $400 limit touched 16 of 21 sessions. The render has all five Part B case sections (base,
variant, hold, add-ons, $400). These numbers are for the caller's cross-check only; the live run is the record.

## Decided beyond the plan

- **Add table shape.** D11 says "one table per product"; I wrote one table with a row per product
  plus POOLED (positions, positions with 1 add, with 2 adds, and one column per add size present).
- **Blackout check also guards adds.** The `account_limit` skip sits after the daily-limit check and
  applies to any entry; adds never run in the $400 case, so it changes nothing today.
- **Touch checked at every update minute,** including a trade's `exit_time` (a gap exit can fall
  below the previous bar's extreme), and with a 1e-6 tolerance on the -$400 comparison against
  accumulated float sums.
- **Close value in `account_touches`:** a leg with `time <= bar epoch + 60` counts at its own price,
  otherwise at the bar close. D10 defined the worst value only; the close value is what the session
  baseline reads, and test 6 pins it.
- **Internal structure:** `_Slot`, `_Entry`, `_Order` and `_Position` are private dataclasses; the
  walker returns the entries, exit time (the latest leg time) and data_end; `_trade_of` settles a
  position (net over every leg, R in the first entry's risk) and `_add_refusal` holds D4's checks 1
  to 4.
- **Touch line wording** in `render`: "fires at least as often as it would on a real account".
- **Commit trailer.** The session's attribution reminder asked for a Co-Authored-By line; the brief,
  the global rules and `scripts/hooks/commit-msg` forbid any attribution, so none was added.
- Test helpers added: `_legs`, `_add_legs`, `_held`, `_bars_from`, `_gc_five_minutes`,
  `_es_five_minutes`, `_account_tapes`, `_hold_tape`, `_add_tape_a`; the `sim` helper is unchanged.

## Not run

The full suite, the whole-repo ruff, `vale_changed.py`, `npx tsc -b` and the live run on
`bias_replay_2026-10-19.jsonl` belong to the caller.

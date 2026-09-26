# First screen code review (step 6.3, Decision 17)

```
STATUS: complete
LAST UPDATED: 2026-09-26T19:00:12Z
TOOLS: Bash dead (git rev-parse returned empty, exit 0); PowerShell live (printed 15412d9597280316f19956ce55e09f3326ec10d2). All commands via PowerShell.
RANGE: 543a32df..15412d95 in worktree booksmart-first-screen, branch first-screen. Lines cited against 15412d95.
DONE: read plan (CONTRACT, Premises, Decisions, Risks, Working notes); read five scripts, five tests, imported helpers; 15 reviewer mutants applied and run (all SURVIVED), 2 positive controls KILLED; worktree clean after; Findings 1 to 5, rows 63/69/70 judgement, refuted list written
NEXT: none; caller adjudicates
```

Every line number below resolves with `git -C <worktree> show 15412d95:<path>`. The code is the
plan's blocks byte for byte (blob ids matched at 6.1), so each defect is also a defect in the named
plan block.

**Count: 0 blocker, 2 major, 3 minor (one of them taste).**

## Finding 1 (major): the tests cannot see a look-ahead or a scoring error at the wiring points

**Axes 2 and 4. Measured, mutants applied.** I applied 15 single-edit mutants to behaviour the
89-mutant table does not name, ran the named test files, and reverted each. **All 15 survived.**
Two positive controls through the same harness were killed, so the harness does mutate the code
the tests import (one on an LF file, one on the CRLF `first_screen.py`).

Driver: `<scratchpad>\review_mutants.py` (outside the worktree). Output, verbatim:

```
["prior is the session itself (look-ahead)", "SURVIVED", 0, ["37 passed in 14.55s"]]
["prior is None", "SURVIVED", 0, ["37 passed in 15.16s"]]
["norms include session k (call site)", "SURVIVED", 0, ["37 passed in 17.17s"]]
["level target scored at 2R", "SURVIVED", 0, ["61 passed in 18.86s"]]
["target exit at window end", "SURVIVED", 0, ["61 passed in 17.39s"]]
["stop exit at window end", "SURVIVED", 0, ["61 passed in 18.81s"]]
["mirror keeps the real prior", "SURVIVED", 0, ["18 passed in 7.36s"]]
["mirror keeps the real features", "SURVIVED", 0, ["18 passed in 5.40s"]]
["f1 trigger ignores flow", "SURVIVED", 0, ["18 passed in 7.15s"]]
["a4 drops the defended-low shape", "SURVIVED", 0, ["18 passed in 5.62s"]]
["a5 fires more than once per p", "SURVIVED", 0, ["18 passed in 4.47s"]]
["vwap from close not typical price", "SURVIVED", 0, ["48 passed in 5.22s"]]
["f4 end ignores the median clause", "SURVIVED", 0, ["18 passed in 5.34s"]]
["a5 trend read at s not p", "SURVIVED", 0, ["18 passed in 4.71s"]]
["control ignores the trade's reach (2R always)", "SURVIVED", 0, ["24 passed in 5.20s"]]
STATUS_AFTER: ''
["CONTROL no cost", "KILLED", 1, ["1 failed, 15 passed in 5.57s"]]
["CONTROL pass without tc", "KILLED", 1, ["1 failed, 6 passed in 6.15s"]]
STATUS_AFTER: ''
```

The code as written is correct at every one of these points; I checked each against P3, P7 and
P8. The defect is that nothing would notice if the fix round that follows this review, or any later
edit, broke them. The ones that matter most, by what a silent break would cost:

| mutant | where | what it would do to the result |
|---|---|---|
| prior = `sessions[k]` | `scripts/first_screen.py:162` | A4 and A5 get today's own full-session high and low as a reference: look-ahead into the trigger's future |
| `prior_window(history, k + 1)` | `scripts/first_screen.py:161` | norms include the session being scored: look-ahead in every detector's size test |
| TARGET scored `TARGET_R` | `scripts/first_screen_scoring.py:149` | every F1 and F4 win (level targets) scored at 2 R whatever the level's distance |
| exit at `window[-1].at` | `scripts/first_screen_scoring.py:149`, `:153` | P10 blocks the next 240 minutes after every early win or stop; trade counts change |
| mirror keeps real features | `scripts/first_screen_arms.py:64` | the mirrored side of F4 and A5 reads the real session's signed D15, R15 and 1h trend (F1's pause reads only sizes and a sign product, so F1 is unaffected) |
| mirror keeps real prior | `scripts/first_screen_arms.py:63` | the SHORT side of A4 and A5 never sees a prior-session level |
| control reach = 2 d | `scripts/first_screen_scoring.py:240` | F1 and F4 controls race a different target from the trade |

Why the tests can't see them (mechanism, read from the test files):

- **The stats fixture makes the wiring invisible.** `tests/scripts/test_first_screen_stats.py:77-93`
  builds 26 byte-identical sessions, so every choice of norms window gives the same norms, and A4's
  level is found at the session VWAP (100.0, 0.1 from the candle low) whether the prior session is
  right, wrong, itself or None. So `test_each_half_trades_only_its_own_sessions` passes under all
  three look-ahead mutants. The detector look-ahead test,
  `tests/scripts/test_first_screen_arms.py:166-179`, builds its own `Context` with constant norms
  and `prior=None`, so it runs in a place where the wiring in `score_sessions` does not exist. The
  table's "M1 norms include k" is killed only because it mutates `prior_window` itself, not the
  call site that chooses `k`.
- **The bracket cases can't tell reach/d from 2, or the touch bar from the last bar.**
  `tests/scripts/test_first_screen_scoring.py:141-154` uses `d = 1`, `reach = 2` and windows of
  one or two bars where the touching bar is always the last one.
- **No test fires a mirrored F1, F4 or A5**, and no A4 or A5 test has a prior session.

Fix (one line each, to the plan's test blocks, then add each to the mutant table): give the stats
fixture sessions whose prior-session extreme is the ONLY level in reach and whose norms differ by
session; add a bracket case with `reach / d != 2` and a touch before the last bar; add a mirrored
firing for F1, F4 and A5 and an A4 case with a prior session.

Severity: major, not blocker, because the shipped code is right. It stops being cosmetic the moment
the fix round edits these files, and check 3 of the CONTRACT uses the mutation table as the
sufficiency evidence.

## Finding 2 (major): the P14 `code changed` guard does not cover the code that scores

**Axes 1 and 6. Mechanism, read at 15412d95; the live values measured.**

`CODE` (`scripts/first_screen.py:83-85`) is the five screen scripts only. Both guards read it:
`discovery_refusal` gets `git status --porcelain -- *CODE` (`:527`), and `holdout_gate` gets the
same status plus `git diff --name-only <last CSV commit> HEAD -- *CODE` (`:510`, `:513-514`). But
the result depends on code outside those five files, imported at `first_screen.py:31-33, 65-66`,
`first_screen_scoring.py:17-18, 22` and `first_screen_data.py:23-25`:

| imported | what it decides in the result |
|---|---|
| `booksmart.research.signal_outcomes.score_constructed` | every trade's and control's outcome and exit time |
| `scripts.score_state_expectancy.cell_stats`, `eligible`, `COST_TICKS` | every cell's E net, E ctrl, t0, tc, eligibility, and the cost |
| `booksmart.research.episode_outcomes.t3_distance` | the stop floor (P8) |
| `booksmart.signals.construction.LOCKED_PRODUCT_PARAMS` | the tick, and so the cost in R |
| `booksmart.products.*` (`get_product`, `MarketHoursSpec.is_open`, `tz`) | admission, session grouping, the hole test in `forward_window` |
| `scripts.replay_ledger.PSQL`, `parse_stamp` | the pull |

So an edit to any of these, committed between discovery and holdout or sitting uncommitted in the
tree at discovery, is scored silently: the holdout does not refuse with `code changed` (answer E of
P15 never fires), and the `Code at <head>` line of the results section names a head that is not the
code that ran. This tree is shared with another session (R12, row 64), and `LOCKED_PRODUCT_PARAMS`
and `signal_outcomes.py` are live product code other work edits; that is what makes this more than
theoretical.

P7 states the numbers the screen depends on (`tick`: GC 0.10, ES and NQ 0.25; `T3`: GC 9.0, ES 7.5,
NQ 56.25, plan line 141), but `score_sessions` reads them live at `first_screen.py:156` and nothing
asserts them. Grep over `tests/scripts/test_first_screen_*.py` for `t3_distance` or
`LOCKED_PRODUCT_PARAMS` returns nothing. **Measured today they match P7**:

```
[('GC', 0.1, 9.0), ('ES', 0.25, 7.5), ('NQ', 0.25, 56.25)]
```

A second, smaller gap in the same guard: `holdout_gate` diffs from the commit that last touched the
discovery CSV, not from the head the discovery ran at. Step 6.7 closes that window by hand
(`git diff --name-only <H0> HEAD -- <five files>`, plan line 3780), so for the five files it is
covered by procedure; for the imported modules it is not covered at all.

Fix: extend `CODE` to the imported modules listed above (the plan block at `first_screen.py:83-85`)
and add a small test that `LOCKED_PRODUCT_PARAMS` and `t3_distance` equal P7's six numbers, or
assert them at the top of `score_sessions` and refuse. Optionally diff from the head recorded in the
results section instead of the CSV commit, which makes the 6.7 hand check redundant.

Severity: major, not blocker. Measured today nothing has drifted, so the discovery about to run is
not wrong. What ships is a guard whose name promises more than it checks, on the one property
(P14 separation) the whole round exists to protect.

## Finding 3 (minor): `tc` leaves out the control pool's shared sampling error

**Axis 5. Analytic; I did not simulate it.**

`tc` is the session-clustered t of `net - control` (`cell_stats`, `score_state_expectancy.py:261-266`,
scaled by `cr1` at `first_screen.py:211-213`). Each trade's control is the mean of up to 20 draws
from the same slot of the other sessions of the half (`first_screen_scoring.py:228-243`). Row 32
prices the cost of 20 draws at `sqrt(1 + 1/20)` on the assumption that draws are independent of each
other across trades. They are not: every trade in a slot draws from the same pool of G-1 sessions,
so the pool's own sampling error (how good or bad those particular sessions were in that slot) is a
term common to all of a cell's controls. Clustering on the trade's session can't see a term shared
across clusters. In the limit where trade and pool session effects are uncorrelated and of similar
size, the correct SE of the paired difference is up to `sqrt(2)` times the reported one, so `tc`
reads high by up to that factor.

Why minor: the pass rule needs `t0 >= bar` as well (`first_screen.py:227-228`), `t0` is unaffected,
and the holdout re-tests any pass. It makes `tc` anti-conservative, never the reverse. Fix, if
wanted: a session bootstrap that resamples sessions for trades and pool together; or record in
Working notes that `tc` is a screen, not a bound, and correct row 32's reasoning.

## Finding 4 (minor): discovery exits read the first holdout session's bars

**Axis 1 (P6, P14). Mechanism, read.** `forward_window` (`first_screen_scoring.py:125-135`) walks
the contract's whole tape, and `_hole` counts only open minutes, so the daily break is not a hole and
a trade entered in the last 240 minutes of the last discovery session races into the next session.
That next session is the first holdout session: GC 08-10 into 08-11, ES 08-27 into 08-28, NQ 08-26
into 08-27 (P6's table). Control draws from late slots of the last discovery session do the same.

Magnitude is negligible (a few hours of one holdout session, read only as an exit, never as a
trigger), and it is not look-ahead in time. It is a literal breach of "discovery sessions only"; the
fix is one line (cap `end` at the half's boundary for the last discovery session) or one sentence in
Working notes accepting it.

## Finding 5 (minor, taste): three assertions pin structure, not behaviour

**Axis 3. Read.**

- `tests/scripts/test_first_screen_stats.py:278-290` monkeypatches `slot_test` and asserts on the
  recorded calls. The same fact is observable through the seam: the permutation-test table in the
  returned section lists exactly the arms and products tested. Assert on those rows instead.
- `tests/scripts/test_first_screen_stats.py:268`, `:274` assert `section.startswith("## Discovery\n")`.
  Harmless, but it is the rendered string.
- `tests/scripts/test_first_screen_data.py:72-76` asserts substrings of the SQL. This one I'd keep:
  a small test can't run the query, and each substring is a data-integrity bound (`created_at <=
  DATA_AS_OF`, `timestamp < PULL_END`). Taste; discount accordingly.

## Premises rows 63, 69 and 70: do the untested lines need a test before discovery?

- **The early exits (arms 103, 112, 123, 138, 178, 223; features 227; scoring 179, 184) and the
  rendering at 465-466: no.** Row 70's reasoning holds: each makes a detector yield nothing, or
  counts a drop reason into a displayed column; none reaches a scored trade's entry, stop, target or
  outcome. Row 69 reached most of them on the real pull.
- **`holdout_gate` and `main` (`first_screen.py:505-544`): not before discovery, yes before the
  holdout, and yes before discovery if the fix round edits them.** Discovery never calls
  `holdout_gate`. Rows 55, 56 and 58 exercised every refusal and the end-to-end write in a scratch
  clone at `6ed7b97`, and the blobs match, so that evidence holds for 15412d95 as it stands. But it
  is not committed and can't be rerun after a fix. The assembly inside `holdout_gate` (the
  `committed` computation, the `changed +=` diff, reading the passed set) is untested by any
  committed file (row 63), so a mutant such as dropping `:514` would survive the suite by
  construction. Finding 2's fix edits exactly this function. So: if Finding 2 is applied, add a test
  first, either small (monkeypatch `fs.git_lines` with a fake returning scripted lines) or medium (a
  `tmp_path` git repo, as `fsv/guards.py` already does).

## Refuted suspicions

Each checked and found fine, so the next reader doesn't spend the time:

| suspicion | what I checked | why it is fine |
|---|---|---|
| duplicate minute bars per instrument | `alembic/versions/0037_minute_bars_opening_edge.py:159` | `PRIMARY KEY (timestamp, instrument)` makes one bar per minute per contract |
| nearest rank off by one | `first_screen_features.py:137-141` against P3 | matches the nearest-rank definition, `ceil(q * n)` 1-based |
| CR1 applied in the wrong direction | `first_screen.py:211-213`; `clustered_se` at `score_state_expectancy.py:261-266` has no `G/(G-1)` | multiplying z by `sqrt((G-1)/G)` is dividing the SE by it, which is the CR1 inflation |
| Wald-Wolfowitz formulas | `first_screen.py:322-337` | mean and variance of runs match the standard forms; z is None where the variance is zero |
| permutation test | `first_screen.py:274-285` | shuffles net R within each session date with the slots held fixed, and returns `(1 + reached) / (19999 + 1)` |
| `psql` output parse | `first_screen_data.py:133-167` | CSV through `COPY`, stamps through `replay_ledger.parse_stamp` |
| mirror at float boundaries | `first_screen_arms.py:61-64` | negation is exact in binary float, so strict and non-strict comparisons flip symmetrically |
| detectors, scoring, statistics against P3 and P7 to P13 | each function read against its P rule | the code implements the text; Finding 1 is about tests, not code |
| fingerprint check manual, not in code | plan 6.6 and 6.8 | by design (Decision in the plan); not a defect |
| P12 power too low to find anything | P12 and its ruling | a ruled design choice, outside a code review |
| `main` writes partial results on a failed product | `first_screen.py:532-543` | every product is pulled, checked and scored before anything is written |

## Worktree state at the end

```
PS> git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen" status --porcelain --untracked-files=no; "exit=$LASTEXITCODE"
exit=0
```

Nothing printed before `exit=0`: no tracked file in the worktree is modified.

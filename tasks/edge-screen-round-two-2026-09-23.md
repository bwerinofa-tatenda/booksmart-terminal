# Edge screen round two: what each state earns as a trade

Work-order item 5, round two. Operator ruling 2026-09-23 in `tasks/operator-rulings.md`: the
objective is maximised net expectancy per trade, meaning win rate and payoff shape together, and
this screen is how the edges get identified. 80% was a figure of speech.

Round one (D595, `tasks/dimension-edge-results.md`) scored each finding's forward range against a
local control and found no state that leads price on its own side. It never asked what a trade on
a state would earn. Round two does: every finding becomes a bracket trade over a grid of stop,
target and horizon, scored in R after costs, against the same trade taken at nearby minutes. A
discovery half picks at most one geometry per condition and side rule, and a holdout half it has
never seen decides whether that geometry is an edge.

A **measurement and nothing else.** No code reaches the signal path. The script is investigation
code and runs under the ruling of 2026-09-23 on it, with no separate go.

## CONTRACT

**FROZEN:** 2026-09-23

**Deliverables**

1. `scripts/score_state_expectancy.py`, read-only, scoring the population below under the
   definitions below. It writes to no database, bridge, or container.
2. Three condition families: each `(specialist_key, state, bias class)` pooled across products;
   the same split by product; and `ALL`, in both of those forms.
3. The report printed to stdout: a discovery table, one row per condition and side rule; a holdout
   table, one row per selected geometry; and a summary line with the counts of eligible, discovery
   passing and promoted condition-rules beside the chance expectation.
4. `--csv PATH` writes every cell's statistics for both halves.
5. `tests/test_state_expectancy.py` over the pure functions, touching no database, under 30 s.
6. `tasks/state-expectancy-results.md` holding the output verbatim and the reading against the
   answers written in step 5 before the run.
7. The records: a `Dnnn` row in `docs/work-inventory.md`, an entry in
   `docs/market-dynamics-ledger.md`, and DE-76 updated with the result.

**Definitions, which are the pre-registration**

- **Population.** `booksmart_data.staging_specialist_findings` rows with `generated_at >=
  2026-09-01T00:00Z`, `degraded` false, and a nonblank instrument and state. Bias `LONG` or `SHORT`
  is directional, `NEUTRAL` is neutral, and anything else is dropped and counted.
- **Excluded.** A row whose bar key is `ESU6` or `NQU6` with `generated_at >= 2026-09-14T00:00Z`,
  dropped under its own reason, `dying contract`.
- **Entry.** `forward_window(series, stamps, generated_at, H, hours=market_hours)` for the row's
  contract. The entry is the reference close it returns, and the trade window is the bars it
  returns, with its completeness flag.
- **Side rules.** `WITH` is the finding's bias and `FADE` its opposite; both apply to directional
  rows only. `MOMENTUM` is the sign of the entry minus `C60`, where `C60` is the close of the latest
  bar stamped at or before `generated_at - 60 min`, and that bar has to be stamped at or after
  `generated_at - 120 min`. No such bar drops the row as `no momentum reference`, and a zero
  difference drops it as `zero momentum`. `REVERSION` is the opposite of `MOMENTUM`. Both apply to
  neutral rows and to `ALL` only.
- **ALL.** One row per distinct (bar key, `generated_at` floored to the minute) among the kept
  rows, scored with `MOMENTUM` and `REVERSION`.
- **Geometry.** A stop at `s * T3` from the entry, a target at `k * s * T3`, a horizon of `H`
  minutes, with `s` in {0.33, 0.67}, `k` in {0.5, 1, 2, 3} and `H` in {60, 240}: 16 geometries.
  `T3` is `t3_distance(product)`.
- **Gross outcome, in R.** From `score_constructed(side, entry, stop, [target], window,
  window_complete=complete).targets[0]`: `HIT_BEFORE_STOP` is `+k`; `STOP_FIRST` is `-1`;
  `AMBIGUOUS` is `-1`; `NEITHER` is the last window close minus the entry over `s * T3`, negated for
  `SHORT`; `UNSCORABLE` drops the row as `incomplete window`.
- **Cost.** `2 * tick / (s * T3)` in R. It is subtracted from every trade outcome and every control
  outcome.
  `tick` is `LOCKED_PRODUCT_PARAMS[product]["tick"]`.
- **Win.** A gross outcome above zero.
- **Control.** The grid minutes of a row are the bars on its contract whose stamp's minute is
  divisible by 5 and whose stamp lies in `[generated_at - 60 min, generated_at + 60 min]`. Each
  grid minute is scored as if the row were there, using the row's own side rule and geometry. `WITH` and
  `FADE` keep the row's own side; `MOMENTUM` and `REVERSION` use the grid minute's own momentum. The
  row's control value is the mean net outcome over the grid minutes that scored, and a row with none
  is dropped as `no control`.
- **Split.** A row's session date is `(generated_at in UTC + 2 h).date()`. The distinct session
  dates of the population, sorted, alternate: index 0, 2, 4 and so on is discovery, and index 1, 3,
  5 and so on is holdout.
- **Clustered standard error.** For values `x_i` in clusters `c(i)`, the session dates:
  `sqrt(sum over c of (sum over i in c of (x_i - mean))^2) / n`. `z0` is the mean net outcome over
  its clustered SE; `zc` is the mean of net minus control over its clustered SE. A zero SE gives a z
  of 0.
- **Cell.** A (condition, side rule, geometry) within one half. It is eligible with `n >= 30` and
  at least 5 distinct session dates.
- **Discovery pass.** Eligible, `E_net >= 0.10`, `z0 >= 2.0` and `zc >= 2.0`. For `ALL` the `zc`
  condition is dropped, because its control is the same trade at the same kind of minute.
- **Selection.** Per (condition, side rule), the discovery-passing geometry with the largest `zc`;
  ties go to the larger `E_net`, then the smaller `k`, the smaller `s`, and the shorter `H`. For
  `ALL`, the largest `z0`. Only the selected geometry is scored on the holdout.
- **Holdout pass.** Eligible, `E_net > 0`, `E_net - E_ctrl > 0` and `z0 >= 1.65`. For `ALL` the
  control condition is dropped, as in discovery.
- **Promoted** is a discovery pass followed by a holdout pass. **Candidate** is a discovery pass
  that fails the holdout or is ineligible there.
- **Chance expectation.** The sum over selected geometries of `P(T >= 1.65)` for a t variable with
  the holdout cell's session count minus one degrees of freedom. `scipy.stats.t.sf`.

**Checks that decide done**

- `PYTHONPATH=src python -m pytest tests -q` passes and `python -m ruff check --no-cache src
  scripts tests` is clean, both shown.
- The failing test is committed on its own before the script.
- Six mutants, each applied at the seam, run, killed by the named arm and reverted: momentum
  reading a bar after `at`; `AMBIGUOUS` scored `+k`; the cost dropped; the session date without the
  2 h shift; the holdout rule without its control condition; the exclusion boundary as `>` rather
  than `>=`.
- `git diff --stat` over the change shows nothing under `src/`, `config/`, `skills/`, `frontend/`,
  `services/`, `alembic/` or `deploy/`.
- The constants in the script equal the definitions above, and none changes after the first
  database run.
- `tasks/state-expectancy-results.md` is committed with the output and the reading.

**Anti-goals**

- Do not change the product: no clamp, no vote, no template, no gate.
- Do not reimplement the race. `forward_window`, `score_constructed`, `t3_distance`, `load_bars`,
  `query` and `table` are imported.
- Do not move the grid, the cost, the thresholds or the split after seeing any number. A change
  after the first run is a new round with its own plan.
- No combinations of states.
- No table pooled over both halves, since it would read as a result that nothing tested.
- Do not score `volume_profile` by a special path. Its findings are all degraded and drop at the
  population filter like any other.

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| 1 | Findings for one (instrument, specialist) arrive hourly: median gap 60.0 min over 6,438 gaps, 504 of them under 50 min | measured | `with g as (select extract(epoch from generated_at - lag(generated_at) over (partition by instrument, specialist_key order by generated_at))/60.0 as gap from booksmart_data.staging_specialist_findings where generated_at >= '2026-09-01') select count(gap), percentile_cont(0.5) within group (order by gap), count(*) filter (where gap < 50) from g` | 2026-09-23 |
| 2 | So within one condition on one contract, 60 min trade windows mostly abut rather than overlap, and 240 min windows overlap about four deep | mechanism | row 1 | 2026-09-23 |
| 3 | ES and NQ rows at the same hour sit on correlated tapes, which row-level errors would count as independent; clustering on the session date absorbs both this and row 2's overlap | mechanism | rows 1 and 2; the clustered SE definition | 2026-09-23 |
| 4 | After the degraded filter and the U6 exclusion, 3,313 findings remain over 16 session dates, spanning 2026-09-01T00:00Z to 2026-09-23T07:00Z | measured | `select count(*), count(distinct ((generated_at at time zone 'UTC') + interval '2 hours')::date), min(generated_at), max(generated_at) from booksmart_data.staging_specialist_findings where generated_at >= '2026-09-01' and not degraded and not (split_part(instrument,':',1) in ('ESU6','NQU6') and generated_at >= '2026-09-14')` | 2026-09-23 |
| 5 | So each half holds about 8 session dates, and the minimum of 5 per half is reachable for most states | mechanism | row 4; row 6's session column | 2026-09-23 |
| 6 | Directional states with 60 or more rows: liquidity BREAKOUT 267 over 16 sessions, options BALANCE 135 over 15, svi DRIFT_LONG 86 over 16, svi DRIFT_SHORT 85 over 16, cumulative_delta UNREWARDED 85 over 12, options CONTINUATION 83 over 11 | measured | the row 4 filter grouped by `specialist_key, state`, bias class, with `count(*)` and the distinct session count | 2026-09-23 |
| 7 | Neutral states with 60 or more rows: cumulative_delta BALANCED 587, large_trades TWO_SIDED 524, svi NEUTRAL 362, options BALANCE 341, liquidity TWO_SIDED 271, liquidity BREAKOUT 184, large_trades NEUTRAL 98, svi CHOPPY 91 | measured | same query | 2026-09-23 |
| 8 | ESU6 daily volume was 1,461,014 on 09-11, 713,835 on 09-14, and 7,074 on 09-18; NQU6 was 493,545, 295,768, and 2,783 on those dates | measured | `select instrument, timestamp::date, sum(volume) from public.minute_bars where instrument in ('ESU6','NQU6','ESZ6','NQZ6') and timestamp >= '2026-09-10' and timestamp < '2026-09-22' group by 1,2` | 2026-09-23 |
| 9 | Z6 minute bars begin on 2026-09-17, so ES and NQ findings keyed to U6 before the repoint have no liquid tape stored beside them | measured | row 8's query | 2026-09-23 |
| 10 | Counting degraded rows too, findings keyed to U6 on or after 09-14 number 403 on ES and 360 on NQ | measured | `select split_part(instrument,':',1), count(*) filter (where generated_at >= '2026-09-14') from booksmart_data.staging_specialist_findings where generated_at >= '2026-09-01' and not degraded group by 1` | 2026-09-23 |
| 11 | `T3 = 3 * min_t1_ticks * tick`: GC 9.0 points, ES 7.5, NQ 56.25 | mechanism | `research/episode_outcomes.py:99-108`; `signals/geometry.py:49`; `signals/construction.py:67-107` | 2026-09-23 |
| 12 | Live median R since 09-01: ESU6 5.375 points (n=24), ESZ6 5 (8), GCZ6 6 (43), NQU6 20 (59), NQZ6 25.875 (10) | measured | `select split_part(instrument,':',1), count(*), percentile_cont(0.5) within group (order by abs((payload->>'entry_price')::numeric - (payload->>'stop_loss')::numeric)) from booksmart_data.signals where generated_at >= '2026-09-01' and payload->>'entry_price' is not null and payload->>'stop_loss' is not null group by 1` | 2026-09-23 |
| 13 | So live R is about 0.67 to 0.72 T3 on GC and ES and 0.36 to 0.46 T3 on NQ, which the `s` grid brackets | mechanism | rows 11 and 12 | 2026-09-23 |
| 14 | `forward_window` takes the close of the latest bar at or before `at` as the reference, returns the bars strictly after it up to the horizon, and with `hours` judges completeness on open minutes | mechanism | `research/episode_outcomes.py:210-238` | 2026-09-23 |
| 15 | `score_constructed` races each target against the stop and returns `HIT_BEFORE_STOP`, `STOP_FIRST`, `AMBIGUOUS` when one minute holds both, `NEITHER` for a complete untouched window, else `UNSCORABLE` | mechanism | `research/signal_outcomes.py:113-133` and `:165-206` | 2026-09-23 |
| 16 | A product's market hours resolve through `get_product_for_symbol(bar_key).market_hours` | mechanism | `products/registry.py:57-71`; used the same way at `scripts/score_week_signals.py:301` | 2026-09-23 |
| 17 | With no edge, a bracket's expected gross R is zero for any `s` and `k`, and its hit rate is `s / (s + t)`, so a cost makes every no-edge cell negative | mechanism | optional stopping on a driftless walk; `tasks/signal-diagnosis-2026-09-20.md` DECIDED | 2026-09-23 |
| 18 | The week to 09-20 printed 43%, 27% and 23% at T1, T2 and T3 against a no-edge 50%, 33% and 25% | observed | `docs/signal-review/2026-09-20/past-week-diagnosis.md:130-132` | 2026-09-20 |
| 19 | A `k = 2` bracket at the no-edge hit rate has an outcome standard deviation near 1.41 R, so its SE is about 0.22 R at 40 rows and 0.13 R at 125 | mechanism | `3 * sqrt(p * (1 - p))` at `p = 1/3` | 2026-09-23 |
| 20 | So a discovery pass at `z0 >= 2` needs an edge of roughly 0.25 R or more, and a small real edge reads as a candidate or as nothing | mechanism | row 19 | 2026-09-23 |
| 21 | With 8 clusters a z has heavier tails than normal: `P(T7 >= 2.0) = 0.0428` and `P(T7 >= 1.65) = 0.0715`, against 0.0228 and 0.0495 for a normal | measured | `python -c "from scipy.stats import t, norm; print(t.sf(2.0,7), t.sf(1.65,7), norm.sf(2.0), norm.sf(1.65))"` | 2026-09-23 |
| 22 | `scipy` is a declared dependency | measured | `pyproject.toml:32` | 2026-09-23 |
| 23 | The CME session opens at 18:00 ET, which is 22:00 UTC while New York is on daylight time, and every finding in the window is | mechanism | daylight time runs to 2026-11-01 | 2026-09-23 |
| 24 | The script's database run happens from `main`, because `query` runs psql through compose with `--env-file .env.prod` and a worktree has no `.env.prod` | measured | `scripts/replay_ledger.py:66-83`; `Test-Path` in round one's worktree, False, 2026-09-23 | 2026-09-23 |
| 25 | A refused Go call hangs with no output, and the refusal is written only to `~/.local/share/opencode/log/opencode.log` | measured | `AGENTS.md`, the implementation-routing bullet | 2026-09-23 |
| 26 | Round one: no directional state beat its local control on range at 15 or 60 minutes, and the flow states lean against their side by 0.15 to 0.22 T3 at 60 minutes, untested | measured | `tasks/dimension-edge-results.md` | 2026-09-23 |

**Reasons for not doing work, held to the same bar.**

- *No combinations of states.* A conjunction holds no more rows than its smallest member, and the
  smallest directional state above the floor has 83 rows over 11 sessions (row 6), so a pair could
  not clear 30 rows per half. Combinations also multiply the cells the chance expectation counts.
  Label: mechanism, from row 6.
- *No 15 minute horizon.* The local range at 15 minutes is about 0.9 T3 (row 26's source), so a
  0.67 T3 stop with any target rarely resolves and most rows would score as a timeout. Label:
  mechanism.
- *No review.* Under the review policy of 2026-09-23 this is outside a sprint and quick. It is
  read-only, reaches nothing running, and its output is free to re-run. The ways it could lie are
  what the six mutants pin. Label: a decision, recorded in DECIDED.

## STATUS

**STATUS:** CLOSED. The run returned answer B, candidates only: 15 discovery passes, 0 promoted,
chance expectation 1.05. Confirming the fifteen on later sessions is a new round, D597's gate.
**LAST UPDATED:** 2026-09-23, at the close.
**DONE:**
- The ruling recorded in `tasks/operator-rulings.md` under 2026-09-23.
- Both files drafted and checked in the session before dispatch: 56 passed, `ruff check --no-cache`
  clean, and `comment_budget.py` and `test_hygiene.py` both exit 0 on the staged pair.
- The DeepSeek leg was refused by the Go quota at 08:09:58Z (`opencode.log` run `1e907033`) and
  stopped with nothing written. The operator took my recommendation that the session commit the two
  files itself, as a one-off (`tasks/operator-rulings.md`, 2026-09-23).
- Step 1, red: `44d3ed02`, failing on `ModuleNotFoundError: No module named
  'scripts.score_state_expectancy'`. With the module absent, ruff sorts it as third-party, so the red
  commit carries ruff's import order and the green commit restores it, as round one's did.
- Step 2, green: `f2afe831`, 56 passed. Both rebased onto `main` and fast-forwarded.
- Step 4's six mutants, run on the committed script and restored byte for byte, all KILLED: momentum
  lookahead by `[no-lookahead]`, AMBIGUOUS as +k by `test_both_in_one_minute_is_a_loss`, dropped
  cost by `test_trade_net_subtracts_the_cost`, no 2h shift by
  `test_session_date_rolls_at_the_cme_open`, no holdout control by
  `test_holdout_fails_below_each_bound[override0]`, and `>` for `>=` by
  `test_dying_contract_boundary[ESU6-at1-True]`.
- The run, from `main` at `4816b501`, 55 s. Output verbatim and the reading against A, B and C in
  `tasks/state-expectancy-results.md`, every cell in `tasks/state-expectancy-cells.csv`, and
  ledger 8.70, in `e381b1c9`. D597 and the DE-76 update follow in their own commit: another
  session's `325d58d9` swept them in, then that session reset it and re-committed without them as
  `99578d97`, so `e381b1c9`'s body is wrong to say they were on `main`. The worktree
  `..\booksmart-edge2` and branch `edge-screen-2` are removed.
**NEXT:** before the weekly signal review of 2026-10-03, write the confirmation round's plan: score
the fifteen `selected` candidates of `tasks/state-expectancy-cells.csv` at their fixed geometries on
sessions after 2026-09-23 only, under this plan's holdout rule. It is investigation code, so it runs
once that plan is written, with implementation on DeepSeek per the routing ruling. D597's gate.
**DECIDED:**
- Round two scores expectancy in R after costs, not a hit rate, per the ruling.
- Side rules, grid, cost, split and promotion rule are as frozen in the CONTRACT.
- ES and NQ rows on U6 on or after 2026-09-14 are excluded rather than rescored on Z6, since Z6 tape begins
  on 09-17 (row 9).
- Need check under the review policy of 2026-09-23: no review. Reasons above.
- Implementation runs on DeepSeek V4.1 Flash through opencode Go at `--variant max`, from the
  worktree, with the brief as a file.
- The leg copies the two files from `edge2-files/` rather than transcribing code blocks from the
  brief. The code was written and checked in the session, so a copy removes transcription as a
  source of error; the leg still proves the red and green states and makes both commits.
- Chance expectation counts only the selected geometries whose holdout cell is eligible, since an
  ineligible cell cannot pass and adds nothing to the expected false count.
- An ALL row sits at the finding's minute floored, one per bar key and minute, so two specialists
  resolving in the same minute give the baseline one row, not two.
- The printed discovery table lists only condition-rules with at least one eligible geometry, with a
  count of the rest. The CSV holds every cell of both halves with `eligible`, `passes` and
  `selected` columns.
- Session halves are assigned over the kept findings' session dates, so a date with no finding does
  not shift the alternation.
- The reading is B. Nothing promotes, so no product plan follows from this round.
- Confirming the candidates is a new round rather than a flag on this script, because the script
  re-splits whatever sessions it reads, and the anti-goal sends any change after the first run to a
  new plan.
**OPEN:**
- Whether any of the fifteen candidates passes the holdout rule on sessions after 2026-09-23.

## Steps

No command handed to the implementer runs longer than 30 seconds. The whole suite, the lint over
the tree, and the database run belong to the session.

1. **Red.** `tests/test_state_expectancy.py`, the arms listed in the brief, committed alone.
   Verify: `$env:PYTHONPATH="src"; python -m pytest tests/test_state_expectancy.py -q` fails at
   import because the module does not exist yet.
2. **Green.** `scripts/score_state_expectancy.py`. Verify: the same command passes, and `python -m
   ruff check --no-cache scripts/score_state_expectancy.py tests/test_state_expectancy.py` is clean.
3. **Mutants, session.** The six in the checks, each killed by its named arm and reverted.
4. **Run, session.** Merge `edge-screen-2` into `main`, run `$env:PYTHONPATH="src"; python
   scripts/score_state_expectancy.py --csv tasks/state-expectancy-cells.csv`, and write
   `tasks/state-expectancy-results.md`.
5. **Reading, session, against answers written now, before any number exists:**
   - **A, edges.** The promoted count exceeds the chance expectation. Each promoted (condition, side
     rule, geometry) is an edge and gets its own product plan, held for a go in words.
   - **B, candidates only.** Nothing promotes, or the promoted count is at or below the chance
     expectation. No edge yet. The candidates as selected now are fixed, and the script re-runs
     weekly on sessions after this run's last session alone, with the weekly signal review (D506).
     A candidate becomes an edge when it passes the holdout rule on those sessions.
   - **C, nothing.** No condition passes discovery. The four votable dimensions and plain momentum
     at panel times carry no bracket edge large enough to see in 16 sessions (row 20). The lever is
     new inputs, and DE-76 records that there is no edge yet to size a ladder on.
6. **Close.** Full suite and uncached ruff on `main`, output in the close commit body; a `Dnnn` row;
   a ledger entry; DE-76; Vale over the changed prose.

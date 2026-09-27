# Options REVERSAL: screen it, confirm it, then emit it (2026-09-24)

## STATUS

- **STATUS:** plan written. The work stops here under the operator's ruling of 2026-09-24, *"no
  build we stop at planning for now"* (`tasks/operator-rulings.md:8228`). My reading, and it is
  mine (D298), is that the ruling reaches this plan's read-only screen as well, "for now", even
  though the 2026-09-23 narrowing would otherwise let investigation code run once its plan is
  written. So no worktree, no brief, no dispatch, no quota probe, and no reviewer.
- **LAST UPDATED:** 2026-09-24
- **DONE:**
  - `793a64ca` adds this file, with a one-line downstream pointer in each of
    `tasks/options-fixes-a-2026-09-18.md` and `tasks/options-fixes-b-2026-09-19.md`.
  - The commit that records the operator taking my recommendations (own plan, P-b), with its
    register entry in `tasks/operator-rulings.md`.
- **NEXT:** the operator reads this plan. On a go in words, and only then:
  1. Write the date into `**FROZEN:**` below and commit it alone.
  2. Check `~/.local/share/opencode/log/opencode.log` for `Go usage limit exceeded` in the last
     five hours. If it's there, the leg waits; there is no fallback route.
  3. `git worktree add ..\booksmart-optrev -b options-reversal main`.
  4. Write the Phase 1 brief (the CONTRACT, section 4, and the script SQL at the end of
     `## The probe queries`) to a file, copy it
     into the worktree untracked, and dispatch
     `opencode run --dir ..\booksmart-optrev -m opencode-go/deepseek-v4.1-flash --variant max "Read OPTREV-BRIEF.md and do exactly what it says."`
  5. In the same turn, log the dispatch here: brief path, base sha, scope (the two files in
     deliverable 1), and the check `git -C ..\booksmart-optrev log --oneline -3`.
- **DECIDED:**
  - **Own plan, not a section of package A or B.** Reasons in section 1. The dependency between
    them is recorded both ways: Phase 2's session count restarts when either package deploys. My
    recommendation, which the operator took on 2026-09-24.
  - **Phase 3's product shape is P-b** (section 6): the REVERSAL state and a bias vote on the
    confirmed side. My recommendation, which the operator took on 2026-09-24. It doesn't start
    anything: the build still waits for a go in words.
  - **Three candidate events**, pre-registered in the CONTRACT: `FLIP_TO_MR`, `FLIP_TO_MOM`,
    `WALL_HELD`. Dropped, each with its reason in section 3: the hollow squeeze, the 85 LLM-era
    REVERSAL findings, and a minute-resolution wall test.
  - **Phase 1 scores with round two's code unchanged.** `scripts/score_state_expectancy.py` is
    imported, never edited and never reimplemented, because the frozen confirmation round depends
    on it (`tasks/edge-confirmation-2026-09-23.md:25-27`).
  - **The window ends at 2026-09-23T22:00Z**, where the confirmation round's first session
    begins, so no event session is shared with it or with Phase 2.
  - **Timing follows the 2026-09-24 ruling**: five buckets named here before any number exists,
    all of them in the family and the chance expectation, standard errors clustered by session,
    30-minute slots tested as one question, and no slot promoted.
  - **Phase 3 cannot start before the confirmation round's second look (about 2026-11-06)**,
    because emitting REVERSAL moves options BALANCE rows, and one of those is candidate 13's
    population (P33).
  - **Review need check, Phase 1:** no review. It's read-only investigation code whose guards are
    mutation-pinned, which is the case the 2026-09-23 ruling exempts. Phase 3 changes the running
    system and gets a review scoped to the classifier, the engine payload, and their direct callers.
- **OPEN:**
  - Whether the operator's ruling of 2026-09-24 still holds. Nothing here starts until a go.
  - Which confirmed event, if any, becomes the REVERSAL state. Decided by the Phase 2 result under
    the rule in section 5, not by preference.
  - Whether and when packages A and B deploy. Each restarts Phase 2's count.

## CONTRACT

**FROZEN:** YYYY-MM-DD

**Deliverables:**

1. `scripts/score_options_reversal.py` and `tests/test_options_reversal.py`. Read-only against
   production. The interface is section 4.
2. `tasks/options-reversal-results.md`, opening with the run's verbatim stdout, then the reading
   against A and B below. `tasks/options-reversal-cells.csv` holds every cell of both halves.
3. This file's STATUS updated with the run's sha, its wall time, the reading, and the NEXT step
   that the reading selects.

**Definitions (the pre-registration; none of these moves after the first run):**

- **Window.** Events with `SINCE = 2026-06-15T00:00Z <= t < UNTIL = 2026-09-23T22:00Z`. Rows are
  read from `SINCE - MAX_GAP` so the first event can see its predecessor.
- **Regime flip.** Consecutive `public.hedging_pressure` rows of one product, ordered by
  `timestamp`, where `regime` differs from the previous row's and the gap is at most
  `MAX_GAP = 90 minutes`. The event time is the later row's `timestamp`.
  - `FLIP_TO_MR`: `MOMENTUM` then `MEAN_REVERSION`. Neutral. The spec's predicted rule is
    `REVERSION`.
  - `FLIP_TO_MOM`: `MEAN_REVERSION` then `MOMENTUM`. Neutral. The predicted rule is `MOMENTUM`.
  - No intensity filter.
- **Wall held.** Consecutive `booksmart_data.options_snapshots` rows of one product, ordered by
  `fetched_at`, with a gap of at most `MAX_GAP` and every spot and wall above zero. `NEAR` is GC 6.0, ES 12.0,
  NQ 45.0 points.
  - `CALL_HELD`: the call wall strike is unchanged, the previous spot is within `NEAR` of it
    (`abs(prev_spot - wall) <= NEAR`), and the current spot is more than `NEAR` below it
    (`spot < wall - NEAR`). Side `SHORT`.
  - `PUT_HELD`: the same test on the put wall, with the current spot more than `NEAR` above it.
    Side `LONG`.
  - Both are one candidate, `WALL_HELD`, directional. The predicted rule is `WITH`. The event time
    is the later snapshot's `fetched_at`. If both fire on one row, both are kept.
- **Bar key.** The contract whose `public.minute_bars` series scores the event:
  - GC: `GCQ6` for `t < 2026-07-28T22:00Z`, `GCZ6` for `t >= 2026-08-02T22:00Z`.
  - ES and NQ: `ESU6` and `NQU6` for `t < 2026-09-14T00:00Z`, `ESZ6` and `NQZ6` for
    `t >= 2026-09-17T23:26Z`.
  - An event in a gap is dropped and counted as `between contracts`.
- **Observation.** Each event becomes one `StateObservation` with `instrument` = the bar key,
  `resolved_at` = the event time, `specialist_key = "options"`, `state` = the candidate name,
  `product` = `GC`, `ES` or `NQ`, `directional` = true for `WALL_HELD` only, and `side` = the wall
  side or `NEUTRAL`.
- **Scoring.** `score_state_expectancy.score_population`, unchanged, with its grid, costs, control,
  momentum reference and dropped-row reasons. Rows whose `specialist_key` is `ALL` are discarded:
  the neighbourhood control carries the comparison, and a panel baseline over three event types
  answers no question here.
- **Cells.** For each scored row, the cell keys are `(half, condition, rule, geometry)` with
  `condition = ("options", candidate, bias_class, X)` for three values of `X`: `"*"` (pooled),
  the product, and `"*@" + bucket` (pooled within one bucket). Halves come from
  `assign_halves` over the session dates of the kept events.
- **Buckets**, in `MarketHoursSpec.tz` (America/New_York on all three products), bounded by
  `open`, `close` and `cash_session`:
  - `OVERNIGHT`: `[open, cash_open)`, which is 18:00 to 09:30 across midnight.
  - `CASH_OPEN`: `[cash_open, cash_open + 60 min)`.
  - `MIDDAY`: `[cash_open + 60 min, cash_close - 60 min)`.
  - `CASH_CLOSE`: `[cash_close - 60 min, cash_close)`.
  - `AFTER_CLOSE`: `[cash_close, close)`.
  - An event in the daily break `[close, open)` is dropped and counted as `daily break`.
- **Family.** 3 candidates, 2 rules each, and 9 values of `X` (pooled, 3 products, 5 buckets): 54
  condition-rules. All 54 count in the chance expectation.
- **Promotion.** Round two's rule without change: `select_geometry` on the discovery half, then
  `holdout_pass` at that geometry on the holdout half. Chance expectation is
  `chance_expectation` over the holdout cells of every discovery-passing condition-rule.
- **Slots.** 30-minute slots on the exchange clock from `open`, 46 per trading day. For each of the
  six pooled condition-rules, on the discovery half, at the geometry `discovery_choices` returns
  for it: take the slots with at least `SLOT_MIN_ROWS = 10` rows; if at least two qualify, the
  statistic is the variance of the slot means of net R, and the p-value comes from
  `PERMUTATIONS = 10,000` shuffles of the slot labels among rows of the same session date, seed
  `SEED = 20260924`, as `(1 + count(permuted >= observed)) / (1 + PERMUTATIONS)`. The bar is
  `SLOT_ALPHA = 0.05 / 6`. A slot is reported and never promoted.
- **Information only, never a pass or a fail:** the era of each event, the per-week and
  day-of-week means, the per-session sign sequence of mean net R for each pooled condition-rule at
  its chosen geometry, and the flip-back share (the next hedging row returns to the previous
  regime within `MAX_GAP`). Eras: `E0` is GC before 2026-07-08T13:09Z; `E1` runs from there, or
  from the product's first row, to the ledger start (ES 2026-09-13T22:00Z, GC 2026-09-13T22:02Z,
  NQ 2026-09-14T13:50Z); `E2` is after it.

**Checks that decide done:**

- `$env:PYTHONPATH="src"; python -m pytest tests/test_options_reversal.py -q` passes, and the full
  `python -m pytest tests -q` shows no new failure. The full suite runs in the dispatching
  session, since the leg's shell caps a command at 120 s.
- `python -m ruff check --no-cache src scripts tests` exits 0.
- The red test is committed alone before the script, failing at import.
- Each guard below has had a mutant applied at the seam, killed by a named test, and reverted, and
  the list with its killing tests is in STATUS:
  1. the `MAX_GAP` test on flips removed;
  2. a flip compared with the row two back instead of the previous row;
  3. the same-strike requirement on walls removed;
  4. `<= NEAR` made `< NEAR` on the previous-spot test;
  5. the wall sides swapped;
  6. GC's dying-contract gap removed, so `GCQ6` scores through 2026-08-02;
  7. the bucket computed in UTC instead of `MarketHoursSpec.tz`;
  8. `ALL` rows kept;
  9. the `UNTIL` bound removed;
  10. bucket cells emitted per product instead of pooled;
  11. the permutation shuffled across sessions instead of within each session.
- An equivalence test pins that scoring the observations partitioned by slot and era returns the
  same rows, as a multiset, as one `score_population` call over all of them.
- `git diff --stat main...options-reversal` lists nothing under `src/`, `config/`, `skills/`,
  `frontend/`, `services/`, `alembic/` or `deploy/`, and no change to
  `scripts/score_state_expectancy.py`.
- The run from `main` exits 0 and its stdout opens `tasks/options-reversal-results.md` verbatim.

**Readings, written before any number exists:**

- **A, candidates for confirmation.** At least one condition-rule promotes, and the promoted count
  exceeds the chance expectation. The promoted cells go to Phase 2 as its candidates.
- **B, nothing to confirm.** Nothing promotes, or the promoted count is at or below the chance
  expectation. Promoted cells still go to Phase 2, since running it costs no code change and its
  bar corrects for their number, but the result says they are what chance predicts. If nothing
  promotes, Phase 2 does not run, REVERSAL stays unemitted, and the finding is that none of the
  three candidates carries an edge large enough to see (P38 to P40), which is not the same as no
  edge.

**Anti-goals:**

- No product code: nothing under `src/`, `config/`, `skills/`, `frontend/`, `services/`,
  `alembic/`, the compose files or `deploy/`.
- No edit to `scripts/score_state_expectancy.py` and no copy of its logic.
- No database write, no schema, no bridge command.
- No event after `UNTIL`, and no re-slicing of the frozen confirmation round.
- No intensity threshold, no hollow squeeze, no minute-resolution wall test, and no LLM-era
  findings.
- No candidate, bucket, slot or threshold added after the first run. A change after the first
  run is a new plan.

## 1. Why its own plan

| Question | This plan | Package A or B |
|---|---|---|
| What it changes first | nothing in the product; Phases 1 and 2 only read | A: GC root anchoring in the feed (`options/feeds/nats_options_feed.py` `_underlying_for_root`). B: the GEX weight rule in the engine (`options/engine.py`) |
| What gates it | a measurement: a screen, then at least 16 and up to 32 live sessions | unit tests and a deploy |
| Where the change lands | `ai/mech_dimensions.py` `classify_options`, plus a payload field in the engine | feed and engine internals |
| Size today | new | A 3,455 lines, B 4,668 lines |
| Cost of merging | either package would wait weeks on the confirmation, or the screen would be rushed to keep up | |
| Dependency | Phase 2 restarts its count when A or B deploys, because B moves `total_gex`, the regime and the walls on all three products, and A changes GC's root anchoring (P28, P29) | a one-line downstream pointer in each |

I first told the operator that neither package changes the classifier's inputs. That was wrong,
and the last row of the table is the correction.

## 2. What exists today

`classify_options` emits `CONTINUATION` when the regime is `MOMENTUM` and `|wall_gravity|` is 1.0,
and `BALANCE` otherwise. `REVERSAL` has no branch. The code says "unreachable by design", but no
design rejected it: the feasibility audit found no discriminator in the payload and recommended
`BALANCE` for the whole in-band branch (P5), and the words hardened into "by design" afterwards.
The spec still defines REVERSAL as "regime flip or hollow squeeze or wall held" (P8).

The options state reaches the directive only as evidence prose. The options bias enters the panel
vote, and `rev_count` counts no options state (P11 to P13). So emitting REVERSAL changes nothing in
a signal unless Phase 3 also routes it somewhere, which is why section 6 is an operator decision.

Before 2026-08-05 the LLM specialist emitted REVERSAL 85 times (P24). That population is too small
to split into halves at `MIN_ROWS = 30`, and its inputs were model output, so it isn't screened.

## 3. The candidates, and what was dropped

| Candidate | Rows before scoring, whole history (P18 to P21) | Side | Predicted rule |
|---|---|---|---|
| `FLIP_TO_MR` | 152 | neutral | `REVERSION` |
| `FLIP_TO_MOM` | 171 | neutral | `MOMENTUM` |
| `WALL_HELD` | 124 (69 call, 55 put) | SHORT at a call wall, LONG at a put wall | `WITH` |

Both rules are scored for every candidate, so a result in the unpredicted direction is visible.

| Dropped | Why |
|---|---|
| Hollow squeeze | Needs signed flow, which is outside the options payload; the spec calls it "fuel, not ignition" and defers it (P9) |
| LLM-era REVERSAL findings | 85 rows, about 21 per half per directional rule, under `MIN_ROWS` (P24) |
| Wall test on minute bars | The engine sees spot once per snapshot, so a product classifier could only emit at snapshot resolution; a minute test would screen a signal the product cannot produce (P16) |
| An intensity filter | A threshold chosen after looking is selection on noise; flip intensity is reported as information |

## 4. Phase 1 interface

`scripts/score_options_reversal.py`, run from the host on `main`:

```
$env:PYTHONPATH="src"; python scripts/score_options_reversal.py --csv tasks/options-reversal-cells.csv
```

Imports, all unchanged: from `scripts.score_state_expectancy` `score_population`, `cell_stats`,
`assign_halves`, `session_date`, `grouped`, `discovery_choices`, `holdout_pass`, `eligible`,
`chance_expectation`, `write_csv`, `is_baseline`, `Scored`, `CellRow`, `CellKey`, `Condition`,
`ALL`, `POOLED`; from `scripts.replay_ledger` `query`, `load_bars`, `parse_stamp`; from
`scripts.score_dimension_states` `StateObservation`; from `booksmart.products.registry`
`get_product_for_symbol`.

Constants: `SINCE`, `UNTIL`, `MAX_GAP`, `NEAR`, `GC_SWITCH` (`GCQ6` end and `GCZ6` start),
`EQUITY_SWITCH` (`U6` end and `Z6` start), `LEDGER_START`, `GC_WIDE_GEX_FROM`, `BUCKET_EDGE = 60
minutes`, `SLOT_MIN = 30`, `SLOT_MIN_ROWS = 10`, `PERMUTATIONS = 10_000`, `SEED = 20260924`,
`SLOT_ALPHA = 0.05 / 6`.

SQL, both as `COPY (...) TO STDOUT WITH CSV HEADER` through `query`, texts in the appendix:
`HP_SQL` (symbol, timestamp, regime, regime_intensity from `public.hedging_pressure`) and
`SNAP_SQL` (symbol, fetched_at, spot_price, call_wall_strike, put_wall_strike from
`booksmart_data.options_snapshots`), both from `SINCE - MAX_GAP`.

Functions, each pure except `main`:

| Function | Does | Pinned by |
|---|---|---|
| `regime_flips(rows)` | the flip events, with the flip-back flag | mutants 1, 2, 9 |
| `wall_holds(rows)` | the wall events with their sides | mutants 3, 4, 5, 9 |
| `bar_key_for(product, t)` | the bar key, or `None` in a gap | mutant 6 |
| `observations(events)` | `StateObservation`s plus a dropped counter | |
| `bucket_of(product, t)` | the bucket name, or `None` in the daily break | mutant 7 |
| `slot_of(product, t)` | the slot index 0 to 45, or `None` | |
| `era_of(product, t)` | `E0`, `E1` or `E2` | |
| `score_partitioned(obs, bars)` | calls `score_population` once per (slot, era) partition, drops `ALL` rows, and returns `(labels, Scored)` pairs | mutant 8, and the equivalence test |
| `reversal_cells(labelled, halves)` | cells for `"*"`, the product and `"*@" + bucket` | mutant 10 |
| `slot_permutation_p(rows, seed)` | the within-session permutation p-value | mutant 11 |
| `main()` | reads, scores, prints the discovery table, the holdout table, the summary line, the slot tests and the information tables, and writes the CSV | the run |

`Scored` carries no timestamp, which is why the script partitions before scoring rather than
labelling afterwards. `score_population` builds its own `Scorer`, whose caches are keyed by bar
key and minute, so a partitioned call scores each row exactly as one call would. The equivalence
test is what makes that a checked claim rather than an argument.

The summary line keeps round two's shape: `summary: N eligible condition-rules, D pass discovery,
P promoted, chance expectation C`.

## 5. Phase 2 rule, fixed now

Phase 2 runs only if Phase 1 promotes at least one cell. Its candidates are exactly the promoted
cells. There are `P` of them, and each keeps its selected geometry and rule. Its script,
`scripts/confirm_options_reversal.py`, gets its own CONTRACT when Phase 1 is read; this section
fixes the rule it implements so the result cannot shape it.

- **Sessions.** The first counted session opens after the Phase 1 results commit. A session counts
  once the product has a `hedging_pressure` row in it. If package A or B deploys, the count
  restarts at the first session after the deploy, since the events before and after are not one
  population.
- **Looks.** At 16 and at 32 counted sessions, never in between.
- **Bar.** A cell confirms if it is eligible, `E_net > 0`, `E_net - E_ctrl > 0`, and
  `z0 >= t.isf(0.05 / (2 * P), sessions - 1)`. Two looks, so `2P` in the correction.
- **No re-slicing.** No new bucket, product split, geometry, or rule in Phase 2.
- **Volume.** In era `E2`, flips ran at about three per session pooled per candidate (P23), so 16
  sessions give roughly 48 events per flip candidate before drops.

## 6. Phase 3 sketch, for a separate plan

Only the product shape is decided (P-b, below). The rest is a sketch for the separate plan.

- **Timing.** Not before the confirmation round's second look, about 2026-11-06, because emitting
  REVERSAL moves options BALANCE rows and candidate 13 is an options BALANCE cell (P33). Also needs
  a go in words, its own plan and a review scoped as DECIDED says.
- **Engine.** The classifier holds no state (P4), so the engine has to publish what a flip or a
  held wall needs: the previous regime and its age, and the previous spot against an unchanged
  wall.
- **Classifier.** `classify_options` gains a REVERSAL branch for the confirmed event only. The
  staleness and wall-geometry guards stay in front of it, so a stale or unmeasured payload never
  becomes REVERSAL. The docstrings at `mech_dimensions.py:13` and `:747` stop saying "by design".
- **Product shape: P-b**, my recommendation, which the operator took on 2026-09-24:
  - **P-a:** the state only. It appears in the evidence prose, which already has a REVERSAL
    sentence (P12), and changes no vote.
  - **P-b (chosen):** the state and a bias vote on the confirmed side. It adds one voice
    to a panel of at most four (P11), which is where a confirmed edge can move a signal without
    rewriting the directive.
  - **P-c:** P-b, and options also counts in `rev_count`. This changes the directive's reversal
    arithmetic for every product and needs its own measurement first.

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| P1 | `classify_options` emits CONTINUATION only for regime MOMENTUM with `abs(wall_gravity) == 1.0`, and BALANCE otherwise | mechanism | `src/booksmart/ai/mech_dimensions.py:738-794` | 2026-09-24 |
| P2 | Its docstring says "REVERSAL is unreachable by design" | observed | `mech_dimensions.py:747` | 2026-09-24 |
| P3 | The module docstring says "Two STATEs are unreachable by design" | observed | `mech_dimensions.py:13` | 2026-09-24 |
| P4 | `classify_options` is pure: it reads the payload and holds no state between calls | mechanism | `mech_dimensions.py:738-794`, `_wall_geometry_measured` `:682`, `_hedging_stale` `:706` | 2026-09-24 |
| P5 | The feasibility audit found no discriminator for REVERSAL in the payload and recommended BALANCE for the in-band branch | observed | `docs/mech-dimension-feasibility.md:446-453` | 2026-09-24 |
| P6 | The audit called the gap nearly free on the grounds given at `:457-465` | observed | `docs/mech-dimension-feasibility.md:457-465` | 2026-09-24 |
| P7 | No plan covers options REVERSAL: `REVERSAL` has no match in package A or B | measured | Grep of `tasks/options-fixes-a-2026-09-18.md` and `tasks/options-fixes-b-2026-09-19.md`, 0 matches | 2026-09-24 |
| P8 | The spec defines REVERSAL as "regime flip or hollow squeeze or wall held" | observed | `docs/specialists/options.md:329`; the enum at `:316`, REVERSAL and BALANCE sharing a condition at `:83` | 2026-09-24 |
| P9 | The spec treats the hollow squeeze as "FUEL, NOT IGNITION" | observed | `docs/specialists/options.md:89` | 2026-09-24 |
| P10 | The options payload is `hedging_pressure`, `options` and `options_0dte` | mechanism | `src/booksmart/ai/registry.py:281` | 2026-09-24 |
| P11 | The options bias reaches signals as one vote in a panel of at most four | mechanism | `ai/fusion.py` `_DIM_OF_KEY` `:33`, `_bias_sign` `:61`, `dominant_side` `:188`, `fuse_panel` `:329`; `ai/mech_inputs.py:89-91`, `:518-520` | 2026-09-24 |
| P12 | The options STATE reaches the directive only as evidence prose, and a sentence for options REVERSAL already exists | mechanism | `ai/mech_directive.py:135-138`; no options local at `:439-441` | 2026-09-24 |
| P13 | `rev_count` counts no options state | mechanism | `ai/mech_directive.py:463-471` | 2026-09-24 |
| P14 | The engine sets the regime to MEAN_REVERSION when `total_gex >= 0` and MOMENTUM otherwise | mechanism | `options/engine.py:902-905` | 2026-09-24 |
| P15 | `wall_gravity` is computed at `engine.py:910-927` and intensity at `:897` | mechanism | same file | 2026-09-24 |
| P16 | `hedging_pressure` rows arrive at median gaps of ES 20, GC 30, and NQ 20 minutes | measured | Q1 | 2026-09-24 |
| P17 | `hedging_pressure` holds ES 2,200 rows since 2026-07-20, GC 2,303 since 2026-06-15, and NQ 499 since 2026-07-20, each ending on 2026-09-23 or 2026-09-24 | measured | Q1 | 2026-09-24 |
| P18 | MOMENTUM to MEAN_REVERSION flips within 90 minutes: ES 65, GC 61, NQ 26, total 152 | measured | Q2 | 2026-09-24 |
| P19 | MEAN_REVERSION to MOMENTUM flips within 90 minutes: ES 70, GC 69, NQ 32, total 171 | measured | Q2 | 2026-09-24 |
| P20 | Flips span 16 to 37 sessions per product and direction | measured | Q2 `sessions` | 2026-09-24 |
| P21 | Wall-held events over the whole snapshot history: ES 14 call and 17 put, GC 50 and 31, NQ 5 and 7, total 124, over 5 to 34 sessions per cell | measured | P2 probe | 2026-09-24 |
| P22 | The next hedging row returns to the previous regime within 90 minutes for ES 16 and 16, GC 17 and 27, NQ 10 and 8 flips (to MOMENTUM, then to MEAN_REVERSION) | measured | Q2 `back_next` | 2026-09-24 |
| P23 | Flips since 2026-09-13T22:00Z, to MOMENTUM then to MEAN_REVERSION: ES 7 and 6, GC 18 and 17, NQ 2 and 1, so 27 and 24 pooled over about nine sessions | measured | P4 probe | 2026-09-24 |
| P24 | The LLM options specialist emitted 85 non-degraded REVERSAL findings (LONG 18, NEUTRAL 42, SHORT 25), the last at 2026-08-05 02:01Z | measured | Q6, P5 probe | 2026-09-24 |
| P25 | GCQ6's session volume fell from 77,539 on 07-28 to 24,060 on 07-29, and GCZ6's bars begin with session 08-03 at 85,939 | measured | P7 probe | 2026-09-24 |
| P26 | `minute_bars` holds ESU6 and NQU6 up to 2026-09-18 13:29Z, ESZ6 and NQZ6 since 2026-09-17 23:26Z, GCQ6 over 2026-06-01 to 2026-08-03 22:17Z, and GCZ6 since 2026-08-02 22:00Z | measured | Q8 | 2026-09-24 |
| P27 | Round two excludes ESU6 and NQU6 on and after 2026-09-14 | mechanism | `scripts/score_state_expectancy.py:56-57` | 2026-09-24 |
| P28 | Package B changes the GEX weight rule, so `total_gex`, the regime and the walls move on all three products | mechanism | `tasks/options-fixes-b-2026-09-19.md:189-194`, `:446-456`, `:476-481`; `options/engine.py:512`, `:548-551` | 2026-09-24 |
| P29 | Package A changes GC's option-root anchoring | mechanism | `options/feeds/nats_options_feed.py:260` `_underlying_for_root`; package A's DECIDED | 2026-09-24 |
| P30 | Neither package is frozen | observed | `**FROZEN:** YYYY-MM-DD` at package A `:118` and package B `:65` | 2026-09-24 |
| P31 | `score_population` needs only `StateObservation`s and bar series, and scores directional rows with WITH and FADE and neutral rows with MOMENTUM and REVERSION | mechanism | `scripts/score_state_expectancy.py:423-470`, `rule_side` `:215` | 2026-09-24 |
| P32 | `Scored` carries no timestamp, so a time label can't be attached after scoring | mechanism | `score_state_expectancy.py:122-130` | 2026-09-24 |
| P33 | The frozen confirmation round tests options BALANCE neutral ES MOMENTUM as candidate 13, depends on `score_state_expectancy.py`, starts with the session after 2026-09-23T22:00Z, and forbids moving its population | observed | `tasks/edge-confirmation-2026-09-23.md:25-27`, `:96-97`, `:104`, `:107` | 2026-09-24 |
| P34 | Round two: 66 eligible condition-rules, 15 pass discovery, 0 promoted, chance expectation 1.05 | measured | `tasks/state-expectancy-results.md:183` | 2026-09-24 |
| P35 | All three products use America/New_York, open 18:00, close 17:00 and cash session 09:30 to 16:00 | mechanism | `products/gc.py:56-63`, `es.py:73-80`, `nq.py:71-78`; fields at `products/base.py:30-43` | 2026-09-24 |
| P36 | `NEAR` is 3 grid steps, which is GC 6, ES 12, and NQ 45 points | mechanism | `ai/mech_directive.py:451`; grid = `cluster_ticks x tick_size` at `main.py:3449`; `cluster_ticks` GC 20, ES 16, NQ 60 in the templates; ticks 0.10, 0.25, 0.25 | 2026-09-24 |
| P37 | The snapshot spot comes from the live source everywhere except 528 GC rows with an empty label | measured | Q5 | 2026-09-24 |
| P38 | A cell of `n` rows with per-row standard deviation `sd` passes the discovery z-bar only if `E_net >= 2.0 x sd / sqrt(n)`; session clustering can only widen that | mechanism | `DISCOVERY_MIN_Z = 2.0` at `score_state_expectancy.py:54`, `z_stat` `:269` | 2026-09-24 |
| P39 | Pooled flip cells hold about 75 to 85 rows per half before drops, and pooled `WALL_HELD` about 60 | mechanism | P18, P19, and P21 halved | 2026-09-24 |
| P40 | The per-row standard deviation of net R is near 1.0 to 1.5 R, which puts the smallest visible pooled edge at roughly 0.25 R or more | not measured, and it matters | the run prints `E_net` and `z0` per cell, from which it follows | 2026-09-24 |
| P41 | Package A's "within 2 s" join premise was measured on GC alone, and this plan joins nothing across the two tables | observed | `tasks/options-fixes-a-2026-09-18.md:1123`; P1 probe: ES 603, GC 2,269, NQ 79 rows joined | 2026-09-24 |
| P42 | The operator ruled on 2026-09-24 that the work stops at planning | observed | `tasks/operator-rulings.md:8228` | 2026-09-24 |

## The probe queries

Run from PowerShell against a file, never through the Bash tool:

```
$f="<path>"; Get-Content -Raw $f | docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -X -q
```

Q1 to Q8:

```sql
\pset footer off
\echo Q1 hedging_pressure coverage and cadence
select symbol, count(*) as rows, min(timestamp) as first, max(timestamp) as last,
       round(percentile_cont(0.5) within group (order by gap_min)::numeric, 1) as median_gap_min
from (select symbol, timestamp,
             extract(epoch from timestamp - lag(timestamp) over (partition by symbol order by timestamp)) / 60 as gap_min
      from public.hedging_pressure) t
group by symbol order by symbol;

\echo Q2 regime flips within 90 minutes, flip-back at the next row, intensity
with r as (
  select symbol, timestamp as t, regime, regime_intensity,
         lag(regime) over w as prev_regime, lag(timestamp) over w as prev_t,
         lead(regime) over w as next_regime, lead(timestamp) over w as next_t
  from public.hedging_pressure
  window w as (partition by symbol order by timestamp))
select symbol, prev_regime || ' -> ' || regime as flip, count(*) as n,
       count(*) filter (where next_regime = prev_regime and next_t - t <= interval '90 minutes') as back_next,
       count(distinct (t + interval '2 hours')::date) as sessions,
       round(percentile_cont(0.5) within group (order by regime_intensity)::numeric, 3) as med_intensity
from r
where prev_regime is not null and regime <> prev_regime and t - prev_t <= interval '90 minutes'
group by 1, 2 order by 1, 2;

\echo Q3 overall median intensity per symbol
select symbol, round(percentile_cont(0.5) within group (order by regime_intensity)::numeric, 3) as med_intensity
from public.hedging_pressure group by 1 order by 1;

\echo Q4 options_snapshots coverage and first non-null of later columns
select symbol, provider, count(*) as rows, min(fetched_at) as first, max(fetched_at) as last,
       min(fetched_at) filter (where gross_gex is not null) as gross_from,
       min(fetched_at) filter (where gex_basis is not null) as basis_from,
       min(fetched_at) filter (where oi_coverage is not null) as coverage_from,
       min(fetched_at) filter (where expiration_ledger is not null) as ledger_from
from booksmart_data.options_snapshots group by 1, 2 order by 1, 2;

\echo Q5 options_snapshots spot_source
select symbol, spot_source, count(*) from booksmart_data.options_snapshots group by 1, 2 order by 1, 2;

\echo Q6 options findings by key and state
select split_part(instrument, ':', 1) as key, state, degraded, count(*) as n,
       min(generated_at) as first, max(generated_at) as last
from booksmart_data.staging_specialist_findings
where specialist_key = 'options'
group by 1, 2, 3 order by 1, 2, 3;

\echo Q7 minute_bars columns
select column_name from information_schema.columns
where table_schema = 'public' and table_name = 'minute_bars' order by ordinal_position;

\echo Q8 minute_bars instruments since 2026-06-01
select instrument, min(timestamp) as first, max(timestamp) as last, count(*) as rows
from public.minute_bars where timestamp >= '2026-06-01' group by 1 order by 1;
```

P1 to P7 (P6 failed on `coalesce(raw, '')` against a json column and answers nothing this plan
uses, so it's left out):

```sql
\pset footer off
\echo P1 hedging_pressure rows with an options_snapshots row of the same product within 2 s
select h.symbol, count(*) as hp_rows,
       count(*) filter (where exists (
         select 1 from booksmart_data.options_snapshots s
         where s.symbol = h.symbol and s.fetched_at between h.timestamp - interval '2 seconds' and h.timestamp + interval '2 seconds')) as joined
from public.hedging_pressure h group by 1 order by 1;

\echo P2 wall held at snapshot resolution, near = 3 x level_grid (GC 6, ES 12, NQ 45)
with s as (
  select symbol, fetched_at as t, spot_price as spot, call_wall_strike as cw, put_wall_strike as pw,
         case symbol when 'GC' then 6.0 when 'ES' then 12.0 when 'NQ' then 45.0 end as near,
         lag(fetched_at) over w as pt, lag(spot_price) over w as pspot,
         lag(call_wall_strike) over w as pcw, lag(put_wall_strike) over w as ppw
  from booksmart_data.options_snapshots
  window w as (partition by symbol order by fetched_at)),
e as (
  select symbol, t,
         case when pcw > 0 and pspot > 0 and spot > 0 and cw = pcw and abs(pspot - pcw) <= near and spot < cw - near then 'CALL_HELD'
              when ppw > 0 and pspot > 0 and spot > 0 and pw = ppw and abs(pspot - ppw) <= near and spot > pw + near then 'PUT_HELD'
         end as ev
  from s where t - pt <= interval '90 minutes')
select symbol, ev, count(*) as n, count(distinct (t + interval '2 hours')::date) as sessions,
       count(*) filter (where t >= '2026-09-13 22:00+00') as since_ledger
from e where ev is not null group by 1, 2 order by 1, 2;

\echo P3 snapshots per product with spot within near of either wall
select symbol, count(*) as snaps,
       count(*) filter (where spot_price > 0 and call_wall_strike > 0 and put_wall_strike > 0 and (
         abs(spot_price - call_wall_strike) <= case symbol when 'GC' then 6.0 when 'ES' then 12.0 else 45.0 end
         or abs(spot_price - put_wall_strike) <= case symbol when 'GC' then 6.0 when 'ES' then 12.0 else 45.0 end)) as near_a_wall
from booksmart_data.options_snapshots group by 1 order by 1;

\echo P4 flips by era: GC before and after 2026-07-08 13:09Z, all before and after 2026-09-13 22:00Z
with r as (
  select symbol, timestamp as t, regime, lag(regime) over w as prev_regime, lag(timestamp) over w as prev_t
  from public.hedging_pressure window w as (partition by symbol order by timestamp))
select symbol, prev_regime || ' -> ' || regime as flip,
       count(*) filter (where t < '2026-07-08 13:09+00') as before_jul08,
       count(*) filter (where t >= '2026-07-08 13:09+00' and t < '2026-09-13 22:00+00') as jul08_to_sep13,
       count(*) filter (where t >= '2026-09-13 22:00+00') as since_sep13
from r where prev_regime is not null and regime <> prev_regime and t - prev_t <= interval '90 minutes'
group by 1, 2 order by 1, 2;

\echo P5 LLM-era options REVERSAL rows by key and bias
select split_part(instrument, ':', 1) as key, bias, count(*) as n,
       count(distinct (generated_at + interval '2 hours')::date) as sessions
from booksmart_data.staging_specialist_findings
where specialist_key = 'options' and state = 'REVERSAL' and not degraded group by 1, 2 order by 1, 2;

\echo P7 GCQ6 and GCZ6 daily volume 2026-07-15 to 2026-08-05
select instrument, (timestamp + interval '2 hours')::date as session, sum(volume) as volume, count(*) as bars
from public.minute_bars
where instrument in ('GCQ6', 'GCZ6') and timestamp >= '2026-07-15' and timestamp < '2026-08-06'
group by 1, 2 order by 2, 1;
```

The script's own SQL, for the brief:

```sql
-- HP_SQL
COPY (
    SELECT symbol, timestamp, regime, regime_intensity
    FROM public.hedging_pressure
    WHERE timestamp >= '{since}'
    ORDER BY symbol, timestamp
) TO STDOUT WITH CSV HEADER

-- SNAP_SQL
COPY (
    SELECT symbol, fetched_at, spot_price, call_wall_strike, put_wall_strike
    FROM booksmart_data.options_snapshots
    WHERE fetched_at >= '{since}'
    ORDER BY symbol, fetched_at
) TO STDOUT WITH CSV HEADER
```

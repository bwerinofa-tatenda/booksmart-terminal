# Large trades specialist: why it reads two-sided, and a windowed study to replace it (2026-10-07)

STATUS: closed. Merged into `main` as `09c98775` on 2026-10-07; the decision row is D642. The
measurement found no edge in the vote, and the defaults stay at 3 and 0.33. **Not deployed**: by
the operator's ruling the vote goes live as merged, and the deploy waits for the Intel tab session
and then for the operator's word. D642 carries the gates.
LAST UPDATED: 2026-10-07T14:54:22Z (pasted from `date -u`)
DONE:
- `a7aa6c99` the diagnosis and the proposed design (the sections from "What produces the read" down).
- `a5fdb344` the plan (CONTRACT, Premises, DECIDED, Steps, the measurement's rules) and the second
  ruling, on `main`. The branch starts there.
- S0: the baseline, recorded under S0 below. Both gates clean.
- S1: `d8d2f94a` red, `2560989f` green. `indicators/large_trades/study.py`, `build_study`.
- S2: `fd76a0d7` red; the green is the commit that carries this line
  (`git log --oneline -1 -- src/booksmart/indicators/large_trades/tracker.py`). The tracker keeps
  the day's prints and returns the study under `get_state(...)["study"]`; the seeder restores the
  day; `LargeTradeConfig` has `study_min_prints` and `study_lean_share`.
- S3: `b9bb85a5` red (59 failing); the green is the commit that carries this line
  (`git log --oneline -1 -- src/booksmart/ai/specialists/contract.py`). `read_study` in
  `study.py` picks the deciding window, the state and the vote; `classify_large_trades` reads it and
  builds the sentence; the enum, the defer state, the four evidence sentences and the three
  directive rules follow. `tests/ai` is 1885 passed.
- S4: `9a95b7b7` red (2 failing); the green is the commit that carries this line
  (`git log --oneline -1 -- src/booksmart/ai/specialist_cells.py`). `build_cells` returns a
  `large_trades` entry: the four window rows as the study has them, the floor, the last price, and
  `deciding`, the name of the window the read was taken from. `tests/ai` is 1888 passed.
- The full `pytest tests -q` run on the S3 tree ended with 9556 passed, 1 skipped, 26 deselected,
  exit code 0 (`D:/bs-worktrees/s3_full.txt`). The full gate on the final tree is still owed at S7.
- S5: the commit that carries this line
  (`git log --oneline -1 -- frontend/src/services/mock/history.ts`). The mock's large-trades state
  list is the four new states. The Premise 16 grep found the old names in that one line only, so no
  fixture moved. `npx tsc -b` exit 0; `npx vitest run` 199 files, 2892 tests passed.
- S6: the commit that carries this line
  (`git log --oneline -1 -- scripts/large_trade_study_measure.py`). The script, its 20 tests, and
  the report under "The measurement's result". The dumps are `D:/bs-worktrees/lt-measure/prints.csv`
  and `bars.csv`, outside the repo.
- S7, mutation: 21 of 21 mutants killed at `e7561a3d`, under "Mutation".
- S7, the full suite on `e7561a3d`: 9579 passed, 1 skipped, 26 deselected, exit code 0
  (`D:/bs-worktrees/s7_full.txt`), against a baseline of 9519 passed. Ruff clean.
- S7, the ledger entry `ced1728b` (8.77), and `trace-to-request` under "Trace to request".
- S7, the code review: one `opus-code-reviewer` leg over `a5fdb344..e7561a3d`, filed at `aa4838be`
  as `docs/large-trades-study-code-review-2026-10-07.md`. No blocker. Its nine surviving mutants
  are killed by `1c11c983` (eight tests, no product code; "The review's mutants"). Its findings
  about the evidence and the design (F1, F8 to F11) are written into "The measurement's result"
  and `## Open`.
- S7, the merge: `main` merged into the branch at `d0c98194` with no conflict; on that tree the
  full suite is 9666 passed, 1 skipped, 26 deselected, exit code 0
  (`D:/bs-worktrees/s7_merged_full.txt`), and ruff is clean. The row D642 is `f8cf6ff7`, and the
  branch is merged as `09c98775`. `main` had gained two outlook test files in between; `tests/outlook`
  and the four large-trades test files are 334 passed on `09c98775`.
- The fold: `9dae263a` red, `551d72cb` green, merged as `6e4a3240` ("The windows behind a
  fold"). `npx tsc -b` clean; full vitest 199 files, 2979 passed.
NEXT: nothing in this task. The operator's answers are asked for in the closing report: whether a
vote with no measured edge goes live, and the deploy. The other leftovers are gates of D642.
DECIDED: see `## DECIDED`. O1, O3 and O4 are recommendations of mine that the operator went with;
O2 and the route are the operator's. Items 12 to 15 are working choices taken during S2, and 16
and 17 during S3.
OPEN: see `## Open`.

## CONTRACT

**FROZEN:** 2026-10-07

Deliverables:

1. **A windowed study of the large prints**: a pure module that takes the prints of the last 24
   hours and returns, for each of four windows (30 minutes, 1 hour, 4 hours, and the session since
   18:00 New York), measures 1 to 8 of the design: count and rate, volume and net, size, recency,
   sequence, change against the window before, position against the last price, and bursts.
2. **A print store in the tracker that is bounded by time**, that a reset doesn't empty, and that a
   restart reseeds by time from `public.large_trade_alerts`. The last-10 list stays for its other
   readers.
3. **The classifier reads the study.** Its states are QUIET, ONE_SIDED, LEANING and BALANCED, and
   the bias is the vote. A lean votes its side only at or above a floor on the number of prints, and
   only when that side's prints are in profit at the last price. The one-line sentence is built from
   the measures. Follow-through and the absorption join no longer gate the read.
4. **The contract and the directive follow**: the state enum and its defer state, an evidence
   sentence per state, and the three directive rules that named ABSORBED, CLIMAX, or TWO_SIDED.
5. **The study's numbers are stored with the finding**, in `cells`, so a read can be audited from
   the database.
6. **A read-only measurement**, run before the branch is merged: the vote against forward price on
   the stored prints, pooled and by time, under the rules in "The measurement" below, which are
   written before any number exists. It sets the two thresholds.
7. **The records**: the ruling, this plan, one `Dnnn` row for the behaviour change, and a row for
   each thing found and left.

Done is decided by:

- Each new behaviour has a red test committed on its own before the code that passes it.
- The mutation routine on the tests that guard the vote: each guard mutated at the classifier's
  returned finding, killed, reverted, and reported in this file.
- `PYTHONPATH=src python -m pytest tests -q` shows no failure that the baseline doesn't have, and
  `python -m ruff check --no-cache src scripts tests` is clean.
- `npx tsc -b` and `npx vitest run` in `frontend/` show no new failure, if a frontend file changed.
- The measurement's report is in this file with the command that produced it, and the two defaults
  in `LargeTradeConfig` equal the pair its rule selects.
- `git status --short -- config skills frontend/dist` is empty in the main tree when the work ends.

Anti-goals:

- No deploy. The vote reaches the running system only through `scripts/deploy.ps1`, on the
  operator's word.
- No write under `config/` or `skills/`, and no new key in any template yaml.
- No change to the follow-through alerts: their bus event, their table, their history lines.
- No change to the alert floor, or to what counts as a large print.
- No baseline against past sessions (measure 9).
- No new card layout on the Intel page.
- No threshold chosen by looking at the holdout half.
- No read, copy or print of `.env.prod` or `.env.staging`.
- No change to a database schema, to the bridge, or to `BaseFeed`.

## The requests

<!-- vale off -->
> for the large trades specialist: why is it always 2 sided, and why is the measure for one sided
> leaning follow through. This can be more effective and simpler, you can simply take the a study of
> the large trades that were fired over a certain period of time: such as the net, the size of the
> large trades, the frequency etc for example the large trade specialist can tell us that the only
> large trade recently was a buy or it can also tell us that the net of the large trades that fired
> over the last x time period is x meaning y, or that the large buys are more freaquent than large
> sells etc. to be clear we need a better analysis capability from this specialist. im sure you can
> extend it from the examples i gave above

> 1. recommendation 2. 30, 1hr, 4hr and session work fine as time windows(I added 1 hour from the
> windows you had listed) 3. recommendation 4. recommendation. the focus is on implementation so im
> going to implement this directly in this session on xhigh - correct me if im wrong but that means
> the planner may not be necessary
<!-- vale on -->

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| 1 | Every LARGE-PRINTS read of the last 14 days came from the mechanical classifier | measured | Q1: all 742 rows carry provider `mech`, model `mech-dimensions-v1` | 2026-10-07 |
| 2 | The dimension voted a direction in 3 of those 742 reads (ABSORBED 3, CONTINUATION 0, CLIMAX 0) | measured | Q1 | 2026-10-07 |
| 3 | The classifier's input is the last 10 prints, with no age limit | observed | `src/booksmart/indicators/large_trades/tracker.py:53`, `deque(maxlen=self.config.recent_alert_limit)`; `config.py`, `recent_alert_limit: int = 10` | 2026-10-07 |
| 4 | `reset_session()` empties that list, and it is called on a roll, at the daily boundary, and on a reconnect or feed gap | observed | `tracker.py:67-76`; `Grep "large_trades.reset_session" src/booksmart/main.py` returns three call sites, in `_on_instrument_change`, `reset_delta_session` and `reset_market_runtime_state` | 2026-10-07 |
| 5 | A restart reseeds the newest 10 alerts only | observed | `src/booksmart/backfill/seeder.py`, `_seed_large_trades`: `.order_by(ts.desc()).limit(10)` | 2026-10-07 |
| 6 | A template yaml key the loader doesn't know raises at load | observed | `src/booksmart/products/templates.py:295-309`, `_section` | 2026-10-07 |
| 7 | A key added to a template ahead of the image would crash the three products at their next process start | mechanism | follows from row 6 and from `./config:/app/config` being a live bind mount (AGENTS.md, "Premise traps") | 2026-10-07 |
| 8 | A finding's vote is its bias, at weight 1.0; a degraded or NEUTRAL finding casts none | observed | `src/booksmart/ai/specialists/fusion.py`, `_bias_sign` and `fuse_panel` | 2026-10-07 |
| 9 | The cells a mechanical run builds are stored in `staging_specialist_findings.cells` and served to the page | observed | `src/booksmart/ai/specialist_cells.py:53`; `src/booksmart/ai/orchestrator.py:2736-2743`; `src/booksmart/websocket/history_api.py:741` | 2026-10-07 |
| 10 | The session opens at 18:00 New York, and `day_bounds(trading_day(now))` returns its start in UTC | observed | `src/booksmart/indicators/liquidity/session_references.py`, `SESSION_START`, `trading_day`, `day_bounds` | 2026-10-07 |
| 11 | The stored prints at the current floors cover 13 to 46 session days per contract: ESU6 8,808 prints in 36 days, ESZ6 7,254 in 13, NQU6 5,436 in 43, NQZ6 2,603 in 13, GCQ6 577 in 24, GCZ6 1,796 in 46 | measured | Q3 | 2026-10-07 |
| 12 | A minute bar exists 60 minutes after 93% to 98% of those prints (ESU6 8,158 of 8,808; GCQ6 556 of 577) | measured | Q4 | 2026-10-07 |
| 13 | `_eval_large_trade` runs only for a directive trigger of type `LARGE_TRADE`, and the mechanical directive emits none | observed | `src/booksmart/signals/bias_tracker.py:521,692`; `Grep "LARGE_TRADE" src/booksmart/ai/mech_directive.py` returns nothing, where a rule that emitted the trigger would return its line | 2026-10-07 |
| 14 | In the directive, rule R7 caps conviction at WEAK and blocks a continuation | observed | `src/booksmart/ai/mech_directive.py:717-718`, `:921` | 2026-10-07 |
| 15 | R7's large-trades clause was true in all 742 reads, and the reversal counter's large-trades arm was true in at most 3 | measured | Q1: no read was CONTINUATION or CLIMAX, the two states outside R7's set; 3 reads were ABSORBED | 2026-10-07 |
| 16 | The frontend names the old states only in its mock data and its test fixtures | measured | `Grep "CONTINUATION\|ABSORBED\|CLIMAX\|TWO_SIDED" frontend/src`, re-run in the worktree at step S5 | 2026-10-07 |
| 17 | The highest decision number is D639 | measured | `grep -o '\*\*D[0-9]\{3,4\}\*\*' docs/work-inventory.md \| sort` at `a3754434`; re-read immediately before the row is added | 2026-10-07 |
| 18 | The lean of the large prints doesn't predict the next 60 minutes: the selected cell's holdout is +0.039 T3 at z +0.54 over 699 votes in 34 sessions | measured | `scripts/large_trade_study_measure.py` on the two dumps; "The measurement's result" | 2026-10-07 |
| 19 | A stored sentence of two clauses fits the `one_line` column | measured | the column is `Text`, with no length limit: `Grep "one_line" src/booksmart/core/booksmart_data_models.py` | 2026-10-07 |

## DECIDED

Attribution (D298). On O1, O3 and O4 the operator went with a decision I recommended; those stay
mine. O2 and the route are the operator's own.

| # | Decision | Whose | Reason |
|---|---|---|---|
| O1 | A net lean votes without follow-through. Its two thresholds are set by the measurement before the branch is merged | mine, taken | the operator's "1. recommendation" |
| O2 | Four windows for all three products: 30 minutes, 1 hour, 4 hours, session | the operator's | "30, 1hr, 4hr and session"; the 1-hour window is their addition |
| O3 | ABSORBED is replaced by measure 7, the position of each side's prints against the last price | mine, taken | "3. recommendation" |
| O4 | States QUIET, ONE_SIDED, LEANING, BALANCED; the side is carried by the bias | mine, taken | "4. recommendation" |
| R | The work runs in the main thread of this session, with no planner dispatch, for this task only | the operator's | "im going to implement this directly in this session on xhigh" |

Working choices, all mine:

1. **The store.** The tracker keeps every print for 24 hours in a list pruned by age. 24 hours
   covers the session window (23 hours at most) and the window before the 4-hour one.
   `reset_session()` doesn't clear it: a print is a fact about the tape, and the three resets of
   Premise 4 would otherwise empty a 4-hour window on every reconnect. A roll needs no clearing,
   because `get_state` already filters by contract.
2. **The deciding window** is the first of 30 minutes, 1 hour, 4 hours, and session that holds at
   least `study_min_prints` prints. With none, it is the first that holds any print. With none of
   those, the state is QUIET.
3. **The state** comes from the deciding window: every print on one side is ONE_SIDED; both sides
   with the net at or above `study_lean_share` of the volume is LEANING; otherwise BALANCED.
4. **The vote.** The bias is the lean's side when three things hold: the state is ONE_SIDED or
   LEANING, the window holds at least `study_min_prints` prints, and that side is in profit. For
   buyers that means the last price is at or above the average price of the large buys; for sellers,
   at or below the average price of the large sells. Otherwise the bias is NEUTRAL and the sentence still names
   the side. This is how measure 7 takes over the job follow-through had, which was to ask whether
   the aggression was paid. A lean that is out of profit doesn't vote the other way: ABSORBED did,
   and an inversion isn't adopted without a measurement of its own.
5. **Thresholds live in `LargeTradeConfig`** as `study_min_prints` and `study_lean_share`, one pair
   for all three products, and travel to the classifier inside the study, the way
   `threshold_contracts` travels today. No yaml key is added (Premises 6 and 7).
6. **The directive keeps its effective behaviour.** The large-trades arm leaves the reversal counter
   and the squeeze watch, where it was true in at most 3 of 742 reads, and R7 loses its large-trades
   clause, which was true in all 742 (Premise 15). The alternative, where a voting lean lifts R7's
   cap and a lean out of profit counts toward a reversal, would make the directive more active on
   nothing measured. It becomes a work-inventory row whose trigger is the measurement's result.
7. **The Intel card is not redesigned.** The sentence shows on the existing card and the windows are
   stored in `cells`. A long card with a row per window is a design for the operator; the frontend
   change here is the mock's state list and the fixtures.
8. **The skill prompt `skills/specialists/large_trades.md` is left alone.** The LLM path produced
   none of the 742 reads, the file is on a live mount, and its old state names now fail closed as a
   DEFER. A row records it.
9. **`_eval_large_trade` gets a row, not a change** (Premise 13: it is dormant).
   `_check_large_trades` keeps reading the newest of the last 10; its age question was already put
   to the operator in `tasks/large-trade-eviction-signal-path-2026-10-04.md` and stays there.
10. **Review need check: needed.** The change reaches the running system through the vote and the
    fusion. One `opus-code-reviewer` run covers the branch before it is merged, scoped to the
    changed files and their direct callers.
11. **The merge.** The branch is merged to `main` after the review's fixes and the measurement,
    unless the holdout shows the vote pointing the wrong way (rule M7 below). In that case the
    branch stays unmerged and the result goes to the operator first.
12. **The seed has its own entry point** (S2). `seed_recent_alerts` and its last-10 query are
    unchanged, so the other readers of the last-10 list see what they saw before. A second query
    selects the prints of the last 24 hours, oldest first, and `seed_prints` adds only those older
    than the first print the tracker already holds. The feed runs while the seed waits on the
    database, so a print can be both in the tracker and in the table, and this rule counts it once.
13. **The study counts the prints at or above the current floor** (S2). A floor raised at run time
    (`set_threshold_contracts`, the operator's threshold command) would otherwise leave prints in
    the study that are below the floor it states. A lowered floor can't recover the prints it never
    recorded.
14. **Reading the state doesn't empty the store** (S2). `get_state` filters the prints by age; only
    `on_trade` drops old ones. A caller that passes a late `now` can't erase prints a later read
    with the right `now` needs.
15. **The two thresholds are in the golden config fixture** (S2), as entry 10 of
    `docs/golden-config-provenance.md`: two new keys, no moved value. If S6 selects another pair,
    that move is its own entry there, with the measurement behind it.
16. **The directive's reversal fixtures now take their evidence from `svi` ABSORBING** (S3). They
    used large-trades ABSORBED and CLIMAX, which no longer exist. `svi` ABSORBING is the one state
    left that both counts toward a reversal and arms the squeeze watch, so the decisions the
    fixtures pin stay the same. It also makes R3 fire and be suspended, so two entries of
    `tests/fixtures/mech_directive_golden_df7beb31.json` (`reversal_top` and `r7_cap`) gain the
    line `R3/R8 suspended (reversal candidate)` in `rules_fired`. That is a change of the test's
    input, not of the directive. The two entries were edited by hand and the file's `_meta` still
    names the first capture.
17. **The wording of the card's sentence and of the four evidence sentences is mine and open to
    the operator** (S3). They are text a trader reads, so they are listed in `## Open`.

## Steps

Each step is a red commit, then a green commit, in the worktree. Tests assert through the seam: a
returned study, a returned finding, a returned state dict. STATUS is updated at each commit.

### S0. Worktree and baseline

`D:/bs-worktrees/bs-large-trades`, branch `large-trades-study`. Record the baseline counts of the
two gates here before any edit. A test that already fails is a STOP condition.

Baseline at `a5fdb344`, 2026-10-07: `PYTHONPATH=src python -m pytest tests -q` gave 9519 passed, 1
skipped, 26 deselected, exit code 0, in 476 s. `python -m ruff check --no-cache src scripts tests`
gave "All checks passed!". No test was failing before the first edit.

### S1. The study module

- File: `src/booksmart/indicators/large_trades/study.py`, new. One public function that takes the
  prints, `now`, the session start, the last price, the floor, the two thresholds and the burst gap,
  and returns a plain dict: the four windows in order, each with the measures of deliverable 1, and
  the recency and sequence facts that don't belong to one window.
- Red: `tests/test_large_trade_study.py`. Prints placed either side of each window's edge; the
  assertions are on the returned counts, volumes, net, net share, largest print, average prices,
  run, change, and bursts. It must fail on the import of a module that doesn't exist.
- Check: `PYTHONPATH=src python -m pytest tests/test_large_trade_study.py -q`.

### S2. The tracker's store and the reseed

- Files: `tracker.py` (`on_trade`, `seed_recent_alerts`, `get_state`, `set_threshold_contracts`),
  `config.py` in the same package (the two thresholds), `src/booksmart/config.py` and
  `products/templates.py` only as far as the loader needs, `backfill/seeder.py`
  (`_seed_large_trades` selects by time, oldest first).
- Red, on `get_state(now=...)`'s returned `study`: a print followed by ten newer ones is still
  counted in its window; `reset_session()` leaves the study's counts unchanged; a print older than
  24 hours is gone; a threshold update keeps the prints and the two study thresholds. On the seeder:
  twelve stored alerts inside 24 hours and one outside give a study that counts twelve.
- The assertion that must fail first: the study key is absent from `get_state`.
- Check: `PYTHONPATH=src python -m pytest tests/test_large_trade_study.py tests/test_large_trade_alerts.py tests/test_replay_seeder.py -q`.

### S3. The classifier, the contract, and the directive

- Files: `ai/mech_dimensions.py` (`classify_large_trades`, its helpers, `_DEFER_LINE`),
  `ai/specialists/contract.py` (`STATE_ENUMS`, `DEFER_STATE`), `ai/mech_directive.py`
  (`_EVIDENCE_SENTENCE`, the reversal counter, R7, `_squeeze_watch`).
- Before the red: a census of `tests/ai/test_mech_dimensions_large_trades.py`, test by test, so a
  test that guards something other than the old rule survives the replacement.
- Red, on the returned finding: each state from its input; the vote at, above and below
  `study_min_prints`; the vote with the side in profit, out of profit, and with no last price; a
  lean exactly at `study_lean_share`; the deciding window when a shorter window is thin; a missing
  study gives a degraded QUIET with its own failure class; the sentence carries the window, the
  counts and the side. On the directive: an evidence sentence exists for every state of the enum; a
  large-trades finding in any state adds nothing to the reversal count, to the squeeze watch, or to
  R7.
- The assertion that must fail first: a one-sided window returns ONE_SIDED, where today it returns
  NEUTRAL or a degraded DEFER.
- Check: `PYTHONPATH=src python -m pytest tests/ai -q`.

### S4. The cells

- File: `ai/specialist_cells.py`, `build_cells`: a `large_trades` entry with one row per window.
- Red: the entry is present with the four windows in order, and absent when the context has no
  study. Premise 19 is read here.
- Check: the cells test file, then `PYTHONPATH=src python -m pytest tests/ai -q`.

### S5. The frontend's mock and fixtures

- Files: `frontend/src/services/mock/history.ts` and any fixture that names an old state. No
  behaviour changes, so no red test. Premise 16 is re-run here.
- Check: `npx tsc -b` and `npx vitest run` in `frontend/`.

### S6. The measurement

- File: `scripts/large_trade_study_measure.py`, read-only, with tests for its pure functions. It
  reads two CSV dumps (the prints and the minute bars), builds the production study at each read
  time, and runs the production classifier on it, so the measured vote is the shipped vote.
- The rules are in "The measurement" below. The report goes into this file, and the two defaults
  are set from it in one commit.

### S7. Close

The mutation routine on the vote's tests; both gates in full; the `Dnnn` row and the leftover rows;
`trace-to-request`; the review of DECIDED 10 and its fixes; the merge of DECIDED 11.

## The measurement

Written 2026-10-07, before the script exists and before any forward-price number has been read.

- **M1. Rows.** Read times on the 30-minute grid of the exchange clock (`MarketHoursSpec.tz`), for
  each contract, starting at its first stored print at the current floor (ES 25, NQ 15, GC 20) and
  ending at its last. A row needs a minute bar at the read time and a covered 60-minute window after
  it. Excluded and counted: prints at another floor, and ESU6 and NQU6 on or after 2026-09-14, the
  dying-contract rule `scripts/score_state_expectancy.py` already applies.
- **M2. The vote** at each row is the bias `classify_large_trades` returns for the study built from
  that contract's prints of the 24 hours before the read time, with the bar's close as the last
  price.
- **M3. The outcome** is the price change over the next 60 minutes, signed by the vote, less the
  vote's sign times the mean 60-minute change of every row of that product in that half (the drift),
  divided by the product's T3 distance so that products pool. A win is an outcome above zero. The
  15-minute and 30-minute changes are reported and not tested.
- **M4. The grid.** `study_min_prints` in 2, 3 and 5; `study_lean_share` in 0.20, 0.33 and 0.50.
  Nine cells, one pair for all products, scored on the three products pooled.
- **M5. Halves.** Session dates in order alternate, discovery first, as in
  `scripts/score_state_expectancy.py`. Standard errors are clustered by session date.
- **M6. Selection.** A cell is eligible with at least 30 voting rows in at least 5 sessions.
  Discovery selects the eligible cell with the highest clustered z. The holdout tests that one cell:
  it passes with a mean above zero and z at or above 1.65.
- **M7. What sets the thresholds.** A cell that passes gives the defaults. If none passes, the vote
  has no measured edge, the report says so in those words, and the defaults are the pair named now:
  3 prints and 0.33. Three is the smallest count where a lean can be two against one, and 0.33 is
  the cut the operator has already seen. If the selected cell's holdout z is at or below -1.65, the
  vote points the wrong way: the branch isn't merged and the result goes to the operator.
- **M8. The profit gate.** For the selected cell, both halves: the rows that vote (the side in
  profit) beside the leans that don't vote because the side is out of profit, those scored on the
  lean's side. Reported, and not used to select.
- **M9. Timing** (ruling 2026-09-24), on the selected cell's voting rows. The buckets are the five
  of `scripts/failed_auction_census.py` (overnight, cash open, midday, cash close, after close, with
  the cash session read from `MarketHoursSpec.cash_session`) and the five weekdays of the session
  date. Each is tested against the one-sided Bonferroni bar for ten cells, and a cell that passes is
  a candidate that needs its own holdout. The 46 half-hour slots are tested as one question first,
  by permuting outcomes across slots within each session date (`permutation_p` in
  `scripts/first_screen.py`); a single slot is read only if that test gives p below 0.05, and only
  with at least 20 rows. Below 20 a slot is reported and not tested. How wins and losses run across
  sessions is reported as the series of per-session means in date order, with a runs test on its
  sign.
- **M10. The count of comparisons** is 24: nine cells, one holdout test, two profit-gate arms, ten
  timing cells, the slot test, and the runs test. The report states how many of them would pass by
  chance.

## The measurement's result

Run 2026-10-07. **The vote has no measured edge.** The defaults stay at the pair named beforehand,
3 prints and 0.33, so no value in `LargeTradeConfig` or in the golden fixture moves. The holdout
doesn't point the wrong way, so rule M7 doesn't hold the merge.

The inputs, dumped from the main tree and kept outside the repo:

```bash
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart \
  -c "COPY (SELECT ts, instrument, threshold_contracts, trade_volume, side, price, trade_id
      FROM public.large_trade_alerts WHERE ts < '2026-10-07 12:00:00+00'
      ORDER BY instrument, ts) TO STDOUT WITH CSV HEADER" > /d/bs-worktrees/lt-measure/prints.csv
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart \
  -c "COPY (SELECT DISTINCT ON (instrument, timestamp) instrument, timestamp, high, low, close
      FROM public.minute_bars
      WHERE timestamp >= '2026-06-01' AND timestamp < '2026-10-07 12:00:00+00'
      ORDER BY instrument, timestamp, (source = 'history') DESC)
      TO STDOUT WITH CSV HEADER" > /d/bs-worktrees/lt-measure/bars.csv
```

26,595 prints and 358,984 bars. No `(instrument, timestamp)` pair has two bars (359,098 rows and
359,098 distinct pairs from 2026-06-01), so the `DISTINCT ON` dropped nothing.

The run, in the worktree:

```bash
PYTHONPATH=src python scripts/large_trade_study_measure.py \
  --prints /d/bs-worktrees/lt-measure/prints.csv --bars /d/bs-worktrees/lt-measure/bars.csv
```

Three things a reader of the numbers needs:

- **The script was run twice, and the second run is the one below.** The first draft took a bar up
  to one minute old as "a bar at the read time". That let a read at the daily close be scored across
  the break, which M1 doesn't allow, so the script now needs a bar stamped at the read minute. The
  change follows the rule written before the run and moved no verdict: the first run gave the same
  selected cell, holdout z +0.52, and the same fallback.
- **The last price is the close of the minute that starts at the read time**, as `forward_window`
  defines its reference. The prints stop at the read time and the outcome starts from that close, so
  no part of the outcome is inside the vote.
- **3,738 read times fell where the market was closed**, because the grid runs from a contract's
  first print to its last without a break for weekends or the daily halt. With the market open, 92
  read times had no bar.
- **The holdout, profit-gate, horizon and timing figures are for 5 and 0.33**, the pair the
  discovery half selected. The pair that ships, 3 and 0.33, is the fallback and has no holdout row
  of its own. Its discovery row is in the nine-cell table, and it is negative like the other eight.
- **The script differs from the live tracker in two small ways.** It drops a stored print whose
  recorded floor isn't the product's current floor (112 rows), where the tracker keeps any print
  at or above the current floor. And its last price is the close of the read minute, so the profit
  gate sees up to 60 seconds more price than a live read does. Neither reaches the outcome.

### Rows

7509 reads (ES 1948, GC 3247, NQ 2314) over 83 session dates, from 2026-06-15 to 2026-10-07; discovery 3731, holdout 3778.
Dropped: another floor 112, dying contract 397, forward hour not covered 370, market closed, no bar 3738, market open, no bar 92.
Drift (mean 60-minute change in points): ES discovery +0.211, ES holdout +0.365, GC discovery -0.360, GC holdout +0.013, NQ discovery -0.211, NQ holdout +2.237.

### The nine cells, voting rows, discovery half (M4, M6)

| min prints | lean share | n    | sessions | mean (T3) | wins  | z     | eligible |          |
|------------|------------|------|----------|-----------|-------|-------|----------|----------|
| 2          | 0.20       | 1239 | 36       | -0.054    | 48.9% | -1.15 | yes      |          |
| 2          | 0.33       | 970  | 34       | -0.057    | 49.6% | -1.03 | yes      |          |
| 2          | 0.50       | 721  | 34       | -0.092    | 49.0% | -1.53 | yes      |          |
| 3          | 0.20       | 1167 | 36       | -0.060    | 48.2% | -1.32 | yes      |          |
| 3          | 0.33       | 863  | 34       | -0.039    | 49.9% | -0.66 | yes      |          |
| 3          | 0.50       | 579  | 34       | -0.102    | 48.7% | -1.43 | yes      |          |
| 5          | 0.20       | 973  | 36       | -0.061    | 47.8% | -1.30 | yes      |          |
| 5          | 0.33       | 653  | 34       | -0.038    | 49.8% | -0.57 | yes      | selected |
| 5          | 0.50       | 433  | 33       | -0.090    | 48.7% | -1.00 | yes      |          |

Every cell has a mean below zero in the discovery half. The rule selects the highest z, which here
is the least negative.

### The holdout (M6, M7)

| min prints | lean share | n   | sessions | mean (T3) | wins  | z     | verdict |
|------------|------------|-----|----------|-----------|-------|-------|---------|
| 5          | 0.33       | 699 | 34       | +0.039    | 49.1% | +0.54 | no edge |

The vote has no measured edge. The defaults are the pair named beforehand, 3 and 0.33.

### The other horizons for 5 and 0.33, reported only (M3)

| half      | horizon | n   | mean (T3, no drift) | wins  |
|-----------|---------|-----|---------------------|-------|
| discovery | 15 min  | 652 | -0.039              | 44.9% |
| discovery | 30 min  | 652 | -0.046              | 47.1% |
| holdout   | 15 min  | 699 | +0.001              | 50.2% |
| holdout   | 30 min  | 699 | +0.022              | 48.8% |

### The profit gate for 5 and 0.33 (M8)

| half      | arm                    | n   | sessions | mean (T3) | wins  | z     |
|-----------|------------------------|-----|----------|-----------|-------|-------|
| discovery | in profit, votes       | 653 | 34       | -0.038    | 49.8% | -0.57 |
| discovery | out of profit, no vote | 672 | 36       | +0.111    | 54.5% | +1.62 |
| holdout   | in profit, votes       | 699 | 34       | +0.039    | 49.1% | +0.54 |
| holdout   | out of profit, no vote | 686 | 35       | +0.065    | 55.1% | +1.33 |

The leans that don't vote, because their side is out of profit, scored above the leans that do in
both halves. Neither half reaches 1.65 alone. The two halves point the same way, though, and two
independent z values of +1.62 and +1.33 combine to about +2.1 (analytic: their sum over the square
root of 2; not recomputed from the rows). So the gate, as shipped, keeps the weaker half of the
leans on this sample. The arm was reported and not tested (M8), it is one of 24 comparisons, and
the gate isn't changed on it. It is a candidate for a discovery round of its own: the question is
whether a lean whose side is under water is the better read, which is close to what ABSORBED
claimed.

### Timing for 5 and 0.33, voting rows of both halves (M9)

| cell        | n   | sessions | mean (T3) | wins  | z     | t     | bar  | reading |
|-------------|-----|----------|-----------|-------|-------|-------|------|---------|
| overnight   | 881 | 62       | +0.033    | 51.6% | +0.58 | +0.57 | 2.66 | no      |
| cash_open   | 64  | 39       | +0.344    | 53.1% | +1.22 | +1.21 | 2.71 | no      |
| midday      | 295 | 61       | -0.073    | 47.1% | -0.66 | -0.65 | 2.66 | no      |
| cash_close  | 50  | 32       | -0.434    | 26.0% | -2.01 | -1.98 | 2.74 | no      |
| after_close | 62  | 36       | -0.095    | 43.5% | -1.25 | -1.24 | 2.72 | no      |
| Mon         | 256 | 12       | +0.162    | 55.1% | +1.31 | +1.26 | 3.11 | no      |
| Tue         | 283 | 15       | +0.015    | 50.5% | +0.19 | +0.18 | 2.98 | no      |
| Wed         | 291 | 14       | -0.106    | 45.7% | -1.15 | -1.11 | 3.01 | no      |
| Thu         | 233 | 14       | -0.059    | 43.3% | -0.60 | -0.58 | 3.01 | no      |
| Fri         | 289 | 13       | +0.003    | 51.9% | +0.03 | +0.03 | 3.05 | no      |

No bucket and no weekday passes its bar.

Slot test, the 46 half hours as one question: p = 0.0127 over 1352 rows. It passes, so the slots
with at least 20 rows are read. A slot is counted in half hours from 18:00 on the exchange clock.
Slot 46 holds one row, a bar stamped inside the daily halt.

| slot | n  | sessions | mean (T3) | wins  | z     | reading    |
|------|----|----------|-----------|-------|-------|------------|
| 0    | 14 | -        | -         | -     | -     | not tested |
| 1    | 16 | -        | -         | -     | -     | not tested |
| 2    | 18 | -        | -         | -     | -     | not tested |
| 3    | 13 | -        | -         | -     | -     | not tested |
| 4    | 12 | -        | -         | -     | -     | not tested |
| 5    | 19 | -        | -         | -     | -     | not tested |
| 6    | 15 | -        | -         | -     | -     | not tested |
| 7    | 21 | 18       | -0.144    | 42.9% | -0.64 | read       |
| 8    | 21 | 18       | +0.293    | 61.9% | +1.13 | read       |
| 9    | 27 | 23       | +0.388    | 70.4% | +2.11 | read       |
| 10   | 30 | 24       | +0.160    | 53.3% | +1.21 | read       |
| 11   | 29 | 22       | +0.003    | 51.7% | +0.02 | read       |
| 12   | 29 | 23       | -0.064    | 48.3% | -0.42 | read       |
| 13   | 27 | 23       | +0.211    | 70.4% | +1.04 | read       |
| 14   | 25 | 23       | -0.015    | 44.0% | -0.07 | read       |
| 15   | 35 | 30       | +0.245    | 65.7% | +1.33 | read       |
| 16   | 27 | 20       | +0.117    | 51.9% | +0.95 | read       |
| 17   | 32 | 25       | +0.054    | 56.2% | +0.34 | read       |
| 18   | 35 | 27       | +0.103    | 51.4% | +0.50 | read       |
| 19   | 29 | 25       | +0.185    | 65.5% | +0.98 | read       |
| 20   | 38 | 32       | +0.264    | 50.0% | +0.76 | read       |
| 21   | 39 | 33       | -0.048    | 43.6% | -0.30 | read       |
| 22   | 49 | 33       | -0.084    | 53.1% | -0.59 | read       |
| 23   | 33 | 27       | -0.087    | 45.5% | -0.59 | read       |
| 24   | 33 | 30       | -0.051    | 45.5% | -0.42 | read       |
| 25   | 37 | 34       | -0.090    | 54.1% | -0.57 | read       |
| 26   | 31 | 25       | +0.090    | 58.1% | +0.52 | read       |
| 27   | 35 | 28       | +0.095    | 45.7% | +0.46 | read       |
| 28   | 39 | 29       | +0.491    | 48.7% | +1.23 | read       |
| 29   | 36 | 26       | +0.283    | 58.3% | +1.07 | read       |
| 30   | 37 | 34       | -0.815    | 37.8% | -2.34 | read       |
| 31   | 39 | 30       | +0.170    | 51.3% | +0.40 | read       |
| 32   | 25 | 22       | +0.615    | 56.0% | +1.88 | read       |
| 33   | 41 | 30       | -0.615    | 36.6% | -1.74 | read       |
| 34   | 36 | 26       | -0.483    | 38.9% | -1.37 | read       |
| 35   | 37 | 31       | +0.034    | 56.8% | +0.13 | read       |
| 36   | 27 | 22       | +0.106    | 59.3% | +0.48 | read       |
| 37   | 37 | 29       | -0.039    | 54.1% | -0.23 | read       |
| 38   | 25 | 23       | +0.132    | 44.0% | +0.74 | read       |
| 39   | 36 | 30       | -0.002    | 44.4% | -0.01 | read       |
| 40   | 32 | 28       | +0.508    | 56.2% | +1.99 | read       |
| 41   | 24 | 22       | -0.040    | 33.3% | -0.12 | read       |
| 42   | 23 | 21       | -0.647    | 26.1% | -2.10 | read       |
| 43   | 27 | 24       | -0.253    | 25.9% | -0.92 | read       |
| 44   | 25 | 23       | +0.052    | 56.0% | +0.36 | read       |
| 45   | 36 | 29       | -0.194    | 36.1% | -2.35 | read       |
| 46   | 1  | -        | -         | -     | -     | not tested |

The slot test says the time of day changes how the vote does, and it doesn't say which slot. Five
of the 39 slots read have a z beyond 1.96 either way (9 and 40 above; 30, 42 and 45 below), where
chance alone gives about two. Each is a candidate that needs its own holdout, and none of them
changes the vote here.

Per-session mean in date order: +0.51 +0.54 +0.33 -0.32 -0.79 -1.36 +0.17 -0.69 -1.13 -2.61 -0.17 +0.45 +0.31 -0.08 -0.06 +0.17 -0.02 -0.42 +0.76 +1.54 -1.36 -0.36 -0.30 +0.11 -0.04 +0.08 -0.29 -0.06 +0.14 -0.30 -0.23 -0.06 +0.07 -0.19 +0.25 +0.36 -0.03 +0.24 -0.34 -0.00 -0.82 -0.59 +0.38 -0.12 -0.12 +0.32 -0.34 -0.76 -0.06 +0.11 +0.36 +0.00 +0.39 -0.69 +1.59 +0.53 +0.01 -0.00 -0.70 +0.36 +0.65 -0.14 -0.37 +0.00 -0.45 +0.27 -0.05 +0.18.
Runs test on its sign: 37 runs against 34.5 expected, z = +0.61. Wins and losses don't cluster
across sessions.

### Comparisons (M10)

24 comparisons. At 0.05 each, about 1.2 of them pass by chance alone. One passed, the slot test.

## Mutation

Run 2026-10-07 at `e7561a3d`. Each mutant changes one guard in `read_study`
(`indicators/large_trades/study.py`) or in `classify_large_trades` (`ai/mech_dimensions.py`). The
tests that judge it are `tests/ai/test_mech_dimensions_large_trades.py`, which assert on the finding
the classifier returns. The harness checks that the target text occurs once, writes the mutant, runs
the file, and writes the original bytes back. Baseline 46 passed; 46 passed again after the last
revert; `git status --short` empty.

| # | Mutant | Result | Tests that failed |
|---|---|---|---|
| V1 | The vote ignores the print floor | killed | 2 |
| V2 | The vote ignores the profit gate | killed | 5 |
| V3 | A lean votes with no last price | killed | 2 |
| V4 | The print floor is exclusive (`>` for `>=`) | killed | 12 |
| V5 | The deciding window's floor is exclusive | killed | 1 |
| V6 | The thin fallback needs two prints | killed | 2 |
| V7 | The lean share is exclusive | killed | 1 |
| V8 | The lean's side is inverted | killed | 4 |
| V9 | The one-sided side is inverted | killed | 21 |
| V10 | ONE_SIDED needs both sides empty | killed | 17 |
| V11 | Buyers in profit only above their average | killed | 8 |
| V12 | The buyers' profit test is inverted | killed | 12 |
| V13 | Sellers in profit only below their average | killed | 2 |
| V14 | The sellers' profit test is inverted | killed | 5 |
| V15 | The sellers' test reads the buyers' average | killed | 6 |
| V16 | The classifier never votes | killed | 14 |
| V17 | The classifier votes on any lean | killed | 7 |
| V18 | The classifier votes the other side | killed | 14 |
| V19 | A study with no window list isn't deferred | killed | 1 |
| V20 | A balanced window reads LEANING | killed | 5 |
| V21 | No prints reads BALANCED | killed | 5 |

21 of 21 killed.

### The review's mutants

The code review (`docs/large-trades-study-code-review-2026-10-07.md`) applied 13 mutants of its own
at `e7561a3d`, outside this table's two files, and nine survived. Its findings F2 to F7 are those
nine. The fix pass is `1c11c983`: eight tests and no product code. Re-run 2026-10-07 at that
commit with the same harness, each mutant against the test files named:

| # | Mutant | File | Result | Test that failed |
|---|---|---|---|---|
| T1 | `on_trade` never prunes the store | `tracker.py` | killed | `test_a_new_print_drops_the_held_prints_a_day_older_than_it` and the seeded form |
| T2 | `seed_prints` inserts newest first | `tracker.py` | killed | `test_a_new_print_drops_the_seeded_prints_a_day_older_than_it` |
| T3 | A buy lean is judged at the sellers' average | `study.py` | killed | `test_a_lean_is_judged_at_its_own_average_price_and_not_the_other_sides[BUY-SELL]` |
| T3, mirrored | A sell lean is judged at the buyers' average | `study.py` | killed | the same test, `[SELL-BUY]` |
| T4 | The last price ignores the contract asked for | `tracker.py` | killed | `test_the_study_takes_no_last_price_from_another_contract` |
| T5 | The seed query has no 24-hour bound | `seeder.py` | killed | `test_the_seed_leaves_a_print_older_than_a_day_in_the_database` |
| T6 | A read's study holds prints after the read time | the script | killed | `test_a_print_after_the_read_time_is_not_in_the_study_of_that_read` |
| T7 | A read's study holds prints older than 24 hours | the script | killed | `test_a_print_a_day_before_the_read_time_is_not_in_the_study_of_that_read` |
| T8 | `report()` selects on the holdout half | the script | killed | `test_the_report_selects_on_the_discovery_half_and_a_passing_pair_sets_the_defaults` |
| T9 | A passing pair never sets the defaults | the script | killed | the same test |

10 of 10 killed; the four test files pass again after the last revert (142 passed).

Two notes on what these tests can and can't show:

- **The store's bound is read at an earlier clock.** `get_state` filters by age on every read, so a
  store that never prunes returns the right study at the present time. The tests ask for the state
  one minute after the old print, where a print that was dropped stays gone and one that was kept
  shows again.
- **T7 doesn't change a vote.** No window reaches back 24 hours, so a print that old moves only the
  recency fields of the study. The test pins the slice to the tracker's own bound through
  `seconds_since_sell`.

## Trace to request

Run 2026-10-07 on `a5fdb344...ced1728b`, 12 commits and 26 files, against the two requests quoted at
the top. It was run in the author's context, so the code review is the independent read.

**Missing: 1, a judgement call.** The request asks for "a better analysis capability from this
specialist". The study computes eight measures over four windows, and the trader sees one sentence
of them: the deciding window, its counts and its side. Size, rate, recency, the sequence, the change
against the window before, and bursts are stored in `cells` and shown on no card. The card that
would show them is a design for the operator (DECIDED 7), so the capability is built and stored and
only partly on the page.

**Unasked: 0.** The directive's three rule edits, the contract's enum, the golden fixture's two
keys, the mock's state list and the ledger entry each follow from a state that no longer exists or
from a standing rule. The measurement's timing tables are the ruling of 2026-09-24.

**Misread: 0, with one reading the operator hasn't seen.** O1 was "thresholds set by a measurement
before the vote goes live". The measurement ran and found no edge, and rule M7, which I wrote after
the go, keeps the vote on at the fallback pair in that case. A second honest reading of O1 is that a
vote with no measured edge doesn't go live at all. It is in `## Open` for the operator.

Each example in the first request has its place: "the net" is `net_volume` and `net_share` per
window; "the size" is the volume, the largest print and the average size; "the frequency" is the
count and rate per side; "the only large trade recently was a buy" is ONE_SIDED on the thin
fallback window with the recency facts; "the net over the last x is x meaning y" is the sentence
with the state and the vote. The four windows are the operator's own.

## Open

- **Premise 18 is answered: the lean doesn't predict the next hour.** See "The measurement's
  result". The vote ships with no measured edge, which is what rule M7 set down before the run,
  and it adds a voice at weight 1.0 to the fusion. **Answered 2026-10-07: the operator ruled that
  the vote goes live** (`tasks/operator-rulings.md`, 2026-10-07, the third large-trades entry).
- **The deploy waits for the Intel tab session** (same ruling), so one deploy carries both, and it
  still needs the operator's word when both are ready.
- **Answered 2026-10-07: the wording stands, and the windows go behind a dropdown on the
  card** (same ruling, the fourth large-trades entry). Item 4 keeps the one-line read and the
  four evidence sentences as drafted. Item 5 builds no long card: the per-window measures sit
  behind a fold on the LARGE-PRINTS card, closed by default. Red `9dae263a`, green `551d72cb`,
  merged as `6e4a3240`. See "The windows behind a fold".
- **The profit gate keeps the weaker half of the leans on this sample** (review F1; the M8 table).
  Not acted on: it was never a tested comparison. It goes to the next discovery round with its own
  held-out days.
- **A session-window vote can rest on old prints** (review F9). Three buys just after the evening
  open and none since still decide the next afternoon, about 23 hours later, and vote LONG if price
  is above their average. This is DECIDED 2 as written and it is what the measurement scored.
  **Answered 2026-10-07: the operator accepts it as it is**, so no bound on the newest print's age
  is added (same ruling).
- **`scripts/specialist_scenarios.py` still names the old states** for large trades (review F10).
  It holds the scenarios that grade the LLM prompt `skills/specialists/large_trades.md`, which
  DECIDED 8 left as written, so the two are stale together and move together. Its tests pass.
- **`get_state` builds the study on every call**, the 60-second observability call included (review
  F11). At a few hundred prints a day that is small; not measured.

## The windows behind a fold

Item 5 of the operator's closing answers (ruling in `tasks/operator-rulings.md`, 2026-10-07,
the fourth large-trades entry): "make it a drop down to expand (so that we dont interrupt the
design of the rest of the page)". A fold on the existing card, in the pattern the BIAS card
already uses, not a new card: one row per window with the buys, the sells, the net, the two
average prices and the largest print, and a DECIDES mark on the window that decided the read.

- Red `9dae263a`: `normalizeFinding` carries no print windows and the card draws no fold.
- Green `551d72cb`: `printCellsOf` in `specialistCycle.ts` keeps the named windows of a
  `large_trades` row with its deciding name; `PrintWindows.tsx` draws the closed fold;
  `SpecialistCard.tsx` mounts it where `printCells` is present. 47 passed on the two files.
- The branch took `main` at `178f9ea1` with no conflict; on that tree `npx tsc -b` is clean,
  the full `npx vitest run` is 199 files and 2979 tests passed, and `check:no-legacy-client`
  is clean. Merged to `main` as `6e4a3240`. Not deployed: the deploy still waits for the
  Intel tab session and the operator's word.

## What produces the read

The read on the Intel page's LARGE-PRINTS card is not the LLM prompt in
`skills/specialists/large_trades.md`. All 742 reads of the last 14 days carry provider `mech`, model
`mech-dimensions-v1` (query Q1). The producer is `classify_large_trades` in
`src/booksmart/ai/mech_dimensions.py:848`. Its input is `LargeTradeTracker.get_state`
(`src/booksmart/indicators/large_trades/tracker.py:145`), and its rule, in order:

1. No print in `recent_alerts`: NEUTRAL.
2. The newest print drove into an opposing level that BROKE, and a follow-through fired for that
   print: CONTINUATION, voting the print's side.
3. That level HELD: ABSORBED, voting against the print.
4. Both BUY and SELL among `recent_alerts`, and no follow-through joined to any of them: TWO_SIDED.
5. Anything else: a degraded NEUTRAL with a `failure_class`.

## Answer 1: why it is always two-sided

Measured, 2026-09-23 to 2026-10-07, one read per hour per product (Q1):

| State | ES | NQ | GC |
|---|---|---|---|
| TWO_SIDED | 198 | 190 | 106 |
| NEUTRAL, degraded (an input was missing) | 28 | 38 | 100 |
| NEUTRAL, no prints | 18 | 19 | 42 |
| ABSORBED | 3 | 0 | 0 |
| CONTINUATION | 0 | 0 | 0 |
| Reads | 247 | 247 | 248 |

The dimension cast a directional vote in 3 of 742 reads. Three causes, in the order they bind:

1. **The window is the last 10 prints, with no time limit.** `recent_alerts` is
   `deque(maxlen=recent_alert_limit)` (`tracker.py:53`), and `recent_alert_limit` is 10 in all three
   templates. At the read times, the oldest of the 10 had a median age of 96 minutes on ES, 114 on
   NQ and 622 on GC, and a 90th percentile of 3,257 minutes on GC (Q2-A). Ten prints hold both sides
   in 97.2%, 98.8% and 100% of reads. So step 4's first condition is true almost always.
2. **The only exit from TWO_SIDED is a follow-through, and follow-through is rare by calibration.**
   Its thresholds sit near the 99th percentile of net volume after a print (D130; the comments in
   `config/templates/*.yaml` under `large_trades:`). Of all prints in the 14 days, 220 of 6,306 on
   ES, 103 of 2,107 on NQ and 30 of 305 on GC ever got one (Q2-B): 3.5%, 4.9% and 9.8%. A window is
   also keyed by side (`tracker.py:215`), so a second same-side print inside an open window opens
   none and can never own a follow-through.
3. **A direction needs a third input as well.** CONTINUATION and ABSORBED both need an
   `absorption_at_levels` verdict at an opposing level at the print's price. GC is the control: a
   follow-through is joined to one of its last 10 prints in 59.3% of reads (Q2-A), and those reads
   land in the degraded NEUTRAL (100 reads), not in a direction.

Q2-A rebuilds the last 10 from `public.large_trade_alerts`. The live list is also emptied by
`reset_session`, which the rebuild ignores, so its shares are approximate; they predict TWO_SIDED at
about 84% (ES) and 81% (NQ) against the 80% and 77% observed.

Ruled out:

- **Trades lost before the tracker** (the queue eviction of `tasks/large-trade-eviction-signal-path-2026-10-04.md`).
  That report found the same states on ES 2026-09-30, a session with no lost print.
- **The LLM specialist.** No read in the window came from it.

## Answer 2: why follow-through is the measure for a lean

It is inherited doctrine, not a measurement. The specialist's prompt says a lone large print is a
footprint: "you only EARN a directional vote when a FOLLOW-THROUGH has fired"
(`skills/specialists/large_trades.md:34`). The mechanical classifier copied that
(`docs/mech-dimension-feasibility.md` section 6: "The spec makes the fired follow-through
mandatory"). Two things make it a poor lean measure:

- It isn't a statement about large trades. A follow-through window sums **every** trade on the
  print's side, net of the other side, for 60 or 300 seconds (`tracker.py:229-243`). It says nothing
  about the other large prints, and nothing about price.
- A threshold set at the 99th percentile is an alarm for an unusual minute. It can't serve as the
  routine answer to "which side are the large trades on".

## What a time-windowed read returns at the same read times

Large prints in the 60 minutes before each of the same 742 reads (Q2-C):

| Reading | ES | NQ | GC |
|---|---|---|---|
| No print | 49 | 39 | 123 |
| One side only | 54 | 40 | 82 |
| Both sides, net at least 33% of the volume one way | 62 | 74 | 21 |
| Both sides, net under 33% | 82 | 94 | 22 |
| Median prints in the window | 5 | 5 | 1 |

The 33% cut is an illustration, not a proposed threshold. The read varies, which the current state
does not. **Whether the lean predicts anything is not measured.** The diagnosis of 2026-09-20
(`docs/signal-review/2026-09-20/diagnosis.md`, not re-run here) scored liquidity, delta, options and
svi at 44% to 52% on the side at 60 minutes, so a new vote shouldn't be assumed to carry edge. GC
prints about once an hour, so a 60-minute window is often empty there.

## The design as proposed (the operator's answers are in DECIDED)

**Input.** Every qualifying print inside a time window, in place of the last 10. The tracker keeps
prints for the longest window and reseeds by time from `public.large_trade_alerts` on a restart.

**Windows.** Four, named in the read: 30 minutes, 1 hour, 4 hours, and session (since the 18:00 New
York open). The proposal listed three; the operator added the 1-hour window.

**Measures, per window and per side:**

| # | Measure | What it says |
|---|---|---|
| 1 | Count and rate | Buys against sells; prints per hour |
| 2 | Volume | Buy contracts, sell contracts, net, and net as a share of the total |
| 3 | Size | The largest print, its side and age; the mean size per side; each as a multiple of the floor |
| 4 | Recency | The newest print; the time since the last print on each side; "the only print" case |
| 5 | Sequence | The current same-side run, and when the side last flipped |
| 6 | Change | Net now against the window before it: building, fading, or flipped |
| 7 | Position | The average price of the large buys and of the large sells against the last price: which side is in profit |
| 8 | Bursts | Same-side prints seconds apart, counted as one order (the tracker already clusters these) |
| 9 | Baseline (later) | Today's rate and size against the same half-hour slot of past sessions; needs stored history |

Measure 7 does the job follow-through and the absorption join were meant to do (was the aggression
paid), from data the dimension already has on every read.

**States.** Four, with the side carried by the bias: QUIET (no print), ONE_SIDED (every print on one
side), LEANING (both sides, net past a threshold), BALANCED (both sides, net inside it).

**Sentence.** Built from the measures. Examples: "Only large print in the last 30 minutes: a 42-lot
buy, 6 minutes ago." "Last 4 hours: 9 large buys (310 contracts) against 3 sells (75), net 235 to
buyers." "Large buys outnumber sells 7 to 2 this session; the largest was a 120-lot buy at 09:41."
"Even over 4 hours (6 buys, 5 sells, net 10 to sellers); no lean."

**Vote.** ONE_SIDED and LEANING vote their side; BALANCED and QUIET don't vote. A floor on the
evidence keeps one print at the threshold from voting.

**What it replaces.** Follow-through as the gate, the last-10 list as the classifier's input, and
the CLIMAX state, which was never computable. The follow-through alerts themselves (the bus event,
`public.large_trade_followthroughs`, the history lines) are a separate product and stay.

**Surfaces** (found by grep at `44c145c5`): `STATE_ENUMS` and `DEFER_STATE` in
`ai/specialists/contract.py:103,129`; the evidence sentences, the reversal counter, rule R7, and the
squeeze watch in `ai/mech_directive.py:103-118,496,664,1046`; the Intel card
(`frontend/src/features/intel/`); the tracker's seeding (`backfill/seeder.py`). Two more readers of
the last-10 list have the same weakness: `_eval_large_trade` (`signals/bias_tracker.py:692`) is true
when any of the 10 has the wanted side, which by cause 1 is nearly always true for both sides, and
`_check_large_trades` (`signals/trigger.py:206`) takes the newest of the 10 at any age.

## The four decisions as they were put

| # | Decision | My recommendation |
|---|---|---|
| O1 | Does a net lean vote without follow-through? It raises the dimension's votes from 3 of 742 reads to between 4 and 5 in 10 (the 60-minute window at the 33% cut), which makes the fusion and the bias more active | Yes, with the thresholds set by a read-only measurement on stored prints against forward price, reported by time of day (ruling 2026-09-24), before the vote goes live |
| O2 | Windows: 30 minutes, 4 hours and session for all three products, or scaled per product | The same three for all; GC's lean then comes mostly from the longer two |
| O3 | ABSORBED (a print into a level that held votes against the print): keep it on top, replace it with measure 7, or drop it | Replace it with measure 7. The absorption input was missing in 150 of 742 reads |
| O4 | The state names on the card: QUIET, ONE_SIDED, LEANING, BALANCED | As listed |

## Queries

All of them run through
`docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart`.

Q1, the states:

```sql
select instrument, state, bias, degraded, coalesce(failure_class,'-'), provider, model, count(*)
from booksmart_data.staging_specialist_findings
where specialist_key = 'large_trades' and generated_at >= now() - interval '14 days'
group by 1,2,3,4,5,6,7 order by 1, 8 desc;
```

Q2-A, the last 10 prints at each read time (`f` is the read times with `c` the bare contract):

```sql
select count(*) n, count(*) filter (where s.side='BUY') nb, count(*) filter (where s.side='SELL') ns,
       extract(epoch from (f.t - min(s.ts)))/60 oldest_min,
       count(*) filter (where exists (select 1 from public.large_trade_followthroughs ft
         where ft.instrument = f.c and ft.originating_trade_id = s.trade_id)) n_ft
from (select a.ts, a.side, a.trade_id from public.large_trade_alerts a
      where a.instrument = f.c and a.ts <= f.t and a.ts > f.t - interval '4 days'
      order by a.ts desc limit 10) s
```

Q2-B, the share of prints with a follow-through row: the same `exists` over every alert of the 14
days, grouped by instrument.

Q2-C, the windowed read:

```sql
select f.c, f.t, m.mins,
       count(a.ts) filter (where a.side='BUY') nb, count(a.ts) filter (where a.side='SELL') ns,
       coalesce(sum(a.trade_volume) filter (where a.side='BUY'),0) vb,
       coalesce(sum(a.trade_volume) filter (where a.side='SELL'),0) vs
from f cross join (values (15),(30),(60)) m(mins)
left join public.large_trade_alerts a
  on a.instrument = f.c and a.ts <= f.t and a.ts > f.t - make_interval(mins => m.mins)
group by 1,2,3;
```

Q3, the stored prints per contract and floor:

```sql
select instrument, threshold_contracts, count(*) as alerts, min(ts) as first_ts, max(ts) as last_ts,
       count(distinct (ts at time zone 'America/New_York' + interval '6 hours')::date) as session_days
from public.large_trade_alerts group by 1, 2 order by 1, 2;
```

Q4, the bar coverage of those prints:

```sql
select a.instrument, count(*) as alerts,
       count(b0.instrument) as with_bar_now, count(b60.instrument) as with_bar_60m
from public.large_trade_alerts a
left join public.minute_bars b0
  on b0.instrument = a.instrument and b0."timestamp" = date_trunc('minute', a.ts)
left join public.minute_bars b60
  on b60.instrument = a.instrument
 and b60."timestamp" = date_trunc('minute', a.ts) + interval '60 minutes'
where a.threshold_contracts in (15, 20, 25)
group by 1 order by 1;
```

# Repair of the short volume profile: plan

```
STATUS: complete
LAST UPDATED: 2026-10-05T17:04:36Z, after the prose gate printed no alert. On disk now: the CONTRACT (not frozen, brought into line with pass 7 and with the third leg's changes in pass 8), the Premises table (re-checked: A9 replaced, A10 added, F3 superseded, G1 to G26 added), the Decisions section (VR1 to VR16), the Steps section (phases 1 to 5, twelve commits), the Deploy section, the Risks and escalation section, the "Open items" section (the OPEN list the other sections cite by item number, seven items), the review need check, and Working notes passes 1 to 8. The first leg ended on an API error after 13:28Z; the second leg ran from 14:02Z to its last write at 15:12Z and ended on a session limit; the third leg ran from 16:13Z.
TOOLS: first leg: Bash answered `git rev-parse HEAD` with 09f881f2 at 12:36:41Z and with cc55758f at 13:27:18Z; PowerShell answered the same sha at 13:28:17Z and every psql read from 12:38Z to 13:23Z. Second leg: Bash and PowerShell both answered `git rev-parse HEAD` with 7cb305d2 at 14:02:07Z; Bash answered a0f5cc35 at 14:49:13Z and PowerShell the same sha at 14:48:28Z with a psql read. Third leg: Bash and PowerShell both answered `git rev-parse HEAD` with 15c92271 at 16:13:14Z; PowerShell answered it again at 16:54:44Z with a psql read, and Bash at 17:04:07Z with the prose gate. `git diff --stat 09f881f2 HEAD -- src tests scripts` printed nothing at 15c92271, so the notes' `file:line` still resolve.
DECIDED: VR1 to VR16 in the Decisions section are locked. Five phases, twelve commits. No migration. A review is needed before the merge (VR15). The third leg's changes against pass 6 are listed at the end of Working notes pass 8.
OPEN: Nothing is left for the planner. The file is not committed, and the CONTRACT is not frozen; both are the dispatching session's. Two of the seven open items stand before the go for phases 2 to 5: item 3 (the cost of the read inside a cash session, with its query and its 5,000 ms threshold) and item 6 (the operator's decision on the five bullets of deliverable 4). Items 1, 2, 4, 5, and 7 are separate decisions this plan leaves alone. Next, for the dispatching session: commit this file path-scoped, take item 6 to the operator, and run item 3 inside a cash session with no hold window in force. Phase 1 is read-only measurement code and can be dispatched once the plan is accepted. The 13:25Z hold window is in force until 20:00Z, and a second runs 20:55Z to 22:00Z: no test run beyond one small file and no scan of `public.trades`.
```

Planner: `opus-planner-xhigh`. Brief: `tasks/vp-profile-repair-plan-brief-2026-10-05.md`. Tree read at `09f881f2`.

## CONTRACT

**FROZEN:** YYYY-MM-DD

Request record: `tasks/operator-rulings.md:11064-11078` (the operator's "2. fix it", answering the report that nothing in `main` repairs the short profile between restarts). The dispatching session's reading, which this plan can't widen: "it" is the shortfall of the stored row and of the live profile, and the go names no deploy.

Terms. The **tape** is `public.trades` for the product's contract with `source` in (`live`, `backfill_vp`), the set the startup seed reads. A **repair cycle** is one pass of the new loop, 60 s apart. The **head** is the newest exchange stamp the tracker has taken this session.

**Deliverables**

1. **The live profile repairs itself.** When the tape holds more volume for the session than the live profile does, the profile is brought to the tape's volume without a process restart. The bound: a print the tracker never received is in the profile by the end of the second repair cycle that starts after the tracker's head has passed that print's stamp. That is 120 s of waiting plus the database time of those two cycles, and every statement in them is cut off at 30 s. Three conditions, all stated because the bound doesn't hold without them: the tape holds the print when the read runs; the tracker takes at least one trade after the cycle that armed the comparison; and the tape's total below the cut is above the profile's own total below it, because a tape that is behind the profile is not read into it. Where a condition fails, every later cycle reads the whole session again.
2. **The stored row holds the session's tape.** The reset stores the row as it does now. The row is then overwritten from the tape whenever the tape for the closed session (`[session open, session open + 24 h)`) holds strictly more than the row in the table: once at the first cycle 60 s or more after the reset, and once at the first completed comparison of the next session, which is when a late bridge has delivered the rest. A row whose save failed at the reset is written by the same two passes. The passes run only for a close at which this process took a snapshot, and the record of that close is held in memory, so a restart before the second pass leaves the row as the first pass left it. **The late trades:** a trade stamped before the reset that reaches the tracker after it does not enter the new session's histogram. It stays in the tape, and the second pass puts it in the closed session's row.
3. **A database-only test of a stored row.** `scripts/vp_row_completeness.py` reads `public.volume_profile_snapshots` and `public.minute_bars` and prints, for each stored row, the row's total, the bars' total over the row's session, their ratio, and one verdict: `short` (under 0.99), `complete` (0.99 to 1.01), `over` (above 1.01), or `no bars`. No column and no migration.
4. **The three readers are not gated, and what they read changes.** The directive's raw-profile rules (R6, R8), construction's levels and stops, and the terminal's profile frame keep reading `get_state()` with no new field and no hold. The process learns that the profile is short in the same step that repairs it, so no interval exists in which it knows and hasn't acted. What follows is **a change to when a signal fires and to what the trader receives, and it is the operator's decision before any of it is built**:
   - On a session with loss, R6, R8 and construction read a repaired value area and point of control within the bound of deliverable 1, where today they read a short one until the next restart. Signals that fired or held on the short levels can go the other way, and stops and targets taken from the profile move. The frame draws the repaired profile. After the heatmap regroups its ticks, after a feed gap, and after a contract roll, the profile holds the contract's tape for the session inside the same bound, where today it starts again from nothing or keeps the hole.
   - The prior-day levels and the naked points of control move when the stored row is overwritten: one to two minutes after the reset, and on a late-bridge day once more in the first two minutes of the next session.
   - A repair that moves the value area drops the open acceptance run without publishing, so a session with continuing loss produces fewer acceptance and rejection events than it does now. The excursion's ledger row then closes as `EXPIRED` or `INVALIDATED` without the run's counts, which is what a regrouping does to it today.
   - The live profile can hold, mid-session, what it holds today only after a restart: `backfill_vp` rows, and on ES and NQ the prints stamped inside the 16:15 to 16:30 ET break.
   - A print stamped below the cut of a repair that reaches the tracker afterwards is not counted when it arrives. It enters at a later cycle, from the tape. On a day when the bridge delivers a span twice, the tape holds both deliveries and the repaired profile and row follow it (OPEN item 4).

One docstring sentence in `src/booksmart/episodes/runner.py` is corrected, because the repair makes it false (note S21). It is not a deliverable.

**Checks that decide done** (each is pass or fail)

- C1. `PYTHONPATH=src python -m pytest tests/scripts/test_vp_row_completeness.py tests/indicators/test_volume_profile_session_floor.py tests/indicators/test_volume_profile_tape_repair.py tests/test_profile_repair.py -q -p no:cacheprovider` passes with the counts the Steps section gives for each of the four files, and no failure.
- C2. The six baselines hold with the same command form: `tests/indicators/test_volume_profile_tracker.py` 60 passed, `tests/test_value_area_acceptance.py` 32 passed, `tests/test_volume_profile_repo.py` 8 passed, `tests/test_replay_seeder.py` 21 passed, `tests/test_indicator_reset.py` 3 passed, `tests/test_main_snapshot_scheduling.py` 47 passed. No existing test file is edited.
- C3. Every mutation in the Steps section was applied, killed by the test the step names, and reverted, and the implementer's report lists each one with the failing assertion.
- C4. `PYTHONPATH=src python -m pytest tests -q` passes with no failure, `python -m ruff check --no-cache src scripts tests` prints `All checks passed!`, and `python scripts/vale_changed.py` prints no alert (caller's gates).
- C5. `git diff --stat <branch point> -- alembic config skills frontend deploy services src/booksmart/feeds src/booksmart/recorder src/booksmart/core src/booksmart/ai src/booksmart/signals src/booksmart/backfill/seeder.py src/booksmart/indicators/volume_profile/repository.py` prints nothing, where the branch point is the `main` commit the worktree was made from.
- C6. Four greps over the finished tree. `git grep -n "daily_snapshot_failed" -- src` prints exactly one line and it is in `src/booksmart/backfill/profile_repair.py`. `git grep -c "profile_repairer.close_session(" -- src/booksmart/main.py` prints `src/booksmart/main.py:1`. `git grep -c "start_profile_repair(" -- src/booksmart/main.py` prints `src/booksmart/main.py:1`. `git grep -n -F "volume_profile.reset_session()" -- src/booksmart/main.py` prints nothing.
- C7. `PYTHONPATH=src python scripts/vp_row_completeness.py --since 2026-10-01 --until 2026-10-03` prints a line for `2026-10-01 GCZ6` whose verdict is `complete` and a line for `2026-10-02 NQZ6` whose verdict is `short` (premise G1: 0.9999 and 0.5242).
- C8. After the deploy, for each of the three products, `public.system_metrics` holds a row with `component = 'volume_profile'` and `metric_name = 'repair_failures'` stamped within ten minutes of the process start, and the newest value is 0. Once the market is open and the product has taken trades for five minutes, it also holds a `repair_read_ms` row stamped after the process start. The Deploy section gives both queries.
- C9. After the first session that closes under the new image and the first two repair cycles of the session after it, each product's stored row for that close has `total_volume` at or above the `live` tape's total over `[session open, session open + 24 h)`. The Deploy section gives the query. The check reads `live` rows only, because the coverage audit can add `backfill_vp` rows for a closed session hours later.

**Anti-goals**

- No change to `BaseFeed` or `BaseOptionsFeed`, and no Rithmic path in Python.
- No alembic revision, no new column, no new table.
- No rewrite and no backfill of a stored row that is in the table when the new image starts. The overwrite of deliverable 2 reaches only the row of a session that closes under the new image, in a process that took a snapshot at that close.
- No setting, flag, environment variable, or config key. The cycle length and the script's two thresholds are module constants.
- No gate, hold, or new field on any reader of the profile, and no new key in `get_state()`, the frame, or any prompt.
- No change to what the developing window does. It is not repaired by this plan (OPEN, item 1).
- No change to the recorder, the feed, the feed queue, the seeder, or `_TRADE_SOURCES`, and no de-duplication of the tape.
- No edit to a file the roster removal edits (`ai/specialists/registry.py`, `contract.py`, `runtime.py`, `fusion.py`, `adapters.py`, `ai/specialists/__init__.py`, `ai/mech_dimensions.py`, `ai/mech_directive.py`, `ai/orchestrator.py`, `ai/prompt_builder.py`), and none under `config/` or `skills/`.
- No shadow stage: nothing that computes a repair and doesn't apply it.

## Premises

Every row was opened or run in this plan's own run, by its first leg (12:36Z to 13:28Z), its second (14:02Z to 15:12Z), or its third (from 16:13Z; table G, and the re-check of the others in pass 8), all on 2026-10-05. The note named in the evidence cell holds the pasted output; the command or the `file:line` is in the cell itself. `file:line` are at `a0f5cc35`, whose `src`, `tests` and `scripts` equal `09f881f2`. The diagnosis document (`tasks/vp-snapshot-volume-shortfall-2026-10-05.md`) is cited nowhere below as evidence.

**How the trades are lost, and what is left of them**

| # | claim | label | evidence | when |
|---|---|---|---|---|
| A1 | The live profile and the stored row are one histogram, and `on_trade` adds any trade it is handed. It checks neither the session nor the timestamp. | mechanism | `indicators/volume_profile/tracker.py:140-155`, `:331-391`, `:393-414` | second leg |
| A2 | The feed queue holds 50,000 events in arrival order, and a full queue drops the oldest queued event to take a new trade. So the consumer sees the arrival order with pieces missing, never a reordering. | mechanism | `feeds/nats_feed.py:336`, `:1192-1237` | second leg |
| A3 | The consumer stops reading at the close by the wall clock, and the disconnect that follows empties the queue. Trades still queued at the close never reach the tracker. | mechanism | `main.py:6636`, `:6649`, `:5284-5287`; `feeds/nats_feed.py:457-461` | first leg (P9, Q6) |
| A4 | A feed gap inside a session resets nine indicators and never the profile, and nothing refills it. | mechanism | `main.py:6156-6192` | first leg (P10) |
| A5 | The recorder writes the tape from its own NATS subscription, applies no market-hours gate, and is never stopped at the close. | mechanism | `recorder/capture.py:251-272`, `:375-409`; `grep -n "capture_recorder\." src/booksmart/main.py` returns `started_at` reads only | first leg (N8, N9, Q6) |
| A6 | The feed and the recorder stamp one bridge message with the same expression over the same fields, so an exchange-time cut puts a print on the same side in the tracker and in the tape. | mechanism | `feeds/nats_feed.py:1311`; `recorder/capture.py:559` | second leg (R1) |
| A7 | A tape row can't be matched to a live event by id: the recorder's `trade_id` comes from a per-process counter. | mechanism | `recorder/capture.py:396-397` | first leg (N8) |
| A8 | Brief question 1: a print of the closed session that is delivered after the reopen is added to the new session's bins today. | mechanism | `main.py:6658` (true for any stamp inside open hours), `:6662-6666` (compares with the process start only), `tracker.py:140-155` | first leg (P9) |
| A9 | The one close of the 30 sessions where the tape arrived after the reset is 2026-09-24 (B9), and the processes that took that close ran on without a start until 16:36Z on 2026-09-25, inside the next session and before its row was stored. **This replaces the row the second leg wrote**, which said every such session began with a process start and cited note M5; M5 holds one start, and the 2026-09-25 session did not begin with one. | measured | `recorder.rows_written` falls only at a process start: 45 falls in the 14 days that start on 2026-09-21, none after 09-23 09:49Z and before 09-25 16:36Z; note T1 | 16:33Z |
| A10 | So the stored rows can't show whether A8 happened after the 2026-09-24 close: the start at 16:36Z reseeded the profile from the tape before the row was stored. A8 stands on its mechanism alone. | mechanism | follows from A9 and from the seed replacing the profile at a start (`main.py:6496-6520`, `backfill/seeder.py:296-321`) | third leg |

**Brief question 2: how good the tape is**

| # | claim | label | evidence | when |
|---|---|---|---|---|
| B1 | On every one of the 30 instrument-sessions dated 2026-09-21 to 2026-10-02 that has no `backfill_vp` rows, the `live` tape is at or above 0.984 of the session's bars. | measured | `select instrument, (ts + interval '3 hours')::date, source, count(*), sum(volume) from public.trades ... group by 1,2,3` beside `sum(volume)` of `public.minute_bars`; table in note M3 | 12:40Z |
| B2 | With both sources counted, the tape is at or above the stored row's total on all 30. | measured | the same read; note M3 with the correction at the top of pass 3 (NQ 09-21: 522,043 against 517,531) | 12:40Z |
| B3 | On 2026-09-24 the tape exceeds the bars on all three products (1.026, 1.060, 1.100). | measured | note M3 | 12:40Z |
| B4 | The cause in the one minute examined is a second delivery of the same span: each print twice, the two recorder counters 3,761 apart. | measured | GCZ6 19:30Z to 19:31Z grouped by `ts, price, volume, side`; note M6 | first leg |
| B5 | `(ts, price, volume, side)` is not unique for honest prints: a control minute holds pairs with consecutive counters at the same microsecond. | measured | GCZ6 19:20Z, the same grouping; note M6 | first leg |
| B6 | In the cash session of 2026-10-02 the newest tape row was behind the database clock by 5.0 to 11.0 s at p95 and by 323.3 s at most (NQ). | measured | `public.system_metrics`, `db.tape_own_age_seconds`, 13:30Z to 20:00Z; note P3 | first leg (P3) |
| B7 | In the same window one recorder flush took 59.1 s at most (NQ), and the NQ process had dropped 9,954 rows since its start. | measured | `recorder.flush_ms_trades`, `recorder.rows_dropped`; note P3 | first leg (P3) |
| B8 | On an overflow day the tape is whole where the stored row is not: NQZ6 2026-10-01, tape 0.9995 of bars and stored row 0.7136; 1,357 of 1,366 bar minutes equal the tape exactly. | measured | notes M3 and M7 | 12:41Z |
| B9 | On 2026-09-24 the last 2.6 hours of the session's tape reached the table between 21:00Z and about 21:55Z, after the reset and while the consumer was disconnected. | measured | `db.tape_own_age_seconds` in five-minute buckets, and `recorder.rows_written` rising through the halt; note Q2 | 13:22Z |
| B10 | The ES tape holds closing prints stamped about 1 ms after the close on two of the six days read (12 and 2 contracts); GC and NQ hold none. | measured | one-hour windows `[21:00Z, 22:00Z)` per contract; note Q4 | 13:19Z |

**Brief question 3: synthetic rows**

| # | claim | label | evidence | when |
|---|---|---|---|---|
| C1 | One writer puts synthetic rows into `public.trades`: `backfill_vp`, one row per price and side of a history minute bar, written only inside stretches of open market with no stored print. | mechanism | `backfill/orchestrator.py:1163-1210`, `:584-646`, `:648-695` | first leg (P1) |
| C2 | The startup seed already reads both sources as trades. | mechanism | `backfill/seeder.py:38`, `:772` | second leg |
| C3 | One minute across the three contracts in the span 2026-09-20 to 2026-10-05 holds both sources (NQZ6 09-20 23:26Z), and there 29 contracts are counted twice. | measured | per-minute source split; note P2 | 12:46Z |
| C4 | A stored row already holds synthetic volume after a restart: GC 2026-09-22 stored 157,688 = `live` 141,364 + `backfill_vp` 16,324. | measured | note M5 | 12:41Z |
| C5 | Leaving the synthetic rows out would make the repaired profile short by the minutes they stand in for (GC 09-22: 16,324 of 159,797 contracts). | measured | notes M3 and P2 (111 synthetic minutes, 0 holding both sources) | 12:46Z |
| C6 | A per-minute "live wins" filter costs 3,548 ms against 221 ms (ESZ6) and 2,194 ms against 806 ms (NQZ6), and on the one overlapping minute it drops 134 real contracts to avoid counting 29 twice. | measured | psql `\timing`; note P5 | 13:01Z |

**Brief question 5: the join**

| # | claim | label | evidence | when |
|---|---|---|---|---|
| D1 | The tracker's head is a running maximum of the stamps it has taken, and both wipes clear it. | mechanism | `tracker.py:589-593`, `:217-218`, `:237-238` | second leg |
| D2 | Given A2 and an in-order stream, once the tracker has taken a trade stamped at or after a cut, no print stamped before that cut can reach it later. | mechanism | follows from A2 (`feeds/nats_feed.py:1192-1237`) and the single consumer loop (`main.py:6635-6706`); it is a derivation, and its one assumption, an in-order stream, is what the next row tests | second leg |
| D3 | The stream is not always in order: the second delivery of B4 went back in exchange time. | measured | note M6 | first leg |
| D4 | A reset, a roll or a rebin that lands while the repair's read is in flight would, without a guard, let the old session's tape into the new session's bins. | mechanism | the read is awaited (`core/database.py:96-110`), and `reset_delta_session` and `_on_instrument_change` run on the same loop (`main.py:4747`, `:2857`) | second leg |

**Brief question 6: cost**

| # | claim | label | evidence | when |
|---|---|---|---|---|
| E1 | The whole-session aggregate takes 222 to 806 ms of database time on a finished session, read off-peak (ESZ6 1,663,545 rows 242.5 ms, NQZ6 731,148 rows 806.0 ms, GCZ6 109,702 rows 222.1 ms). | measured | psql `\timing`; note M8 | 12:43Z |
| E2 | Inside the product container, fetching and decoding that result held the event loop for at most 20.71 ms on the first call and about 6 ms after it, against a 1.3 to 1.9 ms baseline; binning it in Python took 0.66 to 3.60 ms. Idle process. | measured | one-off read-only script with a 1 ms ticker on the same loop; note P4 | 13:00Z |
| E3 | The per-trade path gains at most 2.1 µs on 4.7 to 5.6 µs. | measured | 200,000 synthetic trades in memory; note Q12 | 13:24Z |
| E4 | Every statement on the pool is cut off at 30 s, so the repair's read needs no timeout of its own. | mechanism | `core/database.py:48`, `:72-79` | second leg |
| E5 | The live loop's own lag in a cash session is two orders above E2's figures (p50 155 to 211 ms, max 33.1 s on NQ). | measured | `event_loop.lag_ms`, 2026-10-02 13:30Z to 20:00Z; note P3 | first leg (P3) |

**The design's own supports, including each reason for not doing something**

| # | claim | label | evidence | when |
|---|---|---|---|---|
| F1 | A floor is not needed at process start: the consumer loop already skips every event stamped before the recorder's start. | mechanism | `main.py:6662-6666`, `:1524-1533` | first leg (N4) |
| F2 | A floor at the reset instant does the work of a floor at the next open: the consumer's market gate skips a print stamped inside the halt. | mechanism | `main.py:6658`, `:5284-5287` | first leg (N4, Q6) |
| F3 | **Superseded by the third leg; the second leg's row said the order carries no test.** With the floor set only at the reset, whether a pre-floor print is fed to the acceptance tracker can't be observed on the live path. Decision VR4 also raises the floor at a swap, and then a pre-floor print can land in a minute that holds counted prints, where it would become that minute's close. So the order is observable and step 2.1 pins it. | mechanism | the second leg's half: `tracker.py:327-328`, `acceptance.py:140-145` with `:129`. The third leg's half: `acceptance.py:79-98` (any print of the open minute sets `_close_price`) | third leg |
| F4 | The developing window sheds a loss by itself within two hours. | mechanism | `tracker.py:482-494`; `indicators/volume_profile/config.py:47-48` | second leg |
| F5 | The developing levels reach the stop a trader acts on. | mechanism | `indicators/volume_profile/config.py:41-45`; `signals/construction.py:61`, `:985-989` | second leg (R7) |
| F6 | Nothing a unit test can import reaches the closures inside `main()`. | mechanism | `tests/test_main_snapshot_scheduling.py` imports module-level helpers only; `reset_delta_session` is defined inside `main()` (`main.py:4747`) | first leg (Q13) |
| F7 | The log key `volume_profile.daily_snapshot_failed` has one occurrence in `src`, `scripts`, `tests`, `config` and `deploy`. | measured | Grep over those five trees: `src\booksmart\main.py:4782` and nothing else | second leg |
| F8 | Keeping the acceptance run across a swap that moved the value area publishes a `REJECTED`; resetting it across a swap that moved nothing loses one acceptance event. | measured | in-memory run of the arrangement; table in note S10 | 14:48Z |
| F9 | One `await asyncio.sleep(0)` delivers a `publish_sync` event to a sync subscriber. | measured | `before yield: 0`, `after one zero yield: 1`; note S8 | 14:34Z |
| F10 | On in-memory SQLite a boundary filter on `TradeModel.ts` is exact when the rows went in through `TradeModel.__table__.insert()`, and wrong by the boundary row when they went in through a `text()` INSERT. | measured | sums 1 and 11 for the same filter; note S9 | 14:35Z |
| F11 | The repository's `save` is an upsert on `(date, instrument)` and leaves `created_at` alone. | mechanism | `indicators/volume_profile/repository.py:48-75`; primary key in note M1 | second leg |
| F12 | `public.volume_profile_snapshots` has no completeness column. | measured | `information_schema.columns`; note M1 | 12:38Z |
| F13 | The bars don't come through the trade consumer, so they don't share its queue loss. | mechanism | `feeds/bars/feed.py:1-17` | first leg (Q8) |
| F14 | The bars cover 99.8% to 100.1% of the expected minutes on every trading day in the span 2026-09-21 to 2026-10-02. | measured | `PYTHONPATH=src python scripts/tape_coverage.py --since 2026-09-21 --until 2026-10-03`; note Q9 | 13:24Z |
| F15 | No stored row of the 30 exceeds 0.9999 of its bars, so an upper bound of 1.01 marks none of them `over`. | observed | held on the 30 measured (note M3, the three stored/bars columns) | 12:40Z |
| F16 | The stateless form of the row repair would, at its first start, rewrite the three rows dated 2026-10-02, which are in the table now. | measured | `select instrument, count(*), min(date), max(date) from public.volume_profile_snapshots group by 1`: 173 rows, newest 2026-10-02 on ESZ6, GCZ6, and NQZ6 | 14:48Z |
| F17 | The roster removal edits ten files, and none of them is `main.py`, `tracker.py`, anything under `backfill/`, or anything under `scripts/`. | mechanism | `tasks/vp-roster-removal-2026-10-05.md:120-160` (the claim is about that plan's own text) | first leg (N11, Q15) |
| F18 | Existing tests arrange and read `tracker._bins` as a dict keyed by bin price, and nothing under `src` outside the tracker reads it. | measured | `tests/indicators/test_volume_profile_tracker.py:983`, `:1008`, `:1013`; `tests/ai/test_context_engine_excursion_onset.py:751`; Grep `volume_profile\._|vp\._bins|profile\._bins|tracker\._bins` over `src`: no match | second leg |
| F19 | A gauge is sampled about every 42 s, so a value set once per 60 s cycle can be missed and a cumulative counter can't. | observed | sample spacing in the `public.system_metrics` reads of note P3 | first leg (P3) |
| F20 | The row is dated `now.date()` at the reset, and the reset knows the closed session's open only when a session closed in the minute before it. | mechanism | `main.py:4761`, `:4776`, `:489-506` | second leg |
| F21 | A catch-up run of the reset passes the scheduled close as `now`. | mechanism | `main.py:4268-4280`, `:4754-4756` | second leg |
| F22 | The baselines: 60, 32, 8, 21 and 3 passed for the five files of check C2. | measured | `PYTHONPATH=src python -m pytest <file> -q -p no:cacheprovider` at `98761dcc`; note Q1 | 13:07Z |
| F23 | D622 and the feed-age gate are both in `main`. | measured | `main.py:6643`, `feeds/idle_ticks.py:21-26`; `git merge-base --is-ancestor feed-age main` exits 0 | first leg (R2, Q7) |
| F24 | The readers of the settled profile all go through `get_state`, `get_volume_at_bin` or `get_top_volume_bins`. | mechanism | `ai/mech_inputs.py:447-450`; `signals/construction.py:61-63`, `:716-729`, `:982-1012`, `:1203-1208`; `main.py:5888-5902`, `:410`; `indicators/liquidity/clustering.py:495`, `:708-757`, `:825`; `indicators/liquidity/heatmap.py:400-401` | first leg (Q10), second leg (R8) |

**Added by the third leg** (all on 2026-10-05; `file:line` at `15c92271`, whose `src`, `tests` and `scripts` equal `09f881f2`)

| # | claim | label | evidence | when |
|---|---|---|---|---|
| G1 | Check C7's two verdicts hold over the script's own window: `2026-10-01 GCZ6` 121,724 of 121,742 (0.9999) and `2026-10-02 NQZ6` 299,939 of 572,202 (0.5242). | measured | the stored rows joined to `sum(minute_bars.volume)` over the 24 hours that end at 22:00Z on the row's date; six rows in note T2 | 16:20Z |
| G2 | `public.minute_bars` has `timestamp`, `instrument` and `volume`, and a stored row's `instrument` matches it without a mapping. | measured | `information_schema.columns`, and the join of G1 returning a bars total for all six rows; note T2 | 16:19Z |
| G3 | The existing coverage script reads the database through `subprocess.run` over the documented psql path and takes `--days`, `--since` and `--until`. | mechanism | `scripts/tape_coverage.py:52`, `:85-87` | third leg |
| G4 | `snapshot()` is built from the bins, the session high and low, and `_price_buckets()`, and from nothing else on the tracker. | mechanism | `tracker.py:393-414`, `:295-317` | third leg |
| G5 | `get_state()` gives `total_volume`, `session_high`, `session_low`, `coverage_start`, `coverage_end`, `price_buckets` and `prior_day` at any bin count. Only the point of control, the value area and the nodes are held back below `min_occupied_bins`. | mechanism | `tracker.py:331-391` | third leg |
| G6 | `monitoring` is bound at `main.py:3725` and `reset_delta_session` is defined at `:4747`, both at `main()`'s own indentation, so a repairer built on the line before `:4747` can take `monitoring.set_gauge`. | measured | Grep anchored on four leading spaces: `3725:    monitoring = MonitoringService(`, `4747:    async def reset_delta_session(` | third leg |
| G7 | A catch-up run of the reset in a process that started inside the halt finds empty bins, so its snapshot is `None`. | mechanism | `main.py:4268-4280` (the catch-up); `backfill/seeder.py:68-73` (no seed in a shut market); `tracker.py:395-396` | third leg |
| G8 | `set_bin_size` has one live caller, the heatmap's regrouping. | measured | Grep `\.set_bin_size\(` over `src/booksmart`: `indicators/liquidity/heatmap.py:401` and nothing else | third leg |
| G9 | Under the default product a test clock needs no setup: the seeder's session-open helper returns 2026-06-14 22:00Z for Monday 2026-06-15 12:00Z and for 20:59:59Z, `None` for 21:01:05Z, 21:30Z and Saturday noon, and 2026-06-15 22:00Z for 22:02Z. | measured | a read-only `python -c` call of `backfill.seeder._current_gc_session_open` on the six clocks, which also printed `product GC`; note T5 | 16:35Z |
| G10 | The one file that imports `booksmart.main` helpers next to the reset job passes 47 tests today. | measured | `PYTHONPATH=src python -m pytest tests/test_main_snapshot_scheduling.py -q -p no:cacheprovider`: `47 passed`; note S20 | 15:09Z |
| G11 | The six new file names are free. | measured | Glob for each of `scripts/vp_row_completeness.py`, `src/booksmart/backfill/profile_repair.py`, `tests/scripts/test_vp_row_completeness.py`, `tests/indicators/test_volume_profile_session_floor.py`, `tests/indicators/test_volume_profile_tape_repair.py`, `tests/test_profile_repair.py`: no match | third leg |
| G12 | The comment gate counts the added lines inside each docstring and refuses a count above 15, so replacing two lines inside the long docstring at `episodes/runner.py:275-280` passes it. | mechanism | `scripts/comment_budget.py:8-10`, `:40`, `:143-149` | third leg |
| G13 | The reset job passes the scheduled close as `now` on a catch-up, and returns early unless `now` is in the close hour. | mechanism | `main.py:4277-4280`, `:4754-4760` | third leg |
| G14 | The delta tracker's volume comes through the same consumer loop as the profile's, one line above it, so it can't show a loss the profile has. | mechanism | `main.py:6699-6700` | first leg (N3) |
| G15 | A minute bar carries one volume, a bid volume and an ask volume, and no volume by price, so the bars can show that a profile is short and can't supply what is missing. | measured | the column list of G2 | 16:19Z |
| G16 | With a stream in order, when the tracker counts its first trade of a new session, the bridge has already sent every print of the closed one, and the recorder was sent the same messages. So the first completed comparison of the next session is not earlier than the closed session's tape. | mechanism | follows from A2, A5 and A6, and from the floor of VR4 keeping the head still while late prints of the closed session pass; its one assumption, an in-order stream, is the one D3 shows can fail | third leg |
| G17 | The session open that the reset hands to the repairer and the one a cycle computes come from two functions with the same body, so they agree for the same clock. | mechanism | `main.py:465-486`; `backfill/seeder.py:68-85` | third leg |
| G18 | `_completed_gc_daily_session` returns the date, the session open, and the close, so `daily_session[1]` is the open. It returns `None` unless the market was open one minute before `now` and is shut at `now`. | mechanism | `main.py:489-506` | third leg |
| G19 | `main.py` imports nothing from `backfill` at the top of the file; it imports `ReplaySeeder` and the orchestrator's names where it uses them. | measured | Grep `_current_gc_session_open\|^from \.backfill\|^    from \.backfill\|import .*backfill` over `main.py`: the only imports are `:1159` and `:6493`, both indented; `:4728` is the third, inside a closure | third leg |
| G20 | The shutdown block cancels its tasks and awaits none of them, and it cancels an optional task in two lines (`if book_repair_task:` and the cancel). | mechanism | `main.py:6850-6878` | third leg |
| G21 | The prior day's point of control is `get_state()["prior_day"]["poc"]`. | mechanism | `tracker.py:261-278`, `:389` | third leg |
| G22 | A value area needs 16 occupied bins by default, and an existing test reads one off a single bin by building the tracker with `bin_size=1.0` and `min_occupied_bins=1`. | mechanism | `indicators/volume_profile/config.py:72`; `tracker.py:327`; `tests/test_value_area_acceptance.py:316-318` | third leg |
| G23 | An existing fixture builds a committing session factory over in-memory `sqlite+aiosqlite`, and the repository saves through such a factory. The stored high and low are `Numeric` columns, which the repository converts with `float()` when it reads them. | mechanism | `tests/test_volume_profile_repo.py:49-74`; `indicators/volume_profile/repository.py:74-75`, `:109-114`; `core/models.py:446-447` | third leg |
| G24 | No gauge with the component `volume_profile` is written today. The same query returns 43 to 44 samples in 30 minutes for the recorder's counter on each product, under the instruments `ES`, `GC`, and `NQ`. | measured | `select instrument, component, metric_name, count(*), max(time) from public.system_metrics where time >= now() - interval '30 minutes' and (component = 'volume_profile' or (component = 'recorder' and metric_name = 'rows_written')) group by 1, 2, 3`: three rows, all `recorder` | 16:54Z |
| G25 | `scripts/deploy.ps1` takes `-Rollback`. | mechanism | `scripts/deploy.ps1:1`, `:409` | third leg |
| G26 | A reset that runs late through the missed-job route takes the scheduled close as `now` and snapshots the profile as it stands, so one that runs after the reopen stores the closed session's prints and the new session's together. | mechanism | `main.py:4268-4280`, `:4754-4783`; `tracker.py:140-155` (no session check, A1) | third leg |

Not a premise, because it could not be measured in this run: what the whole-session aggregate costs the database inside a cash session. It is OPEN item 3, with its query.

## Decisions

The identifiers are local to this plan. Each decision was the second leg's unless it says "third leg". The plan has **five phases**: the completeness script, the session floor, the cut and the swap, the repair module, and the wiring.

Where the brief's six questions are answered: question 1 in VR4 (premise A8), question 2 in VR1 (premises B1 to B10), question 3 in VR1 (premises C1 to C6), question 4 in VR2, question 5 in VR3 and VR4, question 6 in VR6 (premises E1 to E5 and OPEN item 3).

**VR1. The repair reads the tape the startup seed reads, as one grouped sum.** One `select price, side, sum(volume), min(ts)` over `public.trades` for the contract, `source` in `_TRADE_SOURCES`, grouped by price and side, binned in Python on the tracker's own grid. The rows are not replayed through `on_trade`. Why: the sum costs 222 to 806 ms of database time and at most 21 ms of the loop (E1, E2), where a replay would push up to 1.6 million rows through Python, and it gives the mid-session repair exactly what a restart gives today (C2). Rejected: `live` rows only (short by the minutes the synthetic rows stand in for, C5); a per-minute "live wins" filter (3 to 16 times the cost and wrong on the one overlapping minute measured, C6); de-duplicating on `(ts, price, volume, side)` (honest prints share the tuple, B5).

**VR2. The process learns that the profile is short by comparing it with the tape, once per cycle, over the whole session.** The tape's total below a cut is compared with the tracker's own total below the same cut, and the profile is swapped only when the tape holds strictly more. Why this one: it is the only signal that measures the shortfall itself, it covers all three loss routes (A2, A3, A4), and its read is the repair. The others lose for these reasons. `queue_overflow_drops` counts every event type, says that events were dropped and not how many contracts, and is blind to a feed gap and to a late bridge. The bridge's feed age measures lateness, not loss, and the feed-age gate already owns it (F23). Volume the process already holds loses twice: the delta tracker is fed by the same loop one line above the profile (note N3), so it shares the loss, and the bars, which don't share it (F13), carry no price distribution, so a bar comparison would still need the tape read to repair. A windowed or incremental settle reads each window once, and a window read before its rows are flushed is never read again, while the flush delays come with the overflow (B6, B7). "Strictly more" and not "at least": at equal totals nothing is known to be missing, and a swap could drop an acceptance run for no gain.

**VR3. The join is a cut in exchange time. The stream sets it, and the next cycle reads it.** At the end of each cycle the tracker is armed with its head. The first trade it then takes that is stamped strictly after that head becomes the cut. From then on every trade stamped at or after the cut is also added to a tail. The next cycle reads the tape for `[session open, cut)` and hands the result to one synchronous tracker method, which replaces the histogram with the tape plus the tail. Sound because the feed and the recorder stamp a message identically (A6), so a print is on the same side of the cut in both. "Strictly after" and not "at or after": prints taken before arming that share the head's microsecond are in the histogram and not in the tail, so a cut equal to the head would drop them at the swap (B5 shows such pairs exist). The method refuses a cut that is not the one armed now, which is what keeps a reset, a roll, or a rebin that landed during the awaited read from loading the old tape (D4). Rejected: matching rows by `trade_id` (A7); a cut at head plus a microsecond with a settle sleep; a compare and a swap with an `await` between them.

**VR4. The tracker gets a session floor. The reset sets it, and each swap raises it.** `on_trade` returns as its first statement for a trade stamped before the floor, before the acceptance feed. The reset sets the floor to its own `now`. A reset without a floor clears it, which is the roll path and the research replay (note S12). A rebin keeps it. **Third leg:** a swap raises the floor to its cut, and a refused swap leaves it. Why at the reset: premise A8. Why not the next open: no helper gives it (note R3), and the consumer's market gate already skips a print stamped inside the halt (F2). Why not at process start: the capture-boundary gate already does that work (F1). Why also at a swap: the stream is not always in order (D3), the swap has already taken everything below the cut from the tape, and nothing lowers a total, so a second delivery of that span would otherwise stay in the profile until the reset and reach the stored row. Rejected: the floor set only at the reset (pass 6), for that reason. What the raise costs: a print stamped below the cut that arrives late for the first time waits for a later cycle to enter, where today it is counted on arrival.

**VR5. What a swap does to the rest of the tracker.** The session high and low become the union of the tracker's and the tape's extremes, so a swap never narrows the range. `coverage_start` becomes the earlier of the two. The acceptance run is reset only when the settled value area changed, by the tracker's own `_settled_value_area()` read before and after; premise F8 gives the mutant each half kills. The developing slices are not touched (OPEN item 1). The profile's total never falls at a swap.

**VR6. One task runs a cycle every 60 s, and a cycle can't fail the task.** `CYCLE_SECONDS = 60` is a module constant. The cycles run one after another in one task, so they can't pile up. The read has no timeout of its own, because every statement on the pool is cut off at 30 s (E4). Every cycle ends by arming a new cut, whatever its read did. A failed read or a failed row write is logged, counted in `repair_failures`, and tried again by the next cycle. The task starts only where the process has its recorder (note S19), through a start helper that takes the recorder and the done callback as parameters, the shape of `_start_column_sampler` (`main.py:2139`). Cost to the loop: E2 and E3; the cash-session cost of the read is OPEN item 3. Rejected: a per-cycle result object; a setting for the cycle length; a guard that refuses a cycle when the floor is not the session in force (a missed reset makes the tape "not ahead" by itself).

**VR7. The stored row is topped up from the tape in two passes, against the row in the table.** The reset stores the row as it does now. Pass A runs at the first cycle 60 s or more after the close. Pass B runs in the first cycle of a later session whose live comparison completed, and then the record of the close is dropped. Each pass reads the tape for `[session open, session open + 24 h)` and overwrites the row only when the tape holds strictly more than the row's `total_volume` as read from the table by its key; an absent row counts as zero. The new row is built by the tracker on its own grid, its high and low are the union of the tape's and the stored row's, and after an overwrite the tracker's prior day and the naked points of control are refreshed. The record is in memory: the date, the instrument, the session open, the close time, and whether pass A ran. **Third leg:** a close registers a record only when it took a snapshot, and any other close leaves a pending record as it is, so Friday's row still gets pass B on Sunday and a catch-up run in a process that started inside the halt rewrites nothing (G7). A record whose instrument is not the cycle's is dropped. Why two passes: pass A covers the trades still queued at the close (A3) and gives Friday's row its repair on Friday; pass B covers a late bridge, whose tape arrives up to an hour after the reset (B9). Why the table and not a remembered total (third leg): an overwrite then can't lower a total whoever wrote the row. Rejected: the stateless form, which re-derives the newest stored row at each start (it rewrites three rows that are in the table now, F16; OPEN item 2); a pass B on a delay (B9: the tape was still arriving 55 minutes after the reset).

**VR8. The reset's profile lines move into the repair module, behind one call.** `ProfileRepairer.close_session` takes the snapshot, saves it, sets the prior day, refreshes the naked points of control, resets the tracker with the floor, and registers the record; `reset_delta_session` calls it where its nine lines stand. Why: nothing a unit test can import reaches the closures inside `main()` (F6), so logic left there is logic no mutation can reach. What stays in `main.py` is one construction, one call, and one task start, checked by C6, by the review, and after the deploy by C8 and C9. Rejected: editing the block in place; a test that reads `main.py` as text, which would be a change detector.

**VR9. The database-only test is a script, with no migration.** `scripts/vp_row_completeness.py` follows `scripts/tape_coverage.py` (G3). The verdict compares integers, so the two boundaries don't depend on float rounding: `short` when `row * 100 < bars * 99`, `over` when `row * 100 > bars * 101`, `no bars` when the bars total is zero, else `complete`. The bars window is the 24 hours that end at the session open after the row's date, 22:00Z in daylight time and 23:00Z in standard time, read with `_is_dst_active` at noon UTC of the row's date. Why 1.01 above: no stored row of the 30 measured exceeds 0.9999 (F15), so `over` marks a row that holds more than its session. Why a script and not a column: F12 and the brief's anti-goal on migrations; the bars are complete enough to judge by (F13, F14). Rejected: a `--with-tape` option (it scans `public.trades` and isn't needed to tell the two apart).

**VR10. No reader is gated, and no reader gets a new field.** The process learns that the profile is short in the step that repairs it, so there is no interval in which it knows and hasn't acted, and nothing for a hold to cover. Rejected: a hold on signals while the profile is short; a `profile_short` key in `get_state()`. The changes this makes to what the trader receives are the five bullets of deliverable 4, and they are the operator's decision before phases 2 to 5 are built.

**VR11. Four gauges and three log keys, and nothing else is reported.** Gauges, set at the end of every cycle: `volume_profile.repair_failures`, `volume_profile.repair_swaps`, and `volume_profile.repair_contracts`, all cumulative since the process start, because a gauge is sampled about every 42 s and a per-cycle value can be missed (F19). `volume_profile.repair_read_ms` is set by each live comparison. Log keys: `volume_profile.daily_snapshot_failed` (moved, unchanged), `volume_profile.closed_session_registered`, and `volume_profile.row_topped_up` with the date, the instrument, the totals before and after, and the pass.

**VR12. The roll path is not edited.** Its `reset_session(clear_developing=True)` clears the floor and disarms the cut through the same method. The task reads the contract through a callable at each cycle, so the next cycle after a roll reads the new contract's tape.

**VR13. One docstring sentence in `episodes/runner.py` is corrected** (note S21), in the same commit as the wiring.

**VR14. Four new test files, and no existing test file is edited.** The floor tests and the swap tests are two files (pass 7). The repair module's tests are medium, because they open an in-memory SQLite engine (note S18), and they carry their own copy of the four-line JSONB shim, since no shared copy exists.

**VR15. Review need check: a review is needed.** The change reaches the running system on the signal path and writes a stored row, and the wiring in `main.py` has no unit seam. One `opus-code-reviewer` run over the whole branch before the merge; its scope is the four changed source files, the script, and their direct callers and callees.

**VR16. Where the record goes.** The dispatching session allocates one `Dnnn` row in `docs/work-inventory.md` for the repair (D635 was the highest on disk at 13:27Z), carrying the ruled-out options above. The plan allocates none. The operator's decision on deliverable 4 goes in `tasks/operator-rulings.md` with this file as its destination.

## Steps

Twelve commits in five phases, in this order. Phase 1 is read-only measurement code and can run once this plan is written. Phases 2 to 5 are product code and wait for the operator's decision on deliverable 4 and for a go in words.

**Rules for every step**

- One step is one commit, in the task's own worktree. A red commit holds only its test file. A prefactor commit touches no test file. No existing test file is edited in any step.
- The command form is `PYTHONPATH=src python -m pytest <files> -q -p no:cacheprovider`. Run only the files a step names. The full suite, the whole-tree ruff run, and Vale are the caller's (C4).
- Lint each changed file with `python -m ruff check --no-cache <files>` before the commit.
- A new test asserts through a seam: `tracker.snapshot(...)`, `tracker.get_state()`, the public `tracker.cut`, a row read back from the table, an event a subscriber collected, or a value the gauge fake was given. It never asserts on `_bins`, on the floor or the tail, or on the repairer's record. Private state may arrange.
- No added line sleeps for a nonzero time. One `await asyncio.sleep(0)` after the last trade delivers every event published before it (F9, note S17), and the collector is a plain function.
- Every new assert carries a message that says what was expected and for which subject.
- The pre-commit hook scores the added lines with `scripts/comment_budget.py` and `scripts/test_hygiene.py`. A docstring is one summary line, and never more than 15 lines; a comment block is at most 3 lines and says why, not what; no code file carries an emoji. A hook that refuses a commit is fixed in the file, never passed with `--no-verify`.
- A commit message keeps this repo's lowercase prefix, has no em dash, and carries no attribution footer.
- A mutation is run only after its green commit exists. Apply it to the source file, run the file named, see the named test fail, copy the failing assertion line into the report, and revert with `git checkout -- <source file>`. Never run a mutation on an uncommitted change, because the revert would delete the change.

**Baselines at `15c92271`** (premises F22 and G10): `tests/indicators/test_volume_profile_tracker.py` 60 passed, `tests/test_value_area_acceptance.py` 32, `tests/test_volume_profile_repo.py` 8, `tests/test_replay_seeder.py` 21, `tests/test_indicator_reset.py` 3, `tests/test_main_snapshot_scheduling.py` 47. If any of them fails before the first step, stop (a STOP condition).

**New counts when the plan is done:** `tests/scripts/test_vp_row_completeness.py` 9 passed, `tests/indicators/test_volume_profile_session_floor.py` 6, `tests/indicators/test_volume_profile_tape_repair.py` 25, `tests/test_profile_repair.py` 35.

### Phase 1: the completeness script (deliverable 3)

**Step 1.1 (red).** New file `tests/scripts/test_vp_row_completeness.py`. It loads `scripts/vp_row_completeness.py` by path, the way `tests/scripts/test_tape_coverage.py:22-32` loads its script, and tests three pure functions. Nine tests:

| Test | Asserts |
|---|---|
| `test_a_row_below_ninety_nine_percent_of_its_bars_is_short` | `verdict(9_899, 10_000)` is `"short"` |
| `test_a_row_at_ninety_nine_percent_is_complete` | `verdict(9_900, 10_000)` is `"complete"` |
| `test_a_row_at_one_hundred_and_one_percent_is_complete` | `verdict(10_100, 10_000)` is `"complete"` |
| `test_a_row_above_one_hundred_and_one_percent_is_over` | `verdict(10_101, 10_000)` is `"over"` |
| `test_a_row_with_no_bars_has_its_own_verdict` | `verdict(500, 0)` is `"no bars"` |
| `test_the_window_ends_at_2200z_in_daylight_time` | `session_window(date(2026, 10, 1))` is the pair 2026-09-30 22:00Z and 2026-10-01 22:00Z, both aware |
| `test_the_window_ends_at_2300z_in_standard_time` | `session_window(date(2026, 12, 1))` is the pair 2026-11-30 23:00Z and 2026-12-01 23:00Z |
| `test_the_window_of_the_first_monday_in_standard_time_opens_at_2300z` | `session_window(date(2026, 11, 2))` is the pair 2026-11-01 23:00Z and 2026-11-02 23:00Z |
| `test_a_row_without_bars_parses_to_a_zero_bars_total` | `parse_rows("2026-10-01|GCZ6|121724|121742\n2026-10-01|XXZ6|500|\n")` gives two records, the second with a bars total of 0 and the first with 121742 |

-> verify: the run fails at collection, and the error names the missing path `scripts/vp_row_completeness.py`.

**Step 1.2 (green).** New file `scripts/vp_row_completeness.py`, read-only, following `scripts/tape_coverage.py` for its psql call through `subprocess.run` (with `encoding="utf-8", errors="replace"`) and for `--days` (default 7), `--since`, and `--until` (exclusive). Behaviour:

- `verdict(row_total, bars_total)` compares integers, as decision VR9 gives them. The two bounds are module constants.
- `session_window(day)` returns the 24 hours that end at the session open after `day`: 22:00Z when `_is_dst_active` is true at noon UTC of `day`, else 23:00Z.
- `parse_rows(stdout)` turns psql's unaligned output (`date|instrument|row total|bars total`, the last field empty where no bar matched) into records.
- The query is one statement: the stored rows of `public.volume_profile_snapshots` whose `date` is in the range, each joined to a window the script computed with `session_window` and passed as a `VALUES` list, left-joined to `public.minute_bars` on `instrument` and on `timestamp` inside the window, with `sum(volume)`. It reads nothing from `public.trades`. The two dates are parsed with `date.fromisoformat` before they reach the statement.
- `main(argv=None)` prints one line per stored row, ordered by date and instrument: the date, the instrument, the row's total, the bars' total, the ratio to four places (a dash where there are no bars), and the verdict. It returns 0.

-> verify: the test file prints `9 passed`. Then `PYTHONPATH=src python scripts/vp_row_completeness.py --since 2026-10-01 --until 2026-10-03` prints six lines whose totals and verdicts match note T2: `2026-10-01 ESZ6` 0.9799 `short`, `2026-10-01 GCZ6` 0.9999 `complete`, `2026-10-01 NQZ6` 0.7136 `short`, and the three rows dated 2026-10-02 `short` at 0.9080, 0.8887, and 0.5242. That is check C7.

Mutations (the script is the database-only reader of a stored row):

| Break | Test that must fail |
|---|---|
| the lower comparison takes equality as `short` | `test_a_row_at_ninety_nine_percent_is_complete` |
| the upper comparison takes equality as `over` | `test_a_row_at_one_hundred_and_one_percent_is_complete` |
| `session_window` always ends at 22:00Z | `test_the_window_ends_at_2300z_in_standard_time` |

### Phase 2: the session floor (decision VR4, the reset half)

**Step 2.1 (red).** New file `tests/indicators/test_volume_profile_session_floor.py`, small. Build the tracker the way `tests/indicators/test_volume_profile_tracker.py` does, with a local trade helper that takes the exchange stamp. `F` is 2026-06-15 21:00:05Z. Six tests:

| Test | Arrange and assert |
|---|---|
| `test_a_print_stamped_before_the_floor_is_not_counted` | `reset_session(floor=F)`. A trade of 5 stamped one second before `F`: `snapshot(...)` is `None`. Then a trade of 3 stamped one hour after `F`: the snapshot's `total_volume` is 3. |
| `test_a_print_stamped_at_the_floor_is_counted` | `reset_session(floor=F)`. A trade of 4 stamped exactly `F`: the total is 4. |
| `test_a_reset_without_a_floor_clears_the_floor` | `reset_session(floor=F)`, then `reset_session()`. A trade of 5 stamped one second before `F`: the total is 5. |
| `test_a_rebin_keeps_the_floor` | `reset_session(floor=F)`, then `set_bin_size` with twice the tracker's bin size. A trade stamped one second before `F`: the snapshot is `None`. |
| `test_a_print_before_the_floor_does_not_move_coverage_or_the_range` | `reset_session(floor=F)`. A trade at price `P` stamped one hour after `F`, then a trade at `P + 50` stamped one second before `F`. In `get_state()`, `coverage_start` and `coverage_end` are both the first trade's stamp and `session_high` is `P`. |
| `test_a_print_before_the_floor_does_not_move_a_minute_close` | Async, with an event bus and a plain-function collector for `ValueAreaExcursionEvent`. The tracker is built as `tests/test_value_area_acceptance.py:316-318` builds it (`bin_size=1.0`, `min_occupied_bins=1`, `acceptance_min_closes` 2, `acceptance_min_volume` 150). `reset_session(floor=12:00:30Z)`. A trade of 10,000 at 3300 stamped 12:00:31Z, so the value area is 3300 to 3300. One print at 3320 stamped 12:00:20Z, which is before the floor and in the same minute. One print at 3300 stamped 12:01:05Z, which closes that minute. After one zero yield, no excursion event was collected. |

-> verify: the file prints `6 failed`, each with `TypeError` naming the unexpected keyword argument `floor`.

**Step 2.2 (green).** `src/booksmart/indicators/volume_profile/tracker.py`:

- `VolumeProfileTracker.reset_session` gains a keyword `floor: datetime | None = None` and stores what it is given, so a call without one clears the floor. A new tracker has no floor.
- `VolumeProfileTracker.on_trade` returns as its first statement, before `self._acceptance.on_trade(trade)`, when a floor is set and `trade.exchange_timestamp` is earlier than it. A stamp equal to the floor is counted.
- `set_bin_size` does not touch the floor.

-> verify: the floor file prints `6 passed`; the tracker, acceptance, and indicator-reset baselines print 60, 32, and 3.

Mutations (signal path):

| Break | Test that must fail |
|---|---|
| remove the early return | `test_a_print_stamped_before_the_floor_is_not_counted` |
| drop a stamp equal to the floor as well | `test_a_print_stamped_at_the_floor_is_counted` |
| keep the old floor when `reset_session` is called without one | `test_a_reset_without_a_floor_clears_the_floor` |
| clear the floor in `set_bin_size` | `test_a_rebin_keeps_the_floor` |
| move the floor check below the acceptance feed | `test_a_print_before_the_floor_does_not_move_a_minute_close` |

### Phase 3: the cut, the swap, and the tape snapshot

Decisions VR3, VR4, and VR5.

**Step 3.1 (prefactor).** `tracker.py` only, no test file. `_price_buckets` takes the bins as a parameter, and its two callers (`get_state` and `snapshot`) pass `self._bins`. The body of `snapshot()` moves into a private builder that takes the bins, the session high, the session low, the date, and the instrument; `snapshot()` calls it with the live ones (note T4). Nothing else moves.

-> verify: the four files print 60, 32, 8, and 6 with no test file in `git diff --stat`.

**Step 3.2 (red).** New file `tests/indicators/test_volume_profile_tape_repair.py`, small. A tape bucket is a tuple `(price, Side, volume)`. "Wipe" below means the three calls `reset_session()`, `reset_session(clear_developing=True)`, and `set_bin_size(<twice the bin size>)`, as three `pytest.param` cases with the ids `reset`, `roll_reset`, and `rebin`. The two acceptance tests build the tracker as `tests/test_value_area_acceptance.py:316-318` does, with `bin_size=1.0` and `min_occupied_bins=1`, because the default of 16 occupied bins (`indicators/volume_profile/config.py:72`) would give one bin no value area. Twenty-five tests:

| Test | Arrange and assert |
|---|---|
| `test_the_cut_is_the_first_trade_stamped_after_the_armed_head` | A trade stamped `t1`, then `arm_cut()`: `cut` is `None`. A second trade stamped `t1`: `cut` is still `None`. A trade stamped `t1 + 1 s`: `cut` is that stamp. A trade stamped `t1 + 2 s`: `cut` has not moved. |
| `test_arming_an_empty_profile_makes_the_first_trade_the_cut` | `arm_cut()` on a new tracker, then one trade: `cut` is its stamp. |
| `test_a_wipe_disarms_the_cut` (3 cases) | Arm, and a trade sets the cut. After the wipe `cut` is `None`, and it stays `None` after one more trade. |
| `test_a_swap_brings_the_profile_to_the_tape_and_keeps_the_tail` | 10 at 3300, arm, 7 at 3301 (this sets the cut). `apply_tape(cut, [(3300, BUY, 25)], first_ts)` returns 15. The snapshot's total is 32, and its buckets hold 25 at 3300 and 7 at 3301. |
| `test_a_swap_is_refused_when_the_tape_holds_the_same` | The same profile. A tape of 10 at 3299 returns 0, and the buckets are unchanged. |
| `test_a_swap_is_refused_when_the_tape_holds_less` | The same profile. A tape of 9 at 3300 returns 0, and the total is still 17. |
| `test_a_swap_is_refused_for_a_cut_taken_before_a_wipe` (3 cases) | Arm, a trade sets the cut `c`, wipe, one trade of 4. `apply_tape(c, <a tape of 1,000>, first_ts)` returns 0 and the total is 4. |
| `test_a_swap_is_refused_for_a_cut_that_was_re_armed` | A cut `c1`, then `arm_cut()` again and a later trade gives `c2`. `apply_tape(c1, ...)` returns 0. `apply_tape(c2, ...)` with a tape that holds more returns a positive number. |
| `test_a_swap_raises_the_floor_to_its_cut` | After a swap at `c`, a trade stamped one second before `c` leaves the total unchanged, and a trade stamped `c` raises it. |
| `test_a_refused_swap_leaves_the_floor_alone` | After a refused `apply_tape` at `c`, a trade stamped one second before `c` raises the total. |
| `test_a_swap_widens_the_range_to_the_tape` | The profile's prices span 3300 to 3305, the tape's 3290 to 3310. After the swap the snapshot's `session_low` is 3290 and its `session_high` is 3310. |
| `test_a_swap_keeps_a_range_extreme_the_tape_lacks` | The profile saw 3320 below the cut and the tape, which holds more, tops out at 3310. After the swap `session_high` is 3320. |
| `test_a_swap_moves_coverage_start_back_to_the_tape` | `first_ts` is earlier than the profile's first trade. After the swap `get_state()["coverage_start"]` is `first_ts`. |
| `test_a_swap_keeps_an_earlier_coverage_start` | `first_ts` is later than the profile's first trade. After the swap `coverage_start` is unchanged. |
| `test_a_swap_keeps_the_buy_and_sell_split` | A tape of `(3300, BUY, 6)` and `(3300, SELL, 4)` plus enough at another price to hold more. The bucket at 3300 has `buy_volume` 6 and `sell_volume` 4. |
| `test_a_swap_bins_tape_prices_on_the_tracker_grid` | With a bin size of 1.0, a tape of 3 at 3300.2 and 4 at 3300.4 lands in one bucket at 3300.0 that holds 7. |
| `test_a_swap_that_moves_the_value_area_drops_the_acceptance_run` | Async, note S10 rows 1 and 2, with `acceptance_min_closes` 2 and `acceptance_min_volume` 150 set in the test's config. 10,000 at 3300. Arm. A print at 3320 in the next minute (the cut), and one in the minute after it, which closes the first outside and publishes `STARTED`. Swap with a tape of 10,000 at 3300 and 50,000 at 3320. Then one print at 3320 in each of the next two minutes. After a zero yield the excursion events are one `STARTED` and no `REJECTED`. |
| `test_a_swap_that_leaves_the_value_area_keeps_the_acceptance_run` | Async, note S10 rows 3 and 4, the same config. 10,000 at 3300. Arm. 125 at 3320 in the next minute (the cut), then 125 at 3320 in the minute after it. Swap with a tape of 10,001 at 3300. Then one print at 3320 in the next minute, which closes the second minute outside. After a zero yield there is exactly one `ValueAreaAcceptanceEvent` and exactly one `STARTED`. |
| `test_a_tape_snapshot_equals_the_snapshot_of_a_tracker_fed_the_same_trades` | Feed one tracker a dozen trades over several prices and both sides. Sum the same trades into buckets. A second, empty tracker of the same config gives `tape_snapshot(date, instrument, buckets)` equal to the first one's `snapshot(date, instrument)`. This is the one whole-object comparison, because the stored row's shape is the contract. |
| `test_a_tape_snapshot_leaves_the_live_profile_alone` | A tracker with its own trades: `snapshot()` is the same before and after a `tape_snapshot` call with other buckets. |
| `test_a_tape_snapshot_of_no_volume_is_none` | `tape_snapshot(date, instrument, [])` is `None`. |

-> verify: the file prints `25 failed`, each with `AttributeError` naming `arm_cut`, `cut`, `apply_tape`, or `tape_snapshot`. The floor file still prints `6 passed`.

**Step 3.3 (green).** `tracker.py`, on `VolumeProfileTracker`:

- `arm_cut()` records the head (`_coverage_end`, which may be `None`), clears any cut, and empties the tail.
- `cut` is a read-only property: the armed cut, or `None`.
- `on_trade`, after it has added the trade to the histogram: while armed with no cut yet, a trade whose stamp is strictly after the recorded head, or any trade when that head is `None`, becomes the cut. Once a cut is set, every trade stamped at or after it is also added to the tail, the trade that set it included.
- `reset_session` and `set_bin_size` disarm: no cut, an empty tail.
- `apply_tape(cut, buckets, first_ts) -> int` is synchronous and has no `await` in it. It returns 0 and changes nothing when `cut` is `None` or is not the tracker's current cut, and when the tape's total is not strictly above the tracker's own total below the cut (the histogram's total less the tail's). Otherwise the histogram becomes the tape, binned with `_round_to_bin` and split by side, plus the tail; the session high and low become the widest of the tracker's and the tape's raw prices; `coverage_start` becomes the earlier of its own value and `first_ts`; the floor becomes the cut; the acceptance run is reset with `self._acceptance.reset_session()` only when `_settled_value_area()` differs before and after; and it returns the tape's total less the tracker's own total below the cut. It does not touch the developing slices. `first_ts` is `None` when the buckets are empty, and that call returns 0.
- `tape_snapshot(date, instrument, buckets) -> dict | None` bins the buckets the same way and returns what the builder of step 3.1 returns for them, with the tape's own highest and lowest raw price as the session high and low. It changes nothing on the tracker.

-> verify: the tape file prints `25 passed`; the floor, tracker, acceptance, repository, and indicator-reset files print 6, 60, 32, 8, and 3.

Mutations (signal path and data integrity):

| Break | Test that must fail |
|---|---|
| a trade stamped equal to the armed head sets the cut | `test_the_cut_is_the_first_trade_stamped_after_the_armed_head` |
| the trade that sets the cut is left out of the tail | `test_a_swap_brings_the_profile_to_the_tape_and_keeps_the_tail` |
| the swap does not add the tail back | `test_a_swap_brings_the_profile_to_the_tape_and_keeps_the_tail` |
| swap at equal totals | `test_a_swap_is_refused_when_the_tape_holds_the_same` |
| remove the check that the cut is the current one | `test_a_swap_is_refused_for_a_cut_taken_before_a_wipe` (all three cases) |
| `set_bin_size` does not disarm | `test_a_wipe_disarms_the_cut[rebin]` |
| the swap does not raise the floor | `test_a_swap_raises_the_floor_to_its_cut` |
| raise the floor before the totals are compared | `test_a_refused_swap_leaves_the_floor_alone` |
| take the range from the tape alone | `test_a_swap_keeps_a_range_extreme_the_tape_lacks` |
| keep the tracker's range alone | `test_a_swap_widens_the_range_to_the_tape` |
| assign `first_ts` to `coverage_start` | `test_a_swap_keeps_an_earlier_coverage_start` |
| always reset the acceptance run | `test_a_swap_that_leaves_the_value_area_keeps_the_acceptance_run` |
| never reset the acceptance run | `test_a_swap_that_moves_the_value_area_drops_the_acceptance_run` |
| count every tape bucket as a buy | `test_a_swap_keeps_the_buy_and_sell_split` |
| `tape_snapshot` writes into the live histogram | `test_a_tape_snapshot_leaves_the_live_profile_alone` |

After the last mutation, run the phase 2 mutations once more against the phase 3 code and report them again: a new guard next to an old one can unpin the old one.

### Phase 4: the repair module

Decisions VR1, VR2, VR6, VR7, VR8, and VR11.

The test file is `tests/test_profile_repair.py`, with `pytestmark = pytest.mark.medium`. It builds its in-memory `sqlite+aiosqlite` engine and its committing session factory the way the fixture at `tests/test_volume_profile_repo.py:49-74` does, creates `TradeModel.__table__` and `VolumeProfileSnapshotModel.__table__` on it, and carries its own copy of the JSONB shim at `tests/test_volume_profile_repo.py:24-27`. The tracker is `VolumeProfileTracker(bin_size=1.0, config=VolumeProfileConfig())`. Tape rows go in through `TradeModel.__table__.insert()` with aware datetimes, never through a `text()` statement (F10). The file imports the module object, `from booksmart.backfill import profile_repair`, and reaches every name through it.

Clocks, all UTC, under the default product (G9): `OPEN` 2026-06-14 22:00, `NOW` 2026-06-15 12:00, `CLOSE` 2026-06-15 21:00:05, `NEXT_OPEN` 2026-06-15 22:00, `SATURDAY` 2026-06-13 12:00. The contract is `GCM6`. The named prints: `A` is 10 at 3300 stamped two hours before `NOW`; `L` is 7 at 3301 stamped one hour before `NOW`, in the tape and never given to the tracker; `B` is 5 at 3302 stamped `NOW + 30 s`. A print "in the tape" is a `live` row for `GCM6`.

**Step 4.1 (red).** The file with six reader tests:

| Test | Arrange and assert |
|---|---|
| `test_the_reader_sums_volume_by_price_and_side` | Two buys and one sell at 3300 and one buy at 3301. The buckets hold the buy sum and the sell sum at 3300 as `Side.BUY` and `Side.SELL`, and the buy at 3301. |
| `test_the_reader_takes_both_tape_sources_and_no_other` | One row each with `source` `live`, `backfill_vp`, and `other`. The buckets' total is the first two. |
| `test_the_reader_keeps_to_one_instrument` | A row for `GCQ6` inside the window is not in the buckets. |
| `test_the_reader_includes_the_start_and_excludes_the_end` | Rows stamped at the start, one microsecond before the end, and at the end. The total is the first two. |
| `test_the_reader_returns_the_earliest_stamp_in_utc` | The second value returned is aware, in UTC, and equal to the earliest row's stamp. |
| `test_the_reader_returns_nothing_for_an_empty_window` | The result is an empty list and `None`. |

-> verify: the run fails at collection with `ImportError` naming `profile_repair`.

**Step 4.2 (green).** New file `src/booksmart/backfill/profile_repair.py` with `CYCLE_SECONDS = 60` and one coroutine, `read_tape_buckets(session_factory, *, instrument, start, end)`. It runs one grouped select on `TradeModel` (`price`, `side`, `sum(volume)`, `min(ts)`; the instrument equal; `source` in the seeder's `_TRADE_SOURCES`; `ts >= start`; `ts < end`; grouped by price and side). It returns a list of `(price, Side, volume)` and the earliest stamp. The side is resolved by the seeder's `_trade_side_from_db` and the stamp by its `_coerce_utc`; both are imported, and `backfill/seeder.py` is not changed.

-> verify: the file prints `6 passed`; `tests/test_replay_seeder.py` prints 21.

Mutations (data integrity):

| Break | Test that must fail |
|---|---|
| drop the `source` filter | `test_the_reader_takes_both_tape_sources_and_no_other` |
| drop the instrument filter | `test_the_reader_keeps_to_one_instrument` |
| take a row stamped at the end | `test_the_reader_includes_the_start_and_excludes_the_end` |
| leave out a row stamped at the start | `test_the_reader_includes_the_start_and_excludes_the_end` |
| return the stamp without the UTC coercion | `test_the_reader_returns_the_earliest_stamp_in_utc` |
| resolve every side as a buy | `test_the_reader_sums_volume_by_price_and_side` |

**Step 4.3 (red).** Twenty-nine more tests in the same file. A fixture builds a real tracker, a real `VolumeProfileRepository` on the engine, a gauge fake (a dict that `set_gauge(key, value)` writes), a refresh fake (an async function that appends the instrument it was given to a list), and `profile_repair.ProfileRepairer(tracker=..., repository=..., session_factory=..., refresh_naked_pocs=..., set_gauge=...)`. The fixture asserts, with a message, that the seeder's `_current_gc_session_open(NOW)` equals `OPEN`. "The row" is the stored row for 2026-06-15 and `GCM6`, read back through the session factory. Two wrappers are needed. The repairer's session factory wraps the committing one: it has a switch that makes it raise when a session is asked for, and a one-shot hook that awaits a callback after the first session it closes once the hook is set. The repository keeps the plain factory, and a wrapper around it makes `save` raise on a chosen call.

| Test | Arrange and assert |
|---|---|
| `test_a_close_stores_the_session_row` | The tracker holds `A`. `close_session(now=CLOSE, instrument="GCM6", session_open=OPEN)`. The row's `total_volume` is 10. |
| `test_a_close_sets_the_prior_day_and_refreshes_the_naked_pocs` | After the same close, `get_state()["prior_day"]["poc"]` is 3300 and the refresh fake holds `["GCM6"]`. |
| `test_a_close_resets_the_profile_with_the_floor_at_now` | After the close the snapshot is `None`. A trade stamped one second before `CLOSE` leaves it `None`. A trade stamped one second after `NEXT_OPEN` is counted. |
| `test_a_close_resets_the_profile_when_the_save_fails` | The repository's first `save` raises. `close_session` does not raise, the snapshot is `None`, and a trade stamped one second before `CLOSE` is not counted. |
| `test_a_close_of_an_empty_profile_stores_no_row` | An empty tracker. After the close the table has no row. |
| `test_a_cycle_brings_the_profile_to_the_tape` | The tape holds `A`, `L`, and `B`. The tracker holds `A`. `run_cycle(now=NOW, instrument="GCM6")`, then `B` to the tracker, then `run_cycle(now=NOW + 60 s, ...)`. The snapshot's total is 22 and its bucket at 3301 holds 7. |
| `test_a_cycle_reads_the_tape_from_the_session_open` | The same, with one more tape row of 1,000 stamped one second before `OPEN`. The total is 22. |
| `test_a_cycle_in_a_shut_market_reads_nothing` | The tracker holds `A`; `tracker.arm_cut()` and then `B` to the tracker, so a cut is set. The factory is switched to raise. `run_cycle(now=SATURDAY, ...)` returns, and the gauge fake holds `volume_profile.repair_failures` at 0. |
| `test_a_failed_read_is_counted_and_the_next_cycle_repairs` | The tape holds `A`, `L`, `B`, a print of 3 at 3304 stamped `NOW + 45 s` that the tracker never gets, and a print `C` of 5 at 3303 stamped `NOW + 70 s`. The tracker holds `A`. Cycle, then `B` to the tracker, then the factory is switched to raise and a cycle runs at `NOW + 60 s`: it does not raise, `repair_failures` is 1, and the total is 15. The factory is switched back, `C` goes to the tracker, and a cycle runs at `NOW + 120 s`: the total is 30, and `repair_failures` is still 1. |
| `test_a_reset_during_the_read_keeps_the_old_tape_out` | The arrangement of the first cycle test, with a hook that runs when the read's session closes: it calls `tracker.reset_session()` and feeds one trade of 4. After the second cycle the total is 4 and `volume_profile.repair_swaps` is 0. |
| `test_a_cycle_reports_its_swaps_contracts_and_read_time` | After the first cycle test's two cycles, the gauge fake holds `volume_profile.repair_swaps` 1, `volume_profile.repair_contracts` 7, `volume_profile.repair_failures` 0, and a `volume_profile.repair_read_ms` that is zero or more. |
| `test_pass_a_waits_sixty_seconds_after_the_close` | The tracker holds `A`; the tape holds `A` and `L`. Close at `CLOSE`. `run_cycle(now=CLOSE + 59 s, ...)`: the row's total is 10. |
| `test_pass_a_overwrites_the_row_when_the_tape_holds_more` | The same, then `run_cycle(now=CLOSE + 60 s, ...)`: the row's total is 17. |
| `test_pass_a_leaves_the_row_when_the_tape_holds_the_same` | The tape holds only a print of 10 at 3299. After the cycle at `CLOSE + 60 s` the row's `price_buckets` still hold 10 at 3300. |
| `test_pass_a_writes_a_row_whose_save_failed_at_the_close` | The repository's first `save` raises; the tracker and the tape both hold `A` and nothing else. After the close the table has no row. After the cycle at `CLOSE + 60 s` the row exists with a total of 10, and `get_state()["prior_day"]["poc"]` is 3300. |
| `test_an_overwrite_sets_the_prior_day_and_refreshes_the_naked_pocs` | `L` is 70 at 3301 here. After the overwrite, `get_state()["prior_day"]["poc"]` is 3301 and the refresh fake holds two entries. |
| `test_an_overwrite_never_narrows_the_stored_range` | The tracker took `A` and one contract at 3320 that the tape lacks; the tape holds `A` and 70 at 3290. After the overwrite the row's `session_high` is 3320 and its `session_low` is 3290. |
| `test_the_closed_window_ends_twenty_four_hours_after_the_open` | The tape holds `A`, a print of 2 stamped 21:30 inside the halt, and a print of 9 stamped exactly `NEXT_OPEN`. After pass A the row's total is 12. |
| `test_pass_b_runs_at_the_first_completed_comparison_of_the_next_session` | The tape holds `A` at the close and at the cycle at `CLOSE + 60 s`. Then `L` is inserted. A cycle at `NEXT_OPEN + 60 s`: the row's total is still 10. A trade stamped `NEXT_OPEN + 70 s` goes to the tracker and the tape. A cycle at `NEXT_OPEN + 120 s`: the row's total is 17. |
| `test_pass_b_does_not_run_inside_the_halt` | The same up to the insert of `L`. A cycle at `CLOSE + 30 min`: the row's total is 10. |
| `test_the_record_is_dropped_after_pass_b` | After the pass B test's sequence, 3 more contracts are inserted inside the closed window, one more trade goes to the tracker and the tape, and a cycle runs at `NEXT_OPEN + 180 s`: the row's total is still 17. |
| `test_a_failed_overwrite_is_counted_and_tried_again` | The repository's second `save` raises; the tape holds `A` and `L`. The cycle at `CLOSE + 60 s` does not raise, `repair_failures` is 1, and the row's total is 10. After the cycle at `CLOSE + 120 s` it is 17. |
| `test_a_record_for_another_contract_is_dropped` | The tape holds `A` and `L`. Close. `run_cycle(now=CLOSE + 60 s, instrument="GCQ6")`, then `run_cycle(now=CLOSE + 120 s, instrument="GCM6")`: the row's total is 10. |
| `test_a_close_without_a_snapshot_keeps_the_pending_record` | Close, and pass A with nothing to add. Then `close_session(now=CLOSE + 24 h, instrument="GCM6", session_open=None)` on the empty profile. `L` is inserted. A cycle at `NEXT_OPEN + 24 h + 60 s`, a trade to the tracker and the tape, and a cycle 60 s later: the row's total is 17. |
| `test_a_close_without_a_snapshot_registers_no_record` | An empty tracker, and a row for 2026-06-15 already in the table with a total of 100. The tape holds 500 inside the closed window. `close_session(now=CLOSE, instrument="GCM6", session_open=OPEN)`, then a cycle at `CLOSE + 60 s`: the row's total is 100. |
| `test_a_close_during_the_read_does_not_spend_pass_b` | The tape holds `A`, `L`, and `B`; the tracker holds `A`. Cycle at 20:58:59, `B` to the tracker (restamp `B` to 20:59:10 for this test), then a cycle at 20:59:59 whose read hook, once, awaits `close_session(now=CLOSE, instrument="GCM6", session_open=OPEN)`. After that cycle the row's total is 15. After a cycle at `CLOSE + 60 s` it is 22. |
| `test_the_repair_task_is_not_started_without_a_recorder` | `profile_repair.start_profile_repair(repairer, recorder=None, instrument=..., done_callback=...)` is `None`. |
| `test_the_repair_task_carries_the_done_callback` | A stub repairer whose `run_forever` waits on an `asyncio.Event` that is never set. With `recorder=object()` the helper returns a task. Cancel it, gather it with `return_exceptions=True`, yield once: the callback was called once, with that task. |
| `test_the_loop_waits_a_cycle_and_reads_the_contract_each_time` | A subclass whose `run_cycle` records its arguments. `run_forever(instrument, sleep=fake)`, where the fake records its argument and raises `asyncio.CancelledError` on its third call, and the contract holder changes from `GCM6` to `GCQ6` after the first cycle. The sleeps were `[60, 60, 60]`, the cycles got `GCM6` then `GCQ6`, and each `now` was aware. |

-> verify: the file prints `29 failed, 6 passed`, each failure an `AttributeError` naming `ProfileRepairer` or `start_profile_repair`.

**Step 4.4 (green).** `src/booksmart/backfill/profile_repair.py` gains `ProfileRepairer` and `start_profile_repair`. Behaviour:

- **`ProfileRepairer(*, tracker, repository, session_factory, refresh_naked_pocs, set_gauge)`** holds three cumulative counters (failures, swaps, contracts) and at most one closed-session record: the date, the instrument, the session open, the close time, and whether pass A ran.
- **`close_session(*, now, instrument, session_open)`** never raises. Inside one `try`, it takes `tracker.snapshot(date=now.date(), instrument=instrument)` and, when there is one, saves it, sets the prior day, and awaits the refresh; a failure there is logged as `volume_profile.daily_snapshot_failed` with `exc_info=True`, which is today's block moved. Then, whatever happened, it calls `tracker.reset_session(floor=now)`. Then, only when `tracker.snapshot` returned a snapshot (whether or not its save succeeded) and `session_open` is not `None`, it replaces the record with one for this close and logs `volume_profile.closed_session_registered`. Any other close leaves a pending record as it is.
- **`run_cycle(*, now, instrument)`** lets nothing but cancellation out, and does these in order:
  1. A pending record whose instrument is not `instrument` is dropped.
  2. Pass A: when a record is pending, pass A has not run, and `now` is `CYCLE_SECONDS` or more after the record's close time, the top-up runs. When it returns, pass A is marked done. When it raises, the failure is counted and logged and pass A stays due.
  3. The live comparison: the session open is the seeder's `_current_gc_session_open(now)` and the cut is `tracker.cut`, both read before any `await`. When both are set, the tape is read for `[session open, cut)`, the read is timed into `volume_profile.repair_read_ms`, and `tracker.apply_tape(cut, buckets, first_ts)` is called with that same cut. A positive return adds one swap and that many contracts. A read that raises is counted and logged.
  4. Pass B: when step 3's read returned in this cycle, a record is pending, and the session open of step 3 is later than the record's close time, the top-up runs. When it returns, the record is dropped. When it raises, the failure is counted and logged and the record stays.
  5. `tracker.arm_cut()`, then the three counters are written to their gauges. This step runs whatever steps 2 to 4 did: an exception anywhere in them, `apply_tape` included, is counted in the failures, logged with `exc_info=True`, and ends only its own step.
- **The top-up** reads the row's `total_volume`, `session_high`, and `session_low` from `VolumeProfileSnapshotModel` through the repairer's session factory, by the record's date and instrument, the composite key that `repository.py`'s `save` merges on; an absent row counts as a total of zero. `repository.py` is not changed. It reads the tape for `[session open, session open + 24 h)` with the record's instrument. Only when the tape's total is strictly above the row's does it build `tracker.tape_snapshot(date, instrument, buckets)`, widen the snapshot's high and low with the stored row's (converted with `float()` where they are not `None`, as `repository.py:109-114` converts them; a `None` loses to the other value), save it through the repository, call `tracker.set_prior_day` with it, await the refresh with the record's instrument, and log `volume_profile.row_topped_up`.
- **`run_forever(instrument, *, sleep=asyncio.sleep)`** loops for ever: it awaits `sleep(CYCLE_SECONDS)` and then `run_cycle(now=datetime.now(timezone.utc), instrument=instrument())`. `instrument` is a callable that returns the contract.
- **`start_profile_repair(repairer, *, recorder, instrument, done_callback)`** returns `None` when `recorder` is `None`. Otherwise it creates the task for `repairer.run_forever(instrument)`, adds `done_callback` to it, and returns it.

-> verify: the file prints `35 passed`; the seeder, repository, tape, and floor files print 21, 8, 25, and 6.

Mutations (signal path and data integrity):

| Break | Test that must fail |
|---|---|
| read the live window up to `now` and not up to the cut | `test_a_cycle_brings_the_profile_to_the_tape` |
| start the live window 24 hours before the session open | `test_a_cycle_reads_the_tape_from_the_session_open` |
| run the live comparison when no session is open | `test_a_cycle_in_a_shut_market_reads_nothing` |
| skip `arm_cut()` after a failed read | `test_a_failed_read_is_counted_and_the_next_cycle_repairs` |
| write a cycle's own failure count to the gauge and not the cumulative one | `test_a_failed_read_is_counted_and_the_next_cycle_repairs` (its last assert) |
| in `tracker.py`, remove the check that the cut is the current one (the phase 3 mutation, run again here) | `test_a_reset_during_the_read_keeps_the_old_tape_out` |
| run pass A at the first cycle | `test_pass_a_waits_sixty_seconds_after_the_close` |
| overwrite at equal totals | `test_pass_a_leaves_the_row_when_the_tape_holds_the_same` |
| compare with zero and not with the row in the table | `test_pass_a_leaves_the_row_when_the_tape_holds_the_same` |
| compare with the total of the snapshot the close took and not with the row in the table | `test_pass_a_writes_a_row_whose_save_failed_at_the_close` |
| skip `set_prior_day` after an overwrite | `test_an_overwrite_sets_the_prior_day_and_refreshes_the_naked_pocs` |
| skip the refresh after an overwrite | `test_an_overwrite_sets_the_prior_day_and_refreshes_the_naked_pocs` |
| take the row's range from the tape alone | `test_an_overwrite_never_narrows_the_stored_range` |
| end the closed window at the close time | `test_the_closed_window_ends_twenty_four_hours_after_the_open` |
| take a tape row stamped at the window's end | `test_the_closed_window_ends_twenty_four_hours_after_the_open` |
| run pass B in any cycle after pass A | `test_pass_b_does_not_run_inside_the_halt` |
| run pass B without a completed read | `test_pass_b_runs_at_the_first_completed_comparison_of_the_next_session` (its middle assert) |
| drop the test that the session opened after the close | `test_a_close_during_the_read_does_not_spend_pass_b` |
| keep the record after pass B | `test_the_record_is_dropped_after_pass_b` |
| mark pass A done when its write failed | `test_a_failed_overwrite_is_counted_and_tried_again` |
| top up a record of another contract | `test_a_record_for_another_contract_is_dropped` |
| register a record at a close without a snapshot | `test_a_close_without_a_snapshot_registers_no_record` |
| clear a pending record at a close without a snapshot | `test_a_close_without_a_snapshot_keeps_the_pending_record` |
| reset without the floor in `close_session` | `test_a_close_resets_the_profile_with_the_floor_at_now` |
| skip the reset when the save raised | `test_a_close_resets_the_profile_when_the_save_fails` |
| start the task without a recorder | `test_the_repair_task_is_not_started_without_a_recorder` |
| leave the done callback off | `test_the_repair_task_carries_the_done_callback` |
| read the contract once, before the loop | `test_the_loop_waits_a_cycle_and_reads_the_contract_each_time` |
| run a cycle before the first wait | `test_the_loop_waits_a_cycle_and_reads_the_contract_each_time` |

One mutant is equivalent and is not run: handing `apply_tape` the cut as read after the `await`. Only the cycle arms, and a wipe leaves the cut at `None`, so the value read after the `await` is the same cut or `None`, and the tracker refuses `None`.

Then run the phase 3 mutations once more and report them again, for the same reason as before.

### Phase 5: the wiring

Decisions VR8, VR12, and VR13.

**Step 5.1 (green; no red is possible, premise F6 and decision VR8).** One commit, two files.

`src/booksmart/main.py`, five edits, each found by its identifier and not by its line number:

1. A local import inside `main()`, on the line before edit 2: `ProfileRepairer` and `start_profile_repair` from `.backfill.profile_repair`. `main()` imports `ReplaySeeder` at its point of use in the same way, and no `backfill` module is imported at the top of the file.
2. On the line before `async def reset_delta_session(`, at the same indentation, bind `profile_repairer` to a `ProfileRepairer` built with `tracker=volume_profile`, `repository=volume_profile_repo`, `session_factory=get_pg_session`, `refresh_naked_pocs=_refresh_naked_pocs`, and `set_gauge=monitoring.set_gauge` (G6).
3. Inside `reset_delta_session`, replace the nine lines that start at `try:` above `snap = volume_profile.snapshot(` and end at `volume_profile.reset_session()` with one statement: `await profile_repairer.close_session(...)` with `now=now`, `instrument=active_symbol`, and `session_open` equal to `daily_session[1]` when `daily_session` is not `None`, else `None`.
4. Beside `volume_profile_ws_task = asyncio.create_task(volume_profile_ws_loop())`, bind `profile_repair_task` to `start_profile_repair(profile_repairer, recorder=capture_recorder, instrument=lambda: active_symbol, done_callback=log_background_task_exception("profile_repair"))`.
5. In the `finally` block that cancels the tasks, after the two lines that cancel `book_repair_task` when it is set, cancel `profile_repair_task` in the same two-line shape. That block awaits none of the tasks it cancels, and this one is not awaited either.

The roll path (`_on_instrument_change`, with its `volume_profile.reset_session(clear_developing=True)`) is not edited.

`src/booksmart/episodes/runner.py`: in the docstring paragraph that begins "One route is deliberately not covered", make the first sentence say that two routes are not covered, a rebin and a tape repair that moves the value area, and that both drop the run with nothing calling in. The rest of the paragraph stays. The replacement changes two lines of the docstring and makes it no longer (G12).

-> verify: the four greps of check C6 print what C6 says. `PYTHONPATH=src python -c "from booksmart.backfill.profile_repair import ProfileRepairer, start_profile_repair; print('ok')"` prints `ok`, because a local import inside `main()` is not run by any test. `tests/test_main_snapshot_scheduling.py` prints `47 passed`. `python -m ruff check --no-cache src/booksmart/main.py src/booksmart/episodes/runner.py src/booksmart/backfill/profile_repair.py` prints `All checks passed!`. `git diff --numstat <branch point> -- src/booksmart/episodes/runner.py` shows as many deletions as insertions.

**The implementer's report** lists the twelve commits with their shas, the count each file printed, every mutation with the failing assertion line it produced, the six lines of check C7, and the output of checks C5 and C6.

## Deploy

Everything in this section is the dispatching session's. None of it runs before the operator's decision on deliverable 4 and a go in words. Phase 1 is the exception: its script reads the database from the host and needs no deploy.

**What the change ships, and on which clock.** `src/` and `scripts/` are in the image, so phases 2 to 5 go live at the image rebuild and the recreate that follows it, and at no other time. The change carries no `.env.prod` key, no compose change, no file under `config/` or `skills/`, no migration, and no frontend file.

**Order**

1. The gates of check C4, on the branch: `PYTHONPATH=src python -m pytest tests -q`, `python -m ruff check --no-cache src scripts tests`, and `python scripts/vale_changed.py`.
2. The review of decision VR15. Its report is written to a tracked file before the next action, and its findings go back to the implementer as one fix brief.
3. The merge into `main`.
4. Before any recreate, the staged-change check on `.env.prod` for the five services that declare it, names only. This change adds no key, but a recreate fires whatever else is staged. Derive what else the rebuild ships with the path list in `AGENTS.md`, "What a deploy ships".
5. `scripts/deploy.ps1`, whole and in its own order, outside the hold windows. Its migrate step finds nothing new from this change.
6. Check C8 after the start, and check C9 after the first close.
7. The record of decision VR16.

**What the first process start does**

- The seed replays the tape into the profile as it does today (C2). The repairer starts with no closed-session record, so a start reads no stored row and writes none.
- The repair task starts only where the process has its recorder. Its first cycle runs 60 s after the task starts. It reads nothing, arms the cut, and writes `repair_failures`, `repair_swaps`, and `repair_contracts` at 0.
- In an open market the next trade sets the cut, and the cycle at 120 s runs the first comparison and writes `repair_read_ms`. A swap in the first cycles after a start is not a fault: it means the tape held prints that the seed's read did not. How often that happens is not measured.
- In a shut market the cycles go on, read nothing, and write the three counters. If the scheduler raises a missed reset in a process that started inside the halt, the reset finds an empty profile, takes no snapshot, and registers no record, so the row the old image stored stays as it is (G7, G13).
- The first close under the new image stores the row as today and logs `volume_profile.closed_session_registered`. Pass A runs at the first cycle 60 s or more after it. `volume_profile.row_topped_up` is logged only when the tape held more than the row. Pass B runs at the first comparison that completes in the next session, which is about two minutes after the first trade of that session.

**Check C8.** From PowerShell at the repo root, with the start time of the product containers (`docker inspect <container> --format '{{.State.StartedAt}}'`) in place of the placeholder:

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -A -t -c "select instrument, metric_name, count(*), min(time), max(time), (array_agg(value order by time desc))[1] from public.system_metrics where component = 'volume_profile' and time >= '<process start, UTC>' group by 1, 2 order by 1, 2"
```

Before the deploy this returns no row (G24). The healthy case after it is a `repair_failures`, a `repair_swaps`, and a `repair_contracts` line for each of `ES`, `GC`, and `NQ`, each with its earliest stamp within ten minutes of the start and about 43 samples for every 30 minutes since. The newest `repair_failures` value is 0. A `repair_read_ms` line for each product appears once the market is open and the product has taken trades for five minutes. A product with no `repair_failures` line ten minutes after its start has no repair task: read its log for `capture_recorder.startup_connect_failed` before anything else, because the task doesn't start without the recorder.

**Check C9.** Outside the hold windows, because it reads `public.trades`. One statement per product, with the contract, the date of the close, and the session open filled in:

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -A -t -c "select s.date, s.instrument, s.total_volume, (select coalesce(sum(t.volume), 0) from public.trades t where t.instrument = s.instrument and t.source = 'live' and t.ts >= '<session open, UTC>' and t.ts < timestamptz '<session open, UTC>' + interval '24 hours') from public.volume_profile_snapshots s where s.date = '<date of the close>' and s.instrument = '<contract>'"
```

It passes when the third field is at or above the fourth on all three products. Run it ten minutes or more after the first trade of the next session. `PYTHONPATH=src python scripts/vp_row_completeness.py --days 2` gives the same row against the bars.

**The first cash session after the deploy.** Read `repair_read_ms` by product (its highest value and how many samples are above 5,000), and read `event_loop.lag_ms` and the feed's `queue_overflow_drops` beside the same hours of the session before. The repair must not cause the loss it repairs, and OPEN item 3 is the measurement that says so before the go.

**Rollback.** `scripts/deploy.ps1 -Rollback` (G25) returns the previous image. The change leaves nothing the old image can't read: no column, no key, and stored rows of the same shape. A row that was topped up stays topped up.

## Risks and escalation

**High-risk surfaces, by phase.** The flag buys literal steps and a close review.

| Phase | Surface | Why |
|---|---|---|
| 1 | none | A read-only script and its tests. |
| 2 | signal path | The floor decides which prints the profile counts, and R6, R8, construction's stops and targets, and the frame read that profile. |
| 3 | signal path, concurrency | The swap replaces the histogram those readers use, and the current-cut check is the guard against a reset, a roll, or a rebin that lands during the awaited read. |
| 4 | data integrity, concurrency | The top-up overwrites a stored row, and the cycle's order decides whether a close during a read spends pass B. |
| 5 | signal path, data integrity | The reset's save and wipe move behind one call, in a file where no unit test reaches the closures. |

**Hard stops for the implementer.** Stop, change nothing more, and report, when any of these happens:

1. A baseline count differs from the six in the Steps section before step 1.1.
2. A step seems to need an edit to an existing test file, to a path that check C5 fences, to `BaseFeed` or `BaseOptionsFeed`, or to a file the roster removal edits.
3. A red step fails for a reason other than the one its verify line names, or one of its tests passes.
4. The prefactor of step 3.1 changes a count, or can't be made without touching a test file.
5. A mutation survives. First show that the mutant ran (the changed line is on the path the named test takes). Then report the mutant, the test, and the output. Don't rewrite the test to kill it, and don't drop the mutation.
6. The fixture's assert on the session open fails, which means the default product is no longer the one premise G9 was measured under.
7. A boundary test on in-memory SQLite gives another row count than premise F10 and note S14 give.

**Risks this plan accepts, each with what covers it**

- **The wiring has no unit seam.** A wrong argument in one of the five edits of step 5.1 (the wrong element of `daily_session`, the recorder left out, the task never started) passes every test. Check C6 covers the shape, the review reads the five edits against step 5.1, and checks C8 and C9 cover the running system.
- **A swap takes the tape's content below the cut, not only its total.** The tape can be behind the tracker for recent prints while it is ahead in total: its newest row was up to 323.3 s old in a cash session, and one recorder flush took 59.1 s (B6, B7). A swap in that state drops the prints the tracker had and the tape doesn't hold yet, and the raised floor keeps them from being counted again on arrival. They come back at the first later cycle whose read finds them, because the tape is then ahead again. The profile's total never falls at a swap, and the cut is about 60 s old when the read runs, so at the p95 tape age of 5.0 to 11.0 s nothing is dropped. How often the tape is more than 60 s behind is not measured beyond that one session.
- **A restart between a close and pass B.** The record is in memory, so on a late-bridge day the row stays as pass A left it. The script of phase 1 shows it as `short`. OPEN item 2 is the form that survives a restart.
- **A read that fails for a whole session.** The profile then behaves as it does today, `repair_failures` rises on every cycle, and nothing alerts on it. Check C8 reads it once; no alert rule is part of this plan.
- **A redelivery day.** The tape holds both deliveries, and the repaired profile and row follow it (B3, B4; OPEN item 4). The script marks such a row `over` above 1.01 of its bars.
- **The cash-session cost of the read is not measured** (OPEN item 3). The bound of deliverable 1 doesn't rest on it, because a slow read only delays the next cycle and is cut off at 30 s (E4), but the go for phases 2 to 5 should.
- **Three products run the same code against one database.** Each reads its own contract once per cycle, and the three reads are not staggered.

**What goes back to the operator, and what waits for it.** The five bullets of deliverable 4 change when a signal fires and what the trader receives. Phases 2 to 5 wait for the operator's decision on them and for a go in words. Phase 1 changes nothing in the running system and can be dispatched once this plan is accepted.

**The hold windows of 2026-10-05.** Until 20:00Z, and again in the hour that ends at 22:00Z (it starts at 20:55Z): no test run beyond one small file, no build, no container start, and no scan of `public.trades`. The implementer's medium test file (`tests/test_profile_repair.py`) and the caller's full suite run outside them.

## Open items

This is the OPEN list that the CONTRACT, the Premises, the Decisions, and the Risks cite by item number. Items 3 and 6 stand before the go for phases 2 to 5. The others are decisions this plan leaves alone, each with what it would touch.

1. **The developing window is not repaired.** The swap replaces the session histogram and leaves the 30-minute slices as they are. A loss leaves them within two hours without a repair (F4), but the developing levels reach the stop a trader acts on (F5), so for up to two hours after a loss they are short while the session profile is whole. Repairing them needs a second aggregate grouped by slice and its own tail accounting in the tracker. It is a separate decision, and it changes what the trader receives.
2. **A row repair that survives a restart.** The stateless form derives the newest stored row from the tape again at each process start. It closes the gap named under Risks (a restart between a close and pass B), and its first run rewrites one row per product that is already in the table, which the brief's anti-goal reserves: when it was measured, those were the three rows dated 2026-10-02 (F16). If the operator wants it, it is one more pass in `ProfileRepairer` and one call at startup.
3. **Blocker for the go: what the read costs the database inside a cash session.** Not measured, because the hold window covered today's cash session. The dispatching session runs this once per product inside a cash session, after 19:00Z when the window is longest, with no hold window in force:

   ```
   docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -A -t -c "explain (analyze, buffers) select price, side, sum(volume), min(ts) from public.trades where instrument = '<contract>' and source in ('live', 'backfill_vp') and ts >= '<session open, UTC>' and ts < now() group by price, side"
   ```

   Read the `Execution Time` line. Off-peak, on a finished session, the same aggregate took 222 to 806 ms (E1). The threshold is this plan's choice and not a measurement: at 5,000 ms or less on all three products the go can be given, and `repair_read_ms` is read in the first cash session after the deploy. Above 5,000 ms on any product, the plan comes back to the planner with the three outputs, because one read per product per minute at that cost is a load the design did not assume. 5,000 ms is a sixth of the statement cut-off and six times the worst off-peak figure.
4. **The tape's duplicates on a redelivery day.** On 2026-09-24 the tape exceeded the bars on all three products (B3), from a second delivery of the same span (B4), and honest prints share the only tuple a filter could use (B5). The repaired profile and the topped-up row follow the tape. Removing the duplicates belongs to the recorder or to a key the bridge would have to supply, and it is an anti-goal here.
5. **Rows already in the table are not marked and not repaired.** The table held 173 rows on six contracts when it was read (note S11). `scripts/vp_row_completeness.py` lists which of them are short. Rebuilding a short row from the tape is possible only where that session's tape is still in `public.trades` and whole, and it would move the prior-day levels and the naked points of control that later sessions already used. A separate decision.
6. **The operator's decision on deliverable 4.** Its five bullets are the changes to when a signal fires and to what the trader receives. Phases 2 to 5 are not built before it.
7. **Seen, outside the request.** A reset that the scheduler runs late, after the reopen (the missed-job route at `main.py:4268-4280`), stores a row that mixes two sessions and wipes the new session's prints (G26). It does so today, and it would under this plan. Under this plan the live comparison then refills the new session's profile from the tape; the mixed row stays. Whether it has ever happened is not measured.

## Review need check and the record

Decision VR15: a review is needed, one `opus-code-reviewer` run over the branch before the merge. Decision VR16: the dispatching session allocates the `Dnnn` row, and the operator's decision goes in `tasks/operator-rulings.md`.

## Working notes

All `file:line` are at `09f881f2` unless a note says otherwise. Each note is a finding I opened myself; a "says" note is a claim from a document, not yet a premise.

The notes are in the order they were written, and none was deleted. The Decisions section is the authority on the design. Where a design line in passes 3 to 6 differs from it, a later pass changed that line, and the lists "Ruled out in pass 6", "Changed in pass 7, against pass 6", and "Changed by the third leg against pass 6 and pass 7" say what replaced it.

### Pass 1 (12:36Z to 12:55Z): the code path as it stands in the source

- N1. The tracker has one histogram, `self._bins`, and both `get_state` and `snapshot` read it. `src/booksmart/indicators/volume_profile/tracker.py:331-391`, `:393-414`, `:295-317`. `on_trade` (`:140-155`) has no session check and no timestamp check: any `TradeEvent` it is handed is added.
- N2. `reset_session()` (`tracker.py:224-243`) clears `_bins`, session high and low, coverage, and the acceptance run. It keeps the developing slices unless `clear_developing=True`.
- N3. The consumer loop is the only live caller of `volume_profile.on_trade`: `src/booksmart/main.py:6700`, inside `process_feed` (`:6571`). The order per trade is `absorption`, `delta` (`:6699`), `volume_profile` (`:6700`), `svi`.
- N4. Two gates stand before `on_trade` in the loop. (a) `market_data_allowed(event_timestamp)` at `main.py:6658`, by the EVENT's exchange time. (b) `_event_predates_capture_boundary(event, capture_recorder.started_at)` at `:6662-6666` (`:1524-1533`): a trade whose exchange time is before the recorder's `started_at` is skipped. (b) is the startup join: the seeder replays the tape up to `started_at` and the live loop takes it from there.
- N5. The startup seed: `main.py:6496-6520`. `ReplaySeeder.seed(now, boundary=capture_recorder.started_at)` under `asyncio.wait_for(..., timeout=settings.seed_timeout_seconds)` (120 s, `config.py:470`). `futures_replay_end = min(now, boundary)` (`seeder.py:112`), and the replay reads `ts < futures_replay_end` (`end_inclusive=False`, `seeder.py:296-301`). The profile takes rows with `ts >= session_open` (`:321`), where `session_open` is the 22:00Z open under daylight time (`_current_gc_session_open`, `:68-85`), and is `None` when the market is closed, in which case the profile is not seeded at all (`vp_summary = "skipped"`).
- N6. **The seeder reads `source in ("live", "backfill_vp")`**: `seeder.py:38` (`_TRADE_SOURCES`), used at `:627`, `:647`, `:772`, `:825`. So today's startup repair already reads synthetic rows as trades wherever both exist for a span. Brief question 3.
- N7. `backfill_vp` rows are written by `src/booksmart/backfill/orchestrator.py:1195`, `:1207`. `history_api.py:1441` calls them minute aggregates. Not yet opened: the writer itself and what stops a `backfill_vp` row landing beside live rows.
- N8. The recorder: `src/booksmart/recorder/capture.py:251-272` subscribes on its own NATS connection with a callback per subject, in the same process and the same event loop as the consumer. `_on_trade_message` (`:318-328`) hands the row to `batch_writer.add("trades", row)`. The row's `trade_id` is `{symbol}:{int(ts)}:{seq}` from a per-process counter (`:396-397`), so it is NOT the id the live `TradeEvent` carries. A tape row and a live event for the same print can't be matched by id. `source` is `"live"` (`:408`).
- N9. The recorder applies no market-hours gate: `_trade_row` (`:375-409`) checks type, symbol, price, size, and contract scope only. The consumer applies one (N4a). So the tape can hold prints the consumer would have skipped.
- N10. The daily reset: `reset_delta_session` at `main.py:4747-4804`. It returns unless `now.hour == 21` under daylight time (`:4758-4760`). Order: `snapshot()` (`:4776`), `volume_profile_repo.save(snap)` (`:4778`), `set_prior_day(snap)` (`:4779`), `_refresh_naked_pocs` (`:4780`), then `reset_session()` (`:4783`). The save is `session.merge`, an upsert on the primary key (`indicators/volume_profile/repository.py:68`, `:75`; key not yet opened).
- N11. The roster plan (`tasks/vp-roster-removal-2026-10-05.md:120-160`) edits ten source files: `ai/specialists/registry.py`, `contract.py`, `runtime.py`, `ai/mech_dimensions.py`, `ai/mech_directive.py`, `ai/specialists/fusion.py`, `specialists/__init__.py`, `ai/orchestrator.py`, `ai/specialists/adapters.py`, `ai/prompt_builder.py`. In `orchestrator.py` it touches two lines only (`level_grid=` at `:2736`, `:3066`). It keeps R6 and R8's raw-profile condition.

### Pass 2 (12:38Z to 12:50Z): database reads, all from PowerShell through the documented psql path

- M1. Catalog. `public.volume_profile_snapshots` columns: `date, instrument, poc_price, value_area_high, value_area_low, session_high, session_low, total_volume, price_buckets (jsonb), created_at`. Primary key `(date, instrument)`. No completeness column. `public.trades` columns: `ts, instrument, price, volume, side, aggressor_raw, trade_id, source`; no `created_at`, so a historical write lag can't be read from the table. Indexes: `trades_pkey (ts, instrument, trade_id)`, `ix_trades_instrument_ts (instrument, ts desc)`.
- M2. Retention (`timescaledb_information.jobs`): `trades` 730 days, compressed after 14; `system_metrics` 90 days, compressed after 1; `delta_metrics` 120 days. `minute_bars` has a compression policy and NO retention policy. `volume_profile_snapshots` is not in the list (no policy).
- M3. Tape against bars per session, `source='live'` only, session = prior 21:00Z to 21:00Z. Query: `select instrument, (ts + interval '3 hours')::date d, source, count(*), sum(volume) from public.trades where instrument='<c>' and ts >= '2026-09-20 21:00+00' and ts < '2026-10-05 21:00+00' group by 1,2,3`, beside `sum(volume)` of `public.minute_bars` grouped the same way and the stored rows. Run 12:40Z to 12:41Z (GC 14 s with the bars and rows, NQ 30 s, ES 10 s).

  | Session | GC live/bars | GC stored/bars | NQ live/bars | NQ stored/bars | ES live/bars | ES stored/bars |
  |---|---|---|---|---|---|---|
  | 09-21 | 0.9992 | 0.9985 | 0.9737 (+13,549 `backfill_vp`) | 0.9910 | 0.9890 (+13,786) | 0.9978 |
  | 09-22 | 0.8847 (+16,324) | 0.9868 | 0.9480 (+22,908) | 0.8147 | 0.9400 (+68,551) | 0.9689 |
  | 09-23 | 0.9978 | 0.9978 | 0.9992 | 0.9441 | 0.9993 | 0.9970 |
  | 09-24 | **1.0258** | 0.9262 | **1.0595** | 0.7759 | **1.1002** | 0.7968 |
  | 09-25 | 0.9988 | 0.9988 | 0.9945 | 0.9908 | 0.9983 | 0.9966 |
  | 09-28 | 0.9974 | 0.9974 | 0.9985 | 0.9181 | 0.9991 | 0.9991 |
  | 09-29 | 0.9996 | 0.9939 | 0.9872 (+4,121) | 0.7905 | 0.9996 | 0.8880 |
  | 09-30 | 0.9991 | 0.9914 | 0.9984 | 0.8485 | 0.9992 | 0.9969 |
  | 10-01 | 0.9999 | 0.9999 | 0.9995 | 0.7136 | 0.9995 | 0.9799 |
  | 10-02 | 0.9885 (+1,544) | 0.8887 | 0.9843 (+2,924) | 0.5242 | 0.9935 (+8,455) | 0.9080 |

  Raw: GC live 123725, 141364, 128898, 144604, 120868, 204648, 136476, 144552, 121724, 153823; NQ live 508494, 467915, 524388, 693896, 530167, 660236, 562801, 592848, 785368, 563191; ES live 1268881, 1178834, 1482018, 1845101, 1558786, 1685854, 1527786, 1874275, 2118658, 1746455. Bars and stored totals are as in the diagnosis table and re-read here.
- M4. What M3 shows. (a) On the four GC sessions with no loss (09-23, 09-25, 09-28, 10-01) the stored `total_volume` equals the live tape to the contract (128898, 120868, 204648, 121724). (b) The live tape is at or above 0.984 of the bars on every session with no `backfill_vp` rows, and it is whole on the overflow days (NQ 10-01: tape 0.9995, stored 0.7136). (c) **The tape is over the bars on 09-24 on all three** (GC 1.026, NQ 1.060, ES 1.100): a rebuild from the tape that day would have OVER-counted. (d) **The tape can be shorter than what the consumer saw**: NQ 09-21 stored 517,531 against live tape 508,494, and ES 09-21 stored 1,280,273 against live tape 1,268,881. A rebuild that REPLACES the histogram with the tape would have lost 9,037 and 11,392 contracts there. (e) `backfill_vp` rows sit in the same sessions as live rows, on 5 of the 10 sessions for NQ.
- M5. GC 09-22: stored 157,688 = live 141,364 + `backfill_vp` 16,324 exactly. The 20:22Z start replayed both sources (N6), so the stored row holds 16,324 contracts of synthetic minute aggregates. This is the measured form of brief question 3.
- M6. The 09-24 doubling, one minute of GCZ6 (`ts` in 19:30:00 to 19:31:00Z, grouped by `ts, price, volume, side`): each print appears twice, and the two `trade_id` values differ by a constant 3,761 in the recorder's counter (`...:992867` and `...:996628`). One recorder process received the same span twice; the second delivery came about 3,761 prints later, so it went back in exchange time. Control minute 19:20Z: pairs with CONSECUTIVE counters (`992398`, `992399`) at the same microsecond, price, size and side, which are distinct prints. So a tape row can't be de-duplicated on `(ts, price, volume, side)`: that tuple is not unique for honest prints.
- M7. Per-minute agreement of tape and bars on an overflow day, NQZ6 10-01, 1,366 bar minutes: 1,357 equal exactly, 7 with the tape short (388 contracts; the largest are the 22:00Z reopen minute, 429 against 252, and 20:15Z, 150 against 8), 2 with the tape over (2 contracts), 0 minutes absent from the tape.
- M8. Cost of the aggregate a rebuild would run, `select price, side, sum(volume), count(*) ... where instrument=? and source='live' and ts in [prior 21:00Z, 21:00Z) group by price, side`, psql `\timing`, 12:43Z: ESZ6 10-01, 1,663,545 rows, 761 groups, 242.5 ms; NQZ6 10-01, 731,148 rows, 4,949 groups, 806.0 ms; GCZ6 10-01, 109,702 rows, 1,065 groups, 222.1 ms. A five-minute window at the ES cash peak (10-01 14:00 to 14:05Z): 43,100 rows, 229 groups, 58.2 ms. This is database time only; the event-loop cost of decoding the result is not in it.
- M9. Tape frontier now, 12:45:42Z (European session, no overflow): newest stored trade is 1.51 s behind the database clock on ESZ6 and NQZ6 and 0.74 s on GCZ6. Not yet measured inside a cash session; that read is bounded (instrument, ten minutes, one aggregate) and allowed in the quiet window.
- M10. `scripts/tape_coverage.py` reads `public.minute_bars` only (`:32-41`). It says nothing about `public.trades`, so it can't answer brief question 2; M3 and M7 do.

### Pass 3 (12:46Z to 13:06Z): the synthetic rows, the gauges, the loop cost, more code

- **M4d is WRONG as written, and this replaces it.** It compared the stored total with the `live` rows only. The 09-21 stored rows came from a start that seeded both sources (N6), and with the synthetic rows counted the tape is at or above the stored total on all 30 instrument-sessions: NQ 09-21 tape 508,494 + 13,549 = 522,043 against stored 517,531; ES 09-21 1,268,881 + 13,786 = 1,282,667 against 1,280,273. So no session of the 30 shows the consumer holding more than the tape. What stands of it: the tape CAN be behind the consumer for a short span (rows waiting for a flush, P3 below), so a rebuild still must not replace the histogram when the tape holds less.
- P1. What a `backfill_vp` row is. `src/booksmart/backfill/orchestrator.py:1163-1210` (`_vp_bars_to_trade_rows`): one row per price and side of a Rithmic history minute bar's own profile, stamped at the minute start, `trade_id` `vp:{minute_epoch}:{price}:{B|S}`. `_write_synthetic_trades` (`:584-646`) keeps only rows inside `_uncovered_trade_windows` (`:648-695`), the open-market stretches with no stored print. The backfill runs at process start (`main.py:4307-4365`, `run_startup_recovery`) and from the 02:00 coverage audit (`main.py:4900-4922`, cron at `:5005-5008`).
- P2. Measured, 12:46Z: NQZ6 2026-10-02 07:20Z to 07:45Z, 26 minutes, every one with `live` volume 0 and `backfill_vp` volume equal to `minute_bars.volume` exactly (250 = 250, 137 = 137, and so on). GCZ6 09-22: 111 synthetic minutes from 08:05Z to 11:21Z, 0 minutes holding both sources. All three contracts, 09-20 21:00Z to 12:52Z today: ONE minute holds both sources, NQZ6 2026-09-20 23:26Z, synthetic 134 contracts in 52 rows at 23:26:00Z and 29 `live` contracts from 23:26:46Z on. That is the minute the recorder started in, so the synthetic rows cover the whole minute and the 29 are counted twice. Totals over the span: ES 3,036 synthetic rows (90,792 contracts), GC 5,023 (17,868), NQ 12,951 (43,502).
- P3. Cash-session gauges, `public.system_metrics`, 13:30Z to 20:00Z (one sample about every 42 s). **2026-10-02**: `db.tape_own_age_seconds` p50 1.1 s ES, 2.5 s GC, 1.3 s NQ; p95 5.0, 11.0, 9.8; p99 10.1, 16.1, 21.5; max 23.9, 21.2, 323.3. `recorder.flush_ms_trades` p95 196 ms ES, 296 GC, 1,385 NQ; p99 438, 1,040, 5,341; max 1.5 s, 2.5 s, 59.1 s. `recorder.rows_dropped` 0 ES, 0 GC, 9,954 NQ (a counter since the process start; constant across the window). `event_loop.lag_ms` p50 155 to 211, p95 1,190 to 2,506, max 1.9 s ES, 2.8 s GC, 33.1 s NQ. **2026-10-01**: `db.tape_own_age_seconds` p50 3.8 to 6.7 s, p95 1,064 to 1,068 s, max about 1,180 s on all three, and `bridge.feed_age_seconds` reads the same (p95 1,067 to 1,071 s, max about 1,182 s): the tape was 18 to 20 minutes behind for at least 5% of that cash session because the bridge was, not because the recorder was. Definitions: `monitoring/service.py:913-939`, `:941-965` (seconds since the newest `source='live'` row of the product's own contract, against the database clock).
- P4. Event-loop cost of the rebuild's read, measured 13:00:46Z inside the `booksmart` container with a one-off read-only script (one SELECT per case through `booksmart.core.database.get_pg_session`, a 1 ms ticker task on the same loop). `select price, side, sum(volume), min(ts), max(ts) ... source in ('live','backfill_vp') group by price, side` over a full session of 2026-10-01: NQZ6 4,949 rows, fetch 340.7 ms wall then 243.4 ms, worst gap between ticker wake-ups during the fetch 20.71 ms (the first call, which also opened the connection) then 6.02 ms, Python binning of the result 3.60 ms then 3.47 ms; ESZ6 761 rows, 235.8 and 259.1 ms wall, worst gap 4.92 and 6.10 ms, binning 1.34 and 0.66 ms; GCZ6 1,065 rows, 82.8 ms, gap 2.79 ms, binning 0.80 ms. Baseline gap with nothing running: 1.3 to 1.9 ms. Measured in an idle process; the live loop's own lag (P3) is two orders larger.
- P5. A per-minute "live wins" clause in SQL (`source='live' or (source='backfill_vp' and not exists (a live row in the same minute))`) costs 3,548 ms on ESZ6 09-22 against 221 ms without it, and 2,194 ms on NQZ6 10-01 against 806 ms (psql `\timing`, 13:01Z to 13:03Z). It changes one total in the three sessions tried: NQZ6 09-21 521,909 with it, 522,043 without (the 134 of P2). And it is WRONG on that minute: it drops 134 real contracts to avoid counting 29 twice.
- P6. The batch writer: `src/booksmart/recorder/batch_writer.py:253-274` is one flush loop; it wakes every `recorder_flush_interval_ms` (1,000 ms, `:154-156`) or at `recorder_flush_rows` (500, `:153`), drains every queue and writes table by table in order (`:276-309`). A batch that fails after its retries is dropped and counted (`:291-303`); a full queue (50,000 rows, `:157`) drops the incoming row (`:195-203`). So rows reach the table in arrival order, and the tape is not loss-free: P3's 9,954.
- P7. Developing value area: on by default, a 120-minute rolling window in 30-minute slices (`indicators/volume_profile/config.py:46-49`), kept across the daily reset by design (`tracker.py:224-234`). Its slices are keyed by the trade's own time (`:427-461`).
- P8. The acceptance tracker (`indicators/volume_profile/acceptance.py`): fed first in `on_trade` (`tracker.py:145`), re-reads the settled value area at each minute close (`:133-139`), drops a print from a minute already closed (`:90-93`). Both existing wipes of the bins also call `self._acceptance.reset_session()` (`tracker.py:221`, `:242`), with the stated reason that the run's boundary came off bins that no longer exist. A run that ends by the market's route publishes `REJECTED` (`acceptance.py:121-131`); the session route drops it silently (`:110-119`). Its events go to `episodes/runner.py:346-347`.
- P9. **Brief question 1, by mechanism: yes.** Nothing between the feed and the histogram asks which session a trade belongs to. `market_data_allowed(event_timestamp)` (`main.py:6658`) is true for any stamp inside the previous session's open hours; the capture-boundary gate (`:6662-6666`) compares with the process start only; `on_trade` (`tracker.py:140-155`) has no check. So a print of the closed session that the bridge delivers after the reopen is added to the new session's bins. Between the 21:00Z reset and the reopen the consumer doesn't read (`main.py:6636`, `:6649`), the supervisor disconnects the feed within 30 s of the close (`main.py:6307-6363`), and `NatsFeed.disconnect()` empties the queue (`feeds/nats_feed.py:457-461`). No measured instance: every session after a lag day had a process start that reseeded the profile.
- P10. `reset_market_runtime_state` (`main.py:6156-6192`) resets nine indicators at a feed gap and never the profile. So a feed disconnect and reconnect inside a session leaves the profile holding what it had and missing the gap, which is a third route to a short profile (the recorder is on its own connection and may hold the gap).
- P11. The reset job, re-read: `main.py:4747-4805`. The row's date is `now.date()` at the reset (`:4776`), so a row dated D holds the session that closed at D 21:00Z under daylight time. `_completed_gc_daily_session(now)` (`main.py:489-506`) returns `(date, session_open, now)` only in the first minute after a close. `_current_gc_session_open(now)` (`main.py:465-486`) is the 22:00Z open (23:00Z in standard time) and `None` while the market is shut.
- P12. `public.minute_bars.source`, 13:00Z: every bar stamped 09-20 22:00Z to 10-05 06:06Z is `history`, and the bars from 06:07Z today are `live`. So a closed session's bars are Rithmic's own and don't come from the stream the profile was built from.
- P13. `public.system_metrics` columns: `time, component, metric_name, value, labels, instrument` (`instrument` is the product id). `booksmart_data.ingest_loss_events`: `id, ts, data_type, instrument, kind, rows_lost, first_ts, last_ts, details`. Gauges on disk that bear on this plan: `feed.queue_overflow_drops`, `feed.event_queue_depth`, `bridge.feed_age_seconds`, `db.tape_own_age_seconds`, `recorder.rows_dropped`, `recorder.flush_ms_trades`, `event_loop.lag_ms`, `seed.replay_rows`. No gauge carries the live profile's total.

#### Design leanings (not decided until they are under Decisions)

- Source: `public.trades`, both sources, the same set the startup seed reads, summed by price and side in the database and binned in Python with the tracker's own `_round_to_bin`. Not replayed through `on_trade`.
- Detection: compare the tape's volume before a cutoff with the tracker's own volume before the same cutoff; replace only when the tape holds more.
- Join: an exchange-time cutoff just above the newest trade the consumer has processed; the tape owns everything before it, a tail accumulator owns everything at or after it.
- Session floor on the tracker, so a print stamped before the session's reset can't enter the session bins.
- Stored row: the tape at the reset, then once more when the stream has entered the next session.
- Database-only test: a read-only script over the row, the tape and `minute_bars`; no migration.

### Ruled out so far

- Tuple de-duplication of the tape (M6): unsound, honest prints share the tuple.
- A rebuild that blindly REPLACES the histogram with the tape: the tape can be behind the consumer by the rows still waiting for a flush (P3, P6). (This line cited M4d; see pass 3 for what was wrong with M4d.)
- Leaving the synthetic rows out of the rebuild (P1, P2, M5): they are a minute's real volume at a price, placed where the live tape has none; leaving them out makes the profile short by those minutes (GC 09-22, 16,324 of 159,797 contracts) and makes the rebuild disagree with the startup seed.
- A per-minute "live wins" clause (P5): 3 to 16 times the cost, and wrong on the one overlapping minute measured.

- Matching replayed rows to live events by `trade_id`: not possible (N8). The join has to be a time boundary.

### Pass 4 (13:07Z to 13:30Z): baselines, the close, the readers, the wiring points

- Q0. `HEAD` moved under the run: `09f881f2`, `6c2d0870`, `98761dcc`, `01fa627b`, `cc55758f` (13:27:18Z). `git diff --stat 09f881f2 HEAD -- src tests scripts` prints nothing at `cc55758f`, so every `file:line` above still resolves. The commits between are under `tasks/` and `docs/` (the roster removal's review, D635, its frozen contract, its implementer brief, two news card plans). D635 is the highest decision number on disk.
- Q1. Baseline counts, run 13:07:12Z to 13:07:49Z at `98761dcc` with `PYTHONPATH=src python -m pytest <file> -q -p no:cacheprovider`: `tests/indicators/test_volume_profile_tracker.py` 60 passed; `tests/test_value_area_acceptance.py` 32 passed; `tests/test_volume_profile_repo.py` 8 passed; `tests/test_replay_seeder.py` 21 passed (235 warnings); `tests/test_indicator_reset.py` 3 passed.
- Q2. **The tape arrives after the reset on a late-bridge day, and the recorder keeps storing it through the halt.** `public.system_metrics`, `db.tape_own_age_seconds`, 2026-09-24, five-minute buckets, the same on ES, GC and NQ: 9,197 to 9,565 s from 20:40Z to 21:15Z (the tape was 2.6 hours behind at the close and advancing at the market's pace), then falling: 8,073 to 8,714 at 21:30Z, 4,317 to 6,349 at 21:45Z, 3,085 to 4,179 at 21:50Z, 3,309 to 3,579 at 21:55Z, and 0 to 6 s from 22:05Z. `recorder.rows_written` on ES rose from 16,654,918 at 21:00Z to 18,713,768 at 22:00Z. So the last 2.6 hours of that session's tape reached the table between 21:00Z and about 21:55Z, while the consumer was disconnected. Run 13:22:44Z and 13:23:08Z.
- Q3. 2026-09-29 is NOT a late-tape day at the close: `db.tape_own_age_seconds` is 0 to 19 s from 20:40Z to 20:59Z on all three, then rises one second per second from 21:00Z (a shut market). The diagnosis grouped it with 09-24; the gauge doesn't. Its short rows (NQ 0.79, ES 0.89) have another cause, which is not this plan's question.
- Q4. Prints stamped inside the halt. One-hour windows `[21:00Z, 22:00Z)` on 09-24, 09-28, 09-29, 09-30, 10-01, 10-02, per contract, 13:19:20Z: GCZ6 none; NQZ6 none; ESZ6 9 rows (12 contracts) at 21:00:00.001223Z on 09-30 and 2 rows (2 contracts) at 21:00:00.0015Z to .0019Z on 10-02. So the tape can hold closing prints stamped a millisecond after the close, which the consumer's market gate skips (`main.py:6658`). The seeder's window starts at the 22:00Z open for this reason (`backfill/seeder.py:75-77`: "no trades occur in the break").
- Q5. The reset block, re-read: `main.py:4775-4783`. `snapshot()` returns `None` on empty bins or a zero total (`tracker.py:393-399`), so a weekend reset stores no row. `_completed_gc_daily_session` (`main.py:489-506`) is `None` unless a session closed in the last minute. The whole block is inside `try/except Exception` with `logger.warning("volume_profile.daily_snapshot_failed")`, and `reset_session()` runs after it either way.
- Q6. The consumer stops at the close on the wall clock: `main.py:6636` and `:6649` test `market_data_allowed()` with no argument (`:5284-5287`). The recorder has no stop call anywhere in `main.py` (grep `capture_recorder\.` returns `started_at` reads only), which is the mechanism behind Q2.
- Q7. `feed-age` IS in `main`: `git merge-base --is-ancestor feed-age main` exits 0, the branch tip is `ec64d21c` (2026-09-27), and `src/booksmart/signals/feed_age_gate.py:16-38` holds a signal while `bridge.feed_age_seconds` is over 60 s; it is wired at `main.py:737-739` and `:3693-3717`. The brief says "not in `main`"; that sentence is out of date.
- Q8. Live minute bars don't come from the trade consumer. `src/booksmart/feeds/bars/feed.py:1-17`: the bridge publishes one finished bar per minute on `rithmic.bars.live.{symbol}.{exchange}` and the bar feed has its own NATS connection. So `minute_bars` doesn't share the consumer's queue loss whichever `source` it carries.
- Q9. Bar coverage, the existing instrument (`PYTHONPATH=src python scripts/tape_coverage.py --since 2026-09-21 --until 2026-10-03`, 13:24:56Z): 99.8% to 100.1% of expected minutes on every trading day for ESZ6, GCZ6 and NQZ6 (lowest GCZ6 09-30, 1,377 of 1,380).
- Q10. Readers of the live profile, all through `get_state()`: R6 and R8 at `ai/mech_inputs.py:447-450` (`vah`, `val`, `poc`); construction at `signals/construction.py:61-63`, `:982-1012`, `:1203-1208` (levels) and `:716-729` (the value-area fade, which also needs `coverage_start` to `coverage_end` to span one `event_freshness_s`); the frame at `main.py:5888-5902`; and the context at `main.py:410`. `coverage_start` is the earliest stamp the tracker was handed (`tracker.py:589-593`), so a late print of the closed session, as things stand, also stretches that span to hours.
- Q11. Wiring points in `main.py`: tracker built at `:2724-2726`; repository at `:2486`; `_refresh_naked_pocs` at `:2825-2829`; startup prior-day load at `:2831-2836`; roll path at `:2899-2912`; reset block at `:4775-4783`; `market_data_allowed` at `:5284`; gauge pattern at `:6506-6509`; `volume_profile_ws_task` created at `:6822` and cancelled at `:6865`.
- Q12. Per-trade cost, in memory, 200,000 synthetic trades, 13:24:17Z: `on_trade` 4.7 and 5.6 µs per trade as it stands; a floor comparison, a cut comparison and one more bin update together 2.1 µs per trade (an upper bound: the figure includes the loop's own overhead).
- Q13. Test patterns to follow: `tests/test_replay_seeder.py:165-185` (in-memory `sqlite+aiosqlite` engine with `StaticPool`, raw `CREATE TABLE trades`); `tests/test_volume_profile_repo.py` (the `@compiles(JSONB, "sqlite")` shim and the committing session factory); `tests/test_value_area_acceptance.py:292-331` (`test_a_profile_wipe_clears_the_acceptance_run`, parametrized over the two existing wipes); `tests/scripts/test_tape_coverage.py:22-32` (loading a script as a module). `tests/test_main_snapshot_scheduling.py` imports module-level helpers from `booksmart.main`; nothing reaches the closures inside `main()`.
- Q14. `seed_bar` (`tracker.py:157-200`) has no caller under `src/` (grep). Pre-existing dead code; mentioned, not touched.
- Q15. The roster plan fences `src/booksmart/indicators/volume_profile/` off as its own anti-goal (`tasks/vp-roster-removal-2026-10-05.md:43`, `:188`) and lists `mech_inputs.py:447-450` and `construction.py` as raw-profile readers that stay (`:482`). It edits none of `main.py`, `tracker.py`, `backfill/seeder.py`.

#### What changed in the design between pass 3 and the Decisions section (written before that section existed)

- The floor is the session OPEN (22:00Z, 23:00Z in standard time), not the reset instant, because of Q4 and so the repair reads the window the startup seed reads.
- The join is the first trade stamped after the head at arming, read one cycle later, not head plus a microsecond with a settle sleep: no sleep, no shared-microsecond case, and a whole cycle for the recorder to flush.
- The stored row's second pass is triggered by the stream entering the next session, not by a delay: Q2 shows the tape still arriving 55 minutes after the reset.
- A cycle refuses to read when the tracker's floor is not the floor of the session in force, so a missed reset can't load two sessions.

### Pass 5 (second leg, 14:02Z to 14:20Z): what the second leg read and where the design stands

All `file:line` are at `7cb305d2`, which has the same `src`, `tests` and `scripts` as `09f881f2` (STATUS, TOOLS line).

- R1. The feed and the recorder build a trade's timestamp with the same expression from the same message fields: `datetime.fromtimestamp(ssboe + usecs / 1_000_000, tz=timezone.utc)` at `feeds/nats_feed.py:1311` and at `recorder/capture.py:559`. So one bridge message gets the identical stamp on both paths, and an exchange-time cut classifies it the same way in the tracker and in the tape. This is what makes a time cut a sound join.
- R2. D622 is in the tree: `main.py:6643` calls `stream_with_idle_ticks`, and `feeds/idle_ticks.py:21-26` hands over to `feed.stream_batched` when the feed has one (`feeds/nats_feed.py:550`).
- R3. `MarketHoursSpec` (`products/base.py`) has `is_open`, `get_closure_reason`, `market_phase`, `break_resumes_at`, `open_since`, `cash_session`, `extra_breaks`, `tz`. It has no "next open" helper. `_current_gc_session_open(now)` (`main.py:465-486`) is `None` while the market is shut. So the next session's open is not known to the reset job at 21:00Z without new date arithmetic.
- R4. `extra_breaks` make the consumer skip a print stamped inside one (ES and NQ), through `market_data_allowed(event_timestamp)` at `main.py:6658`. The recorder has no such gate (N9), so the tape keeps those prints, and the startup seed already replays them.
- R5. `VolumeProfileRepository.save` (`indicators/volume_profile/repository.py`) is a `session.merge` on `(date, instrument)` over `poc_price, value_area_high, value_area_low, session_high, session_low, total_volume, price_buckets`. `created_at` has a column default and is not in the merged values, so a second save of the same key leaves it. `get_latest` and `get_recent` return `date, poc, value_area_high, value_area_low, session_high, session_low`; no total.
- R6. The roll path, `main.py:2897-2916`: it snapshots the old symbol, calls `reset_session(clear_developing=True)`, and reloads the prior day.
- R7. Developing levels have four readers: `signals/construction.py:61`, `:985-989`; `ai/specialists/adapters.py:137-138`, `:545-547`; `ai/prompt_builder.py:1679-1683`; `ai/mech_dimensions.py:944-946`. The last three are files the roster plan edits (N11).
- R8. The settled profile has two more readers than Q10 lists: `indicators/liquidity/clustering.py:495`, `:708-757`, `:825` and `indicators/liquidity/heatmap.py:400-401`, through `get_state`, `get_volume_at_bin`, `get_top_volume_bins`.
- R9. `VolumeProfileSnapshotModel` (`core/models.py:438-450`) and `TradeModel` (`:518-528`) match the catalog read M1. `VolumeProfileConfig` (`indicators/volume_profile/config.py`) holds the developing window (120 minutes, 30-minute slices, 30 minutes of coverage) and no repair field.

#### Where the design stands (not locked until it is under Decisions; written before that section existed)

- Source and method: one aggregate over `public.trades`, both sources, `group by price, side` with `min(ts)` and `max(ts)`, binned with the tracker's own `_round_to_bin`. Not replayed through `on_trade`. Same row set as the startup seed (N6).
- Detection (brief question 4): a whole-session comparison each cycle. The tape's total for `floor <= ts < cut` against the tracker's own total for the same span; swap only when the tape holds strictly more. Losers, with the reason: `queue_overflow_drops` counts every event type, says that loss happened and not how much, and is blind to a feed gap (P10) and to a late bridge; the bridge's feed age measures lateness and not loss, and the feed-age gate already owns it (Q7); a windowed or incremental settle reads a window once, and a window read before its rows are flushed is never read again, while the flush delays coincide with the overflow (P3: `recorder.flush_ms_trades` max 59.1 s, tape age max 323.3 s).
- Join (brief question 5): each trade is classed by its exchange timestamp. `ts < cut` belongs to the tape after a swap; `ts >= cut` belongs to a tail accumulator that the swap adds back. The cut is armed above the newest stamp the tracker has taken, and read one cycle later, so the recorder has a whole cycle to flush. Compare and swap run with no `await` between them. Sound because of R1.
- Cycle: 60 s. It is a module constant and not a setting. The read gets a timeout of one cycle, and one sequential task runs the cycles, so they can't pile up.
- Swap side effects: session high and low become the union of what the tracker has and the tape's extremes; `coverage_start` becomes the earlier of the two; the acceptance run is reset only when the settled value area moved.
- The profile's total never falls at a swap. A tape that is behind for a while heals at a later cycle, because every cycle reads the whole session.
- Deliverable 3: a read-only script under `scripts/`, no migration.
- Deliverable 4: no reader is gated. The process learns that the profile is short in the step that repairs it. The repaired levels change what R6, R8, construction and the frame read on a loss session, which is the fix; it is named in the plan as a change to what the trader receives.
- Late trades (brief question 1): a session floor on the tracker; the check stands before the acceptance feed.

#### What was still open at 14:20Z, before pass 6

- Floor mechanics, given R3: who sets the floor and to what, at the reset and at a start inside the halt.
- Whether the repair also rebuilds the developing slices (R7), or states why not.
- The stored row's second pass: its trigger, and what a restart between the two passes does.
- The roll path (R6): what the floor, the cut and the tail do at a contract roll.
- The cash-session cost of the whole-session aggregate. M8 and P4 are off-peak and in an idle process, and the hold window forbids the read until 22:00Z.

### Pass 6 (second leg, 14:20Z to 14:50Z): the five open points closed, with the reads behind them

All `file:line` are at `a0f5cc35`; `src`, `tests` and `scripts` are unchanged since `09f881f2` (TOOLS line). These notes are the working record; the locked form is under Decisions, which is written after this pass.

- S1. `_coverage_end` is the newest stamp the tracker has taken, a running maximum: `tracker.py:589-593`. It is cleared by both wipes (`:217-218`, `:237-238`). So "the tracker's head" has a name already and needs no new field.
- S2. `_bins` is `dict[float, _BinAccumulator]` with `total_volume`, `buy_volume`, `sell_volume` (`tracker.py:24-32`, `:74`). `snapshot()` is NOT gated by `min_occupied_bins` (`:393-414`); `get_state()` is (`:359-363`). `get_state()` publishes `total_volume`, `session_high`, `session_low`, `coverage_start`, `coverage_end`, `price_buckets` (`:365-391`), which are the seams the new tests assert through.
- S3. The reset block again, `main.py:4775-4783`: `snap` is assigned inside the `try`, the save, `set_prior_day` and `_refresh_naked_pocs` follow it there, and `volume_profile.reset_session()` runs after the `except` either way. `daily_session` (`:4761`) is `None` on a cron run with no session just closed (a weekend), and the snapshot is `None` on empty bins. The string `volume_profile.daily_snapshot_failed` has one occurrence under `src`, `scripts`, `tests`, `config` and `deploy` (`main.py:4782`), so nothing alerts on the logger name it is emitted under.
- S4. `main()`'s closures have no unit seam (Q13). So any logic left in `reset_delta_session` is logic no mutation can reach. That decides where the reset-side logic goes: into the repair module, behind one call.
- S5. `VolumeProfileRepository.save` takes the snapshot dict and is an upsert (`indicators/volume_profile/repository.py:48-75`); `get_latest` and `get_recent` return no total (`:100-115`, `:138-160`). `main.py:2486` builds it on `get_pg_session`, the same factory the seeder gets (`:6496`).
- S6. `_is_dst_active(dt)` (`killzones/scheduler.py:21-42`) needs an aware datetime and is a pure function of it. The reset uses it for its hour (`main.py:4757-4760`), and the seeder and `main.py` both import it by that name (`backfill/seeder.py:28`, `main.py:471`).
- S7. `acceptance_min_closes` is 2 and `acceptance_min_volume` 150 (`indicators/volume_profile/config.py:33-34`). The acceptance tracker re-reads the value area at every minute close (`acceptance.py:133-136`).
- S8. Measured 14:34:51Z: one `await asyncio.sleep(0)` drains a sync `EventBus` subscriber after `publish_sync` (`before yield: 0`, `after one zero yield: 1`). So an acceptance test needs no literal sleep, which `scripts/test_hygiene.py` would refuse on an added line.
- S9. Measured 14:35:31Z, in-memory `sqlite+aiosqlite`: `TradeModel.__table__.create` builds the trades table with no shim. With rows inserted through `TradeModel.__table__.insert()` and aware datetimes, the ORM filter `ts >= cut - 1us and ts < cut` returns the one row stamped `cut - 1us` and leaves out the row stamped exactly at `cut`; `min(ts)` comes back naive. **With rows inserted through a `text()` INSERT (the pattern at `tests/test_replay_seeder.py:281-294`) the same filter also returns the row stamped exactly at `cut`** (sum 11, not 1), because the stored string is `2026-06-15 12:00:00+00:00` and SQLite compares strings. So a boundary test must insert through the model table, and the reader must coerce `min(ts)` to aware UTC.
- S10. Measured 14:48:19Z, in memory, the arrangement the acceptance tests need (one bin at 3300 holding 10,000, one close outside at 3320, a later print in the same minute, then the bins replaced as a swap would replace them):

  | Bins after the swap | Acceptance run | Value area before, after | Acceptance events | Excursion events |
  |---|---|---|---|---|
  | 3300: 10,000 and 3320: 50,050 | reset | (3300, 3300), (3320, 3320) | 0 | `STARTED` |
  | the same | kept | (3300, 3300), (3320, 3320) | 0 | `STARTED`, `REJECTED` |
  | 3300: 10,001 and 3320: 250 | kept | (3300, 3300), (3300, 3300) | 1 | `STARTED` |
  | the same | reset | (3300, 3300), (3300, 3300) | 0 | `STARTED`, `STARTED` |

  So keeping the run across a swap that moved the value area publishes a `REJECTED` the market didn't make, and resetting it across a swap that moved nothing loses an acceptance the market did make. Each of the two tests has a mutant it kills.
- S11. Measured 14:48:28Z: `public.volume_profile_snapshots` holds 173 rows on six instruments (ESU6 43, ESZ6 10, GCQ6 26, GCZ6 42, NQU6 42, NQZ6 10), the newest dated 2026-10-02 on all three products. Three contract changes in the table's life.
- S12. `src/booksmart/research/acceptance_replay.py:592` also calls `reset_session()` with no argument. A default of no floor leaves it, and the roll path at `main.py:2908`, exactly as they are.
- S13. The docstring at `src/booksmart/episodes/runner.py:261-263` says the reset block "calls `volume_profile.reset_session()`". After this plan the block calls it through one more function. The sentence stays true and the plan doesn't edit that file.

#### The five open points, closed (locked under Decisions)

- **Floor.** Set only at the session reset, to the reset's own `now`. Not the next open: there is no helper for it (R3), and it isn't needed, because the consumer's market gate already skips a print stamped inside the halt (`main.py:6658`). Not set at process start: the capture-boundary gate already drops everything stamped before the start (`main.py:6662-6666`). A reset with no floor (the roll path) clears it. The repair's read starts at `_current_gc_session_open(now)`, the window the startup seed reads, and not at the floor.
- **Floor and acceptance.** A print before the floor returns before the acceptance feed. On the live path the order can't be observed: only pre-floor prints have arrived, so the bins are empty, `_settled_value_area` is `(None, None)` (`tracker.py:327-328`), and the minute they close ends no run (`acceptance.py:140-145`, `:129`). A test could separate the two orders only by putting a pre-floor and a post-floor print in the same minute, which needs a post-floor print stamped inside the halt, and the market gate never hands one over. So the order is stated and carries no test of its own.
- **Developing slices.** Left out. They evict after 120 minutes (`tracker.py:482-494`), so a loss leaves them within two hours without a repair, and the brief defines "it" as the stored row and the live profile, which are one histogram. A rebuild would need a second aggregate grouped by 30-minute slice and its own tail accounting. Goes under OPEN, because the developing levels reach construction's stops (`config.py:41-45`).
- **Stored row.** The reset stores the row as it does now. Two later passes re-derive the closed session from the tape and overwrite the row only when the tape holds strictly more: pass A one cycle after the reset (the close burst, and Friday's row), pass B at the first completed comparison of the next session (a late bridge, Q2). The record of the closed session is in memory. **Ruled out: the stateless form** (at each start, re-derive the newest stored row). It survives a restart, but its first run after the deploy rewrites one row per product that is already in the table (S11: the three dated 2026-10-02), which the brief's anti-goal reserves. It goes under OPEN with what it touches. What the in-memory form costs: a restart between the reset and pass B on a late-bridge day leaves that row short, and the deliverable 3 script shows it.
- **Roll.** The roll path is not edited. Its `reset_session(clear_developing=True)` clears the floor, disarms the cut and empties the tail through the same method. A pending closed-session record whose instrument is not the cycle's instrument is dropped.
- **Reset-side logic moves into the module** (S4): one method stores the row, resets the tracker with the floor, and registers the closed session, and `reset_delta_session` calls it where its nine lines stand now. Ruled out: leaving the block in `main.py` and editing three spots in it, because then "the reset passes the floor" is a line no test can fail on.
- **Cash-session cost.** Not measurable in this run (hold window). It is not a premise the bound rests on: a slow read delays the next cycle and is cut off by `PG_COMMAND_TIMEOUT_S` at 30 s (`core/database.py:48`, `:78`). It goes under OPEN with the query, to be run inside a cash session before the go.

#### Ruled out in pass 6

- A timeout of its own on the repair's read: every statement on the pool already has one (`core/database.py:72-79`).
- A guard that refuses a cycle when the floor is not the session in force (the last line of pass 4's design list): a missed reset gives `tape_not_ahead` on its own, because the tracker then holds two sessions and the tape window holds one.
- A `--with-tape` option on the deliverable 3 script and a column for the bars' source mix: neither is needed to tell a complete row from a short one, and the first scans `public.trades`.
- Returning a result object from each cycle: the loop has no use for it. The repairer keeps cumulative counters, because a gauge is sampled about every 42 s (P3) and a per-cycle value can be missed where a counter can't.
- Never resetting the acceptance run at a swap, and always resetting it: S10.

### Pass 7 (second leg, 14:55Z to 15:10Z): the last reads before the plan sections

All `file:line` are at `a0f5cc35` (Bash answered `git rev-parse HEAD` with it at 15:07:52Z and PowerShell at 14:59:58Z).

- S14. Measured 14:59:58Z, in-memory `sqlite+aiosqlite`, rows inserted through `TradeModel.__table__.insert()`: the grouped read `select price, side, sum(volume), min(ts) ... where instrument = ? and source in ('live', 'backfill_vp') and ts >= ? and ts < ? group by price, side` returns `price` as a float, `side` as an int, the sum as an int, and `min(ts)` as a naive datetime holding the UTC wall time (`datetime(2026, 6, 15, 12, 0)` for a row stored at 12:00:00Z; coerced to UTC it is 0.0 s from the stored stamp). A row with another `source` is left out. So the reader coerces `min(ts)` the way `backfill/seeder.py:45-48` (`_coerce_utc`) does, and a test can compare `first_ts` with the stamp it inserted.
- S15. Measured 15:04:25Z, `public.minute_bars` only: the bars' total is the same over the window note M3 used and over the window the completeness script uses. GCZ6, row dated 2026-10-01: 121,742 over `[09-30 21:00Z, 10-01 21:00Z)` and 121,742 over `[09-30 22:00Z, 10-01 22:00Z)`, 1,377 bar minutes, stored total 121,724, ratio 0.99985. NQZ6, row dated 2026-10-02: 572,202 over both windows, 1,366 bar minutes, stored total 299,939, ratio 0.5242. So check C7's two verdicts hold under the script's own window.
- S16. A gauge key is split at its first dot into `component` and `metric_name` (`monitoring/registry.py:101-107`), and a gauge is written at every flush until it is overwritten (`:76-97`). So `volume_profile.repair_read_ms` is stored with `component = 'volume_profile'` and `metric_name = 'repair_read_ms'`.
- S17. `publish_sync` creates one task per event (`core/event_bus.py:94-96`), and `publish` calls a plain-function subscriber directly in that task's first step (`:70-73`). So one zero yield after the last trade delivers every event published before it, however many there are. The existing acceptance test waits with a literal 0.02 s sleep and coroutine collectors (`tests/test_value_area_acceptance.py:312-329`); an added line can't do that, because `scripts/test_hygiene.py` refuses a nonzero literal sleep.
- S18. Tests written since 2026-09-02 that open an in-memory SQLite engine carry the medium size: `tests/signals/test_reemission_repository.py:13` (`pytestmark = pytest.mark.medium`) and `tests/test_session_references.py:224`. Sizes and budgets: `tests/conftest.py:9-15`. One file registers the JSONB shim, `tests/test_volume_profile_repo.py:24-27`; there is no shared copy under `tests/fakes/`.
- S19. `active_symbol` is the contract symbol without the exchange (`main.py:2627`), it is rebound at a roll (`:2858`, `:2925`), and it is the key the seeder reads the tape by (`backfill/seeder.py:809-820`, `:771`) and the key the stored row carries (`main.py:4776`). The recorder exists only when `settings.recorder_enabled` is true and its connect succeeded (`main.py:1985-1995`, `:6481-6486`), and the consumer's capture-boundary gate reads the same object (`:6664`).
- S20. Baseline, 15:09:22Z at `a0f5cc35`: `PYTHONPATH=src python -m pytest tests/test_main_snapshot_scheduling.py -q -p no:cacheprovider` prints `47 passed`. It is the one existing test file that imports `booksmart.main` helpers next to the reset job.
- S21. **A silent drop of the acceptance run mid-session already has a downstream handling, and a repair swap joins it.** `episodes/runner.py:275-280` says a rebin drops the run and nothing calls the runner, which "leaves an orphan the deadline resolves as EXPIRED, or the next run's start resolves as INVALIDATED". The mechanics: `episodes/detectors/break_accept.py:54` (deadline 1,800 s), `:201-209` (a candidate past its deadline closes `EXPIRED`), `:110-117` (a `STARTED` while a candidate is open closes it `INVALIDATED`), `:97-104` (a `REJECTED` closes it `INVALIDATED` with the run's counts). A swap that moves the value area drops the run the same way, so the ledger row for that excursion reads `EXPIRED` or `INVALIDATED` without the run's counts. **This replaces the last clause of S13**: the plan does edit `episodes/runner.py`, one sentence at `:275-276`, because "One route is deliberately not covered" stops being true when the swap exists.
- S22. No test reads the reset block out of `main.py`'s source: Grep for `volume_profile\.reset_session|volume_profile_repo\.save|reset_delta_session|set_prior_day\(snap` over `tests` returns one docstring line (`tests/episodes/test_episode_runner.py:1539`). Thirteen test files do read `main.py`; none of them names the reset job.

#### Changed in pass 7, against pass 6

- A failed read no longer keeps the old cut. Every cycle ends by arming a new cut, whatever its read did, so the bound of deliverable 1 needs only the second cycle's read to succeed.
- The counter is `repair_failures` and counts a failed tape read or a failed row write; pass 6 called it `repair_read_failures`.
- A top-up never raises into the cycle. A row write that fails every time would otherwise stop the live comparison in every cycle until the next close.
- The session floor tests and the tape tests are two files, so the tape tests' red (an import that fails at collection) doesn't take the floor tests with it. Check C1 names four files.
- Check C9 compares the stored row with the `live` tape. The coverage audit can add `backfill_vp` rows for a closed session hours later, and a check against both sources would then fail on a row that was whole when it was written.
- The repair task starts only where the process has its recorder (S19).

### Pass 8 (third leg, from 16:13Z): the table re-checked, and what the third leg changed

All `file:line` are at `15c92271`; `git diff --stat 09f881f2 HEAD -- src tests scripts` printed nothing there.

- T1. Process starts, read off the recorder's cumulative counter, 16:33:00Z: `select instrument, time, prev, value from (select ..., lag(value) over (partition by instrument order by time) as prev from public.system_metrics where component = 'recorder' and metric_name = 'rows_written' and time >= '2026-09-21' and time < '2026-10-05') s where value < prev`. 45 falls. By day, in UTC: 09-22 11:38, 11:42 to 11:43, and 20:22 (GC only); 09-23 08:25 to 08:26 and 09:49; 09-25 16:36 to 16:37; 09-27 05:27 and 05:38; 09-28 07:06, 07:09 (GC only), 07:51 to 07:52, and 08:53 to 08:54; 09-30 07:50 to 07:51 and 07:59 (ES only); 10-04 05:30, 09:49 to 09:50, and 11:38 to 11:39. A second read, 16:25:54Z, of the same counter by hour across the 2026-09-24 close: it rises in every hour on all three products (ES 16,654,918 at 21:00Z and 18,713,768 at 22:00Z, then 19,595,313 by 05:59Z). So no process started after 09-23 09:49Z and before 09-25 16:36Z, and premise A9 as the second leg wrote it was wrong.
- T2. Check C7 under the script's own window, 16:20:29Z. `public.minute_bars` columns (16:19:56Z): `timestamp, instrument, exchange, open, high, low, close, volume, bid_volume, ask_volume, num_trades, source, created_at`. The stored rows dated 2026-10-01 and 2026-10-02 joined to `sum(minute_bars.volume)` over the 24 hours that end at 22:00Z on the row's date, as `date, instrument, row total, bars, bar minutes, ratio`:

  ```
  2026-10-01|ESZ6|2077110|2119801|1366|0.9799
  2026-10-01|GCZ6|121724|121742|1377|0.9999
  2026-10-01|NQZ6|560688|785754|1366|0.7136
  2026-10-02|ESZ6|1596267|1757961|1366|0.9080
  2026-10-02|GCZ6|138283|155607|1380|0.8887
  2026-10-02|NQZ6|299939|572202|1366|0.5242
  ```
- T3. The catch-up of a missed reset, `main.py:4268-4280`, calls `reset_delta_session(close_time=scheduled_run_time, ...)`. The job takes that as `now` (`:4754-4756`) and returns unless `now.hour` is the close hour (`:4757-4760`). A process that starts inside the halt has no seeded profile (`backfill/seeder.py:68-73`), so its catch-up snapshot is `None` and it stores nothing today.
- T4. `snapshot()` (`tracker.py:393-414`) calls `analytics.compute_poc(self._bins)`, `analytics.compute_value_area(self._bins, self._config.value_area_pct)` and `self._price_buckets()`, and reads `self._session_high` and `self._session_low`. `_price_buckets()` (`:295-317`) has two callers, `get_state` (`:388`) and `snapshot` (`:403`). That is the whole of what the prefactor of phase 3 has to parametrize.
- T5. Test clocks, 16:35:37Z, `PYTHONPATH=src python -c` calling `booksmart.backfill.seeder._current_gc_session_open` with no product set up (`product GC`): Monday 2026-06-15 12:00Z gives 2026-06-14 22:00Z; 20:59:59Z gives the same; 21:01:05Z and 21:30Z give `None`; 22:02Z gives 2026-06-15 22:00Z; Saturday 2026-06-13 12:00Z gives `None`. `tests/test_replay_seeder.py` sets no product either (Grep for `get_active`, `monkeypatch` and `is_open` in it: no relevant line).
- T6. `set_bin_size` has one live caller, `indicators/liquidity/heatmap.py:401`, the heatmap's regrouping. `settings.recorder_enabled` defaults to `True` (`config.py:461`).
- T7. Vale at the start of the third leg, `python scripts/vale_changed.py --base cc55758f tasks/vp-profile-repair-2026-10-05.md`: 13 alerts. Six serial commas, five number ranges written with "from" and "to", and two headings (pass 1 and "Still open").
- T8. Vale at the end of the third leg, the same command: 23 alerts at 16:58:12Z with every plan section on disk, and none at 17:04:07Z (`vale_changed: 0 on changed lines, 0 suppressed as pre-existing, across 1 file(s)`, exit 0). In the first and second legs' notes the fixes changed wording and no finding: a serial comma in N9, the range wording in P2, P12, and T1, and the headings of pass 1 and of the 14:20Z list. Two headings that said the Decisions section was not written now say they were written before it existed.

#### Changed by the third leg against pass 6 and pass 7

- **The floor is also raised at a swap, to the swap's cut.** Pass 6 said the floor is set only at the reset. The reason is premise D3: the stream is not always in order. The tape already supplied everything below the cut to the swap, so a second delivery of that span, which the recorder and the consumer both receive, would otherwise be counted on top of it. Nothing lowers a total, so the excess would last until the reset and reach the stored row. With the floor at the cut, the profile below the cut is the tape's alone and can't exceed it. For a stream in order the raise changes nothing (premise D2). A print stamped below the cut that arrives late for the first time is dropped by the tracker, stored by the recorder, and brought in by a later cycle.
- **A refused swap leaves the floor where it is.** When the tape doesn't hold more, the tracker keeps its own count below the cut, so it must go on taking prints stamped below it.
- **The top-up compares the tape with the row in the table, not with a total kept in memory.** The repair module reads the row's total, high and low by its key before it decides. An overwrite then can't lower a total whoever wrote the row.
- **A close registers a closed-session record only when it took a snapshot.** A catch-up run in a process that started inside the halt has none (T3), so it registers nothing and the row the old image stored is not rewritten. This is what keeps the anti-goal on rows already in the table true for a deploy inside the halt.
- **The order of the floor check and the acceptance feed carries a test** (premise F3, as superseded).
- **Check C8 reads `repair_failures`, which every cycle writes.** `repair_read_ms` is written only by a live comparison, so a start in a shut market has none for hours.

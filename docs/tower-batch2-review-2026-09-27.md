# Tower landing batch 2 review (U07 to U17), 2026-09-27

```
STATUS: complete
LAST UPDATED: 2026-09-27T09:42:24Z
TOOLS: PowerShell live (git rev-parse printed fd70f5295d9d75f2aed67802959ec8fc4817ae7d in both worktrees); Bash not used
RANGE: 790c68be..fd70f529 (booksmart-tower, tower/integration). Citations are at fd70f529. Mutants applied in booksmart-tower-u17 at the same sha.
DONE: mutants on U07/U11/U12/U13/U15 (46 applied, 44 killed, 2 survived); U17 page, history domains U09/U10/U14/U16, U08 removal, U09 conflict reviewed
NEXT: none (caller adjudicates F1 to F7)
```

VERDICT: MERGE AFTER FIXES. The backend alert and ledger paths (U11, U12, U13, U15) and the U07 redirects hold under 46 applied mutants. F1 (the RANGE truncation line can't fire; measured) and the two small U17 fixes F2 and F3 are frontend-only and should land before MONITOR's range view is relied on. F4 to F7 are minor.

## Applied mutants (each applied, run, reverted; `git status --short --untracked-files=no` empty after each)

Harness: a scratch script replaces one literal (refusing unless it matches exactly once), runs pytest with `PYTHONPATH=src` from the u17 worktree root, prints the FAILED lines, and reverts with `git checkout -- <file>`.

Tests for U13/U15: `tests/test_monitoring_alert_write.py tests/test_monitoring_alert_publish.py tests/test_monitoring.py` plus, for the B set, the four websocket files. Tests for U11: `tests/episodes/test_episode_runner.py` and the four websocket files. Tests for U12: `tests/test_monitoring_alerts_table.py tests/test_core_postgres_migration.py tests/test_monitoring_alert_write.py`. Tests for U07: `tests/integration/test_edge_routes.py` (baseline 10 passed, none skipped; throwaway caddy container, none left behind per `docker ps -a --filter name=tower-edge`).

| Id | Unit | Mutant (at the seam) | Result | Killed by |
|---|---|---|---|---|
| A1 | U13 | row queued after the Telegram send | killed | test_a_failed_send_still_leaves_its_row |
| A2b | U13 | row and frame carry the rendered Telegram text | killed | test_the_row_keeps_the_alert_text_not_the_rendered_message |
| A3 | U13 | `_record_alert` catches only KeyError | killed | test_a_failing_write_is_logged_and_the_alert_still_goes_out |
| A4 | U13 | row instrument from the process global | killed | 4 row-field tests |
| A5 | U13 | threshold row names the metric key, not the rule id | killed | test_a_threshold_alert_records_its_rule_reading_and_cycle_time |
| A6 | U13 | threshold row stamped with the wall clock | killed | same |
| A7 | U13 | indicator-reset row value 0.0, not NULL | killed | test_an_indicator_reset_records_no_reading |
| A8 | U13 | reconnect row value = lifetime total, not the 30-min window count | **SURVIVED** | none (121 passed) |
| A9 | U13 | no-writer guard removed | killed | test_without_a_writer_the_alert_goes_out_and_nothing_is_logged |
| A10 | U13 | recorder `_TABLES` forgets monitoring_alerts | killed | test_the_recorder_writes_the_row_to_monitoring_alerts |
| A11 | U13 | every row WARNING | killed | test_an_indicator_reset_records_no_reading |
| B1 | U15 | publish after the send | killed | test_a_failed_send_still_publishes_the_alert, test_a_held_send_does_not_hold_the_alert_back |
| B2 | U15 | no publish | killed | 3 publish tests |
| B3 | U15 | published object differs from the queued row | killed | test_the_published_alert_is_the_queued_row |
| B4 | U15 | `_publish_alert` without its None-bus guard | killed | 24 tests (the AttributeError escapes into the threshold path and stops the send) |
| B5 | U15 | server does not subscribe MonitoringAlertFired | killed | test_published_monitoring_alerts_replay_in_order_on_reconnect |
| B6 | U15 | no MONITORING_ALERT replay ring | killed | same |
| B7 | U15 | MONITORING_ALERT not a valid topic | killed | test_monitoring_alert_topic_is_registered |
| B8 | U15 | serializer drops `value` | killed | 2 test_new_events tests + contract[MONITORING_ALERT] |
| B9 | U15 | main.py builds MonitoringService without `event_bus` | killed | test_main_hands_the_services_bus_to_the_monitoring_service |
| C1 | U11 | publish first in the flush | killed | test_a_refused_ledger_frame_costs_neither_the_gate_row_nor_the_arm |
| C2 | U11 | publish only an emitting decision | killed | 3 runner tests |
| C3 | U11 | no publish | killed | 4 runner tests |
| C4 | U11 | freshness window as half-life | killed | test_the_published_half_life_is_the_ledger_s_own |
| C5 | U11 | runner's instrument, not the ledger's | killed | test_the_published_instrument_follows_the_ledger_not_the_runner |
| C6 | U11 | server does not subscribe GateDecisionLogged | killed | test_published_gate_decisions_replay_in_order_on_reconnect |
| C7 | U11 | no LEDGER replay ring | killed | same |
| C8 | U11 | LEDGER not a valid topic | killed | test_ledger_topic_is_registered |
| C9 | U11 | serializer half-life from the freshness window | killed | 2 test_new_events LEDGER tests |
| C10 | U11 | serializer `ts` = wall clock | killed | same |
| D1 | U12 | `value` NOT NULL in 0048 | killed | test_the_migration_ships_the_seven_alert_columns, model-match test |
| D2 | U12 | `instrument` nullable | killed | same |
| D3 | U12 | `value` NUMERIC | killed | same |
| D4 | U12 | `ix_monitoring_alerts_lookup` removed from 0048 | **SURVIVED** | none (19 passed); only U12's deploy-gate `pg_indexes` query would see it |
| D5 | U12 | downgrade a no-op | killed | test_the_downgrade_drops_the_table |
| D6 | U12 | `down_revision` 0046 | killed | test_the_migration_revises_0047 + the one-head test |
| D7 | U12 | `at` TIMESTAMP without time zone | killed | column test, model-match test |
| D8 | U12 | model `value` nullable=False | killed | model-match test |
| E1 | U07 | the two `redir` lines swapped (catch-all first) | killed | test_intel_routes_redirect_to_tower[/nq/intel/specialists], [/gc/intel/specialists/] |
| E2 | U07 | specialists regex without `/?` | killed | [/gc/intel/specialists/] |
| E3 | U07 | 302 instead of 308 | killed | all four redirect cases |
| E4 | U07 | catch-all matches bare `/xx/intel` only | killed | [/es/intel/briefs] |
| E5 | U07 | target hard-coded to `gc` | killed | es and nq cases |
| E6 | U07 | specialists target `/case` | killed | both specialists cases |
| E7 | U07 | catch-all regex widened to `^/(gc|es|nq)/` (swallows /chart) | killed | test_each_route_serves_its_own_app[/gc/chart-terminal] |

## Findings (ranked by cost if shipped)

Labels: **measured** = a command was run and its output is quoted; **mechanism** = read from the code at fd70f529, not executed.

| # | Sev | Unit | Where (fd70f529) | Finding |
|---|---|---|---|---|
| F1 | major | U17 | `frontend/apps/tower/src/monitor/useMonitorAlerts.ts:67`; `src/booksmart/websocket/history_api.py:1173-1195`, `:1298` | RANGE truncation line can never fire in the case it exists for |
| F2 | minor | U17 | `frontend/apps/tower/src/monitor/components.ts:105-110`, `:172`; `frontend/packages/kit/src/services/mock/history.ts:197` | Options row can never read `up` in production |
| F3 | minor | U17 | `frontend/apps/tower/src/monitor/alerts.ts:76-78` | Two database-wide rules are not treated as shared, so one event shows as three rows |
| F4 | minor | U17 | `frontend/apps/tower/src/monitor/useComponentReadings.ts:56-69`, `:77-78` | 27 parallel requests on one serial connection, each on a 15 s timeout; one tail timeout blanks the table (cost not measured) |
| F5 | minor | U13 | `tests/test_monitoring_alert_write.py:129-143`; `src/booksmart/monitoring/service.py:1380` | Surviving mutant A8: the reconnect row's value is unpinned |
| F6 | minor | U12 | `alembic/versions/0048_monitoring_alerts.py:40` | Surviving mutant D4: the lookup index is pinned only by the deploy gate |
| F7 | minor | pre-existing, reached by U17 | `src/booksmart/websocket/history_api.py:1599-1601` | A database error answers an empty page, so MONITOR reads "no alerts stored" during the outage it should show |

### F1 (major). The RANGE truncation line can't fire, so older alerts vanish without a warning

`useMonitorAlerts.ts:67` sets `truncated` only when a product's reply holds `>= 1000` rows. But every `get_history` reply goes through `_apply_byte_budget` (`history_api.py:1298`), which drops the OLDEST rows once the page passes 240 KiB (`:95`, `:1173-1195`). A 1,000-row alert page is over that budget whenever the messages are the long templates. **Measured** with a scratch script that builds 1,000 rows per rule from `_THRESHOLDS` and calls `_apply_byte_budget` (u17 worktree, `PYTHONPATH=src`):

```
db.tape_stalled: msg_len=196 kept=720/1000
db.tape_dark_against_peers: msg_len=235 kept=628/1000
bridge.feed_age_seconds: msg_len=172 kept=756/1000
recorder.write_errors: msg_len=176 kept=751/1000
recorder.ingest_loss_rows: msg_len=262 kept=589/1000
bridge.feed_age_seconds.warning: msg_len=109 kept=913/1000
median msg len 109
```

So a range holding more than roughly 600 to 920 of one product's alerts comes back short, `rowCount < 1000`, `truncated` stays false, and `AlertsPanel.tsx:104-106` draws no partial-range line. The chart (`countByDay` over `since..before`) then shows the oldest days as zero or undercounted, and the table omits them, with nothing on screen to say so. Nothing tests the line: a grep for `truncat` under `frontend/apps/tower/src/monitor` finds only the two source files, no test.

The plan is what's wrong here: brief item 7 says "shows SPECS's truncation line when any product's reply is full", and U17 did exactly that. SPECS itself doesn't rely on "full": its `pageRange` (`apps/tower/src/case/specialists/useSpecialistCycles.ts:93-114`) pages with `before` = oldest row until an empty page, which is the end-of-history signal the byte-budget comment at `history_api.py:92-94` names.

Fix: in RANGE, page each product the way `pageRange` does (older `before` until an empty page, a page cap, and `truncated` when the cap is hit), and add a test in which a reply shorter than the limit is followed by a non-empty older page.

### F2 (minor). The Options row reads `no reading` whenever GC's options feed is healthy

Only `NatsOptionsFeed` implements `current_options_status` (`src/booksmart/options/feeds/nats_options_feed.py:507`; a grep for `current_options_status` across `src/booksmart` finds only that file and `monitoring/service.py:799-803`). `_collect_options_metric` returns early for any other feed (`service.py:797-801`), so ES and NQ, which use the CBOE provider, never write `options.connected`. That fact is already on record at `tasks/monitoring-criticals-2026-08-31.md:92-95` ("only GC exports the `options.connected` metric; the CBOE feed behind ES and NQ never can").

`worst()` ranks `none` (3) ahead of a fresh `ok` (4) (`components.ts:105-110`), so with GC up the row's state is `no reading` and its reading is `up / — / —`, for as long as the stack runs (**mechanism**). A GC outage still shows, because `critical` outranks `none`, so no fault is hidden. The row just can never show a healthy state. The mock serves `options.connected` for all three products (`packages/kit/src/services/mock/history.ts:197`, built per product at `:872-879`), and `components.test.ts:13` seeds it for all three, so neither the unit tests nor the headless run can see this. It also costs two guaranteed-empty `system_metrics` queries every 30 s (see F4).

Fix: read the Options row only for products whose options feed exports the metric (GC today), or render a per-product `n/a` that ranks as neutral for this row. Make the mock serve `options.connected` for GC only.

### F3 (minor). `db.pgdata_growth_gb_per_day` and `db.hypertable_size.heatmap_columns` aren't treated as shared

`isSharedRule` (`alerts.ts:76-78`) collapses `bridge.*` and `db.pgdata_days_to_full`, the list brief item 8 gave. But `MonitoringService.__init__` adds two more rules that measure the one shared database (`service.py:430-456`): `db.pgdata_growth_gb_per_day` and `db.hypertable_size.heatmap_columns`. Every product computes them against the same Postgres and fires its own copy (**mechanism**), so one event shows as three rows labelled GC, ES and NQ, and the per-day chart counts it three times. The brief's list is incomplete; the code follows the brief. Fix: add both rule ids to `isSharedRule`, plus one test that three copies within 90 s collapse.

### F4 (minor, cost not measured). The Components poll

Each cycle `useComponentReadings` sends 9 metrics x 3 roots = 27 `get_history` requests at once (`:56-69`). The server handles one connection's messages one after another (`src/booksmart/websocket/server.py:609-610`, `async for message ... await self._handle_client_message`). The client times each request out at 15 s from send (`packages/kit/src/services/ws/rpc.ts:9`), and a single rejection fails the whole `Promise.all`, which replaces the table with the error state (`:77-78`). Each request is also two queries, because the D-H2 boundary re-query runs whenever `len(rows) == limit` (`history_api.py:1590-1598`), which is every request that finds a row with limit 1 or 2. The two F2 queries find no row. `system_metrics` is recorded at about 22.2M compressed rows plus 3M in the heap over 91 daily chunks (`tasks/tower-autodesk-2026-09-23/data-and-references.md:111`). Its `compress_segmentby` is `component, metric_name` (`alembic/versions/0002_add_system_metrics.py:47`), so a missing (ES, options) series still decompresses the `options.connected` segment of every chunk.

This is the same shape SPECS's comment records as the cold-open incident's cause (`useSpecialistCycles.ts:173-175`: "parallel requests share one queue but race one timeout each"). **Not measured.** The refuting query is one `EXPLAIN ANALYZE` of `SELECT ... FROM system_metrics WHERE time < now() AND instrument='ES' AND component='options' AND metric_name='connected' ORDER BY time DESC LIMIT 1`. I didn't run it, because this review was told not to touch a running container. If that query is well under a second, drop this finding. If it isn't, fix F2 first (it removes the two worst queries), then issue the requests one after another or batch them.

### F5 (minor). Surviving mutant A8: the reconnect row's `value` is unpinned

The reconnect alert records `value=float(len(self._reconnect_window))` (`service.py:1380`). Replacing that with the lifetime counter `float(self._feed_reconnects)` passed all 121 tests (**measured**, A8 above). `test_a_reconnect_storm_records_the_window_count` (`tests/test_monitoring_alert_write.py:129-143`) records exactly two reconnects, so the window count and the lifetime total are both 2 and the test can't tell them apart. The Telegram text still uses the window count, so only the stored `value`, and MONITOR's Value column, would be wrong. Fix: record one reconnect more than 30 minutes before the two in the test, so the lifetime total is 3 and the window count is 2.

### F6 (minor). Surviving mutant D4: `ix_monitoring_alerts_lookup` is pinned only at deploy

Deleting the `CREATE INDEX` from 0048 (`alembic/versions/0048_monitoring_alerts.py:40`) passed the 19 tests of the U12 set (**measured**, D4). `shipped_columns`/`model_columns` see columns and `reverses` sees the dropped table, but nothing reads indexes. The U12 brief's deploy gate queries `pg_indexes`, so the gap is caught before the page depends on it, but only after the image is built. Taste-adjacent: accept the deploy gate, or add an index reader to `episodes/ddl_reader.py` and one assert.

### F7 (minor, pre-existing callee). A database error reads as "no alerts"

`_load_rows` catches every exception, logs it, and returns `[]` (`history_api.py:1599-1601`), so `get_history` answers a normal empty page. MONITOR then shows `no alerts stored` or `no alerts in this range` (`AlertsPanel.tsx:97-101`) and every Components row shows `no reading`. That is exactly the "a failure must not read as no alerts" case in brief item 11, and a Postgres outage is when an operator opens this page. The swallow predates the range and every domain shares it, so it isn't U17's defect. Fix, if wanted: let `monitoring_alerts` and `system_metrics` re-raise so the client gets an error reply and paints the error state.

## Refuted suspicions (checked, fine)

- **`_publish_alert` has no try/except** (`service.py`, `_publish_alert`). `EventBus.publish_sync` (`core/event_bus.py:88-98`) only schedules the handlers and catches the no-loop `RuntimeError`, so a real bus can't raise into the alert path. B4 shows the one way it could, a `None` bus, and that guard exists and is pinned.
- **The U11 publish could cost the gate row or the arm.** The publish is the last call in the per-side try (`episodes/runner.py:776-778`); C1 (publish moved first) is killed by the hostile-bus test.
- **The LIVE merge key could double an alert.** Both the frame (`_serialize_datetime`, `serializers.py:84-88`) and the history row (`_iso`, `history_api.py:114-115`) are `isoformat()` of the same `at`, and `parseAlert` turns either into the same epoch.
- **INFO might not reach Telegram** (brief item 8 asked). `broadcast_monitoring` sends everything that isn't CRITICAL to the monitoring topic (`telegram/bot.py:685-688`), so `topic 1` for INFO is right.
- **U09 cherry-pick conflict in `mock/history.ts`.** `git show 7f5761c4` adds `MECH_ACTIVATIONS` above an unchanged `FLOW_AGREEMENTS` line that still carries `'STALE_CLOCK'` (as does 790c68be). Both are kept and there's no duplicate.
- **U09 `digest_text` against the byte budget.** SPECS asks 50 mech rows in LIVE and pages RANGE until an empty page (`useSpecialistCycles.ts:63`, `:93-114`), so a trimmed page loses nothing there.
- **U08 left a route uncovered.** The terminal dropped `/:product/intel` and `/:product/intel/specialists` only (`bb8373bc` diff of `sections.ts` and `DetailRoute.tsx`). The Caddy pair covers both plus any sub-path for `gc|es|nq`, which are the only products in `packages/kit/src/products/registry.ts:7-11`. `git grep -i intel fd70f529 -- frontend/src` finds only `router.test.tsx` and two "Intel Iris Xe" GPU comments, so no `features/intel` reference survives.
- **The mock's `instrument` branch** (`MockDataSource.ts`, `productOfRoot`). It reroutes only on an exact `root_symbol`; a contract code or no `instrument` falls back to the connection's product, as before.
- **History domains U10, U14 and U16.** `monitoring_alerts` and `system_metrics` key `product` exactly, and `ledger_gate_decisions` keys on the root prefix (`history_api.py:1457-1469`). The limit is clamped to the 1,000 cap (`:1248`). `system_metrics` refuses a request without both params before any read (`:1259-1266`). The rows come back ascending (`:1602`). The three test files assert through the reply rows and the contract file. `ws_contract.json`'s new keys match the serializers and normalizers, and `test_frontend_contract.py` builds an instance for each new domain and event.
- **Taste, not a finding.** The Components table judges the current reading without the service's market-hours filter, `_options_seen_connected` gate or sustain (`service.py:610-626`, `:1213`), so during a weekend or maintenance window it can show `disconnected` for a condition the service deliberately doesn't alert on. It reports the reading, which is what brief item 10 asked for.

## Worktree hygiene

`git -C booksmart-tower-u17 status --short` at the end lists only the untracked `tasks/tower-plan/U17-*` outputs, with no modified tracked file. `docker ps -a --filter name=tower-edge` lists nothing. No file in `booksmart-tower` or the main tree was edited apart from this report.
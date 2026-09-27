# U17 report, the MONITOR page

## STATUS

- STATUS: done, including the follow-up that closes OPEN 1 and 2; every gate green
- LAST UPDATED: 2026-09-27
- DONE:
  - `fdb986f6` test(tower): pin the MONITOR page before it exists (red)
  - `2c995d57` feat(tower): add the MONITOR page for both desks (green)
  - `f2a7b279` test(tower): pin the recorder rise and range polling (follow-up red)
  - `fd70f529` fix(tower): judge the recorder on a rise and poll always (follow-up green)
  - Base da0b1d884f71c3035b7548b40b10caf0029e8437 confirmed by `git rev-parse HEAD` in
    PowerShell; the Bash tool fails here with `ENAMETOOLONG` on every call.
- NEXT: nothing for the implementer; the caller runs the full suites and reviews `da0b1d88..fd70f529`
- OPEN: see the OPEN section below

## Gates at fd70f529 (run from `frontend/`)

| Gate | Base | At 2c995d57 | At fd70f529 |
|---|---|---|---|
| `node node_modules/typescript/bin/tsc -b` | exit 0 | exit 0 | exit 0 |
| `vitest run --project tower` | 24 files, 230 tests (corrected by the coordinator from 25: the red run's 28 total less its 4 new files, and the batch 2 runs' 24) | 28 files, 274 passed | 28 files, 282 passed |
| `vitest run packages/kit/src/services` | 13 files, 188 tests | 13 files, 190 passed | 13 files, 190 passed |
| eslint `.` | 8 errors | same 8 lines | same 8 lines (compared line by line), none in U17 files |
| `node scripts/run-knip.mjs` | `U17-knip-base.txt` | identical but for PowerShell's echo lines | identical but for PowerShell's echo lines |
| `node scripts/headless-tower.mjs` | passed=85 failed=0 console-errors=0 | passed=92 failed=0 | passed=92 failed=0 console-errors=0 |
| font-size grep over `frontend/apps` | no match | no match | no match |

Outputs at 2c995d57: `U17-green-run.txt`, `U17-eslint-green.txt`, `U17-knip-green.txt`,
`U17-headless-green.txt`. At fd70f529: `U17-fix-green-run.txt`, `U17-fix-green-kit.txt`,
`U17-fix-eslint.txt`, `U17-fix-knip.txt`, `U17-fix-headless.txt`. The pre-commit hook passed on
all four commits.
New tests: 52 in tower (TowerApp 3, alerts 14, components 23, format 6, MonitorPage 6) and 2 in
kit (`MockDataSource.test.ts`). The follow-up added 8: five in `components.test.ts` (rising,
unchanged, fall, stale newest, newest count shown) and three in `MonitorPage.test.tsx` (the
request limits, `rising` through the page, a second round of 27 requests 30 s into a RANGE). It
also renamed the existing single-reading test; its assert is unchanged.

## Follow-up (the coordinator's ruling on OPEN 1 and 2)

Red run at f2a7b279 (`U17-fix-red-run.txt`), `vitest run --project tower apps/tower/src/monitor`:
`Tests 6 failed | 43 passed (49)`; `tsc -b` exit 0.

```
× recorder rule > calls a count that rose since the reading before critical   (got neutral no line)
× recorder rule > calls an unchanged count ok                                  (got neutral no line)
× recorder rule > calls a fall ok, since a process restart resets the count    (got neutral no line)
× MonitorPage components > asks two readings of the recorder count ...
    expected [ 'recorder.ingest_loss_rows=1', ... ] to deeply equal [ 'recorder.ingest_loss_rows=2', ... ]
× MonitorPage components > calls a recorder count that rose ... rising
    expected 'no reading' to be 'rising'   (GC neutral, ES and NQ missing: missing outranks neutral)
× MonitorPage components > reads the components again every 30 s in a RANGE ...
    expected [...] to have a length of 54 but got 27
```

The stale-newest and newest-count tests passed on the red tree, as they should: both behaviours
were already right and the tests pin that they stay so.

What changed in `fd70f529`:
- `components.ts`: `Reading` carries an optional `previous`; a `Judge` takes it. The rule is the
  one constant `recorderRise` with a one-line pointer to `service.py`'s
  `recorder.ingest_loss_rows` rule: no previous gives neutral `no line`, a rise gives critical
  `rising`, otherwise ok. `readingsNeeded(metric)` returns 2 for that metric and 1 for the rest.
  `RECORDER_NOTE` now says the row compares the two newest readings and that a fall is a restart.
  Staleness is still judged on the newest reading's ts.
- `useComponentReadings.ts`: asks `limit: readingsNeeded(metric)`, sorts the reply's rows by ts
  and keeps the newest with the value before it. The `live` parameter is gone; the 30 s interval
  now lives in the fetch effect (the idiom of `useMonitorAlerts`) as `REFRESH_MS`, so it runs in
  LIVE and in a RANGE, and moving between them still never reloads the table.
- `MonitorPage.tsx`: the caller drops the mode argument.

Mock and headless checks:
- The kit mock serves two rows for `limit: 2`: `getMockHistory` filters to the named series
  and keeps the newest `limit` rows ascending (`packages/kit/src/services/mock/history.ts:959-967`),
  from a series of 240 cycles 30 s apart. Label: mechanism, read from the code; the mock's series
  was not changed. Its recorder values are drawn between 0 and 0 (`history.ts:198`), so the two
  rows are equal (ok), and under the mock every reading is stale anyway (the anchor is May 2026).
- `headless-tower.mjs`'s only Components assertion is the eight-row count
  (`scripts/headless-tower.mjs:309`); it passed (`ok the Components table holds eight rows`).

## Test edits after the red commit

- `components.test.ts`, ARRANGE only, no assert touched. The healthy baseline readings moved
  from 10 s to 30 s old, because the shared rows (bridge, database) take the newest reading
  across products and an override at the same age as the baseline tied with GC's copy. The
  `delete` of a missing reading became a filter, for eslint's `no-dynamic-delete`.

## DECIDED

- The Recorder row judges a rise between each product's two newest readings (the coordinator's
  ruling, fixed in `fd70f529`); a single reading still has no line.
- A per-product row's state is its worst cell, ranked fresh critical, fresh warning, stale,
  missing, ok, neutral. A missing product therefore shows `no reading` over a healthy peer.
- The Components table has no separate empty render: with nothing stored, every measured row
  shows `no reading` and the Stack-down row still shows, which is the honest empty table.
- The Database row reads `N d headroom`; the sentinel 9999 reads `not measured` with the
  reading `growth zero or not yet measurable`.
- Bridge and Database judge the newest reading across products; the Bridge word is
  `connected` or `disconnected`, or the level word when rtt or feed age breaches.
- Stale ages are measured from when the table was read (`readAtS`), so a render never reads the
  clock; the table re-reads every 30 s in LIVE and in a RANGE (`fd70f529`).
- LIVE chart span: from the oldest loaded alert's UTC day to the later of the newest alert and
  the day the alerts were read, so quiet days up to today show as zero columns. Under the mock
  this is about 125 columns (the stored series sits in May 2026) in an overflow-x wrapper.
- A soft refetch that fails turns the alerts panel to its error state until the next success.
- Value cells follow the brief exactly (one decimal below 100), so a count like
  `recorder.write_errors` 5 reads `5.0`. The Components Recorder reading uses whole counts.

## Not built (by the brief)

The six kpi tiles, the DESIGN NOTE paragraph, the anno paragraphs, and the plan tags. The
mockup's Pinned contracts and Feed lag rows are also absent, since the brief's row list names
neither.

## OPEN

1. CLOSED in `fd70f529`: the Recorder judges a rise between its two newest readings, as
   `service.py:1222-1226` does.
2. CLOSED in `fd70f529`: the Components table re-reads every 30 s in both modes.
3. **Bash is unusable in this session** (`ENAMETOOLONG: uv_spawn` on every call); every command
   ran in PowerShell.

## Red run at fdb986f6

Full output: `U17-red-run.txt` in this folder. `tsc -b` exits 0 on the red tree.

```
|tower| monitor/components.test.ts (18 tests | 18 failed)   Error: not implemented
|tower| monitor/alerts.test.ts     (14 tests | 14 failed)   Error: not implemented
|tower| monitor/MonitorPage.test.tsx (3 tests | 3 failed)   Error: not implemented
|tower| monitor/format.test.ts      (6 tests | 6 failed)    Error: not implemented
|tower| app/TowerApp.test.tsx      (12 tests | 3 failed)
  AssertionError: expected [ 'Discretionary desk' ] to deeply equal [ 'Discretionary desk', 'Both desks' ]
  Expected element to have text content: Both desks / MONITOR
    Received: BOOKSMART · TOWERDiscretionary desk / CASEGCESNQCONNECTED
  Expected the element to have attribute: href="/es/monitor"  Received: href="/es/case"
tower:  Test Files 5 failed | 23 passed (28)   Tests 44 failed | 230 passed (274)
|kit| services/datasource/MockDataSource.test.ts (16 tests | 1 failed)
  get_history on gc naming NQ's root answers NQ's rows
  AssertionError: expected Set{ 'GC' } to deeply equal Set{ 'NQ' }
kit services:  Test Files 1 failed | 12 passed (13)   Tests 1 failed | 189 passed (190)
```

## Baseline at da0b1d88

- `node scripts/run-knip.mjs`: `U17-knip-base.txt` in this folder (1 unused file, 23 unused
  exports, 7 unused types, 1 hint).
- `node node_modules/eslint/bin/eslint.js .`: 8 problems (8 errors), `U17-eslint-base.txt`.
- `node scripts/headless-tower.mjs`: `TOWER HEADLESS passed=85 failed=0 console-errors=0`,
  `U17-headless-base.txt`.

## Findings the brief asked for

- **INFO alerts are sent to Telegram.** `notify_indicator_reset` (`src/booksmart/monitoring/service.py:1390-1408`)
  calls `_safe_alert(severity="INFO")`, which reaches `_send_monitoring_alert` (`:1301-1317`) and
  `self._bot.broadcast_monitoring(rendered, severity=severity)`. `broadcast_monitoring`
  (`src/booksmart/telegram/bot.py:679-688`) sends only CRITICAL to `monitoring_critical_thread_id`
  and everything else to `monitoring_thread_id`. So INFO's Sent to cell is `topic 1`, not `not sent`.
- The three profiles hold `monitoring: 1` and `monitoring_critical: 24088`
  (`config/profiles/{gc,es-draft,nq-draft}.yaml:17-18`).
- The roots are `GC`, `ES`, `NQ`: `MOCK_PRODUCT_FACTS[...].root_symbol` at
  `packages/kit/src/services/mock/fixtures/events.ts:41,53,65`.
- The rule table for the nine metrics (`service.py` `_THRESHOLDS` `:128-336` and the three rules
  added in `__init__` `:428-457`): `bridge.connected` eq 0 CRITICAL; `bridge.heartbeat_rtt_ms` gt
  5000 WARNING; `bridge.feed_age_seconds` gt 60 WARNING (ceiling 180) and gt 180 CRITICAL;
  `db.pgdata_days_to_full` lt 21 WARNING (`_PGDATA_DAYS_TO_FULL_WARN`, env-tunable, default 21,
  `:386`); `db.tape_dark_against_peers` eq 1 CRITICAL; `options.connected` eq 0 CRITICAL;
  `recorder.ingest_loss_rows` delta_gt 0 CRITICAL; `event_loop.lag_ms` gt 2000 WARNING;
  `process.memory_mb` gt 1500 WARNING. The sentinel is `_PGDATA_DAYS_TO_FULL_SENTINEL = 9999.0`
  (`:391`). All nine keys match `MOCK_METRICS` (`packages/kit/src/services/mock/history.ts:191-201`).

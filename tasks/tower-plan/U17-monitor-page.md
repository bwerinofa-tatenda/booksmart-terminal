# U17, the MONITOR page

Brief for `opus-implementer-high` (operator ruling 2026-09-27, "U17 is built by Opus 5.5 at high").
Written by the Tower session from the plan's research note W156 (`tasks/tower-plan.md`, from the
line starting `- W156.`) and the mockup, because the plan was closed before a U17 brief existed.
Read W156 first: it holds the measured facts this brief relies on, with `file:line` pointers taken
on the scratch copy (line numbers are hints; anchor on identifiers).

## Where you work

- Worktree: `C:\Users\Tatenda Bwerinofa\Projects\booksmart-tower-u17`, branch `tower/u17`.
- Base: `da0b1d884f71c3035b7548b40b10caf0029e8437` (`feat(history): serve one monitoring metric
  series`, U16's green). `frontend/node_modules` is installed (`npm ci` ran at the cut).
- Report: `tasks/tower-plan/U17-report.md` in the worktree, untracked. Create it before any code.
- This brief lives in the main tree at
  `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\tasks\tower-plan\U17-monitor-page.md`.
  Read it there; don't copy it into the worktree.

Before any UI code, read `frontend/DESIGN.md`, the mockup's MONITOR section
(`C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\docs\tower-mockup.html`, the
`<section ... id="p-monitor">` block, about lines 1232 to 1294), and the SPECS page
(`frontend/apps/tower/src/case/specialists/SpecialistsPage.tsx`) as the house idiom for a Tower
page, a range picker, a history hook and its status states (`frontend/apps/tower/src/case/useGatedAttempts.ts`).

## What U17 delivers

The MONITOR page at `/:product/monitor`, in a third rail group, **Both desks**, after the
discretionary desk. It answers whether the numbers on the other pages can be trusted now: what has
alerted, across all three products, and what each monitored component reads.

## Decisions already taken (mine; don't re-open them)

1. **Rail and route.** `PAGES` in `frontend/apps/tower/src/app/pages.ts` gains, after SPECS,
   `{ slug: 'monitor', label: 'MONITOR', desk: 'Both desks', icon: Activity, Page: MonitorPage }`
   (`Activity` from `lucide-react`, the mockup's pulse glyph). `TowerShell` already groups by desk
   with a hairline between groups, so no shell change is expected. The top bar then reads
   `Both desks / MONITOR`. MONITOR does not join `IntelTabs` (those are CASE and SPECS's own tabs).
2. **A new module**, `frontend/apps/tower/src/monitor/`, for everything page-specific: pure logic
   in `.ts` files with their own tests, hooks, the page, one stylesheet. No MONITOR code goes into
   `case/`.
3. **One data path: every request goes over the ACTIVE product's connection, naming each product's
   root in a top-level `instrument`** (W156 path B). `ds.request(active, 'get_history', { domain,
   instrument: ROOT, params?, limit, since?, before? })`. The backend's `_resolve_key` reads
   `msg.get("instrument")` for `product`-keyed domains, and the kit's frame spreads params at the
   top level (W156). Roots are the product ids upper-cased (`GC`, `ES`, `NQ`); check that against
   `MOCK_PRODUCT_FACTS[...].root_symbol` and W156's PR191 before relying on it. The products are
   `PRODUCTS.filter((p) => isProductEnabled(p.id))`. Paths A (one connection a product) and C (the
   active product only) were rejected in W156; don't revive them.
4. **Read each row's `instrument`, never the reply's** (PD98): the mock's reply `instrument` is the
   contract, the backend's is the root.
5. **The mock learns the same path.** `MockDataSource`'s `get_history` handler honours a top-level
   `params.instrument` that names another product's root by serving that product's series;
   anything else behaves exactly as today (W156: no current `get_history` caller passes one). The
   mock orchestrator's `SLOW_EVENTS` gains `'MONITORING_ALERT'` with its reader, which is this page
   (PD109). Each `{product, event}` has its own rng stream, so no other stream moves.
6. **Live alerts.** `TOWER_TOPICS` in `TowerProductProvider.tsx` gains `'MONITORING_ALERT'`. Tower
   subscribes only the active product, so live frames arrive for that product alone; in LIVE mode
   the page therefore also soft-refetches every product's alerts every 60 s. A frame is the same
   object as a history row (PD106), so merge by a key of `ts`, `instrument`, `rule` and
   `severity`, and never show one alert twice. A frame means the rule fired, not that Telegram got
   it (PD105).
7. **Range.** The kit's `RangePicker` with `maxDays={null}` (the table has no retention, PD81), and
   the page opens in LIVE like CASE and SPECS. LIVE asks each product for its newest 200 alerts;
   a RANGE asks with `since`/`before` and `limit: 1000` (the domain's cap), and shows SPECS's
   truncation line when any product's reply is full. Under the mock, history is anchored in the
   past (`HISTORY_ANCHOR_S`), so a RANGE preset returns nothing there; that is expected, not a bug.
8. **The alerts table**, columns `Severity`, `Rule`, `Value`, `Product`, `Fired`, `Sent to`:
   - Order: CRITICAL, then WARNING, then INFO, newest first within each. PD97: every severity is
     drawn, INFO included.
   - Severity is a chip carrying the word. TO3: CRITICAL filled with `--warn`, WARNING outlined in
     `--warn`; INFO neutral. Use the kit's `Chip` or `Badge` if one fits; otherwise tokens only.
   - Rule is the rule key in mono, with the row's `message` as a muted second line clamped to one
     line and the full text in `title` (PD96: Tower shows what the rule said).
   - Value: `null` shows `—`. Otherwise a unit from the rule key's suffix (`_ms` ms, `_seconds` s,
     `_mb` MB, `days_to_full` d), grouped digits, no decimals from 100 up and one below.
   - Product: `GC`, `ES` or `NQ` from the row's `instrument`, or `shared` for a rule on a shared
     component: every `bridge.*` rule and `db.pgdata_days_to_full` (the mockup: the database, NATS
     and the bridge serve all three). Each product fires its own copy of a shared rule (W140), so
     copies of one shared alert (same rule and severity, different products, `ts` within 90 s of
     the first) collapse to one row with the earliest `ts` and that copy's value.
   - Fired: UTC `MM-DD HH:mmZ`.
   - Sent to: derived from the severity (PD96, no stored field). CRITICAL is `topic 24088` and the
     rest `topic 1`, as two named constants whose one-line comment cites `delivery.threads` in
     `config/profiles/*.yaml` and the routing in `telegram/bot.py` (W156: `:679-688`). Check in
     `src/booksmart/monitoring/service.py` whether an INFO alert is sent to Telegram at all; if it
     isn't, INFO's cell is `not sent`, and record what you found in the report.
   - The panel header carries the counts, `N CRITICAL · M WARNING` (plus INFO when nonzero), after
     collapsing. Show the first 12 rows, then one row with a button that shows the rest (and
     collapses them again).
9. **Alerts by day**, above the table: an inline SVG, no chart library (TD8). One column per UTC
   day, from the range's first day (LIVE: the oldest loaded alert's day) to its last, zero days
   included; stacked CRITICAL (filled `--warn`), WARNING (outlined `--warn`), INFO (a neutral ink
   token). One y scale from 0 to the largest day. `role="img"` and an `aria-label` listing each
   day's counts per severity, as the mockup's does. It counts after collapsing, so it agrees with
   the table.
10. **The Components table**, from `system_metrics`, independent of the range picker (it is always
    "now"). One request per metric per enabled product: `domain: 'system_metrics'`, `params:
    { component, metric_name }`, the product's root as `instrument`, `limit: 1`. The nine metrics
    are the ones U16's mock serves (`MOCK_METRICS` in `packages/kit/src/services/mock/history.ts`);
    confirm each key against the rule table in `src/booksmart/monitoring/service.py`. Rows:
    - **Rithmic bridge**, shared: `bridge.connected` (`connected` or `disconnected`), reading
      `rtt N ms · feed age N s` from `bridge.heartbeat_rtt_ms` and `bridge.feed_age_seconds`,
      taken from the newest reading across products.
    - **Database**, shared: `db.pgdata_days_to_full` as `N d headroom`. Handle the service's
      sentinel (`_PGDATA_DAYS_TO_FULL_SENTINEL`) as its own state rather than a number.
    - **Tape vs peers**, per product: `db.tape_dark_against_peers`, `live` or `dark`.
    - **Options**, per product: `options.connected`.
    - **Recorder**, per product: `recorder.ingest_loss_rows`.
    - **Event loop**, per product: `event_loop.lag_ms`.
    - **Memory**, per product: `process.memory_mb`.
    - **Stack-down page**: a static row, chip `outside`, reading `host task → Telegram`, and the
      mockup's note for it without the plan tag.
    - A per-product reading lists the products in order, as the mockup's Memory row does.
    - **State** is the worst per-product state. Warn and critical lines are the service's own
      thresholds, operator and value, read from its rule table, one constant each with a one-line
      pointer; never invent one. A metric the service has no rule for shows its value with a
      neutral state.
    - **Stale**: a reading older than 120 s (four missed 30 s cycles, `_COLLECTION_INTERVAL`) shows
      the chip `stale` and its age in place of its state. No row at all shows `no reading`. Under
      the mock every reading is stale (anchored in the past); that is expected.
    - In LIVE, the table refetches every 30 s.
11. **Status states stay distinct**: loading, error and empty are three different renders (the
    house lesson in `SpecialistsPage`), per panel. A failed product request marks that panel's
    error; it must not read as "no alerts".
12. **Styles**: tokens only, no literal colour or size; type from the existing scale. `--fsd3`
    lands in P5, so don't use it. No Tailwind, shadcn, Motion or chart library.
13. **Out of scope, so not built**: the mockup's six kpi tiles (their sources sit outside P6, and
    the Defer share tile carries three undecided candidate definitions in the mockup's
    `data-cand`), its DESIGN NOTE paragraph, its `anno` paragraphs and every plan tag. List them in
    the report under `Not built`.
14. **`headless-tower.mjs`** covers the page (CONTRACT check 6): the rail check (W156: `:106`)
    becomes `CASE,SPECS,MONITOR,TERMINAL`, the header comment's check list gains the new checks,
    and a MONITOR block asserts, under the mock: the page opens at `/gc/monitor` with `Both desks
    / MONITOR` in the top bar; the alerts table holds CRITICAL rows before WARNING rows; its
    Product column holds at least two different products, which proves the cross-product path;
    the chart has its `aria-label`; the Components table holds its eight rows; and no console
    error. Keep the product-switch checks last.

## Tests, red first

Commit 1 (red) holds the tests and whatever stubs make them collect and type-check, each stub
throwing. Show the red run in the report. Commit 2 (green) holds the implementation, the mock and
orchestrator changes, the topic, the rail entry and `headless-tower.mjs`. Assert through the seam:
rendered rows, returned values, emitted requests only where the request is the effect.

- `apps/tower/src/app/TowerApp.test.tsx`: MONITOR sits alone in a `Both desks` group after the
  discretionary desk; `/gc/monitor` names `Both desks / MONITOR` in the top bar; the product links
  keep `monitor`. Don't edit any existing assert.
- `apps/tower/src/monitor/*.test.ts`: the ordering; the shared label and the collapse (three copies
  within 90 s make one row; two copies ten minutes apart make two; a per-product rule never
  collapses); the product label comes from the row, not the reply; Sent to by severity; the
  per-day counts with a zero day inside the range; the value formatting, `null` included; each
  component threshold at its boundary on both sides, per the service's operator; stale at the
  120 s boundary; a missing reading.
- `apps/tower/src/monitor/MonitorPage.test.tsx`: at `/gc/monitor`, ES and NQ rows appear in the
  table (the cross-product path); a live `MONITORING_ALERT` frame shows without a refetch and
  isn't doubled by the next refetch; a rejected request shows the error state, not the empty one.
- `packages/kit/src/services/datasource/MockDataSource.test.ts`: `get_history` on the `gc`
  connection with `instrument: 'NQ'` answers NQ's rows; with no `instrument` it answers as before.

No mutation routine: a read-only page is not a high-risk surface (PD99's reasoning). Each test must
still fail when the behaviour it names is broken, which the red run shows.

## Files you may touch

`frontend/apps/tower/src/app/pages.ts`, `frontend/apps/tower/src/app/TowerProductProvider.tsx`,
`frontend/apps/tower/src/app/TowerApp.test.tsx`, anything new under
`frontend/apps/tower/src/monitor/`, `frontend/packages/kit/src/services/datasource/MockDataSource.ts`
and its test, `frontend/packages/kit/src/services/mock/orchestrator.ts`, and
`frontend/scripts/headless-tower.mjs`. Anything else is an `OPEN` item first. Nothing outside
`frontend/`.

## Your gates, from `frontend/`

- `node node_modules/typescript/bin/tsc -b` exits 0.
- `node node_modules/vitest/vitest.mjs run --project tower` passes every test, and the kit files
  you touched pass (`node node_modules/vitest/vitest.mjs run packages/kit/src/services`).
- `node node_modules/eslint/bin/eslint.js .` prints exactly the base's 8 errors, none in your files.
- `node scripts/run-knip.mjs` prints nothing new against the base (run it at the base first and
  keep the output in your report's folder).
- `node scripts/headless-tower.mjs` ends `failed=0 console-errors=0` with a higher `passed` than
  the base's 85.
- `git grep -n -E "font-size: *0\.(5|4375|46875)rem" -- frontend/apps` prints nothing.

The caller runs the full vitest, the Python suite and the batch review afterwards. Never a bare
`npm run build`.

## Commits

`test(tower): ...` for red and `feat(tower): ...` for green, path-scoped with
`git commit --only -F <msgfile> -- <paths>`. Subject at most 72 characters, the summary after the
prefix at most 50, body wrapped at 72, no em dash, no AI attribution. The pre-commit hook runs the
comment budget and test hygiene gates; fix what they name.

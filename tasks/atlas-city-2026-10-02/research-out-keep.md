# out + keep research (against 777361c0)
STATUS: complete (2026-10-02). Nine nodes and 19 edges checked. 48 claims: 24 hold, 20 changed, 1 gone, 3 can't tell from the tree. Six missing components proposed. Open items are listed at the end.

Evidence is `file:line` at `777361c0` unless a command is shown. Paths are relative to the repo root; `main.py` means `src/booksmart/main.py`. Line numbers are against this revision only.

---

## Node: telegram (Telegram delivery)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| Delivers to one Telegram supergroup, split into threads | holds | One supergroup, `-1004419477368`, the same in all three profiles. Three bots, one per product. | `config/profiles/gc.yaml:13-18`, `es-draft.yaml:13-18`, `nq-draft.yaml:13-18`; `docker-compose.yml:32-35` |
| Threads: monitoring, UOA and briefs on the low numbers, signals on 4, then a block from 1033 to 1050 | changed | Each product now lists only five categories. GC: briefs 12, signals 14. ES: briefs 2, signals 4. NQ: briefs 8, signals 10. Shared: news 6, monitoring 1, critical alerts 24088. Signals on 4 is true of ES only. | same profile lines |
| The 1033 to 1050 block (liquidity, delta, SVI, hedging, large trades, absorption, UOA and so on) | gone | The code still knows 16 categories, but a category a profile doesn't list resolves to no thread and the message is dropped at the send point. Eleven of the 16 are silent on every product, UOA included. | `src/booksmart/products/profiles.py:50-73`, `:381-406`; `src/booksmart/telegram/bot.py:305-417` |
| Thread IDs come from `TELEGRAM_*_THREAD_ID` variables | changed | Thread ids come from the profile's `delivery.threads` map. A `TELEGRAM_*_THREAD_ID` variable can only override a category the profile already lists; it can't bring a silent one back. | `main.py:2384`, `main.py:3659-3686`; `profiles.py:381-406` |
| `formatters.py` owns the message text | holds | 1,765 lines; `rendering.py` and `rate_limiter.py` sit beside it. | `src/booksmart/telegram/formatters.py` |
| Three threads accept input back (large trades, liquidity, key levels) | changed | Two thread handlers exist in code (large trades and key levels, no liquidity one), and neither can fire because no profile lists those threads. The one inbound path that works is the `/signal_stats` command. | `bot.py:419-426`, `bot.py:154-166`, `bot.py:128-130`, `bot.py:511-579` |
| cond: edits made through the inbound threads are lost on restart | gone in effect | The handlers that took those edits are unreachable, so there is nothing to lose. They are leftover code from an older layout (AGENTS.md says to mention it, not delete it). | `bot.py:154-166`; AGENTS.md, Conventions |

Edges:
- `signals -> telegram` "signal card": holds. The emission service fans one signal out to Telegram and to the socket in one call. `main.py:3714-3719`.
- `bus -> telegram` "subscribe": holds loosely. The bot holds no bus subscription itself; handlers in `main.py` that listen on the bus call the bot's send methods.
- `briefs -> telegram`: holds. `main.py:3862-3905`, `websocket/server.py:1637-1638`.
- `uoa -> telegram`: the call still exists (`main.py:1664`) but the message is dropped, because no profile lists `uoa`. Draw it as dark or remove it.
- `mon -> telegram`: holds (`main.py:1245`, `main.py:4367`). A CRITICAL goes to topic 24088 and falls back to the monitoring topic if that one is unset (`bot.py:679-688`).
- Missing edge: `news -> telegram` (topic 6), sent from three places: `main.py:4478`, `:4564`, `:4612`. Only a product whose profile says `features.news: broadcast` posts (`main.py:3244-3245`).
- Missing edge: `telegram -> pg` read, for `/signal_stats`.

Proposed text:
- **does:** "Sends the system's messages to one Telegram group, split into topics. Each product has its own bot and posts only four kinds of message: signal cards, market briefs, news and monitoring alerts, with the most serious alerts on their own topic. Everything else the system computes (liquidity, delta, large trades, unusual options activity) is no longer posted to Telegram. A trader can type `/signal_stats` in the group to get a count of recent signals and how they resolved."
- **built:** "`src/booksmart/telegram/bot.py` holds `BookSmartBot`. Every outgoing message passes one function, `_send_to_topic`, which drops the message if the product is in observe mode (briefs excepted), drops it if the profile doesn't list that kind of message, waits for the per-chat rate limiter, and retries a failed send up to three times. Topic numbers come from `delivery.threads` in `config/profiles/{gc,es-draft,nq-draft}.yaml`. `formatters.py` owns the message text. `/signal_stats [Nm|Nh|Nd]` reads the signal attempt and signal outcome tables, defaults to 24 hours and caps at 30 days."
- **files:** `src/booksmart/telegram/`, `config/profiles/`, `src/booksmart/products/profiles.py`
- **cond (note):** "The topic list is a whitelist. A kind of message the profile doesn't name is silently dropped, which is by design."
- **cond (warn):** "The profiles are mounted live from the working tree. A profile that names a category the deployed image doesn't know stops all three products at their next start."
- **cond (note):** "The code for two input topics (large trades, key levels) and eleven output categories is still there but has no topic behind it."

---

## Node: ws (WebSocket server)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| Pushes live state to the dashboard | holds | It listens to 24 kinds of event and offers 29 topics, including a binary heatmap column topic and a polled news topic. | `src/booksmart/websocket/server.py:110-142`, `:149-184` |
| Starts with the runtime, unconditionally, with no feature flag | changed | It is always constructed, but it only starts serving when login is switched on (`WS_AUTH_ENABLED`, default on), and it refuses to start if the passphrase hash or the secret is missing. All three products set it on. | `main.py:3285-3294`; `server.py:476-483`; `src/booksmart/config.py:68-81`; `docker-compose.yml:41-47`, `:125-131`, `:189-195` |
| `src/booksmart/websocket/`, port 8765 | holds | Six files now: `server.py`, `history_api.py`, `serializers.py`, `auth.py`, `hello.py`, `depth_streamer.py`. | `server.py:344` |
| cond: the port is not published by compose, so the socket is reachable between containers and not from the host | changed | Still not published directly, but Caddy publishes 80 and 443 and forwards `/ws/gc`, `/ws/es` and `/ws/nq` to each product's port 8765. The socket is reachable from the public web address, behind a login. | `deploy/docker-compose.caddy.yml:44-46`; `deploy/Caddyfile:75-82` |
| cond: only the bus and the database declare ports | changed | True of the base compose file only. The production overlay removes both of those and publishes Caddy's ports instead. | `docker-compose.yml:296-298`, `:346-347`; `deploy/docker-compose.caddy.yml:30`, `:33` |

Edges:
- `bus -> ws` "subscribe": holds.
- `signals -> ws` "live state": holds (`main.py:3714-3719`).
- `ws -> frontend` "frame": holds, but it passes through Caddy.
- Missing edge: `pg -> ws` (history requests), `hmap -> ws` (live heatmap column), `ws -> briefs` (the dashboard can ask for a brief, `server.py:1588-1640`, `main.py:3748`), `news -> ws` (news state poll).

Proposed text:
- **does:** "The live line to the dashboard. It pushes prices, depth, indicator updates, signals, briefs and news to every browser that is logged in, and it answers the dashboard's requests for history: past bars, past signals, past briefs, heatmap history and saved settings. One browser login covers it; nothing is sent before the login succeeds."
- **built:** "`WebSocketServer` in `src/booksmart/websocket/server.py`, built at startup and served on port 8765 inside each product container. Each client has four queues, so a slow browser loses old price ticks and never loses a control message. Depth is sent every 250 ms. Requests (`get_bars`, `list_signals`, `get_brief`, `get_heatmap_columns`, `get_settings` and others) are answered by `history_api.py` from Postgres over the same socket. Frames are JSON or MessagePack; the heatmap column is raw binary."
- **files:** `src/booksmart/websocket/`
- **cond (note):** "Reached from outside only through Caddy, at `/ws/gc`, `/ws/es` and `/ws/nq`. The port itself is not published."
- **cond (warn):** "With login switched off the server doesn't start at all, and with login on but no passphrase configured the product refuses to boot."

---

## Node: briefs (Market briefs)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| A scheduled summary | holds | Four schedules: every hour on the hour, at the session open (22:00 or 23:00 UTC by daylight time), a daily brief at the session close, and a weekly brief on Sunday at 10:00. Missed runs are caught up. | `main.py:30`, `main.py:5192-5210`, `main.py:4238-4282`, `main.py:5214-5250` |
| A manual trigger exists | holds | Three ways now: the trigger file, the dashboard's "generate brief" request, and a catch-up job every 5 minutes when the live bias is stale. | `main.py:4286-4305`; `server.py:1588-1640`; `main.py:31`, `:5217-5250` |
| The trigger is a file the runtime polls every two seconds and deletes after firing | holds | | `main.py:3750-3769`; `main.py:192-210` (`os.remove` at 204) |
| built: `src/booksmart/briefs/` | changed | That folder holds only the text helpers and the database reader and writer (two files). The scheduling and the generation live in `main.py`, and the content comes from the AI orchestrator. | `src/booksmart/briefs/formatting.py`, `repository.py`; `main.py:3862-4284`, `:4814-4870` |

Edges: `sched -> briefs` holds; `briefs -> telegram` holds. Missing: `briefs -> pg` (every brief is saved to `booksmart_data.market_briefs`; failures to `brief_failures`), `briefs -> ws` (a `MarketBriefEvent` on the bus reaches the dashboard), `ws -> briefs` (on-demand request).

Proposed text:
- **does:** "Writes the market summary a trader reads: one every hour, one at the session open, one at the daily close and one each Sunday. Each brief is saved, posted to the product's briefs topic and shown on the dashboard's Intel page. A brief can also be asked for by hand, from the dashboard or by dropping a file. Briefs are the one thing a product in observe mode still posts."
- **built:** "The schedule and the generation are in `src/booksmart/main.py` (`generate_hourly_brief`, `generate_session_open_brief`, `generate_daily_brief`, the weekly job). `src/booksmart/briefs/` holds only the header and digest formatting and the reader and writer for `booksmart_data.market_briefs`. The manual trigger is the file `runtime_triggers/brief_now.txt` on the data volume, polled every two seconds and deleted when it fires."
- **files:** `src/booksmart/briefs/`, `src/booksmart/main.py`
- **cond (note):** "If a scheduled brief is missed, a catch-up runs; if the AI falls back to a weaker path, an alert is posted beside the brief."

---

## Node: frontend (Dashboard)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| Six pages: chart, flow, order flow, structure, options, intel | holds | Plus a settings page, a login screen and a product switcher for GC, ES and NQ. | `frontend/src/app/sections.ts:22-115`; `frontend/src/app/router.tsx` |
| 366 TypeScript files | changed | 466 under `frontend/src`, of which 205 are tests. | `git ls-files frontend/src \| grep -cE '\.(ts\|tsx)$'` prints 466 |
| Seven feature directories for six pages | holds | chart, flow, heatmap, intel, options, orderflow, structure. | `frontend/src/features/` |
| `heatmap/` is not a page but the decoder | changed | Still not a page, but it is now the whole heatmap engine (57 files): decoder, the re-derive and widen engine, history fetch, and the hook the chart page draws with. | `frontend/src/features/heatmap/bkh2.ts`, `engine/reDerive.ts:37`, `fetchHeatmapHistory.ts:25`; `frontend/src/features/chart/ChartPage.tsx:16,76` |
| History is fetched over HTTP | changed | History is requested over the same WebSocket. The dashboard makes no HTTP data call. | `fetchHeatmapHistory.ts:25`; `server.py:1313-1582` |
| `client/` is retired, with a build gate | holds | | `frontend/package.json:13` |
| cond: `frontend/dist` is bind-mounted and served live | holds | | `deploy/docker-compose.caddy.yml:54`; AGENTS.md, Premise traps |

Edges: `ws -> frontend` holds (through Caddy). `pg -> frontend` "history": changed; there is no direct path. Redraw it as `pg -> ws -> frontend`.

Proposed text:
- **does:** "The web dashboard. Six pages per product (chart, flow, events, structure, options, intel) plus settings, behind one login, with a switcher between gold, ES and NQ. The chart page carries the depth heatmap. Everything it shows, live or historical, arrives over one socket to the product."
- **built:** "React and Vite in `frontend/`, 466 TypeScript files of which 205 are tests. The socket runs in a web worker (`frontend/src/services/ws/`) and decodes JSON, MessagePack and the binary heatmap column. Seven feature folders: one per page, plus `heatmap/`, the engine the chart page uses. The old `client/` is gone and a build check keeps it gone."
- **files:** `frontend/src/`, `frontend/DESIGN.md`
- **cond (dark):** keep the existing entry on `frontend/dist`: a plain build writes straight into the folder the public site is served from; `scripts/deploy.ps1` builds beside it and swaps.

---

## Node: pg (Postgres / Timescale)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| 36 migrations | changed | 48, from `0001` to `0048_uoa_events_session_volume.py`. | `git ls-files alembic/versions \| grep -c '\.py$'` prints 48 |
| Three populated schemas | can't tell from the tree (in part) | `public` and `booksmart_data` are confirmed. Nothing in `alembic/`, `src/` or `scripts/` that I found creates `research`; AGENTS.md states it is populated. Settle with `select table_schema, count(*) from information_schema.tables group by 1;`. | `alembic/versions/0014_booksmart_data_schema.py:56`; AGENTS.md, Premise traps |
| cond: `public.trades` has permanent holes, between 120 and 371 of 390 minutes | can't tell from the tree | A measurement from 2026-08-14. The instrument that re-measures it is `PYTHONPATH=src python scripts/tape_coverage.py --days 7`. | `scripts/tape_coverage.py` |
| cond: there is no backfill for it | changed | Backfill does write into `public.trades`, but the rows are synthetic: built from minute bars, one row per minute, price and side, marked `source='backfill_vp'`. They are not real prints. | `src/booksmart/backfill/orchestrator.py:584`, `:1163`, `:1195`, `:1207`; `docs/work-inventory.md` D310 |
| cond: `minute_bars` is repaired | holds | | `backfill/orchestrator.py` (`reconcile_minute_bar_coverage`) |
| note: `HedgingPressureModel` uses `symbol` | holds | | AGENTS.md, Architecture realities |

What is stored today, by declared model: 29 tables in `public` (`src/booksmart/core/models.py`, plus `minute_bars` in `src/booksmart/feeds/bars/repository.py`), 21 in `booksmart_data` (`src/booksmart/core/booksmart_data_models.py`) and 3 journal tables (`src/booksmart/journal/models.py`).

Edges: `recorder -> pg`, `backfill -> pg`, `hmap -> pg`, `signals -> pg` hold. `spec -> pg` "attempts": the `signal_attempts` table exists; this leg did not trace the writer. `pg -> journal` is the wrong way round (see journal). `pg -> frontend` goes through `ws`.

Proposed text:
- **does:** "The system's memory. It keeps the tape (every trade and quote), the minute bars, each indicator's events, every signal with its attempts and outcomes, the briefs, the news, the heatmap columns and the operator's own trade journal. Old rows are trimmed on a schedule: trades are kept two years, quotes 90 days, heatmap columns 7 days."
- **built:** "TimescaleDB 2.26.1 on Postgres 16, one database named `booksmart`, data on `D:/booksmart-data/pgdata`. 48 migrations in `alembic/versions/`. Market data and indicator tables are in `public`; signals, briefs, news and the journal are in `booksmart_data`; a third schema, `research`, holds investigation tables. Retention is reconciled every Sunday at 02:15."
- **files:** `alembic/versions/`, `src/booksmart/core/models.py`, `src/booksmart/core/booksmart_data_models.py`
- **cond (warn):** "`public.trades` mixes real prints with synthetic rows that backfill built from minute bars. Anything that needs real timing or the real buyer and seller must read `source='live'` only."
- **cond (warn):** "`minute_bars.source` says which writer ran, not which contract traded, and the table holds one contract per product at a time."
- **cond (note):** keep the `HedgingPressureModel` entry.

---

## Node: recorder (Recorder)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| A capture recorder in front of a batch writer | holds | Plus a coverage tracker that records which stretches of time were stored. | `src/booksmart/recorder/capture.py`, `batch_writer.py`, `coverage.py` |
| Both built at startup and driven by a background task | changed | Built only when the database is up, the feed is live, and recording or the heatmap store is switched on. A product told to record that can't reach the database now refuses to boot. | `main.py:1940-2019`, `main.py:1902-1905`, `main.py:6483` |
| files: `src/booksmart/recorder/` | holds | | |
| cond: persists only about half of real time inside the cash session | can't tell from the tree | The figure is from 2026-08-14. The lag was still there on 2026-09-22 (a quote flush took 54 seconds). A fix went live on 2026-09-27 (D594: size-only quote updates stored once a second per instrument). The measurement after that fix is not recorded. | `tasks/feed-lag-2026-09-22.md` finding 2; `docs/work-inventory.md` D594; `tasks/plan-bbo-sampling-2026-09-22.md` step 5.5 (not done) |

Edges:
- `feeds -> recorder` "every print": changed. The recorder opens its own connection to the message bus and reads the bridge's trade, quote and options-trade subjects directly. It should be `nats -> recorder`. `capture.py:243-264`.
- `bus -> recorder`: holds. Indicator events are queued for writing from handlers in `main.py` (about lines 1640 to 1780).
- `recorder -> pg`: holds.
- Missing edge: `hmap -> recorder` (heatmap columns use the same writer).

Proposed text:
- **does:** "Writes the tape to the database as it happens: every trade, every quote and every options trade for the product's current contract. It also carries the indicator events, signal outcomes and heatmap columns to the database, because all of them share its one writer. It keeps a ledger of which stretches of time were stored, which is what backfill reads to find gaps."
- **built:** "`CaptureRecorder` has its own subscription to the bridge's subjects, filtered to the product and its front contract (and the next two during a roll). `BatchWriter` holds a bounded queue per table, 30 tables, and writes each one in turn, every 500 rows or one second. If a queue fills, the new row is dropped and the loss is counted and stored. `CoverageTracker` moves the stored-until mark only after a write commits. Depth snapshots are not recorded unless switched on."
- **files:** `src/booksmart/recorder/`
- **cond (warn):** "In the busy cash session the writer has fallen behind real time, because tables are written one after another and quotes dominate. A fix that thins size-only quote updates went live on 2026-09-27; whether it closed the lag has not been measured yet."
- **cond (ok):** "The 30-hour silent outage of August can't repeat the same way: a product that can't reach the database refuses to boot, and a monitor raises a critical alert when bars are fresh and the newest stored trade is more than three hours old."
- **cond (note):** "A normal stop loses nothing; the queues are flushed on the way out."

---

## Node: backfill (Backfill and replay seeder)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| Fetches history from the bridge on `rithmic.history.bars.*` | holds | A command goes out on `rithmic.command`; bars come back on `rithmic.history.bars.{symbol}.{exchange}` and status on `rithmic.history.status`. | `src/booksmart/feeds/historical.py:4-6`, `:240-281` |
| A replay seeder rebuilds indicator state | holds | It replays stored trades (real and synthetic) through delta, SVI, large trades, the clusterer, options open interest and UOA. | `src/booksmart/backfill/seeder.py` |
| files: `src/booksmart/backfill/`, `src/booksmart/feeds/historical.py` | holds | Also an operator script, `scripts/backfill_minute_bars.py`. | |
| cond: expired contracts are deleted at the vendor after about three months | changed | The vendor keeps expired contracts. One can be fetched only while its symbol is listed again (the single-digit year code repeats every ten years). The refusal that looked like deletion is a lookup miss. 458 gold sessions from 2018 to 2022 are reachable this way; loading them is a separate plan that has not been started. | `tasks/rithmic-history-recheck-2026-09-27.md:6`, `:65-108` |
| cond: sessions covered live before the source-blind gap fix are unreadable | holds | From 2026-08-05 a minute counts as present only if a history row exists for it. | `backfill/orchestrator.py` (`_HISTORY_SOURCE_CUTOVER`); `docs/work-inventory.md` D449 |

Edges: `backfill -> pg` "repair" holds. Missing: `nats -> backfill` (the history request and reply travel over the bus to the bridge), `pg -> backfill` (it reads the coverage ledger to find gaps), `backfill -> mon/telegram` (a one-line summary to the monitoring topic after startup recovery, `main.py:4366-4373`), and seeder edges into the indicators it warms.

Proposed text:
- **does:** "Fills what the recorder missed. At every start and every night at 02:00 it looks for gaps in the stored record, asks the bridge for the missing minute bars and writes them. Then the seeder replays recent stored trades through the indicators so a restarted product doesn't begin blind."
- **built:** "`BackfillOrchestrator` in `src/booksmart/backfill/orchestrator.py` finds gaps from the coverage ledger, fetches in 24-hour pieces with a one-second pause between requests, writes minute bars, and rebuilds trade rows for the gap from those bars. `HistoricalBarFetcher` in `src/booksmart/feeds/historical.py` talks to the bridge over the bus. `ReplaySeeder` in `seeder.py` warms the indicators from the last 16 hours."
- **files:** `src/booksmart/backfill/`, `src/booksmart/feeds/historical.py`, `scripts/backfill_minute_bars.py`
- **cond (warn):** "The trade rows it writes are rebuilt from minute bars, not real prints. They are good for volume at price and wrong for timing."
- **cond (note):** "The vendor's history service allows one session per login, and it only serves an expired contract while a contract with the same symbol is listed."
- **cond (note):** keep the source-blind entry, reworded: "Before 2026-08-05 a minute the live feed had covered was treated as present even if bars were missing."

---

## Node: hmap (Heatmap column store)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| Sampled once a second | holds for the store, changed for NQ | GC and ES sample once a second. NQ samples every 50 ms because its live heatmap is switched on; its stored columns are still one-second tiers. | `docker-compose.yml:58`, `:140`, `:206`, `:223-224` |
| `sampler.py` samples into tiered accumulators | holds | Five tiers: 1, 4, 16, 64 and 256 seconds. (The file's own first line still says four.) | `src/booksmart/heatmap/sampler.py:44` |
| `column.py` is a pure BKH2 codec with no I/O | holds | Version 2, 40-byte header, eight quality flags. | `src/booksmart/heatmap/column.py:18-21` |
| `repository.py` reads frames back by tier | holds | Capped at 8 MiB per read. | `main.py:3277-3282` |
| Dashboard decodes BKH2 in `frontend/src/features/heatmap/` | holds | | `frontend/src/features/heatmap/bkh2.ts` |
| cond: empty | changed | There is now state worth showing; see proposed cond. | |

Edges:
- `liq -> hmap` "depth frame": changed. The sampler reads the feed's order book directly, not the liquidity indicator. Redraw as `feeds -> hmap` (or the order book node). `main.py:2139-2225`.
- `hmap -> pg` "columns": holds, through the recorder's writer. `main.py:2108-2136`.
- Missing: `hmap -> ws` (live binary column, NQ only, and only while a browser is subscribed) and `pg -> ws` for `get_heatmap_columns`.

Proposed text:
- **does:** "Keeps a picture of the order book over time: how much size rested at each price, second by second, so the chart can draw the depth heatmap behind the candles and scroll it back. Seven days are kept. On NQ the picture is also streamed live to the chart; on gold and ES the chart draws from stored history."
- **built:** "`src/booksmart/heatmap/sampler.py` samples the order book and rolls the samples into five tiers (1, 4, 16, 64 and 256 seconds) so a wide chart doesn't need a million columns. `column.py` packs a column into the BKH2 binary format. `divergence.py` compares the book's best prices with the quote feed and flags a column when they disagree. `repository.py` reads columns back by tier. The band is 2,048 price rows per product; on NQ a row is four ticks."
- **files:** `src/booksmart/heatmap/`, `frontend/src/features/heatmap/`
- **cond (note):** "Two separate switches: storing (on for all three products) and live streaming (on for NQ only)."
- **cond (note):** "Each column carries quality flags (book not yet seeded, book and quotes disagree, values clipped), so a suspect stretch can be drawn differently instead of trusted."
- **cond (note):** "Not the same thing as the liquidity indicator's own heatmap in `indicators/liquidity/heatmap.py`."

---

## Node: journal (Trade journal)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| The reading half exists | changed | Both halves exist. | `src/booksmart/journal/` (11 files) |
| The ingest half is written and uncommitted | changed | Committed on 2026-08-11. | `git log --diff-filter=A --format='%h %cs %s' -- src/booksmart/journal/ingest.py` gives `6e581378` |
| It has never run against a real export | changed | First real ingest on 2026-09-08: 37 deals, 18 positions, and a second run changed nothing. | `docs/work-inventory.md` D536; `docs/trade-journal-review-2026-09-08.md` |
| cond: BookSmart does not record trades | changed | It records the operator's own closed trades, but only when the operator runs the ingest by hand. | `scripts/ingest_journal.py` |

Edges: `pg -> journal` "read" is the wrong direction. It is `journal -> pg` "write", by hand. Nothing in the running product imports the journal (only `alembic/env.py:24`), and no schedule runs it.

Proposed text:
- **does:** "A record of the trades the operator actually took. An export script inside the MT5 trading terminal writes closed deals to a file, and a command run by hand loads that file into the database and pairs deals into positions. It is not part of the running product and nothing reads it automatically yet; it is not joined to signals."
- **built:** "`services/mt5-journal-ea/TradesExport.mq5` writes the file. `scripts/ingest_journal.py` runs on the host and calls `src/booksmart/journal/` (parser, normalise, positions, repository). Tables `journal_deals`, `journal_positions` and `journal_symbol_map` in `booksmart_data`, from migration 0029. The ingest refuses a file from a different account or timezone and can be re-run safely."
- **files:** `src/booksmart/journal/`, `scripts/ingest_journal.py`, `services/mt5-journal-ea/`
- **cond (warn):** "The broker's clock is assumed to be Athens time. That is a recorded stopgap; the broker's real daylight-time calendar has not been measured (D536)."
- **cond (note):** "Manual only. One real load so far, on 2026-09-08."

---

## Missing components

1. **Caddy edge** (group `out`). The public front door. It holds the TLS certificate, serves the dashboard's files and forwards each product's socket path to that product.
   Files: `deploy/Caddyfile`, `deploy/docker-compose.caddy.yml`. Edges: `ws -> caddy -> frontend`; reads `frontend/dist`. Cond (dark): the folder it serves is mounted live, so a plain frontend build changes the public site at once. Cond (note): the overlay also closes the bus and database ports to the host.

2. **Login and session** (group `out`, or an `inside` step of `ws`). One passphrase lets one user in; the socket sends nothing before that. Failed attempts are rate limited and only listed web origins are accepted.
   Files: `src/booksmart/websocket/auth.py`, `frontend/src/shell/AuthGate.tsx`, `frontend/src/services/auth/login.ts`. Edges: sits on `frontend -> ws`. Cond (warn): without the passphrase hash and secret the product won't boot.

3. **History API** (group `out`). Answers the dashboard's questions about the past (bars, signals, briefs, large trades, heatmap history) and stores the user's settings. It is the only path from the database to the dashboard.
   Files: `src/booksmart/websocket/history_api.py`. Edges: `pg -> history -> ws`; writes `booksmart_data.user_settings`. Replaces the `pg -> frontend` edge.

4. **Signal outcome log** (group `keep`). Every time a live signal confirms, hits a target, hits its stop, is invalidated or reverses, one row is stored. This is what the weekly signal review and `/signal_stats` count from.
   Files: `src/booksmart/signals/outcomes.py`, `SignalEventModel` in `src/booksmart/core/booksmart_data_models.py`, `src/booksmart/research/`. Edges: `signals -> recorder -> pg` (table `booksmart_data.signal_events`), `pg -> telegram` (`/signal_stats`). Cond (note): if another leg gives the signal lifecycle a node, this can be a store under it instead.

5. **News store and news delivery** (delivery edges in `out`, store in `keep`). News items are saved once in a shared table, and whichever product inserts an item first is the one that posts it, so three products don't post it three times. A product with news switched off reads the shared table and doesn't fetch.
   Files: `src/booksmart/news/store.py`, `main.py:3240-3260`. Edges: `news -> pg` (`booksmart_data.news_items`), `news -> telegram` (topic 6), `news -> ws` (polled news state). Cond (warn): AGENTS.md memory records that calendar event times are stored late by the Eastern offset (D575); this leg did not re-check it.

6. **Coverage ledger and ingest-loss log** (group `keep`, or an `inside` step of `recorder`). A list of the time ranges that were truly stored, and a count of rows dropped when a queue overflowed. Backfill reads the first to find gaps.
   Files: `src/booksmart/recorder/coverage.py`, `scripts/tape_coverage.py`. Edges: `recorder -> pg` (`data_coverage`, `ingest_loss_events`), `pg -> backfill`.

Smaller things that run and have no node, better as cond lines than nodes: the daily database backup (`scripts/pg_backup.ps1`, a Windows scheduled task), the weekly retention job (`main.py:5012-5017`), and the socket's replay file on the data volume that lets a restarted product show recent state at once.

---

## Proposed inside steps

**recorder**
1. Listen: its own subscription to the bridge's trade, quote and options-trade subjects.
2. Filter: keep only this product and its current contract (and the next two during a roll).
3. Queue: put the row on that table's queue; if the queue is full, drop the row and count the loss.
4. Flush: every 500 rows or one second, write each table in turn, one transaction each, retrying on failure.
5. Mark coverage: move the stored-until mark forward only after the write commits.

**hmap**
1. Sample: read the order book once a second (every 50 ms on NQ).
2. Check: compare the book's best prices with the quote feed and flag a disagreement.
3. Roll up: add the sample to five tiers, from 1 second to 256 seconds.
4. Pack: encode each finished column as a BKH2 frame with its quality flags.
5. Store and stream: write the frame to the database; if live is on and a browser is watching, send it down the socket too.
6. Read back: the dashboard asks for a time range and gets the tier that fits its zoom.

**telegram**
1. Resolve: at startup, read the product's topic list from its profile; anything not listed has no topic.
2. Format: `formatters.py` turns the event into the message text.
3. Gate: drop the message if the product is in observe mode (briefs excepted) or the topic is unlisted.
4. Pace: wait for the per-chat rate limiter.
5. Send: post to the topic, retrying up to three times on a transient error.

(If a fourth is wanted, **backfill**: find gaps from the coverage ledger; ask the bridge for bars; write minute bars; rebuild trade rows from them; record coverage; replay into the indicators.)

---

## Anything else a redraw should know

- **The trace's last hop** says a signal reaches Telegram "about four seconds after the print". Nothing in the tree confirms or refutes that number; treat it as an unverified measurement from August.
- **Signals reach Telegram and the dashboard from one place**, `EpisodeEmissionService`, through a single fan-out (`main.py:3714-3719`). The two edges `signals -> telegram` and `signals -> ws` should leave the same point.
- **Three products, one of everything shared.** Three bots, three sockets, three recorders and three heatmap samplers run, one per product container, against one database, one bus and one bridge. The atlas draws each once; a label such as "x3" on `telegram`, `ws`, `recorder` and `hmap` would be truthful.
- **Stale text inside the code**, mentioned and not changed: `profiles.py` line 14 says "15 delivery threads" (there are 16 categories); `sampler.py` line 1 says four tiers (there are five).
- **Dead code to mention, not delete**: the two inbound thread handlers and the eleven unlisted delivery categories in `telegram/bot.py`.

### Could not settle
1. Whether any `TELEGRAM_*_THREAD_ID` override is set inside the running containers (needs a redacted `docker inspect` of names only). AGENTS.md says thread ids are not in the environment.
2. What creates the `research` schema, and that it is populated (needs the catalog query above).
3. Whether D594 closed the recorder's cash-session lag (needs step 5.5 of `tasks/plan-bbo-sampling-2026-09-22.md`, or `scripts/tape_coverage.py --days 7`).
4. The present size of the holes in `public.trades` (same instrument).
5. The "about four seconds" latency in the trace.
6. The writer behind the `spec -> pg` "attempts" edge (table exists; not traced by this leg).

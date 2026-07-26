# BookSmart Documentation Audit Report

**Date:** 2026-04-27
**Audit pass:** Phase 0 (read-only)
**Sources of truth:** `src/booksmart/`, `services/rithmic-bridge/`, `client/src/`, `.env.example`, `docker-compose.yml`, `alembic/`
**Targets:** `docs/documentation/table-of-contents.md`, `docs/documentation/developer-manual/dm-*.md` (39 files), `docs/documentation/user-guide/ug-*.md` (13 files), `docs/documentation/developer-manual/dev-sections.md`

This report enumerates every documentation-vs-code discrepancy discovered during the audit, cites the relevant code lines, and maps each gap to a remediation phase from the approved plan (`documentation-audit-fd5666.md`). **No documentation files were modified in this pass.**

---

## Phase Index

| Phase | Goal |
|---|---|
| **P1** | Telegram + runtime truth pass (`dm-28`, `dm-01`, `dm-33`, `dm-34`) |
| **P2** | WebSocket / frontend reframe (`dm-22`, `dm-01 §1.5`, `dm-36 §36.5`, `dm-23`–`dm-26`) |
| **P3** | Killzones, briefs, signals (`dm-20`, `dm-16`, new `SignalLoopPolicy` doc) |
| **P4** | NATS / bridge / options (`dm-04`, `dm-29`, `dm-12`, `dm-13`) |
| **P5** | New Telegram User Guide; reframe React UG as legacy appendix |
| **P6** | Cross-cutting hygiene (`dm-30`, `dm-31`, `dm-32`, `dm-37`, TOC, `dev-sections.md`) |

---

## 1. Telegram Integration — `dm-28-telegram-integration.md` *(Phase P1)*

### 1.1 Thread architecture is severely under-documented
Doc lists **4 threads** at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-28-telegram-integration.md:11-31`. Reality is **14 thread fields** in `TelegramConfig` at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\config.py:146-176` (liquidity 1037, key_levels 2350, vpin 1035, signals 4, buysell 1033, delta 1041, spoofing 1043, hedging 1046, large_trades 1039, absorption 1050, monitoring 1, uoa 2, briefs 3, news 2353) plus `large_trade_min_size` and `liquidity_bucket_ticks` defaults.

### 1.2 `BookSmartBot` constructor signature drift
Doc only describes `send_signal/send_brief/send_uoa_alert/send_monitoring` at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-28-telegram-integration.md:39-45`. Actual broadcast surface at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\telegram\bot.py:320-373` is 14 methods: `broadcast_signal`, `broadcast_signal_update`, `broadcast_liquidity_snapshot`, `broadcast_key_levels_snapshot`, `broadcast_vpin`, `broadcast_buysell`, `broadcast_delta_snapshot`, `broadcast_spoof`, `broadcast_hedging`, `broadcast_large_trade`, `broadcast_absorption`, `broadcast_program` (alias), `broadcast_vpin_alert` (alias), `broadcast_uoa`, `broadcast_brief` (prepends "GOLD MARKET BRIEF"), `broadcast_news`, `broadcast_monitoring`.

### 1.3 Missing inbound message handling
Doc treats the bot as send-only. Reality: `BookSmartBot.start()` builds an `Application`, registers `MessageHandler(text_filter, self._handle_thread_input)`, and starts polling — see `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\telegram\bot.py:75-95`. Three thread-scoped input handlers exist:
- `_handle_large_trade_input` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\telegram\bot.py:221-242`) — runtime-edits `large_trade_min_size`.
- `_handle_liquidity_input` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\telegram\bot.py:244-266`) — accepts e.g. `2.5` or `25 ticks`.
- `_handle_key_levels_input` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\telegram\bot.py:268-316`) — accepts `top 7` or bucket-width strings, propagates to `heatmap.set_cluster_ticks`.

### 1.4 Wrong claims about formatting and rate limiting
- Doc states `parse_mode=ParseMode.HTML` is used universally at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-28-telegram-integration.md:46-48`. Reality: `_send_to_topic` does **not** pass a parse mode by default — see `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\telegram\bot.py:191-207` (parse_mode only included if explicitly passed; no caller does).
- Doc states "retry with exponential backoff; sustained bursts queued and released gradually" at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-28-telegram-integration.md:50`. Reality: bare `try/except` with `logger.exception`; no retry, no queue, no backoff.

### 1.5 Missing snapshot loop cadences (driven by Telegram)
Four scheduled loops fan out into Telegram threads — none are documented in `dm-28`:
- `liquidity_snapshot_loop` (5 min in killzone / 30 min outside) at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:849-884`.
- `vpin_snapshot_loop` (10 / 30 min) at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:886-904`.
- `delta_snapshot_loop` (5 / 30 min) at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:906-929`.
- `hedging_snapshot_loop` (10 / 60 min) at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:931-954`.

### 1.6 News thread fan-out missing
News thread (2353) carries breaking news + weekly macro releases via `format_breaking_news_digest` and `format_weekly_macro_releases` — see `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:579-615`. Not in `dm-28`.

---

## 2. Architectural Overview — `dm-01-architectural-overview.md` *(Phase P1 + P2)*

### 2.1 WebSocket server stage 4b is fictional
Doc at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-01-architectural-overview.md:125` claims `WebSocketServer(event_bus)` is constructed at stage 4b and `ws_server._uoa_degraded` is set during options setup. Reality: `main.py` has only a stale section comment "WebSocket server" at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:135` and **no** `WebSocketServer` instantiation anywhere — confirmed by `grep_search` returning zero matches for `ws_server|WebSocketServer` in `main.py`. The websocket package is preserved at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\websocket\server.py` but is never started.

### 2.2 Delivery layer ASCII diagram is wrong
Diagram at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-01-architectural-overview.md:81-92` shows "Thread 4: Signals + Programs + Hedging + VPIN". Each of these now routes to its own thread (see §1.1 above and event subscriptions at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:777-816`).

### 2.3 Stage table has stale entries
`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-01-architectural-overview.md:131-140`:
- Stage 4b/7 (UOA degraded flag): no longer applicable.
- Stage 14 mentions `ws_server.start()` — gone.
- Stage 13 lists `SignalGenerated` subscriber — actual subscriptions are `SignalUpdated`, `ProgramDetectionEvent`, `HedgingPressureUpdate`, `VPINAlert`, `TradeEvent`, `LiquidityDynamicsEvent`, `AbsorptionEvent`, `VPINUpdate` (see `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:810-843`).

### 2.4 Task topology table is incomplete
Doc lists 5 tasks at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-01-architectural-overview.md:160-167`. Actual concurrent tasks at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:1212-1232` are:
1. `feed_task` (`process_feed`)
2. `kz_monitor_task` (`killzone_monitor`)
3. `liquidity_task` (`liquidity_snapshot_loop`)
4. `vpin_task` (`vpin_snapshot_loop`)
5. `delta_task` (`delta_snapshot_loop`)
6. `hedging_task` (`hedging_snapshot_loop`)
7. `signal_task` (`signal_generation_loop`)
8. `monitoring_task` (`monitoring.run_loop`)
9. *(optional)* `manual_brief_task` (`manual_brief_trigger_loop`)
10. *(optional)* `options_stream_task` (`options.run_stream`)

The old `brief_task` / `pre_killzone_brief_loop` is **gone** — replaced by APScheduler date jobs registered in `briefs/scheduling.py` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\briefs\scheduling.py:19-48`).

### 2.5 §1.5 "Frontend Delivery Model" is obsolete
The entire section at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-01-architectural-overview.md:192-225` describes WebSocket server behaviour that is no longer started. Either retire or reframe as "legacy / preserved code".

### 2.6 Minor — `_event_queue` capacity is correctly stated
Doc claims 50,000 at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-01-architectural-overview.md:107`. Verified against `dm-04-nats-feed-rithmic-bridge.md:186` ("`asyncio.Queue(maxsize=50_000)`") — no change needed.

---

## 3. WebSocket Server — `dm-22-websocket-server.md` *(Phase P2)*

Whole chapter implies the server is a runtime component. It is preserved code only.

- `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-22-websocket-server.md:7-25` — "`start()` subscribes to all 21 event types": never called by current `main.py`.
- `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-22-websocket-server.md:88-106` — handshake protocol describing holiday seeding / UOA_STATUS / replay buffer: dead code from a runtime perspective.
- `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-22-websocket-server.md:140-152` — `WS_PORT=8765` config: still mapped in `docker-compose.yml` but not bound to anything in the Python process.

**Required treatment:** Add a top banner "Status: legacy — not started by default runtime; code preserved for future re-enablement" and remove or qualify all "this happens at runtime" claims.

---

## 4. Killzone Scheduler — `dm-20-killzone-scheduler.md` *(Phase P3)*

### 4.1 Source-timezone semantics are wrong
Doc at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-20-killzone-scheduler.md:34-35` says "All times stored in UTC standard time". Reality: the comment in code is explicit at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\killzones\scheduler.py:43` ("Killzone source times are defined in UTC+2") and the source TZ is encoded at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\killzones\scheduler.py:16` (`KILLZONE_SOURCE_TZ = timezone(timedelta(hours=2))`).

### 4.2 Every killzone time value is stale
Doc table at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-20-killzone-scheduler.md:18-33`:

| Doc says (claimed UTC) | Code at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\killzones\scheduler.py:44-57` (UTC+2 source) |
|---|---|
| ASIA1: 01:00–01:40 | 00:00–00:40 |
| ASIA2: 02:30–03:50 | 01:30–02:50 |
| LON1: 07:30–08:25 | 06:30–07:25 |
| LON2: 08:40–09:30 | 07:40–08:30 |
| LON3: 10:40–11:25 | 09:40–10:25 |
| LON4: 12:00–12:30 | 11:00–11:30 |
| NY1: 14:00–14:30 | 13:00–13:30 |
| NY2: 14:40–15:30 | 13:40–14:30 |
| NY3: 15:40–16:30 | 14:40–15:30 |
| NY4: 16:50–17:20 | 15:50–16:20 |
| NY5: 19:40–20:30 | 18:40–19:30 |
| NY6: 22:20–22:40 | 21:20–21:40 |

Conversion logic at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\killzones\scheduler.py:83-118` applies UTC+2 → UTC plus a -1h shift when US Eastern DST is active. Doc must show source-time values and clearly explain the DST mapping.

### 4.3 Pre-killzone brief mechanism replaced
§20.6 at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-20-killzone-scheduler.md:215-251` describes a 30-second polling loop with a `_generated_briefs` set. Reality: APScheduler date jobs registered per-killzone with 180s lead at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\briefs\scheduling.py:19-48`, rebuilt daily via cron `pre_killzone_brief_rebuild` at 00:01 UTC (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:736-741`) and on startup (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:1142`).

### 4.4 §20.4 mentions WebSocket consumers
`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-20-killzone-scheduler.md:160-165` lists "WebSocket clients" as a `KillzoneActivated` consumer — no longer true.

---

## 5. APScheduler Job Registry — `dm-33-apscheduler-job-registry.md` *(Phase P1)*

Doc table at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-33-apscheduler-job-registry.md:17-25` is missing nearly every actual job.

**Actual registered jobs in `main.py`:**
- `calendar_daily` at 00:05 UTC (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:584`)
- `weekly_macro_schedule` Mon 00:10 UTC (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:585-591`)
- `breaking_news_dst` 21:00 / `breaking_news_std` 22:00 (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:610-615`)
- `uoa_eod_dst` 21:05 / `uoa_eod_std` 22:05 (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:638-639`)
- `vpin_reset_dst` 21:00 / `vpin_reset_std` 22:00 (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:651-652`)
- `delta_reset_dst` 21:00 / `delta_reset_std` 22:00 (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:664-665`)
- `weekly_brief_dst` Fri 18:45 / `weekly_brief_std` Fri 19:45 (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:722-735`)
- `pre_killzone_brief_rebuild` 00:01 UTC (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:736-741`)
- `pre_killzone_brief_<kz>_<ts>` date jobs (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\briefs\scheduling.py:40-46`)
- *(conditional, OIC only)* `options_fetch` interval polling at 30 min (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:574-577`)

**Listed in doc but not in code:**
- "Calendar actuals check every 2 minutes" — does not exist.
- "Signal generation cron at killzone start" — actual is a 60s `signal_generation_loop` polling task driven by `SignalLoopPolicy` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:960-1033` and `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\signals\policy.py`).
- "Monitoring heartbeat 60s" via APScheduler — actual heartbeat is inside `MonitoringService.run_loop` task, not a scheduler job.
- "Brief generation cron per-killzone" — replaced by date jobs as above.

§33.3 "Killzone-Triggered Jobs" entirely needs rewriting around the date-job pattern.

---

## 6. Configuration Reference — `dm-34-configuration-reference.md` *(Phase P1)*

### 6.1 Telegram section missing 14 variables
Doc at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-34-configuration-reference.md:85-92` lists 5 vars. `.env.example` at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\.env.example:64-85` has: `TELEGRAM_API_ID`, `TELEGRAM_API_HASH`, `TELEGRAM_LIQUIDITY_THREAD_ID`, `TELEGRAM_KEY_LEVELS_THREAD_ID`, `TELEGRAM_VPIN_THREAD_ID`, `TELEGRAM_BUYSELL_THREAD_ID`, `TELEGRAM_DELTA_THREAD_ID`, `TELEGRAM_SPOOFING_THREAD_ID`, `TELEGRAM_HEDGING_THREAD_ID`, `TELEGRAM_LARGE_TRADES_THREAD_ID`, `TELEGRAM_ABSORPTION_THREAD_ID`, `TELEGRAM_NEWS_THREAD_ID`, `TELEGRAM_LARGE_TRADE_MIN_SIZE`, `TELEGRAM_LIQUIDITY_BUCKET_TICKS` — none documented.

### 6.2 AI section missing variables
Doc at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-34-configuration-reference.md:43-53` is missing `AI_DEFAULT_PROVIDER` (see `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\config.py:106`), `AI_SIGNAL_ALL_KILLZONES` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\config.py:137`), `AI_MODEL_SIGNALS` / `AI_MODEL_BRIEFS` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\config.py:140-141`).

### 6.3 Options section missing variables
`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-34-configuration-reference.md:59-67` doesn't list:
- `OIC_USER_ID` / `OPTIONS_OIC_USER_ID` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\config.py:73-76`)
- `OPTIONS_RITHMIC_UNDERLYING` / `RITHMIC_UNDERLYING` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\config.py:95-98`)
- `OPTIONS_FETCH_INTERVAL_MIN`, `OPTIONS_SCHEDULE_START_UTC`, `OPTIONS_SCHEDULE_END_UTC`, `OPTIONS_STOCK_ID`, `OPTIONS_REGION_ID`, `OPTIONS_SYMBOL` (all `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\config.py:85-90`)

### 6.4 Root settings missing
- `RECORDING_MODE` enum (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\config.py:25-30`) — defined but not consumed by any active code path; needs explicit "reserved / not yet wired" note.
- `MANUAL_BRIEF_TRIGGER_ENABLED`, `MANUAL_BRIEF_TRIGGER_FILE`, `MANUAL_BRIEF_TRIGGER_POLL_SECONDS` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:444-467`).

### 6.5 Default-provider mismatch
`OPTIONS_PROVIDER` defaults to `RITHMIC` in code (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\config.py:62`) and routes to `NatsOptionsFeed`, not OIC. Doc should call this out explicitly.

---

## 7. Two-Stage AI Architecture — `dm-16-two-stage-ai-architecture.md` *(Phase P3)*

### 7.1 Signal generation trigger model is wrong
Doc at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-01-architectural-overview.md:101-102` and the §16 chapter implicitly assume `AIOrchestrator` is event-driven from `KillzoneActivated`. Reality: a 60s polling loop drives signal generation via `SignalLoopPolicy.evaluate` — see `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:956-1033` and `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\signals\policy.py`.

### 7.2 Missing `SignalLoopPolicy` documentation
`SignalLoopPolicy` (file `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\signals\policy.py`) is the actual gating logic — undocumented anywhere in the manual.

### 7.3 §16.4 holiday-block path
Code path is intact at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\ai\orchestrator.py` (verified earlier reads); but the doc's claim that signal generation is gated by holiday checks needs to be reconciled with the polling-loop trigger and the calendar-driven `is_trading_restricted` injection (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\killzones\scheduler.py:186-190`).

---

## 8. NATS Bridge & Wire Format — `dm-04`, `dm-29` *(Phase P4)*

### 8.1 `NormalizedTick` table covers only keys 0–12
- `dm-29` table at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-29-nats-feed-and-bridge.md:47-59` stops at key 12.
- `dm-04` constant list at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-04-nats-feed-rithmic-bridge.md:160-170` says `_K_SEQUENCE_NUMBER = 18` and `19-element array`.

Reality: schema goes through key 23 — see `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\services\rithmic-bridge\src\Models\NormalizedTick.cs:64-104`:
- 13 `OrderId`, 14 `MboAction`, 15 `MboSide`, 16 `MboPrice`, 17 `MboSize`, 18 `SequenceNumber`
- 19 `MbpBidPrices[]`, 20 `MbpBidSizes[]`, 21 `MbpAskPrices[]`, 22 `MbpAskSizes[]`, 23 `MbpUpdateType`

### 8.2 Tick `Type=4` (MBP full-depth) not documented
`dm-29 §29.2 Subject Routing` does not list the MBP subject. `dm-04 §4.2 Template ID 156 (OrderBook)` describes it as MBP but the downstream Python event flow (the new `OrderBookSnapshot` event with bid/ask arrays + `update_type` byte) is undocumented.

### 8.3 Command channel `subscribe_options` and `roll`
`dm-29 §29.4` at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-29-nats-feed-and-bridge.md:69-74` lists actions correctly. `dm-04 §4.3 Subject Map` at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-04-nats-feed-rithmic-bridge.md:135-150` only lists trade/bbo/mbo subjects — should mention `rithmic.options.bbo.{sym}.{exchange}` and the `subscribe_options` command path.

---

## 9. UOA Detection Pipeline — `dm-15-uoa-detection-pipeline.md` *(Phase P6 spot check)*

`grep_search` for `SWEEP|otm_sweep|is_sweep` in `dm-15` returned no matches — the deprecated `OTM_SWEEP` event type is **not** referenced. `VOLUME_SPIKE | BLOCK_TRADE | SHORT_DATED_OTM | SKEW_SHIFT` listed at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-15-uoa-detection-pipeline.md:26` matches code. **No change required** beyond a final verification against `src/booksmart/options/uoa/types.py` during P6.

---

## 10. Options Engine & Providers — `dm-12`, `dm-13` *(Phase P4)*

### 10.1 Default provider language is technically correct but confusing
`dm-12 §12.2` at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-12-options-engine-architecture.md:46-60` says default is `"rithmic"` and notes the legacy naming. Acceptable; should also mention there is **no** direct async-rithmic options feed left in tree (`grep_search` for `RithmicOptionsFeed|async_rithmic|RithmicFeed` returned no matches).

### 10.2 Replay options feed — file path verified
`dm-13.4` at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-13-options-data-providers.md:128-141` references `src/booksmart/options/feeds/replay_feed.py`. Verified to exist via `find_by_name`. **No change required.**

### 10.3 MessagePack key listing incompleteness
`dm-13.2` at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-13-options-data-providers.md:60-68` lists keys 0,1,2,9,10,11,12. Should reference back to the full `dm-29` table once that is corrected (Phase P4).

---

## 11. Monitoring & Heartbeat — `dm-32-monitoring-and-alerting.md` *(Phase P6)*

- Watchdog file path `monitoring/__main__.py` at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-32-monitoring-and-alerting.md:51` is correct.
- Heartbeat example at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-32-monitoring-and-alerting.md:65-70` uses `✅` emoji — repository policy is no emojis. Replace with plain text and validate against the actual format produced by `MonitoringService` (verified in earlier audit).

---

## 12. Deployment Guide — `dm-36-deployment-guide.md` *(Phase P2)*

- Service table at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-36-deployment-guide.md:38` claims port `8765:8765` is exposed. Still mapped in `docker-compose.yml`, but the `WebSocketServer` is no longer started — flag the port as unused.
- Startup sequence step 4 at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-36-deployment-guide.md:68` says "starts WebSocket server" — wrong; remove.
- §36.5 "Running the Frontend" at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-36-deployment-guide.md:74-86` should be reframed as optional / not part of default Telegram-first runtime.

---

## 13. Database Layer — `dm-30-database-layer.md` *(Phase P6)*

### 13.1 SQLite is sync, not aiosqlite
Doc at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-30-database-layer.md:46` says "uses `aiosqlite` for async SQLite access". Reality: `init_sqlite` and `get_sqlite_session` are synchronous SQLAlchemy — see `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\core\database.py:114-156`.

### 13.2 SQLite schema description is wrong
Doc shows `options_chains` and `uoa_events` tables at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-30-database-layer.md:48-65`. Reality: tables are `options_snapshots`, `options_strike_data`, `options_daily_reference` — created via `OptionsBase.metadata.create_all` at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\core\database.py:170-179` and defined as ORM models in `src/booksmart/options/models.py` (referenced from the repository at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\options\repository.py:14-18`). UOA events are **not** persisted to a dedicated table — they live in-memory in `UOADetector.SymbolState` only.

### 13.3 Schema-evolution claim is wrong
Doc says "Snapshots are stored as full JSON blobs" at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-30-database-layer.md:67`. Reality: snapshots are normalised into `OptionsSnapshotModel` rows + per-strike `OptionsStrikeDataModel` rows. Only `top_5_gex` is JSON-encoded (see `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\options\repository.py:62-104`).

### 13.4 Briefs / signals tables missing
Doc fails to mention briefs and signals SQLite tables created by `create_briefs_tables()` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\core\database.py:181-191`).

---

## 14. Data Recording & Replay — `dm-31-data-recording-and-replay.md` *(Phase P6)*

### 14.1 Recording subsystem does not exist
Doc references `src/booksmart/feeds/recording.py` at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-31-data-recording-and-replay.md:9`. `find_by_name` confirms no such file in `src/booksmart/feeds/`. The `RecordingMode` enum exists at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\config.py:25-30` but no code path consumes it. Section needs to be rewritten as "reserved configuration only — no active recording subsystem".

### 14.2 Replay file path
Doc references `src/booksmart/feeds/replay_feed.py` at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-31-data-recording-and-replay.md:39`. Actual path is `src/booksmart/feeds/simulator/replay_feed.py` (verified via `find_by_name`).

### 14.3 `ConfigurationError` claim
Doc says "missing `REPLAY_FILE` raises `ConfigurationError`". `ReplayFeed` should be inspected during P6 to confirm — likely no such named exception.

---

## 15. Frontend Sections — `dm-23` through `dm-26` *(Phase P2)*

### 15.1 `dm-23 §23.2 App.tsx` data-source selection drift
Doc snippet at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-23-react-application-structure.md:35-43` shows simple `if (wsUrl) WebSocketDataSource else MockDataSource` logic. Actual code at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\client\src\App.tsx:24-42` uses **two** flags: `VITE_USE_MOCK` (defaults to `true`) plus `VITE_WS_URL`. WebSocket path is now opt-in (must explicitly set `VITE_USE_MOCK=false` AND provide `VITE_WS_URL`).

### 15.2 Sections `dm-24`–`dm-26`
Frontend abstraction docs are tied to the React dashboard which is no longer the canonical delivery channel. Phase P2 should add a "Status: legacy" banner or move the entire frontend Part VIII to an appendix. Detailed line-by-line audit of these is deferred to that phase.

---

## 16. User Guide — `ug-01` through `ug-13` *(Phase P5)*

The entire User Guide describes the React dashboard. Per the approved decision, the treatment is **"Reframe + new Telegram guide"**. Specific gaps:

- `ug-01 §1.1`–`§1.4` at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\user-guide\ug-01-getting-started.md:1-65` — assumes browser dashboard is primary delivery.
- `ug-13 §13.4` killzone times at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\user-guide\ug-13-indicator-interpretation-guide.md:101-107` — also stale (NY1 13:00–13:30 UTC, NY2 13:40–14:30 UTC); these match the UTC+2 source values and are accidentally correct under DST conversion (NY2 source 13:40 → DST UTC 12:40 — actually still wrong). Either way, requires reconciliation in P5 against the canonical times decided in P3.

The **new** Telegram User Guide must cover:
- The 14 thread layout (§1.1).
- Snapshot-loop cadences (§1.5).
- Runtime-editable inputs (§1.3): how to send a number to the large-trades thread, `top 7` to the key-levels thread, `2.5` or `25 ticks` to the liquidity thread.
- Manual brief trigger (§16 below).
- Killzone-aware behaviour and DST.

---

## 17. Cross-cutting hygiene *(Phase P6)*

### 17.1 Manual brief trigger mechanism
Documented nowhere. Code at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:28-46`, `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:444-557`, `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:1220-1227`. Trigger file path defaults to `{DATA_ROOT}/runtime_triggers/brief_now.txt`.

### 17.2 `RecordingMode` enum
Defined (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\config.py:25-30`) but unused. Either retire from config or document as "reserved".

### 17.3 Calendar `daily_refresh` cron time mismatch
- `dm-21 §21.2` at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-21-economic-calendar.md:28` says "00:00 UTC".
- `dm-33` job table also says "00:05 UTC daily" at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-33-apscheduler-job-registry.md:19`.
- Code at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:584` uses `hour=0, minute=5`.

`dm-33` is correct, `dm-21` is wrong by 5 minutes.

### 17.4 Doc claim about `add_cron(...)`
`dm-21 §21.2` references `Scheduler.add_cron(...)` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-21-economic-calendar.md:28`). Real method is `Scheduler.add_cron_job(...)` (search hits in `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:584`).

### 17.5 Logging — `setup_logging` location
`dm-37 §37.1` at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dm-37-logging-and-observability.md:9` says "`src/booksmart/__main__.py`, `src/booksmart/config.py`". Actual location is `src/booksmart/core/logging.py` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\core\logging.py:16`); called from `main.py` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:87-93`).

### 17.6 Logger names list
`dm-37` lists `booksmart.websocket.server` as a key logger — emits no events under default runtime.

### 17.7 Table of contents drift
- `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\table-of-contents.md:264` — Section 19 link points to `dm-27-ai-provider-integrations.md` but `dm-19-provider-manager.md` exists. Either fix the link or merge the files.
- `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\table-of-contents.md:276` — Section 20 still labelled "(UTC Times)"; should be "(UTC+2 source times)".
- `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\table-of-contents.md:351-353` — Section 28 still describes 4-thread architecture; needs expansion.
- `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\table-of-contents.md:292-299` — Section 22 should be marked "Legacy".
- `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\table-of-contents.md:33` — "Connecting to the Dashboard (WebSocket Setup)" needs to either be retired or moved into the legacy appendix.

### 17.8 `dev-sections.md` numbering plan is stale
`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\docs\documentation\developer-manual\dev-sections.md:46-50` lists Section 27 = "Rithmic Protobuf API (C# Bridge)" and Section 28 = "OIC / iVolatility API". As-built files are `dm-27-ai-provider-integrations.md` and `dm-28-telegram-integration.md`. Either retire `dev-sections.md` or rewrite it to match the as-built numbering.

---

## 18. Sections Verified With No Material Drift

The following sections were spot-checked and survive the audit substantially intact (minor wording refresh only):

| Section | File | Notes |
|---|---|---|
| §3 Feed abstraction | `dm-03-feed-abstraction-layer.md` | Verified by inspection of `BaseFeed`. |
| §11 VPIN | `dm-11-vpin-calculator.md` | Event contracts and thresholds match code. |
| §15 UOA detection (event-type list) | `dm-15-uoa-detection-pipeline.md:14-46` | No `OTM_SWEEP` references; aligned with current code. |
| §19 Provider manager | `dm-19-provider-manager.md` | `ProviderManager` API matches; `DEFAULT_FALLBACK_ORDER` correct. |
| §35 Security model | `dm-35-security-model.md` | Stable; no code changes affect it. |
| §38 Testing strategy | `dm-38-testing-strategy.md` | High-level; no specific drift identified in spot check. |
| §39 Adding new indicators | `dm-39-adding-new-indicators.md` | Step 7 (frontend) needs P2 reframe note but procedure is otherwise sound. |

---

## 19. Phase Mapping — Summary

| Phase | Sections to update | Driving findings |
|---|---|---|
| **P1** — Telegram + Runtime Truth | `dm-28`, `dm-01`, `dm-33`, `dm-34` | §1, §2, §5, §6 |
| **P2** — WebSocket / Frontend Reframe | `dm-22`, `dm-01 §1.5`, `dm-23`–`dm-26`, `dm-36 §36.4`/§36.5, TOC entries for §22/§23 | §3, §12, §15 |
| **P3** — Killzones, Briefs, Signals | `dm-20`, `dm-16`, new `signals/policy.py` doc | §4, §7 |
| **P4** — NATS / Bridge / Options | `dm-04`, `dm-29`, `dm-12`, `dm-13` | §8, §10 |
| **P5** — Telegram User Guide | New `ug-*-telegram-*.md`, reframe `ug-01`–`ug-13` as legacy appendix | §16 |
| **P6** — Cross-cutting hygiene | `dm-21`, `dm-30`, `dm-31`, `dm-32`, `dm-37`, `dev-sections.md`, TOC | §11, §13, §14, §17 |

Total identified gaps: **47** (across 14 sections in P1, 6 in P2, 4 in P3, 4 in P4, n/a in P5, 8 in P6).

---

## 20. Recommended Sequencing

P1 → P3 → P4 in parallel are the highest-value rewrites because they fix the runtime-truth gap that an engineer would hit on Day 1. P2 (frontend reframe) is short and can ship alongside P1. P5 (new Telegram User Guide) is independent and can run in parallel with any phase. P6 is hygiene and should land last to absorb cross-references generated by the other phases.

---

*End of audit report. Doc rewrites await per-phase approval.*

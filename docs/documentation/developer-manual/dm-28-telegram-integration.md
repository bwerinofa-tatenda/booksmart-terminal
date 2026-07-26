# Section 28 — Telegram Integration

> **Scope:** `TelegramConfig`, the supergroup topic-thread layout, `BookSmartBot` broadcast and inbound surfaces, runtime-mutable inputs, and the snapshot fan-out loops driven from `main.py`.

---

## 28.1 Supergroup Topic-Thread Architecture

**Files:** `src/booksmart/config.py` (`TelegramConfig`), `src/booksmart/telegram/bot.py` (`BookSmartBot`)

BookSmart is **Telegram-first**. Every output channel — signals, briefs, indicator snapshots, infrastructure heartbeats — lands in a single Telegram supergroup partitioned across **fourteen topic threads**. Threads are addressed by integer `message_thread_id`; the bot stores them as keyword arguments on `BookSmartBot.__init__` and reads defaults from `TelegramConfig`.

| Thread | Default `thread_id` | Driver | Content |
|---|---:|---|---|
| Monitoring | `1` | `MonitoringService` | Heartbeat, startup/shutdown, watchdog alerts |
| UOA | `2` | `UOASignalProvider` → `broadcast_uoa` | Unusual options activity alerts |
| Briefs | `3` | `orchestrator.generate_brief` → `broadcast_brief` | AI market briefs (pre-killzone, weekly, manual) |
| Signals | `4` | `signal_generation_loop` → `broadcast_signal` / `broadcast_signal_update` | LONG/SHORT signals + status updates |
| Buy/Sell | `1033` | `ProgramDetectionEvent` → `broadcast_buysell` | Buy/sell program detections (filter ≥ 0.8 conviction) |
| VPIN | `1035` | `vpin_snapshot_loop` + `VPINAlert` → `broadcast_vpin` | VPIN snapshots and threshold alerts |
| Liquidity | `1037` | `liquidity_snapshot_loop` → `broadcast_liquidity_snapshot` | Heatmap key-level snapshots |
| Large Trades | `1039` | `TradeEvent` (filtered) → `broadcast_large_trade` | Aggressor trades with `volume ≥ large_trade_min_size` |
| Delta | `1041` | `delta_snapshot_loop` → `broadcast_delta_snapshot` | Multi-timeframe CVD snapshots |
| Spoofing | `1043` | `LiquidityDynamicsEvent` → `broadcast_spoof` | SPOOF / STACKING / PULLING events |
| Hedging | `1046` | `hedging_snapshot_loop` → `broadcast_hedging` | Options hedging-pressure regime |
| Absorption | `1050` | `AbsorptionEvent` → `broadcast_absorption` | Bid/ask absorption markers |
| Key Levels | `2350` | `liquidity_snapshot_loop` → `broadcast_key_levels_snapshot` | Top-N key-level table |
| News | `2353` | Scheduler → `broadcast_news` | Breaking news + weekly macro release schedule |

The supergroup ID is `TELEGRAM_GROUP_ID` (default `-1003872663727`). All thread IDs are configurable via `TELEGRAM_*_THREAD_ID` environment variables (see Section 34 — Configuration Reference).

**Design Decision:** Per-topic threads separate consumer needs. A trader watching for signals can mute Monitoring; an operator watching infrastructure does not need signal noise. Both audiences share the same group without channel proliferation. Thread IDs above 1000 reflect the actual Telegram-assigned topic IDs in the production supergroup; the four legacy threads (1–4) predate the topic-creation tooling.

**Warning:** Thread IDs are integers. Pass them as integers (Pydantic enforces this in `TelegramConfig`). Sending to a non-existent thread returns silently from Telegram's API — the bot will log the failure but not retry.

---

## 28.2 `BookSmartBot` — Construction and Lifecycle

**File:** `src/booksmart/telegram/bot.py`

`BookSmartBot.__init__` is wired in `main.py` stage 11 with **all** thread IDs and runtime-mutable input defaults:

```python
bot = BookSmartBot(
    token=tg_config.bot_token,
    group_id=tg_config.group_id,
    liquidity_thread_id=tg_config.liquidity_thread_id,
    key_levels_thread_id=tg_config.key_levels_thread_id,
    buysell_thread_id=tg_config.buysell_thread_id,
    signals_thread_id=tg_config.signals_thread_id,
    vpin_thread_id=tg_config.vpin_thread_id,
    delta_thread_id=tg_config.delta_thread_id,
    spoofing_thread_id=tg_config.spoofing_thread_id,
    hedging_thread_id=tg_config.hedging_thread_id,
    large_trades_thread_id=tg_config.large_trades_thread_id,
    absorption_thread_id=tg_config.absorption_thread_id,
    monitoring_thread_id=tg_config.monitoring_thread_id,
    uoa_thread_id=tg_config.uoa_thread_id,
    briefs_thread_id=tg_config.briefs_thread_id,
    news_thread_id=tg_config.news_thread_id,
    large_trade_min_size=tg_config.large_trade_min_size,
    liquidity_bucket_ticks=fixed_bucket_ticks,
    key_level_bucket_ticks=heatmap.config.cluster_ticks,
    price_tick_size=heatmap.config.tick_size,
    on_key_level_bucket_ticks_update=heatmap.set_cluster_ticks,
    orchestrator=orchestrator,
    killzone_scheduler=killzones,
)
```

`start()` builds a `python-telegram-bot` `Application`, registers a `MessageHandler(text_filter, self._handle_thread_input)`, calls `application.initialize()` + `application.start()`, and starts long-poll updater. The bot is bidirectional: outbound for fan-out, inbound for runtime-mutable filter inputs (§28.4).

`stop()` cancels the updater, stops the application, and calls `application.shutdown()`. Both `start()` and `stop()` are idempotent — calling `start()` when already running, or `stop()` without `start()`, is a no-op.

**Design Decision:** The bot owns no thread-fan-out logic of its own — every routing rule lives in `main.py`'s event subscriptions and snapshot loops. `BookSmartBot` is intentionally a thin transport. This keeps thread IDs and routing decisions colocated with the runtime topology rather than scattered across the bot module.

**Warning:** `BookSmartBot.start()` returns silently when `token` is empty — the bot is effectively disabled. This is intentional so that local development without a Telegram token can boot the rest of the system, but it means a missing token is not a startup error. Check the log line "Telegram bot token not set — bot disabled" if inbound or outbound traffic is unexpectedly silent.

---

## 28.3 Outbound Broadcast Methods

**File:** `src/booksmart/telegram/bot.py` (lines 320–373)

| Method | Target thread | Caller | Notes |
|---|---|---|---|
| `broadcast_signal(signal)` | Signals | `signal_generation_loop` | Accepts dict (formatted via `format_signal`) or pre-formatted str |
| `broadcast_signal_update(update)` | Signals | `SignalUpdated` event | Accepts SignalUpdated dataclass or str |
| `broadcast_buysell(text)` | Buy/Sell | `ProgramDetectionEvent` (≥ 0.8) | Plain text |
| `broadcast_program(text)` | Buy/Sell | Alias of `broadcast_buysell` for legacy callers |
| `broadcast_liquidity_snapshot(text)` | Liquidity | `liquidity_snapshot_loop` | |
| `broadcast_key_levels_snapshot(text)` | Key Levels | `liquidity_snapshot_loop` | |
| `broadcast_vpin(text)` | VPIN | `vpin_snapshot_loop` + `VPINAlert` | |
| `broadcast_vpin_alert(text)` | VPIN | Alias of `broadcast_vpin` |
| `broadcast_delta_snapshot(text)` | Delta | `delta_snapshot_loop` | |
| `broadcast_spoof(text)` | Spoofing | `LiquidityDynamicsEvent` SPOOF/STACKING/PULLING | |
| `broadcast_hedging(text)` | Hedging | `hedging_snapshot_loop` | |
| `broadcast_large_trade(text)` | Large Trades | `TradeEvent` (size filter) | |
| `broadcast_absorption(text)` | Absorption | `AbsorptionEvent` | |
| `broadcast_uoa(text)` | UOA | `UOASignalProvider.on_alert` | |
| `broadcast_brief(text)` | Briefs | `generate_market_brief` (pre-killzone, weekly, manual) | Auto-prepends `"GOLD MARKET BRIEF\n\n"` |
| `broadcast_news(text)` | News | Scheduled (breaking + weekly macro) | |
| `broadcast_monitoring(text)` | Monitoring | `MonitoringService` | |

All methods funnel into `_send_to_topic(thread_id, text, parse_mode=None)` which calls `Bot.send_message(chat_id=group_id, text=text, message_thread_id=thread_id)`. The `message_thread_id` kwarg is **omitted** when `thread_id == 1` (the supergroup's General topic).

**Parse mode:** `_send_to_topic` accepts an optional `parse_mode` kwarg but **none of the broadcast helpers pass one** — messages are sent as plain text. Formatters in `src/booksmart/telegram/formatters.py` produce ASCII-only output (no Markdown, no HTML). If you add a formatter that wants HTML rendering, pass `parse_mode="HTML"` explicitly into `_send_to_topic`; do not assume it is on by default.

**Failure handling:** `_send_to_topic` wraps the send in `try / except Exception` and calls `logger.exception("Failed to send to topic thread %d", thread_id)`. There is **no** retry, no exponential backoff, and no in-memory queue. A failed send is logged and dropped. Rate-limiting from Telegram (HTTP 429) is treated identically. If sustained drops are observed under high event load, the fix is to add a per-thread `asyncio.Queue` with a single async drain task — none currently exists.

**Warning:** Avoid double-sending. Some legacy aliases (`broadcast_program` → `broadcast_buysell`, `broadcast_vpin_alert` → `broadcast_vpin`) exist for backwards compatibility. Do not call both the alias and the canonical method for the same event — you will get duplicate messages in the same thread.

---

## 28.4 Runtime-Mutable Inputs (Inbound Thread Messages)

**File:** `src/booksmart/telegram/bot.py` — `_handle_thread_input` and friends

Three threads accept plain-text input from operators to mutate runtime filters without restarting BookSmart. The router `_handle_thread_input` checks the message's `chat.id` (must equal `group_id`) and `message_thread_id` and dispatches:

### 28.4.1 Large Trades thread → adjust `large_trade_min_size`

**Handler:** `_handle_large_trade_input`
**Accepted input:** Any positive integer string (e.g. `15`, `25`).
**Effect:** Sets `bot.large_trade_min_size`. The next `TradeEvent` whose `volume < large_trade_min_size` is silently dropped before broadcast.

The reply, posted as a thread reply, is one of:
- `"Large trade filter set to {N} contracts."` on success.
- `"Large trade filter unchanged. Send a positive whole number of contracts."` on parse failure.

### 28.4.2 Liquidity thread → adjust `liquidity_bucket_ticks`

**Handler:** `_handle_liquidity_input`
**Accepted input:** A bucket-width expression in either dollars (`2.5`, `$2.50`) or ticks (`25`, `25 ticks`, `25t`).
**Parse rules** (`_parse_bucket_ticks`):
- Suffix `tick(s)` or trailing `t` → explicit ticks.
- Leading `$` or a value containing `.` → dollars; converted via `value / price_tick_size` (default tick size 0.10).
- Bare integer → ticks.

**Effect:** Sets `bot.liquidity_bucket_ticks`. Used as the bucket-width parameter passed to `format_liquidity_snapshot` on the next snapshot tick.

### 28.4.3 Key Levels thread → adjust top-N or bin width

**Handler:** `_handle_key_levels_input`
**Accepted input** (in priority order):
1. `top 7` / `Top: 5` / `7 levels` → updates `bot.key_levels_top_n` (max levels rendered in the snapshot table).
2. Bucket-width expression (same rules as liquidity) → updates `bot.key_level_bucket_ticks` **and** propagates the new tick count into `LiquidityHeatmap` via the `on_key_level_bucket_ticks_update` callback wired in `main.py` (`heatmap.set_cluster_ticks`).

**Design Decision:** Operator inputs are accepted as natural-language-ish strings rather than slash commands. The cost is parser complexity; the benefit is that anyone with thread-write permission can change filters from a phone with no command memorisation. The parser is intentionally forgiving: malformed input replies with a hint and leaves state unchanged.

**Warning:** There is no permission gating. Any group member with write access to those threads can mutate runtime filters. Treat the supergroup as a privileged operations surface and gate membership accordingly.

---

## 28.5 Scheduled Snapshot Loops

**File:** `src/booksmart/main.py`

Four asyncio tasks fan out indicator state to Telegram on a cadence that doubles inside an active killzone. Each loop:
1. Polls every 30 seconds.
2. Calls `_snapshot_due()` (or `_hedging_snapshot_due()` for hedging) with killzone-active and outside-killzone interval values.
3. Formats and broadcasts only when the cadence threshold has elapsed.
4. Wraps the work in `try / except` so a single render failure does not kill the loop.

| Loop | Killzone interval | Outside interval | Formatter | Thread |
|---|---:|---:|---|---|
| `liquidity_snapshot_loop` | 5 min (300s) | 30 min (1800s) | `format_liquidity_snapshot` + `format_key_levels_snapshot` | Liquidity + Key Levels (both per tick) |
| `vpin_snapshot_loop` | 10 min (600s) | 30 min (1800s) | `format_vpin_snapshot` | VPIN |
| `delta_snapshot_loop` | 5 min (300s) | 30 min (1800s) | `format_delta_snapshot` | Delta |
| `hedging_snapshot_loop` | 10 min (600s) | 60 min (3600s) | `format_hedging_pressure` | Hedging |

Hedging uses a longer outside-killzone interval because the underlying `HedgingPressureUpdate` event itself fires at most once per options-engine cycle (every 30 minutes); an aggressive Telegram cadence would produce duplicate text.

`liquidity_snapshot_loop` is the only loop that fans into **two** threads on a single tick — Liquidity (a wide bucketed snapshot) and Key Levels (a top-N table). They share the same key-level computation but render differently.

---

## 28.6 Event-Driven Telegram Fan-Out

**File:** `src/booksmart/main.py` — event subscriptions

Six event types are forwarded to Telegram via direct `event_bus.subscribe` callbacks (closures over `bot`):

| Event | Filter | Handler | Thread |
|---|---|---|---|
| `SignalUpdated` | none | `on_signal_update` → `broadcast_signal_update` | Signals |
| `ProgramDetectionEvent` | `confidence >= 0.8` | `on_program` → `broadcast_buysell` | Buy/Sell |
| `HedgingPressureUpdate` | none | `on_hedging` (cached, then drained by `hedging_snapshot_loop`) | Hedging |
| `VPINAlert` | none | `on_vpin_alert` → `broadcast_vpin` | VPIN |
| `TradeEvent` | `volume >= bot.large_trade_min_size` | `on_large_trade` → `broadcast_large_trade` | Large Trades |
| `LiquidityDynamicsEvent` | `event_type in {SPOOF, STACKING, PULLING}` | `on_liquidity_dynamics` → `broadcast_spoof` | Spoofing |
| `AbsorptionEvent` | none | `on_absorption` → `broadcast_absorption` | Absorption |

`HedgingPressureUpdate` is the only event that does not fan out immediately. The handler caches the event in a closure variable (`latest_hedging_event`) and `hedging_snapshot_loop` reads it on its cadence. This deduplicates rapid back-to-back updates within a single options cycle.

`UOASignalProvider` fires its own callback chain (configured in `main.py` stage 7b) which awaits `bot.broadcast_uoa` directly — UOA does not flow through `event_bus.subscribe`.

---

## 28.7 Brief Generation Triggers

**File:** `src/booksmart/main.py` — `generate_market_brief` and `manual_brief_trigger_loop`

Three independent triggers can call `generate_market_brief()`:

1. **Scheduled pre-killzone** — APScheduler date jobs registered by `briefs/scheduling.py:rebuild_pre_killzone_brief_jobs` fire 300 seconds (`lead_seconds=300`) before each killzone start. The rebuild job runs at startup and daily at 00:01 UTC (cron job `pre_killzone_brief_rebuild`).
2. **Weekly recap** — Friday 18:45 (DST) / 19:45 (standard) UTC via cron jobs `weekly_brief_dst` / `weekly_brief_std`. Reads the week's daily briefs from SQLite via `get_briefs_for_week` and asks `orchestrator.generate_weekly_brief` to produce the recap.
3. **Manual file trigger** — `manual_brief_trigger_loop` polls a trigger file every `MANUAL_BRIEF_TRIGGER_POLL_SECONDS` (default 2). If the file exists, its contents are normalised into a reason string (≤160 chars) and `generate_market_brief(killzone_name="MANUAL", trigger_source=f"manual_file:{reason}")` is invoked. The file is then deleted.

Default trigger file: `{DATA_ROOT}/runtime_triggers/brief_now.txt`. Override via `MANUAL_BRIEF_TRIGGER_FILE`. Disable polling entirely by setting `MANUAL_BRIEF_TRIGGER_ENABLED=false`.

A single `asyncio.Lock` (`brief_generation_lock`) serialises all three sources so two triggers cannot race the AI provider concurrently.

**Warning:** The manual-file trigger reads the file once per poll cycle and deletes it immediately after, even if generation fails downstream. If `orchestrator.generate_brief` returns `None`, the trigger is **lost** — there is no automatic retry. Re-create the trigger file to retry.

---

## 28.8 Configuration

All Telegram-related variables and their defaults:

```env
TELEGRAM_BOT_TOKEN=<botfather_token>
TELEGRAM_API_ID=<telethon_id>           # Optional; for the news scraper, not the bot
TELEGRAM_API_HASH=<telethon_hash>       # Optional; for the news scraper
TELEGRAM_GROUP_ID=-1003872663727

# Thread IDs
TELEGRAM_SIGNALS_THREAD_ID=4
TELEGRAM_LIQUIDITY_THREAD_ID=1037
TELEGRAM_KEY_LEVELS_THREAD_ID=2350
TELEGRAM_VPIN_THREAD_ID=1035
TELEGRAM_BUYSELL_THREAD_ID=1033
TELEGRAM_DELTA_THREAD_ID=1041
TELEGRAM_SPOOFING_THREAD_ID=1043
TELEGRAM_HEDGING_THREAD_ID=1046
TELEGRAM_LARGE_TRADES_THREAD_ID=1039
TELEGRAM_ABSORPTION_THREAD_ID=1050
TELEGRAM_MONITORING_THREAD_ID=1
TELEGRAM_UOA_THREAD_ID=2
TELEGRAM_BRIEFS_THREAD_ID=3
TELEGRAM_NEWS_THREAD_ID=2353

# Runtime-mutable defaults (overridden via thread inputs at runtime)
TELEGRAM_LARGE_TRADE_MIN_SIZE=10
TELEGRAM_LIQUIDITY_BUCKET_TICKS=30
```

`TELEGRAM_API_ID` and `TELEGRAM_API_HASH` are consumed by the standalone news scraper (Telethon-based), **not** by `BookSmartBot`. The bot uses only `TELEGRAM_BOT_TOKEN`.

See Section 34 — Configuration Reference for the canonical table of every environment variable.

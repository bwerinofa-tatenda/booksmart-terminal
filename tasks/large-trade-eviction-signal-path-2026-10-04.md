STATUS: COMPLETE. Facts 1 to 3 are mechanism; fact 4 is measured. Nothing edited outside this file.
LAST UPDATED: 2026-10-04T10:52:23Z (pasted from `(Get-Date).ToUniversalTime().ToString("o")`)
TOOLS: PowerShell (the first `Bash` call for `git rev-parse HEAD` returned empty; the PowerShell re-run printed the sha), Read, Grep, psql through `docker compose exec`, three throwaway Python scripts in the scratchpad (`measure3.py`, `analyze.py`, `measure.py`)
REVISION: 56b674d38b7b2abbb595a698bd47e361c7de99db (`git rev-parse HEAD`, PowerShell). Every `file:line` is against this sha. `git status --short -- src config skills` printed nothing at the end of the run.
DONE: facts 1 to 4
NEXT: none for this task. Open items below.
OPEN: see "Open items" at the end.

# Do evicted trades also drop out of the signal path's large-trade dimension?

**Answer.** Yes. The alert row and the signal path's dimension are fed by one object, `LargeTradeTracker`, which only sees trades the feed queue hands to `process_feed`. A trade evicted from the queue never reaches it, so it is lost to both. The stored data shows the effect on what the signal path actually read: the tracker's "latest large print" was older than the tape's latest in 21 to 23% of ES attempts and 26 to 32% of NQ attempts over the three cash sessions (GC's two healthy sessions: 0 of 52); for NQ the newer prints were mostly never alerted, for ES 09-30 they were all alerted later (lag). Two of the five cash-session signals that carry a `LARGE_TRADE` trigger took a stale alert while newer, opposite-side prints sat on the tape with no alert.

## Fact 1. The path of a trade from the queue

All **mechanism** (read from the code, not run).

1. The bridge publishes `rithmic.trade.{symbol}.{exchange}`. `NatsFeed` subscribes with `cb=self._on_tick_message` (`src/booksmart/feeds/nats_feed.py:485-492`).
2. `_on_tick_message` deserializes, assigns the feed's own `trade_id` (`f"{instrument}:{ts}:{self._trade_seq}"`, `nats_feed.py:1180-1182`) and calls `_enqueue_event` (`nats_feed.py:1186`).
3. `_enqueue_event` puts on `self._event_queue`, `asyncio.Queue(maxsize=50_000)` (`nats_feed.py:336`). On `QueueFull`, a BBO is shed at the door (`nats_feed.py:1208-1210`); every other type, a trade included, evicts the **head** of the queue with `get_nowait()` (`nats_feed.py:1213`) and then enqueues itself. The evicted head is the oldest event of any type, so a trade is lost when it was the oldest item in a full queue, whatever type arrives. The count is `_dropped_from_queue_by_type` (`nats_feed.py:1214-1216`).
4. The only consumer is `process_feed` in `src/booksmart/main.py:6571`, through `stream_with_idle_ticks(feed)` (`main.py:6643`; `feeds/idle_ticks.py:17-25` uses `feed.stream_batched` when the feed has it, and `NatsFeed` does at `nats_feed.py:550`). For a `TradeEvent` it publishes the event on the bus (`main.py:6670`), calls `large_trades.on_trade(event)` (`main.py:6671`), publishes the alert (`main.py:6684`) and the follow-through alerts (`main.py:6685-6697`).
5. (a) The alert row. `event_bus.subscribe(LargeTradeAlert, _persist_large_trade_alert)` (`main.py:1800`) writes `public.large_trade_alerts` through `batch_writer.add("large_trade_alerts", ...)` (`main.py:1711-1717`). The alert exists only if the tracker saw the trade, so an evicted trade makes no alert row and no Telegram or chart alert (`main.py:1799`).
6. (b) The signal path reads **the tracker's in-memory state, not the database**. `ContextEngine.build_context` sets `context["large_trades"] = self.large_trade_tracker.get_state(instrument, now=now)` (`src/booksmart/ai/context_engine.py:150-151`). The tracker is the `large_trades` object built at `main.py:2848` and passed as `large_trade_tracker=large_trades` at `main.py:3385`. `get_state` returns `recent_alerts` from `self._recent_alerts`, a `deque(maxlen=recent_alert_limit)` (`src/booksmart/indicators/large_trades/tracker.py:53`, `:145-176`), with `recent_alert_limit: 10` in all three templates (`config/templates/gc-default.yaml:43`, `es-draft.yaml:46`, `nq-draft.yaml:46`). It also returns `recent_followthroughs`, `active_followthrough_windows`, `trades_seen` and the `last_seen_trade_*` fields (`tracker.py:171-192`).
7. That state has four readers on the signal path:
   - The mechanical dimension `classify_large_trades(ctx)` (`src/booksmart/ai/mech_dimensions.py:851`, registered at `:1069`). It takes `max(alerts, key=_alert_ts)` of `recent_alerts` as the latest print (`:888`). Its docstring says the tracker applies an alert window (`:868-869`), but `get_state` filters by instrument only (`tracker.py:153-157`), so the "latest print" has no age limit. Read from the code; fact 4 shows it older than the tape's.
   - The trigger: `_check_large_trades` appends `LARGE_TRADE:{side}:{size}` from `recent[-1]` (`src/booksmart/signals/trigger.py:206-219`, called at `:80`). The stored `trigger` strings such as `LARGE_TRADE:BUY:35` come from here.
   - The bias tracker: `_eval_large_trade` is true if any alert in `recent_alerts` has the wanted side (`src/booksmart/signals/bias_tracker.py:692-701`), and `last_seen_trade_price` is a fallback reference price (`bias_tracker.py:410-423`, `signals/construction.py:433-443`).
   - The history specialist reads `LargeTradeFollowThroughModel` rows from the database (`ai/specialists/history.py:432-454`). Those rows are written from the tracker's follow-through windows, which accumulate volume per trade the tracker sees (`tracker.py:117`, `_accumulate_followthroughs` at `:229`), so an evicted trade also leaves a window short of volume. Not measured.
8. After a process restart the deque is reseeded from the last 10 rows of `public.large_trade_alerts` (`src/booksmart/backfill/seeder.py:431-460`), so a persisted alert gap is also a seeded-state gap.

## Fact 2. Which writer stores `public.trades`

**Mechanism.** It is a separate NATS subscription, not behind the queue.

- `CaptureRecorder.connect()` opens its own `nats.connect(...)` (`src/booksmart/recorder/capture.py:243`) and subscribes to `self._tick_subject("trade")` with `cb=self._on_trade_message` (`capture.py:251-252`, `:266-271`).
- `_on_trade_message` builds the row (`_trade_row`, `capture.py:375-409`, `"source": "live"` at `:408`) and calls `self._batch_writer.add("trades", row)` (`capture.py:324`). Nothing in that path touches `NatsFeed._event_queue`.
- It makes its own `trade_id` from its own counter (`capture.py:396-397`), and the feed makes another (`nats_feed.py:1181-1182`). That is why `trade_id` joins return nothing.
- Why it is complete where the tracker isn't, **mechanism**: its callback decodes and calls `batch_writer.add`, with no bounded queue to evict from in this module, while the feed's callback feeds a 50,000-event queue drained by a consumer that also runs the whole indicator chain per event (`main.py:6668-6715`). The recorder is still subject to NATS's per-subscription pending limit (`_TICK_PENDING_MSGS_LIMIT`, `capture.py:269`), which I did not measure. That the tape is complete is the parent task's M3 result and fact 4 below.

## Fact 3. Other consumers behind the same queue

**Mechanism.** All run inside the one `process_feed` loop, per trade event, so each loses the trades the tracker loses (`src/booksmart/main.py`):

| Consumer | Line | Note |
|---|---|---|
| Event bus publish of the `TradeEvent` | `main.py:6670` | Subscriber of `TradeEvent`: `episodes/runner.py:345` (`event_bus.subscribe(TradeEvent, self.on_trade)`) |
| `LargeTradeTracker.on_trade` | `main.py:6671` | The question |
| `absorption.on_trade` | `main.py:6698` | |
| `delta.on_trade` | `main.py:6699` | |
| `volume_profile.on_trade` | `main.py:6700` | |
| `svi.on_trade` | `main.py:6701` | |
| `level_reaction_monitor.on_trade` | `main.py:6702` | |
| `heatmap.on_trade` | `main.py:6706` | |
| `orchestrator.check_signal_levels` (TARGET_HIT, STOP_HIT crossing) | `main.py:6711-6715` | |

Not behind the queue, **mechanism**:
- Candles. `BarFeed` has its own NATS connection (`feeds/bars/feed.py:79`) and subscribes to `rithmic.bars.live.{symbol}.{exchange}` (`feeds/bars/feed.py:126-127`), and the candle reader is `indicators/candles/reader.py:158`. I did not trace the reader past that, so "candles don't lose evicted trades" rests on the bar subscription alone.
- The recorder (fact 2).
- Options trades: separate feeds (`main.py:3178-3232`).

Also gated before the tracker, **mechanism**: a trade outside `market_data_allowed(event_timestamp)` is counted in `trades_skipped_market_gate` and skipped (`main.py:6658-6661`), and one that predates the recorder's capture boundary is skipped silently (`main.py:6662-6666`). Either gives tape above alerts without eviction.

## Fact 4. Measurement: what the signal path read, against the tape

All numbers **measured** on 2026-10-04 against stored history. Scope: cash sessions 13:30Z to 20:00Z of 2026-09-30, 10-01 and 10-02 (all three dates are in daylight time, so this is 09:30 to 16:00 ET), contracts ESZ6, NQZ6, GCZ6, floors ES 25, NQ 15, GC 20.

### Which columns carry the dimension

- `booksmart_data.signals` and `signal_attempts` have **no** large-trade column. `information_schema.columns` for both returns 8 and 27 columns, none named for it.
- Attempts carry it inside `signal_attempts.context_payload` (bytea, gzipped JSON, `signals/attempts.py:73-94`), key `large_trades`, which is the tracker's `get_state` output as the signal path received it. All 535 attempts per product in 2026-09-29 to 10-02 have a payload.
- Signals carry it only as the `trigger` text (`LARGE_TRADE:BUY:35`), and `payload.specialist_panel_id` links a mech signal to its dimension finding.
- The dimension's verdict is stored in `booksmart_data.staging_specialist_findings` (`specialist_key = 'large_trades'`; the `staging_` prefix is only the table's name, it holds rows to 2026-10-02 20:00Z). About 6 to 8 rows per product-session in these nine sessions, all TWO_SIDED or NEUTRAL (DEFER or "absorption_at_levels_absent"). None is CONTINUATION or ABSORBED. That is too few rows, with no per-print link, to attribute to eviction, so I measured the input (`context_payload`) instead of the verdict.

### Method

For each attempt in the window that was not SKIPPED (the skipped ones carry no `large_trades` key, see the bias note), decode `context_payload`, take the context's own `timestamp` as T, and compare the tracker's `recent_alerts` with `public.trades` (`source = 'live'`) at or above the floor and at or before T. A tape print counts as "alerted" if `public.large_trade_alerts` holds a row with the same `instrument`, `ts`, `trade_volume` and `price`. **That is a key match, not an identity join** (the two `trade_id`s differ, fact 2): two prints with the same microsecond, size and price would both match. The unmatched count is not inflated by that, so the tables below use unmatched. The parent task's statement that the tables can't be joined holds for `trade_id`; this key works for most prints.

### Result 1: the tape against the alerts, per cash session, by print

Query: `public.trades t left join public.large_trade_alerts a on (instrument, ts, volume = trade_volume, price)`, floor prints in 13:30Z to 19:59Z.

| Product | Date | Tape prints at floor | With no alert row | Share lost |
|---|---|---|---|---|
| ES | 09-30 | 872 | 0 | 0% |
| ES | 10-01 | 709 | 19 | 2.7% |
| ES | 10-02 | 609 | 98 | 16.1% |
| NQ | 09-30 | 219 | 51 | 23.3% |
| NQ | 10-01 | 170 | 39 | 22.9% |
| NQ | 10-02 | 122 | 62 | 50.8% |
| GC | 09-30 | 14 | 1 | 7.1% |
| GC | 10-01 | 9 | 1 | 11.1% |
| GC | 10-02 | 25 | 7 | 28.0% |

### Result 2: how many of all trades the tracker saw

Sum over consecutive 10-minute attempt pairs of the tracker's `trades_seen` delta (every trade it processed) against all `source = 'live'` prints of the contract in the same 10 minutes. Pairs next to a SKIPPED slot are missing, so this is a sample.

| Product | Date | Tracker saw / tape |
|---|---|---|
| ES | 09-30 | 0.994 |
| ES | 10-01 | 0.949 |
| ES | 10-02 | 0.879 |
| NQ | 09-30 | 0.809 |
| NQ | 10-01 | 0.565 |
| NQ | 10-02 | 0.523 |
| GC | 09-30 | 0.999 |
| GC | 10-01 | 0.988 |
| GC | 10-02 | 0.854 |

Plausibility: for NQ the missing trades over the paired windows are 31,930 + 170,488 + 150,824 = 353,242, under the parent task's 527,598 trade evictions since 2026-09-30 (that count covers all hours of three-plus days). This agrees in size with eviction; it doesn't prove it (see OPEN).

### Result 3: what the signal path was handed, against the tape at the same moment

Per attempt, the tracker's latest alert in `recent_alerts` against the tape's latest floor print up to T. "Tape newer" means the tape has a floor print more than 2 s after the tracker's latest alert.

| Product | Date | Attempts read | Tape newer | Of the newer prints: alerted later (lag) | Of the newer prints: never alerted | Latest side differs | Both-sides flag differs (what TWO_SIDED turns on) |
|---|---|---|---|---|---|---|---|
| ES | 09-30 | 23 | 5 | 12 | 0 | 3 | 0 |
| ES | 10-01 | 29 | 6 | 16 | 4 | 3 | 1 |
| ES | 10-02 | 40 | 9 | 24 | 7 | 6 | 1 |
| NQ | 09-30 | 23 | 7 | 10 | 15 | 3 | 1 |
| NQ | 10-01 | 28 | 9 | 2 | 64 | 5 | 0 |
| NQ | 10-02 | 38 | 10 | 3 | 70 | 7 | 9 |
| GC | 09-30 | 23 | 0 | 0 | 0 | 0 | 0 |
| GC | 10-01 | 29 | 0 | 0 | 0 | 0 | 0 |
| GC | 10-02 | 40 | 5 | 1 | 9 | 3 | 0 |

The prints counted in the middle columns repeat across consecutive attempts (the tape side is the last 10 prints), so read them as a direction, not a count of distinct prints.

**What a session with no eviction returns for the same query.** GC 09-30 and 10-01 (52 attempts): tape newer 0, latest side differs 0, flag differs 0, tracker saw 0.999 and 0.988 of the tape. Those two sessions are the healthy case, and the table's zero rows for GC are that, not an absence of data. **GC 10-02 is not a control**: it had loss itself (7 of 25 prints, `trades_seen` ratio 0.854). The cleanest session against loss is ES 09-30 (0 of 872 prints lacking an alert), and it still shows 5 attempts of 23 with a newer tape print; all 12 of those newer prints were alerted later. So ES 09-30 shows **lag without loss**: the consumer ran behind the tape and caught up. That is a second way the dimension reads old data without a trade being lost, and the "tape newer" column mixes the two; "never alerted" is the loss column.

### Result 4: the signals themselves

Signals in the three cash sessions whose `trigger` carries `LARGE_TRADE` (`booksmart_data.signals`, generated 13:30Z to 20:30Z): five, all on 10-02, none on ES. For each, the tape's floor prints before the signal and whether each has an alert row:

| Signal | Trigger | What the trigger matches on the tape | Newer floor prints on the tape since | Verdict |
|---|---|---|---|---|
| GC 14:10:04Z, SHORT | SELL:20 | SELL 20 at 13:52:04.576 (alerted) | BUY 27 at 14:03:27 and BUY 22 at 14:04:34, neither alerted | Stale: the latest large print was the opposite side |
| GC 15:00:03Z, SHORT | BUY:35 | BUY 35 at 14:53:25.649 (alerted) | none | Matches the tape |
| GC 16:00:02Z, SHORT | SELL:30 | SELL 30 at 15:33:21.221 (alerted) | none | Matches the tape |
| GC 16:40:00Z, SHORT | BUY:25 | BUY 25 at 16:24:59.795 (alerted) | none | Matches the tape |
| NQ 15:10:12Z, SHORT | SELL:48 | SELL 48 at 14:46:54.775 (alerted) | 10 floor prints 14:52 to 15:09, none alerted, including SELL 47 at 14:57:20 and four BUYs after it | Stale by 23 minutes, with newer prints mostly on the other side |

Two of five signals read a stale alert. **observed** (n = 5, one session); it is a count of cases, not a rate. The direction of those two signals followed the stale print.

## Competing explanations I can see (so the next step is chosen, not guessed)

For an unalerted tape print the data separates "never reached the tracker" from "reached it and was late" (the lag column), and it doesn't separate these three causes of "never reached it":
1. Eviction from the feed's queue (`nats_feed.py:1213`), which the parent task counted at 527,598 trades on NQ.
2. A drop at the NATS subscription's pending limit before the queue (`nats_feed.py:1100-1108` logs a slow-consumer line; `_TICK_PENDING_MSGS_LIMIT` at `nats_feed.py:490`). I read no log for it.
3. The market-hours and capture-boundary gates (`main.py:6658-6666`), which the parent task didn't look at either.

The size agreement in result 2 favours 1, but it is a sum over sessions and not per print.

## Open items

| Item | Status |
|---|---|
| Per-print attribution among causes 1 to 3 above | Not measured. Needs `opus-diagnoser` if the operator wants the cause per lost print; the question asked (is the signal path hit) doesn't need it, because all three sit before `LargeTradeTracker.on_trade`. |
| Selection bias in this sample | 17, 11 and 0 slots on ES, 17, 12 and 1 on NQ, 17, 11 and 0 on GC (09-30, 10-01, 10-02) were SKIPPED (09-30, 10-01, 10-02). The one SKIPPED context I decoded says `skip_reason: BRIDGE_FEED_STALE` (`main.py:723-754`); I did not decode the rest. Skipped slots carry no `large_trades` key, so the dimension was never evaluated there, and the worst feed hours are probably among them. The eviction effect on emitted signals is therefore understated here. Not measured which hours they were. |
| The `recent_alerts` age | `classify_large_trades` and `_check_large_trades` apply no age limit to the alert they take as latest (fact 1, item 7). Result 4's NQ signal used a 23-minute-old alert. Whether that is intended is a decision for the operator and not measured against what the specialist prompts assume. |
| Follow-through windows and the history specialist | Read from code only (fact 1, item 7); no measurement of how short of volume the windows run. |
| D622's batched consumer | Live since 2026-10-04 09:47Z with the market closed, so every row above predates it. The same four queries on 2026-10-05's cash session are the before-and-after, with ES 09-30 (lag, no loss) and GC 09-30 and 10-01 (neither) as the in-sample comparisons. The tables above came from three throwaway scripts in the scratchpad; the queries are in this report. |
| Candles not traced past the bar subscription | One line (fact 3). |

## Checked by the dispatching session, 2026-10-04

Added after the report came back; everything above is the investigator's.

| Claim | Check | Result |
|---|---|---|
| The dimension takes the newest of `recent_alerts` with no age limit | Read `mech_dimensions.py:851-888`, `tracker.py:145-192` and `trigger.py:206-219` at `56b674d3` | Confirmed. `get_state` filters by contract only. It does return `last_alert_age_seconds`, and the prompt builder and the freshness label read it (`context_engine.py:628-636`); the mechanical dimension and the trigger don't. |
| Whether that is a defect | `docs/mech-dimension-feasibility.md` section 6 | Not on the record as one. The feasibility table calls the last ten alerts "the window", so the docstring's "alert window" is a count of alerts, not a span of time. It is a design question for the signal path, and it stays open. |
| Result 1's counts | `tasks/queue-overflow-diagnosis-2026-10-04/tape-vs-alerts.sql`, run for 2026-09-30 to 2026-10-02 | The loss column reproduces for ES and NQ (0, 19, 98 and 51, 39, 62). The tape column is lower: ES 860, 705, 607 and NQ 219, 168, 122. On ES 09-30 the tape holds 860 floor prints with 854 distinct keys, and a plain join returns 872 rows, so the report's tape column counts joined rows. GC returns 0, 0 and 7 lost, where the report has 1, 1 and 7; I didn't trace that difference. The shares barely move, and the committed query is the one to re-run on 2026-10-05. |

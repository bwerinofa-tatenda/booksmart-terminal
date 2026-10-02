# Reading the tape research (against 777361c0)
STATUS: complete

Scope: nodes svi, delta, liq, vp, absorb, ice, large, conc, uoa, kz, and the spine nodes runtime
and bus. Every verdict below rests on a file I opened at `777361c0` or a grep over `src/booksmart`.
Paths are relative to the repo root; `main.py` means `src/booksmart/main.py`. Line numbers are
against `777361c0` and are hints for a later tree.

Tally: 30 claims hold, 21 changed, 6 gone, 2 can't tell from the tree. 12 edges hold, 9 changed or
gone.

---

## Node: runtime (the runtime, `src/booksmart/main.py`)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| The stream loop passes each trade straight to large-trade, absorption, delta, volume-profile, signed-imbalance, level-reaction and heatmap | holds, order now confirmed | Order per trade: publish the trade on the bus, `large_trades.on_trade`, `absorption.on_trade`, `delta.on_trade`, `volume_profile.on_trade`, `svi.on_trade`, `level_reaction_monitor.on_trade`, `heatmap.on_trade`, then `orchestrator.check_signal_levels` | `main.py:6688-6735` |
| Indicators are called directly, not fed from the bus | changed (needs a qualifier) | True for the seven above. Three consumers ARE bus-fed: the flow-absorption detector (off `DeltaUpdate` and `LargeTradeFollowThroughAlert`), the level-reaction monitor's flow input (off `SVIUpdate`, `LiquidityMarkerEvent`, `AbsorptionEvent`, `SweepEvent`), and the episode runner (off nine classes) | `main.py:5393-5412`, `1616-1634`, `5359-5364`; `episodes/runner.py:340-348` |
| Book updates go to the order book, heatmap and level reaction | holds | Order-book event: `order_book.process_mbo_event`, `heatmap.on_mbo_event`, `heatmap.on_book_update`, `level_reaction_monitor.on_book`. Snapshot: `order_book.replace_mbp_levels`, `heatmap.on_book_update`, `level_reaction_monitor.on_book`. Quote: publish, `order_book.update_bbo` | `main.py:6737-6759` |
| It starts the socket server and monitoring | holds | `await ws_server.start()`; `monitoring.run_loop()` task | `main.py:6489`, `6851` |
| It starts "the scheduler" | changed | There is no scheduler object with its own timer. `KillzoneScheduler` is a clock lookup; main.py polls it every 30 s from `session_monitor` and `killzone_ws_loop` | `killzones/scheduler.py` (whole file); `main.py:6077`, `5904`, `6830`, `6843` |
| It builds every object and wires them together | holds | Bus at 2508, indicators 2673-2851, context engine 3377-3389, bot 3659-3686, tasks 6780-6863 | `main.py` as cited |
| "Nearly forty objects" | can't tell from the tree | A count depends on what counts as an object. Don't carry the number; say "every indicator, feed, store and loop" | n/a |
| The loop only runs while the market-hours gate allows | holds | `market_data_allowed()` gates the loop body; a feed watchdog and a 1 s idle tick sit beside it | `main.py:6663-6687`, `6781-6782` |

Not in the node and true today: after a feed reconnect or a contract roll, main.py resets every
indicator (`reset_market_runtime_state`, `main.py:6156-6192`; `_on_instrument_change`,
`main.py:2857-2936`). About twenty background loops run beside the stream loop
(`main.py:6830-6863`): session monitor (30 s), liquidity snapshot (600 s), level-reaction tracking
(15 s), absorption finalize (10 s), SVI and delta snapshots, hedging snapshot, regime (5 s), book
snapshot (10 s), volume profile (30 s), session frame (30 s), regime transitions (15 s),
monitoring.

Edges: feeds→runtime holds. runtime→svi, →delta, →vp, →absorb, →large (on_trade) hold.
runtime→liq (on_book) holds and also carries on_trade. **runtime→conc is gone** (the loop never
calls the clusterer; see conc). **runtime→ice is gone** (see ice). bars→runtime holds: the bar
series is built at `main.py:2683-2708` and feeds delta's return and range providers, flow
absorption and the candle reader. Missing edge: runtime→bus "every trade and quote"
(`main.py:6690`, `6738`). Missing edge: runtime→orch "check signal levels on every print"
(`main.py:6735`).

Proposed text changes:

- does: "The process that builds everything and runs the main loop. Every trade and every book
  update from the feed passes through here, and it hands each one directly to the indicators in a
  fixed order. It also runs about twenty timed loops beside the stream: snapshots, session changes,
  finalizing absorption, regime checks and health monitoring."
- built: "`python -m booksmart` runs `main.py`. `process_feed` reads the feed and, for each trade,
  publishes it on the bus and then calls large trades, absorption, delta, volume profile, signed
  volume imbalance, level reaction and the heatmap, in that order, then asks the orchestrator to
  check open signals against the print. Book events go to the order book, the heatmap and level
  reaction. The loop body runs only inside market hours. A reconnect or a roll resets every
  indicator."
- cond: keep the three existing entries only if another leg confirms them; none of my reads
  contradicts them. Add `note`: "Direct calls in, events out. Three consumers are fed from the bus
  instead: flow absorption, level reaction's flow inputs, and the episode runner."

---

## Node: bus (the event bus, `src/booksmart/core/event_bus.py`)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| A small in-process publish and subscribe keyed by event class | holds | `subscribe`, `unsubscribe`, `publish` (sync handlers inline, async handlers awaited together), `publish_sync` (fire and forget, dropped with a warning when no loop runs), `subscriber_count`, `clear`. 105 lines | `core/event_bus.py:1-105` |
| The socket server, the persistence writer and the Telegram bot subscribe | changed | Seven subscriber groups: the socket server (22 classes), main.py's persistence handlers, main.py's Telegram handlers, the episode runner (9 classes), episode emission (`EpisodeArmed`), the unusual-options signal provider (`UOAEvent`), flow absorption (`DeltaUpdate`, `LargeTradeFollowThroughAlert`), plus single handlers for regime transitions and feed reconnects | `websocket/server.py:110-142`, `460-463`; `main.py:1796-1822`, `5366-5429`; `episodes/runner.py:340-348`; `signals/episode_emission.py:277`; `options/uoa/signal_provider.py:85` |
| "Around twenty classes" | changed | 22 classes reach the socket server; about 30 distinct classes are published in total | `websocket/server.py:110-142`; grep `publish(_sync)?\(` over `src/booksmart` |
| "Three of the eight indicator publishers; all eight go through here" | changed | The count of eight included iceberg, which is gone. Publishers today: signed imbalance, delta, absorption, flow absorption, heatmap, dynamics, refill, level reaction, value-area acceptance, large trades (published by main.py on the tracker's behalf), options engine, orchestrator, episodes, regime transitions, the feeds, and main.py itself (trades, quotes, briefs, the session frame) | `svi/tracker.py:279,287`; `delta/tracker.py:545`; `absorption/detector.py:610,670,683`; `absorption/flow_absorption.py:157,236`; `liquidity/heatmap.py:298,334`; `liquidity/dynamics.py:514,556,756`; `liquidity/refill.py:460`; `liquidity/level_reaction.py:1111`; `volume_profile/acceptance.py:180,208`; `main.py:6690,6704,6717,6738,5921,3910` |
| cond: the order-book event has no subscriber | changed | Stronger: the loop never publishes `OrderBookEvent` or `OrderBookSnapshot` at all; they go straight to the order book and heatmap | `main.py:6741-6759` |
| cond: the options update is published and unsubscribed | holds | `OptionsUpdate` is published by the options engine; no `.subscribe(OptionsUpdate` anywhere | `options/engine.py:242,1457`; grep `.subscribe\(` over `src/booksmart` |

New `cond` facts: `LiquidityStateTransitionEvent` is published with no subscriber
(`liquidity/dynamics.py:556`). The Telegram handlers still subscribe for signed-imbalance alerts,
large trades, liquidity markers, absorption, sweeps and flow absorption, but every profile
whitelists only briefs, signals, news, monitoring and monitoring_critical, so those posts are
suppressed at the bot's send point (`config/profiles/gc.yaml:13-18`, `es-draft.yaml`,
`nq-draft.yaml`; `telegram/bot.py:332-333`).

Edges: svi→bus, delta→bus, liq→bus, absorb→bus, uoa→bus, orch→bus hold. bus→ws, bus→recorder hold.
bus→telegram holds as a subscription and is mostly silenced by the whitelist (only signal updates,
briefs and level reactions outside the suppressed scenarios reach a thread). Missing edges:
vp→bus (value-area acceptance), large→bus, refill→bus, bus→episodes, bus→flow absorption,
runtime→bus.

Proposed text changes:

- does: "The in-process message board. A component publishes an event of some class and every
  handler signed up for that class receives it. Indicators do not read from it: the runtime calls
  them directly. What crosses the bus is their output, on its way to the screen, the database, the
  episode tracker and Telegram."
- built: "`EventBus` in `core/event_bus.py`, about a hundred lines: `subscribe`, `publish`
  (awaits async handlers together) and `publish_sync` (fire and forget). The socket server signs
  up for 22 classes. main.py signs up the persistence and Telegram handlers. The episode runner,
  episode emission, the unusual-options signal provider and flow absorption sign up for their own
  inputs."
- cond: `note` "Order-book events never cross the bus; the loop hands them to the book and the
  heatmap directly." `dark` "The options update and the liquidity state transition are published
  and nobody listens." `note` "Telegram handlers are still signed up for most indicator alerts,
  but the delivery whitelist carries no thread for them, so nothing is posted."

---

## Node: svi (signed volume imbalance)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| Signed `(buy - sell) / total` per volume bucket | holds | `signed_imbalance` on the bucket | `indicators/svi/tracker.py:75-79` |
| Window mean, persistence, run length, flip rate, divergence | holds | `signed_pressure_short`, `signed_pressure_long`, `signed_pressure_ema`, `persistence_lag1`, `persistence_lag_k`, `run_length`, `sign_flip_rate`, `imbalance_dispersion`, `pressure_price_divergence`, `snr` | `indicators/svi/tracker.py:250-277` |
| Regime names (sample uses TRENDING_LONG) | holds | Eight labels: WARMING_UP, TRENDING_LONG, TRENDING_SHORT, DRIFT_LONG, DRIFT_SHORT, ABSORBING, CHOPPY, NEUTRAL | `indicators/svi/tracker.py:24-33` |
| Sample fields `signed_pressure_short`, `flow_regime`, `buckets_completed` | holds | All three are `SVIUpdate` fields | `indicators/svi/tracker.py:250-277` |
| Sample "gate 0.145" | changed | 0.145 is gold's `regime_pressure_threshold`. ES is 0.065 and NQ 0.075 | `indicators/svi/config.py`; `config/templates/es-draft.yaml:41`, `nq-draft.yaml:41` |
| "The Telegram thread still carries the legacy name VPIN" | gone | No thread exists. `TELEGRAM_VPIN_THREAD_ID` is a dead alias behind `TELEGRAM_SVI_THREAD_ID`, set nowhere, and no profile whitelists a signed-imbalance thread, so alerts are not posted | `config.py:402`; `products/profiles.py:53`; `config/profiles/gc.yaml:13-18` |
| "There is no vpin directory" | holds | `ls src/booksmart/indicators`: absorption, candles, concentration, delta, large_trades, liquidity, svi, volume_profile | command |
| cond note: the warm-up gate is not hardcoded | holds | `warm_up_buckets` 20 and `directional_min_buckets` 5 are config fields the template can move | `indicators/svi/config.py`; `tracker.py:522-588` |
| cond note: seeding depth is clamped by a separate window | holds | The seeder replays `warm_up_buckets x bucket_volume` of tape, bounded by its own lookback start | `backfill/seeder.py:600-647` |
| cond warn: not VPIN; alternating buckets read CHOPPY | holds | CHOPPY needs short pressure under `neutral_threshold` plus a high flip rate or low persistence | `indicators/svi/tracker.py:522-588` |

Not in the node and true today: the regime the system reports is a confirmed one. A new label must
hold for three bucket closes (two when it escalates, one out of WARMING_UP), and a new direction
enters as DRIFT before it can become TRENDING. The raw label is published beside it as
`instant_regime`.

Edges: runtime→svi, svi→ctx (`ai/context_engine.py:143`), svi→bus hold. Missing: svi→level
reaction through the bus (`main.py:5359-5364`).

Proposed text changes:

- built, replace the Telegram sentence with: "Nothing is posted to Telegram: no profile carries a
  thread for it. `TELEGRAM_VPIN_THREAD_ID` survives only as an unused alias; there is no vpin
  directory and no VPIN calculation."
- built, add: "The reported regime is confirmed: a new label must hold for three bucket closes
  (two when it is an escalation) before it replaces the old one."
- sample: label the gate "0.145 (gold; ES 0.065, NQ 0.075)".

---

## Node: delta (delta and cumulative delta)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| Buy minus sell volume, bucketed and rolled | holds | One-second buckets; a `DeltaUpdate` is published at each second flush | `indicators/delta/tracker.py:545` |
| "Six rolling windows" | changed | Seven: 5m, 10m, 15m, 30m, 1h, 4h, 8h. The module docstring still says six. 12h and 24h rows carry returns only | `indicators/delta/tracker.py:162-169`, `179-180` |
| "Plus the session and killzone totals" | changed | Two running totals: session CVD, reset at each of the four session boundaries, and full-session CVD, reset when SYDNEY opens. There are no killzone totals | `main.py:6077-6128` (`delta.reset_session_cvd`, `delta.reset_full_session_cvd`) |
| Files: `indicators/delta/tracker.py` | holds, incomplete | The package also holds `price_regime.py`, `vol_regime.py`, `reward.py`; `get_regime_ladder` builds the regime ladder the regime-transition loop reads | `indicators/delta/tracker.py:572`; `main.py:6807` |

Edges: runtime→delta, delta→ctx (`ai/context_engine.py:135`), delta→bus hold. Missing: delta→flow
absorption through the bus (`main.py:5393-5412`).

Proposed text changes:

- does: "Buying volume minus selling volume, kept over seven look-back windows from five minutes
  to eight hours, plus a running total for the current session and one for the whole trading day."
- built: "`DeltaTracker` in `indicators/delta/tracker.py`. One-second buckets feed seven rolling
  windows (5m, 10m, 15m, 30m, 1h, 4h, 8h). Session CVD resets at each session change; full-session
  CVD resets when Sydney opens. The same package grades price and volatility regime per window
  (`price_regime.py`, `vol_regime.py`) and builds the regime ladder."
- files: add `indicators/delta/price_regime.py`, `indicators/delta/vol_regime.py`.

---

## Node: liq (liquidity: heatmap, dynamics, level reaction)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| Three parts: `heatmap.py`, `dynamics.py`, `level_reaction.py` | changed (incomplete) | Eleven files. Add `refill.py` (refill episodes), `cob.py` (book context), `grid.py`, `tiering.py`, `clustering.py`, `historical_levels.py`, `session_references.py`, `config.py` | `ls src/booksmart/indicators/liquidity` |
| Heatmap keeps a rolling picture of resting size by price | holds | "Continuous liquidity analytics via a rolling depth-frame buffer"; publishes `LiquidityKeyLevelEvent` | `indicators/liquidity/heatmap.py:72`, `298`, `334` |
| Dynamics marks stacking and pulling | holds | `LiquidityMarker`: STACKING, PULLING, `PULL_UNFILLED`; publishes `LiquidityMarkerEvent`, `LiquidityStateTransitionEvent`, `LiquidityRegimeEvent` | `indicators/liquidity/dynamics.py:63`, `303-317`, `461`, `514`, `556`, `756` |
| Level reaction walks a tracked level through stages | holds | `LevelReactionMonitor`: TRACKING, APPROACH, TEST, REVERSAL_WATCH, BREAK_TEST, then a terminal scenario | `indicators/liquidity/level_reaction.py:42-64`, `159` |
| cond ok: raises without a config instead of falling back to gold | holds | `ValueError` without an explicit `HeatmapConfig` or instrument | `indicators/liquidity/heatmap.py:86`, `94` |

Not in the node and true today: the level-reaction monitor is fed three ways: the loop
(`on_trade`, `on_book`), the bus (`on_marker`, `on_absorption`, `on_sweep`, `on_svi`,
`main.py:1616-1634`, `5364`), and a 15 s loop that re-ranks targets and calls
`update_tracked_levels` (`main.py:5637`). Its terminal scenarios are persisted; the naked high/low
and value-edge ones are never posted (`main.py:5310-5326`). It owns the value-rejection flag (see
vp).

Edges: runtime→liq holds (trade and book). liq→ctx holds (`ai/context_engine.py:155-225`).
liq→bus holds. liq→hmap: the 10 s book snapshot loop sends to the socket server
(`main.py:5866`); the destination node is another leg's.

Proposed text changes:

- built: "Four working parts in `indicators/liquidity/`. `heatmap.py` keeps a rolling record of
  resting size by price and names the key levels. `dynamics.py` marks where size is being stacked
  or pulled and classifies the book's regime. `refill.py` logs levels that keep trading without
  running out of displayed size. `level_reaction.py` follows price into each tracked level and
  records how the test ended. `cob.py`, `grid.py`, `tiering.py`, `clustering.py`,
  `historical_levels.py` and `session_references.py` support them."
- files: add `indicators/liquidity/refill.py`, `indicators/liquidity/cob.py`.

---

## Node: vp (volume profile)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| `tracker.py` builds POC, value area and high-volume nodes from trades | holds | `VolumeProfileTracker.on_trade`; `get_state` returns POC, VAL, VAH, HVNs and the prior day | `indicators/volume_profile/tracker.py:145`, `329-373` |
| Files: `tracker.py` only | changed (incomplete) | Also `acceptance.py` (value-area acceptance), `analytics.py` (value area, naked POCs), `repository.py` (prior-day snapshots), `config.py` | `ls src/booksmart/indicators/volume_profile` |
| cond dark: "the value-rejection flag is unset in all three containers" | changed | The later record says the opposite. 2026-08-17 ruling: `AI_VALUE_REJECT_ENABLED=true` for ES and NQ and extended to GC, and recorded as applied. 2026-09-23 record: "flag on, zero VALUE_* rows". The code default is still `False`. The flag is consumed in `level_reaction.py`, not in this package | `tasks/operator-rulings.md:490-498`, `:841`; `tasks/tower-autodesk-2026-09-23/signals-and-edge.md:129`; `config.py:298`; `indicators/liquidity/level_reaction.py:168-352`, `608` |
| Live container value of the flag today | can't tell from the tree | Settled by a redacted names-and-value check of `AI_VALUE_REJECT_ENABLED` in each product container's environment | n/a |

Not in the node and true today: `acceptance.py` counts consecutive minute closes outside one edge
of the value area and publishes `ValueAreaAcceptanceEvent` and `ValueAreaExcursionEvent`; the only
subscriber is the episode runner (`volume_profile/acceptance.py:180`, `208`;
`episodes/runner.py:340-348`). The profile reaches the screen every 30 s by a direct socket
broadcast, not through the bus (`main.py:5888`).

Edges: runtime→vp, vp→ctx (`ai/context_engine.py:146`) hold. Missing: vp→bus (acceptance and
excursion events), vp→liq (the heatmap is built with the profile, `main.py:2733`).

Proposed text changes:

- built: "`VolumeProfileTracker` in `indicators/volume_profile/tracker.py` bins every trade by
  price and reports the point of control, the value area, the high-volume nodes and yesterday's
  profile. `acceptance.py` watches minute closes outside the value area and reports when price is
  accepted outside it or rejected back in. `analytics.py` finds untested prior points of control;
  `repository.py` saves and reloads the prior day."
- cond, replace the dark entry with `warn`: "Value rejection is ruled on for all three products
  (2026-08-17) and has produced no VALUE rows as of 2026-09-23. The cause is not diagnosed. The
  flag belongs to the level-reaction monitor, not to this package."

---

## Node: absorb (absorption and sweeps)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| `detector.py` runs a candidate lifecycle | holds | A burst over `max(trigger_volume, mean + sd_multiplier x std)` opens a pending candidate for `confirmation_window_ms` | `indicators/absorption/detector.py:1-120` |
| The outcome is absorption or a sweep | holds | HELD publishes `AbsorptionEvent`; BROKEN publishes `SweepEvent`; a rejected or fizzled candidate publishes nothing | `indicators/absorption/detector.py:610`, `670`, `683` |
| Files: `detector.py` only | changed (incomplete) | `flow_absorption.py` holds a second detector, see Missing components | `indicators/absorption/flow_absorption.py:157`, `236` |

Edges: runtime→absorb, absorb→ctx (`ai/context_engine.py:139-140`), absorb→bus hold. A 10 s loop
also calls `absorption.finalize_overdue` (`main.py:5707`).

Proposed text changes:

- built, add: "A 10-second loop closes candidates whose window ran out with no further trade. A
  second detector, `flow_absorption.py`, looks for the same thing at a slower scale: heavy
  one-sided delta or large-trade follow-through that fails to move price."
- files: add `indicators/absorption/flow_absorption.py`.

---

## Node: ice (iceberg detection)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| `indicators/iceberg/engine.py` exists | gone | No `iceberg` package | `ls src/booksmart/indicators` |
| A four-stage facade | gone | Replaced by `RefillTracker`, one file | `indicators/liquidity/refill.py:1-130` |
| The loop feeds it book updates directly | gone | It is owned and fed by the dynamics marker (`on_trade`, `observe_window`) | `indicators/liquidity/dynamics.py:120`, `342`, `434` |
| Its output reaches the model | gone | Log first: published as `LiquidityRefillEvent`, persisted to `refill_episodes`, no Telegram, no socket class, no effect on emission, absent from the context engine | `indicators/liquidity/refill.py:460`; `main.py:1810`; `websocket/server.py:110-142`; grep `refill` in `ai/context_engine.py`: no match |

Edges: **runtime→ice gone. ice→ctx gone.** New edges: liq→refill (owned by dynamics),
refill→bus, bus→recorder (`refill_episodes`).

Proposed text changes: retire the node id's content and redraw it as "Refill episodes" inside the
liquidity group.

- does: "Spots a price that keeps trading without the displayed size running out, which is what a
  hidden or reloading order looks like. It only keeps a log for now: nothing it finds reaches the
  model, Telegram or the screen."
- built: "`RefillTracker` in `indicators/liquidity/refill.py` (D358), the small descendant of the
  retired iceberg suite. It compares volume traded at a price with the size shown there and opens
  an episode once traded volume passes the displayed size (floor 25 contracts). An episode ends as
  consumed through, pulled, price left, or faded. Each episode is published as
  `LiquidityRefillEvent` and written to `refill_episodes`."
- files: `indicators/liquidity/refill.py`.
- cond: `note` "Log only. Thresholds are provisional and set in code, not in the template."

---

## Node: large (large trades)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| `tracker.py` flags a print at or above a size floor | holds | `on_trade` returns a `LargeTradeAlert` when `trade.volume >= threshold_contracts`; main.py publishes it | `indicators/large_trades/tracker.py`; `main.py:6697-6704` |
| It tracks follow-through after a large print | holds | 1-minute and 5-minute windows; a net same-side volume over the window threshold fires `LargeTradeFollowThroughAlert` | `indicators/large_trades/tracker.py`; `main.py:6705-6717` |
| "The operator can also feed it by hand from Telegram" | changed | The handler exists and is wired, but no profile carries a large-trades thread, an unset thread never matches an inbound message, and AGENTS.md calls these handlers residue. It can't be reached | `telegram/bot.py:155-159`, `422-458`; `main.py:3682`; `config/profiles/gc.yaml:13-18` |
| "Gold's floor sits at the 99.75th percentile" | changed | Gold's floor is 20 contracts, a calibrated notional reference (D162). ES is 25 and NQ 15 by notional parity. The NQ template says outright it is not the 99.75th percentile (measured p99.75: NQ 6, GC 10) | `config/templates/gc-default.yaml:42`; `nq-draft.yaml:45` |

Not in the node and true today: the tracker owns the meta-order clusterer and stamps each alert
with burst and concentration fields (`indicators/large_trades/tracker.py:65`, `106`, `120`, `132`).

Edges: runtime→large, large→ctx (`ai/context_engine.py:151`) hold. Missing: large→bus (alerts and
follow-through), large→flow absorption through the bus.

Proposed text changes:

- built: "`LargeTradeTracker` in `indicators/large_trades/tracker.py`. A print at or above the
  floor raises an alert, then one-minute and five-minute windows measure whether same-side volume
  followed. The floor is 20 contracts on gold, 25 on ES and 15 on NQ, set to equal notional size,
  not to a percentile. Each alert carries the burst it belongs to and how concentrated the flow
  is."
- cond: `note` "The Telegram command that set the floor by hand has no thread behind it and can't
  be reached."

---

## Node: conc (concentration, meta-order bursts)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| `clusterer.py` groups prints into per-side bursts | holds | `MetaOrderClusterer`: `observe`, `concentration`, `top_share`, `active_meta_order`, `completed_bursts` | `indicators/concentration/clusterer.py` |
| The loop feeds it each trade | gone | Not called by the loop. It lives inside `LargeTradeTracker` and the episode runner; `refill.py` borrows `clip_profile` | `main.py:6688-6735` (no call); `main.py:2749-2765`, `2848-2851`; `indicators/large_trades/tracker.py:65` |
| Its reading goes to the context engine | changed | Only as fields on large-trade alerts. The context engine has no concentration reference | grep `concentration` in `ai/context_engine.py`: no match |

Edges: **runtime→conc gone. conc→ctx gone.** Real edges: large→conc (owns), episodes→conc (owns
one), conc→refill (helper function).

Proposed text changes:

- does: "Works out whether a run of prints on one side is one participant working a large order
  or many small ones. It is a helper, not a stage of its own: large trades and the episode tracker
  each keep one."
- built: "`MetaOrderClusterer` in `indicators/concentration/clusterer.py` groups same-side prints
  into bursts; `metrics.py` scores them (a concentration index, the top burst's share, the clip
  profile). The runtime never calls it directly."
- files: add `indicators/concentration/metrics.py`.

---

## Node: uoa (unusual options activity)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| `options/uoa/detector.py` | holds | Package also holds `adv_fetcher`, `calibration`, `config`, `signal_provider`, `snapshot_adapter`, `summary`, `types` | `ls src/booksmart/options/uoa` |
| "Volume against open interest, size against ADV, blocks, and skew" | changed | Three checks on every option trade: block trade, short-dated out of the money, volume spike (session volume against ADV). The volume to open-interest ratio only raises severity one tier. There is no skew check: skew appears only as an unused config class and a docstring | `options/uoa/detector.py`; `options/uoa/types.py:13-15` |
| Input is the chain snapshot (edge optfeeds→uoa "chain snapshot") | changed | Input is live option trade prints: GC through the options feed's trade callback, ES and NQ through a CME options tap. The snapshot adapter runs only when one is handed in, and the CBOE feed never is. The engine supplies greeks and open interest | `main.py:3131-3138`, `3176-3237`; `options/engine.py:286-289`, `1500-1504`; `options/cboe_feed.py:10` |
| cond note: `uoa_alerts` and `public.uoa_events` are both written | holds | `_persist_uoa` writes `uoa_events`; `on_uoa_alert` writes `uoa_alerts` | `main.py:1644-1664`, `1818`, `1824-1827` |
| uoa→ctx "positioning" | changed | The context engine has no unusual-options reference. It reaches the prompt through the orchestrator | grep `uoa` in `ai/context_engine.py`: no match; `ai/orchestrator.py:1352`, `1783`, `2305` |
| uoa→telegram | changed | `bot.broadcast_uoa` is called, but no profile carries a thread for it, so nothing is posted | `main.py:1644-1664`; `config/profiles/gc.yaml:13-18`; `telegram/bot.py:332-333` |

Edges: uoa→bus holds (also read by the socket server and the history API,
`websocket/history_api.py:521`). optfeeds→uoa: relabel "option trade prints". uoa→ctx: redraw as
uoa→orch. uoa→telegram: mark suppressed.

Proposed text changes:

- does: "Watches every option trade for something out of the ordinary: a block, a short-dated
  out-of-the-money bet, or a strike trading far more than it usually does."
- built: "`UOADetector` in `options/uoa/detector.py` runs three checks on each option print: block
  trade, short-dated out of the money, and volume spike against the strike's average daily
  volume. A high volume to open-interest ratio raises the severity. Gold's prints come from the
  bridge's options stream; ES and NQ from a CME options tap. A guard drops replayed prints."
- cond, add `note`: "No thread on Telegram; alerts are stored and shown on screen only."

---

## Node: kz (killzones and sessions)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| "Eleven windows: Asia 01:00-04:00 UTC, four London blocks, six New York blocks" | gone | The killzone slots were removed. Four sessions cover the 24 hours: SYDNEY 21:00-00:00 UTC, ASIA 00:00-07:00, LONDON 07:00-13:00, NEW_YORK 13:00-21:00 | `killzones/scheduler.py` (whole file, 187 lines) |
| "The scheduler re-evaluates every thirty seconds and publishes activation and deactivation" | changed | `KillzoneScheduler` is a lookup with no timer and publishes nothing. main.py polls it every 30 s in two loops: `session_monitor` (acts on a session change) and `killzone_ws_loop` (publishes a `KillzoneUpdate` frame for the screen) | `killzones/scheduler.py`; `main.py:6077-6128`, `5904-5921`, `436-462` |
| Files: `src/booksmart/killzones/` | holds | `scheduler.py` | `ls src/booksmart/killzones` |
| Files: `products/cme_holidays.py` | holds | The table lives there and is re-exported by `core/market_hours.py`, which the scheduler imports | `core/market_hours.py:7`, `114-119`; `products/gc.py:36` |

Not in the node and true today: the same file defines three session groups for the candle reader
(ASIA, LON, NY) and the list of recent trading dates (`killzones/scheduler.py`,
`session_group_window_utc`, `recent_trading_dates`).

Edges: kz→ctx holds (`ai/context_engine.py:255`). sched→kz "every 30s": the caller is main.py's
`session_monitor`, not a scheduler node. Missing: kz→bus (`KillzoneUpdate`, `main.py:5921`),
kz→delta (session change resets session CVD), kz→candles.

Proposed text changes:

- name: consider "Sessions" in place of "Killzones"; the directory keeps the old name.
- does: "Tells the rest of the system which trading session it is: Sydney, Asia, London or New
  York. A session change resets the session delta total, recomputes the session high and low and
  refreshes the candles."
- built: "`KillzoneScheduler` in `killzones/scheduler.py` is a clock lookup: four sessions that
  cover the whole day, with daylight-saving handled. The old eleven killzone windows are removed.
  It has no timer of its own; the runtime asks it every thirty seconds and sends the current
  session to the screen."

---

## Missing components

1. **Candles (`CandleReader`, D617).** Builds closed candles on 15-minute, 30-minute, 1-hour,
   4-hour and daily frames, plus one candle each for the Asia, London and New York sessions, from
   stored one-minute bars, and describes each one: its shape, which way it leans, how big it is
   against recent candles, and whether it sits at a 10-day extreme. It recomputes once per settled
   15-minute slot and hands the result to the context engine. Files:
   `indicators/candles/reader.py`, `indicators/candles/model.py`. Edges: bars store→candles (reads
   front-month minute bars through `BarRepository`), kz→candles (session windows, trading dates),
   runtime→candles (refresh at start, `main.py:2841`, and from `session_monitor`, `main.py:6125`),
   candles→ctx (`ai/context_engine.py:148`, `context["candles"]`). No bus edge. cond `note`: "Off
   when bar persistence is off (`main.py:2795`). A refresh that fails keeps the last payload and
   logs a warning. A candle is used only 150 seconds after its slot closes."
2. **Flow absorption (`FlowAbsorptionDetector`).** Looks for heavy one-sided flow that does not
   move price, on two paths: 5-minute and 10-minute delta, and the 5-minute follow-through after a
   large trade. It is the one detector fed from the bus, not from the stream loop. File:
   `indicators/absorption/flow_absorption.py`. Edges: delta→bus→flow absorption,
   large→bus→flow absorption (`main.py:5393-5412`), flow absorption→bus (`FlowAbsorptionEvent`,
   persisted, Telegram handler suppressed), →episode runner. A 10 s loop resolves pending cases
   (`main.py:5707`). Could be a second `inside` part of absorb instead of a node.
3. **Value-area acceptance (`ValueAreaAcceptanceTracker`).** Counts minute closes outside one edge
   of the value area and reports acceptance outside it or rejection back inside. File:
   `indicators/volume_profile/acceptance.py`. Edges: vp→acceptance (fed from
   `VolumeProfileTracker.on_trade`, `tracker.py:145`), acceptance→bus→episode runner. Fits inside
   vp.
4. **Refill episodes.** The replacement for ice; text given under that node.
5. **Level-reaction monitor**, if the redraw wants it as its own node. It has the most inputs of
   anything in the district (loop, bus, a 15 s ranking loop) and owns the value-rejection flag.
   File: `indicators/liquidity/level_reaction.py`. Edges: runtime→, bus→ (svi, marker, absorption,
   sweep), →bus (`LevelReactionEvent`), →ctx (`ai/context_engine.py:225`), →recorder
   (`signals/level_reactions.py`).
6. **Session frame loop** (`killzone_ws_loop`). Small; belongs in kz's text, not a node.
7. Outside my district and seen from it: the **episode runner** (`episodes/runner.py`) is the
   bus's largest non-screen subscriber, and the **regime-transition loop** (`main.py:6807`) reads
   delta's ladder and publishes `RegimeTransition`. Another leg should own both; the bus node
   needs edges to them.

## Proposed inside steps

**runtime, the stream loop for one trade**
1. Gate: the loop body runs only inside market hours.
2. Publish: the trade goes on the bus for the screen and the episode tracker.
3. Large trades: checked first, and any alert or follow-through is published at once.
4. Flow: absorption, then delta, then the volume profile, then signed volume imbalance.
5. Levels: the level-reaction monitor and the heatmap see the print last.
6. Open signals: the orchestrator checks the print against every live signal's targets and stop.

**svi, from prints to a regime**
1. Fill a bucket: prints accumulate until 400 contracts have traded (gold).
2. Score it: `(buy - sell) / total`, signed, between -1 and +1.
3. Average: a short window of 10 buckets and a long window of 50.
4. Describe: persistence, run length, flip rate, and whether price agrees with the flow.
5. Label: an instant regime from those numbers, WARMING_UP until enough buckets exist.
6. Confirm: the label must hold for three bucket closes before it becomes the reported regime.

**absorb, the life of a candidate**
1. Burst: one-sided volume crosses the trigger, the larger of a fixed floor and a
   mean-plus-deviation bar.
2. Pending: a candidate opens and waits out its confirmation window.
3. Held: price did not get through, and an absorption event is published.
4. Broken: price went through, by impact or by ratio, and a sweep event is published.
5. Rejected: the burst fizzled, and nothing is published.
6. Finalize: a 10-second loop closes any candidate whose window ended with no new trade.

## Anything else a redraw should know

- **Telegram is nearly silent for this whole district.** Every profile whitelists only briefs,
  signals, news, monitoring and monitoring_critical. Signed imbalance, large trades, absorption,
  sweeps, liquidity markers, flow absorption and unusual options all still have handlers, and none
  has a thread. Any edge from this district to Telegram should be drawn as suppressed.
- **Two indicator edges in the atlas never existed as drawn or are gone:** runtime→conc and
  runtime→ice. The trace should not route through either.
- **The volume profile reaches the screen without the bus** (`ws_server.broadcast_payload`,
  `main.py:5888`), as do the regime and book snapshots.
- **`indicators/delta/tracker.py`'s own docstring says six windows** while `TIMEFRAMES` has seven.
  Pre-existing; mentioned, not changed.
- **`SkewThresholds` in the unusual-options config is read by no check.** Pre-existing dead
  configuration; mentioned, not changed.
- **`feeds/rithmic/trade_handler.py` and `mbo_handler.py` still exist** and call `publish_sync`;
  they are the legacy in-process path. Whether anything constructs them today belongs to the feeds
  leg.
- **Not settled from the tree:** the live value of `AI_VALUE_REJECT_ENABLED` in each container
  (the records say on); the "nearly forty objects" count; whether the candle reader's output
  changes a decision (the context engine carries it; what the model does with it belongs to the
  judgement leg).

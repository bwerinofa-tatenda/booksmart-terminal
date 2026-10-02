# The Tape research (against 777361c0)
STATUS: complete

Tally over the eight nodes: 52 claims checked. 39 hold, 9 changed, 1 gone, 3 can't tell from the
tree. Of the 13 edges touching the district, 9 hold as drawn and 4 need a change (the sample
payloads on `bridge -> nats`, the labels on `nats -> optfeeds` and `optfeeds -> uoa`, and the source
node of `feeds -> recorder`). Seven components that run today have no node or no mention.

Paths are relative to the repo root. Line numbers are against `777361c0`.

## Node: rithmic (Rithmic)

| claim | verdict | corrected fact | evidence (file:line or command) |
|---|---|---|---|
| The only source of futures market data | holds | It is the only source of futures ticks, GC option ticks and the ES/NQ option trade prints. The ES/NQ analytics chain comes from CBOE instead. | `docker-compose.yml:38-40` (`FEED_MODE: nats`); `src/booksmart/options/feeds/factory.py:80-87` |
| Speaks WSS and Protobuf | holds | | `services/rithmic-bridge/src/Proto/` holds 34 `.proto` files (`git ls-files 'services/rithmic-bridge/*.proto' \| wc -l` = 34) |
| Only the C# bridge holds the connection | holds | | No Python Rithmic client: every Python feed publishes to `rithmic.command` (`src/booksmart/feeds/nats_feed.py:476-479`, `src/booksmart/feeds/book_reseed.py:54`) |
| files: `services/rithmic-bridge/src/Proto/` | holds | | listing above |
| cond note: the history plant allows one session, so a replay login evicts the live-bar login | holds | Still true in the tree. A fix (`HistoryPlantLease`) is written and tested and nothing calls it. A switch exists that avoids the eviction by turning live bars off (`RITHMIC_HISTORY_SINGLE_OWNER`), default off. | `services/rithmic-bridge/src/Rithmic/HistoryPlantLease.cs` is referenced only by its own tests (grep); `HistoryPlantClient.cs:36,42`; `docs/work-inventory.md:1516` (item #155, open) |
| cond note: each restart costs two to six minutes of the cash session | can't tell from the tree | A measured rate. The only later figures I found are in a session memory note, not a tracked file (ES 11 of 13 minutes, GC 10, NQ 7 across one restart, self-healing about 17 minutes after). Settle it with the forced-logout count in the bridge log across one restart, or `scripts/tape_coverage.py --days 7`. | not measurable read-only |

Edges: `rithmic -> bridge` (WSS/Protobuf) holds.

Proposed text changes:
- does: no change.
- built: add one sentence. "The bridge keeps an ordered list of Rithmic gateways and moves to the next one when a gateway fails."
- cond (note, replaces the current one): "Rithmic's history service allows one login at a time. The live-bar login and a history replay each log in, so a replay throws the live-bar login off and the bars stop for some minutes after a restart. A fix is written and not connected (`HistoryPlantLease`, work-inventory #155). The minutes lost per restart have not been re-measured since August."
- cond (new, note): "Rithmic refuses logins during its Sunday maintenance window. All three products are pinned by hand to the December contracts (GCZ6, ESZ6, NQZ6); nothing rolls them automatically."  Evidence for the pins: `docker-compose.yml:26,113,177`. The Sunday window is from a session memory note only, so mark it can't tell from the tree unless another leg confirms it.

## Node: cboe (CBOE)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| Delayed index option chains for the S&P and the Nasdaq, greeks supplied, strikes translated into futures points | holds | Delay is about 15 minutes. The translation uses a basis: the product's own futures price minus the forward implied by at-the-money puts and calls, median of the last five fetches. | `src/booksmart/options/feeds/cboe_feed.py:1-140`; `src/booksmart/main.py:3057` (`set_futures_price_source(feed.latest_bbo_mid)`) |
| Polled over HTTP | holds | Every 10 minutes for both products. | `src/booksmart/products/es.py:93`, `nq.py:91` (`poll_minutes=10`) |
| `_SPX` for ES and `_NDX` for NQ | holds | | `src/booksmart/products/es.py:88`, `nq.py:80` |
| "added in WP7b" | holds | True, and history. Drop it from the map text. | `src/booksmart/products/es.py:82` |
| files: `src/booksmart/options/feeds/cboe_feed.py` | holds | 478 lines. | listing |
| cond dark: S&P polls nearly round the clock, Nasdaq only in the cash session, so NQ's options are dark overnight and all weekend after a restart | holds | Poll window for NQ is 09:15 to 16:30 New York time. | `src/booksmart/products/es.py:89` (`rth_only=False`), `nq.py:87` (`rth_only=True`); `cboe_feed.py:63-67,184`; `src/booksmart/main.py:4439-4443` |

Edges: `cboe -> optfeeds` (HTTP poll) holds.

Proposed text changes:
- does: "Delayed option chains for the S&P 500 index and the Nasdaq 100 index, about 15 minutes behind, with the greeks already worked out. BookSmart shifts the index strikes into futures points so they line up with ES and NQ. It feeds the options analytics only (gamma, walls, hedging); unusual-options alerts for ES and NQ come from real CME trade prints through the bridge instead."
- built: "Polled over HTTP every 10 minutes by `CboeOptionsFeed`. `_SPX` for ES, `_NDX` for NQ. The shift into futures points is the product's own futures price minus the forward implied by the at-the-money puts and calls, taken as the median of the last five fetches. If `CBOE_BASE_URL` is unset the product starts with no options data instead of failing."
- cond (dark): keep, add the times: "NQ polls only between 09:15 and 16:30 New York time."

## Node: bridge (Rithmic bridge)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| Commands: subscribe, unsubscribe, roll, list the options, tell me the front month | changed | Eleven commands: `subscribe`, `unsubscribe`, `reseed`, `roll`, `subscribe_options_underlying`, `unsubscribe_options_underlying`, `subscribe_options_symbols`, `unsubscribe_options_symbols`, `list_options`, `get_front_month`, `history_replay`. `AGENTS.md` lists `subscribe_options` and `unsubscribe_options`, which don't exist, and omits `reseed` and `history_replay`. | `services/rithmic-bridge/src/Nats/CommandListener.cs:132-276` |
| Built on .NET 8 | holds | | `services/rithmic-bridge/src/BookSmart.csproj:5` |
| 79 C# files | changed | 41 tracked C# files (22 source, 19 test) and 34 protobuf definitions. | `git ls-files 'services/rithmic-bridge/src/*.cs' \| wc -l` = 22; `.../tests/*.cs` = 19; `*.proto` = 34 |
| `MessageRouter` dispatches 150 trade, 151 quote, 156 book by price, 160 book by order, 77 forced logout | holds | The list is partial. Also routed: 158 open interest, 116 front-month update, 114 front-month reply, 110, 118, 101, 106, 75, 18, 19. | `services/rithmic-bridge/src/Rithmic/MessageRouter.cs:63-132` |
| A nine-state machine from disconnected through authenticating and subscribing to streaming | gone | No such state machine exists in the source. The status the bridge reports has three values: STREAMING, CONNECTING, DISCONNECTED. | `services/rithmic-bridge/src/Program.cs:130-132`; grep for `enum` in `src` finds only `HistoryBarKind` |
| Reconnect backoff from 1 second to a minute, with jitter | holds | Plus or minus 25% jitter. | `services/rithmic-bridge/src/Rithmic/ReconnectionPolicy.cs:17,33-38` |
| inside: Connect | holds | | `Program.cs` |
| inside: Route | holds | | `MessageRouter.cs:63-132` |
| inside: Translate into "flat JSON" | changed | Ticks are a MessagePack array of 27 positional fields (`NormalizedTick`), not JSON. Only status, front-month and history-status messages are JSON. | `services/rithmic-bridge/src/Models/NormalizedTick.cs:11-134`; `services/rithmic-bridge/src/Nats/NatsPublisher.cs:14` |
| inside: Publish | holds | Through a queue of 10,000 ticks; when it is full the newest tick is dropped and counted. | `NatsPublisher.cs:27,330-331` |
| cond warn: the healthcheck only proves the status loop touches a file every five seconds | holds | | `docker-compose.yml:313-336`; `NatsPublisher.cs:22,411-421` |
| cond warn: products start on `condition: service_started` | holds | | `docker-compose.yml:83-84,156-157,263-264` |
| cond warn: to verify, subscribe to `rithmic.status` and wait for `connected=true` | changed | The status message has no `connected` field. The test is `state` equal to `STREAMING`. `AGENTS.md` carries the same wrong field name. | `services/rithmic-bridge/src/Metrics/BridgeMetrics.cs:215-259`; `src/booksmart/feeds/nats_feed.py:557-572` |

Edges: `rithmic -> bridge` holds. `bridge -> nats` holds, with two sample payloads to correct (see the nats node).

Proposed text changes:
- does: "The one program that talks to Rithmic. It logs in, keeps the connection alive, turns Rithmic's messages into BookSmart's own compact format and puts them on the message bus. It also takes orders from the Python side: watch this contract, stop watching it, send the order book again, switch to the next contract, list the option strikes, watch these strikes, say which contract is the front month, replay history."
- built: "A .NET 8 program, 22 source files and 19 test files, with 34 protobuf definitions. `MessageRouter` sorts incoming messages by template number: 150 trade, 151 best bid and offer, 156 book by price, 160 book by order, 158 open interest, 116 front-month change, 77 forced logout. `NatsPublisher` writes ticks as MessagePack through a queue of 10,000 and stamps each with a connection number, so a reader can tell that a tick belongs to a new login. `CommandListener` reads eleven commands off `rithmic.command`, one at a time. `GatewaySelector` moves to the next Rithmic gateway after three transport failures in a row, and at once if a gateway refuses the data plant. Reconnects back off from 1 second to 60 with jitter. Status goes out every 5 seconds on `rithmic.status` with one of three states: STREAMING, CONNECTING, DISCONNECTED."
- files: `services/rithmic-bridge/src/Program.cs`, `src/Rithmic/MessageRouter.cs`, `src/Nats/NatsPublisher.cs`, `src/Nats/CommandListener.cs`, `src/Rithmic/GatewaySelector.cs`, `src/Rithmic/FrontMonthResolver.cs`, `src/Rithmic/LiveBarClient.cs`, `src/Rithmic/HistoryPlantClient.cs`, `src/Models/NormalizedTick.cs`, `src/Proto/`.
- cond (warn, healthcheck): keep.
- cond (warn, readiness, replaces the current one): "The products start as soon as the bridge container starts, not when it is connected. To know it is connected, read `rithmic.status` and wait for `state` to be `STREAMING`."
- cond (new, note): "Commands run one at a time. A book re-send (`reseed`) holds the line for its delay, 500 ms by default, and every other command waits behind it." Evidence: `CommandListener.cs:153-178`; `src/booksmart/config.py:514`.
- cond (new, note): "When the outgoing queue of 10,000 ticks fills, new ticks are dropped and counted in the status message as `nats_dropped_ticks`." Evidence: `NatsPublisher.cs:27,330-331`; `BridgeMetrics.cs:215-259`.

## Node: nats (NATS message bus)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| Core NATS, not JetStream | holds | | grep for `jetstream` over `src/**/*.py` and `services/**/*.cs` returns 0 |
| Subjects: `rithmic.{trade,bbo,mbp,mbo}.{symbol}.{exchange}`, `rithmic.options.bbo.*`, `rithmic.front_month.*`, `rithmic.command`, `rithmic.status` | changed | All exist. Five more run today: `rithmic.options.trade.*`, `rithmic.options.discovered.{underlying}.{exchange}`, `rithmic.bars.live.*`, `rithmic.history.bars.*`, `rithmic.history.status`. No Python process subscribes to `rithmic.mbo`; the feed asks for trades, quotes and book by price only. | `services/rithmic-bridge/src/Nats/NatsPublisher.cs:134-147,197,203,212,245,293,380-390`; `CommandListener.cs:363-464`; `src/booksmart/feeds/nats_feed.py:476-479` |
| Ticks are MessagePack, commands and status are JSON | holds | | `NatsPublisher.cs:14`; `src/booksmart/feeds/book_reseed.py:139` |
| files: `docker-compose.yml` | holds | Add the server config and the production overlay. | `docker-compose.yml:294-311` |
| cond warn: compose publishes 4222 but the running container predates that line and publishes nothing | changed | The base compose file publishes 4222 and 8222. The production overlay clears both ports on purpose (security review), so the bus is reachable only from inside the compose network. It is a design choice, not a stale container. | `docker-compose.yml:296-298`; `deploy/docker-compose.caddy.yml:29-30`; `AGENTS.md` "NATS is not reachable at `localhost:4222`, by design" |
| cond warn: a probe of `localhost:4222` hangs | holds | Per `AGENTS.md`. Whether the running container matches is live state: `docker inspect <nats container> --format '{{.HostConfig.PortBindings}}'` settles it. | `AGENTS.md` |

Edges: `bridge -> nats` holds; its samples are wrong in two places. The trade sample shows JSON with a text aggressor and an ISO time; the real tick is a MessagePack array with a numeric type, `ssboe` seconds and `usecs`, aggressor 1 or 2 (`NormalizedTick.cs:14-46`). The front-month sample uses `is_front`; the real fields are `symbol`, `exchange`, `trading_symbol`, `trading_exchange`, `symbol_name`, `is_front_month`, `rp_code`, `error`, `source`, `queried_at_utc` (`services/rithmic-bridge/src/Rithmic/FrontMonthResolver.cs:336-365`). `nats -> feeds`, `nats -> optfeeds`, `nats -> bars` hold.

Proposed text changes:
- built: "Core NATS, no JetStream, so nothing is stored: a message nobody is listening for is gone. Subjects: `rithmic.{trade,bbo,mbp,mbo}.{symbol}.{exchange}` for futures, `rithmic.options.{trade,bbo}.{strike}.{exchange}` for options, `rithmic.options.discovered.*` for the strike list, `rithmic.bars.live.*` and `rithmic.history.bars.*` for bars, `rithmic.front_month.*`, `rithmic.command`, `rithmic.status`, `rithmic.history.status`. Ticks and bars are MessagePack; commands, status and front-month messages are JSON. The largest allowed message is 8 MiB, because the option strike list for gold can pass 1 MiB."
- files: `docker-compose.yml`, `deploy/nats-server.conf`, `deploy/docker-compose.caddy.yml`.
- cond (note, replaces the warn): "The bus is closed to the host on purpose: the production overlay clears ports 4222 and 8222, so a probe of `localhost:4222` hangs. Run any check from inside the compose network at `nats://nats:4222`."
- cond (new, note): "A slow reader is cut off after 30 seconds of unwritten data (`write_deadline`)." Evidence: `deploy/nats-server.conf:6,16`.

## Node: feeds (Market feeds)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| `feeds/base.py` defines `BaseFeed` | holds | Abstract methods: connect, disconnect, subscribe, unsubscribe, stream, is_connected, get_status. | `src/booksmart/feeds/base.py` |
| `nats_feed.py` reads the bus | holds | Subscribes per contract to trades, quotes and book by price, plus `rithmic.status` and `rithmic.front_month.>`. | `src/booksmart/feeds/nats_feed.py:411,417,476-479` |
| `book_reseed.py` "asks the bridge for a fresh order-book snapshot after a restart" | changed | Two jobs now. At start it asks once, and only if the book did not fill on its own (the case after a crash or kill, not after a clean restart). During the session a second loop asks again each time the book loses its picture after a queue overflow. On for all three products. | `src/booksmart/feeds/book_reseed.py:70-116,179-259`; `src/booksmart/main.py:6208-6228`; `docker-compose.yml:66,145,252`; `docs/work-inventory.md:597` (D621) |
| `FEED_MODE` is synthetic, replay or nats | holds | | `src/booksmart/config.py:25-28`; `src/booksmart/main.py:2544,2549,2565` |
| cond note: `BaseFeed` is a stop-and-discuss interface | holds | | `AGENTS.md` STOP conditions |

Edges: `nats -> feeds` holds. `feeds -> runtime` (every print) holds: `NatsFeed(nats_config, event_bus, order_book=order_book)` at `main.py:2565`. `profiles -> feeds` holds. `feeds -> recorder` (every print) is wrong as drawn: the recorder opens its own subscriptions on the bus (`src/booksmart/recorder/capture.py:130-151`, `main.py:6483` `capture_recorder.connect()`), and `main.py` never passes it a tick from the feed. The edge should be `nats -> recorder`.

Proposed text changes:
- does: "Reads the futures tape off the bus for one product: every trade, every change in the best bid and offer, every change in the order book. It rebuilds the order book in memory and hands each event to the rest of the product. If the bridge restarts, or the book loses its picture, it notices and repairs itself."
- built: "`NatsFeed` in `feeds/nats_feed.py`, on the `BaseFeed` interface in `feeds/base.py`. It holds a queue of 50,000 events. When the queue is full a quote is thrown away at the door and anything else pushes out the oldest event; if the event pushed out was a book update, the book is marked as no longer trustworthy. It watches `rithmic.status`: a bridge that restarted gets its subscriptions sent again, and the product is told there was a gap and waits 60 seconds before trusting indicators. `feeds/rithmic/order_book.py` rebuilds the book. `feeds/book_reseed.py` asks the bridge to send the whole book again, once at start if needed and again after an overflow. `FEED_MODE` picks the source: `nats` in production, `synthetic` or `replay` for tests."
- files: `src/booksmart/feeds/base.py`, `src/booksmart/feeds/nats_feed.py`, `src/booksmart/feeds/book_reseed.py`, `src/booksmart/feeds/rithmic/order_book.py`, `src/booksmart/feeds/simulator/`.
- cond (note, BaseFeed): keep.
- cond (new, warn): "At the cash open NQ's queue of 50,000 events overflows and book updates are lost. Since 2026-09-30 the book is marked untrusted when that happens and re-requested once the queue calms down. Each request also interrupts trades and quotes for about 0.6 seconds, and a product may ask at most 20 times per connection. The overflow itself is not fixed." Evidence: `src/booksmart/feeds/nats_feed.py:330,1149-1194`; `book_reseed.py:34-39,62-67`; `docs/work-inventory.md:597`. The 0.6 s figure is one measurement.

## Node: optfeeds (Options feeds)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| Two paths, chosen per product | holds | | `src/booksmart/options/feeds/factory.py:80-87` |
| Gold gets "real-time monthly option quotes through the bridge" | changed | Monthly and weekly. The config names the monthly product `OG` and 25 weekly product codes (`OG1-OG5`, `G1M-G5M`, `G1T-G5T`, `G1W-G5W`, `G1R-G5R`). Measured on 2026-09-22: 12 expiration roots and 1,134 distinct strikes streaming, 67.4% of all Rithmic traffic. `AGENTS.md` gives about 2,400 strikes and three quarters of messages, measured 2026-08-31 before two cuts. | `src/booksmart/options/feeds/config.py:29-55`; `docs/work-inventory.md:628` (D590); `AGENTS.md` |
| `OptionsProvider` has two members | holds | RITHMIC and CBOE. | `src/booksmart/config.py:31-35` |
| `BaseOptionsFeed` interface | holds | | `src/booksmart/options/feeds/base.py` (116 lines) |
| files: `src/booksmart/options/feeds/`, `src/booksmart/options/types.py` | holds | | listing |
| cond ok: the third provider (OIC) is removed; the credential still needs rotating at the vendor | holds | | `src/booksmart/config.py:31-35`; `AGENTS.md` (D217, operator's) |

Edges: `cboe -> optfeeds` holds. `nats -> optfeeds` holds; the label should read `rithmic.options.{bbo,trade}.*` and the reply on `rithmic.options.discovered.*` (`src/booksmart/options/feeds/nats_options_feed.py:296,991,997,1252`). `optfeeds -> ctx` (chain) holds. `optfeeds -> uoa` holds as an edge, but the label is wrong: the alert detector is fed option trade prints one at a time, not a chain snapshot (`src/booksmart/main.py:3185`, `3226-3232`).

Proposed text changes:
- does: "Brings in the option market for each product. Gold gets live quotes and trades for its monthly and weekly options through the bridge. ES and NQ get a delayed index chain from CBOE for the analytics, and separately the live trade prints of their own CME options for unusual-activity alerts."
- built: "`OPTIONS_PROVIDER` picks the path: `rithmic` for gold, `cboe` for ES and NQ. For gold, `NatsOptionsFeed` asks the bridge to list the strikes (the walk takes over two minutes), keeps the ones within a price band of the market and a days-to-expiry limit, takes trades and open interest for the whole chain and buys quotes back only for the strikes inside the band. The strike list is saved to disk and reused for up to seven days. For ES and NQ, `CboeOptionsFeed` polls the delayed index chain, and a second trade-only `NatsOptionsFeed` (the tap) listens to CME option trades. All on the `BaseOptionsFeed` interface."
- files: `src/booksmart/options/feeds/factory.py`, `nats_options_feed.py`, `cboe_feed.py`, `config.py`, `base.py`, `src/booksmart/options/types.py`.
- cond (ok, OIC): keep.
- cond (new, warn): "Gold's option quotes are the heaviest stream on the wire, about two thirds of everything Rithmic sends. As a stopgap for a slow link, gold's strike band is narrowed from 200 dollars to 120 (`RITHMIC_STRIKE_BAND_DOLLARS` in compose). It goes back to 200 when the link improves." Evidence: `docker-compose.yml:29`; `docs/work-inventory.md:628` (D590); `nats_options_feed.py:52-56` (D495).

## Node: bars (Bars)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| `feeds/bars/feed.py` takes `rithmic.bars.live.*` | holds | Class `RithmicBarFeed`, on its own NATS connection. | `src/booksmart/feeds/bars/feed.py:126`; `src/booksmart/main.py:2708` |
| `feeds/historical.py` requests history and reads `rithmic.history.bars.*` | holds | Sends `history_replay` on `rithmic.command`. | `src/booksmart/feeds/historical.py:240,281` |
| Both are MessagePack | holds | The bars are. The "replay finished" message on `rithmic.history.status` is JSON. | `historical.py:240,265`; `NatsPublisher.cs:245,293` |
| cond warn: one history session, the replay evicts the live-bar login | holds | See the rithmic node. | `docs/work-inventory.md:1516` |
| cond warn: 15 of 18 forced logouts within 10 ms | can't tell from the tree | A past measurement with no tracked record I could find; it appears in a session memory note. A bridge log read across one restart settles it. | none |
| cond warn: two to six minutes lost | can't tell from the tree | As above. | none |

Edges: `nats -> bars` holds. `bars -> runtime` (bar series) holds (`main.py:2708`, `RithmicBarFeed(bars_cfg, bar_series, repository=bar_repo)`).

Proposed text changes:
- does: "Keeps one-minute bars for each product: the live bar as it forms, and history on request. The bars are saved to the database once they close, so a restart starts from what is stored and fetches only the gap."
- built: "`RithmicBarFeed` in `feeds/bars/feed.py` reads `rithmic.bars.live.*` on its own bus connection, relabels each bar from Rithmic's closing time to its opening time, keeps the series in memory and writes each closed bar to the database. At start it loads the stored bars and asks for one history replay to fill the gap at the end. `HistoricalBarFetcher` in `feeds/historical.py` sends `history_replay` and reads `rithmic.history.bars.*`; minute, second, daily and volume-profile bars. The roll check also uses it to read daily volumes."
- files: `src/booksmart/feeds/bars/feed.py`, `src/booksmart/feeds/bars/repository.py`, `src/booksmart/feeds/bars/series.py`, `src/booksmart/feeds/historical.py`.
- cond (warn): "Live bars and history share one Rithmic login slot. A history replay throws the live-bar login off, so bars stop for some minutes after a restart and then recover on their own. The fix is written and not connected (work-inventory #155)."

## Node: news (News and calendar)

| claim | verdict | corrected fact | evidence |
|---|---|---|---|
| `news/calendar.py` reads the Forex Factory XML feed and scrapes pages | holds | Weekly XML for the schedule, event pages for actual figures, the news page for headlines. High-impact events for USD, EUR, GBP and JPY only. | `src/booksmart/news/calendar.py:22,36-37` |
| `store.py` keeps `booksmart_data.news_items` | holds | | `src/booksmart/news/store.py:3`; `src/booksmart/core/booksmart_data_models.py:671` |
| Fetch and dedup state is kept in a JSON file in the data directory | holds | `calendar_state.json` under the data root. | `src/booksmart/main.py:3249`; `calendar.py:275-317` |
| cond: none | changed | Two things a reader should see; proposed below. | `docs/work-inventory.md:643` (D575); `config/profiles/gc.yaml:21`, `es-draft.yaml:21`, `nq-draft.yaml:21` |

Edges: `news -> ctx` (what is due) holds, per D575's reader list (`ai/context_engine.py`, `get_upcoming(hours=4)`); I did not open that file.

Proposed text changes:
- built: "`EconomicCalendar` in `news/calendar.py` fetches the Forex Factory weekly XML, scrapes event pages for the actual figures and the news page for headlines, and keeps high-impact events for the dollar, euro, pound and yen. Everything goes into one shared table, `booksmart_data.news_items`. A per-product setting decides the role: gold fetches and posts to Telegram, ES and NQ fetch only, and a product set to `off` reads the shared table through `NewsStoreReader` without fetching. Fetch state lives in `calendar_state.json` in the data directory."
- cond (new, warn): "Every stored release time is late by the New York offset, four hours in summer and five in winter, because the feed's UTC times are read as Eastern. A brief or dashboard that names a release time is that much late. No signal rule reads the calendar, so no signal moved. The fix is deferred with a trigger (D575)."

## Missing components

1. **Contract choice and roll** (`src/booksmart/core/active_instrument.py`, `src/booksmart/core/roll_gate.py`, `src/booksmart/core/contract_state.py`, bridge side `services/rithmic-bridge/src/Rithmic/FrontMonthResolver.cs`). Decides which contract month each product trades and when to move to the next one. The order of authority is: a hand-set pin, then the bridge's front-month message, then a query to the bridge, then an environment list, then the contract calendar; a separate check proposes a roll only when the next month has out-traded the current one in each of the last two settled sessions. Edges: `bridge -> nats` (`rithmic.front_month.*`), `nats -> feeds` (the feed carries the front-month subscription and sends `roll`), `bars -> this` (daily volumes via `HistoricalBarFetcher`), `this -> feeds`, `this -> optfeeds`, `this -> bars` (each swaps contract on a change). cond (warn): "All three products are pinned by hand (GCZ6, ESZ6, NQZ6), and the pin outranks everything. The volume check is switched on for gold only and can do nothing while the pin is set. ES went dark for three days in September when its contract expired under a pin; the next expiry needs a hand roll again." Evidence: `docker-compose.yml:26,77,113,150,177,257`; `src/booksmart/core/roll_gate.py:134-135`; `src/booksmart/main.py:179-180,4924-4976,6540`; `active_instrument.py:1-135`.
2. **ES/NQ options trade tap** (`src/booksmart/options/feeds/factory.py:189-274`, `src/booksmart/main.py:3188-3237,6263-6284`). A second options reader for ES and NQ that listens only to trade prints of CME options on futures, through the bridge, and feeds the unusual-options detector. It never feeds the options analytics, which stay on the delayed CBOE chain. Edges: `nats -> tap` (`rithmic.options.trade.*`), `tap -> uoa`. Could be a line inside `optfeeds` instead of a node. cond (note): on when the profile sets `uoa: true` (`config/profiles/es-draft.yaml:22`, `nq-draft.yaml:22`); a failure to connect is logged and the product carries on without alerts.
3. **Book reseed and repair** (`src/booksmart/feeds/book_reseed.py`, `src/booksmart/main.py:2228-2329`). Asks the bridge to send the whole order book again when the product's copy is empty after a crash, or was damaged by a queue overflow. It waits for the queue to calm down first, spaces requests five minutes apart, and stops after 20 per connection. Edges: `feeds -> nats -> bridge` on `rithmic.command` (`reseed`). Best shown inside `feeds`; the inside steps below cover it. cond: as proposed on the feeds node.
4. **Order book rebuild** (`src/booksmart/feeds/rithmic/order_book.py`, 428 lines). Turns the stream of book-by-price updates into one current book that the heatmap and the liquidity, absorption and refill indicators all read. It knows whether it holds a full picture (seeded) or not. Edges: inside `feeds`; read by the indicators district. cond: a lost update can leave a "ghost" price level; on 2026-09-29 NQ's book was crossed for the whole cash session (D621).
5. **Gateway failover** (`services/rithmic-bridge/src/Rithmic/GatewaySelector.cs`). The bridge holds an ordered list of Rithmic gateways and moves on when one fails: after three transport failures in a row, never on a bad password, and at once and for good when a gateway refuses the data plant. Inside `bridge`. cond (note): added after a 35-hour outage on 2026-08-19.
6. **Bridge status and counters** (`services/rithmic-bridge/src/Metrics/BridgeMetrics.cs`). Every 5 seconds the bridge publishes its state, heartbeat round-trip time, message counts, dropped-tick count, queue depth, current gateway and memory on `rithmic.status`. The feed reads it to detect a bridge restart. Inside `bridge`; edge `bridge -> nats -> feeds` (`rithmic.status`).
7. **Live-bar and history clients in the bridge** (`services/rithmic-bridge/src/Rithmic/LiveBarClient.cs`, `HistoryPlantClient.cs`). Two extra logins to Rithmic's history service, one streaming live minute bars and one replaying history on request. They are the bridge half of the `bars` node, and the reason for the one-session clash. Inside `bridge`.

Checked and not on this path: the `watchdog` service depends only on the database and has no bus address (`docker-compose.yml:273-292`). `FEED_MODE` synthetic and replay feeds exist (`src/booksmart/feeds/simulator/`) and don't run in production.

## Proposed inside steps

**bridge** (existing four steps, corrected):
1. Connect. Logs in to Rithmic over a secure socket, trying the next gateway in its list if one fails.
2. Route. Sorts each incoming message by its template number: trade, quote, book, open interest, front-month change, forced logout.
3. Translate. Turns each message into BookSmart's compact tick, a MessagePack array of 27 fields, and stamps it with the connection number.
4. Publish. Puts the tick on a queue of 10,000 and sends it to the bus; when the queue is full the newest tick is dropped and counted.
5. Listen. Takes one command at a time off `rithmic.command` and reports its state every 5 seconds on `rithmic.status`.

**feeds** (new):
1. Wait. Reads `rithmic.status` until the bridge says it is streaming.
2. Subscribe. Asks the bridge for trades, quotes and book-by-price for the active contract.
3. Decode. Unpacks each tick; a trade with no stated side gets one from the quotes around it.
4. Queue. Puts the event on a queue of 50,000; when full, a quote is dropped, or the oldest event is pushed out and a lost book update marks the book untrusted.
5. Rebuild. Applies book updates to the in-memory order book and hands every event to the product.
6. Repair. If the book is empty after start, or untrusted after an overflow, asks the bridge to send it whole again once the queue has been calm for 10 seconds.

**optfeeds**, gold path (new):
1. Discover. Asks the bridge to list every gold option, monthly and weekly; the walk takes over two minutes and the answer is saved to disk for up to seven days.
2. Filter. Keeps strikes within the price band of the market and inside the days-to-expiry limit.
3. Subscribe. Takes trades and open interest for the whole chain, and quotes only for the kept strikes.
4. Price. Works out the greeks itself from each quote and the live futures price.
5. Hand on. Sends the chain to the options analytics and each trade print to the unusual-activity detector.

**bars** (new):
1. Load. Reads the stored bars for the active contract from the database.
2. Heal. Asks the bridge for one history replay to fill the gap between the last stored bar and now.
3. Stream. Reads each live bar from `rithmic.bars.live.*`, ignoring bars for any other contract.
4. Relabel. Moves each bar's time from Rithmic's closing edge to the opening edge.
5. Store. Writes each bar to the database once it has closed.

## Anything else a redraw should know

- The trace's bridge hop shows a trade as JSON with a text aggressor and an ISO time. The wire format is a MessagePack array: type 1, symbol, exchange, `ssboe` seconds, `usecs`, price, size, aggressor 1 or 2, session volume, then the connection number and a snapshot flag at positions 25 and 26 (`NormalizedTick.cs:14-134`). The snapshot flag marks a restated last trade after a subscribe, not a new print.
- The `feeds -> recorder` edge should start at `nats`. That belongs to the storage district's leg too.
- `AGENTS.md` is wrong on two details this leg checked: the bridge command names (`subscribe_options`, `unsubscribe_options` don't exist; `reseed` and `history_replay` are missing) and `connected=true` on `rithmic.status` (the field is `state`). The dispatcher may want to carry that back; I changed nothing.
- `AGENTS.md`'s "about 2,400 strikes, three quarters of feed messages" is a 2026-08-31 reading. Two cuts landed after it (quotes only for in-band strikes, D495; band 200 to 120 on gold, D590). The 2026-09-22 reading is 1,134 strikes across 12 roots and 67.4% of traffic, taken before the band cut was measurable. The current figure is not measured.
- Not settled, all live state or past measurements: whether the running nats container really has no host ports; how many minutes of bars a restart costs today; the 15-of-18 forced-logout figure; the Sunday maintenance window. D575 also records, as observed and not diagnosed, that the newest calendar fetch in the store was 2026-09-19 with no row for the week of 09-21; whether the calendar fetch is running today needs one database query.
- I did not open `ai/context_engine.py`, `feeds/rithmic/order_book.py` beyond its seed constant, `news/store.py` beyond its header, or `LiveBarClient.cs`; claims about those rest on the callers and on the work-inventory rows cited.

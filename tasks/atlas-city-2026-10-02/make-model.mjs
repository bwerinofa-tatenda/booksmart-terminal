// Authors viz/src/model.json for the city atlas and validates it.
import { writeFileSync, mkdirSync } from 'node:fs';
import { dirname } from 'node:path';

const OUT = process.argv[2];

const meta = {
  title: 'BookSmart',
  subtitle: 'how a print on the COMEX tape becomes a signal on your phone',
  intro:
    'BookSmart watches the futures tape for three products (gold, the S&P 500 and the Nasdaq 100) and turns what it sees into a small number of trade signals delivered to Telegram and a dashboard. This map draws the running system as a port town: <mark>every building is code that executes today</mark>, not a plan. The exchanges stand on the far shore and the bridge is the only way in. Cargo lands at the harbour, is carried up the avenue through the instrument quarter, judged at the courts, struck at the Mint and sent out from the dispatch quarter. The vaults lie south of the avenue and the public works north of it.',
  howto:
    'Choose a building to read what it does. <mark>How it\'s built</mark> names the real files and classes, and <mark>Condition</mark> says what is wrong with it or switched off today. The vehicles on the streets are messages; choose one to read what is on the wire. Payloads show the real shape with made-up values. <mark>Follow a print</mark> walks one trade from the exchange to your phone.',
  asBuilt: '777361c0',
  date: '2026-10-02',
  census: [
    { label: 'Products', value: '3' },
    { label: 'Containers', value: '8' },
    { label: 'Python modules', value: '230' },
    { label: 'Test files', value: '450' },
    { label: 'Dashboard files', value: '466' },
    { label: 'Bridge C# files', value: '41' },
    { label: 'Migrations', value: '48' },
    { label: 'Decisions', value: 'to D621' },
    { label: 'Live without a build', value: '6 paths', flag: true },
  ],
};

const grid = { cols: 56, rows: 25 };

const land = [
  [0, 8, 3, 16], // the far shore
  [1, 18, 3, 21], // the ferry island
  [4, 4, 5, 5], // the lighthouse rock
  [9, 2, 54, 23], // the town
];

const districts = [
  { id: 'tape', name: 'The Harbour', blurb: 'The tape: where the data comes from and how it gets in', hue: '#2F8F95',
    plate: [[0, 8, 3, 16], [1, 18, 3, 21], [10, 6, 16, 18]], label: { i: 10.3, j: 6.85, size: 22 } },
  { id: 'spine', name: 'The Spine', blurb: 'The three things that hold one product process together', hue: '#6E7C8E',
    plate: [[14, 9, 16, 11], [27, 13, 34, 16]], label: { i: 27.3, j: 16.85, size: 16 } },
  { id: 'read', name: 'Instrument Quarter', blurb: 'Reading the tape: each building measures one thing', hue: '#3F86CF',
    plate: [[18, 6, 25, 18]], label: { i: 18.3, j: 8.85, size: 22 } },
  { id: 'judge', name: 'The Courts', blurb: 'The judgement: one snapshot, seven readers, and the models that write the briefs', hue: '#7D62D6',
    plate: [[27, 6, 34, 11]], label: { i: 27.3, j: 8.85, size: 22 } },
  { id: 'decide', name: 'Mint Quarter', blurb: 'The decision: where a reading becomes a signal, or does not', hue: '#B4862C',
    plate: [[36, 6, 42, 15]], label: { i: 36.3, j: 8.85, size: 22 } },
  { id: 'out', name: 'Dispatch', blurb: 'What comes out: Telegram, the socket, the dashboard', hue: '#C2607F',
    plate: [[44, 6, 54, 18]], label: { i: 44.3, j: 8.85, size: 22 } },
  { id: 'keep', name: 'The Vaults', blurb: 'What it remembers: the database and everything that writes to it', hue: '#9A6B3F',
    plate: [[27, 17, 42, 23]], label: { i: 27.3, j: 20.85, size: 22 } },
  { id: 'alive', name: 'Public Works', blurb: 'Keeping it alive: config, clocks, monitoring, deploy', hue: '#6F9440',
    plate: [[18, 2, 48, 4]], label: { i: 39.3, j: 3.85, size: 22 } },
];

const roads = [
  { kind: 'street', cells: [3, 9, 3, 15] },
  { kind: 'bridge', cells: [4, 12, 8, 12] },
  { kind: 'lane', cells: [6, 5, 8, 5] },
  { kind: 'lane', cells: [4, 20, 8, 20] },
  { kind: 'street', cells: [9, 3, 9, 22] },
  { kind: 'avenue', cells: [10, 12, 53, 12] },
  { kind: 'street', cells: [10, 5, 49, 5] },
  { kind: 'street', cells: [10, 19, 49, 19] },
];
for (const i of [17, 26, 35, 43, 49]) {
  roads.push({ kind: 'street', cells: [i, 6, i, 11] });
  roads.push({ kind: 'street', cells: [i, 13, i, 18] });
}

const parks = [
  [10, 7, 13, 8], [10, 3, 16, 4],
  [10, 13, 16, 13], [18, 13, 25, 13], [36, 13, 42, 13], [44, 13, 48, 13],
  [36, 6, 42, 7], [18, 21, 25, 22], [44, 16, 48, 18], [44, 21, 53, 22], [51, 14, 53, 17],
];

const nodes = [];
const N = (id, name, place, group, kind, rank, at, size, h, form, t) =>
  nodes.push({ id, name, place, group, kind, rank, at, size, h, form, ...(t.door ? { door: t.door } : {}),
    does: t.does, built: t.built, files: t.files, ...(t.inside ? { inside: t.inside } : {}), cond: t.cond || [] });
const S = (n, d) => ({ n, d });
const C = (l, t) => ({ l, t });

// ---------------------------------------------------------------- the tape
N('rithmic', 'Rithmic', 'The Far Exchange', 'tape', 'ext', 2, [1, 11], [2, 3], 64,
  { type: 'block', style: 'office', roof: 'flat', props: ['mast'] }, {
  does: 'The exchange data vendor. Every futures trade, every change to the best bid and offer and every change to the order book on COMEX and CME arrives from here. So do gold\'s option quotes and the option trade prints for ES and NQ. Nothing in BookSmart invents market data.',
  built: 'Reached over a secure socket with a Protobuf wire format, 34 message definitions. Python never speaks to it; only the C# bridge holds the connection. The bridge keeps an ordered list of Rithmic gateways and moves to the next one when a gateway fails.',
  files: ['services/rithmic-bridge/src/Proto/'],
  cond: [
    C('note', 'Rithmic\'s history service allows one login at a time. The live-bar login and a history replay each log in, so a replay throws the live-bar login off and the bars stop for some minutes after a restart. A fix is written and not connected (HistoryPlantLease, work-inventory #155). The minutes lost per restart have not been re-measured since August.'),
    C('note', 'All three products are pinned by hand to the December contracts (GCZ6, ESZ6, NQZ6). Nothing rolls them automatically.'),
  ],
});

N('cboe', 'CBOE chains', 'The Ferry Landing', 'tape', 'ext', 3, [2, 19], [2, 2], 30,
  { type: 'block', style: 'warehouse', roof: 'gable-i', props: [] }, {
  does: 'Delayed option chains for the S&P 500 index and the Nasdaq 100 index, about 15 minutes behind, with the greeks already worked out. BookSmart shifts the index strikes into futures points so they line up with ES and NQ. It feeds the options analytics only (gamma, walls, hedging); unusual-options alerts for ES and NQ come from real CME trade prints through the bridge instead.',
  built: 'Polled over HTTP every 10 minutes by CboeOptionsFeed. _SPX for ES, _NDX for NQ. The shift into futures points is the product\'s own futures price minus the forward implied by the at-the-money puts and calls, taken as the median of the last five fetches. If CBOE_BASE_URL is unset the product starts with no options data instead of failing.',
  files: ['src/booksmart/options/feeds/cboe_feed.py'],
  cond: [C('dark', 'The two products are not symmetric. ES polls nearly round the clock. NQ polls only between 09:15 and 16:30 New York time, so NQ\'s options are dark overnight and all weekend after any restart.')],
});

N('bridge', 'Rithmic bridge', 'The Bridge', 'tape', 'svc', 1, [4, 12], [5, 1], 46, { type: 'bridge' }, {
  door: [6, 12],
  does: 'The one program that talks to Rithmic. It logs in, keeps the connection alive, turns Rithmic\'s messages into BookSmart\'s own compact format and puts them on the message bus. It also takes orders from the Python side: watch this contract, stop watching it, send the order book again, switch to the next contract, list the option strikes, watch these strikes, say which contract is the front month, replay history.',
  built: 'A .NET 8 program, 22 source files and 19 test files, with 34 protobuf definitions. MessageRouter sorts incoming messages by template number: 150 trade, 151 best bid and offer, 156 book by price, 160 book by order, 158 open interest, 116 front-month change, 77 forced logout. NatsPublisher writes ticks as MessagePack through a queue of 10,000 and stamps each with a connection number, so a reader can tell that a tick belongs to a new login. CommandListener reads eleven commands off rithmic.command, one at a time. GatewaySelector moves to the next Rithmic gateway after three transport failures in a row, and at once if a gateway refuses the data plant. Reconnects back off from 1 second to 60 with jitter. Status goes out every 5 seconds on rithmic.status with one of three states: STREAMING, CONNECTING, DISCONNECTED.',
  files: ['services/rithmic-bridge/src/Program.cs', 'services/rithmic-bridge/src/Rithmic/MessageRouter.cs', 'services/rithmic-bridge/src/Nats/NatsPublisher.cs', 'services/rithmic-bridge/src/Nats/CommandListener.cs', 'services/rithmic-bridge/src/Rithmic/GatewaySelector.cs', 'services/rithmic-bridge/src/Rithmic/FrontMonthResolver.cs', 'services/rithmic-bridge/src/Rithmic/LiveBarClient.cs', 'services/rithmic-bridge/src/Rithmic/HistoryPlantClient.cs', 'services/rithmic-bridge/src/Models/NormalizedTick.cs'],
  inside: [
    S('Connect', 'Logs in to Rithmic over a secure socket, trying the next gateway in its list if one fails.'),
    S('Route', 'Sorts each incoming message by its template number: trade, quote, book, open interest, front-month change, forced logout.'),
    S('Translate', 'Turns each message into BookSmart\'s compact tick, a MessagePack array of 27 fields, and stamps it with the connection number.'),
    S('Publish', 'Puts the tick on a queue of 10,000 and sends it to the bus. When the queue is full the newest tick is dropped and counted.'),
    S('Listen', 'Takes one command at a time off rithmic.command and reports its state every 5 seconds on rithmic.status.'),
  ],
  cond: [
    C('warn', 'The healthcheck does not mean the bridge is ready. It only proves the status loop still touches a file every five seconds, so it catches a wedged loop and nothing else. It does not test the exchange connection.'),
    C('warn', 'The products start as soon as the bridge container starts, not when it is connected. To know it is connected, read rithmic.status and wait for state to be STREAMING.'),
    C('note', 'Commands run one at a time. A book re-send (reseed) holds the line for its delay, 500 ms by default, and every other command waits behind it.'),
    C('note', 'When the outgoing queue of 10,000 ticks fills, new ticks are dropped and counted in the status message as nats_dropped_ticks.'),
  ],
});

N('nats', 'NATS message bus', 'Central Station', 'tape', 'svc', 1, [10, 10], [3, 2], 34,
  { type: 'block', style: 'warehouse', roof: 'vault', props: ['clock'] }, {
  does: 'The message bus in the middle of everything. The bridge writes to it and the Python feeds read from it. It is what keeps the exchange connection in one process and the analysis in another.',
  built: 'Core NATS, no JetStream, so nothing is stored: a message nobody is listening for is gone. Subjects: rithmic.{trade,bbo,mbp,mbo}.{symbol}.{exchange} for futures, rithmic.options.{trade,bbo}.* for options, rithmic.options.discovered.* for the strike list, rithmic.bars.live.* and rithmic.history.bars.* for bars, rithmic.front_month.*, rithmic.command, rithmic.status, rithmic.history.status. Ticks and bars are MessagePack; commands, status and front-month messages are JSON. The largest allowed message is 8 MiB, because the option strike list for gold can pass 1 MiB.',
  files: ['docker-compose.yml', 'deploy/nats-server.conf', 'deploy/docker-compose.caddy.yml'],
  cond: [
    C('note', 'The bus is closed to the host on purpose: the production overlay clears ports 4222 and 8222, so a probe of localhost:4222 hangs. Run any check from inside the compose network at nats://nats:4222.'),
    C('note', 'A slow reader is cut off after 30 seconds of unwritten data.'),
  ],
});

N('feeds', 'Market feeds', 'Tape Wharf', 'tape', 'proc', 2, [10, 14], [3, 2], 30,
  { type: 'block', style: 'warehouse', roof: 'sawtooth', teeth: 3, props: [] }, {
  does: 'Reads the futures tape off the bus for one product: every trade, every change in the best bid and offer, every change in the order book. It rebuilds the order book in memory and hands each event to the rest of the product. If the bridge restarts, or the book loses its picture, it notices and repairs itself.',
  built: 'NatsFeed in feeds/nats_feed.py, on the BaseFeed interface in feeds/base.py. It holds a queue of 50,000 events. When the queue is full a quote is thrown away at the door and anything else pushes out the oldest event; if the event pushed out was a book update, the book is marked as no longer trustworthy. It watches rithmic.status: a bridge that restarted gets its subscriptions sent again, and the product is told there was a gap and waits 60 seconds before trusting indicators. feeds/rithmic/order_book.py rebuilds the book. feeds/book_reseed.py asks the bridge to send the whole book again, once at start if needed and again after an overflow. FEED_MODE picks the source: nats in production, synthetic or replay for tests.',
  files: ['src/booksmart/feeds/base.py', 'src/booksmart/feeds/nats_feed.py', 'src/booksmart/feeds/book_reseed.py', 'src/booksmart/feeds/rithmic/order_book.py', 'src/booksmart/feeds/simulator/'],
  inside: [
    S('Wait', 'Reads rithmic.status until the bridge says it is streaming.'),
    S('Subscribe', 'Asks the bridge for trades, quotes and book-by-price for the active contract.'),
    S('Decode', 'Unpacks each tick. A trade with no stated side gets one from the quotes around it.'),
    S('Queue', 'Puts the event on a queue of 50,000. When full, a quote is dropped, or the oldest event is pushed out and a lost book update marks the book untrusted.'),
    S('Rebuild', 'Applies book updates to the in-memory order book and hands every event to the product.'),
    S('Repair', 'If the book is empty after start, or untrusted after an overflow, asks the bridge to send it whole again once the queue has been calm for 10 seconds.'),
  ],
  cond: [
    C('warn', 'At the cash open NQ\'s queue of 50,000 events overflows and book updates are lost. Since 2026-09-30 the book is marked untrusted when that happens and re-requested once the queue calms down (D621). Each request also interrupts trades and quotes for about 0.6 seconds, by one measurement, and a product may ask at most 20 times per connection. The overflow itself is not fixed.'),
    C('note', 'A lost book update can leave a ghost price level. On 2026-09-29 NQ\'s book was crossed for the whole cash session, which is what the repair exists for.'),
    C('note', 'BaseFeed is a cross-cutting interface. Changing it is a stop-and-discuss condition, not an ordinary edit.'),
  ],
});

N('optfeeds', 'Options feeds', 'Options Wharf', 'tape', 'proc', 3, [14, 14], [3, 2], 30,
  { type: 'block', style: 'warehouse', roof: 'gable-i', props: [] }, {
  does: 'Brings in the option market for each product. Gold gets live quotes and trades for its monthly and weekly options through the bridge. ES and NQ get a delayed index chain from CBOE for the analytics, and separately the live trade prints of their own CME options for unusual-activity alerts.',
  built: 'OPTIONS_PROVIDER picks the path: rithmic for gold, cboe for ES and NQ. For gold, NatsOptionsFeed asks the bridge to list the strikes (the walk takes over two minutes), keeps the ones within a price band of the market and a days-to-expiry limit, takes trades and open interest for the whole chain and buys quotes back only for the strikes inside the band. The strike list is saved to disk and reused for up to seven days. For ES and NQ, CboeOptionsFeed polls the delayed index chain, and a second trade-only NatsOptionsFeed (the tap) listens to CME option trades. All on the BaseOptionsFeed interface.',
  files: ['src/booksmart/options/feeds/factory.py', 'src/booksmart/options/feeds/nats_options_feed.py', 'src/booksmart/options/feeds/cboe_feed.py', 'src/booksmart/options/feeds/config.py', 'src/booksmart/options/feeds/base.py', 'src/booksmart/options/types.py'],
  inside: [
    S('Discover', 'Asks the bridge to list every gold option, monthly and weekly. The walk takes over two minutes and the answer is saved to disk for up to seven days.'),
    S('Filter', 'Keeps strikes within the price band of the market and inside the days-to-expiry limit.'),
    S('Subscribe', 'Takes trades and open interest for the whole chain, and quotes only for the kept strikes.'),
    S('Price', 'Works out the greeks itself from each quote and the live futures price.'),
    S('Hand on', 'Sends the chain to the options analytics and each trade print to the unusual-activity detector.'),
  ],
  cond: [
    C('warn', 'Gold\'s option quotes are the heaviest stream on the wire, about two thirds of everything Rithmic sent when last measured (2026-09-22). As a stopgap for a slow link, gold\'s strike band is narrowed from 200 dollars to 120 (D590). It goes back to 200 when the link improves.'),
    C('note', 'The ES and NQ trade tap is on when the profile sets uoa to true. A failure to connect is logged and the product carries on without alerts.'),
    C('ok', 'A third provider, a delayed vendor snapshot, was removed in full (D217). Rotating its credential at the vendor is still the operator\'s.'),
  ],
});

N('bars', 'Bars and history', 'The Bar Mill', 'tape', 'proc', 3, [10, 17], [2, 2], 28,
  { type: 'block', style: 'plain', roof: 'gable-j', props: ['chimney'] }, {
  does: 'Keeps one-minute bars for each product: the live bar as it forms, and history on request. The bars are saved to the database once they close, so a restart starts from what is stored and fetches only the gap.',
  built: 'RithmicBarFeed in feeds/bars/feed.py reads rithmic.bars.live.* on its own bus connection, relabels each bar from Rithmic\'s closing time to its opening time, keeps the series in memory and writes each closed bar to the database. At start it loads the stored bars and asks for one history replay to fill the gap at the end. HistoricalBarFetcher in feeds/historical.py sends history_replay and reads rithmic.history.bars.*: minute, second, daily and volume-profile bars. The roll check also uses it to read daily volumes.',
  files: ['src/booksmart/feeds/bars/feed.py', 'src/booksmart/feeds/bars/repository.py', 'src/booksmart/feeds/bars/series.py', 'src/booksmart/feeds/historical.py'],
  inside: [
    S('Load', 'Reads the stored bars for the active contract from the database.'),
    S('Heal', 'Asks the bridge for one history replay to fill the gap between the last stored bar and now.'),
    S('Stream', 'Reads each live bar from rithmic.bars.live.*, ignoring bars for any other contract.'),
    S('Relabel', 'Moves each bar\'s time from Rithmic\'s closing edge to the opening edge.'),
    S('Store', 'Writes each bar to the database once it has closed.'),
  ],
  cond: [C('warn', 'Live bars and history share one Rithmic login slot. A history replay throws the live-bar login off, so bars stop for some minutes after a restart and then recover on their own. The fix is written and not connected (work-inventory #155).')],
});

N('roll', 'Contract choice and roll', 'The Pilot House', 'tape', 'proc', 3, [13, 17], [2, 2], 30,
  { type: 'block', style: 'plain', roof: 'hip', props: ['vane'] }, {
  does: 'Decides which contract month each product trades and when to move to the next one. When the answer changes, the feed, the options feed and the bars all swap contract and every indicator is reset.',
  built: 'core/active_instrument.py resolves the contract in a fixed order of authority: a hand-set pin, then the bridge\'s front-month message, then a query to the bridge, then an environment list, then the contract calendar. core/roll_gate.py runs once a day after the close and proposes a roll only when the next month has out-traded the current one in each of the last two settled sessions; it reads daily volumes through the history fetcher. The bridge half is FrontMonthResolver.',
  files: ['src/booksmart/core/active_instrument.py', 'src/booksmart/core/roll_gate.py', 'src/booksmart/core/contract_state.py', 'src/booksmart/core/contract_calendar.py', 'services/rithmic-bridge/src/Rithmic/FrontMonthResolver.cs'],
  cond: [
    C('warn', 'All three products are pinned by hand (GCZ6, ESZ6, NQZ6), and the pin outranks everything. The volume check is switched on for gold only and can do nothing while the pin is set. ES went dark for three days in September when its contract expired under a pin; the next expiry needs a hand roll again.'),
  ],
});

N('news', 'News and calendar', 'The Lighthouse', 'tape', 'proc', 2, [4, 4], [2, 2], 62, { type: 'lighthouse' }, {
  door: [6, 5],
  does: 'What is scheduled to happen: economic releases, their forecast, their actual figure, and the headlines around them. It is how the system knows the tape is about to be told something.',
  built: 'EconomicCalendar in news/calendar.py fetches the Forex Factory weekly XML, scrapes event pages for the actual figures and the news page for headlines, and keeps high-impact events for the dollar, euro, pound and yen. Everything goes into one shared table, booksmart_data.news_items, and whichever product inserts an item first is the one that posts it. A per-product setting decides the role: gold fetches and posts to Telegram, ES and NQ fetch only, and a product set to off reads the shared table through NewsStoreReader without fetching. Fetch state lives in calendar_state.json in the data directory.',
  files: ['src/booksmart/news/calendar.py', 'src/booksmart/news/store.py'],
  cond: [
    C('warn', 'Every stored release time is late by the New York offset, four hours in summer and five in winter, because the feed\'s UTC times are read as Eastern. A brief or dashboard that names a release time is that much late. No signal rule reads the calendar, so no signal moved. The fix is deferred with a trigger (D575).'),
  ],
});

// ---------------------------------------------------------------- the spine
N('runtime', 'The runtime', 'The Roundhouse', 'spine', 'proc', 1, [14, 9], [3, 3], 44, { type: 'rotunda' }, {
  does: 'The process that builds everything and runs the main loop. Every trade and every book update from the feed passes through here, and it hands each one directly to the indicators in a fixed order. It also runs about twenty timed loops beside the stream: snapshots, session changes, finalizing absorption, regime checks and health monitoring. One runs per product, so three run.',
  built: 'python -m booksmart runs main.py. process_feed reads the feed and, for each trade, publishes it on the event bus and then calls large trades, absorption, delta, volume profile, signed volume imbalance, level reaction and the heatmap, in that order, then asks the orchestrator to check open signals against the print. Book events go to the order book, the heatmap and level reaction. The loop body runs only inside market hours. A reconnect or a contract roll resets every indicator.',
  files: ['src/booksmart/main.py', 'src/booksmart/__main__.py'],
  inside: [
    S('Gate', 'The loop body runs only inside market hours.'),
    S('Publish', 'The trade goes on the event bus for the screen and the episode tracker.'),
    S('Large trades', 'Checked first, and any alert or follow-through is published at once.'),
    S('Flow', 'Absorption, then delta, then the volume profile, then signed volume imbalance.'),
    S('Levels', 'The level-reaction monitor and the heatmap see the print last.'),
    S('Open signals', 'The orchestrator checks the print against every live signal\'s targets and stop.'),
  ],
  cond: [
    C('note', 'Direct calls in, events out. The indicators are fed by ordinary method calls and publish their results on the event bus, the opposite of what most readers assume. Three consumers are fed from the bus instead: flow absorption, level reaction\'s flow inputs, and the episode tracker.'),
    C('warn', 'The hand-drawn architecture diagram in the repo shows the bus feeding the indicators. The code disagrees. Where the two conflict, the loop in main.py is what runs.'),
    C('note', 'Construction and start are far apart. Objects are built in one long block near the top and only connected and started thousands of lines later, so a thing existing is not evidence it was ever started.'),
  ],
});

N('bus', 'Event bus', 'The Notice Hall', 'spine', 'proc', 2, [31, 14], [3, 2], 30,
  { type: 'block', style: 'civic', roof: 'flat', props: ['flags:2'] }, {
  does: 'The in-process message board. A component publishes an event of some class and every handler signed up for that class receives it. Indicators do not read from it: the runtime calls them directly. What crosses the bus is their output, on its way to the screen, the database, the episode tracker and Telegram.',
  built: 'EventBus in core/event_bus.py, about a hundred lines: subscribe, publish (awaits async handlers together) and publish_sync (fire and forget). About 30 event classes are published in all. The socket server signs up for 22 of them. main.py signs up the persistence and Telegram handlers. The episode tracker, episode emission, the unusual-options signal provider and flow absorption sign up for their own inputs.',
  files: ['src/booksmart/core/event_bus.py', 'src/booksmart/core/types.py'],
  cond: [
    C('dark', 'The options update and the liquidity state transition are published and nobody listens. Publishing is not evidence that anything is listening.'),
    C('note', 'Order-book events never cross the bus; the loop hands them to the book and the heatmap directly.'),
    C('note', 'Telegram handlers are still signed up for most indicator alerts, but the delivery whitelist carries no topic for them, so nothing is posted.'),
  ],
});

N('orch', 'Orchestrator', 'The Conductor\'s House', 'spine', 'proc', 2, [27, 14], [3, 2], 40,
  { type: 'block', style: 'office', roof: 'hip', props: [] }, {
  does: 'Runs the judgement. One instance builds the bias: it takes the snapshot, classifies it, counts the votes and writes the directive. A second instance, the production one, turns that directive into a trade every signal slot and publishes it. A third is a staging copy that is off unless a flag turns it on.',
  built: 'ai/orchestrator.py, 4,459 lines. _build_specialist_bias_cycle is the bias cycle; generate_signal is the signal slot; _build_mech_candidate and _apply_mechanical_geometry make the trade without a model. It publishes SignalGenerated and SignalUpdated on the event bus. Two cadences: the bias cycle runs on the brief triggers (each hour, the session open, by hand), and the signal slot runs on its own loop and reuses the latest bias, rebuilding the snapshot of the market each time. A slot with no current bias is recorded as skipped, not as an error.',
  files: ['src/booksmart/ai/orchestrator.py'],
  inside: [
    S('Snapshot', 'Take the snapshot from the context engine.'),
    S('Read', 'Run the seven readers and store their findings.'),
    S('Count', 'Count the votes and store the panel.'),
    S('Write', 'Distil the rule inputs and write the directive.'),
    S('Validate', 'Check the directive against the code\'s own count and store the brief.'),
    S('Hand on', 'Give the snapshot (panel, directive, producer) to the signal slots until the next cycle.'),
  ],
  cond: [
    C('dark', 'The staging instance ships dark behind a flag, with its own private event bus and staging tables.'),
    C('note', 'The instance named specialist_shadow_orchestrator is not a shadow. It is the only producer of the live bias, and since the mechanical sprint what it runs is code, not models. The name is residue, and so are the staging table names that hold its live findings.'),
    C('note', 'The two switches that put the mechanical path on live in the environment file, which this map did not read. The record says both have been on since 2026-08-05.'),
  ],
});

// ---------------------------------------------------------------- reading the tape
N('kz', 'Sessions', 'The Clock Tower', 'read', 'ind', 3, [18, 6], [1, 1], 78,
  { type: 'block', style: 'plain', roof: 'hip', props: ['clock'] }, {
  does: 'Tells the rest of the system which trading session it is: Sydney, Asia, London or New York. A session change resets the session delta total, recomputes the session high and low and refreshes the candles.',
  built: 'KillzoneScheduler in killzones/scheduler.py is a clock lookup: four sessions that cover the whole day (Sydney 21:00 to 00:00 UTC, Asia 00:00 to 07:00, London 07:00 to 13:00, New York 13:00 to 21:00), with daylight saving handled. The old eleven killzone windows are removed; the directory keeps the old name. It has no timer of its own: the runtime asks it every thirty seconds and sends the current session to the screen. The exchange holiday table is in products/cme_holidays.py.',
  files: ['src/booksmart/killzones/scheduler.py', 'src/booksmart/products/cme_holidays.py', 'src/booksmart/core/market_hours.py'],
  cond: [],
});

N('large', 'Large trades', 'The Weigh House', 'read', 'ind', 3, [21, 6], [2, 2], 34,
  { type: 'block', style: 'plain', roof: 'gable-j', props: [] }, {
  does: 'Isolates prints big enough to matter on their own, then keeps watching to see whether the size was the start of something.',
  built: 'LargeTradeTracker in indicators/large_trades/tracker.py. A print at or above the floor raises an alert, then one-minute and five-minute windows measure whether same-side volume followed. The floor is 20 contracts on gold, 25 on ES and 15 on NQ, set to equal notional size, not to a percentile. Each alert carries the burst it belongs to and how concentrated the flow is.',
  files: ['src/booksmart/indicators/large_trades/tracker.py'],
  cond: [C('note', 'The Telegram command that set the floor by hand has no topic behind it and can\'t be reached.')],
});

N('conc', 'Concentration', 'The Sorting Sheds', 'read', 'ind', 3, [24, 6], [2, 2], 30, { type: 'cluster' }, {
  does: 'Works out whether a run of prints on one side is one participant working a large order or many small ones. It is a helper, not a stage of its own: large trades and the episode tracker each keep one.',
  built: 'MetaOrderClusterer in indicators/concentration/clusterer.py groups same-side prints into bursts; metrics.py scores them (a concentration index, the top burst\'s share, the clip profile). The runtime never calls it directly, and its reading reaches the context engine only as fields on large-trade alerts.',
  files: ['src/booksmart/indicators/concentration/clusterer.py', 'src/booksmart/indicators/concentration/metrics.py'],
  cond: [],
});

N('svi', 'Signed volume imbalance', 'The Balance', 'read', 'ind', 2, [18, 10], [2, 2], 60,
  { type: 'block', style: 'office', roof: 'flat', props: ['vane'] }, {
  does: 'Measures how one-sided the buying and selling is, and which way it leans. It is the most load-bearing reading in the system: one of the two flow votes, and the source of the flow regime.',
  built: 'indicators/svi/tracker.py. Trades are bucketed by volume, each bucket scores (buy - sell) / total with the sign kept, and a short and a long window average the buckets. Beside the pressure it reports persistence, run length, flip rate and whether price agrees with the flow. The reported regime is confirmed: a new label must hold for three bucket closes (two when it is an escalation) before it replaces the old one. The pressure gate is 0.145 on gold, 0.065 on ES and 0.075 on NQ. Nothing is posted to Telegram: no profile carries a topic for it. TELEGRAM_VPIN_THREAD_ID survives only as an unused alias; there is no vpin directory and no VPIN calculation.',
  files: ['src/booksmart/indicators/svi/tracker.py', 'src/booksmart/indicators/svi/config.py'],
  inside: [
    S('Fill a bucket', 'Prints accumulate until 400 contracts have traded (gold).'),
    S('Score it', '(buy - sell) / total, signed, between -1 and +1.'),
    S('Average', 'A short window of 10 buckets and a long window of 50.'),
    S('Describe', 'Persistence, run length, flip rate, and whether price agrees with the flow.'),
    S('Label', 'An instant regime from those numbers, WARMING_UP until enough buckets exist.'),
    S('Confirm', 'The label must hold for three bucket closes before it becomes the reported regime.'),
  ],
  cond: [
    C('warn', 'This is not VPIN and it is not flow toxicity, whatever older documents call it. VPIN takes the absolute value of each bucket\'s imbalance before averaging, so it cannot say which way the market leans. Here the sign is kept. The two disagree most where this reading is most confident: buckets that alternate hard between buying and selling read as highly toxic under VPIN and as zero here, which is the CHOPPY regime.'),
    C('note', 'The warm-up gate is a template setting, so tuning the product template does move it. Seeding depth is bounded by a separate window.'),
  ],
});

N('delta', 'Delta and cumulative delta', 'The Tally House', 'read', 'ind', 3, [21, 10], [2, 2], 50,
  { type: 'block', style: 'office', roof: 'gable-i', props: [] }, {
  does: 'Buying volume minus selling volume, kept over seven look-back windows from five minutes to eight hours, plus a running total for the current session and one for the whole trading day. A divergence between price and that total becomes visible here.',
  built: 'DeltaTracker in indicators/delta/tracker.py. One-second buckets feed seven rolling windows (5m, 10m, 15m, 30m, 1h, 4h, 8h). Session delta resets at each session change; full-session delta resets when Sydney opens. The same package grades price and volatility regime per window (price_regime.py, vol_regime.py) and builds the regime ladder that the regime-transition loop reads.',
  files: ['src/booksmart/indicators/delta/tracker.py', 'src/booksmart/indicators/delta/price_regime.py', 'src/booksmart/indicators/delta/vol_regime.py'],
  cond: [],
});

N('absorb', 'Absorption and sweeps', 'The Breakwater', 'read', 'ind', 3, [24, 10], [2, 2], 44,
  { type: 'block', style: 'warehouse', roof: 'sawtooth', teeth: 2, props: ['chimney'] }, {
  does: 'Detects size being absorbed without price moving: a large seller being eaten, or a bid soaking up everything thrown at it. The same machinery reports the opposite outcome, a sweep, when the level breaks.',
  built: 'indicators/absorption/detector.py runs a candidate lifecycle over a burst-volume model. A 10-second loop closes candidates whose window ran out with no further trade. A second detector, flow_absorption.py, looks for the same thing at a slower scale: heavy one-sided delta, or large-trade follow-through, that fails to move price. It is the one detector fed from the event bus instead of the stream loop.',
  files: ['src/booksmart/indicators/absorption/detector.py', 'src/booksmart/indicators/absorption/flow_absorption.py'],
  inside: [
    S('Burst', 'One-sided volume crosses the trigger, the larger of a fixed floor and a mean-plus-deviation bar.'),
    S('Pending', 'A candidate opens and waits out its confirmation window.'),
    S('Held', 'Price did not get through, and an absorption event is published.'),
    S('Broken', 'Price went through, by impact or by ratio, and a sweep event is published.'),
    S('Rejected', 'The burst fizzled, and nothing is published.'),
    S('Finalize', 'A 10-second loop closes any candidate whose window ended with no new trade.'),
  ],
  cond: [],
});

N('liq', 'Liquidity', 'The Waterworks', 'read', 'ind', 3, [18, 14], [2, 2], 36,
  { type: 'block', style: 'plain', roof: 'flat', props: ['tank'] }, {
  does: 'Watches the resting book: where size is stacked, where it is pulled, and what happens when price reaches a level it was tracking.',
  built: 'Four working parts in indicators/liquidity/. heatmap.py keeps a rolling record of resting size by price and names the key levels. dynamics.py marks where size is being stacked or pulled and classifies the book\'s regime. refill.py logs levels that keep trading without running out of displayed size. level_reaction.py follows price into each tracked level and records how the test ended; it is fed by the loop, by the event bus and by a 15-second ranking loop. cob.py, grid.py, tiering.py, clustering.py, historical_levels.py and session_references.py support them.',
  files: ['src/booksmart/indicators/liquidity/heatmap.py', 'src/booksmart/indicators/liquidity/dynamics.py', 'src/booksmart/indicators/liquidity/level_reaction.py', 'src/booksmart/indicators/liquidity/cob.py'],
  cond: [
    C('ok', 'It used to fall back silently to a gold preset when no config was passed. It now raises instead, so a missing config fails loudly.'),
    C('note', 'Not the heatmap the chart draws. That one is the column store in the Vaults, which samples the order book itself.'),
  ],
});

N('vp', 'Volume profile', 'The Profile', 'read', 'ind', 2, [21, 14], [2, 2], 44, { type: 'profile' }, {
  does: 'Builds the distribution of traded volume by price, which is where the value area, the point of control and the edges that price rejects come from.',
  built: 'VolumeProfileTracker in indicators/volume_profile/tracker.py bins every trade by price and reports the point of control, the value area, the high-volume nodes and yesterday\'s profile. acceptance.py watches minute closes outside the value area and reports when price is accepted outside it or rejected back in; the episode tracker is its only listener. analytics.py finds untested prior points of control; repository.py saves and reloads the prior day. The profile reaches the screen every 30 seconds by a direct socket broadcast, not through the event bus.',
  files: ['src/booksmart/indicators/volume_profile/tracker.py', 'src/booksmart/indicators/volume_profile/acceptance.py', 'src/booksmart/indicators/volume_profile/analytics.py', 'src/booksmart/indicators/volume_profile/repository.py'],
  cond: [
    C('warn', 'Value rejection is ruled on for all three products (2026-08-17) and had produced no VALUE rows as of 2026-09-23. The cause is not diagnosed. The flag belongs to the level-reaction monitor, not to this package.'),
    C('note', 'In the vote downstream, volume profile is context and never a vote.'),
  ],
});

N('candles', 'Candles', 'Candle Row', 'read', 'ind', 3, [24, 14], [2, 2], 44, { type: 'candles' }, {
  does: 'Reads closed candles on 15-minute, 30-minute, 1-hour, 4-hour and daily frames, plus one candle each for the Asia, London and New York sessions, and describes each one: its shape, which way it leans, how big it is against recent candles, and whether it sits at a 10-day extreme.',
  built: 'CandleReader in indicators/candles/reader.py builds the candles from stored one-minute bars; model.py describes them. It recomputes once per settled 15-minute slot, refreshed at start and from the session loop, and hands the result to the context engine. Its lean is the seventh reader\'s vote and its 15-minute candle feeds one of the emission checks. It publishes nothing on the event bus.',
  files: ['src/booksmart/indicators/candles/reader.py', 'src/booksmart/indicators/candles/model.py'],
  cond: [
    C('note', 'Live since 2026-09-28 (D617). The replay before launch found its deny inside one standard error of no effect: 22% right on denied signals against 27% on kept, over 32 signals.'),
    C('note', 'Off when bar persistence is off. A refresh that fails keeps the last result and logs a warning. A candle is used only 150 seconds after its slot closes.'),
  ],
});

N('refill', 'Refill episodes', 'The Cistern', 'read', 'ind', 3, [18, 17], [2, 2], 22,
  { type: 'block', style: 'plain', roof: 'hip', props: [] }, {
  does: 'Spots a price that keeps trading without the displayed size running out, which is what a hidden or reloading order looks like. It only keeps a log for now: nothing it finds reaches the readers, Telegram or the screen.',
  built: 'RefillTracker in indicators/liquidity/refill.py (D358), the small descendant of the retired iceberg suite. It is owned and fed by the dynamics marker. It compares volume traded at a price with the size shown there and opens an episode once traded volume passes the displayed size (floor 25 contracts). An episode ends as consumed through, pulled, price left, or faded. Each episode is published as LiquidityRefillEvent and written to refill_episodes.',
  files: ['src/booksmart/indicators/liquidity/refill.py'],
  cond: [C('note', 'Log only. Thresholds are provisional and set in code, not in the template.')],
});

N('uoa', 'Unusual options activity', 'The Observatory', 'read', 'ind', 3, [21, 17], [2, 2], 30,
  { type: 'block', style: 'civic', roof: 'dome', props: ['telescope'] }, {
  does: 'Watches every option trade for something out of the ordinary: a block, a short-dated out-of-the-money bet, or a strike trading far more than it usually does. It is the one reading that sees positioning instead of price.',
  built: 'UOADetector in options/uoa/detector.py runs three checks on each option print: block trade, short-dated out of the money, and volume spike against the strike\'s average daily volume. A high volume to open-interest ratio raises the severity. Gold\'s prints come from the bridge\'s options stream; ES and NQ from a CME options tap. A guard drops replayed prints. It is not in the context snapshot: it joins later, as a bias stamped on the stored signal by the orchestrator.',
  files: ['src/booksmart/options/uoa/detector.py', 'src/booksmart/options/uoa/signal_provider.py'],
  cond: [
    C('note', 'No topic on Telegram. Alerts are stored and shown on screen only.'),
    C('note', 'booksmart_data.uoa_alerts and public.uoa_events are both written. What the dashboard shows comes from uoa_events, so the two are not interchangeable.'),
  ],
});

N('episodes', 'Episode tracker', 'The Chronicle', 'read', 'proc', 3, [24, 17], [2, 2], 34,
  { type: 'block', style: 'office', roof: 'gable-j', props: [] }, {
  does: 'Turns live events into a log of patterns and how each one resolved: a break that was accepted, a failed auction, flow absorbed at a level, loading, a stop run that was reclaimed. A ledger keeps a long case and a short case for the product, each a score that resolved episodes move and time decays. An armed episode can also reach Telegram and the dashboard, as a message with a level and a side and no entry, stop or targets.',
  built: 'src/booksmart/episodes/. runner.py signs up on the event bus for nine event classes and runs five detectors (break_accept, failed_auction, flow_absorption, loading, stop_run_reclaim) plus level_resolution. ledger.py keeps the two cases. signals/episode_emission.py listens for an armed episode and delivers it to Telegram and the socket through one fan-out, capped per session and held back when the feed is stale. It does not pass through the orchestrator.',
  files: ['src/booksmart/episodes/runner.py', 'src/booksmart/episodes/ledger.py', 'src/booksmart/signals/episode_emission.py'],
  cond: [C('note', 'The largest listener on the event bus after the socket server.')],
});

// ---------------------------------------------------------------- the judgement
N('ctx', 'Context engine', 'The Survey Office', 'judge', 'proc', 2, [27, 10], [3, 2], 52,
  { type: 'block', style: 'office', roof: 'hip', props: [] }, {
  does: 'Builds one snapshot of the market for whoever is about to judge it. It asks each indicator for its current reading instead of listening to their events: delta, absorption and sweeps, signed imbalance, volume profile, closed candles, large trades, the book\'s key levels and ranked targets, level reactions, options positioning, the calendar and the current session. Every section carries a freshness stamp, so a stale reading can be told from a quiet market.',
  built: 'ContextEngine.build_context in ai/context_engine.py, with twelve injected readers. It returns a plain dictionary; _freshness_meta stamps section ages; on_session_change captures the previous session\'s recap.',
  files: ['src/booksmart/ai/context_engine.py'],
  cond: [
    C('note', 'An indicator is read twice by two mechanisms: pulled by name here, and separately published on the event bus for the socket and the recorder. The two can disagree about the current reading, because they are sampled at different moments.'),
    C('note', 'Unusual options activity and concentration are not in the snapshot.'),
  ],
});

N('spec', 'The readers', 'Readers\' Row', 'judge', 'proc', 2, [31, 10], [4, 2], 38, { type: 'terrace', n: 7 }, {
  does: 'Seven narrow readers, one per kind of evidence: signed imbalance, cumulative delta, the book, volume profile, large trades, options, and closed candles. Each looks at its own part of the snapshot and returns a state, a lean (long, short or neutral) and one sentence. They are plain code now; the model versions were switched off in August. A reader with nothing to read says so with a typed deferral instead of guessing.',
  built: 'ai/mech_dimensions.py holds seven classifiers, and classify_panel_findings always returns every key. They are pure: no I/O, no clock, no model. The model path, SpecialistRuntime in ai/specialists/runtime.py, is kept and gated by AI_SPECIALIST_ENABLED, which compose pins to false.',
  files: ['src/booksmart/ai/mech_dimensions.py', 'src/booksmart/ai/specialists/registry.py', 'src/booksmart/ai/specialists/contract.py', 'src/booksmart/ai/specialists/runtime.py'],
  inside: [
    S('Find', 'Find its own section of the snapshot. With none, defer as having no input of its own.'),
    S('Check freshness', 'A section that is too old defers as stale.'),
    S('Name the state', 'From fixed thresholds.'),
    S('Derive the lean', 'Long, short or neutral.'),
    S('Return', 'A finding with one plain sentence and no confidence number.'),
  ],
  cond: [
    C('warn', 'Volume profile never votes. Its classifier has no implemented rule and always defers, and the vote count leaves it out by design.'),
    C('note', 'The candle reader\'s lean is the latest closed 30-minute candle; its state is how the last 4-hour candle relates to it. A result older than 7,200 seconds defers as stale.'),
    C('note', 'A classifier that crashes is recorded as an error, not as an empty market, so a broken reader can be told from a quiet one.'),
    C('ok', 'The startup probe that used to stop the process when no model answered is skipped while the readers are mechanical.'),
  ],
});

N('skills', 'Skill files', 'The Library', 'judge', 'store', 3, [27, 6], [2, 2], 40,
  { type: 'block', style: 'civic', roof: 'gable-j', props: [] }, {
  does: 'The written instructions that make the models useful: what to look at, what matters, how to answer. This is prose, not code, and it is forked per product: editing gold\'s trader file changes gold only.',
  built: 'skills/{es,gc,nq}/{market_macro,options_flow,trader_expert}.md, plus seven shared files under skills/specialists/ that carry placeholders substituted per product.',
  files: ['skills/gc/trader_expert.md', 'skills/specialists/'],
  cond: [
    C('warn', 'This directory is mounted live into the running containers. An edit here is inside production the moment it is saved, with no build and nothing gating it. The files are read once and cached, so a running process keeps the old text and the next process start gets the new one.'),
    C('note', 'The seven specialist files are loaded only when a model specialist runs, and those are switched off.'),
  ],
});

N('prompt', 'Prompt builder', 'The Print Works', 'judge', 'proc', 3, [30, 6], [2, 2], 34,
  { type: 'block', style: 'warehouse', roof: 'sawtooth', teeth: 2, props: [] }, {
  does: 'Turns the snapshot plus the written skill files into the text sent to a model. It is per product: the same code builds a different prompt for gold than for NQ, because it resolves its skill paths out of that product\'s template.',
  built: 'ai/prompt_builder.py. _build_skills_paths reads the ai.skills block of the product\'s template and _load_skill loads each path. The template and the paths are resolved once at construction; a loaded skill is cached for the life of the process.',
  files: ['src/booksmart/ai/prompt_builder.py', 'config/templates/'],
  inside: [
    S('Resolve the template', 'Find this product\'s template through its profile.'),
    S('Read the skill paths', 'The ai.skills block names a macro, a trader and an options file.'),
    S('Load each skill', 'A missing or empty file raises instead of returning empty text.'),
    S('Substitute the tokens', 'Shared specialist files carry placeholders filled per product; an unresolved one raises.'),
    S('Assemble', 'Skills plus the snapshot become the system prompt.'),
  ],
  cond: [
    C('note', 'With the mechanical candidate on, no signal prompt is built. The skills still drive every brief the model writes.'),
    C('ok', 'A missing skill file used to log a warning and return an empty string, which once cut the gold system prompt from 83,461 characters to 628 while it kept emitting. It now raises.'),
  ],
});

N('model', 'Model driver', 'The Wireless Office', 'judge', 'proc', 3, [33, 6], [2, 2], 40,
  { type: 'block', style: 'office', roof: 'flat', props: ['mast', 'dish'] }, {
  does: 'Sends a prompt to a model and brings back one standard answer, trying the next model when one fails. Since the readers and the directive became code, it is used for the written briefs (market, daily, weekly), for the optional narrative paragraph, and for the old model signal path if that is ever switched back on.',
  built: 'ai/providers.py: six providers (DeepSeek, Alibaba, Claude, Grok, Gemini, OpenRouter), each registered only if its key is present. The orchestrator orders the attempts for each call: the primary three times, then the configured fallback models, then the provider\'s alternate models, then another provider. The brief model is DeepSeek V4.1 Flash at high effort since 2026-09-23 (D596).',
  files: ['src/booksmart/ai/providers.py', 'src/booksmart/ai/narrative.py'],
  cond: [
    C('note', 'After three tries the brief falls to two free OpenRouter models, then to the older DeepSeek models.'),
    C('note', 'The outage of 2026-07-30 to 2026-08-04 is why the mechanical path exists: with the model specialists off and nothing in their place, no signal was produced for six days.'),
    C('note', 'A chain reports the first leg\'s error as the last leg\'s cause. Confirm the component named is the one that failed.'),
    C('dark', 'The narrative layer, an optional model paragraph on top of the mechanical brief, is in the tree and off (measured 2026-09-23, D598).'),
  ],
});

// ---------------------------------------------------------------- the decision
N('fusion', 'The directive', 'The Courthouse', 'decide', 'proc', 2, [36, 10], [2, 2], 50,
  { type: 'block', style: 'civic', roof: 'gable-j', props: [] }, {
  does: 'Counts the votes and applies the rules. The five votable dimensions (flow, book, options, large prints, candles) are counted for each side, with the two flow readings collapsed into one vote because they are the same series seen two ways. Nine numbered rules then look for reasons to wait or to step the conviction down. The result is the directive: a side, a conviction, an invalidation, and the evidence lines.',
  built: 'ai/specialists/fusion.py fuse_panel is the count. ai/mech_inputs.py build_synth_inputs takes the facts the rules need out of the snapshot, and degrades a missing one to unknown instead of raising. ai/mech_directive.py synthesize_directive is pure and total: it never raises and always returns a directive. Conviction comes from how many independent dimensions agree: three or more is strong, two moderate, one weak, none wait. The rules: flow into a level that held, wait; flow into a defended book, wait; price and delta disagree, wait unless it qualifies as a reversal; the two flow readings disagree, wait; options say mean reversion, one tier down; chop inside value, wait; a sweep into nothing, capped at weak; stretched too far from value, wait unless the trend carries.',
  files: ['src/booksmart/ai/specialists/fusion.py', 'src/booksmart/ai/mech_inputs.py', 'src/booksmart/ai/mech_directive.py', 'src/booksmart/ai/dimension_ledger.py'],
  inside: [
    S('Collapse', 'Collapse the flow pair into one vote.'),
    S('Count', 'Count aligned dimensions for each side, out of five.'),
    S('Reversal gate', 'Check whether a disagreement between price and delta qualifies as a reversal.'),
    S('Rules', 'Apply rules R1 to R8 and R3b, each able to force a wait or step conviction down.'),
    S('Conviction', 'Set conviction from the count and attach the invalidation and evidence lines.'),
  ],
  cond: [
    C('ok', 'The rules read the tape\'s own readings, not a model\'s account of them.'),
    C('note', 'In August about 96% of evaluations ended in wait. That rate has not been re-measured since the readers became code.'),
  ],
});

N('veto', 'The veto', 'The Old Toll Gate', 'decide', 'proc', 3, [35, 8], [1, 1], 34, { type: 'gate' }, {
  door: [35, 8],
  does: 'A second opinion that argues the other side of a proposed trade. It only ever applied to trades a model proposed. A veto lowers the trade one tier; it does not block it. With the trade now built by code, the veto is not called.',
  built: 'orchestrator._veto_signal. Three outcomes: pass, a one-tier downgrade, or could not run, which under enforcement gates the signal.',
  files: ['src/booksmart/ai/orchestrator.py', 'src/booksmart/signals/emission.py'],
  cond: [
    C('dark', 'Skipped for every mechanically built candidate, which is every candidate while the mechanical switch is on. The one hard block it still feeds, B1, needs a fired veto, so B1 can\'t fire on that path either.'),
  ],
});

N('signals', 'Signal engine', 'The Mint', 'decide', 'proc', 1, [39, 9], [3, 3], 60,
  { type: 'block', style: 'civic', roof: 'dome', props: ['flags:2'] }, {
  does: 'Turns the directive into a trade, or declines to. Every signal slot it checks the directive still holds against the live market, builds the candidate, places the stop and targets by rule, and then runs the emission decision. A trade that passes is stored, published and sent. A slot that produces nothing is recorded too, with the reason.',
  built: 'src/booksmart/signals/ with the slot itself in orchestrator.generate_signal. Tier maps from conviction one to one: strong to high, moderate to medium, weak to low. Stops come from a strict ladder: a recipe\'s own stop, then the nearest structure, then 1.5 times the average true range, then a minimum size. Targets are 1, 2 and 3 times the actual risk, with the first target pushed out to the product minimum (30 ticks on gold, 10 on ES, 75 on NQ). Six construction recipes offer candidates in construction.py. Every slot leaves one row in signal_attempts; signals/outcomes.py logs each later confirmation, target, stop or invalidation.',
  files: ['src/booksmart/signals/geometry.py', 'src/booksmart/signals/construction.py', 'src/booksmart/signals/repository.py', 'src/booksmart/signals/attempts.py', 'src/booksmart/signals/outcomes.py'],
  inside: [
    S('Check the premise', 'The bias tracker tests the directive against the live snapshot: holds, flipped, or invalidated.'),
    S('Build the candidate', 'Side from the directive, tier from its conviction. Decline if it says wait or a same-side position is open.'),
    S('Place the stop and targets', 'The stop ladder picks the tightest stop beyond real structure; targets are 1, 2 and 3 times the risk.'),
    S('Decide emission', 'Hard checks first, then the score and the tier it earns.'),
    S('Store and publish', 'An id is assigned, the signal is saved, published on the event bus and sent. A same-side repeat inside the cooldown is dropped.'),
    S('Record the attempt', 'Every slot leaves a row, with the gate that stopped it if one did.'),
  ],
  cond: [
    C('warn', 'The construction menu is not shadow-only. The stop reader takes the required stop off every offered candidate with no gate in front of it, so changing an anchor moves live stops on all three products.'),
    C('note', 'The low-tier stop cap (5 ticks on gold, 2 on ES, 12 on NQ) is preferred and recorded, not binding. A breach is stamped on the signal and the signal still goes.'),
    C('note', 'A low-tier signal is stored and not sent to Telegram.'),
  ],
});

N('bias', 'Bias tracker', 'The Standing Watch', 'decide', 'proc', 3, [36, 14], [2, 2], 30,
  { type: 'block', style: 'plain', roof: 'hip', props: ['vane'] }, {
  does: 'Checks at every signal slot whether the directive\'s premise still holds, has flipped, or was invalidated without a clear new side. A lapsed premise declines the candidate.',
  built: 'signals/bias_tracker.py parses the directive and tests it against the live snapshot. A lapse is recorded on the attempt as MECH_BIAS_INVALID.',
  files: ['src/booksmart/signals/bias_tracker.py'],
  cond: [],
});

N('emission', 'Emission decision', 'The Assay Office', 'decide', 'proc', 2, [39, 14], [2, 2], 40,
  { type: 'block', style: 'civic', roof: 'flat', props: ['sign:PASS'] }, {
  does: 'The last gate before a signal leaves. Hard checks can stop the trade outright: the plan must be complete, the stop not already breached, the entry near the price, the geometry sound, and the latest closed 15-minute candle not controlled by the other side. Then a score sets the tier, capped by how many dimensions agree.',
  built: 'signals/emission.py. Hard checks H1 to H4 and H12, plus B1 (a fired veto with corroborated opposition). The score has a floor of 2.5 and tier lines at 4.0 and 6.5. A second set of checks, H5 to H11, belongs to the construction assessor in signals/construction.py, which judges whether a trade is anchored to a fresh event with targets on real levels; its verdict is recorded and blocks nothing.',
  files: ['src/booksmart/signals/emission.py', 'src/booksmart/signals/construction.py'],
  cond: [
    C('ok', 'The checks block on all three products since 2026-09-28 (D615): emission_decision is set to enforce in every profile.'),
    C('dark', 'archetype_construction is set to shadow on all three. It is the one shadow setting left, and the code refuses enforce at startup until the last step of that plan is built.'),
    C('warn', 'On the history measured before the switch, enforcing cost ES about two thirds of its decided signals and NQ nearly all (D615).'),
  ],
});

// ---------------------------------------------------------------- what comes out
N('telegram', 'Telegram delivery', 'The Post Office', 'out', 'out', 2, [44, 10], [2, 2], 46,
  { type: 'block', style: 'civic', roof: 'gable-j', props: ['flags:3'] }, {
  does: 'Sends the system\'s messages to one Telegram group, split into topics. Each product has its own bot and posts only four kinds of message: signal cards, market briefs, news and monitoring alerts, with the most serious alerts on their own topic. Everything else the system computes (liquidity, delta, large trades, unusual options activity) is no longer posted. A trader can type /signal_stats in the group to get a count of recent signals and how they resolved.',
  built: 'telegram/bot.py holds BookSmartBot; three run, one per product. Every outgoing message passes one function, _send_to_topic, which drops the message if the product is in observe mode (briefs excepted), drops it if the profile doesn\'t list that kind of message, waits for the per-chat rate limiter, and retries a failed send up to three times. Topic numbers come from delivery.threads in the three profiles: gold signals 14 and briefs 12, ES 4 and 2, NQ 10 and 8, news 6 and monitoring 1 shared. formatters.py owns the message text.',
  files: ['src/booksmart/telegram/bot.py', 'src/booksmart/telegram/formatters.py', 'config/profiles/', 'src/booksmart/products/profiles.py'],
  inside: [
    S('Resolve', 'At startup, read the product\'s topic list from its profile. Anything not listed has no topic.'),
    S('Format', 'formatters.py turns the event into the message text.'),
    S('Gate', 'Drop the message if the product is in observe mode (briefs excepted) or the topic is unlisted.'),
    S('Pace', 'Wait for the per-chat rate limiter.'),
    S('Send', 'Post to the topic, retrying up to three times on a transient error.'),
  ],
  cond: [
    C('warn', 'The profiles are mounted live from the working tree. A profile that names a category the deployed image doesn\'t know stops all three products at their next start.'),
    C('note', 'The topic list is a whitelist. A kind of message the profile doesn\'t name is silently dropped, which is by design.'),
    C('note', 'The code for two input topics (large trades, key levels) and eleven output categories is still there with no topic behind it.'),
  ],
});

N('ws', 'WebSocket server', 'The Signal Mast', 'out', 'out', 2, [47, 10], [2, 2], 92, { type: 'lattice' }, {
  does: 'The live line to the dashboard. It pushes prices, depth, indicator updates, signals, briefs and news to every browser that is logged in, and it answers the dashboard\'s requests for history: past bars, past signals, past briefs, heatmap history and saved settings. One browser login covers it; nothing is sent before the login succeeds.',
  built: 'WebSocketServer in websocket/server.py, built at startup and served on port 8765 inside each product container; three run. Each browser has four queues, so a slow one loses old price ticks and never loses a control message. Depth is sent every 250 ms. Requests (get_bars, list_signals, get_brief, get_heatmap_columns, get_settings and others) are answered by history_api.py from the database over the same socket. auth.py holds the login: one passphrase, rate-limited attempts, listed web origins only. Frames are JSON or MessagePack; the heatmap column is raw binary.',
  files: ['src/booksmart/websocket/server.py', 'src/booksmart/websocket/history_api.py', 'src/booksmart/websocket/auth.py', 'src/booksmart/websocket/serializers.py'],
  cond: [
    C('warn', 'With login switched off the server doesn\'t start at all, and with login on but no passphrase configured the product refuses to boot.'),
    C('note', 'Reached from outside only through the city gate, at /ws/gc, /ws/es and /ws/nq. The port itself is not published.'),
  ],
});

N('briefs', 'Market briefs', 'The Gazette', 'out', 'out', 3, [44, 14], [2, 2], 34,
  { type: 'block', style: 'office', roof: 'gable-i', props: ['chimney'] }, {
  does: 'Writes the market summary a trader reads: one every hour, one at the session open, one at the daily close and one each Sunday. Each brief is saved, posted to the product\'s briefs topic and shown on the dashboard\'s Intel page. A brief can also be asked for by hand, from the dashboard or by dropping a file. Briefs are the one thing a product in observe mode still posts.',
  built: 'The schedule and the generation are in main.py (generate_hourly_brief, generate_session_open_brief, generate_daily_brief, the weekly job), and the content comes from the orchestrator and the model driver. src/booksmart/briefs/ holds only the header and digest formatting and the reader and writer for booksmart_data.market_briefs. The manual trigger is the file runtime_triggers/brief_now.txt on the data volume, polled every two seconds and deleted when it fires.',
  files: ['src/booksmart/briefs/formatting.py', 'src/booksmart/briefs/repository.py', 'src/booksmart/main.py'],
  cond: [C('note', 'If a scheduled brief is missed, a catch-up runs. If the model falls back to a weaker path, an alert is posted beside the brief.')],
});

N('caddy', 'Caddy edge', 'The City Gate', 'out', 'svc', 2, [50, 12], [1, 1], 44, { type: 'gate' }, {
  door: [50, 12],
  does: 'The public front door, and the only service that publishes a port to the outside. It holds the TLS certificate, serves the dashboard\'s files and forwards each product\'s socket path to that product.',
  built: 'A Caddy container defined in deploy/docker-compose.caddy.yml, with its image pinned to a digest. deploy/Caddyfile forwards /ws/gc, /ws/es and /ws/nq to the three product processes and serves the built dashboard from frontend/dist. The same overlay removes the host ports for the message bus and the database.',
  files: ['deploy/Caddyfile', 'deploy/docker-compose.caddy.yml'],
  cond: [
    C('warn', 'The folder it serves is mounted live and read per request, so a plain dashboard build publishes straight to the public site.'),
    C('note', 'The session token rides in a WebSocket header that Caddy would log in clear; a global log filter deletes it.'),
  ],
});

N('frontend', 'Dashboard', 'The Glass Tower', 'out', 'ui', 1, [51, 9], [3, 3], 120, { type: 'tower', style: 'glass' }, {
  does: 'The web dashboard. Six pages per product (chart, flow, events, structure, options, intel) plus settings, behind one login, with a switcher between gold, ES and NQ. The chart page carries the depth heatmap. Everything it shows, live or historical, arrives over one socket to the product.',
  built: 'React and Vite in frontend/, 466 TypeScript files of which 205 are tests. The socket runs in a web worker (frontend/src/services/ws/) and decodes JSON, MessagePack and the binary heatmap column. Seven feature folders: one per page, plus heatmap/, the engine the chart page uses. It makes no HTTP data call. The old client folder is gone and a build check keeps it gone.',
  files: ['frontend/src/features/', 'frontend/src/services/ws/', 'frontend/DESIGN.md'],
  cond: [
    C('dark', 'frontend/dist is mounted into the running web server and served to the public, and the default build writes straight into it. A bare build in this tree is a deploy with nothing in front of it, and it also breaks the rollback pairing. Use the deploy script, which builds to a staging directory first and swaps.'),
  ],
});

// ---------------------------------------------------------------- what it remembers
N('recorder', 'Recorder', 'The Counting House', 'keep', 'proc', 3, [27, 17], [2, 2], 32,
  { type: 'block', style: 'warehouse', roof: 'gable-i', props: [] }, {
  does: 'Writes the tape to the database as it happens: every trade, every quote and every options trade for the product\'s current contract. It also carries the indicator events, signal outcomes and heatmap columns to the database, because all of them share its one writer. It keeps a ledger of which stretches of time were stored, which is what backfill reads to find gaps.',
  built: 'src/booksmart/recorder/; three run, one per product. CaptureRecorder has its own subscription to the bridge\'s subjects, filtered to the product and its front contract (and the next two during a roll). BatchWriter holds a bounded queue per table, 30 tables, and writes each one in turn, every 500 rows or one second. If a queue fills, the new row is dropped and the loss is counted and stored. CoverageTracker moves the stored-until mark only after a write commits. Depth snapshots are not recorded unless switched on.',
  files: ['src/booksmart/recorder/capture.py', 'src/booksmart/recorder/batch_writer.py', 'src/booksmart/recorder/coverage.py'],
  inside: [
    S('Listen', 'Its own subscription to the bridge\'s trade, quote and options-trade subjects.'),
    S('Filter', 'Keep only this product and its current contract (and the next two during a roll).'),
    S('Queue', 'Put the row on that table\'s queue. If the queue is full, drop the row and count the loss.'),
    S('Flush', 'Every 500 rows or one second, write each table in turn, one transaction each, retrying on failure.'),
    S('Mark coverage', 'Move the stored-until mark forward only after the write commits.'),
  ],
  cond: [
    C('warn', 'In the busy cash session the writer has fallen behind real time, because tables are written one after another and quotes dominate. A fix that thins size-only quote updates went live on 2026-09-27 (D594). Whether it closed the lag has not been measured yet.'),
    C('ok', 'The 30-hour silent outage of August can\'t repeat the same way: a product that can\'t reach the database refuses to boot, and a monitor raises a critical alert when bars are fresh and the newest stored trade is more than three hours old.'),
    C('note', 'A normal stop loses nothing; the queues are flushed on the way out.'),
  ],
});

N('hmap', 'Heatmap column store', 'The Depth Silos', 'keep', 'store', 3, [30, 17], [2, 2], 40, { type: 'silos', n: 3 }, {
  does: 'Keeps a picture of the order book over time: how much size rested at each price, second by second, so the chart can draw the depth heatmap behind the candles and scroll it back. Seven days are kept. On NQ the picture is also streamed live to the chart; on gold and ES the chart draws from stored history.',
  built: 'heatmap/sampler.py samples the feed\'s order book and rolls the samples into five tiers (1, 4, 16, 64 and 256 seconds) so a wide chart doesn\'t need a million columns. column.py packs a column into the BKH2 binary format. divergence.py compares the book\'s best prices with the quote feed and flags a column when they disagree. repository.py reads columns back by tier. The band is 2,048 price rows per product; on NQ a row is four ticks. Three run, one per product.',
  files: ['src/booksmart/heatmap/sampler.py', 'src/booksmart/heatmap/column.py', 'src/booksmart/heatmap/divergence.py', 'src/booksmart/heatmap/repository.py', 'frontend/src/features/heatmap/'],
  inside: [
    S('Sample', 'Read the order book once a second (every 50 ms on NQ).'),
    S('Check', 'Compare the book\'s best prices with the quote feed and flag a disagreement.'),
    S('Roll up', 'Add the sample to five tiers, from 1 second to 256 seconds.'),
    S('Pack', 'Encode each finished column as a BKH2 frame with its quality flags.'),
    S('Store and stream', 'Write the frame to the database. If live is on and a browser is watching, send it down the socket too.'),
    S('Read back', 'The dashboard asks for a time range and gets the tier that fits its zoom.'),
  ],
  cond: [
    C('note', 'Two separate switches: storing (on for all three products) and live streaming (on for NQ only).'),
    C('note', 'Each column carries quality flags (book not yet seeded, book and quotes disagree, values clipped), so a suspect stretch can be drawn differently instead of trusted.'),
    C('note', 'Not the same thing as the liquidity indicator\'s own heatmap in indicators/liquidity/heatmap.py.'),
  ],
});

N('backfill', 'Backfill and replay seeder', 'The Salvage Yard', 'keep', 'proc', 3, [33, 17], [2, 2], 28,
  { type: 'block', style: 'warehouse', roof: 'flat', props: ['crane'] }, {
  does: 'Fills what the recorder missed. At every start and every night at 02:00 it looks for gaps in the stored record, asks the bridge for the missing minute bars and writes them. Then the seeder replays recent stored trades through the indicators, so a restarted product doesn\'t begin blind.',
  built: 'BackfillOrchestrator in backfill/orchestrator.py finds gaps from the coverage ledger, fetches in 24-hour pieces with a one-second pause between requests, writes minute bars, and rebuilds trade rows for the gap from those bars. HistoricalBarFetcher in feeds/historical.py talks to the bridge over the message bus. ReplaySeeder in seeder.py warms the indicators from the last 16 hours.',
  files: ['src/booksmart/backfill/orchestrator.py', 'src/booksmart/backfill/seeder.py', 'src/booksmart/feeds/historical.py', 'scripts/backfill_minute_bars.py'],
  cond: [
    C('warn', 'The trade rows it writes are rebuilt from minute bars, not real prints. They are good for volume at price and wrong for timing.'),
    C('note', 'The vendor\'s history service allows one session per login, and it only serves an expired contract while a contract with the same symbol is listed. 458 gold sessions from 2018 to 2022 are reachable that way; loading them is a separate plan that has not started.'),
    C('note', 'Before 2026-08-05 a minute the live feed had covered was treated as present even if bars were missing.'),
  ],
});

N('journal', 'Trade journal', 'The Ledger Room', 'keep', 'proc', 3, [36, 17], [2, 2], 26,
  { type: 'block', style: 'plain', roof: 'gable-j', props: [] }, {
  does: 'A record of the trades the operator actually took. An export script inside the MT5 trading terminal writes closed deals to a file, and a command run by hand loads that file into the database and pairs deals into positions. It is not part of the running product, nothing reads it automatically yet, and it is not joined to signals.',
  built: 'services/mt5-journal-ea/TradesExport.mq5 writes the file. scripts/ingest_journal.py runs on the host and calls src/booksmart/journal/ (parser, normalise, positions, repository). Tables journal_deals, journal_positions and journal_symbol_map in booksmart_data, from migration 0029. The ingest refuses a file from a different account or timezone and can be re-run safely.',
  files: ['src/booksmart/journal/', 'scripts/ingest_journal.py', 'services/mt5-journal-ea/'],
  cond: [
    C('warn', 'The broker\'s clock is assumed to be Athens time. That is a recorded stopgap; the broker\'s real daylight-time calendar has not been measured (D536).'),
    C('note', 'Manual only. One real load so far, on 2026-09-08.'),
  ],
});

N('pg', 'Postgres and Timescale', 'The Vault', 'keep', 'store', 1, [30, 21], [4, 2], 30, { type: 'vault' }, {
  door: [31, 19],
  does: 'The system\'s memory. It keeps the tape (every trade and quote), the minute bars, each indicator\'s events, every signal with its attempts and outcomes, the briefs, the news, the heatmap columns and the operator\'s own trade journal. Old rows are trimmed on a schedule: trades are kept two years, quotes 90 days, heatmap columns 7 days.',
  built: 'TimescaleDB 2.26.1 on Postgres 16, one database named booksmart, with its data outside the repo on the data drive. 48 migrations in alembic/versions/. Market data and indicator tables are in public; signals, briefs, news and the journal are in booksmart_data; a third schema, research, holds investigation tables. Ownership isn\'t derivable from the subject, so ask the catalog. Retention is reconciled every Sunday at 02:15.',
  files: ['alembic/versions/', 'src/booksmart/core/models.py', 'src/booksmart/core/booksmart_data_models.py'],
  cond: [
    C('warn', 'public.trades mixes real prints with synthetic rows that backfill built from minute bars. Anything that needs real timing or the real buyer and seller must read the live source only.'),
    C('warn', 'minute_bars.source says which writer ran, not which contract traded, and the table holds one contract per product at a time.'),
    C('note', 'One model uses symbol where the rest use instrument. Known, deliberately unfixed, and not to be tidied in unrelated work.'),
  ],
});

N('backup', 'Database backup', 'The Night Safe', 'keep', 'proc', 3, [36, 21], [2, 2], 22,
  { type: 'block', style: 'plain', roof: 'flat', props: [] }, {
  door: [37, 19],
  does: 'A scheduled task on the Windows host that writes a compressed dump of the application tables every night and keeps seven days. The raw tape is left out, because it can be refilled from the feed.',
  built: 'The task BookSmartPgBackup runs nightly at 03:17 local time and writes to a backup folder on the data drive. Six dumps were present on 2026-10-02, the newest about 311 MB.',
  files: ['scripts/pg_backup.ps1'],
  cond: [
    C('warn', 'The task runs the copy of the script in the sibling repository, not this one, and the two files differ. An edit to scripts/pg_backup.ps1 in this tree changes nothing that runs. Whether to repoint it is the operator\'s call.'),
    C('note', 'It launches through plain PowerShell, not through the hidden launcher the auto-heal task uses.'),
  ],
});

// ---------------------------------------------------------------- keeping it alive
N('profiles', 'Product profiles', 'The Three Charters', 'alive', 'store', 3, [18, 3], [2, 2], 34,
  { type: 'block', style: 'civic', roof: 'flat', props: ['flags:3'] }, {
  does: 'What makes one codebase serve three markets. Each process is started with one profile, which names its product, its Telegram topics and its feature switches, and points at a template holding that product\'s thresholds and skill files.',
  built: 'Three profiles in config/profiles/ (gc, es-draft, nq-draft; all three are live despite the names), each pointing at one of three templates in config/templates/. Session hours and contract symbology live in code, in src/booksmart/products/. A test pins the template count at exactly three. The profile\'s Telegram map is a whitelist: a category it does not list is never sent. All three profiles are set to live, with emission enforced and construction in shadow.',
  files: ['config/profiles/', 'config/templates/', 'src/booksmart/products/profiles.py', 'src/booksmart/products/templates.py', 'src/booksmart/products/registry.py'],
  cond: [
    C('warn', 'config/ is mounted live into the running containers, the same as the skills. Deleting a template ahead of the image that reads it caused a production incident on 2026-08-14.'),
    C('warn', 'Naming a category the running image does not know crash-loops the product. The file is on the live mount, so a profile edit ahead of its image takes all three products down at their next process start.'),
  ],
});

N('sched', 'Scheduler', 'The Clockworks', 'alive', 'proc', 3, [21, 3], [2, 2], 40,
  { type: 'block', style: 'plain', roof: 'gable-j', props: ['clock'] }, {
  does: 'Runs the things that happen at a time instead of on an event: the hourly and session-open briefs, the daily session resets, the options poll, the calendar refresh, the contract roll check and housekeeping.',
  built: 'An APScheduler instance wrapped by Scheduler in core/scheduler.py and started from main.py next to monitoring. About twenty jobs. It has no time zone, so every job tied to the CME session close is registered twice, at 21:xx and 22:xx UTC, and the one that daylight saving makes wrong discards itself. A missed brief or reset is caught by a missed-job listener and run late instead of skipped.',
  files: ['src/booksmart/core/scheduler.py', 'src/booksmart/main.py'],
  cond: [
    C('note', 'The paired 21:00 and 22:00 jobs are deliberate. Removing the apparent duplicate breaks every session-close job for half the year.'),
    C('note', 'The roll check runs here daily, but all three products carry a hand-written contract pin that wins over it, so the job moves nothing.'),
  ],
});

N('mon', 'Monitoring', 'The Watchtower', 'alive', 'proc', 2, [24, 3], [2, 2], 80, { type: 'watchtower' }, {
  does: 'Watches the system watching the market. Every 30 seconds it measures the feed, the bridge, the database and its own process, stores the readings, and sends an alert when one stays bad for two minutes. It also posts a heartbeat every five minutes while the market is open.',
  built: 'src/booksmart/monitoring/. MonitoringService runs inside each product process and checks about twenty threshold rules; a rule must hold for 120 seconds before it alerts, then stays quiet for 10 minutes. Two of its alarms read the stored tape instead of trusting any process: one fires when bars arrive but the tape does not, the other when this product is dark while another product is still printing (D580). Feed, bridge and options rules are switched off while the market is closed. The most serious alerts go to their own Telegram topic and fall back to the monitoring topic if that one is unset.',
  files: ['src/booksmart/monitoring/service.py', 'src/booksmart/monitoring/consumer_stall.py', 'src/booksmart/monitoring/heap_census.py'],
  cond: [C('warn', 'A stale heartbeat only proves the product process stopped writing. It does not prove the market data is good; the two tape alarms are the ones that do.')],
});

N('watchdog', 'Watchdog', 'The Dead Man\'s Bell', 'alive', 'svc', 3, [27, 3], [2, 2], 54, { type: 'watchtower' }, {
  does: 'A separate small container that reads the heartbeat row the product process writes every 30 seconds, and sends a dead-man alert to Telegram if it is more than two minutes old while the market is open. It exists so that a product process that has stopped is not the one responsible for reporting that it stopped.',
  built: 'monitoring/watchdog.py, started as its own compose service. It checks every 60 seconds, treats a heartbeat older than 120 seconds as stale, waits 10 minutes between alerts, skips when the market is closed, and sends through a plain Telegram bot of its own.',
  files: ['src/booksmart/monitoring/watchdog.py', 'src/booksmart/monitoring/__main__.py', 'docker-compose.yml'],
  cond: [
    C('warn', 'There is one watchdog and it watches gold only. The service is started with the gold profile and its query filters on that product. ES and NQ have no dead-man switch.'),
    C('note', 'It runs inside Docker and detects through the database, so a Docker engine wedge takes it out along with what it watches. That is why auto-heal lives on the host.'),
  ],
});

N('heal', 'Auto-heal', 'The Repair Shed', 'alive', 'proc', 3, [30, 3], [2, 2], 28,
  { type: 'block', style: 'warehouse', roof: 'gable-i', props: [] }, {
  does: 'A scheduled task on the Windows host that rescues Docker itself. When the Docker engine stops answering while its containers are still running, it restarts the engine\'s virtual machine, and the containers come back on their own.',
  built: 'scripts/docker_autoheal.ps1, run every five minutes by the scheduled task BookSmartDockerAutoHeal through wscript.exe and scripts/run_hidden.vbs, which is what keeps a console window off the desktop. It needs three failed probes, refuses to act at the weekend or within thirty minutes of its last recovery, and restarts the web edge only if the site does not answer afterwards. It writes one log line per run on the host. It runs on the host because anything inside Docker dies with Docker.',
  files: ['scripts/docker_autoheal.ps1', 'scripts/run_hidden.vbs', 'scripts/market_window.ps1'],
  inside: [
    S('Probe', 'Asks the Docker engine for its container list, up to three times, 20 seconds apart.'),
    S('Rule out the innocent cases', 'Stops if Docker Desktop is not running, if the market is shut for the weekend, or if it already recovered in the last 30 minutes.'),
    S('Restart the engine', 'Shuts down the Linux virtual machine Docker runs in. Docker Desktop rebuilds it, and is relaunched if it has not within two minutes.'),
    S('Wait for the stack', 'Waits until the containers are back up.'),
    S('Check the edge', 'Requests the site, and restarts only the web edge if it does not answer.'),
    S('Record', 'Appends what happened and how long the outage lasted to a log on the host.'),
  ],
  cond: [
    C('warn', 'The file is read live by that task, so editing it is a deploy with no build and no gate. A run that reads it mid-edit dies. Disable the task around any edit.'),
    C('warn', 'It fires during the trading session on purpose. A recovery drops live ingest for the 60 to 90 seconds the stack takes to return.'),
    C('note', 'It restarts the engine and never recreates a container, so uptime is not evidence a container picked up a new image. Check when it was created instead.'),
  ],
});

N('deploy', 'Deploy', 'The Slipway', 'alive', 'proc', 3, [33, 3], [2, 2], 34,
  { type: 'block', style: 'warehouse', roof: 'flat', props: ['crane'] }, {
  does: 'The only way to ship the image. It builds, migrates the database from the freshly built image, then recreates the containers, in that order, and puts the previous version back by itself if the new one will not stay up.',
  built: 'scripts/deploy.ps1. It snapshots the running images for rollback, builds the dashboard into a staging directory, builds the images, migrates, swaps the dashboard in, brings the stack up, then watches five containers for about 85 seconds. A crash loop in any of them rolls the whole stack and the dashboard back. Config, skill files, the built dashboard and three other paths never pass through it: they are mounted live.',
  files: ['scripts/deploy.ps1', 'docs/deploy-notes.md'],
  inside: [
    S('Pre-flight', 'Prints the open deploy notes, then refuses if the public hostname is unset, the model route is unsafe, Docker is down or tracked files are uncommitted.'),
    S('Snapshot', 'Tags the images the running containers use for rollback, before anything is built.'),
    S('Build', 'Builds the dashboard into a staging directory, then the images. A failure here has touched nothing that runs.'),
    S('Migrate', 'Brings the database to the newest schema using the new image, while the old containers are still serving.'),
    S('Swap and start', 'Moves the new dashboard into place, keeps the old one, brings the stack up and recreates the web edge.'),
    S('Watch', 'Watches five containers for about 85 seconds. A crash loop puts the previous images and dashboard back.'),
  ],
  cond: [
    C('warn', 'A rollback does not undo a migration. The database stays at the newest schema, so a migration that removes something can leave the old image crash-looping; the script re-watches and stops the stack if so.'),
    C('warn', 'It recreates containers, so an edit to the environment file that has been sitting inert fires here, in full.'),
    C('note', 'The staging-directory indirection is the safety property, not clutter. Simplifying it into a direct build reintroduces the hazard it exists to prevent.'),
    C('note', 'The rollback is stack-wide: a crash on NQ alone reverts gold too.'),
  ],
});

N('tests', 'Tests and gates', 'The Proving House', 'alive', 'proc', 3, [36, 3], [2, 2], 36,
  { type: 'block', style: 'office', roof: 'sawtooth', teeth: 2, props: [] }, {
  does: 'About 450 Python test files, 200 dashboard test files and the bridge\'s own C# tests, plus commit hooks that refuse a commit on six separate checks.',
  built: 'pytest in async auto mode. Every test is sized small, medium or large, and the size sets its timeout (30 seconds, 5 minutes, 15 minutes); the default run leaves out the large ones, which need the stack up. The pre-commit hook runs five gates in order: encoding damage, frozen plan contracts, ruff on staged Python, a comment budget and a test-hygiene check. A second hook checks the commit message. Hooks are tracked and installed with one config line per clone.',
  files: ['tests/', 'tests/conftest.py', 'pyproject.toml', 'scripts/hooks/', 'scripts/check_encoding.py', 'scripts/contract_freeze.py', 'scripts/comment_budget.py', 'scripts/test_hygiene.py'],
  inside: [
    S('Encoding', 'Refuses a commit that turned a file\'s special characters into garbage.'),
    S('Contract', 'Refuses an edit to a plan\'s frozen contract block.'),
    S('Lint', 'Runs ruff on the staged Python files.'),
    S('Comment budget', 'Refuses a diff that adds more commentary than its limits allow.'),
    S('Test hygiene', 'Refuses a new test line that sleeps or asserts on private state.'),
    S('Message', 'Checks the commit message\'s length and form.'),
  ],
  cond: [
    C('warn', 'There is no CI. No workflow directory exists, so the tests run locally or not at all. The hooks never run pytest, and the bridge\'s C# tests are not run by the image build either.'),
    C('note', 'Ruff in the hook reads staged files only. The whole-tree check needs --no-cache or it reports clean on a tree that is not.'),
    C('note', 'The prose gate (Vale) is not in any hook; it is run by hand.'),
  ],
});

// ---------------------------------------------------------------- edges
const edges = [];
const E = (a, b, label, rate, soft, samples) =>
  edges.push({ a, b, label, rate, ...(soft ? { soft: true } : {}), ...(samples ? { samples } : {}) });
const P = (t, p) => ({ t, p });

E('rithmic', 'bridge', 'WSS and Protobuf', 1, false, [
  P('Protobuf frame', 'template_id: 150\nsymbol: "GCZ6"\nexchange: "COMEX"\ntrade_price: 3412.70\ntrade_size: 3\naggressor: BUY'),
]);
E('bridge', 'nats', 'rithmic.trade.* and the rest', 1, false, [
  P('rithmic.trade.GCZ6.COMEX', 'MessagePack, an array of 27 fields by position:\n[ 1,            type: trade\n  "GCZ6",\n  "COMEX",\n  1790861462,   ssboe, seconds\n  418000,       usecs\n  3412.7,       price\n  3,            size\n  1,            aggressor: 1 buy, 2 sell\n  184220,       session volume\n  ...\n  7,            connection number\n  false ]       snapshot flag'),
  P('rithmic.status', 'JSON, every 5 seconds:\n{\n  "state": "STREAMING",\n  "nats_dropped_ticks": 0,\n  ...\n}\nalso the heartbeat round trip, message\ncounts, queue depth, current gateway\nand memory'),
  P('rithmic.front_month.GC.COMEX', 'JSON:\n{\n  "symbol": "GC",\n  "exchange": "COMEX",\n  "trading_symbol": "GCZ6",\n  "is_front_month": true,\n  "rp_code": "0",\n  "source": ...,\n  "queried_at_utc": ...\n}'),
]);
E('feeds', 'bridge', 'rithmic.command', 0.05, true, [
  P('rithmic.command', 'JSON, carried by the message bus.\nEleven commands:\nsubscribe, unsubscribe, reseed, roll,\nsubscribe_options_underlying,\nunsubscribe_options_underlying,\nsubscribe_options_symbols,\nunsubscribe_options_symbols,\nlist_options, get_front_month,\nhistory_replay'),
]);
E('nats', 'feeds', 'trades, quotes, book by price', 1, false, [
  P('Into Python', 'The tick is unpacked into a typed trade:\ninstrument GCZ6, price 3412.70,\nvolume 3, aggressor buy.\nA trade with no stated side gets one\nfrom the quotes around it.'),
]);
E('nats', 'optfeeds', 'rithmic.options.{bbo,trade}.*', 0.5, false, [
  P('Option quote', 'MessagePack tick for one gold strike.\nroot OG, strike 3450, call\nbid 18.9, ask 19.4\nThe greeks are worked out on arrival.'),
]);
E('cboe', 'optfeeds', 'HTTP poll, every 10 minutes', 0.1, true, [
  P('Index chain row', 'root: "_SPX"\nstrike: 6350\nbid: 12.40  ask: 12.80\ndelta: 0.42  gamma: 0.0031\niv: 0.1147\nabout 15 minutes delayed'),
]);
E('nats', 'bars', 'rithmic.bars.live.*', 0.2, true, [
  P('Minute bar', 'MessagePack:\nsymbol GCZ6\nopen 3411.20  high 3413.10\nlow 3410.80   close 3412.70\nvolume 1847\nstamped with its closing time;\nthe reader relabels it to the open'),
]);
E('nats', 'recorder', 'trades, quotes, option trades', 0.8, false);
E('nats', 'backfill', 'rithmic.history.bars.*', 0.08, true);
E('feeds', 'runtime', 'every print', 1, false, [
  P('Into the loop', 'For each trade, in this order:\npublish on the event bus\nlarge_trades.on_trade\nabsorption.on_trade\ndelta.on_trade\nvolume_profile.on_trade\nsvi.on_trade\nlevel_reaction_monitor.on_trade\nheatmap.on_trade\norchestrator.check_signal_levels'),
]);
E('feeds', 'hmap', 'order book samples', 0.5, false);
E('bars', 'runtime', 'bar series', 0.15, true);
E('bars', 'pg', 'closed bars', 0.15, true);
E('bars', 'roll', 'daily volumes', 0.03, true);
E('roll', 'feeds', 'which contract', 0.03, true);
E('profiles', 'runtime', 'profile and template', 0.05, true);

E('runtime', 'large', 'on_trade', 0.6);
E('runtime', 'absorb', 'on_trade', 0.6);
E('runtime', 'delta', 'on_trade', 0.9);
E('runtime', 'vp', 'on_trade', 0.7);
E('runtime', 'svi', 'on_trade', 1);
E('runtime', 'liq', 'on_trade, on_book', 0.9);
E('runtime', 'bus', 'every trade and quote', 0.8);
E('runtime', 'kz', 'asks every 30 seconds', 0.05, true);
E('runtime', 'candles', 'refresh', 0.05, true);
E('runtime', 'orch', 'check open signals', 0.5);
E('large', 'conc', 'keeps one', 0.2, true);
E('liq', 'refill', 'owned by dynamics', 0.3, true);
E('kz', 'candles', 'session windows', 0.05, true);
E('pg', 'candles', 'stored minute bars', 0.1, true);

E('svi', 'ctx', 'reading', 0.8, false, [
  P('Signed imbalance reading', 'signed_pressure_short: 0.31\nflow_regime: TRENDING_LONG\nbuckets_completed: 44\ngate: 0.145 (gold; ES 0.065, NQ 0.075)'),
]);
E('delta', 'ctx', 'reading', 0.6);
E('liq', 'ctx', 'key levels, targets, reactions', 0.6);
E('vp', 'ctx', 'reading', 0.5);
E('absorb', 'ctx', 'absorptions and sweeps', 0.4, true);
E('large', 'ctx', 'reading', 0.4, true);
E('candles', 'ctx', 'closed candles', 0.3, true);
E('kz', 'ctx', 'current session', 0.3, true);
E('optfeeds', 'ctx', 'options positioning', 0.4);
E('news', 'ctx', 'what is due in four hours', 0.1, true, [
  P('Calendar entry', '[USD] CPI\nimpact: high\nforecast 3.1%   previous 3.2%\nNote: stored release times are late by\nthe New York offset (D575).'),
]);

E('svi', 'bus', 'SVIUpdate', 0.5, false, [
  P('Published on the bus', 'SVIUpdate\n  signed_pressure_short 0.31\n  flow_regime TRENDING_LONG\n  buckets_completed 44\n\nSubscribing means naming this class,\nnot a topic string.'),
]);
E('delta', 'bus', 'DeltaUpdate', 0.4, true);
E('liq', 'bus', 'markers, regimes, level reactions', 0.4, true);
E('absorb', 'bus', 'absorption and sweep events', 0.3, true);
E('large', 'bus', 'alerts and follow-through', 0.3, true);
E('vp', 'bus', 'value-area acceptance', 0.1, true);
E('refill', 'bus', 'LiquidityRefillEvent', 0.1, true);
E('optfeeds', 'uoa', 'option trade prints', 0.3, true);
E('uoa', 'bus', 'UOAEvent', 0.15, true, [
  P('Unusual activity', 'underlying: GC\nstrike: 3500 call\ncheck: volume spike\nseverity: HIGH\nbias: BULLISH'),
]);
E('uoa', 'orch', 'bias stamped on the signal', 0.05, true);
E('orch', 'bus', 'signal created, signal updated', 0.12, true);
E('bus', 'ws', '22 event classes', 0.7);
E('bus', 'recorder', 'indicator events', 0.5, true);
E('bus', 'episodes', 'nine event classes', 0.4);
E('bus', 'telegram', 'handlers, mostly silenced', 0.03, true);

E('orch', 'ctx', 'asks for the snapshot', 0.25, true);
E('ctx', 'spec', 'the snapshot', 0.4, false, [
  P('Market snapshot', 'One dictionary, a section per reading:\ndelta, absorption, svi, volume_profile,\ncandles, large_trades, liquidity,\nlevel reactions, options, calendar,\nsession.\nEach section carries its age.'),
]);
E('ctx', 'fusion', 'facts the rules need', 0.3, true);
E('spec', 'fusion', 'seven findings', 0.4, false, [
  P('One finding', 'key: svi\nstate: named from fixed thresholds\nlean: long\nsentence: one plain line\nconfidence: none\n\nA mechanical finding carries no\nconfidence number.'),
]);
E('spec', 'pg', 'findings and panel', 0.2, true);
E('fusion', 'signals', 'the directive', 0.3, false, [
  P('Directive', 'side: LONG\nconviction: MODERATE\n  (two dimensions agree)\ninvalidation: a price level\nevidence: the lines behind each vote'),
]);
E('fusion', 'bias', 'the directive', 0.2, true);
E('bias', 'signals', 'premise holds', 0.2, true);
E('fusion', 'veto', 'not called on the live path', 0, true);
E('veto', 'signals', 'not called on the live path', 0, true);
E('signals', 'emission', 'candidate with stop and targets', 0.2, false, [
  P('Candidate', 'GC LONG, tier MEDIUM\nentry 3412.70\nstop  3408.20  (45 ticks)\ntargets 3417.20, 3421.70, 3426.20\n  (1, 2 and 3 times the risk)'),
]);
E('candles', 'emission', 'latest 15-minute candle', 0.05, true);
E('signals', 'telegram', 'signal card', 0.12, false, [
  P('Signal card', 'GOLD LONG, MEDIUM\nentry 3412.70\nstop  3408.20\ntargets 3417.20  3421.70  3426.20\nwith the evidence lines beneath'),
]);
E('signals', 'pg', 'signal and attempt', 0.15);
E('episodes', 'telegram', 'armed episode', 0.03, true);
E('episodes', 'ws', 'armed episode', 0.03, true);
E('episodes', 'recorder', 'episode log', 0.1, true);

E('skills', 'prompt', 'skill text', 0.1, true);
E('profiles', 'prompt', 'template', 0.05, true);
E('ctx', 'prompt', 'the snapshot, for briefs', 0.1, true);
E('prompt', 'model', 'brief prompt', 0.1, true);
E('model', 'briefs', 'brief text', 0.1, true);
E('orch', 'briefs', 'the mechanical brief', 0.1, true);
E('sched', 'briefs', 'on the clock', 0.15, true);
E('briefs', 'telegram', 'brief', 0.1, true);
E('briefs', 'pg', 'saved', 0.1, true);
E('ws', 'briefs', 'brief on request', 0.02, true);
E('news', 'telegram', 'news, posted by gold', 0.05, true);
E('news', 'pg', 'shared news table', 0.05, true);
E('mon', 'telegram', 'alerts and heartbeat', 0.1, true);
E('mon', 'pg', 'readings every 30 seconds', 0.2, true);
E('pg', 'watchdog', 'heartbeat row', 0.1, true);
E('watchdog', 'telegram', 'dead-man alert', 0.02, true);
E('profiles', 'telegram', 'topic whitelist', 0.03, true);
E('pg', 'telegram', 'signal stats on request', 0.02, true);

E('ws', 'caddy', 'frames', 0.8, false, [
  P('Socket frame', 'One frame on one of 29 topics.\nJSON or MessagePack; the heatmap\ncolumn is raw binary (BKH2).\nNothing is sent before the login\nsucceeds.'),
]);
E('caddy', 'frontend', '/ws/gc, /ws/es, /ws/nq over TLS', 0.8);
E('pg', 'ws', 'history on request', 0.3, true);
E('hmap', 'ws', 'live column, NQ only', 0.2, true);
E('hmap', 'recorder', 'columns, by the shared writer', 0.3, true);
E('recorder', 'pg', 'write', 0.7);
E('pg', 'backfill', 'coverage ledger', 0.05, true);
E('backfill', 'pg', 'repair', 0.2, true);
E('backfill', 'runtime', 'replay into the indicators at start', 0.03, true);
E('journal', 'pg', 'by hand', 0.02, true);
E('pg', 'backup', 'nightly dump', 0.02, true);

E('sched', 'optfeeds', 'options poll', 0.05, true);
E('sched', 'news', 'calendar refresh', 0.03, true);
E('sched', 'svi', 'session reset', 0.03, true);
E('sched', 'delta', 'session reset', 0.03, true);
E('sched', 'roll', 'daily roll check', 0.03, true);
E('tests', 'deploy', 'run by hand before a ship; no CI', 0.01, true);
E('deploy', 'pg', 'migration', 0.01, true);
E('deploy', 'caddy', 'dashboard swap and recreate', 0.01, true);
E('heal', 'caddy', 'restart if the site is down', 0.01, true);

// ---------------------------------------------------------------- trace
const trace = [
  { n: 'rithmic', t: 'A print happens',
    p: 'Someone lifts the offer in December gold.\n\ntemplate_id: 150\nsymbol: "GCZ6"\ntrade_price: 3412.70\ntrade_size: 3',
    note: 'This is a Protobuf frame on a secure socket, on the far shore. Nothing in Python has seen it yet, and nothing in Python ever will in this form.' },
  { n: 'bridge', t: 'The bridge carries it across',
    p: 'rithmic.trade.GCZ6.COMEX\n[ 1, "GCZ6", "COMEX",\n  1790861462, 418000,\n  3412.7, 3, 1, 184220,\n  ..., 7, false ]',
    note: 'MessageRouter sorted it by template number and NatsPublisher wrote it as a MessagePack array of 27 fields. This is the boundary: everything before it is Rithmic\'s shape, everything after it is BookSmart\'s.' },
  { n: 'feeds', t: 'The feed unpacks it',
    p: 'A typed trade:\ninstrument GCZ6\nprice 3412.70\nvolume 3\naggressor buy',
    note: 'Off the message bus, through a queue of 50,000 events, and into a typed object. The same tick is also read off the bus by the recorder, on its own subscription.' },
  { n: 'runtime', t: 'The loop hands it out',
    p: 'large_trades.on_trade\nabsorption.on_trade\ndelta.on_trade\nvolume_profile.on_trade\nsvi.on_trade\nlevel_reaction_monitor.on_trade\nheatmap.on_trade',
    note: 'Ordinary method calls, in order, in the same task. This is the hop most readers get wrong: the indicators are not subscribers, and looking for their input on the event bus finds nothing. What crosses the bus is what they produce.' },
  { n: 'svi', t: 'The imbalance moves',
    p: 'signed_pressure_short  0.28 to 0.31\nflow_regime  TRENDING_LONG\ngate  0.145',
    note: 'Three lots is not much on its own. It matters because of what it does to the running imbalance, and because the imbalance is over the gate for this product.' },
  { n: 'ctx', t: 'The readings become one picture',
    p: 'session: NEW_YORK\nlast: 3412.70\nsvi: 0.31 TRENDING_LONG\ndelta: positive on 5m to 1h\nvalue area: 3402.10 to 3418.90\ncandles: 30m leans long\neach section with its age',
    note: 'The context engine asks each indicator for its reading. Nothing here is pushed to it. Everything downstream reads this snapshot, not the indicators.' },
  { n: 'spec', t: 'Seven readers each say one thing',
    p: 'svi               long\ncumulative_delta  long\nliquidity         neutral\nvolume_profile    defers\nlarge_trades      neutral\noptions           neutral\ncandles           long',
    note: 'Plain code since August: a state, a lean and one sentence each, with no confidence number. No model is called anywhere between the snapshot and the signal.' },
  { n: 'fusion', t: 'The votes are counted',
    p: 'flow     long   (svi and delta, one vote)\ncandles  long\n2 of 5 agree: MODERATE\nrules R1 to R8, R3b: none forces a wait\ndirective: LONG, MODERATE',
    note: 'The two flow readings collapse into one vote, because they are the same series seen two ways. Nine rules then look for a reason to wait or to step the conviction down.' },
  { n: 'signals', t: 'The trade is struck',
    p: 'premise: holds\ntier: MEDIUM\nentry 3412.70\nstop  3408.20   (45 ticks)\ntargets 3417.20  3421.70  3426.20',
    note: 'The bias tracker confirmed the premise still holds. The stop comes from a ladder of rules and the targets are 1, 2 and 3 times the risk. A slot that ends in nothing is recorded too.' },
  { n: 'emission', t: 'The last gate',
    p: 'H1 to H4   pass\nH12        pass (the 15-minute candle\n           is not held by sellers)\nscore 5.1  above the 4.0 line\ntier       MEDIUM',
    note: 'Hard checks can stop the trade outright; the score sets the tier. These checks block on all three products since 2026-09-28.' },
  { n: 'telegram', t: 'It reaches your phone',
    p: 'GOLD LONG, MEDIUM\nentry 3412.70\nstop  3408.20\ntargets 3417.20  3421.70  3426.20',
    note: 'Posted to the gold signals topic by gold\'s own bot. The same signal has been stored, and has gone out on the event bus to the socket and the dashboard.' },
];

// The first drawing read flat at the opening zoom, so the skyline is stretched: every building
// by 1.5, and the landmarks to their own heights.
const TALL = { frontend: 250, ws: 170, signals: 120, mon: 130, watchdog: 90, kz: 130, svi: 110, ctx: 96, news: 100, rithmic: 110 };
for (const n of nodes) if (n.form.type !== 'bridge') n.h = TALL[n.id] || Math.round(n.h * 1.5);

const model = { meta, grid, land, districts, roads, parks, nodes, edges, trace };

// ---------------------------------------------------------------- validation
const errs = [];
const cellKey = (i, j) => i + ',' + j;
const landSet = new Set();
for (const [a, b, c, d] of land) for (let i = a; i <= c; i++) for (let j = b; j <= d; j++) landSet.add(cellKey(i, j));
const roadSet = new Map();
for (const r of roads) {
  const [a, b, c, d] = r.cells;
  if (a !== c && b !== d) errs.push('road not 1 wide: ' + r.cells);
  for (let i = a; i <= c; i++) for (let j = b; j <= d; j++) {
    const k = cellKey(i, j);
    if (roadSet.has(k)) errs.push('road cells overlap at ' + k);
    roadSet.set(k, r.kind);
    const onLand = landSet.has(k);
    if ((r.kind === 'bridge' || r.kind === 'lane') === onLand) errs.push(r.kind + ' cell on wrong ground ' + k);
    if (i < 0 || j < 0 || i >= grid.cols || j >= grid.rows) errs.push('road off grid ' + k);
  }
}
const parkSet = new Set();
for (const [a, b, c, d] of parks) for (let i = a; i <= c; i++) for (let j = b; j <= d; j++) {
  const k = cellKey(i, j);
  if (!landSet.has(k)) errs.push('park off land ' + k);
  if (roadSet.has(k)) errs.push('park on road ' + k);
  parkSet.add(k);
}
const ids = new Set();
const occ = new Map();
const groups = new Set(districts.map((d) => d.id));
for (const n of nodes) {
  if (ids.has(n.id)) errs.push('duplicate id ' + n.id);
  ids.add(n.id);
  if (!groups.has(n.group)) errs.push('bad group ' + n.id);
  const onRoad = n.form.type === 'bridge' || n.form.type === 'gate';
  let best = null;
  for (let i = n.at[0]; i < n.at[0] + n.size[0]; i++) for (let j = n.at[1]; j < n.at[1] + n.size[1]; j++) {
    const k = cellKey(i, j);
    if (occ.has(k)) errs.push(n.id + ' overlaps ' + occ.get(k) + ' at ' + k);
    occ.set(k, n.id);
    if (!onRoad && !landSet.has(k)) errs.push(n.id + ' off land at ' + k);
    if (!onRoad && roadSet.has(k)) errs.push(n.id + ' on road at ' + k);
    if (onRoad && !roadSet.has(k)) errs.push(n.id + ' should stand on road at ' + k);
    if (parkSet.has(k)) errs.push(n.id + ' on park at ' + k);
    for (const [rk] of roadSet) {
      const [ri, rj] = rk.split(',').map(Number);
      const dist = Math.abs(ri - i) + Math.abs(rj - j);
      if (!best || dist < best.dist || (dist === best.dist && ri + rj < best.i + best.j)) best = { dist, i: ri, j: rj };
    }
  }
  if (!n.door) n.door = [best.i, best.j];
  if (!roadSet.has(cellKey(n.door[0], n.door[1]))) errs.push(n.id + ' door not a road cell');
  if (!onRoad && best.dist > 2) errs.push(n.id + ' is ' + best.dist + ' from a road');
  for (const f of ['does', 'built']) if (!n[f] || n[f].length < 20) errs.push(n.id + ' missing ' + f);
  for (const c of n.cond) if (!['warn', 'dark', 'ok', 'note'].includes(c.l)) errs.push(n.id + ' bad cond');
}
// connectivity of doors over the road graph
const start = cellKey(...nodes[0].door);
const seen = new Set([start]);
const q = [start];
while (q.length) {
  const [i, j] = q.shift().split(',').map(Number);
  for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
    const k = cellKey(i + di, j + dj);
    if (roadSet.has(k) && !seen.has(k)) { seen.add(k); q.push(k); }
  }
}
for (const n of nodes) if (!seen.has(cellKey(...n.door))) errs.push(n.id + ' door unreachable');
const pairs = new Set();
for (const e of edges) {
  if (!ids.has(e.a) || !ids.has(e.b)) errs.push('edge endpoint missing: ' + e.a + '>' + e.b);
  const k = e.a + '>' + e.b;
  if (pairs.has(k)) errs.push('duplicate edge ' + k);
  pairs.add(k);
}
for (const t of trace) if (!ids.has(t.n)) errs.push('trace node missing ' + t.n);
const linked = new Set(edges.flatMap((e) => [e.a, e.b]));
for (const n of nodes) if (!linked.has(n.id)) errs.push(n.id + ' has no edge');

const text = JSON.stringify(model, null, 1);
const banned = [['client' + '/', 'legacy path text'], ['</script', 'script close'], ['–', 'en dash'], ['—', 'em dash'], [' -- ', 'double hyphen']];
for (const [s, why] of banned) if (text.includes(s)) errs.push('banned text: ' + why);
if (/[^\x00-\x7F]/.test(text)) errs.push('non-ASCII character: ' + JSON.stringify(text.match(/[^\x00-\x7F]/)[0]));

console.log('nodes', nodes.length, 'edges', edges.length, 'trace', trace.length, 'road cells', roadSet.size, 'bytes', text.length);
const byGroup = {};
for (const n of nodes) byGroup[n.group] = (byGroup[n.group] || 0) + 1;
console.log(JSON.stringify(byGroup));
if (errs.length) { console.log('ERRORS\n' + errs.join('\n')); process.exit(1); }
mkdirSync(dirname(OUT), { recursive: true });
writeFileSync(OUT, text + '\n');
console.log('wrote', OUT);

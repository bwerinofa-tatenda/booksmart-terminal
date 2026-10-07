# Replay view: recording the broadcast-only frames (scoping, 2026-09-25)

STATUS: scoping answered; no plan written, nothing built. A plan needs its own go, and product code
needs a go in words after it (2026-09-22).
LAST UPDATED: 2026-10-07
DONE: this note.
NEXT: on the operator's go, `opus-planner-xhigh` (the phase count isn't known) writes the plan. Its
first step is an inventory of every data source the main chart and the Flow tab read, with each one
marked stored or lost, because the Premises below predate the 2026-10-07 scope and are 12 days old.
DECIDED: route A (a playback of recorded data), not route B (re-running the pipeline); the replay
window is 7 days (operator ruling, `tasks/operator-rulings.md` 2026-09-25); no raw order-book
recording. **2026-10-07 ruling: a playback with play, pause and fast forward, like MetaTrader's
tester, scoped to the main chart with all its features and the Flow tab; the other tabs are out.**
OPEN: the playback step (one minute, or tick by tick from `public.trades`, which has holes in the
cash session); whether replay is a mode of the live dashboard or its own page. Both are the
operator's.

## The question

The operator asked what the platform showed at a past time T. Four panels are broadcast over the
WebSocket and never stored, so a route A view shows them blank at T: the COB snapshot, the regime
update, the intraday volume profile (only the end-of-day row is kept) and the GEX ladder.

## Why the order book isn't needed

Route A replays what the platform **showed**, so it needs the outputs, not the inputs. The heatmap
display is already stored as `public.heatmap_columns` (7-day retention, which the operator accepted),
and the COB panel would be stored as its own frame. Raw depth (MBO or MBP) matters only for route B,
which recomputes the book-driven indicators from scratch.

## Shape of the recording

All four frames pass through `WebSocketServer.broadcast_payload`
(`src/booksmart/websocket/server.py`), so one hook covers them. One generic table,
`(ts, instrument, event_type, payload jsonb)`, as a Timescale hypertable with compression and a
7-day retention policy, written through the recorder's batch writer for the four event types. Then a
`get_history` domain for it, the `ws_contract` entry, and the frontend hydrating those panels at T.
`OPTIONS_LADDER` could instead be rebuilt from `options_snapshots.bucket_metrics`, but one path for
all four is simpler.

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| COB, REGIME, VP and LADDER frames go only through `broadcast_payload` and the replay state file, which keeps the latest frame | mechanism | `src/booksmart/websocket/server.py` `broadcast_payload`, `_LATEST_ONLY_TYPES`; `ws_replay_state.json` keys `latest_events`, `history_buffers` | 2026-09-25 |
| Cadences: COB 10 s, REGIME 5 s, VP 30 s, LADDER per hedging update (20 to 30 min) | mechanism | `src/booksmart/main.py` `cob_ws_loop`, `regime_ws_loop`, `volume_profile_ws_loop`, `on_hedging_ws_ladder` | 2026-09-25 |
| Frame sizes: COB about 10.4 KB, REGIME about 1.8 KB, VP 5 to 6 KB, LADDER 2 to 6 KB | measured | the frames in each product's `ws_replay_state.json` | 2026-09-25 |
| About 133 MB a day per product raw, about 400 MB a day for three, about 2.8 GB at 7 days before compression | mechanism | the two rows above, multiplied over a 23-hour Globex day | 2026-09-25 |
| The JSONB compression ratio | not measured | | |
| `public.heatmap_columns` keeps 7 days | measured | `timescaledb_information.jobs`, `policy_retention`, `drop_after` 7 days | 2026-09-25 |
| There's no order-book history to replay: `public.mbp_snapshots` holds 46 minutes from 2026-07-08 and nothing since | measured | `select min(ts), max(ts) from public.mbp_snapshots` returned 12:21Z to 13:07Z on 2026-07-08 | 2026-09-25 |
| The size of the work (one or two phases) | not measured | an estimate from the shape above | 2026-09-25 |

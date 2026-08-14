# Book persistence plan (C = re-seed lever, A = column store)

```
STATUS: complete
LAST UPDATED: Part A finished (decisions A-D1..A-D15, BKH2 layout, sizing, phases A1-A6, risks).
              Part C was finished first and is unchanged.
DECIDED: everything the brief asked to be decided. C = new bridge-side `reseed` action, gated on a
         STOP-gate measurement; A = 1 s base tier, powers-of-four ladder to 256 s, sparse packed
         bytea in public.heatmap_columns, sampler-side rollup (no continuous aggregates), WS action
         for the read path, absolute-tick band as a clip. mbp_snapshots left alone.
OPEN: nothing in the plan. Two things are unmeasured and named as risks rather than decisions:
      whether Rithmic re-images after a genuine unsubscribe (C2 settles it), and the in-band level
      count on the product front months (C3 settles it, and A4's sizing depends on it).
```

## Scope

Two linked pieces of work, operator-approved, C then A:

- **C, the re-seed lever.** Python asks the bridge for a fresh subscribe on startup so Rithmic
  emits a `SNAPSHOT_IMAGE` and the reconstructed book starts complete rather than empty. Goes
  through `rithmic.command`. No second Rithmic path in Python.
- **A, the column store.** Sample the reconstructed book on a clock, persist the heatmap column,
  read it back for historical and weekend viewing. 3 days to start, extends to 7+ without a
  rewrite. Level-of-detail tiers. Weekend viewing is a hard requirement.

Source of the requirement: `docs/heatmap-feasibility.md` sections 63, 65, 66.

---

## Working notes

### ANSWERED: the bridge DOES de-duplicate a subscribe. C cannot be a bare re-subscribe.

`SubscriptionManager.SubscribeMarketData` (`services/rithmic-bridge/src/Rithmic/SubscriptionManager.cs:116-129`):

```csharp
var key = $"{symbol}:{exchange}";
bool alreadySent;
lock (_subsLock)
{
    _desiredFutures[key] = (symbol, exchange);
    alreadySent = !_activeSubscriptions.Add(key);
}
if (alreadySent)
{
    _log.Debug("{Event} {Symbol} {Exchange}", "rithmic.already_subscribed", symbol, exchange);
    return;              // <-- returns BEFORE building RequestMarketDataUpdate
}
```

So a `subscribe` on `rithmic.command` for a symbol already in `_activeSubscriptions` never builds a
frame and Rithmic is never asked. Confirmed by measurement independently: §35.1 published a
byte-identical subscribe on a live GCZ6 and got 5,075 MBP messages with **0** `SNAPSHOT_IMAGE`;
§35.2 attributes that to exactly this early return.

Corollaries that constrain C:
- The dedup set is per-connection. `ClearAll()` (`:351-359`) wipes `_activeSubscriptions` on
  reconnect while `_desiredFutures` survives, and `ResubscribeFuturesAsync` (`:368-386`) replays it,
  so a reconnect genuinely re-asks Rithmic. That is why a BRIDGE restart re-seeds and a PYTHON
  restart does not (§65.1).
- `UnsubscribeMarketData` (`:187-212`) removes from BOTH `_desiredFutures` and `_activeSubscriptions`,
  so an unsubscribe genuinely clears the dedup key and a following subscribe does reach Rithmic.
- BUT the NATS `unsubscribe` action in `CommandListener.cs:102-108` also calls
  `UnsubscribeDepthByOrder` and `_liveBars?.OnUnsubscribe(...)`, and the `subscribe` action at
  `:92-100` calls `_liveBars?.OnSubscribe(...)` unconditionally (`:98`, outside the `data_types`
  check) and only re-subscribes MBO when `data_types` contains `"mbo"`. So driving C from the
  existing two commands has collateral on the MBO subscription and on the HISTORY_PLANT live-bar
  client.

### CRITICAL, and it reshapes C: C's premise is UNMEASURED and may be false

§46.3 (measured 2026-08-12) found that an unsubscribe-then-resubscribe on an already-touched contract
returns **no `SNAPSHOT_IMAGE` at all**. GCG7: 1st touch 19:28Z gave an image; 2nd touch 20:24Z gave 465
MBP messages and zero images; 3rd and 4th touches in the maintenance break gave zero messages of any
kind. Controls in the same minutes on never-touched contracts (GCM7, GCQ7) each answered within about a
second, so the bridge and the connection were healthy. The bridge log shows the subscribe DID reach
Rithmic on the second touch with the same `update_bits=7`. §46.3's conclusion: "the image is withheld
upstream", and "a contract is single-use for snapshot measurement within a session".

**But §62.2 supplies the confound and it is decisive.** Every unsubscribe in those measurements was
rejected by Rithmic for the missing `update_bits` field, so the subscription never actually dropped at
Rithmic; the bridge dropped only its local key. The following subscribe was therefore a duplicate on a
stream Rithmic still held live, which is owed no image. `cef154e` (2026-08-13T22:10:04Z) added
`UpdateBits = MarketDataUpdateBits` to the unsubscribe (`SubscriptionManager.cs:204`), and §62.2
verified the bridge image (2026-08-14T05:55Z) and container (created 2026-08-14T08:26:50Z) both
postdate it. So the unsubscribe now works and the measurement is available for the first time.

**It has not been run.** §62.2: "a working unsubscribe genuinely drops the product's trade and BBO feed
for the 0.6 s to 23.6 s seed latency the study measured, on a live product. That is an operator
decision, not a session decision."

Consequence for the plan: **C's deciding measurement is a phase, not an assumption.** If Rithmic still
withholds the image after a genuine unsubscribe, C as specified cannot work and the plan stops at C2.
This is the largest single risk in the whole plan.

### Other established facts (citations)

- `SNAPSHOT_IMAGE` is ONE message and carries the whole book: MESU6 measured at 1,429 bid /
  619 ask prices, 20,562 bytes, 0.625 s after subscribe (§36.1-36.4). Routine updates carry at most
  one level per side (§34, §63.3), so a reconstructor handles two shapes on one subject.
- Size 0 is the DELETE encoding on a price level, not an absence (§35.5), implemented at
  `order_book.py:271-274`. Prices arrive as IEEE doubles, so key on integer ticks.
- `OrderBook.replace_mbp_levels` already handles `update_type == 3` correctly: it clears the level
  map and the open batch, then applies the image (`order_book.py:193-206`). C needs no reconstructor
  change, only a way to ask for the image.
- Back-month vs front-month, not product, explains the two depth data points: GCG7 (back) 17/20
  levels, MESU6 (front) 1,429/1,454 (§66.3). D7's 1024-row band is UNMEASURED on ES and NQ.
- §46.2 cross-product control, BACK months, measured 2026-08-12: `ESZ6` 76 bid / 41 ask, `NQZ6`
  35/26, `GCG7` 22/16, `GCJ7` 15/11. Four unrelated depths refute a shared upstream cap. These are
  back months and so are thin by §66.3; the FRONT-month level counts for GC/ES/NQ remain unmeasured.
  Working figure for sizing is the ledger's ~200 non-zero levels per book.
- MESU6's 1,429 levels span prices 1.0 to 14,824.0, about 59,000 ticks at 0.25, on an instrument
  trading near 7,780 (§36.3). So a level COUNT over the whole book is not comparable with a
  1024-TICK window around the mid. D7's 1024 rows is a +/-512-tick price window, and how many levels
  fall inside it is a different, unmeasured quantity. Do not read "1,429 > 1024" as refuting D7.
- §36.6: the far tail is junk (bids resting at 1.0), and the project already has
  `verified_band_dollars: 50.0` / `distance_clip_dollars: 200.0` in `liquidity/config.py` for exactly
  this. Normalisation must be computed inside the visible band, not over the book.
- `OrderBook.get_resting_levels()` (`order_book.py:293-305`) returns `(price, side, size, age_s)` for
  EVERY resting level with no `n_levels` cap. That is the producer hook A wants;
  `DepthStreamer._build_snapshot` (`depth_streamer.py:64-103`) goes through `get_depth(n_levels)`
  instead and is capped at 20.
- `_retention_policy_targets` (`main.py:1086-1106`) is a plain list of
  `(schema, table, drop_after_days)` read by `reconcile_retention_policies` (`main.py:1109`), which
  reconciles Timescale retention jobs against `Settings` at startup. Adding a table is one row.
- `Settings` (`config.py:506-554`) has no env prefix, so a field `book_reseed_enabled` reads
  `BOOK_RESEED_ENABLED`. `retention_mbp_days` is 90 at `config.py:542`; the `14` at `main.py:1092` is
  only the `getattr` fallback and never binds.
- `_futures_symbol_in_scope` (`capture.py:135-144`) is `symbol.startswith(self._instrument_root)`,
  and its docstring says MES/MNQ are excluded because they carry the `M` prefix. So `MESU6`/`MNQU6`
  are safe from the ES/NQ recorders. **But `capture.py:142-143` is `if not self._instrument_root:
  return True`, so a blank root disables the filter entirely.** Pre-flight must confirm the running
  containers have a non-blank root before any probe subscribe.

### Facts established for Part A (citations)

- **`src/booksmart/heatmap/` does not exist and neither does `ColumnSampler`.** `rg
  "ColumnSampler|BKH1|from .*heatmap import"` over `src/` returns exactly one line,
  `main.py:2023 from .indicators.liquidity.heatmap import LiquidityHeatmap`, which is the object D2
  rejected. So the POC plan is designed and unbuilt.
- `BatchWriter` (`recorder/batch_writer.py`) is generic and table-keyed: `_TABLES` at `:76` maps a
  table name to a model, `add(table_key, row)` at `:192` is non-blocking with a loss callback, and
  `flush_once` at `:257` has the #156 retry. Adding a table is one `_TABLES` entry plus a model.
- **But it is constructed only under `settings.recorder_enabled`** (`main.py:1850-1861`, condition
  `postgres_ready and feed_mode == NATS and recorder_enabled`). A's sink must not inherit that gate.
- The WebSocket server already has request/response: `_handle_client_message` (`server.py:1126`)
  reads `action` + `reqId`, rejects unauthenticated at `:1146`, and routes unknown-but-keyed actions
  through `_dispatch_history_action` (`:1279`) to `_send_reply` (`:1155`), with `BadRequestError`
  and `_UnknownAction` already handled. msgpack carries `bytes` natively.
- Latest alembic revision is `0034_svi_composition_buy_pct.py`, so the new one is `0035`.
  `alembic upgrade head` is NOT run by the application; it lives in `scripts/setup_db.py` and
  `scripts/deploy.ps1`, and `deploy.ps1` is a blocked probe.
- `core/models.py:389-396` (`MbpSnapshotModel`) is the style to match: composite primary key on
  `ts` + identifiers, no surrogate id.
- `alembic/versions/0016_retention_honesty_compression.py` is the precedent for a compression policy.

### Ruled out, with reasons

- **Flipping `recorder_mbp_enabled`.** §65.3: rows are single-level deltas (2,045 stored rows, every
  one exactly one level on one side), and `capture.py:236-240` buckets by
  `int(ts) // mbp_sample_seconds` keeping the LAST row per bucket, which at 55 msg/s on NQ discards
  54 of 55. The stored tape holds 1,054 END and 991 SOLO and zero BEGIN/MIDDLE, which is the discard
  visible in the archive. Last-write-wins is right for snapshots and catastrophic for deltas.
- **A Rithmic "request snapshot" template.** Does not exist.
  `Proto/request_market_data_update.proto:32-35` and `Proto/request_depth_by_order_updates.proto:10-13`
  each define `enum Request { SUBSCRIBE = 1; UNSUBSCRIBE = 2; }` and nothing else. There is no
  snapshot verb on the market-data path, so the only lever is the subscription lifecycle.
- **Re-sending a subscribe frame while the subscription is live (bypassing the bridge dedup only).**
  Refuted by measurement: §46.3's 21:05:40Z log line shows the bridge DID send a genuine
  `rithmic.subscribe_market_data ... update_bits=7` frame for GCG7 while Rithmic still held the
  stream, and Rithmic answered with no image. A duplicate SUBSCRIBE is not a snapshot request.
- **Driving C from the existing `unsubscribe` + `subscribe` commands.** Rejected because
  `CommandListener.cs:107` and `:98` cycle `_liveBars`, which is the HISTORY_PLANT live-bar client.
  The memory note `HISTORY_PLANT allows ONE session, not two` records 15 of 18 live-bar forced
  logouts within 10 ms of a competing login, costing 2 to 6 RTH minutes each. Cycling that
  subscription as a side effect of a book concern is a live-path hazard for no benefit, and the
  `unsubscribe` branch also drops MBO which the `subscribe` branch only restores if `data_types`
  carries `"mbo"`. A dedicated action avoids both by construction.
- **Removing `mbp_snapshots` and `recorder_mbp_enabled` as part of this work.** Weighed against
  "replace, do not accumulate". That rule binds on a path THIS change supersedes. A's column store
  is a different table with a different producer, and the MBP recorder is pre-existing code that
  this work does not touch, which is squarely the AGENTS.md carve-out ("pre-existing dead code you
  did not touch: mention it, but do not delete it"). It is also not dead: it is a working recorder
  behind a false flag, with 2,045 archived rows, and dropping the hypertable is an irreversible
  data operation. Left alone, and surfaced here as a separate operator decision. See Part A,
  "Left alone deliberately".

---

# PART C: the re-seed lever

## C. Goal and success criteria

**Goal.** After a Python-only restart, the reconstructed `OrderBook` holds the whole resting book
within seconds, instead of starting empty and learning a price level only when something at that
level changes.

**Done and verified means all four:**

1. A `reseed` action exists on `rithmic.command`, cycles ONLY the market-data subscription, and is
   covered by xUnit tests that fail if the action is removed or if it touches `_liveBars` or MBO.
2. The deciding measurement has been run and recorded in `docs/heatmap-feasibility.md`: after a
   genuine unsubscribe (with `update_bits`), does a following subscribe produce a second
   `SNAPSHOT_IMAGE` on the same Rithmic session? Recorded either way.
3. On a live product restart, the bridge log shows `rithmic.reseed`, and the product log shows
   `book.reseed_seeded` with the snapshot geometry, and `OrderBook.level_count()` goes from ~0 to
   its steady-state count within the timeout.
4. **The control passes:** the same restart on a second product with `BOOK_RESEED_ENABLED=false`
   leaves the book near-empty for the same window. Without this the fix and a coincidental busy tape
   are indistinguishable.

## C. Decisions

| # | Decision | Rationale |
|---|---|---|
| C-D1 | C ships as a **new `reseed` action in `CommandListener.DispatchCommand`**, not as a Python-side unsubscribe/subscribe pair. | The existing `unsubscribe` branch cycles `_liveBars` (HISTORY_PLANT) and drops MBO; a dedicated action cycles market data only. One switch case, two existing methods. |
| C-D2 | `reseed` = `await _subscriptions.UnsubscribeMarketData(...)` then `await _subscriptions.SubscribeMarketData(...)`. No new `SubscriptionManager` method. | The unsubscribe already clears `_activeSubscriptions` (`:194`), so the subscribe is not deduped. Nothing new is needed in the manager, so nothing new can drift from it. |
| C-D3 | `reseed` does **not** touch MBO and does **not** call `_liveBars`. | MBO is a separate Rithmic subscription (template 117) and does not carry the book image; `_has_mbp_source` (`order_book.py:49`) already stops MBO writing the level view on a live feed. Cycling either would be collateral. |
| C-D4 | No delay between the unsubscribe and the subscribe frame in v1. If C2 measures no second image with zero delay, retry the measurement with a 500 ms gap before concluding the lever is dead. | Frames go over one ordered WSS connection, so a delay is unjustified until measured to be needed. Keeping it out of v1 means the measurement tells us whether it is needed rather than hiding the question. |
| C-D5 | The bridge action is deployed **before** the deciding measurement, and is inert until something publishes `reseed`. | It lets the measurement run through the exact mechanism that will ship, with none of the `_liveBars` collateral a raw unsubscribe would carry. |
| C-D6 | The measurement runs on a **proxy front month** (`MESU6:CME` or `MNQU6:CME`), not on a live product. | `capture.py:135-144` excludes `MES`/`MNQ` from the ES/NQ recorders by the `M` prefix, and §35.6(a) established nothing in the product pipeline consumes a foreign symbol's subjects. Zero interruption to any product feed. Residual gap named in Risks. |
| C-D7 | `OrderBook` records `_last_snapshot_mono` when it applies an `update_type == 3` image, cleared by `clear()`, exposed as `seconds_since_snapshot()`. | "Has this book been seeded" is a property of the book, both C (should I reseed?) and A (should I persist this column?) need it, and the book is the only object that knows whether the image was actually applied. |
| C-D8 | Python fires the reseed **conditionally**: after `feed.subscribe(...)`, wait `book_reseed_wait_seconds`; if the book has still seen no snapshot, publish `reseed` once. Never retry. | A bridge that has just restarted re-subscribes for real and images the book unaided (§35.4), so an unconditional reseed would interrupt a live feed for nothing. One attempt keeps the failure mode identical to today's behaviour. |
| C-D9 | The reseed lives in its own module, `src/booksmart/feeds/book_reseed.py`, exposing one coroutine. | New concern, own module, per the AGENTS.md design principles. It is not a `NatsFeed` responsibility and it is not a `main.py` responsibility. |
| C-D10 | Three settings only: `book_reseed_enabled` (default `True`), `book_reseed_wait_seconds` (default `5.0`), `book_reseed_timeout_seconds` (default `30.0`). | The flag is the operator's off switch for a live-path behaviour without a code change. The two timings are genuinely different quantities: 5 s comfortably exceeds the 0.625 s natural seed latency (§36.4), 30 s covers the measured 23.6 s worst case (§62.2). |
| C-D11 | On success the handler logs the full snapshot geometry: bid/ask level counts, min/max price, and the count of levels within +/-512 ticks of the mid. | This is what makes C measure D7 for free, on the real products, on every restart. See "Does C measure D7" below. |
| C-D12 | No reseed on roll and none on bridge restart. | A roll subscribes a symbol the connection has never held, and a bridge restart clears `_activeSubscriptions` wholesale; both already produce a genuine fresh subscribe. Adding a reseed there would be a second, redundant interruption. |

### Does building C measure D7 for free? Partly, and the distinction matters.

**Refuted for the C2 probe.** C2 runs on `MESU6`/`MNQU6`. Its snapshot geometry describes a micro
contract, not `GCZ6`/`ESU6`/`NQU6`, and §66.3 already established that snapshot depth tracks the
contract rather than the product. So C2 yields no D7 evidence for the products.

**Confirmed for C3, the production rollout.** Once the reseed is live, every Python restart on a
product produces exactly the message D7 needs: a full-book image on the actual front month. C-D11
makes the handler log its geometry, so D7 is answered by the first successful restart of each
product and re-answered on every restart afterwards, at no extra cost and with no probe. That is a
genuine free measurement and it should be harvested into `docs/heatmap-feasibility.md` as part of
C3's verification, before Part A's band decision is finalised.

## C. Steps

Every phase: red test committed alone first, then the code. **All C phases touch the live
market-data path: implement at `xhigh` and review with `opus-reviewer`, not `opus-phase-reviewer`.**

### C1. Bridge `reseed` action (inert on arrival)

1. **Red test, committed alone.** `services/rithmic-bridge/tests/BookSmart.Tests/CommandListenerTests.cs`:
   `Reseed_CyclesMarketDataOnly_AndLeavesLiveBarsAndMboAlone`. Dispatch
   `{"action":"reseed","symbol":"GCZ6","exchange":"COMEX"}` against a `SubscriptionManager` whose
   `sendFrame` records frames, pre-seeded by a `SubscribeMarketData` so the key is active. Assert:
   exactly two frames, first template 100 `UNSUBSCRIBE` with `UpdateBits == 7`, second template 100
   `SUBSCRIBE` with `UpdateBits == 7`; no template 117 frame; the injected `LiveBarClient` double
   records no `OnSubscribe`/`OnUnsubscribe`.
   → verify: `dotnet test services/rithmic-bridge` fails on `nats.command_unknown` / zero frames.
   **Mutation that kills it:** route `reseed` to the existing `unsubscribe` case; `_liveBars` fires
   and a template 117 frame appears, so the test fails.
2. **Second red test, same file:** `Reseed_OnUnknownSymbol_SendsOnlySubscribe`. `UnsubscribeMarketData`
   returns early when `!wasActive` (`:196`), so a reseed on a symbol the bridge does not hold must
   emit one SUBSCRIBE and nothing else.
   → verify: fails before the case exists.
   **Mutation:** drop the `if (!wasActive) return;` guard, an unsubscribe frame appears, test fails.
3. **Code.** Add the `case "reseed":` branch to `CommandListener.DispatchCommand`
   (`services/rithmic-bridge/src/Nats/CommandListener.cs:88-176`), guarded on non-empty
   `cmd.Symbol` and `cmd.Exchange`, logging `nats.command_reseed` before and after.
   → verify: `dotnet build services/rithmic-bridge && dotnet test services/rithmic-bridge` green.
4. **Deploy.** Bridge image rebuild plus `docker compose up -d rithmic-bridge` (recreate, not
   restart: this is code, not the `./config` bind mount).
   → verify: `docker inspect booksmart-rithmic-bridge-1 --format '{{.Created}}'` postdates the
   commit, and `docker compose logs --tail 200 rithmic-bridge` shows a clean start and
   `rithmic.status connected=true`. Nothing else changes, because nothing publishes `reseed` yet.

### C2. The deciding measurement (STOP GATE)

5. **Pre-flight, and it is not optional.** Confirm each running product container has a non-blank
   `instrument_root`, because `capture.py:142-143` disables the scope filter when it is empty. Read
   it from the running config rather than from source.
   → verify: the ES and NQ containers report roots `ES` and `NQ`; `"MESU6".startswith("ES")` is
   `False`, so the probe symbol cannot reach `public.trades` or `public.bbo_quotes`.
6. **Probe** (host-side script under `scripts/`, so no image rebuild; `scripts/` is not copied into
   the image). Model it on `scripts/probe_mbp_snapshot_depth.py`, which already aborts if the symbol
   is already live and unsubscribes in a `finally`. Sequence: listen on `rithmic.mbp.MESU6.CME` →
   publish `subscribe` (no `data_types`) → record image #1 and its geometry → publish `reseed` →
   record whether image #2 arrives inside 30 s → publish `unsubscribe` in a `finally`.
   → verify: image #1 arrives (positive control: the mechanism and the connection are healthy). Then
   the deciding datum is image #2, present or absent.
7. **Record the result in `docs/heatmap-feasibility.md` as a new section, either way**, with the
   `!docs/heatmap-feasibility.md` line already in `.gitignore` (confirm it is there; `docs/` is
   ignored).
   → verify: `git status` shows the file tracked and modified.

   **GATE.** If image #2 is absent with zero delay, re-run once with a 500 ms gap between the two
   frames (C-D4). If it is still absent, **STOP**: Rithmic withholds the image per session, C cannot
   work as specified, and the operator decides between abandoning C and asking Rithmic. Do not
   proceed to C3. Part A can still proceed; its honest caveat is that a column persisted in the
   first minutes after a Python restart is an under-filled book, and A's sampler gate (C-D7's
   `seconds_since_snapshot()`) is what expresses that.

### C3. Python side, live rollout

8. **Red test, committed alone.** `tests/feeds/test_order_book_seeded.py`:
   `test_snapshot_marks_book_seeded` (apply `replace_mbp_levels(..., update_type=3)`, assert
   `seconds_since_snapshot()` is not None), `test_delta_does_not_mark_seeded` (update_type 7 leaves
   it None), `test_clear_unseeds_book`.
   → verify: fails, no such attribute.
   **Mutation:** move the assignment out of the `_MBP_SNAPSHOT` branch into `replace_mbp_levels`'s
   preamble; `test_delta_does_not_mark_seeded` fails.
9. **Code.** `_last_snapshot_mono` in `OrderBook.__init__` (`order_book.py:36-49`), set in the
   `_MBP_SNAPSHOT` branch (`:193-206`), reset in `clear()` (`:154-165`), plus
   `seconds_since_snapshot()` next to `level_count()`.
   → verify: `PYTHONPATH=src python -m pytest tests/feeds -q` green.
10. **Red test, committed alone.** `tests/feeds/test_book_reseed.py`, against a fake feed that
    records published commands:
    - `test_no_reseed_when_book_already_seeded` (book seeded inside the wait → zero commands),
    - `test_reseed_published_when_book_unseeded` (exactly one command, `action == "reseed"`, right
      symbol and exchange, published on `rithmic.command`),
    - `test_reseed_attempted_once` (snapshot never arrives → still exactly one command),
    - `test_disabled_publishes_nothing`.
    → verify: fails, no such module.
    **Mutations:** drop the seeded check (test 1 fails); change the action string (test 2 fails);
    wrap the publish in a retry loop (test 3 fails); ignore the flag (test 4 fails).
11. **Code.** `src/booksmart/feeds/book_reseed.py`, one coroutine
    `ensure_book_seeded(nats_client, order_book, symbol, exchange, *, wait_s, timeout_s)`. Three
    fields on `Settings` (`config.py:525-551`, beside the recorder block). Call site: immediately
    after `await feed.subscribe([active_instrument])` at `main.py:5518`, guarded on
    `settings.feed_mode == FeedMode.NATS`, fire-and-forget as a held task so startup is not blocked
    for 5 s. Log `book.reseed_skipped_seeded`, `book.reseed_requested`, `book.reseed_seeded` with
    C-D11's geometry, or `book.reseed_timeout`.
    → verify: full suite `PYTHONPATH=src python -m pytest tests -q` and
    `python -m ruff check src scripts tests` green.
12. **Deploy one product first.** Product image rebuild plus `docker compose up -d <one product>`.
    → verify (this is success criterion 3): `book.reseed_requested` then `book.reseed_seeded` in the
    product log, and level count rising from ~0 to steady state inside the timeout.
13. **Run the control** (success criterion 4). Restart a second product with
    `BOOK_RESEED_ENABLED=false` in its environment and confirm its book stays near-empty over the
    same window, then restart it again with the flag on and confirm it seeds.
    → verify: the two runs differ in the expected direction. If both seed, the reseed is not what
    seeded them and the finding is not established.
14. **Harvest D7.** Copy the logged geometry for all three products into
    `docs/heatmap-feasibility.md` and into `docs/market-dynamics-ledger.md`.
    → verify: both files updated and tracked before Part A's band decision is finalised.

### `.env` snippet for the operator (never written from code)

```
# Book re-seed lever (C). Default is on; set false to disable without a rebuild.
# Requires `docker compose up -d <service>` to recreate the container, since .env
# is read at compose time and is not a bind mount.
BOOK_RESEED_ENABLED=true
BOOK_RESEED_WAIT_SECONDS=5.0
BOOK_RESEED_TIMEOUT_SECONDS=30.0
```

## C. Risks and escalation

- **`xhigh` required for every C phase**, with `opus-reviewer`. C1 and C3 both change the live
  market-data subscription path; a defect there takes a product dark, which is the 5h11m failure
  mode already in this repo's history.
- **C may simply not work.** C2 is a hard STOP gate, not a checkpoint. Named above.
- **The reseed interrupts a live feed for 0.6 to 23.6 s** on the product being restarted. It fires
  only at startup, when that product is already restarting, so the marginal cost is small; but it
  makes the system more active on the live path, which the standing "no shadow launch" ruling says
  must be flagged before it ships. Flagged.
- **Window between the two frames.** Between `UnsubscribeMarketData` and `SubscribeMarketData` the
  key is absent from `_desiredFutures`, so a bridge reconnect landing exactly there would not replay
  it. The same window already exists on `roll` (`CommandListener.cs:118-121`), it is sub-millisecond,
  and closing it means a new `SubscriptionManager` method, which C-D2 rejects. Accepted, recorded.
- **Bridge image rebuild required (C1) and product image rebuild required (C3).** No migration.
- **The `capture.py` scoping defect (§66.1) is NOT fixed by this plan and must not be made worse.**
  C2's probe is safe only because of the `M`-prefix accident and the blank-root pre-flight. If the
  pre-flight finds a blank root, STOP and hand it to the operator rather than picking another symbol.
- **Residual gap in C2's method, stated honestly.** The proxy symbol is subscribed for seconds; the
  products are subscribed for hours. If Rithmic's willingness to re-image depends on subscription
  age rather than on session history, C2 would pass and C3 would fail. C3's own verification catches
  that, and step 13's control is what distinguishes it from a coincidence.

---

# PART A: the persisted column store

## A. Working notes (Part A specific)

**A must plug into `docs/heatmap-poc-plan.md` rev 3, which is the existing design authority for the
live heatmap. A does not get to re-decide what that plan already decided.** Inherited and binding:

- **D3**: package `src/booksmart/heatmap/` with `column.py` (pure encoder), `sampler.py`
  (`ColumnSampler`), `divergence.py`. Live cadence **50 ms (20 Hz)**.
- **D4**: address is `column_idx = (now_ms - day_start_ms) // 50`, day-relative, u32, and
  `absIdx = floor(epoch_ms / 50)` is the absolute address. `1_728_000 % 2400 == 0`, so the ring is
  continuous across midnight.
- **D6**: wire frame is magic `BKH1`, a 32-byte header (`<IBBHIQiHHi`), then a dense interleaved
  `(bid u16, ask u16)` plane of `row_count` rows. `base_tick` at offset 20 is an **absolute** tick
  index, deliberately, "so the client stores in price units and the texture stays a derived cache".
- **D7**: band `row_count = 1024`, `base_tick = round(mid / tick_size) - 512`, recomputed per column,
  **out-of-band levels dropped, never clamped to the edge row**, because clamping "piles distant
  liquidity onto one row and paints a wall that does not exist". D7 also states plainly that the
  width is **assumed on no evidence** and that rev 2's justification was a unit error: 78 occupied
  prices is a COUNT and says nothing about distance from mid.
- **D8**: `scale_ref` = p99 of the last 50,000 non-zero in-band level sizes, band-scoped per §36.6.
- **D9**: a level above 65,535 clamps and sets the SATURATED bit. Do not invent a second threshold.
- **D17**: ring = **2400 columns = 2 minutes** at 20 Hz; `texRows = 2048`.
- **D19**: Phase 3 mounts the engine on a dev-only route, so F12 stays open.

**D14 is NOT a conflict with A, and the wording invites the misreading.** "Heat frames are never
buffered or persisted" is about the WebSocket server's in-memory replay machinery: the guard it
specifies is a registry assertion that `HEAT_COLUMN` is in none of `_LATEST_ONLY_TYPES`,
`_history_buffers`, `_HISTORY_TYPES` or `TOPIC_FILTER_BYPASS`. It says nothing about a database sink
and A must leave that assertion standing and passing.

## A. Decisions locked so far

| # | Decision | Rationale |
|---|---|---|
| A-D1 | **Base tier = 1 s.** | It is the coarsest cadence that is never visibly worse than the live ring where they meet: 1,600 px x 1 s = 1,600 s of fully resolved view, against the ring's 2 minutes of coverage. 250 ms would be 4x the storage to improve a span the ring already owns. |
| A-D2 | **Ladder of five tiers, powers of four: 1 s, 4 s, 16 s, 64 s, 256 s.** Stored as `tier` 0..4. | Powers of 4 reach 7 days in five tiers where powers of 2 need nine, and a fixed 4:1 ratio makes each tier an exact box filter of the one below. At a 2,600-column budget: 3 days lands on 256 s (1,013 columns, 1.6 px each) and 7 days lands on 256 s (2,363 columns). The ladder is a config table, so a later 14-day view adds a row (1024 s) and one accumulator, not a rewrite. |
| A-D3 | **Aggregation is the MEAN over the bucket, with a FIXED divisor of 4, not the max.** | Mean is the box filter, so zooming out does not brighten the picture; max biases every wall upward as the zoom coarsens, which is the classic LOD artefact. The divisor must be the tier ratio and not the count of present rows, or a level resting 1 second of 4 renders as bright as one resting all 4. |
| A-D4 | **Precomputed by the sampler, not by Timescale continuous aggregates.** | A continuous aggregate cannot aggregate a packed `bytea` payload, and the schema that would let it (one row per price level) is ~864 MB/day/product and 200 inserts/s against this design's ~109 MB/day and 1 insert/s. Read-time aggregation is refuted outright: a 3-day span at 1 s is 51.8M level-rows to scan per request. |
| A-D5 | **One row per COLUMN with the levels packed into a `bytea`**, 6 bytes per level: `(tick_offset i16, bid u16, ask u16)`, little-endian, sorted ascending by offset. | One row per level costs ~10x in storage and puts 200 inserts/s on the live path. Six bytes rather than §65.5's four keeps `tick_offset` a full `i16`, which is what keeps the band a policy rather than a structure; the extra 1.5x is 0.4 GB at 3 days across all three products. The `(bid, ask)` pairing matches D6's interleaved plane exactly, so client-side expansion is a scatter into a zeroed scratch and nothing more. |
| A-D6 | **The band is a CLIP, not a reservation, and the store keys on ABSOLUTE ticks.** `base_tick` per row, exactly D7's `round(mid / tick_size) - 512`, recomputed per column. Out-of-band levels are dropped and COUNTED in a `dropped` column; never clamped. | Absolute keying means a band that follows price needs no re-basing and no rewrite, so "price leaves the band mid-session" is a non-event: the next column simply has a different `base_tick`. It also means **widening the band later needs no migration** and old rows stay valid, which is the property that makes D7's admittedly unmeasured 1024 safe to get wrong once. The `dropped` count is what turns "is 1024 enough on ES and NQ" from an assumption into a measurement. |
| A-D7 | **Table `public.heatmap_columns`.** | Matches where every other market-capture table lives (`trades`, `bbo_quotes`, `mbp_snapshots`) and where `_retention_policy_targets` (`main.py:1086-1106`) already points. `booksmart_data` holds signals and options, which this is not. |

## A. Scope boundary the operator needs to see

**`src/booksmart/heatmap/` does not exist.** `rg "ColumnSampler|BKH1"` over `src/` returns nothing;
the only heatmap import in the tree is `main.py:2023`, `from .indicators.liquidity.heatmap import
LiquidityHeatmap`, which D2 rejected as a source for this work and which is a different object. So
the POC plan is designed and unbuilt: no sampler, no column codec, no ring, no renderer.

Two consequences:

1. **A builds `src/booksmart/heatmap/` itself**, at the paths and with the semantics D3/D4/D6/D7/D8/D9
   specify, clocked at A's 1 s base tier with the database as its only consumer. When the POC's live
   path is later built it raises the cadence to 50 ms and adds the WebSocket consumer; the band
   logic, the address maths and the codecs are already there and already pinned. That is growing in
   layers rather than shipping two samplers.
2. **A cannot make the picture appear.** A delivers the data and a verifiable read path. "Market
   closed, chart opens, last 3 days visible" additionally needs the POC plan's Phase 3
   `HeatmapEngine`, which is not this plan's work. The weekend requirement is met when both are in,
   and A is the half that has to exist first because the renderer has nothing to draw without it.

## A. Goal and success criteria

**Goal.** Every second, for each product, the reconstructed book's in-band resting sizes are written
to Postgres as one packed column; four coarser tiers are maintained from it; and a client can ask
the WebSocket server for any span up to the retention window and get back a bounded, level-of-detail
answer, including with the market shut.

**Done and verified means all five:**

1. `public.heatmap_columns` exists as a Timescale hypertable with the compression and retention
   policies applied, and `reconcile_retention_policies` reports it at startup.
2. After one hour of live running, `SELECT tier, count(*), min(ts), max(ts) FROM
   public.heatmap_columns GROUP BY tier` returns five tiers in the ratio 3600 : 900 : 225 : 56 : 14
   (+/-1 per tier for partial buckets), for each of the three instruments.
3. A `get_heatmap_columns` request for a 3-day span returns tier 4, at most 2,600 frames, and the
   decoded frames round-trip through the codec's own decoder with byte-identical payloads.
4. **The weekend check, run on a Saturday:** the same request with all three product containers
   running and no tape arriving returns the same data it returned on Friday evening. This is the
   requirement, so it is a named acceptance test and not an inference.
5. The `dropped` column is populated and reported, so "is 1024 rows enough on ES and NQ" is answered
   from production rather than assumed.

## A. Decisions

| # | Decision | Rationale |
|---|---|---|
| A-D1 | **Base tier = 1 s.** | The coarsest cadence that is never visibly worse than the live ring where they meet: 1,600 px x 1 s = 1,600 s fully resolved, against the ring's 2 minutes of coverage. 250 ms would be 4x the storage to improve a span the ring already owns. |
| A-D2 | **Five tiers, powers of four: 1, 4, 16, 64, 256 s**, as `tier` 0..4, held as a module tuple `TIER_SECONDS` and not as a setting. | Powers of 4 reach 7 days in five tiers where powers of 2 need nine, and the fixed 4:1 ratio makes each tier an exact box filter of the one below. Extending to 14 days is appending `1024` and one accumulator, not a rewrite, which is what "must extend to 7 days or more without a rewrite" asks for. Nothing anywhere hard-codes 3 days. |
| A-D3 | **Aggregation is the MEAN with a FIXED divisor of 4, not the max.** | Mean is the box filter, so zooming out does not brighten the picture; max biases every wall upward as the zoom coarsens. The divisor must be the tier ratio, not the count of rows present, or a level resting 1 second of 4 renders as bright as one resting all 4. |
| A-D4 | **Precomputed by the sampler, not by Timescale continuous aggregates.** | A continuous aggregate cannot aggregate a packed `bytea`, and the schema that would let it (one row per price level) costs ~10x the storage and 200 inserts/s on the live path against this design's 4/s. Read-time aggregation is refuted outright: a 3-day span at 1 s is 51.8M level-rows per request. |
| A-D5 | **One row per column, levels packed into a `bytea`, 6 bytes each: `(tick_offset i16, bid u16, ask u16)`, little-endian, ascending by offset.** | Six bytes rather than §65.5's four keeps `tick_offset` a full `i16`, which is what keeps the band a policy rather than a structure. The `(bid, ask)` pairing is D6's interleaved plane exactly, so client-side expansion is a scatter into a zeroed scratch and nothing more. |
| A-D6 | **The band is a CLIP keyed on ABSOLUTE ticks.** `base_tick = round(mid / tick_size) - band_ticks` per column, exactly D7. Out-of-band levels are dropped and counted in `dropped`; never clamped. | Absolute keying makes "price leaves the band mid-session" a non-event: the next column has a different `base_tick` and nothing is re-based or rewritten. **Widening the band later needs no migration and invalidates no stored row.** Clamping is forbidden for D7's stated reason: it piles distant liquidity on one row and paints a wall that does not exist. |
| A-D7 | **Table `public.heatmap_columns`.** | Where every other market-capture table lives (`trades`, `bbo_quotes`, `mbp_snapshots`) and where `_retention_policy_targets` (`main.py:1086-1106`) already points. `booksmart_data` holds signals and options, which this is not. |
| A-D8 | **New wire format `BKH2`, sparse, 32-byte header, distinct magic from D6's `BKH1`.** The stored `bytea` IS the `BKH2` payload and the row columns ARE its header fields, so the read path re-encodes nothing. | The live path must stay dense (D6/D16/D17 turn on a dense plane uploaded with one `texSubImage2D`); the history path must be sparse or a 3-day fetch is 9.7 MB against 1.25 MB. Two formats is the honest cost, and D15 already discriminates on the 4-byte magic, so a second magic costs one branch. |
| A-D9 | **Read path is a new `action` in `WebSocketServer._dispatch_history_action` (`server.py:1279`), not a new HTTP endpoint.** | The request/response machinery already exists: `action` + `reqId`, auth-gated at `:1146`, `_send_reply` at `:1155`, msgpack encoding that carries `bytes` natively. An HTTP API would mean a new port, new compose plumbing and a second auth path, and `WS_PORT` is not even published by compose. |
| A-D10 | **The server picks the tier from the requested span against a `MAX_COLUMNS = 2600` budget**; the client sends `{instrument, from_ms, to_ms, max_columns?}` and `max_columns` is clamped server-side to [200, 4000]. | The tier is a function of the span and the pixel budget, and putting that function on the server means one implementation and a payload bounded by construction. A client cannot ask for 3 days at 1 s. |
| A-D11 | **The ring/store join: the client requests `[from, t_join)` where `t_join` is the epoch of the OLDEST column in its live ring, and the server returns only columns with `ts <= t_join`.** `ts` is the bucket CLOSE and a column covers `(ts - d, ts]`. | Stateless and provably non-overlapping: the newest returned column ends at or before `t_join` and the ring starts at `t_join`, so no instant is drawn twice. The uncovered slice is under one tier width, and the tier rule bounds that: see "The join gap is bounded in pixels" below. If the ring is empty the client passes `t_join = now`. |
| A-D12 | **One retention setting, `retention_heatmap_days`, default 7, covering all five tiers**, registered in `_retention_policy_targets` beside `mbp_snapshots`. Plus a Timescale compression policy compressing after 1 day, `segmentby (instrument, tier)`, `orderby ts DESC`. | Per-tier retention would make "you can see 7 days zoomed out but only 3 zoomed in", which is a behaviour nobody asked for, to save under a gigabyte. Keeping one number means **the 3-day figure lives only in the frontend's default visible span**, which is what "do not hard-code 3 anywhere" requires. `retention_mbp_days` is untouched and unrelated: it governs `mbp_snapshots`, which this work does not use. |
| A-D13 | **Reuse `recorder/batch_writer.py`. Hoist the `BatchWriter` construction (`main.py:1850-1861`) out from under `settings.recorder_enabled`, leaving `CaptureRecorder` and `CoverageTracker` under it.** | `BatchWriter` is table-keyed and generic by construction (`_TABLES` at `:76`), with a bounded queue, a loss callback and the #156 retry already in it. It was never recorder-private. A second writer would mean a second flush loop and a second bounded queue for 4 rows/s. The condition becomes `postgres_ready and feed_mode == NATS`. |
| A-D14 | **The sampler persists UNSEEDED and UNCONFIRMED columns as-is, with their flags, rather than skipping them.** | A skipped column is indistinguishable from an outage; a flagged empty column is a scar the renderer can draw and a fact a query can count. It also makes the sink a pure tee off the sampler with no judgement of its own. |
| A-D15 | **`mbp_snapshots`, `recorder_mbp_enabled` and `retention_mbp_days` are LEFT ALONE.** Not removed, not re-enabled. | "Replace, do not accumulate" binds on a path this change supersedes; A's store is a different table with a different producer and does not supersede the MBP recorder. AGENTS.md's carve-out is explicit for pre-existing code this work does not touch. It is also not dead code but a working recorder behind a false flag holding 2,045 archived rows, and dropping a hypertable is an irreversible data operation. Recorded here as a standing operator decision, not taken by this plan. |

### Three settings only

`heatmap_store_enabled: bool = True`, `heatmap_band_ticks: int = 512`, `retention_heatmap_days: int = 7`.
The off switch, the one unmeasured quantity (D7's band), and the data-volume control. Base cadence
and the tier ladder are module constants because changing them without changing the ladder's
arithmetic is a defect, not a configuration.

### `BKH2` frame layout

```
off len type    field
  0   4  u8[4]  magic 'B','K','H','2'
  4   1  u8     version = 1
  5   1  u8     flags        same bit meanings as D6
  6   2  u16    tier_seconds 1 | 4 | 16 | 64 | 256
  8   8  u64    epoch_ms     bucket CLOSE, UTC
 16   4  i32    base_tick    absolute tick index of offset 0
 20   4  i32    mid_tick
 24   2  u16    scale_ref
 26   2  u16    level_count
 28   2  u16    dropped      out-of-band levels, saturating at 65535
 30   2  u16    reserved = 0
 32 ...         payload      level_count x (i16 offset, u16 bid, u16 ask)
```

Header 32 bytes, matching D6 so the two formats stay comparable. Frame length is `32 + 6 *
level_count`, so a multi-column reply is frames concatenated back to back and the reader walks it.
`tick_size` is a product constant and rides in the JSON envelope, not in every frame.

### Sizing, with the arithmetic

Stored bytes per column are about `72 + 6N` (Postgres tuple and column overhead plus the payload),
where `N` is the count of in-band non-zero levels. Columns per day per product across all five tiers
are `86,400 x (1 + 1/4 + 1/16 + 1/64 + 1/256) = 115,088`.

| N | bytes/col | MB/day/product | MB/day, 3 products | GB at 3 days | GB at 7 days |
|---|---|---|---|---|---|
| 77 (deepest measured product back month, §46.2) | 534 | 61.4 | 184 | 0.55 | 1.29 |
| 200 (ledger 1.7 working figure) | 1,272 | 146.4 | 439 | **1.32** | **3.07** |
| 512 (half the band occupied) | 3,144 | 361.8 | 1,086 | 3.26 | 7.60 |
| 1024 (band saturated) | 6,216 | 715.4 | 2,146 | 6.44 | 15.02 |

Uncompressed, before the Timescale compression policy. No compression ratio is claimed, because none
has been measured on this shape.

**The alarm this can trip.** `db_growth_warn_gb_per_day` is 2.0 (`config.py:551`). Solving
`3 x 115,088 x (72 + 6N) = 2.0e9` gives **N = 953**: at 953 or more in-band levels per column the
store alone trips the existing growth alarm. That is inside the band's own capacity of 1,025, so it
is reachable rather than theoretical, and it depends on exactly the quantity D7 admits is unmeasured.
**This is why C3's D7 harvest must land before A4 ships.**

### Read payload and tier selection

Rule: the smallest tier index `i` with `span_s / TIER_SECONDS[i] <= max_columns`; if none qualifies,
the largest tier.

| span | chosen tier | columns | payload at N=200 |
|---|---|---|---|
| 30 min | 0 (1 s) | 1,800 | 2.2 MB |
| 2 h | 1 (4 s) | 1,800 | 2.2 MB |
| 3 days | 4 (256 s) | 1,013 | 1.25 MB |
| 7 days | 4 (256 s) | 2,363 | 2.91 MB |

### The join gap is bounded in pixels, which is why A-D11 needs nothing else

The chosen tier `d` satisfies `span/d <= 2600`, so one column is at least `1600 / 2600 = 0.62 px` at
a 1,600 px plot. It is also the smallest qualifying tier, so the tier below it failed:
`span / (d/4) > 2600`, hence `span/d > 650`, hence one column is under `1600/650 = 2.46 px`. The
uncovered slice at the join is at most one column, so **the seam is always between 0.62 and 2.46
pixels wide, at every zoom, by construction**. No negotiation, no server state, no double-count.

## A. Steps

Red test committed alone first, then the code, for every behaviour change.

### A1. The pure column module (`high`, `opus-phase-reviewer`)

1. **Red, committed alone.** `tests/heatmap/test_column_codec.py`: pin every `BKH2` header field by
   literal offset with `struct.unpack_from`, magic exactly `b"BKH2"`, header length 32,
   `len(payload) == 6 * level_count`, and each flag bit at its assigned position. Create
   `src/booksmart/heatmap/column.py` with a stub `encode_bkh2()` returning a constructible but wrong
   buffer, so the assertions fail rather than the import.
   → verify: red for the stated reason, not a collection error.
   **Mutation:** shift one offset by 1, or flip one magic byte; the test fails.
2. **Red, committed alone.** `tests/heatmap/test_band.py`, against a stub `band_from_book`: a level
   exactly at `base_tick` gets offset 0; a level at `base_tick + 2*band_ticks` gets the last offset;
   **a level one tick outside the band is absent from the payload and increments `dropped`, and is
   NOT on the edge offset**; a 70,000-lot level clamps to 65,535 and sets SATURATED (D9); a book with
   no BBO and no levels yields `level_count == 0`; entries come out sorted ascending by offset; a
   tick carrying both a bid and an ask yields ONE entry with both sizes.
   → verify: red.
   **Mutations:** clamp instead of drop (test 3 fails); emit unsorted (test 6 fails); use a second
   saturation threshold (test 4 fails).
3. **Code.** `column.py`: `ColumnFrame` dataclass, `band_from_book(order_book, tick_size,
   band_ticks, flags)` reading `OrderBook.get_resting_levels()` (`order_book.py:293`, uncapped, which
   is why it and not `get_depth(n)` is the source), `encode_bkh2`, `decode_bkh2` for tests only. Pure:
   no I/O, no DB import.
   → verify: `PYTHONPATH=src python -m pytest tests/heatmap -q` green; ruff clean.

### A2. The tier accumulator (`high`, `opus-phase-reviewer`)

4. **Red, committed alone.** `tests/heatmap/test_tiers.py`: four identical T0 columns produce one T1
   column with the same sizes (mean of four equal values); a level present in 1 of 4 columns comes
   out at a quarter of its size, **not at full size** (this is the fixed-divisor guard and it is the
   one that matters); a bucket missing a source column still divides by 4; sixteen T0 columns
   produce exactly one T2 column equal to the mean of all sixteen (the composition guard); a partial
   bucket emits nothing.
   → verify: red.
   **Mutation:** divide by the count of present columns instead of 4; test 2 fails. Replace mean with
   max; tests 1 and 2 fail.
5. **Code.** `src/booksmart/heatmap/tiers.py`: `TIER_SECONDS = (1, 4, 16, 64, 256)`, `TIER_RATIO = 4`,
   and a `TierChain` that takes a T0 `ColumnFrame` and returns the list of frames whose buckets
   closed. `base_tick` for a coarse column is the base of its LAST source column, and offsets are
   re-referenced to it; `mid_tick` likewise. Flags OR together across the bucket, so a bucket
   containing one UNSEEDED column is flagged.
   → verify: green; ruff clean.

### A3. The migration (**`xhigh`, `opus-reviewer` - schema migration**)

6. **Red, committed alone.** `tests/test_migration_0035.py`, modelled on the existing
   `tests/test_migration_0013.py`: the table exists, is a hypertable, has the unique index
   `(instrument, tier, ts)`, has a compression policy and a 6-hour chunk interval.
   → verify: red, table absent.
7. **Code.** `alembic/versions/0035_heatmap_columns.py`, `down_revision = "0034"`. Do not tidy the
   chain; it accumulates by design. Create the table, `create_hypertable(..., chunk_time_interval =>
   INTERVAL '6 hours')`, the unique index, and `add_compression_policy` after 1 day with
   `segmentby (instrument, tier)`, `orderby ts DESC`, following the style already in
   `alembic/versions/0016_retention_honesty_compression.py`. Add `HeatmapColumnModel` to
   `core/models.py` beside `MbpSnapshotModel` (`:389`), matching its composite-primary-key style.
   Columns: `ts timestamptz`, `instrument text`, `tier smallint`, `base_tick int`, `mid_tick int`,
   `scale_ref int`, `flags smallint`, `dropped int`, `levels bytea`. No `tick_size` column; it is a
   product constant and belongs in the read envelope.
   → verify: `alembic upgrade head` then the A3 test green; `alembic downgrade -1` then
   `alembic upgrade head` again, still green.

### A4. Sampler, sink and wiring (**`xhigh`, `opus-reviewer` - live path + irreversible retention job**)

8. **Red, committed alone.** `tests/heatmap/test_sampler.py` against a fake clock and a fake writer:
   the sampler emits one T0 row per second and the tier rows when their buckets close; a stalled
   loop emits at the current bucket and does not backfill the skipped ones; `heatmap_store_enabled =
   False` emits nothing; an UNSEEDED book still emits a row, with `level_count == 0` and the flag
   set (A-D14); the row handed to the writer uses table key `"heatmap_columns"`.
   → verify: red.
   **Mutations:** backfill skipped buckets (test 2 fails); skip unseeded columns (test 4 fails);
   ignore the flag (test 3 fails).
9. **Red, committed alone.** `tests/test_retention_targets.py` (or the existing equivalent):
   `_retention_policy_targets` includes `("public", "heatmap_columns", settings.retention_heatmap_days)`.
   → verify: red.
   **Mutation:** point it at `retention_mbp_days`; the test fails.
10. **Code.** `src/booksmart/heatmap/sampler.py` (`ColumnSampler`, absolute-target clock per D22, so
    a slow tick does not drift), `src/booksmart/heatmap/sink.py` (`ColumnFrame` to a `BatchWriter`
    row). `_TABLES` entry in `recorder/batch_writer.py`, with `on_conflict_do_nothing` on
    `(instrument, tier, ts)` to match the other market tables. Three fields on `Settings`. The
    `_retention_policy_targets` row. `main.py`: hoist the `BatchWriter` construction per A-D13, and
    construct the sampler next to `order_book = OrderBook()` at `:1900`, started alongside the other
    background tasks.
    → verify: full suite `PYTHONPATH=src python -m pytest tests -q` and
    `python -m ruff check src scripts tests` green.
11. **Deploy, in this order and not any other.** Commit, then `alembic upgrade head`, then **confirm
    the table exists** with `docker compose --env-file .env.prod -p booksmart exec -T timescaledb
    psql -U booksmart -d booksmart -c "\d public.heatmap_columns"`, then rebuild the product image
    and `docker compose up -d`. The reverse order means every insert fails and nothing is stored,
    which is the migration-0028 hazard this repo has already hit once.
    → verify: success criterion 2, the five-tier ratio query, after one hour.

### A5. The read path (**`xhigh`, `opus-reviewer` - shared WebSocket message loop**)

12. **Red, committed alone.** `tests/heatmap/test_repository.py`: tier selection returns 0/1/4/4 for
    30 min / 2 h / 3 days / 7 days at the default budget; `max_columns` is clamped to [200, 4000];
    the query filters `ts <= t_join`; the reply never exceeds the budget.
    → verify: red.
    **Mutation:** pick the largest qualifying tier instead of the smallest; the 30-minute case fails.
13. **Red, committed alone.** `tests/websocket/test_heatmap_action.py`: an unauthenticated
    `get_heatmap_columns` gets `unauthorized`; a missing `instrument` gets a `BadRequestError` reply
    rather than an exception; a valid request returns `{tier, tier_seconds, tick_size, instrument,
    count, frames}` and the frames decode with `decode_bkh2`. Plus the D14 registry assertion, still
    passing: `HEAT_COLUMN` is in none of `_LATEST_ONLY_TYPES`, `_history_buffers`, `_HISTORY_TYPES`
    or `TOPIC_FILTER_BYPASS`.
    → verify: red on the action, green on the registry assertion.
    **Mutation:** register the type in `_history_buffers`; the registry assertion fails.
14. **Code.** `src/booksmart/heatmap/repository.py` with `fetch_columns(...)`, and the
    `get_heatmap_columns` branch in `_dispatch_history_action` (`server.py:1279`). Read `tick_size`
    from the product spec, not from a stored column.
    → verify: full suite green; ruff clean.
15. **Weekend acceptance (success criterion 4).** On a Saturday, with the tape shut, issue the same
    request twice a few hours apart and confirm the answer is stable and covers the preceding
    3 days.
    → verify: identical frame counts and identical newest `epoch_ms`.

### A6. Client decoder and the join rule (`high`, `opus-phase-reviewer`)

16. **Red, committed alone.** A vitest suite for the `BKH2` decoder: magic discrimination against a
    msgpack payload and against a `BKH1` frame (D15's check, extended); walking a concatenated
    multi-frame buffer; expanding a sparse frame into a zeroed dense scratch; and A-D11's join
    arithmetic, that the requested range ends at the oldest ring epoch and that no instant appears
    in both sources.
    → verify: red.
    **Mutation:** make the range inclusive of `t_join`; the no-double-count test fails.
17. **Code.** The decoder beside `frontend/src/services/ws/codec.ts` and the range helper. **No
    renderer**: A stops here, per the scope boundary above.
    → verify: `cd frontend && npm run test` and `npx tsc --noEmit` green, and
    `npm run check:no-legacy-client` still passes.

## A. Risks and escalation

- **`xhigh` required for A3, A4 and A5**, with `opus-reviewer`. A3 is a schema migration; A4 puts a
  new writer on the live event loop and registers a Timescale retention job, which drops chunks and
  is irreversible; A5 edits the shared WebSocket message loop. A1, A2 and A6 are pure or frontend and
  are `high` with `opus-phase-reviewer`.
- **Docker image rebuild required for A4 (product image), and the migration must be applied BEFORE
  the rebuild.** Step 11 states the order and the verification. No bridge rebuild. No `.env`
  requirement, but the snippet below exists if the operator wants the store off.
- **The band width is unmeasured and it is what the sizing turns on.** At N >= 953 in-band levels the
  store alone trips `db_growth_warn_gb_per_day`. C3's D7 harvest answers this on the real products
  and must land before A4 ships. If it comes back near 1,024, A4 pauses and the band, the base
  cadence or the retention window is re-decided before any code runs.
- **The RTH depth-rate multiplier is UNMEASURED** (§65.3 states this explicitly). Every figure in
  the sizing table is derived from an overnight ETH sample. The store's cost does not scale with the
  message rate, only with the level count, so this bites less here than it does elsewhere; but the
  level count itself may be higher in RTH and nothing has measured it.
- **A partial bucket is lost on restart**, up to 255 s at tier 4. That is a blank stripe, which is
  the failure mode §65.5 chose this design for. Recorded, not mitigated.
- **The `capture.py` scoping defect (§66.1) is untouched and must stay untouched.** The heatmap
  sampler reads the in-process `OrderBook` for the active instrument and subscribes to no NATS
  subject, so it cannot ingest a back month by the same route. Do not "fix" `capture.py` inside this
  work; it is an open operator decision (§66.4).
- **This plan does not build the renderer.** The weekend requirement is met only once the POC plan's
  Phase 3 is in. Stated at the top of Part A and repeated here so it cannot be read as delivered.

### `.env` snippet for the operator (never written from code)

```
# Heatmap column store (A). Default on; requires migration 0035 applied first.
HEATMAP_STORE_ENABLED=true
# Half-width of the stored band, in ticks. D7's 1024-row band is +/-512.
# Widening this needs NO migration: stored columns key on absolute ticks.
HEATMAP_BAND_TICKS=512
RETENTION_HEATMAP_DAYS=7
```

---

## Ordering across the two parts

1. C1, C2, C3 in order. C2 is a STOP gate.
2. C3's D7 harvest into `docs/heatmap-feasibility.md`, read before A4.
3. A1, A2 (pure, no deployment), A3, A4, A5, A6.

C must be shippable and verifiable before A starts because A samples the book: a column persisted
from an unseeded book is a picture of a book that was never there. A-D14 makes that visible rather
than silent, but visible-and-wrong for the first minutes of every restart is a much worse product
than correct, and C is what makes it correct.

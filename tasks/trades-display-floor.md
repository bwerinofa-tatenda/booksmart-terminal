# Trades display floor—separating the chart's drawing floor from the alert gate

**STATUS:** IMPLEMENTING. Operator gave the go. The backend is **done, green and pinned**:
eight mutants applied, eight killed. Only the frontend is left.

**LAST UPDATED:** 2026-08-25

**DONE:**
- `c896c728`—D383 allocated and the design call recorded in `docs/work-inventory.md`.
- `cb8de026`—ledger 3.24, the 3.14 correction and ledger 7.14 in
  `docs/market-dynamics-ledger.md`. Staged as three of the file's four working-tree
  hunks: the fourth is section 8.14 and belongs to the other session on this tree.
- `1ea09d94`—the stale `ES 100` print floor in `frontend/src/store/overlayFloors.ts:11`
  corrected to `ES 25` (D162 moved it and the docstring was never updated; the file's own
  comment predicts exactly this failure one paragraph above).
- `323eadab`—this spec.
- (this commit)—the §6 red state: `tests/websocket/test_history_trades.py` (9 arms), the
  registry scaffolding in `history_api.py` (`TradeModel` import, `_TRADE_SIDE_WIRE`,
  `normalize_trade_history`, the `DOMAINS` and `_WIRE_COLUMNS` entries), the
  `history.trades` line in `frontend/contract/ws_contract.json` and the `trades` fixture in
  `tests/websocket/test_frontend_contract.py`. Measured red: **5 failed, 66 passed**, and
  each of the five for its own reason rather than for `unknown_domain`—arms 1 and 2 `DID
  NOT RAISE`, arm 3 `[30, 4330, 45] == [30]`, arm 4 `[9, 10, 11] == [10, 11]`, arm 5
  `6 == 3`. Two touch points this spec had missed and which are now covered: the
  `ws_contract.json` parity gate at `test_frontend_contract.py:350`, and the aggressor-code
  translation (§6 arm 7).

- `74e11450`—the green half. `_trades_min_volume` (one definition of what counts as a
  floor, called by both the rejection and the SQL filter so they cannot disagree), the two
  `BadRequestError` raises in `get_history`, and the `volume >= floor` / `source == 'live'`
  pair appended to `filters` in `_load_rows`. **`tests/websocket` 286 passed, full suite
  6574 passed / 27 skipped, ruff clean.**
- (this commit)—**the mutation pass: eight applied, eight killed, each by the arm that had
  to be the one to die.** No code changed; the runner reverts through
  `git checkout -- <path>` and `git diff HEAD -- src` is empty afterwards.
  1. `since_required` deleted → arm 2.
  2. `min_volume_required` deleted → arm 1.
  3. floor weakened `>=` to `>` → arm 4, which is the arm sitting **on** the boundary.
  4. `source == "live"` deleted → arms 3 **and** 5, correctly, since arm 5 asserts the
     aggregate is absent from the completed group as well.
  5. the boundary re-fetch stripped of the two trades filters (`*filters[:-2]`) → arm 5,
     alone. This is the mutant worth keeping: it is the shape a future reader reaches for
     as a simplification, and arm 5 is the only thing in the suite that catches it.
  6. aggressor `2` mistranslated as `BUY` → arm 7.
  7. a `threshold` key added to the normalizer's output → arm 6.
  8. the registry pointed at the `bd` store instead of `pg` → arm 8.
  ⚠️ **Arms 6, 7, 8 and 9 were all GREEN in the red commit**, because the scaffolding that
  makes the other five fail for the right reason also satisfies them. That makes them the
  arms with the weakest evidence, which is why mutants 6 to 8 exist at all. **Arm 9 has no
  mutant and is not pinning anything trades-specific**: it asserts ascending order and the
  page byte budget, both of which live in `_load_rows` and `_apply_byte_budget` and are
  shared by every domain on this API, so any mutant strong enough to kill it kills a hundred
  other tests first. Recorded as a known-weak arm rather than dressed up with a mutant that
  would only be measuring someone else's guard.

**NEXT:** The frontend, red first as usual, in `frontend/`. Four edits and one of them is a
deletion of behaviour rather than an addition:
1. `'trades'` into `CONTRACT_HISTORY_DOMAINS` (`frontend/src/types/history.ts:44`). The
   type `ContractHistoryDomain` at `:46` derives from it, so nothing else needs a type.
2. Its own ring and its own hydrate pass, and **not** an entry in `OVERLAY_DOMAINS`
   (`overlays/hydrate.ts:54-68`). That registry is the merge path and this domain must not
   join it: §5 measured **0** shared `trade_id` between the two tables across 2,130 alerts,
   so there is no identity to dedup on, and the `(ts, price, volume, side)` fallback
   collides on **6.036 per cent** of ES prints. A merge would silently delete real fills.
3. When the layer is on, **suppress** the `large_trades` layer instead of merging it
   (DECIDED 6). The tape is a measured superset at exact `(instrument, ts, volume)`,
   **100.00 per cent** on all three products (§2.5), so suppression loses nothing.
4. The floor is `largeTradesGear.minPrintSize` (`store/overlaySettings.ts:57`, default `0`),
   which is the gear that today can only filter **up**. Sending it as `params.min_volume`
   is what turns it into a real floor and closes defect #144. A `0` must not be sent: the
   backend rejects it, and `isInertFloor` (`store/overlayFloors.ts:64`) already knows that
   `0` means "no opinion".

Verify with `npx vitest run` and `npx tsc -b`. ⛔ **Never `npm run build`**: `frontend/dist`
is bind-mounted into the live caddy container and served to the public TLS edge, and only
`deploy.ps1`'s `dist.next` indirection is allowed to write it.

✅ **The deploy hold on the peer session is RELEASED** as of `74e11450`, confirmed to them
explicitly rather than by their inference from the log. A bisect landing on `46e39027`
still finds a registered but unfiltered domain, which is the one state in this task that
must not be deployed; it is inert as long as no client asks for `domain:"trades"`, and step
1 above is the commit that makes one ask.

**DECIDED:** (do not re-litigate on resume)
1. `threshold_contracts` is not moved. GC 20 / ES 25 / NQ 15 stand. D380, re-confirmed.
2. New history domain `trades`, not a widening of `large_trades`.
3. `min_volume` **and** a bounded window are both **mandatory** request parameters.
4. Server-side `source = 'live'` filter, not optional, not a parameter.
5. The client does **not** merge `trades` into the `large_trades` ring. See §5—the two
   tables mint `trade_id` from two independent counters, so there is no shared identity.
6. When the `trades` layer is on, the `large_trades` layer is suppressed rather than
   deduped, because `trades` is a measured superset (§2.5).

**OPEN:**
- The page-boundary group re-fetch (`history_api.py:1403-1411`) is unbounded by design and
  `trades` is the highest-cardinality-per-timestamp domain on this API. §6 arm 5 covers it;
  the behaviour under a sweep has not been measured, only bounded by a test.
- `RING_CAP = 250` (`overlays/data.ts:120`) binds hard on ES at a low floor (§5.3). Whether
  the ring grows, the layer paginates, or ES simply shows a shorter window is a **product**
  decision and therefore the operator's, not mine. Nothing below assumes an answer.

---

## 1. What this is, and what it is not

The operator's motivation, in their words: *"it could be useful to visualise larger than
usual trades in the asian session"*. The chart currently draws a print only when it cleared
`large_trades.threshold_contracts`, and the frontend's own `minPrintSize` gear can only
filter **up** from there, never down (`overlayFloors.ts` documents this as defect #144).

The framing that decides the work: **one number gates a phone alert and a chart mark, and
only the phone was ever calibrated.** D162 set `threshold_contracts` by notional parity for
alert rate and AI context; D380 re-measured it and found it correct *for those jobs*. It was
never asked whether it is the right number to draw at, and it is not the same question.

This is **not** a re-opening of D380 and **not** a change to any alerting behaviour.

## 2. What was measured

All measurements on the ledger's own ASIA cut (22:00-07:00 UTC, session-day shifted +2 h)
and the profile's own price grid ($1.00 GC / 1.00 pt ES / 5 pts NQ), because using my own
cut and my own grid produced two wrong findings first (§7.3).

### 2.1 A lower floor buys structure, on the sessions the operator asked about

GC ASIA, the 10 sessions with >=90 % tape coverage:

| floor | marks / session | price bins / session | novel bins vs `>=20` |
|---|---|---|---|
| `>=20` (today) | 10.4 | 8.2 |—|
| `>=10` | 50.7 | 26.4 | 18.2 |

### 2.2 Control—are the extra marks just the volume profile redrawn?

Share of top-5 size bins that are also top-5 by total volume, 30 days:

| product | at `>=10` | at `>=20` | cost of the lower floor |
|---|---|---|---|
| ES | 50.0 % | 43.2 % | 6.8 pts |
| GC | 35.8 % | 29.0 % | 6.8 pts |
| NQ | 33.3 % | 27.1 % | 6.2 pts |

The majority is novel at **both** floors, and the cost of dropping the floor is a consistent
6-7 points on all three. So the added marks are the same *kind* of information, not a
dilution into volume. This is the control that decides the case.

### 2.3 Control—is 20 a boundary the data actually has?

GC correlation between size-filtered marks and total volume, by floor:

| floor | `>=5` | `>=10` | `>=15` | `>=20` | `>=30` |
|---|---|---|---|---|---|
| r | 0.666 | 0.473 | 0.357 | 0.298 | 0.186 |

Smooth, monotone, **no break at 20**. Per-lot marginal decay halves by 10-15 lots and is
flat after. 20 is a calibration choice, not a discovered edge—which is exactly why it can
be right for alerting and wrong for drawing at the same time.

### 2.4 `backfill_vp` must be excluded from a display surface

Ledger 3.24. `backfill_vp` is 5.06 % of rows but dominates the far tail:

| tail | synthetic share |
|---|---|
| `>=10` | 74.0 % |
| `>=20` | 84.1 % |
| `>=50` | 94.5 % |
| `>=200` | 97.5 % |

Maximum 4,330 lots against live's 1,500. Those rows are **minute aggregates**
(`orchestrator.py:1257`, `trade_id = "vp:{minute}:{price}:B"`), and an aggregate drawn as a
print is a lie to the trader. The seeder (`seeder.py:38 _TRADE_SOURCES`) and the coverage
orchestrator (`orchestrator.py:735-743`) include them and are **right** to, because their
question is coverage. Only the display surface must exclude them.

### 2.5 `trades` is a superset of `large_trade_alerts`—measured, not assumed

Prediction before running: given the "permanent RTH holes" finding, meaningfully less than
100 %. **Measured: 100.00 % on all three products.**

| instrument | alerts (7 d) | tape row at same ts and volume | pct |
|---|---|---|---|
| ESU6 | 1,272 | 1,272 | 100.00 |
| GCZ6 | 194 | 194 | 100.00 |
| NQU6 | 664 | 664 | 100.00 |

The holes are real and are not contradicted: they are minutes where the capture process was
down, and the alert path lives in that same process (both ids are minted at
`recorder/capture.py:365`), so both go dark together. **Stated plainly so nobody expects
otherwise: the chart at a lower floor is dark in exactly the same minutes it is dark today.
Lowering the floor neither fixes coverage nor worsens it.**

### 2.6 Cost

| query | latency |
|---|---|
| unbounded `min_volume` scan | 1,433 ms |
| bounded to 36 h, GC | 52.8 ms |
| bounded to 36 h, ES | 95.9 ms |

This is why the window is a **mandatory** parameter rather than a default.
`options_strikes` (`history_api.py:1079-1080`) is the precedent for a domain that requires
one.

## 3. Rejected alternatives

**Option B—lower `threshold_contracts`.** One line, and it moves four consumers at once:
the Telegram alert rate, the large-trade block the AI specialists read, the
`large_trade_alerts` table and therefore every historical study keyed on it, and the
alert-derived signal inputs. Changing an alerting product to fix a drawing problem.

**Option A—client-side filter on the live stream.** Right shape, wrong surface, and it
fails on its own terms: the live stream carries only what already cleared the threshold, so
a client-side floor can filter **up** and never down. The stated use case is reviewing last
night's Asian session, which is a history surface a live-only path cannot serve at all.

## 4. Backend change

`src/booksmart/websocket/history_api.py`, about 20 lines. No migration, no config, no
new model—`TradeModel` (`core/models.py:470-480`) already exists and `public.trades` is
already a hypertable with `ix_trades_instrument_ts (instrument, ts DESC)`.

1. **`normalize_trade_history(row)`**—mirror `normalize_large_trade_history`
   (`:304-314`) minus the field that does not exist here:
   ```python
   return {
       "ts": _iso(row.ts), "instrument": row.instrument, "price": _f(row.price),
       "volume": _i(row.volume), "side": row.side, "trade_id": row.trade_id,
   }
   ```
   **No `threshold` key.** There is no threshold on a `trades` row; the floor is the
   request parameter. Emitting `min_volume` under the name `threshold` would feed
   `overlayFloors.observe` a number that is not a backend floor, which is the precise
   defect that store exists to prevent.

2. **`DOMAINS["trades"]`**—`_DomainSpec(TradeModel, "ts", "pg", normalize_trade_history,
   cap=MAX_LIMIT)`. Default keying (`futures` / `instrument`) is correct: `public.trades`
   holds bare roots (`GCZ6`), the same format `large_trade_alerts` uses, so `_resolve_key`
   needs no change. Verified, not assumed—`instrument = 'GCZ6:COMEX'` returns zero rows.

3. **Two filter lines in `_load_rows`**, in the same per-domain `params` block that already
   carries the `delta`, `coverage` and `signal_attempts` branches (`:1369-1384`). No
   dedicated loader:
   ```python
   if domain_name == "trades":
       filters.append(model.source == "live")
       filters.append(model.volume >= min_volume)   # required; reject if absent
   ```
   Reject the request when `min_volume` is missing or `since` is absent, rather than
   defaulting either. A defaulted floor silently answers a different question than the one
   asked, and a defaulted window is the 1,433 ms scan.

4. **`_WIRE_COLUMNS["trades"]`**—`("ts", "instrument", "price", "volume", "side",
   "trade_id")`. The row is only 8 columns wide so the saving is small, but the projection
   is what `tests/websocket/test_history_specialists.py` guards, and being absent from it
   is the kind of inconsistency that reads as an oversight later.

## 5. Frontend change

### 5.1 The dedup finding, and it changes the shape

**`large_trade_alerts.trade_id` and `trades.trade_id` are minted by two independent
counters and never match.** Measured over 7 days, 2,130 alerts, all three products:

| instrument | alerts | blank id | exact id match | same ts, id differs |
|---|---|---|---|---|
| ESU6 | 1,272 | 0 | **0** | 1,272 |
| GCZ6 | 194 | 0 | **0** | 194 |
| NQU6 | 664 | 0 | **0** | 664 |

Both have the identical shape `{symbol}:{epoch}:{seq}` from `recorder/capture.py:365`, and
the sequence offset is a constant ~221,085—the count one instance had already reached when
the other started. **That offset is an accident of process start order and is not stable
across a restart. Nothing may be built on it.**

The consequence: `applyLargeTrades` dedups on `a.tradeId === b.tradeId`
(`overlays/hydrate.ts:158`), so merging `trades` rows into `data.largeTrades` would render
every above-threshold print **twice**.

The obvious repair—dedup on `(ts, price, volume, side)`—was measured and rejected:

| instrument | rows `>=10` (7 d) | sharing that identity | pct | worst group |
|---|---|---|---|---|
| ESU6 | 10,917 | 659 | **6.036 %** | 5 |
| GCZ6 | 753 | 4 | 0.531 % | 2 |
| NQU6 | 1,551 | 24 | 1.547 % | 2 |

On ES, 6 % of drawable prints share that tuple with a genuinely different print. Deduping on
it would silently delete real prints, and it would do so hardest in the busiest moments,
which are the ones worth drawing.

### 5.2 So: separate layer, no dedup

`trades` gets its own ring and its own draw pass. When the layer is active the
`large_trades` layer is suppressed, because `trades` at floor F is a strict superset of
`large_trades` whenever `F <= threshold_contracts` (§2.5 measures the superset). One source
on screen at a time, no identity invented, no dedup needed.

### 5.3 Touch points, all verified

| file | change |
|---|---|
| `types/history.ts:28-44` | add `'trades'` to `CONTRACT_HISTORY_DOMAINS`. `HistoryRequest` already carries `since` and `params`, so no other type change. |
| `overlays/hydrate.ts:54-68` | **not** a ninth entry in `OVERLAY_DOMAINS`—that list is fetched unconditionally at a fixed per-domain limit on every hydrate. `trades` is conditional on the gear and far larger, so it needs its own fetch. |
| `overlays/data.ts:120` | `RING_CAP = 250`. Binding on ES: NY alone runs ~1,391 prints/day at `>=10`, so the ring holds a fraction of a session. GC (~136/day across all three sessions) and NQ fit. See OPEN. |
| `store/overlaySettings.ts:135` | `largeTradesGear.minPrintSize` already exists, defaults to `0` (the OFF sentinel), and is already validated non-negative at `:230`. Reuse it as the floor; no new setting. |
| `store/overlayFloors.ts:64` | `isInertFloor` stops applying to `largeTrades` once the floor can go below the backend threshold. Its `cobBlock` use is unaffected. This is the #144 defect closing, not new machinery. |

## 6. Red-first test plan

Each arm is a committed failing test before the code that passes it, per the project rule
that the red state must exist in git history. Mutation per `pin-the-defect` after each.

| # | arm | what it pins | mutation that must kill it |
|---|---|---|---|
| 1 | `min_volume` absent -> request rejected | the floor is never defaulted | make it default to `threshold_contracts` |
| 2 | `since` absent -> request rejected | the window is never unbounded | drop the check; the 1,433 ms scan returns |
| 3 | a `backfill_vp` row at 4,330 lots is **not** returned | the display excludes synthetic aggregates | remove the `source` filter |
| 4 | `min_volume=10` returns a 10-lot row and excludes a 9-lot row | the boundary is `>=`, not `>` | flip to `>` |
| 5 | a page boundary with N rows sharing one exact `ts` returns all N | the unbounded group re-fetch survives the highest-cardinality domain | cap the re-fetch |
| 6 | the normalizer emits no `threshold` key | `overlayFloors` is never fed a non-floor | add `"threshold": min_volume` |

Arm 4 is the one §5's own lesson demands: a threshold asserted only away from its boundary
does not pin where the boundary is (memory: *a statistic asserted only at saturation*). One
arm sits **on** the boundary for that reason.

Frontend: `overlays/hydrate.test.ts` arm that a `trades` batch and a `large_trades` batch
covering the same print render **once**, via suppression rather than dedup—which fails if
anyone later reintroduces the merge.

## 7. Risks and what is not measured

1. **The page-boundary re-fetch.** Bounded by a test (arm 5), not by a measurement of real
   sweep behaviour. Carried in OPEN.
2. **`RING_CAP` on ES.** A product decision, carried in OPEN. Nothing in this spec assumes
   an answer.
3. **My own probe was the defect twice**, both corrected in the ledger rather than only
   here, and both would have been prevented by reading the ledger section that owns the
   definition first:
   - the session cut was 00:00-09:00 UTC instead of 22:00-07:00 with the +2 h day shift,
     which put two London hours inside Asia and manufactured an "11.7x time clustering"
     that is really **2.1x**;
   - the NQ price grid was 1 point instead of the profile's **5**, which manufactured a
     cross-product difference that does not exist (243 bins -> **50**, 24.5 % -> **33.3 %**
     overlap, r 0.335 -> **0.458**).

## 8. Explicitly out of scope

- Any change to `threshold_contracts`, to the Telegram alert path, to the AI large-trade
  context, or to `large_trade_alerts`.
- Any change to the live WebSocket stream. This is a history domain only.
- Reconciling the two `trade_id` counters. They are pre-existing and nothing here depends on
  them matching; §5.2 routes around them rather than changing them.
- The `public.trades` RTH coverage holes. Real, known, and untouched by this work (§2.5).

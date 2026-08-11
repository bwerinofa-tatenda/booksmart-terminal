# Bridge / Options / Storage Improvement Plan

_Final deliverable of the three-model cross-examined improvement council (Fable 5 + Opus 4.8 + GPT-5.5)._
_Scopes: C# Rithmic bridge · options internals · infra/storage. This audit feeds the **booksmart-data** build sprint._
_Findings passed cross-family reconciliation and adversarial cross-examination. This is the write-up, not a re-audit._

---

## 1. Executive Summary

The council carried **52 unique findings** across the three scopes through reconciliation and adversarial cross-examination. **The cull: 52 unique → 52 survived, 0 refuted.** Nothing was downgraded to UNVERIFIED; the "Considered and refuted" section (§6) holds the family-internal culls that never reached the shared channel, and is empty of promoted-then-refuted items.

**Verification provenance.** 22 findings are **CORROBORATED** — raised independently by ≥2 of the three families, so corroboration *is* the verification. The remaining 30 are singletons, each **CONFIRMED** by a second family at the code level:
- **15 of 30 GPT-5.5-verified cross-vendor** — Fable/Opus-raised, confirmed by GPT-5.5 (read-only codex) reading the actual code. This is the strongest provenance in the set.
- **7 of 30 Opus-verified cross-vendor** — GPT-5.5-raised, confirmed by Opus 4.8.
- **8 of 30 via the Opus-4.8 fallback reviewer** (GPT-5.5 hit quota mid-run): 4 are cross-family (Fable-raised → Opus-confirmed); **4 are same-family Opus-on-Opus** (`subscription-hashsets-unlocked`, `websocket-dispose-race`, `bbo-retention-oversized`, `backfill-vs-compression-overlap`) — the softest provenance in the report, each a precise code-level defect but worth a cross-family glance before build.

**Per-scope health:**

- **C# bridge — 14 findings (7 high, 6 medium, 1 low; no critical).** Audited statically (no .NET SDK on host; Docker deliberately not started while prod is down). The bridge is not broken, but it carries a cluster of **silent-loss / silent-outage** classes on exactly the paths it exists to harden: reconnect wipes commanded subscriptions and reverts to boot config; two persistent connections have no handshake timeout and no read-side watchdog; MBO batches drop all but element [0]; the tick-fallback pollutes `minute_bars`; NATS publishes are unbounded fire-and-forget; `rp_code` success is tested by substring `Contains("0")`; and the single hardcoded gateway has retry-only reconnect (the recorded 14h ZA outage class). Several are the *same* failure family the post-incident fixes only made *detectable*, not *recoverable*.

- **Options internals — 19 findings (5 high, 10 medium, 4 low).** The computation core is clean — Black-76 greeks, the GEX quadratic, and every divide-by-zero guard were adversarially cleared. The failure surface is **feed-state hygiene and persistence**: a stale hardcoded spot fallback (GC=3400) drives GEX off spot² with no provenance; the quote cache never resets session volume or evicts expired strikes; the recalibration band uses a legacy percent knob while subscription uses an absolute dollar band (recurring ATM hole in trending gold); discovery searches the wrong monthly roots around rolls; the UOA VOLUME_SPIKE has no latch and floods; and OI never reaches the detector so a designed dimension is inert. Many are **dormant-until-condition** (roll day, restart window, OIC provider path).

- **Infra / storage — 19 findings (1 critical, 4 high, 8 medium, 6 low).** Sound foundation with one architectural verdict and one critical data-integrity defect. **`coverage-ledger-not-coupled-to-committed-writes` is the single highest-priority finding** in the entire audit: `data_coverage` — the sole input to gap detection and the nightly backfill audit — is advanced independently of durable writes, so dropped rows get sealed as "covered" (permanent silent holes in the master archive) and a dropped coverage-INSERT orphans a live window as a false gap. The headline architectural conclusion is the **engine verdict** (§3): retire SQLite `options.db`, land booksmart-data as a Postgres `booksmart_data` schema in the existing Timescale instance — a **3-family (Fable + Opus + GPT-5.5) unanimous** verdict that **confirms** the user's prior. The near-full disk is a public-schema retention problem (the `delta_metrics` firehose), not a booksmart-data problem.

**Finding counts by tier × severity:**

| Tier | critical | high | medium | low | total |
|---|---|---|---|---|---|
| **CORROBORATED** (≥2 families) | 1 | 11 | 9 | 1 | **22** |
| **CONFIRMED** (singleton, 2nd-family verified) | 0 | 5 | 15 | 10 | **30** |
| **UNVERIFIED** | 0 | 0 | 0 | 0 | **0** |
| **REFUTED** | — | — | — | — | **0** |
| **Total** | **1** | **16** | **24** | **11** | **52** |

**Flags:** 12 findings **add capability** (need downstream consumption wiring — §5); 13 findings **propose a decision change** (need approval — §4). The migration/cutover carries **12 approval-gated data-disposal items (AG-1…AG-12)** — §3.5.

**Single highest-priority finding:** `coverage-ledger-not-coupled-to-committed-writes` (critical, storage, 3-family corroborated) — fix before or with the booksmart-data cutover, because every downstream integrity guarantee (gap repair, replay-seeding, calibration, audit) rests on `data_coverage` being true.

---

## 2. Verified Findings

Ordered by tier (CORROBORATED → CONFIRMED → UNVERIFIED), and within each tier by severity (critical > high > medium > low) then scope (bridge → options → storage). Each finding carries its `adds_capability` / `proposes_decision_change` flags inline; those are actioned in §5 and §4 respectively.

### 2a. CORROBORATED — raised independently by ≥2 families (22)

Corroboration is the verification: each was surfaced by two or three families working independently, then merged. Verifier column = `n/a` in the adjudication map because independent co-discovery is itself the cross-check.

---

#### `coverage-ledger-not-coupled-to-committed-writes` — data_coverage is advanced independently of durable writes
**critical · storage · CORROBORATED** · `adds_capability` · **[HIGHEST PRIORITY]**
**Location:** `recorder/capture.py:117-181` (coverage `record()` called unconditionally after `batch_writer.add()`); `recorder/batch_writer.py:93-103` (`add()` silently drops the row at `queue_max_rows=50000`) and `:146-167` (`flush_once` drops the whole drained batch on DB error, only bumping `write_errors`) and `:235-255` (blind UPDATE-by-id); `recorder/coverage.py:33-94` (negative-id INSERT + 30s end_ts extension).
**Problem:** `CoverageTracker.record()` is called unconditionally right after `batch_writer.add()`, but the write path can silently discard the very rows coverage claims. Two inverse failures: **(1)** during a Postgres outage or sustained overflow, rows are lost while the in-memory interval keeps extending, and the next 30s `data_coverage_update` seals the lost window as `source='live'` covered; **(2)** if the interval's own INSERT batch is dropped, every later UPDATE-by-id matches zero rows silently, so a live-captured window never lands and reads as an unfillable gap. Trades have no row-presence cross-check, so (2) also lets `fill()` write VP-synthetic trades over live rows.
**Impact:** `data_coverage` is the sole input to `compute_gaps()`, which the backfill machinery and the nightly 02:00 UTC audit trust. Failure (1) leaves silent permanent holes in the master trades/BBO archive that warm-seeds Delta/CVD/VP/SVI/absorption after every restart — replay, calibration and audits then run on invisibly incomplete data; failure (2) causes needless backfill or false "unfillable gap" alerts. The 2026-06-15 DB-stuck deploy and slow-consumer incidents are this exact class.
**Fix:** Couple coverage to committed writes. Have `BatchWriter.add` report accepted/rejected and expose a per-table drop / flush-failure signal; on any drop or flush failure for a raw-capture table, force-close and stop extending the open interval, reopening only after a row is again committed. Prefer deriving coverage from the committed batch's min/max timestamps (or write rows+coverage atomically per batch). On write failure, preserve the gap, raise an operational alert, optionally record explicit `ingest_loss` rows. Add tests both directions.
**Sources:** FABLE + OPUS + GPT · **Verify:** raised independently by all three families.

---

#### `mbo-batch-drop` — HandleMbo forwards only element [0] of batched DepthByOrder frames
**high · bridge · CORROBORATED**
**Location:** `services/rithmic-bridge/src/Rithmic/MessageRouter.cs:285-308` (HandleMbo); proto `src/Proto/depth_by_order.proto:27-35` (parallel RepeatedFields update_type/transaction_type/depth_price/depth_size/exchange_order_id).
**Problem:** DepthByOrder (template 160) carries PARALLEL repeated fields — one frame can coalesce N order-book updates, and Rithmic's own samples iterate the arrays. HandleMbo reads index [0] only ("take first element"), builds ONE NormalizedTick, silently discards 1..N-1. Batching density is highest exactly when the tape is busiest. HandleMbp (`:216-261`) already loops all depth levels — inconsistent within the same file. The Python consumer processes one order event per NATS message and cannot detect the loss: a dropped DELETE leaves a phantom resting order forever; a dropped NEW hides real liquidity.
**Impact:** The MBO-reconstructed book feeds the liquidity heatmap, stacking/pulling markers, key levels, absorption-at-levels and COB context — core signal dimensions. Loss is partially masked by periodic MBP full-replaces (template 156) but between snapshots the by-order granularity drifts and corrupts.
**Fix:** Loop `i` over the repeated-field count (bounds-guard to `min(counts)`), publish one NormalizedTick per element in order, exactly as HandleMbp does. Add a `mbo_batched_elements` metric so the first soak quantifies the drop. ~15 lines, no wire-format change for the single-element case.
**Sources:** FABLE + OPUS · **Verify:** raised independently by FABLE + OPUS.

---

#### `reconnect-loses-commanded-subscriptions` — Rithmic reconnect wipes runtime subscriptions, reverts to boot-time env config
**high · bridge · CORROBORATED**
**Location:** `RithmicConnection.cs:76-97` (ClearAll + resubscribe `config.Instruments` only, L77/L83); `SubscriptionManager.cs:233-238` (ClearAll); `CommandListener.cs:111` (subscribe/roll mutate only transient active sets); Python heal gap `feeds/nats_feed.py:784-807`.
**Problem:** Every Rithmic reconnect calls `_subscriptions.ClearAll()` then re-subscribes ONLY `_config.Instruments` (env `RITHMIC_INSTRUMENTS`) plus front-month pairs and by-underlying chains. Any futures/MBO subscription added at runtime via `rithmic.command` — most importantly the post-roll front-month contract — updates only the transient active sets that ClearAll deletes; there is no desired-futures registry like the by-underlying options one. The asymmetry is stark: `_byUnderlyingSubs` deliberately survives ClearAll and LiveBarClient re-subscribes its tracked set, but primary tick/depth reset to boot config. Python only heals on a bridge PROCESS restart, not a Rithmic-session reconnect (invisible between 5s status samples; reconnects counter is always 0). Concrete window: after Rithmic rolls GC and before someone hand-edits `.env.prod` (currently GCQ6, ~2-monthly), any heartbeat timeout / forced logout / blip reverts to the stale contract and the feed goes silent with no auto-recovery.
**Impact:** Eliminates a silent full-feed outage class on the primary instrument (ticks, MBO, MBP all stop; indicators starve; only the stale banner fires) — exactly the class this bridge exists to eliminate — and removes the manual `.env`-per-roll single point of failure.
**Fix:** Split futures subscriptions into DESIRED state and connection-local SENT state, mirroring the by-underlying design; CommandListener mutates the desired registry; reconnect clears only sent state and re-applies desired futures/MBO/rolled symbols after login. Snapshot intent under a lock. Add subscribe/unsubscribe/roll/ClearAll + reconnect-resubscribe tests. ~15 lines. (The unlocked-HashSet race FABLE noted here is tracked separately as `subscription-hashsets-unlocked`.)
**Sources:** FABLE + GPT · **Verify:** raised independently by FABLE + GPT.

---

#### `single-gateway-no-failover` — single hardcoded gateway, retry-only reconnect, no failover
**high · bridge · CORROBORATED** · `adds_capability` · `proposes_decision_change`
**Location:** `Configuration/RithmicConfig.cs:8,32,104` (single gateway host); `ReconnectionPolicy.cs:30-45` (60s-capped backoff, same endpoint forever); `RithmicConnection.cs:116`.
**Problem:** `RITHMIC_GATEWAY` is a single hostname (default `rprotocol-za.rithmic.com`); RunAsync retries that one host forever with 60s-capped backoff. No ordered gateway list, cooldown, failure classification, or rotation status. The 2026-06-09/10 incident — the ZA gateway refusing TLS for ~14h — is exactly this class; the post-incident fixes improved *detection*, not *recovery*. Rithmic operates multiple regional R|Protocol gateways serving the same system, so the outage was survivable with connection-level failover. All three clients share the single-gateway config.
**Impact:** Caps the recorded worst bridge outage class from "as long as the regional gateway is down" (14h of lost session data, missed signals over a full down-leg) to a couple of reconnect cycles (~minutes).
**Fix:** Accept an ordered `RITHMIC_GATEWAYS` list; on N consecutive connect/TLS/transport failures (e.g. 3) rotate to the next with a per-gateway cooldown, keeping AUTH/rp_code failures non-rotating; reset to preferred on next clean session or daily. Keep per-gateway backoff. Publish `current_gateway`, `failed_gateway_count`, `last_gateway_error` in `rithmic.status`. **Verify alternate gateway hostnames with Rithmic before enabling.**
**Sources:** FABLE + GPT · **Verify:** raised independently by FABLE + GPT.

---

#### `connect-auth-handshake-no-timeout` — no timeout on either persistent connection's connect/auth handshake; login-response stall masks as STREAMING
**high · bridge · CORROBORATED**
**Location:** `RithmicConnection.cs:123-171` (ConnectAsync; sysinfo receive L140, login read L152 use ONLY the app-shutdown token); `LiveBarClient.cs:104-116` (login read L108); `Program.cs:104,117` (metrics loop reports STREAMING off raw `_ws`); `docker-compose.yml:53-61` (no bridge healthcheck); correct pattern already at `HistoryPlantClient.cs:80-82`.
**Problem:** The handshake awaits `ws.ConnectAsync`, the sysinfo receive and the login read with no per-attempt timeout. The reconnect loop self-heals connection *errors* (exceptions bubble) but a *stall* produces no exception: if Rithmic completes TCP+TLS+WS upgrade but never sends template-11, the read blocks indefinitely. HeartbeatManager (the only watchdog) starts only AFTER login, so nothing bounds the pre-login phase. Worse for the login-response variant: `_ws` is already open → `IsConnected==true` → the metrics loop publishes `state=STREAMING`, `monitoring/service.py:361-362` computes `bridge.connected=1.0`, and the "Rithmic bridge unreachable" CRITICAL threshold never fires; only the softer staleness banner does. No container healthcheck, and `restart: unless-stopped` only helps if the process EXITS. `HistoryPlantClient` already wraps its whole connect→login→replay in a `timeoutCts` — the correct pattern exists in-repo but was not applied to the two persistent logins.
**Impact:** A single handshake stall silently kills all live futures+options data with no reconnect, no alert (login-response variant reports healthy), and no Docker restart — the "indicators don't restart" class from the 14h ZA incident, now un-alarmed. The fix converts it to a bounded ~15-30s failure into the existing tested backoff path.
**Fix:** Wrap the sysinfo+login handshake in both RithmicConnection and LiveBarClient in a linked CTS with `CancelAfter(~15-30s)`, mirroring HistoryPlantClient; on timeout throw so RunAsync reconnects. Independently, do not report STREAMING until login succeeds (post-auth flag, not raw `_ws.State`), and add the promised compose healthcheck.
**Sources:** FABLE + OPUS · **Verify:** raised independently by FABLE + OPUS.

---

#### `dual-history-plant-uncoordinated` — two concurrent HISTORY_PLANT logins bypass the serialization gate, contradicting the code's own "one session per login" comment
**high · bridge · CORROBORATED** · `proposes_decision_change`
**Location:** `HistoryPlantClient.cs:35-37` (static `_historyPlantGate` SemaphoreSlim(1,1) + comment); `LiveBarClient.cs:19, 98-121` (persistent HISTORY_PLANT RunAsync), `:426` (InfraType.HistoryPlant); `Program.cs:78-97` (starts LiveBarClient by default); `RithmicConfig.cs:22` (BRIDGE_LIVE_BARS).
**Problem:** `HistoryPlantClient.cs:36` states "Rithmic permits only ONE HISTORY_PLANT session per login" and serializes one-shot replays process-wide via a private static semaphore. But LiveBarClient opens a SECOND, PERSISTENT HISTORY_PLANT login on the same credentials (never releasing) that does not touch that gate, enabled by default (`BRIDGE_LIVE_BARS` defaults true; not set in `.env.prod`). So every periodic backfill opens a 2nd concurrent session. If the one-session rule is real, they contend: the replay login is denied (rp_code 13 → coverage gap unfilled) or LiveBarClient is force-logged-out (live-bar reconnect churn). Neither client treats rp_code 13 as retryable-distinct. The wrong comment is itself a hazard: a maintainer who "knows" only one session is allowed might serialize LiveBarClient through the same gate — which a persistent holder would deadlock. Backfills verifiably succeed alongside live bars (2026-06-15), so the true limit is ≥2 and the rp_code-13 fix was calibrated empirically, not from an understood budget.
**Impact:** Backfill replays can silently fail (coverage gaps never healed) and/or the live 1-minute bar stream reconnect-thrashes during every periodic backfill — intermittent, hard-to-diagnose loss on both bar paths, plus rp_code-13 log noise.
**Fix:** (1) Confirm the real concurrent HISTORY_PLANT budget with Rithmic and rewrite/delete the misleading comment with the true number. (2) Make HISTORY_PLANT ownership single-path (share one connection/gate across the two clients, OR separate creds for live bars, OR default `BRIDGE_LIVE_BARS` off until proven). (3) Detect rp_code 13 specifically in all HISTORY_PLANT login paths and retry with dedicated backoff+jitter, published as structured status so Python distinguishes capacity from entitlement.
**Sources:** FABLE + OPUS + GPT · **Verify:** raised independently by all three families.

---

#### `options-sqlite-retention-dead` — options retention exists but is never invoked, and its parent-delete would orphan strike rows (FK cascade off)
**high · options · CORROBORATED** · `proposes_decision_change`
**Location:** `options/repository.py:379-411` (`purge_old_data`, zero callers across src/scripts/tests); `core/database.py:117-128` (`_set_sqlite_pragmas` never enables `PRAGMA foreign_keys`); tables `options/models.py:22-97`.
**Problem:** `purge_old_data(days=30)` is the only cleanup for the SQLite options store and has ZERO callers (grep-verified); no scheduler wires it. `insert_snapshot_with_strikes` writes ~1 snapshot row + ~200-300 strike rows every full run (30-min cadence) → ~9-10k `options_strike_data` rows/day, unbounded. Postgres retention is reconciled from settings; the SQLite side has nothing. Latent second bug for when it IS wired: `purge_old_data` does a bulk `delete(OptionsSnapshotModel)` that bypasses ORM cascade and depends on FK `ON DELETE CASCADE`, but SQLite defaults `foreign_keys` OFF per connection and it is never enabled → parent deletes silently orphan every strike row (the file's largest table).
**Impact:** Unbounded growth of the exact SQLite file (`options.db`) that crash-looped prod when a reader lock was held, on a disk at ~98% full — raising lock-contention, backup and disk-exhaustion risk. The booksmart-data cutover must design options snapshot/strike retention explicitly, not inherit months of unread strike rows.
**Fix:** Wire a daily purge (alongside `record_uoa_daily_volumes`) with a settings-driven horizon, and either add `PRAGMA foreign_keys=ON` or delete strike rows explicitly by `snapshot_id` in the same transaction. Fold options retention into the booksmart-data policy; every strike row gets a defined lifetime. (Near-duplicate of the storage-scoped `options-sqlite-unbounded-no-purge`.)
**Sources:** FABLE + OPUS · **Verify:** raised independently by FABLE + OPUS.

---

#### `uoa-volume-spike-storm` — VOLUME_SPIKE has no per-symbol latch; it re-fires on every print after the ADV threshold, flooding uoa_events and Telegram (EXTREME bypasses rate limiting)
**high · options · CORROBORATED**
**Location:** `options/uoa/detector.py:244-248,252-310` (process_trade → check_volume_spike; monotonic session_volume/adv, no latch); persisted `main.py:1061-1064`; EXTREME exempt from provider limit `options/uoa/signal_provider.py:184-208`.
**Problem:** On the live path `process_trade()` calls `check_volume_spike()` for every print; it compares monotonic `session_volume/adv` against `low_multiplier` with no latch/dedup/cooldown. `session_volume` resets only at EOD, so once a strike's cumulative volume crosses ~2× ADV, every subsequent non-block/non-short-dated print returns a fresh UOAEvent for the rest of the session. Each is published and written to the `uoa_events` hypertable (no upstream dedup); EXTREME additionally bypasses the provider rate limit entirely (`extreme_cooldown_sec=0`). `detector._events` also grows unbounded intraday.
**Impact:** Reproduced: 200 prints on one below-block-floor strike produced 184 UOAEvents, 34 EXTREME → 34 consecutive un-rate-limited Telegram alerts. Across all active strikes this is thousands-to-tens-of-thousands of near-duplicate rows/day (disk ~98% full) that drown the one informative moment a strike first went unusual, flood Telegram past target, evict diverse UOA from the top-10 AI context, and make threshold calibration from persisted counts unreliable.
**Fix:** Latch in the detector: track last-emitted severity tier per symbol in SymbolState, emit a VOLUME_SPIKE only when the tier increases (LOW→MEDIUM→HIGH→EXTREME) or on an ADV-multiple / incremental-volume boundary (+0.5× ADV); clear in `reset_session()`. ~4 events/symbol/session. The provider rate limit alone cannot fix it (persistence subscribes to the raw UOAEvent and EXTREME is exempt); optionally give EXTREME a short provider cooldown as defense in depth.
**Sources:** FABLE + OPUS + GPT · **Verify:** raised independently by all three families.

---

#### `backfill-type-blind-fill` — fill() discards gap data_type; repairs minute-bar gaps by also writing backfill_vp synthetic trades over live trades
**high · storage · CORROBORATED**
**Location:** `backfill/orchestrator.py:111,156-179` (`fill()` merges typed gaps into untyped windows via `_merge_intervals`), `:230-336` (`_fill_chunk` always fetches minute bars AND VP bars and writes both), `:470-500` (`_insert_backfill_coverage` inserts BOTH types); `tests/test_backfill_orchestrator.py` (no type-asymmetric case).
**Problem:** `compute_gaps()` yields typed gaps (minute_bar vs trade), but `fill()` merges them into untyped windows and every chunk then fetches both minute bars and VP bars, writes `minute_bars` AND synthetic trades (`source='backfill_vp'`), and inserts coverage for BOTH — regardless of which type had the gap. LiveBarClient is a separate persistent HISTORY_PLANT login that can die while the TICKER_PLANT keeps trades flowing, so a real mode is minute bars missing while trades were live-captured; a minute_bar repair then fabricates trades into a window that already holds full live trades. `ON CONFLICT DO NOTHING` cannot dedupe (synthetic ids `vp:…` vs live recorder-synthesized). The nightly 02:00 UTC audit runs the same path, so it recurs unattended.
**Impact:** The trades master table is the single replay source for ReplaySeeder (`live`+`backfill_vp` read together); the affected window double-counts volume (~2×), silently corrupting seeded Delta/CVD, VP POC/VAH/VAL, SVI, absorption and program-detection state after the next restart.
**Fix:** Carry `data_type` through the fill plan: synthetic trades only for sub-ranges intersecting TRADE gaps, minute-bar upserts only for minute_bar-gap ranges, coverage only for the type repaired. Add a trade-row-presence cross-check before synthesizing trades, and stop stamping `aggressor_raw=1/2` on synthetic rows (leave NULL). Regression test: a minute_bar-only gap writes no `backfill_vp` trades or trade coverage.
**Sources:** FABLE + GPT · **Verify:** raised independently by FABLE + GPT.

---

#### `retire-sqlite-app-state-for-postgres` — retire SQLite app-state for a Postgres/Timescale schema (WAL-on-Windows-bind-mount corruption, file-lock crash-loops, sync writes on the trading loop)
**high · storage · CORROBORATED** · `adds_capability` · `proposes_decision_change`
**Location:** `core/database.py:105-164` (sync SQLite engine, WAL + `busy_timeout=5000` only, no async path); `docker-compose.yml:19` (D:/booksmart-data bind mount), `:63-77` (timescaledb already runs); `ai/orchestrator.py:2710-2812` (`_persist_signal_mutation` on the feed loop); `signals/attempts.py:101-297` (gzip+commit on loop); `signals/repository.py:317`; `options/repository.py:26`; `options/engine.py:913` (concurrent to_thread writer to the same file).
**Problem:** All app-state (signals, market_briefs, signal_attempts with gzip context blobs, level_reactions, brief_failures, staging_* specialist lineage) plus options snapshots/strikes live in one `options.db` SQLite file, WAL mode, on the Docker-Desktop-for-Windows bind mount — a virtualized FS where WAL's mmap'd `-shm` coordination is unreliable (the documented cause-class of the on-record 3-table corruption) and host readers cause file-lock crash-loops (2026-06-18 DB-Browser). Independently, every signal/brief/attempt/staging write is a synchronous SQLite commit on the asyncio loop while the options engine commits ~1,120-row strike transactions to the SAME file from a worker thread; under WAL these serialize, so a loop-side commit (worst case `_persist_signal_mutation` from the hot feed loop on a stop/target transition) can block the whole event loop up to `busy_timeout=5000ms` + commit time. Write volumes are trivially low and the topology is single-writer — nothing about volume or concurrency argues for SQLite.
**Impact:** Data-integrity and availability risk with a real incident history (corruption, crash-loop) on a store whose entire justification (embedded/low-ops) is undermined by the bind-mount deployment, plus a live multi-second event-loop stall landmine exactly when the system acts on stop/target transitions. The user's prior is CONFIRMED: low volume makes the one-off ETL cheap, not unnecessary.
**Fix:** Land booksmart-data as a `booksmart_data` schema in the existing Timescale instance; move SQLite app-state into Alembic-managed Postgres tables with async writers; provide read-only roles/views; reserve SQLite for offline exports / local dev only. Retire `options.db` from the app-state path. (This finding is the engine decision — full design in §3.)
**Sources:** FABLE + OPUS + GPT · **Verify:** raised independently by all three families.

---

#### `options-sqlite-unbounded-no-purge` — options.db grows without bound; purge has zero callers and its cascade cannot fire
**high · storage · CORROBORATED**
**Location:** `options/repository.py:379-411` (`purge_old_data`, zero call sites repo-wide); `core/database.py:117-128` (`_set_sqlite_pragmas` never sets `foreign_keys=ON`); `options/models.py:68-70` (`ondelete=CASCADE` FK); `signals/attempts.py` (signal_attempts / staging_* accumulation).
**Problem:** Nothing prunes any SQLite table, ever. `purge_old_data(days=30)` has zero callers and no scheduler; even wired it is broken for the dominant table (Core `delete()` on `options_snapshots` relies on FK cascade that SQLite won't enforce without `foreign_keys=ON`) → ~1,120 strike rows/snapshot × ~16-24 snapshots/day ≈ 20-27k rows/day orphaned, not deleted. Meanwhile `signal_attempts`/`staging_signal_attempts` accumulate gzip blobs every cycle and `staging_fusion_panels`/`staging_specialist_findings` grow at 5-min shadow cadence; `reconstruct_emerging_ab_outcomes()` and `list_signal_sessions()` load ENTIRE tables into memory, so read cost grows linearly with the unbounded file.
**Impact:** On a disk-pressured host (C: hit 98%; D: shares `options.db` with pgdata) the app-state file grows ~1-2+GB/yr with no ceiling on the fragile WAL-on-bind-mount store (larger `-wal`, longer checkpoints, bigger corruption/lock blast radius), and full-table readers degrade with it. No consumer needs options data older than a day or two.
**Fix:** Fold retention into booksmart-data as first-class per-table policies (strike data 30-90d, attempt blobs pruned ~90d with skeletons 365d, staging/specialist 180d), enforced by extending the weekly reconcile job. Any interim SQLite fix: schedule `purge_old_data` in the daily cron and delete strike rows explicitly by `snapshot_id`. (Near-duplicate of the options-scoped `options-sqlite-retention-dead`.)
**Sources:** FABLE + OPUS · **Verify:** raised independently by FABLE + OPUS.

---

#### `write-only-derived-tables-no-reader` — ~11 Phase-E indicator-output tables are write-only, violating "nothing ships unconsumed"
**high · storage · CORROBORATED** · `adds_capability` · `proposes_decision_change`
**Location:** `main.py:1021,1112-1134` (`_persist_*` subscriptions) + `recorder/batch_writer.py:47-69` (`_TABLES`); `ai/context_engine.py:65` (ContextEngine reads live tracker `get_state()`, never storage); `docs/archive/data-storage-sprint-plan.md`.
**Problem:** `program_detections`, `liquidity_dynamics`, `liquidity_regimes`, `liquidity_key_levels`, `hedging_pressure`, `svi_alerts`, `uoa_events`, `large_trade_followthroughs`, `svi_metrics`, `absorption_events`, and `sweep_events` are written by the Phase-E `_persist_*` handlers but read by nothing — they appear only in `batch_writer.py` (writer), `core/models.py` (definition), and tests. ContextEngine and specialists read live in-memory `get_state()`; ReplaySeeder recomputes state from the RAW tape plus a few checkpoints, never these derived tables. The sprint explicitly made AI-context-from-storage a non-goal, and D3's named consumers are gone (flow-analyst removed 2026-07-02; no buy/sell-soak script reads `program_detections`).
**Impact:** The stated goal ("AI consumers can read what they need from storage") is UNMET: the typed indicator-output layer is a write-only audit trail no code consumes, burning write bandwidth, disk and schema-reconciliation complexity for no reader on a near-full disk. This directly fails booksmart-data's charter ("every table names its reader or it does not go in the schema").
**Fix:** Require every table/field to name a backend reader before it ships. Per table either commit a concrete reader (specialist-calibration/backtest query path, plus optional storage-backed context for startup/stale-fallback/audit) or drop it and stop persisting the event. Keep live trackers as the primary low-latency path. If a table is kept purely as an audit trail, say so explicitly and give it aggressive retention — do not pretend it feeds the AI.
**Sources:** OPUS + GPT · **Verify:** raised independently by OPUS + GPT.

---

#### `history-replay-cap-reported-complete` — suspected server-cap truncation (barCount==5000/10000) logged but published as status=complete, never paginated
**medium · bridge · CORROBORATED**
**Location:** `HistoryPlantClient.cs:172-189` (status derivation + truncation warning); consumer `backfill/orchestrator.py:385-398, 470`.
**Problem:** The code already encodes the cap suspicion: `barCount == 5000 || 10000` logs `history.replay_possible_truncation`. But the status derivation maps `(errorMessage == null && barCount > 0) → 'complete'`, so a capped reply reports complete with no continuation request. Python's `_require_chunk_status` accepts complete/empty and `_insert_backfill_coverage` writes a coverage row spanning the WHOLE requested window — the missing tail is never re-fetched because `data_coverage` now claims it exists. Minute bars in 24h chunks can't hit the cap, but second bars (86400/day), the 1-tick fallback, and any future longer-window caller silently lose data. A truncation warning that changes nothing downstream is monitoring theater.
**Impact:** Turns a silent permanent data gap (unfixable later because coverage says filled) into an honest retry or an operator-visible error — completeness for the exact store the backfill machinery exists to guarantee.
**Fix:** Publish `status='truncated'` (or error) when barCount equals a known cap and teach the orchestrator to treat it as failure (no coverage row) — or auto-paginate in the bridge from `StartIndex = last marker + 1` until a sub-cap page returns, marking complete only when the full window is covered. Confirm the actual cap values against Rithmic docs (exact-equality on two magic numbers is fragile).
**Sources:** FABLE + OPUS · **Verify:** raised independently by FABLE + OPUS.

---

#### `rpcode-substring-matching` — rp_code checks use substring Contains() on the joined code list instead of exact element match
**medium · bridge · CORROBORATED**
**Location:** `RithmicConnection.cs:154-161` (login); `HistoryPlantClient.cs:98-99`; `LiveBarClient.cs:110-111`; `MessageRouter.cs:327, 359` (acks, log-only); `FrontMonthResolver.cs:239, 254` (`Contains('7')` maintenance); canonical correct fix already at `MessageRouter.cs:341-343` (template 106).
**Problem:** Three login paths and two ack log-sites compute `rpCodes = string.Join(", ", RpCode)` and test `!rpCodes.Contains("0")`. Any rejection whose code contains the character '0' — '10','20','30','100','1006','1011',… — passes as SUCCESS, after which the bridge starts heartbeats and subscribes into a dead session, failing later with an unrelated-looking symptom. Separately, `FrontMonthResolver.Publish()` flags a maintenance window via `rpCode.Contains('7')`, so any code whose decimal contains a 7 (17, 27, 70, 700, joined '0,7') is misclassified as maintenance and a real front-month roll is discarded. The codebase demonstrably knows this bug class (106 handler fixed it with a comment naming rp_code 1006) but never propagated the fix.
**Impact:** Correct immediate diagnosis of login/entitlement failures during incidents (the rp_code-13 investigation cost real time); removal of a wrong-by-construction check on the most safety-critical responses (false STREAMING/OK, hidden entitlement failures); and prevention of a spurious maintenance_window suppressing a genuine volume-based front-month roll.
**Fix:** Replace every substring check with exact element semantics in one sweep: success iff the repeated `RpCode` field contains the element `"0"` (`RpCode.Contains("0")` on the repeated field, matching the 106 handler); maintenance check as `resp.RpCode.Any(c => c == "7")`. Sweep all six sites. Add tests for rp_code '10'/'1006'/'1011' rejection and a '7'-containing front-month response that must NOT be labelled maintenance.
**Sources:** FABLE + GPT + OPUS · **Verify:** raised independently by all three families.

---

#### `livebar-no-liveness-watchdog` — LiveBarClient sends heartbeats but never verifies replies or read-side traffic; a mute-but-open socket stalls the minute-bar stream permanently
**medium · bridge · CORROBORATED**
**Location:** `LiveBarClient.cs:337-358` (ProactiveHeartbeatLoopAsync), `251-330` (ReadLoopAsync — reconnects only on WebSocketException), `278-280` (template-19 replies logged and ignored).
**Problem:** The 30s proactive heartbeat only keeps an idle socket alive; template-19 replies are logged at debug and ignored, with no last-received-frame tracking or read timeout. On a TCP black hole `ReceiveAsync` blocks indefinitely; heartbeat SEND failures are caught, logged and the loop CONTINUES — nothing triggers reconnect. .NET's default WS keep-alive sends pings but does not enforce pongs (KeepAliveTimeout infinite on net8.0), so the transport won't abort until TCP retransmit gives up (~15-20 min), and even then only the send path errors while the read loop stays blocked. Strictly weaker than RithmicConnection's HeartbeatManager (which tracks `_pendingHeartbeat` and fires OnHeartbeatTimeout → reconnect). Reconnect happens ONLY on a WebSocketException or a forced-logout.
**Impact:** Live 1-minute bars (feeding `minute_bars`, DeltaTracker/price_regime, frontend charts, bar-derived delta/returns, hi/lo levels, backfill high-water) can silently stall on a half-open socket until someone restarts the container. Python's `BARS_STALENESS_SECONDS` heals it by firing repeated one-shot history_replays — degrading to backfill-instead-of-live, which amplifies the dual-HISTORY_PLANT contention and leaves a dead subscription in place.
**Fix:** Give LiveBarClient the same watchdog as HeartbeatManager: track `lastFrameReceivedUtc` in the read path (any template) and the heartbeat reply; if no frame/template-19 within ~2.5-3× the send interval (~90s), `ws.Abort()` so ReadLoop exits and RunAsync reconnects. Make a heartbeat SEND exception break/abort rather than continue. ~10 lines.
**Sources:** FABLE + OPUS · **Verify:** raised independently by FABLE + OPUS.

---

#### `command-listener-hol-blocking` — list_options runs up to ~27 sequential 30s-timeout searches inline in the single command loop
**medium · bridge · CORROBORATED**
**Location:** `Nats/CommandListener.cs:57-70` (inline `await DispatchCommand`), `246-310` (sequential HandleListOptions searches, esp. 262/288); silent-drop `RithmicConnection.cs:312-314` (SendFrameAsync no-ops when disconnected).
**Problem:** `DispatchCommand` is awaited inline in the single SubscribeAsync loop. HandleListOptions issues one 109 search per monthly contract plus one per weekly product code (25 weekly codes) SEQUENTIALLY, each 30s timeout, and — unlike history_replay — is not offloaded. Pathological case is deterministic: if the ticker session is down/mid-reconnect when discovery runs, SendFrameAsync silently no-ops, every TCS times out at the full 30s, and the listener is blocked ~13-14 minutes. During that window subscribe/roll/unsubscribe/get_front_month/history_replay all queue unprocessed — exactly when a reconnecting system most needs subscription commands. get_front_month adds up to 10s of the same per command.
**Impact:** Keeps the control channel responsive during degraded-connectivity windows — faster feed restoration after reconnects and no multi-minute dead zone for roll/subscription commands during options discovery.
**Fix:** Two cheap changes: (1) fail fast when disconnected — have SearchOptionSymbolsAsync check connection state (or make SendFrameAsync report unsent) and complete exceptionally instead of waiting out 30s; (2) dispatch slow commands (list_options, get_front_month) on `Task.Run` like history_replay, keeping fast subscription mutations inline to preserve ordering.
**Sources:** FABLE + GPT · **Verify:** raised independently by FABLE + GPT.

---

#### `fallback-spot-contamination` — hardcoded stale spot fallback (GC=3400) silently used for chain subscription and every snapshot; GEX scales with spot²
**medium · options · CORROBORATED**
**Location:** `options/feeds/nats_options_feed.py:608-615` (`_SPOT_FALLBACK` GC=3400.0), used at `:651` (subscribe-time) and `:1482-1493` (`_build_snapshot`: `self._spot_price or _SPOT_FALLBACK.get(underlying, 3400.0)`); engine guard only `spot<=0` at `engine.py:236`.
**Problem:** `_build_snapshot` uses the frozen constant when live spot is absent, and `subscribe_chain` falls back to it if the futures BBO hasn't arrived. The options feed never commands the bridge to subscribe the futures BBO itself — it piggybacks the main feed's subscription. If resolution is wrong or the futures BBO stops (roll skew, diverged calendar, the 14h-outage class), options quotes keep flowing while `_spot_price` stays None (never invalidated for staleness), and every 30-min run computes/persists/broadcasts GEX/IV off spot=3400 with zero provenance. GEX ∝ spot², so 3400-vs-~4500-5000 is a ~2.2× distortion, IV solves fail chain-wide, and the hedging narrative reads normal. At subscribe time with `strike_band_dollars=200`, the fallback targets [3200,3600] while real ATM (~4500) is excluded, so the first ~60-75s subscribe to the wrong window until recalibration heals it. The constant is also ~30% stale.
**Impact:** Eliminates a silent-garbage failure mode in the headline options product: an honest degraded status or a chain-derived spot instead of confidently-wrong GEX persisted and broadcast for hours, plus a mis-seeded strike window after any futures-feed gap.
**Fix:** Carry spot provenance on the snapshot (live|fallback|stale) and have the engine skip the pipeline (set the existing degraded status) on non-live spot; invalidate `_spot_price` after N minutes without a spot BBO; if a fallback must exist, derive it from the subscribed strike distribution (median strike) or the last persisted `options_snapshots.spot_price`.
**Sources:** FABLE + OPUS · **Verify:** raised independently by FABLE + OPUS.

---

#### `uoa-oi-dimension-dead` — open interest never reaches the UOA detector; volume/OI ratio and open_interest persist as zeros
**medium · options · CORROBORATED** · `adds_capability`
**Location:** `options/uoa/detector.py:153-186` (`process_quote_update` — only setter of `SymbolState.open_interest`, zero live callers), `:262,285-287` (vol_oi_ratio); `options/uoa/config.py:110` (`volume_oi_ratio_threshold` unused); `options/uoa/calibration.py:32-33`; OI already cached from template 158 at `nats_options_feed.py:1255-1257`.
**Problem:** On the live path the detector is fed only `process_trade()`; `process_quote_update()` — the only method that sets `SymbolState.open_interest` and reads `volume_oi_ratio_threshold` — is never called (grep-verified). So `open_interest` stays 0, `volume_oi_ratio` is always 0.0 on every emitted and persisted UOAEvent, and the config threshold is inert. Meanwhile the feed already caches fresh per-symbol OI from the template-158 carrier and the engine holds enriched per-quote OI: the volume>OI test (the classic opening-position / new-money discriminator, a designed-in field of the event schema and `uoa_events` table) is one map-push away from being real. Same unfed-input class as the shipped D1 (dead rolling ADV) and D2 (unfed delta) fixes.
**Impact:** UOA events distinguish opening flow from churn (volume exceeding OI), severity/conviction lean on a real positioning dimension, and two already-persisted `uoa_events` columns stop being permanently zero. The data already exists per-strike each run; it is simply not routed.
**Fix:** Mirror the greeks_sink pattern: push a per-symbol `{symbol: open_interest}` map from the engine into the detector after each run, populate `state.open_interest`, and let `vol_oi_ratio` participate in severity as calibrated. One sink call in `main.py`.
**Sources:** FABLE + OPUS · **Verify:** raised independently by FABLE + OPUS.

---

#### `dead-options-plumbing` — options_daily_reference has no writer/reader, oi_change/vol_change always NULL, oi_shift_score hardcoded 0.0, ~300 lines uncalled
**medium · options · CORROBORATED** · `adds_capability` · `proposes_decision_change`
**Location:** `options/repository.py:309-419` (`get_previous_strike_data`, `get_daily_reference`, `upsert_daily_reference`, `get_snapshot_count`, `insert_snapshot`, `insert_strike_data` — zero callers); `options/models.py:91-92,100-123` (`oi_change_1d`/`vol_change_20m` always NULL); `options/engine.py:594` (`oi_shift_score=0.0`), `:44,784-793` (inert killzone-UOA path); `options/uoa/detector.py:451-534` (dead+buggy check_skew_shift/record_skew_snapshot).
**Problem:** Grep-verified zero callers for the six repository methods. `options_daily_reference` (EOD OI baseline + first-fetch session volume) is created every boot but NEVER written or read, so `oi_change_1d`/`vol_change_20m` are permanently NULL (the live `insert_snapshot_with_strikes` never sets them; only the dead `insert_strike_data` does) and `_compute_hedging_pressure`'s `oi_shift_score` is hardcoded 0.0 — a designed day-over-day OI-shift / fresh-positioning capability is non-functional. The shared persistence map's claim that `engine.py` writes this table "once/day" is **factually wrong** and must not seed the booksmart-data schema. `check_skew_shift`/`record_skew_snapshot` are dead AND buggy (already O3'd 2026-06-13 "recommend delete"); the `UOA_KILLZONE_INTERVAL_SEC`/`_uoa_due` path is inert (uoa_adapter=None live). OI now streams live via template 158, so a real OI-shift signal is feasible today.
**Impact:** The booksmart-data migration gets an honest schema: dead tables/fields dropped rather than migrated, every surviving table naming its real reader, and ~300 lines of dead code stop implying capabilities (daily OI-shift, skew) that do not exist. The OI-shift capability is either revived with a committed reader or dropped — not carried unconsumed.
**Fix:** Decide revive-vs-drop for booksmart-data (flag for approval as data disposal — AG-12). Revive: persist EOD/first-fetch OI via the daily job and compute `oi_change_1d` + a real `oi_shift_score`, mapping the new reader before ship. Drop: DROP `options_daily_reference` + the `oi_change_1d`/`vol_change_20m` columns; keep per-strike persistence only with a named reader (OI seeding needs just symbol/expiration/type/strike/open_interest — a slim table). Either way delete the six uncalled methods and the skew pair.
**Sources:** FABLE + OPUS · **Verify:** raised independently by FABLE + OPUS.

---

#### `gex-persistence-contract-ambiguous` — persisted GEX snapshots lose basis/aggregation contract; total_gex_oi stores a mixed per-DTE-weighted total, not OI-weighted
**medium · options · CORROBORATED**
**Location:** `options/repository.py:206` (`total_gex_oi = snapshot_data['total_gex']`), `:196-214` (`top_5_gex` = unaggregated per-quote OI GEX, strike/gex only); source `options/engine.py:344-391` (per-DTE weight rule: volume for DTE≤1, OI for DTE≥2, volume-fallback under <20% OI coverage), `:416` (walls/ladder aggregate by strike across expiries); `options/models.py:34-37`.
**Problem:** Persisted `total_gex_oi` is set to the snapshot's `total_gex`, the net of the per-DTE weight rule — NOT an OI-weighted total; `total_gex_vol` IS a pure volume-weighted net, so the column names assert an oi-vs-vol symmetry the data does not have, and no true "total OI GEX" is stored anywhere (OI-only surface exists only per-strike in `net_gex_by_strike_oi`). `gex_basis`, `oi_coverage`, `gross_gex` are not top-level persisted. The same path stores `top_5_gex` as unaggregated per-quote OI GEX while walls/ladder aggregate by strike across expiries, so `top_5_gex` can contradict the aggregated walls when weekly/monthly strikes overlap.
**Impact:** Stored snapshots are not a reproducible contract for AI reads, calibration, day-over-day comparison or migration. A reader treating `total_gex_oi` as pure OI exposure can misclassify dealer regime in 0DTE/low-OI windows (where the basis silently switches run-to-run), and `top_5_gex` can contradict aggregated walls.
**Fix:** Persist the engine's actual contract: `total_gex_weighted` (or `total_gex_net`) + `gross_gex` + `gex_basis` + `oi_coverage` (already computed), plus an aggregated ladder with expiry/type. Keep pure `total_gex_oi`/`total_gex_vol` only if each is computed separately and named as such; preserve the old column as a compatibility alias during cutover and fold the naming/basis clarification into the schema.
**Sources:** OPUS + GPT · **Verify:** raised independently by OPUS + GPT.

---

#### `delta-metrics-firehose-no-retention` — delta_metrics/session_cvd are a ~per-second keep-forever firehose whose only reader needs a handful of recent rows
**medium · storage · CORROBORATED** · `proposes_decision_change`
**Location:** `main.py:1102-1110` (`_persist_delta_update` writes one `delta_metrics` row per timeframe + one `session_cvd` per DeltaUpdate) and `:3846-3936` (sole reader `_load_historical_delta_snapshot`: DISTINCT ON (timeframe) latest within 8h + latest session_cvd); `alembic/versions/0013_data_repository.py:380-382` (3-day compression, no retention per plan §7); `core/models.py:123-144`.
**Problem:** DeltaUpdate fires roughly once per active-trading second; `_persist_delta_update` writes one row per timeframe (~6-7: 5m/10m/15m/30m/1h/4h/8h) plus a `session_cvd` row — order 400-600k rows/day, the largest write volume in the DB. Migration 0013 gives 3-day compression but deliberately NO retention. The only consumer reads DISTINCT ON (timeframe) the latest row within 8h plus the latest session_cvd — a handful of rows, ever (the seeder otherwise recomputes from raw trades). Same reasoning extends to `svi_metrics` and to the plain 0005/0011 event-log tables (absorption_events, sweep_events, program_detections, liquidity_*, hedging_pressure), which structurally cannot take Timescale retention and grow forever.
**Impact:** Unbounded growth (tens of millions of `delta_metrics` rows/year, forever) of tables that serve at most an 8h display cache, against the explicit near-full-disk constraint; compression softens bytes but not chunk/index count or vacuum/backup cost. The weekly reconcile job covers only the 8 hypertables, so the plain event tables leak too.
**Fix:** Change plan §7: add a bounded retention policy to `delta_metrics` and `session_cvd` (14-30d amply covers the 8h reader) and register them in `reconcile_retention_policies`; same for `svi_metrics`. Optionally downsample delta persistence to 1 row/timeframe/minute (60× reduction). For the plain event-log tables, convert to hypertables or add a DELETE-based prune (365d) to the weekly job. Record intended readers for `daily_bars`/`mbp_snapshots`.
**Sources:** FABLE + OPUS · **Verify:** raised independently by FABLE + OPUS.

---

#### `reconnect-counter-and-backoff-reset` — backoff resets on login (not stability) enabling 1s kick-storms, and the ticker reconnect counter is never incremented
**low · bridge · CORROBORATED**
**Location:** `RithmicConnection.cs:74-75` (early Reset), `112` (reconnect path, no IncrementReconnects) + `LiveBarClient.cs:118` (early Reset); `BridgeMetrics.cs:20,35` (IncrementReconnects: zero call sites for the ticker); `Program.cs:99`.
**Problem:** Both RunAsync loops call `_reconnectionPolicy.Reset()` immediately after auth, before any stable streaming. A login-succeeds-then-immediate-kick pattern (ForcedLogout — a real Rithmic session-conflict behavior) therefore reconnects at attempt=1 (~1s + jitter) forever: a full-login hammer loop with no backoff growth. Separately, `BridgeMetrics.IncrementReconnects()` has zero call sites for the main connection, so `reconnects` in every `rithmic.status` payload is permanently 0 even though Python maps it into `bridge.reconnects` and the sprint plan lists it as a gauge. Only the live-bar client increments its own. Rithmic-session reconnects are invisible to monitoring/forensics, which also hides the subscription-loss window in `reconnect-loses-commanded-subscriptions`.
**Impact:** Prevents a login-storm pattern that risks gateway-side throttling/flagging, and restores reconnect visibility the monitoring design depends on (reconnect storms currently indistinguishable from a quiet healthy bridge).
**Fix:** Inject BridgeMetrics into RithmicConnection (or an OnReconnectAttempt event) and call `IncrementReconnects()` in the reconnect path before each backoff wait; defer `Reset()` until stable (~60s uptime or first data/heartbeat frame post-login). Add a test proving a connection_lost increments reconnects. ~6 lines.
**Sources:** FABLE + GPT · **Verify:** raised independently by FABLE + GPT.

### 2b. CONFIRMED — singleton verified by a second family (30)

Each was raised by one family and independently confirmed at the code level by a second. The verifier is named per finding. **15 were GPT-5.5-verified cross-vendor** (strongest); 7 Opus-verified cross-vendor (GPT-raised); 8 via the Opus-4.8 fallback reviewer, of which the **4 Opus-on-Opus** items are flagged as softest provenance.

---

#### `tick-fallback-pollutes-minute-bars` — minute-replay tick-bar fallback requests 1-TICK bars that Python writes verbatim into minute_bars
**high · bridge · CONFIRMED**
**Location:** `HistoryPlantClient.cs:125-136, 251-272` (BarTypeSpecifier at L266); consumer `backfill/orchestrator.py:400-442` (`_write_minute_bars`).
**Problem:** When a minute time-bar replay errors with 0 bars, HistoryPlantClient falls back to `RequestTickBarReplay` with `BarTypeSpecifier = barPeriodMinutes.ToString() = "1"`. For tick bars the specifier is a TICK COUNT, so this requests one-trade-per-bar: a GC session yields hundreds of thousands of single-trade "bars" at second-granularity ssboe. Nothing reads the `replay_kind` field (grep empty), and `_write_minute_bars` upserts the returned bars VERBATIM into `minute_bars` with no minute-flooring. The same bars feed BarFeed's heal path. So whenever the fallback fires it pollutes `minute_bars` with non-minute-aligned single-trade rows, almost certainly hits the server row cap covering only a prefix, and gets the gap coverage-marked complete.
**Impact:** Corruption of the canonical `minute_bars` store (chart history, price-regime calibration, bar-derived delta/returns, hi/lo levels) by a path explicitly designed to fire during degraded HISTORY_PLANT behavior — i.e. it corrupts precisely when the system is trying to self-heal.
**Fix:** Delete the tick fallback (simplest — an errored minute replay should surface `status=error` so the orchestrator retries and does NOT write coverage), OR aggregate tick bars into minute buckets bridge-side before publishing and reject non-minute-aligned epochs when the request was for minute bars. Deletion is the lower-risk targeted change (the orchestrator already skips coverage on error statuses).
**Sources:** FABLE · **Verify (Opus 4.8, fallback):** Verified end-to-end — `:125-136` fall back to tick replay; `BuildTickBarReplayRequestPayload` sets `BarTypeSpecifier="1"`; `MapTickBarResponse` stamps trade-granularity Ssboe (not minute-aligned); no Python reads `replay_kind`; a successful tick replay yields `status='complete'` → canonical minute_bars pollution confirmed. Correctly located.

---

#### `unbounded-nats-publish-backpressure` — hot-path tick publishing is unawaited fire-and-forget with no bounded backpressure, drop policy, or loss metric
**high · bridge · CONFIRMED** · `adds_capability`
**Location:** `MessageRouter.cs:187, 213, 260, 306` (per-frame publish launches); `NatsPublisher.cs:252` (unawaited task; errors caught inside).
**Problem:** MessageRouter handles live Rithmic frames synchronously but launches every NATS publish as an unawaited task. NatsPublisher catches errors inside those tasks, but there is no bounded queue, timeout, pending-depth metric, drop counter, or flow-control decision when NATS is slow or disconnected.
**Impact:** On a live GC feed, especially MBO/MBP bursts, NATS slowness can create an unbounded number of in-flight publish tasks and buffered payloads. The bridge keeps reading from Rithmic while memory and latency grow, and downstream consumers see delayed or missing order-flow with no explicit dropped/backpressured signal.
**Fix:** Introduce a bounded publisher channel with explicit per-stream policy: lossless/blocking for low-rate status/history, bounded latest-or-drop with counters for high-rate tick streams, plus metrics for queue depth, publish latency, dropped ticks and NATS reconnect state. Keep the router thin but make enqueue success/failure observable.
**Sources:** GPT · **Verify (Opus 4.8):** Verified real (robustness/hardening gap). All four publish sites launch unawaited; PublishTickAsync serializes then awaits inside try/catch, catching errors and incrementing only an error counter — no bounded queue/timeout/pending-depth/drop counter. Note: NATS.Client.Core has internal command buffering, so the "unbounded memory" claim is partly library-dependent, but the app-level gap (no explicit backpressure/drop policy/loss metric on the hot path) is accurate; `high` severity is arguable for a hardening item.

---

#### `quote-cache-session-hygiene` — options quote cache never resets session volume and never evicts expired symbols; P/C, vol-weighted GEX and coverage computed over multi-day stale data
**high · options · CONFIRMED**
**Location:** `options/feeds/nats_options_feed.py:134,1249-1357` (cache carry-forward; `_quotes` cleared only at roll:323 and disconnect:573); `options/engine.py:306-395` (consumption).
**Problem:** `OptionQuote.volume` is cumulative session volume carried forward: BBO updates preserve `prior.volume`, only a new trade on that exact symbol replaces it. There is no session-boundary reset and no eviction of expired symbols. Consequences on the live GC feed: **(a)** after the daily 21:00/22:00 UTC halt, every untraded strike still carries the prior session's full volume, so `total_call_volume`/`total_put_volume` and hence `pc_ratio` (30% of the hedging composite) is a meaningless mixture of today's and older volumes; a strike that last traded 3 days ago contributes that volume every day. **(b)** GC weeklies expire almost daily; expired symbols stay cached — the engine applies no DTE<0 filter at top level or in the buckets, so dead expiries pollute P/C, avail-weight/oi_coverage denominators, the DTE≤1 volume-preferred GEX weights, and persisted per-strike gex_vol. By late in a roll cycle, hundreds of dead quotes sit alongside 300-800 live ones.
**Impact:** Honest P/C ratio and volume-basis GEX in the first hours of every session and after every weekly expiry — directly improving the hedging-pressure score/narrative and the 0dte/1dte bucket quality that feed Telegram and AI context.
**Fix:** In the feed: (1) at the daily session boundary (same DST-guarded boundary as `record_uoa_daily_volumes`) rebuild cached quotes with volume=0; (2) evict quotes whose resolved expiration instant has passed (`expiry_datetime_utc` is exact at 12:30 America/Chicago). Optionally have the engine skip DTE<0 quotes as a second line of defense.
**Sources:** FABLE · **Verify (GPT-5.5):** Confirmed — NatsOptionsFeed carries `prior.volume` forward on BBO and replaces/accumulates only on trade updates; `_quotes.clear` only on contract roll and disconnect; `_build_snapshot` returns all values with no expiration filter; for `dte <= 1` negative DTE falls into the front-expiry volume-preferred branch, so stale expired volume can affect totals/P-C and GEX surfaces.

---

#### `recalibration-band-mismatch` — spot-drift resubscription uses the legacy percent knob while subscription uses an absolute dollar band; recurring ATM hole in a trending gold market
**high · options · CONFIRMED**
**Location:** `options/feeds/nats_options_feed.py:1015-1016` (`drift_threshold = strike_range_pct * 0.5`) vs `options/feeds/config.py:166` (`strike_range_pct=0.15`, marked legacy) and `:193` (`strike_band_dollars=200`).
**Problem:** Discovery/subscription keeps strikes within an absolute ±$200 of the subscribe-time spot, but the recalibration loop only re-subscribes when spot drifts 7.5% RELATIVE (0.15 × 0.5) from the last subscription spot — at gold ~5000 that is ~$375. Between +$200 and +$375 of drift, the true ATM region and the call wall above it are entirely outside the subscribed strike set, no new subscriptions trigger, and nothing in the snapshot flags the truncation (`oi_coverage` measures OI-vs-volume of subscribed quotes, not band coverage). Gold has averaged >$500/month recently (3400→~5000 Apr→Jul per in-repo refs), so in a trend roughly the (band, threshold] segment — nearly half the path between recalibrations — is spent with a hollow topside GEX surface; a slow multi-week grind under 7.5% never re-centers until the bi-monthly roll.
**Impact:** GEX totals, walls and zero-gamma stay anchored to the real ATM region through trends, instead of silently degrading into a wing-only surface for days at a time.
**Fix:** Derive the recalibration trigger from the live band: re-subscribe when `abs(current_spot - last_sub_spot) > strike_band_dollars * k` (k~0.5, i.e. $100), and retire `strike_range_pct` from the live path (already documented as superseded).
**Sources:** FABLE · **Verify (GPT-5.5):** Confirmed — subscription filtering uses `abs(strike - spot) <= strike_band_dollars` (default 200); `strike_range_pct` marked legacy/superseded (default 0.15); `_spot_recalibration_loop` uses `drift_threshold = strike_range_pct * 0.5` on relative spot drift, so at high GC prices the resubscribe trigger is substantially wider than the absolute subscription band.

---

#### `options-discovery-calendar-roots` — Rithmic option discovery can search the wrong monthly roots around GC rolls
**high · options · CONFIRMED**
**Location:** `options/feeds/nats_options_feed.py:224, :896, :956` (`_candidate_option_contracts` builds OG roots from `GCContractCalendar().get_contract_chain(date.today(), 2)` instead of the resolved underlying).
**Problem:** `_resolve_underlying_contract()` honors the ActiveInstrumentProvider and bridge front month, but `_candidate_option_contracts()` ignores that resolved contract and builds OG roots from the calendar. The same file documents that this calendar must NOT drive option root settlement because it rolls early. During the gap between the calendar roll and the bridge volume-based roll, `list_options` can be sent with `underlying=GCQ6` while `option_contracts` contains OGV6/OGZ6 and omits OGQ6.
**Impact:** The monthly options chain can be blank or subscribed against the wrong futures month while the rest of the system trades the bridge front month — corrupting GEX walls, zero gamma, hedging pressure, and computed deltas for UOA during roll windows.
**Fix:** Derive the first monthly option root from the resolved underlying passed into `_discover_listed_options` (GCQ6 → OGQ6), and derive any next-root fallback relative to that same contract/provider rather than `date.today()`. Add a regression test where the provider returns GCQ6 after the calendar has rolled to GCV6.
**Sources:** GPT · **Verify (Opus 4.8):** Verified real (genuine correctness bug). Ran the actual calendar: from 2026-06-30 through GCQ6 last-trade 2026-07-29 it returns `['OGV6','OGZ6']` and omits traded-month `OGQ6`. The C# bridge `HandleListOptions` searches ONLY per option_contracts/products codes — `underlying` is used solely for the reply subject — so OGQ6 is never discovered. The file's own `_underlying_for_root` docstring warns the calendar rolls early and must NOT drive settlement — internal inconsistency. Existing `test_candidate_option_contracts_are_og_codes` only checks OG-format and would pass with the wrong roots.

---

#### `subscription-hashsets-unlocked` — active subscription HashSets mutated from the command task and the reconnect task and read by the metrics loop with no lock, while sibling collections ARE locked
**medium · bridge · CONFIRMED**
**Location:** `SubscriptionManager.cs:30-31` (unlocked sets) vs `36-38/43-46` (locked `_byUnderlyingSubs`/`_pendingSearches`); writers `CommandListener.cs:95-121` and `RithmicConnection.cs:84-88`; reader `Program.cs:108`.
**Problem:** `SubscribeMarketData`/`UnsubscribeMarketData`/`SubscribeDepthByOrder` mutate the plain `_activeSubscriptions` and `_activeMboSubscriptions` HashSets with no synchronization. Two tasks call these concurrently (the CommandListener loop and RunAsync's post-reconnect resubscribe loop); a third reader, the metrics loop, reads `ActiveMboSubscriptions.Count` every 1s. Concurrent `HashSet.Add/Remove` can corrupt the internal bucket arrays, silently losing an entry (Add returns true while the entry is dropped) → a symbol tracked-but-not-actually-subscribed after a reconnect. The author clearly knew to lock (both sibling collections are lock-guarded); these two were missed.
**Impact:** On a reconnect that races an inbound roll/subscribe command, a futures or MBO subscription can be silently lost or duplicated — silent market-data loss on the exact resubscribe-on-reconnect path this subsystem was hardened for, with no error surfaced.
**Fix:** Guard both sets with the same lock discipline as `_byUnderlyingSubs` (or switch to ConcurrentDictionary / lock-behind-HashSet), covering Add/Remove/Clear and the `.Count` exposure. Best done in the same pass as the desired/sent-state split (`reconnect-loses-commanded-subscriptions`).
**Sources:** OPUS · **Verify (Opus 4.8, fallback — same-family, softest provenance):** Verified — sets are plain HashSets with no synchronization while siblings are lock-guarded (oversight confirmed); mutated concurrently by the NATS command task and RunAsync's resubscribe loop plus ClearAll, and read every 1s by the metrics loop. Genuine data race that can corrupt buckets or silently drop an entry. Correctly located.

---

#### `websocket-dispose-race` — DisposeWebSocketAsync called concurrently by fire-and-forget ReconnectAsync and RunAsync cleanup without synchronization; an NRE can crash the whole bridge on an ordinary reconnect
**medium · bridge · CONFIRMED**
**Location:** `RithmicConnection.cs:61-62 & 335-340` (ReconnectAsync fire-and-forget), `112-114` (RunAsync cleanup, OUTSIDE try/catch), `383-397` (DisposeWebSocketAsync).
**Problem:** On every heartbeat-timeout and forced-logout, `OnHeartbeatTimeout`/`OnForcedLogout` fire `_ = ReconnectAsync(reason)` (fire-and-forget), which calls `DisposeWebSocketAsync` on a threadpool thread. Concurrently the read loop unblocks and RunAsync also calls `DisposeWebSocketAsync` at L114 — OUTSIDE its try/catch. The method is not concurrency-safe: it checks `_ws != null` then dereferences `_ws` several times. If thread A sets `_ws = null` between B's null-check and B's `_ws.Dispose()`, B throws NRE. The inner try/catch wraps only CloseAsync, not `_ws.Dispose()`, so the NRE escapes → faults the task awaited in `Program.cs:117` → outer catch → `log.Fatal` → `ExitCode=1` → full process exit. This path runs on every timeout/forced-logout reconnect, not a rare edge.
**Impact:** Intermittently converts a lightweight in-place reconnect into a full bridge process crash+restart (dropping all subscriptions, re-running option discovery, re-seeding), triggered by routine heartbeat timeouts.
**Fix:** Claim the socket atomically: `var ws = Interlocked.Exchange(ref _ws, null); if (ws == null) return; …`, or guard with a lock/SemaphoreSlim. Simpler: have ReconnectAsync only stop the heartbeat and let RunAsync own socket disposal (single owner).
**Sources:** OPUS · **Verify (Opus 4.8, fallback — same-family, softest provenance):** Verified including crash propagation. `_ws=null` at L395 is OUTSIDE the try; invoked concurrently by fire-and-forget ReconnectAsync on every heartbeat-timeout/forced-logout and by RunAsync cleanup outside its try. Uncaught NRE escapes RunAsync → Program.cs outer catch → Fatal + ExitCode=1 → process exit (container restart). Genuine data race; racy path runs every timeout/forced-logout reconnect. Correctly located; fix is standard.

---

#### `seeded-oi-key-collision` — seeded-OI fallback keys collide across weekly/monthly families; restart-window GEX multi-counts and mis-seeds strikes
**medium · options · CONFIRMED**
**Location:** `options/engine.py:97-112` (`_seeded_oi_symbol_key`), `306-317` (lookup), `709-766` (`seed_oi_baseline`); wired live via `backfill/seeder.py:497`.
**Problem:** The seeded-OI key is built from `build_option_symbol(expiration.month, expiration.year, C/P, strike)` — month granularity only. Reproduced by execution: a weekly expiring 2026-07-10 and the monthly OG expiring 2026-07-24, same strike/type, both key to `'OGN6 C3400'`. `seed_oi_baseline` therefore (a) overwrites colliding entries arbitrarily, and (b) on lookup hands the SAME seeded OI to every same-month family at that strike (monthly + up to 5 weekly), multi-counting GEX at that strike while live OI has not yet arrived after a restart. Since walls are per-strike aggregations across expirations, collision-inflated strikes preferentially become the call/put wall — precisely in the post-restart window this seeding feature exists to protect.
**Impact:** Correct GEX totals, ladder and walls in the boot window after every deploy/restart, instead of arbitrary 2-6× inflation at overlapping weekly/monthly strikes.
**Fix:** Key the seed map by full expiration date + type + strike (e.g. `f'{expiration.date().isoformat()}|{C/P}|{strike}'`) — the map is internal with both writer and reader using the same helper, so no compatibility constraint exists.
**Sources:** FABLE · **Verify (GPT-5.5):** Confirmed — `_seeded_oi_symbol_key` builds the spaced monthly-style symbol so all expirations in the same month/year/type/strike collapse to one key; `seed_oi_baseline` overwrites collisions; `_calculate_from_chain` looks up the same key for any matching quote; wall GEX aggregates by strike across expirations so the same seeded OI applies to multiple weekly/monthly rows until live OI arrives.

---

#### `rolling-adv-no-floor` — rolling ADV has no absolute floor; thin wings become hair-trigger EXTREME classifiers once 3 recorded days exist
**medium · options · CONFIRMED**
**Location:** `options/uoa/adv_fetcher.py:162-176` (`_rolling_adv`), `366-379` (`seed_symbol`); `options/uoa/detector.py:262-310` (ratio-only gate).
**Problem:** Since D1 + the ADV persistence handoff, the rolling mean engages per symbol at ≥3 distinct recorded days — computed only over days the symbol traded (`record_session_volumes` drops zero-volume days), with no lower bound. A far wing recorded at 1-2 contracts on 3 days gets ADV ~1-2, after which a routine 10-lot print classifies HIGH/EXTREME (calibrated 5/10/20× multipliers) and, via the EXTREME no-cooldown path, alerts on every subsequent print. `check_volume_spike` has no absolute volume floor — the flat 500 seed previously masked this by construction, so the hair-trigger behavior is a NEW live regression surface introduced exactly when the rolling baseline becomes real.
**Impact:** Volume-spike severities stay meaningful across the whole strike surface as rolling ADV engages symbol-by-symbol, instead of wings dominating uoa_events/Telegram/AI context with 10-lot "EXTREME" noise.
**Fix:** Floor the effective baseline in `seed_symbol`/`_rolling_adv` (e.g. `max(rolling, ~25-50 contracts)`, calibrate offline) or add a minimum `session_volume` gate (≥50-100 contracts) to `check_volume_spike` before the ratio applies.
**Sources:** FABLE · **Verify (GPT-5.5):** Confirmed — `_rolling_adv` returns the mean once ≥3 distinct recorded days with no floor; `record_session_volumes` records only `volume > 0` so zero-volume days are excluded from the denominator; `check_volume_spike` gates only on `session_volume/adv` with no absolute floor; live calibrated config uses 5/10/20× and EXTREME has no rate limit.

---

#### `subscribe-exception-kills-chain` — an exception during chain subscribe (boot or roll) skips creation of the retry/recalibration tasks; options dead until restart or next roll
**medium · options · CONFIRMED**
**Location:** `options/feeds/nats_options_feed.py:659` (unguarded `_do_subscribe_chain`), `673-690` (wildcard/recalibration/retry tasks created only after success), `299-344` (`on_contract_roll` clears state then calls subscribe_chain); callers `main.py:4862-4880, 1612-1621`.
**Problem:** `subscribe_chain` awaits `_do_subscribe_chain` unguarded; `_do_subscribe_chain` re-raises any exception. The discovery-retry loop, spot-recalibration loop and wildcard trade subscription are all created AFTER that call, so any transient failure (NATS publish error, malformed discovery reply, timeout-window exception) propagates to `main.py`, which merely sets a degraded status. The retry loop that exists precisely for empty-discovery never starts on the exception path. Worst case is the roll path: `on_contract_roll` first clears subscriptions/quotes/expiry, then calls subscribe_chain — an exception there leaves the feed connected but permanently empty (bridge-restart resubscribe iterates the now-empty `_subscribed_symbols`, a no-op) until process restart or the next roll ~2 months later.
**Impact:** Options self-heal from one-shot subscribe failures instead of silently losing GEX/UOA for the remainder of a deployment; roll-day transients stop being able to blank the options suite for weeks.
**Fix:** Wrap `_do_subscribe_chain` in try/except, log and fall through so the discovery-retry task-creation condition (discovery_empty OR not subscribed) is always evaluated; also treat `_last_error`-set-with-no-subscriptions as a retry trigger.
**Sources:** FABLE · **Verify (GPT-5.5):** Confirmed — `subscribe_chain` awaits `_do_subscribe_chain` before creating the wildcard/recalibration/retry tasks; `_do_subscribe_chain` catches, sets `_last_error`, publishes status, and re-raises; `on_contract_roll` clears state before calling subscribe_chain and installs no retry if it raises; `resubscribe_after_bridge_restart` then has no subscribed symbols to replay.

---

#### `uoa-single-classification-per-trade` — UOA drops secondary classifications on the highest-value trades
**medium · options · CONFIRMED** · `adds_capability`
**Location:** `options/uoa/detector.py:187` (process_trade), `:231` (block-first early return), `:377` (in-code TODO acknowledges the loss).
**Problem:** `process_trade` checks block trade first and returns immediately if it fires, then short-dated OTM, then volume spike. A large short-dated-OTM block is persisted only as BLOCK_TRADE; SHORT_DATED_OTM and volume-spike context are lost. The in-code TODO explicitly acknowledges this.
**Impact:** The detector under-describes the trades that should carry the most information: large premium, short expiry, OTM flow. AI context, Telegram alerts and persisted UOA calibration undercount short-dated OTM activity and cannot distinguish ordinary blocks from more directional weekly/0DTE risk.
**Fix:** Change the detector boundary to return a list of UOAEvent objects (or one event with explicit classification flags). Publish and persist each distinct classification while keeping alert rate-limiting downstream in UOASignalProvider, not by suppressing detector evidence.
**Sources:** GPT · **Verify (Opus 4.8):** Verified real. `process_trade` (230-250) checks block first and returns, then short-dated OTM, then volume spike — only the first event is returned per trade; `main.py:1687-1689` publishes just that single event, so secondary classifications are lost at emission/persist. The in-code TODO is at lines 231-232 (finding's `:377` cite is the `check_short_dated_otm` def line — minor miscite). Substance fully holds.

---

#### `snapshot-uoa-adapter-unwired` — snapshot-only options feeds never produce UOA despite retaining an adapter
**medium · options · CONFIRMED** · `adds_capability`
**Location:** `main.py:1624, :1628, :3033` (OptionsEngine constructed without a `uoa_adapter`); `options/engine.py:72` (accepts `uoa_adapter`).
**Problem:** OptionsEngine accepts a `uoa_adapter` and the comment says `UOASnapshotAdapter` is retained for snapshot-only feeds, and OIC polling is scheduled for non-streaming feeds — yet `main.py` constructs OptionsEngine without one, and the adapter is never instantiated or passed.
**Impact:** With `OPTIONS_PROVIDER=oic`, the system can still compute snapshots/GEX/hedging pressure, but UOA is silently absent. The fallback provider loses options-flow context entirely instead of degrading to the documented VOLUME_SPIKE-only path.
**Fix:** For non-streaming feeds, either wire `UOASnapshotAdapter` into OptionsEngine with explicit "volume-spike only" status and the same EventBus path, or deliberately remove the retained-path claim and surface UOA unavailable in provider status. If wired, decide how it shares (or not) ADVFetcher state with the live trade detector.
**Sources:** GPT · **Verify (Opus 4.8):** Verified real. `main.py:1628-1634` constructs OptionsEngine without a `uoa_adapter`; OIC is a supported non-streaming provider and `main.py:3035-3037` schedules `options.run()` for it. `engine.run()` contains NO uoa_adapter hook at all — only `run_stream()` references `self.uoa_adapter` — so under `OPTIONS_PROVIDER=oic` UOA is entirely absent. Minor imprecision: the finding says `run()/run_stream()` contain snapshot-adapter hooks but `run()` has none, which makes the gap worse. Dormant in the current NATS prod config but real for the supported OIC path.

---

#### `uoa-events-lack-source-identity` — persisted UOA events have no source trade identity and can be silently dropped
**medium · options · CONFIRMED**
**Location:** `options/uoa/types.py:52, :97` (OptionTrade/UOAEvent carry no id); `options/feeds/nats_options_feed.py:1371` (OptionTrade rebuilt from NATS, source id discarded); `core/models.py:597, :882` (uoa_events PK = ts,symbol,signal_type); `recorder/batch_writer.py:232` (ON CONFLICT DO NOTHING).
**Problem:** OptionTrade and UOAEvent carry no trade_id/event_id. The `uoa_events` PK is only `(ts, symbol, signal_type)` and BatchWriter uses ON CONFLICT DO NOTHING. Raw `options_trades` has a trade_id, but the UOA path rebuilds OptionTrade from the NATS message and discards source identity.
**Impact:** Two distinct UOA events for the same symbol/type at the same exchange timestamp collide and one is silently lost. Even without a collision, operators cannot trace a UOA event back to the raw options tape for audit, replay or threshold calibration.
**Fix:** Add a `source_trade_id`/`event_id` at the OptionTrade/UOAEvent boundary, derived once from NATS tick fields and shared with raw `options_trades`. Use that identity in the uoa_events key or a unique constraint. For aggregate volume-spike events, reference the triggering trade id and threshold bucket.
**Sources:** GPT · **Verify (Opus 4.8):** Verified real. No id on either type; PK `(ts,symbol,signal_type)`; `batch_writer.py:232` DO NOTHING for all tables except uoa_adv_state; block/short-dated events use the exchange trade ts, so two same-type prints on one symbol at the same exchange timestamp collide and one is dropped. Raw `options_trades` trade_id is locally synthesized (`symbol:sec:seq`) and not shared with the UOA path. Minor nuance: the NATS tick has no native trade_id, so "discards source identity" at `:1371` is slightly imprecise, but the collision + no-traceability gap is fully verified.

---

#### `signal-lifecycle-history-unpersisted` — signal lifecycle transitions (TARGET_HIT/STOP_HIT/REVERSED) are never persisted as history; only the final mutated payload survives
**medium · storage · CONFIRMED** · `adds_capability`
**Location:** `ai/orchestrator.py:2750-2795` (`target['hit']=True` and status flips carry no timestamps); `signals/repository.py:86-123` (`update_signal_payload` overwrites JSON in place); `core/models.py:289-319` (PG `signal_updates`/`signal_outcomes` dormant, zero writers).
**Problem:** SignalUpdated events carry a timestamp, target_index and update_type, reach Telegram and the WS feed, and are then dropped: no SQLite table stores them, and the Postgres `signal_updates`/`signal_outcomes` tables are writerless legacy. `check_signal_levels` mutates the in-memory payload and `update_signal_payload()` overwrites the stored JSON — losing WHEN each target hit, in what order relative to the stop, and at what price. The charter's storage goal explicitly names "signals + their lifecycle"; today the lifecycle timeline exists only in Telegram scrollback.
**Impact:** Signal-quality calibration (win rate by tier/trigger, time-to-target, stop-before-target sequencing, MFE/MAE approximations) is the highest-value feedback loop for a decision-support engine and currently cannot be computed from storage. Persisting ~5 small columns per transition makes outcome analytics possible retroactively from day one of booksmart-data.
**Fix:** Add a `signal_events` table (signal_code, event_type, target_index, price, ts; writer: the SignalUpdated persist path via the async writer; readers: signal_lab outcome calibration, `/signal_stats`, weekly digest). Also stamp `hit_at` into the payload targets as belt-and-braces. Then drop the dormant PG signals/signal_updates/signal_outcomes/rd_performance tables (approval-gated — AG-2).
**Sources:** FABLE · **Verify (GPT-5.5):** Confirmed — `check_signal_levels` mutates only `signal['status']` and `target['hit']`, publishes SignalUpdated, then persists via `update_signal_payload` which overwrites the SQLite `signals.payload` JSON in place with no append/history table. The REVERSED path likewise sets `prior['status']='INVALIDATED'`, persists the mutated payload, then publishes. The Postgres SignalUpdate/SignalOutcome models exist but no writer path was found; BatchWriter has no signal_updates/signal_outcomes key.

---

#### `schema-tells-lies` — seven writerless tables kept, NOT NULL analytics columns filled with hardcoded zeros, dead columns that can never be written
**medium · storage · CONFIRMED** · `proposes_decision_change`
**Location:** `core/models.py:147-174` (liquidity_markers/max_liquidity_levels legacy), `:249-261` (absorption_at_levels), `:264-340` (PG signals family, rd_performance), `:843-850` (session_cvd buy/sell hardcoded 0), `:768-783` (hedging mapper vs oi_shift_score/snapshot_id columns); `0013_data_repository.py:69-74` (reconciles only 4 of the plan's 6 dormant tables).
**Problem:** The schema asserts things the pipeline never delivers: (1) `session_cvd.session_buy_volume`/`session_sell_volume` are NOT NULL and written as literal 0 because DeltaUpdate carries no such fields — and per its own docstring the `session_cvd` value is actually killzone-reset CVD, so both the column names and the table name mislead; (2) `hedging_pressure.oi_shift_score`/`snapshot_id` exist but HedgingPressureUpdate has no such fields → permanently NULL; (3) `liquidity_markers`, `max_liquidity_levels`, `absorption_at_levels`, and the PG signals/signal_updates/signal_outcomes/rd_performance family are writerless, and 0013 silently skipped the plan's promised reconciliation of `liquidity_markers`/`absorption_at_levels`.
**Impact:** Schema quality IS data quality: fake zeros in NOT NULL columns will silently corrupt the first analysis that trusts them, and seven dead tables inflate every migration, backup and inventory pass.
**Fix:** In booksmart-data: (a) make session buy/sell columns nullable-and-NULL or populate from the tracker (it has the data), and rename to `killzone_cvd` or document the semantics; (b) drop the dead hedging columns (AG-5); (c) drop all seven writerless tables — each an approval-gated data-disposal decision (AG-2/AG-3/AG-4). They are empty or near-empty so disposal risk is nil, but approval is the rule.
**Sources:** FABLE · **Verify (GPT-5.5):** Confirmed — SessionCVDModel requires buy/sell volume NOT NULL while the mapper writes both as literal 0 and DeltaUpdate has no such fields; HedgingPressureModel has oi_shift_score/snapshot_id but the update type lacks them; BatchWriter maps liquidity_dynamics/key_levels/regimes but not liquidity_markers/max_liquidity_levels/absorption_at_levels/signals/signal_updates/signal_outcomes/rd_performance, and no production writers were found; migration 0013 reconciles only 4 tables.

---

#### `no-backup-story` — no pg_dump/WAL archiving job, and the SQLite file cannot be safely copied while prod runs
**medium · storage · CONFIRMED** · `adds_capability`
**Location:** `docker-compose.yml:63-77` (timescaledb bind mount only); repo-wide (no backup script/service/cron exists; verified by glob/grep).
**Problem:** Everything the system has ever produced lives on one disk: `D:/booksmart-data` holds both pgdata and `options.db`, with no dump job, no WAL archiving, no snapshot script, and no documented restore procedure. The SQLite side is worse than unbacked-up: the standing rule ("never open prod `.db` while prod runs", born from the DB-Browser reader-lock crash-loop) also forbids naive hot copies, and no VACUUM INTO/backup-API job exists. The 3-table corruption already proved restores are ad-hoc rebuild scripts under pressure.
**Impact:** A single disk failure or file corruption loses the master historical repository, all signals/attempts (the calibration corpus), and all options history. A nightly `pg_dump` of the small schemas plus periodic base backup is cheap insurance; consolidating app-state into Postgres makes ONE backup mechanism cover everything.
**Fix:** Add a scheduled dump job (compose one-shot or host task): nightly `pg_dump` of the booksmart DB (schemas small once raw hypertables are excluded/dumped weekly), retained N days on a different volume than D:. Fold "backup story" into the booksmart-data plan; after cutover, SQLite backup becomes moot (decommission).
**Sources:** FABLE · **Verify (Opus 4.8, fallback):** Verified — timescaledb is a bind mount only; no backup/dump/WAL/cron service in any compose and no backup/dump script in scripts/ or deploy/ (repo-wide grep for pg_dump/backup/WAL/pgbackrest/wal-g/barman found only council files, docs, and one unrelated token). pgdata and options.db share disk D:. Genuine operational gap; correctly located; this is an `adds_capability` planning item rather than a code defect.

---

#### `mbp-snapshots-unconsumed` — mbp_snapshots captured, compressed and retained 90d with zero readers, costing event-loop decode CPU now
**medium · storage · CONFIRMED** · `proposes_decision_change`
**Location:** `recorder/capture.py:155-274,304` (writer); `0013_data_repository.py:362-363` (90d retention).
**Problem:** The recorder decodes and throttles every MBP message to persist `mbp_snapshots` at 1/s/instrument, retained 90 days. Nothing reads it: not the seeder (D8/N8 defer book replay to v2 — liquidity is not replayable), not the orchestrator, not the AI, not the WS. Grep confirms `MbpSnapshotModel`/`mbp_snapshots` have no reader in src or scripts.
**Impact:** ~83k rows/day stored + compressed + retained 90d for zero consumers, plus per-message msgpack decode CPU on (or shared with) the hot path — all for a v2 book-replay feature that is not built. Pure disk and CPU waste under the disk constraint.
**Fix:** Gate MBP capture behind an explicit off-by-default flag (or drop it) until the book-replay consumer exists; if kept for future forensics, cut retention to a few days. Do not carry `mbp_snapshots` into booksmart-data unconsumed (AG-10).
**Sources:** OPUS · **Verify (GPT-5.5):** Confirmed — the recorder always subscribes `rithmic.mbp.>`, `_on_mbp_message` samples one row per second per instrument, `_emit_mbp_row` writes `mbp_snapshots`; migration 0013 creates it with compression + 90-day retention. A scoped search found `MbpSnapshotModel`/`mbp_snapshots` only in model, migration, batch writer, recorder, monitoring config, and tests; no source or script reads MBP rows.

---

#### `bbo-retention-oversized` — bbo_quotes (highest row-rate table) retained 90d for a reader that needs only the last 10 minutes
**medium · storage · CONFIRMED** · `proposes_decision_change`
**Location:** `0013_data_repository.py:359-360` (90d retention); `backfill/seeder.py:344-349` (sole reader, 10-min window).
**Problem:** `bbo_quotes` is the dominant-volume capture table (~0.5-2M rows/day). Its only consumer is the program-detector warm-seed, which reads the last 10 minutes (`_load_bbo_rows` over `_PROGRAM_WINDOW=10m`). Retention is 90 days.
**Impact:** Up to ~90M+ rows retained to serve a 10-minute read window — the single largest avoidable disk consumer in the store, against a near-full disk. The 90d value was chosen for a backtesting use (N5/N6) that is an explicit non-goal.
**Fix:** Shorten `bbo_quotes` retention to ~7-14d (still 1000× the reader's need) unless/until the backtesting non-goal is greenlit; wire it into the reconcile job so it is env-tunable (AG-11).
**Sources:** OPUS · **Verify (Opus 4.8, fallback — same-family, softest provenance):** Verified — 0013:359-360 adds 90-day retention; sole reader `seeder._load_bbo_rows` over `_PROGRAM_WINDOW=10m`; no other ORM or raw-SQL `FROM bbo_quotes` reader in src. Genuine over-provisioning of the highest-rate table for a 10-minute read window; correctly located; `proposes_decision_change` tuning.

---

#### `backfill-vs-compression-overlap` — compress_after (3d) does not exceed backfill lookback (3d); routine/deep backfill can target compressed chunks and permanently strand gaps
**medium · storage · CONFIRMED** · `proposes_decision_change`
**Location:** `0013_data_repository.py:356-357` (trades compress 3d); `backfill/orchestrator.py:426-441,457`; `feeds/bars/repository.py:145` (DO UPDATE upsert).
**Problem:** trades/minute_bars compress after 3 days; `BACKFILL_LOOKBACK_DAYS` defaults to 3. A gap at the tail of the lookback window, or the Phase-G one-time deep backfill (90d minute bars / 14d VP trades), writes history into chunks at/after the 3-day compression edge. `minute_bars` uses `on_conflict_do_update` — the operation most constrained on compressed chunks and version-sensitive on `latest-pg16`. `_write_minute_bars`/`_write_synthetic_trades` treat any partial/failed write as a hard failure (raise), so the chunk is abandoned and the gap is retained with no successful path to ever fill it.
**Impact:** Silent, permanent coverage holes for any gap older than the compression edge; the deep-backfill re-run story is broken. Severity of the mechanism depends on the running Timescale version, but the fix removes the version dependency entirely.
**Fix:** Set `compress_after` strictly greater than `BACKFILL_LOOKBACK_DAYS` plus margin (e.g. compress after 7-14d) so routine backfill never overlaps compressed chunks; run the one-time deep backfill before compression policies are active, or decompress the target range first.
**Sources:** OPUS · **Verify (Opus 4.8, fallback — same-family, softest provenance):** Verified — compress_after is 3d for trades and minute_bars, equal to `BACKFILL_LOOKBACK_DAYS` default 3, not strictly greater; `_write_minute_bars` raises on any partial write and coverage is only inserted after success, so a failed upsert into a compressed chunk strands the gap with no fill path. Whether the upsert actually fails is Timescale-version-conditional (the finding acknowledges this); the fix (compress_after > lookback + margin) is a sound version-independent hardening. Correctly located.

---

#### `emitted-alerts-not-persisted` — some emitted detector alerts are still Telegram-only (FlowAbsorptionEvent, UOAAlert)
**medium · storage · CONFIRMED** · `adds_capability`
**Location:** `main.py:1001,1008,1135` (FlowAbsorptionEvent subscribed for broadcast with no persistence handler; UOAAlert emitted via UOASignalProvider callbacks and broadcast, while only the lower-level UOAEvent is persisted).
**Problem:** `FlowAbsorptionEvent` is subscribed for Telegram broadcast but has no persistence handler. `UOAAlert` is emitted through UOASignalProvider callbacks and broadcast to Telegram, while only the lower-level UOAEvent is persisted.
**Impact:** The persisted record cannot reproduce the actual alert stream operators saw. Alert classification, delivery timing, rate-limit behavior and flow-absorption context are lost, weakening calibration, incident review and AI prompt auditability.
**Fix:** Persist emitted alert-level products as structured rows — either dedicated `flow_absorption_events` and `uoa_alerts` tables or a typed `derived_alerts` table with source event references, classification fields, delivery state and timestamps. Give each table an explicit backend reader (signal calibration, daily digest, replay/audit).
**Sources:** GPT · **Verify (Opus 4.8):** Verified real. `main.py` subscribes FlowAbsorptionEvent only to `on_flow_absorption` (1135), whose body only calls `bot.broadcast_absorption` — no `_persist_flow_absorption` handler and no flow_absorption table (unlike every other event, which has both broadcast and persist subscribers). UOAAlert via `on_uoa_alert` only broadcasts; only the lower-level UOAEvent is persisted (`_persist_uoa`). The exact Telegram alert stream is not stored. Completeness gap, accurately described.

---

#### `weekly-expiry-heuristic-fallback` — weekly options fall back to the MONTHLY third-Friday expiry in the unknown-root and seeder-replay paths; wrong DTE latched into UOA state after restarts
**low · options · CONFIRMED**
**Location:** `options/feeds/nats_options_feed.py:1199-1213` (`_resolve_expiry` fallback); `backfill/seeder.py:557-562` (replay uses monthly resolver for all symbols); `options/uoa/adv_fetcher.py:416-428` (same monthly-only parse).
**Problem:** `_resolve_expiry` falls back to `resolve_option_expiration(month, year_digit)` — the monthly OG third Friday — for any root absent from `_expiry_by_root`, and the boot-time seeder replays the ENTIRE current session's `options_trades` through the UOA detector using that monthly heuristic for every symbol, weeklies included (discovery has not populated the expiry map at seed time). GC weeklies expire nearly every weekday, so after a mid-session restart a Friday weekly expiring TODAY is replayed with an expiry up to ~2 weeks out; `SymbolState.expiry` is latched at first sight and never corrected, so every VOLUME_SPIKE on those symbols carries the wrong expiry/dte for the rest of the session. The week digit and weekday family needed for the true weekly expiry are already returned by `parse_option_symbol` — the fallback just ignores them.
**Impact:** Correct dte/expiry on UOA events for weekly families (the bulk of short-dated GC flow) after restarts and on the wildcard tap, so short-DTE conviction bumps and AI-context [NdTE] tags reflect reality.
**Fix:** Compute weekly expiries exactly in the fallback (from `parse_option_symbol`'s week + family → nth-week weekday of the contract month → `expiry_datetime_utc`); in the seeder prefer the same computation (or defer UOA replay until after discovery populates `_expiry_by_root`); also update `state.expiry` when a later trade carries a differing resolved expiry.
**Sources:** FABLE · **Verify (GPT-5.5):** Confirmed — `_resolve_expiry` falls back to monthly third-Friday logic whenever `_expiry_by_root` lacks the root; `ReplaySeeder._seed_uoa` parses every replayed row and calls the monthly resolver; `ADVFetcher._parse_option_symbol` also resolves weekly-capable symbols with the monthly helper; `process_trade`/`process_quote_update` only set `SymbolState.expiry` at state creation and do not refresh it, so an initial replay/fallback expiry stays latched.

---

#### `detector-dte-floored` — detector _calculate_dte is intraday-floored, disagreeing with the engine's calendar DTE and loosening the short-dated gate
**low · options · CONFIRMED**
**Location:** `options/uoa/detector.py:664-670` (`_calculate_dte` via `timedelta.days`); contrast `options/engine.py:656-666` (`_bucket_dte` calendar-date diff, doc: "must not be reused").
**Problem:** `_calculate_dte` returns `(expiry-now).days`, which floors by the intraday remainder. The engine deliberately uses a calendar-date diff and its docstring warns the UOA helper "must not be reused". A 3-calendar-day option that is <72h away floors to dte=2 and passes the `short_dated max_dte<=2` gate; the dte carried on every UOAEvent (urgency conviction bump + display) is also up to a day low.
**Impact:** Slight over-inclusion of 3-DTE options as SHORT_DATED_OTM and a small upward conviction bias for near-dated flow; emitted/displayed dte can read one day short. Low magnitude but a real, self-inconsistent DTE definition the engine explicitly cautions against.
**Fix:** Use the same calendar-date DTE as `engine._bucket_dte` in the detector (a shared helper), so DTE semantics match across the suite.
**Sources:** OPUS · **Verify (GPT-5.5):** Confirmed — `_calculate_dte` computes `expiry - now` and returns `delta.days` (intraday-floored); `_bucket_dte` uses `expiration.date() - ref.date()` and its docstring says the UOA helper must not be reused; `check_short_dated_otm`, block events, and volume spike events all use the detector helper, so UOA DTE can be one calendar day lower and pass the `max_dte <= 2` gate earlier than calendar-DTE semantics.

---

#### `uoa-adv-session-premium-unread` — uoa_adv_state.session_premium is persisted but never read
**low · options · CONFIRMED** · `proposes_decision_change`
**Location:** `main.py:3213-3228` (export incl. session_premium); `options/uoa/adv_fetcher.py:484-495` (`restore_state` loads it), `:162-176` (`_rolling_adv` uses volume only).
**Problem:** The EOD job records `session_premium` into `uoa_adv_state` and `restore_state` reads it back into `_daily_volumes` tuples, but the rolling-ADV computation uses only volume. No consumer reads `session_premium`.
**Impact:** An unconsumed persisted field — minor storage cost, but exactly the kind of column the booksmart-data rule ("every field names its reader or it does not go in the schema") is meant to catch.
**Fix:** Give it a reader (premium/notional ADV baselines) or omit `session_premium` from `uoa_adv_state` in booksmart-data.
**Sources:** OPUS · **Verify (GPT-5.5):** Confirmed — `record_uoa_daily_volumes` exports session_premium into `uoa_adv_state` and `restore_state` passes it back into `record_daily_volume`, but `_rolling_adv` and `_fetch_rolling_baseline` destructure rows as `(date, volume, _premium)` and use only volume; no searched consumer uses the restored premium.

---

#### `buckets-redundant-greeks` — _compute_buckets re-solves IV and re-runs the zero-gamma profile for up to 5 overlapping chain views per run
**low · options · CONFIRMED**
**Location:** `options/engine.py:668-707` (`_compute_buckets`) → `:219-263` (`_calculate_from_chain` re-enrich per subset) + `:422-487` (`_zero_gamma_profile` per bucket).
**Problem:** Each run computes the "all" snapshot, then `_compute_buckets` runs the full stateless `_calculate_from_chain` (re-enriching every quote via Newton-Raphson IV) plus `_compute_hedging_pressure` for 0dte/1dte/weekly/monthly/all — the weekly+monthly views together re-cover the whole chain and "all" re-covers it a third time, so greeks are solved ~2-3× redundantly and the 201-level zero-gamma profile is recomputed per non-empty bucket.
**Impact:** Wasted CPU each 30-min run. Off the event loop (`asyncio.to_thread`) so it does not block the hot path and is not incorrect — hence low — but avoidable work flagged as "earn its complexity".
**Fix:** Enrich the full chain once, cache per-symbol greeks, and have the bucket views filter the already-enriched quotes instead of re-solving IV; optionally skip per-bucket zero-gamma unless a consumer reads it.
**Sources:** OPUS · **Verify (GPT-5.5):** Confirmed — `run`/`run_stream` compute a top-level `_calculate_from_chain` first, then `_compute_buckets` creates overlapping subsets and calls `_calculate_from_chain` + `_compute_hedging_pressure` for each non-empty bucket; `_calculate_from_chain` enriches quotes via `GreeksCalculator.enrich_quote` when the feed does not provide greeks, then calls `_zero_gamma_profile`. Tests assert the repeated-call behavior. Real performance inefficiency, conditional on feeds that do not already provide greeks.

---

#### `bbo-tie-first-write-wins` — bbo_quotes PK (ts,instrument) + ON CONFLICT DO NOTHING keeps the OLDEST same-microsecond quote (plan specified last-write-wins)
**low · storage · CONFIRMED**
**Location:** `0013_data_repository.py:155-172` (PK); `recorder/batch_writer.py:232` (on_conflict_do_nothing default path — only uoa_adv_state uses do_update).
**Problem:** Plan §5.1 specified same-microsecond BBO ties resolve last-write-wins via upsert; the implementation uses DO NOTHING, so when Rithmic delivers multiple BBO updates with identical ssboe+usecs (bursts in the same packet), the FIRST row wins and the newer book state is dropped. The archived top-of-book at burst moments — exactly when programs/absorption context matters — is stale by one or more updates.
**Impact:** Marginal but real replay-fidelity loss for the buy/sell-program seeding path (the only `bbo_quotes` reader). Cheap to fix; brings the writer in line with its own spec.
**Fix:** For `bbo_quotes` only, switch the BatchWriter statement to `on_conflict_do_update` overwriting bid/ask/sizes (dedupe same-PK rows within each batch first, keeping the last, to avoid "cannot affect row a second time").
**Sources:** FABLE · **Verify (Opus 4.8, fallback):** Verified — batch_writer uses DO NOTHING for every table except uoa_adv_state, so bbo_quotes ties resolve first/oldest-row-wins; PK `(ts, instrument)`; the plan explicitly specifies same-µs ties are last-write-wins, so DO NOTHING is a genuine spec deviation. bbo ts is microsecond-precision, so same-µs burst collisions are the realistic (if uncommon) trigger. Correctly located; low severity as stated.

---

#### `recorder-global-side-inference` — CaptureRecorder side-inference state is global, not per-instrument; multi-symbol capture would cross-contaminate trade sides
**low · storage · CONFIRMED**
**Location:** `recorder/capture.py:74-78` (`_last_trade_price`/`_last_trade_side`/`_last_bbo_bid`/`_last_bbo_ask`), `:311-325` (`_infer_trade_side`).
**Problem:** The recorder wildcard-subscribes `rithmic.trade.>`/`rithmic.bbo.>` (all instruments) but keeps ONE set of last-price/last-side/BBO fields. When `aggressor=0`, `_infer_trade_side` compares against whatever instrument last updated those fields. Harmless today (single GC subscription) but it violates plan decision D9 ("no GC-specific assumptions; storage must not fight multi-symbol") inside the component that feeds the master trades archive — the first added symbol silently poisons side attribution for both.
**Impact:** Prevents a subtle, hard-to-detect data-quality corruption the day `RITHMIC_INSTRUMENTS` grows a second symbol; sides drive CVD/delta/SVI seeding.
**Fix:** Key the four inference fields by instrument (`dict[str, ...]`); ~10 lines, one test with interleaved symbols.
**Sources:** FABLE · **Verify (GPT-5.5):** Confirmed — the recorder subscribes wildcard `rithmic.trade.>`/`rithmic.bbo.>` while the side-inference context is a single set of instance fields; `_trade_row` calls `_infer_trade_side(price)` for `aggressor == 0` without passing the symbol, and `_bbo_row` updates the global BBO fields without instrument keying, so interleaved symbols share inference context.

---

#### `coverage-negative-id-scheme` — CoverageTracker's client-generated negative BIGSERIAL ids are a fragile workaround for a missing natural key
**low · storage · CONFIRMED** · `proposes_decision_change`
**Location:** `recorder/coverage.py:28-46` (`id=-microsecond-counter`), `:61-94` (insert + UPDATE-by-id); `0013_data_repository.py:229-246` (BIGSERIAL PK, no unique constraint).
**Problem:** To avoid a round-trip, the tracker invents negative ids (negated microsecond counter) for `data_coverage` inserts and later UPDATEs by that id. It works, but a dropped/failed insert makes every subsequent update a silent 0-row no-op; two processes writing the same DB can collide; and the table has no uniqueness on `(data_type, instrument, start_ts, source)` so duplicates are structurally possible. The natural-key design is strictly simpler and self-healing.
**Impact:** Fewer failure modes in the ledger that `coverage-ledger-not-coupled-to-committed-writes` already shows is fragile; simpler code (drops the id counter and the UPDATE-by-id special case in BatchWriter).
**Fix:** In booksmart-data give `data_coverage` a unique key `(data_type, instrument, start_ts, source)` and have the tracker upsert `end_ts` via ON CONFLICT DO UPDATE keyed on that natural key — no client ids, no UPDATE-by-id path.
**Sources:** FABLE · **Verify (GPT-5.5):** Confirmed — CoverageTracker opens intervals with negative client-generated ids and enqueues `data_coverage_update` rows keyed only by that id; `_write_insert` uses generic ON CONFLICT DO NOTHING for `data_coverage` and `_write_coverage_updates` performs UPDATE ... WHERE id = :coverage_id without checking rowcount; migration 0013 defines only BIGSERIAL PK plus a non-unique lookup index, so there is no natural uniqueness constraint.

---

#### `timescale-floating-tag` — timescaledb image uses floating tag latest-pg16; policy SQL and compressed-chunk DML validated against a moving target
**low · storage · CONFIRMED**
**Location:** `docker-compose.yml:64`.
**Problem:** Migration 0013's compression/retention policy SQL and the backfill path's upserts into compressed chunks depend on TimescaleDB version behavior that has changed across 2.x releases. `latest-pg16` means any image pull (new host, dev rebuild, disaster recovery) can silently jump Timescale versions, changing exactly these semantics — and the crash-loop history shows deploys here are sensitive to storage-layer drift.
**Impact:** Pinning removes a whole class of "worked yesterday" deploy surprises for near-zero cost; matters more once booksmart-data adds more policy-managed tables.
**Fix:** Pin to the exact tested version (e.g. `timescale/timescaledb:2.x.y-pg16`), record it in the deploy runbook, and treat Timescale upgrades as deliberate migrations with the scratch-container rehearsal 0013 already prescribes.
**Sources:** FABLE · **Verify (Opus 4.8, fallback):** Verified — compose pins `image: timescale/timescaledb:latest-pg16`, a floating tag. Factually correct and correctly located; low-severity reproducibility concern that directly compounds the version-sensitive compressed-chunk upsert semantics flagged in `backfill-vs-compression-overlap`.

---

#### `migration-ddl-untested-against-timescale` — migration 0013's TimescaleDB DDL (hypertable/compression/retention) is never applied in tests
**low · storage · CONFIRMED**
**Location:** `tests/test_migration_0013.py` (model-metadata asserts only); `0013_data_repository.py:105-378`.
**Problem:** The storage tests run against SQLite and assert model metadata (tablenames/PKs); they never execute `create_hypertable`/`add_compression_policy`/`add_retention_policy`, and the coverage-audit/reconcile tests use mocked `timescaledb_information.jobs`. So the migration's Timescale-specific SQL and its interaction with compression (ON CONFLICT into compressed chunks, segmentby validity, retention config key shape read back by `reconcile_retention_policies`) are unverified by CI. The 2026-06-15 96× crash-loop was exactly an unapplied/failed migration.
**Impact:** Migration/policy regressions are caught only at deploy time by manual scratch-container rehearsal, on the historically most dangerous surface.
**Fix:** Add a CI job that runs `alembic upgrade head` + downgrade + re-upgrade against a throwaway `timescale/timescaledb` container (matching prod image) and asserts the policies land in `timescaledb_information.jobs`. Cheap insurance for the store's worst failure class.
**Sources:** OPUS · **Verify (GPT-5.5):** Confirmed — `test_migration_0013.py` asserts SQLAlchemy metadata and constants/strings only and states it does not connect to a live database; other tests inspect strings or mock `timescaledb_information.jobs`; none applies Alembic 0013 to a TimescaleDB instance or validates create_hypertable/compression/retention. The repository also has no `.github` workflow directory in this checkout, so no CI job is present.

---

#### `setup-db-wrong-sqlite-schema` — setup_db.py can create Postgres-shaped tables inside the SQLite app-state file
**low · storage · CONFIRMED**
**Location:** `scripts/setup_db.py:11` (init SQLite engine, import core Base, `create_all`).
**Problem:** The setup script initializes a SQLite engine, imports the shared Postgres Base and core models, then calls `Base.metadata.create_all(engine)`. It does not initialize OptionsBase or BriefsBase through the runtime path.
**Impact:** Run against a clean `options.db`, it can create tables such as `signals` with the Postgres model shape. Runtime `create_all` then skips the intended SQLite table, and later `ensure-column` helpers cannot safely repair missing NOT-NULL columns — an operator footgun that can silently poison the legacy store during recovery or onboarding.
**Fix:** Retire or split the script: Postgres setup = `alembic upgrade head`; SQLite legacy setup calls `init_sqlite`, `create_options_tables`, `create_briefs_tables` only, and warns never to touch a live production `.db`.
**Sources:** GPT · **Verify (Opus 4.8):** Verified real (operator footgun). `setup_db.py:26` calls `Base.metadata.create_all(sqlite_engine)` after importing core models, creating core/Postgres-shaped tables into the SQLite file; never calls `create_options_tables`/`create_briefs_tables`. Confirmed name collision: `signals` is defined on BOTH the core Base (NOT-NULL ai_provider/ai_model, JSONB targets, FKs) and the SQLite BriefsBase (NOT-NULL payload/generated_at) — radically different shapes; on a clean options.db setup_db pre-creates the wrong shape, runtime `create_briefs_tables` skips it, and `ensure_signal_columns` refuses to add the NOT-NULL columns → `save_signal` inserts would fail. Mechanism confirmed.

---

### 2c. UNVERIFIED — needs manual confirmation (0)

**None.** Every singleton was confirmed by a second family at the code level; no finding survived reconciliation only to fail cross-examination into an unverifiable state. (The softest-provenance items are the 4 Opus-on-Opus CONFIRMED findings called out in §1 — they are code-verified but same-family and warrant a cross-family glance before build.)

---

## 3. booksmart-data Design

Consolidation of the three families' storage verdicts and design sketches into one. Where they diverged, §3.7 states the disagreement and the recommendation; divergences are absorbed inline below.

### 3.1 Engine decision — is SQLite still right?

**No. SQLite is no longer the right engine for the app-state / derived-data store.** booksmart-data lands as a **new Postgres schema `booksmart_data` inside the existing TimescaleDB instance and `booksmart` database**, managed by the **same Alembic chain (0014+)**, with **all writers async** via the existing `get_pg_session` / `BatchWriter` discipline. **`options.db` retires from the app-state path entirely** (no hybrid).

**The cross-family vote: 3 of 3 families agree — unanimous.** Fable, Opus and GPT-5.5 each independently reached "SQLite is NOT still right → Postgres schema in the existing Timescale instance". This is the strongest-corroborated conclusion in the audit (`retire-sqlite-app-state-for-postgres`, CORROBORATED by all three).

**Did the Postgres-schema-in-Timescale prior hold?** **Yes — confirmed by the code-level inventory, not merely assumed.** The confirming evidence all three families converged on:
1. **Concurrent writers already collide.** The options engine commits ~1,120-row transactions from a worker thread (`options/engine.py:913`) into the same file the event loop writes synchronously, with `busy_timeout=5000` as the collision budget. WAL protects readers, not writer-vs-writer serialization; worst case the feed hot path (`check_signal_levels → update_signal_payload`) blocks. Postgres arbitrates this natively over TCP.
2. **The engine cannot serve its own read demand.** Live AI reads in-memory state (correct — keep). The legitimate storage readers are boot rehydration plus **host-side analysis tools** (`signal_lab`, `eval_macro_briefs`) that must open the `.db` read-only across a Docker bind mount. WAL SQLite over Docker Desktop file sharing is exactly the mechanism behind the **DB-Browser reader-lock crash-loop (2026-06-18)** and the standing "never open prod `.db`" rule. Postgres serves host tools over the already-published `localhost:5432` with zero risk to prod.
3. **Retention is dead and broken on SQLite.** `purge_old_data` has zero callers; the Core-delete + `ondelete=CASCADE` with `PRAGMA foreign_keys` never enabled produces orphans. Timescale has working declarative policies + the existing weekly reconcile job.
4. **Operational history is one-sided.** The 3-table corruption, the reader-lock crash-loop, and the no-safe-hot-copy backup story are all SQLite-file-in-bind-mount pathologies. Postgres in this stack has none on record (its one incident, the 0011-stuck deploy, was migration gating — since fixed in `deploy.ps1`).
5. **Volume argues _for_ Postgres.** booksmart-data is ~10-25 MB/day, trivial next to the instance's existing ~500k rows/day of delta metrics. The volume is **too small to justify a second engine's operational surface** — the "write volume doesn't warrant Postgres" refutation fails in the opposite direction.

**Same-instance, same-database, separate schema — the prior held on placement too.** Fable and Opus place it firmly as a schema in the existing `booksmart` DB; GPT-5.5 agrees "unless operational isolation requires a separate database." **Recommendation: schema in the existing database.** Fable's rebuttal is decisive — calibration queries need cross-joins (`level_reactions × trades`, `signal_events × minute_bars`) that a separate database would forbid without FDW; schema-level separation gives ownership boundaries, separate retention and cheap per-schema dumps **without losing joins**. Take a separate database only if a later hard backup/role-isolation requirement appears.

**Raw hypertables stay in the public schema** (Opus's explicit scoping, consistent with the others): `trades`, `bbo_quotes`, `options_trades`, `minute_bars`, `daily_bars`, `data_coverage`, `uoa_adv_state`, `clusterer_checkpoints`, `volume_profile_snapshots`, `large_trade_alerts` already work and the seeder reads them. `booksmart_data` is specifically the retirement target for the `options.db` catch-all + app-state — **not** a rehome for the raw tape.

**Honest counterargument, addressed:** SQLite keeps signal persistence alive when Postgres is down. True — but the codebase already runs with zero PG persistence when `postgres_ready=false`, all new-store writers are best-effort / never-raise, and the realized incidents took prod **down via SQLite** while PG outages have not. Trading a rare degraded-persistence window for the recorded crash-loop class is a good trade.

### 3.2 Schema with ownership (every table names its writer + reader; nothing unconsumed)

`booksmart_data` holds **only consumed tables**. Frontend is out of scope, listed as a **cutover risk** wherever a WS/frontend reader touches a migrated table. Retention values reconcile the three families' proposals per §3.7 D3 (conservative for calibration corpora, aggressive for bulk).

| Table | Writer (cadence) | Backend readers | Telegram readers | Retention | Cutover risk |
|---|---|---|---|---|---|
| `signals` | AI orchestrator `save_signal` / `update_signal_payload` (~per signal + mutations) | boot rehydration `load_active_signals`; `signal_lab` list/eval; `eval_signals.py` (offline) | `/signal_stats`, `list_signal_sessions` cooldown-dedup | 365-730d | WS pushes at **emit from memory**, not re-queried (no direct risk) |
| `signal_events` **[NEW]** | `SignalUpdated` persist handler (TARGET_HIT / STOP_HIT / INVALIDATED / REVERSED) via async writer | `signal_lab` outcome calibration | `/signal_stats`, weekly digest | 365-730d | — (closes `signal-lifecycle-history-unpersisted`) |
| `signal_attempts` (+ `staging_signal_attempts`) | attempts repo `record_attempt` (~60s) / `record_staging_attempt` (shadow) | `signal_lab` replay `load_attempts`, inspect tools (offline) | `/signal_stats` summarize, attempts digest | blobs 90-180d, skeletons 365d | `signal_lab` CLIs open `file:…?mode=ro` → **repoint to PG read-only role** |
| `market_briefs` | briefs repo `save_brief` (hourly) | `main.py` `get_briefs_for_date/week` + `weekly_brief_exists_since` dedup; `eval_macro_briefs.py` | brief broadcast at emit | 365d / keep (tiny) | **WS `_send_latest_brief_on_connect` / `get_latest_brief`** → repoint `websocket/server.py` (backend change; frontend contract unchanged) |
| `brief_failures` | `record_brief_failure` | ops digest / `list_brief_failures` | ops digest | 90d | — |
| `level_reactions` | level-reaction monitor `record_level_reaction` (terminal outcomes) | `signal_lab` `reaction_calibration` (offline horizon report) | — | 365-730d | — |
| `specialist_findings`, `fusion_panels`, `specialist_briefs` (+ `staging_*`) | specialist runtime `live_bias` + shadow loop | specialist digest, `load_specialist_lineage`, `reconstruct_emerging_ab_outcomes` (A/B) | specialist digest | 180d | naming: keep-as-is now, rename in a later pass (§3.7 D2) |
| `staging_signals` | shadow A/B loop | shadow A/B helpers | — | 30-90d | — |
| `options_snapshots` | `OptionsRepository.insert_snapshot` (~20 min, off-loop → async writer) | engine cycle-over-cycle deltas (`get_latest_snapshot`); hedging pressure; options specialist | — | 365d (small) | — |
| `options_strike_data` | `OptionsRepository.insert_strike_data` (~20-27k rows/day) | `get_previous_strike_data` (deltas + GEX wall analysis); `seed_oi_baseline` | — | 30-90d (only-latest read); hypertable candidate keyed `fetched_at` | **AG-6** archive old before drop |
| ~~`options_daily_reference`~~ | ~~`upsert_daily_reference`~~ | ~~`get_daily_reference`~~ | — | **DEAD (`dead-options-plumbing`) → revive-with-reader OR do-not-migrate** | **AG-12** |
| `flow_absorption_events` **[NEW]** | FlowAbsorptionEvent persist handler | signal calibration, replay/audit | (already broadcasts) | 180-365d | — (closes `emitted-alerts-not-persisted`) |
| `uoa_alerts` **[NEW]** | UOASignalProvider `on_alert` persist | UOA calibration, digest | (already broadcasts) | 180-365d | — (closes `emitted-alerts-not-persisted`) |
| `ingest_loss_events` **[NEW]** | BatchWriter/recorder on overflow or write failure | monitoring, backfill planner, deploy health gate | ingest-loss alert | 90-180d | — (part of `coverage-ledger-not-coupled-to-committed-writes` fix) |

**Nothing-unconsumed discipline (explicit, per `write-only-derived-tables-no-reader`):** the write-only indicator-output tables — `program_detections`, `liquidity_*`, `hedging_pressure`, `svi_alerts`/`svi_metrics`, `uoa_events`, `large_trade_followthroughs`, `absorption`/`sweep_events` — **do not enter `booksmart_data`** unless and until a specialist-calibration reader is committed. Until then they remain an audit trail in the **public** schema under aggressive retention, or are dropped.

### 3.3 AI read path (specialists / micro / macro — live vs storage vs both)

**Live for intraday decisions; storage for boot / offline / Telegram only.** All three families agree, and the prior council **froze the prod context path** — this design does not touch it.

- **Specialists / micro / macro read LIVE in-memory tracker state** (`ai/context_engine.py` `get_state`) — `ai/*` performs zero DB reads on the hot path. **Timeliness is the product.**
- **Storage serves AI four ways only:** (1) **boot rehydration** — active signals, ADV state, GEX OI baseline, clusterer checkpoints, replay-seeding from the raw **public** tables (unchanged); (2) **offline calibration / eval** — `signal_lab`, replay harness, `eval_*` over host PG read-only; (3) **Telegram digests**; (4) **WS on-connect** (latest brief, chart history).
- **N5 (AI reads storage live) stays a v1 non-goal.** `booksmart_data` tables are **never speculatively shaped for live-prompt reads.**
- **Disagreement (§3.7 D6):** GPT-5.5 proposes an optional **storage-backed ContextProvider** as a stale-source fallback (specialists fall back to `booksmart_data` recent-event views when live state is missing/stale). Fable/Opus keep AI-reads-storage a non-goal. **Recommendation: keep live-state primary and N5 a non-goal for v1**; GPT's ContextProvider is a good **v2** once a concrete reader is committed (it is also the only realistic reader that would let the §3.2 write-only tables survive). Do not build it speculatively now.

### 3.4 Retention / rollup vs the near-full disk

**The disk pressure is not booksmart-data** (~10-25 MB/day, trivial). **It is a public-schema problem** driven by the high-volume hypertables.

- **Public-schema retention (the actual disk fix):** add retention to the currently keep-forever / oversized firehoses — `delta_metrics` / `session_cvd` / `svi_metrics` at **14-30d** (AG-8), `bbo_quotes` at **7-14d** (AG-11), and **gate or drop `mbp_snapshots`** (AG-10). These are Opus's starting windows; **Phase 0 of the sprint must measure actual row counts first** — every volume figure in this audit is cadence-derived, not measured.
- **`booksmart_data` retention:** declarative Timescale policies per §3.2. **Extend the existing weekly `reconcile_retention_policies` job** to cover the new schema, the public-schema additions, and the plain event-log tables (which structurally cannot take Timescale retention → DELETE-based prune in the same job). **Hypertable conversion only where row rates justify it** — `options_strike_data` qualifies (keyed `fetched_at`).
- **Backups (`no-backup-story`):** add a **nightly `pg_dump`** job (compose one-shot or host task), retained N days on a volume other than D:. Per-schema dumps keep app-state backups small even while raw hypertables stay dump-excluded. After cutover this is the **single** backup mechanism for everything.
- **Pin the Timescale image** (`timescale-floating-tag`) before adding more policy-managed tables.

### 3.5 Migration / cutover from options.db (prod is down — the ideal window)

1. **Alembic 0014** creates the `booksmart_data` schema + tables (`env.py` already force-registers models — add a `booksmart_data` models module). **Never `create_all` in production.**
2. **One-time offline ETL** `options.db → booksmart_data` (sqlite3 → COPY), reading the legacy file **OFFLINE ONLY**. **Verify row-count parity per table** + spot-check latest-snapshot GEX values before switching runtime.
3. **Swap repository implementations behind the same function signatures** (`save_signal`, `record_attempt`, `save_brief`, `OptionsRepository` methods) to async PG — call-site churn near zero. `check_signal_levels` mutation goes through a **`BatchWriter` enqueue** instead of a sync commit (removes the event-loop-blocking write). **Apply the `seeded-oi-key-collision` fix here** (include expiry in the OI seed key).
4. **Retarget host tools** — `signal_lab/*`, `eval_macro_briefs`, `eval_signals`, `backfill_signal_codes` — from `SQLITE_PATH` to `DATABASE_URL` via a **read-only PG role**.
5. **One full staging soak** (staging compose has its own volumes) before prod deploy.
6. **Verify:** parity + green signal / brief / attempt writes + WS brief-on-connect + `/signal_stats`.

**DATA-DISPOSAL DECISIONS — each an explicit, approval-gated item.** Nothing below is deleted, dropped, compacted or shortened-with-deletion without explicit user sign-off. IDs are referenced throughout §3 / §4.

| ID | Disposal action | Backend / reader impact | Reversible? | Sources |
|---|---|---|---|---|
| **AG-1** | `options.db` → frozen read-never archive 30d post-verification, **then delete** (+ `-wal`/`-shm`) | none after cutover | until deletion | Fable a / Opus D / GPT 5-6 |
| **AG-2** | Drop dormant PG 0005 legacy signal-journal (public): `signals`, `signal_updates`, `signal_outcomes`, `rd_performance` — zero writers; **must not be confused with `booksmart_data.signals`** | none (dormant) | `pg_dump` first | Opus B / Fable b / GPT 6 |
| **AG-3** | Drop dormant public tables `liquidity_markers`, `max_liquidity_levels` — verify zero writers/readers first | none (dormant) | `pg_dump` first | Fable b / GPT 6 |
| **AG-4** | Drop `absorption_at_levels` (writerless) | none (dormant) | `pg_dump` first | Fable b / GPT 6 |
| **AG-5** | Drop dead columns `hedging_pressure.oi_shift_score`, `hedging_pressure.snapshot_id` | none (always NULL) | migration down | Fable c (`schema-tells-lies`) |
| **AG-6** | Archive-then-drop historical `options_strike_data` older than retention window | only-latest read unaffected | `pg_dump` archive first | Opus A |
| **AG-7** | Do-not-migrate `staging_*` + `signal_attempt` context blobs older than 90-180d (A/B corpus completeness vs size) | A/B helpers lose deep history only | source retained until AG-1 | Fable d / Opus C / GPT 6 |
| **AG-8** | Add bounded retention (DELETE) to `delta_metrics` + `session_cvd` (+ `svi_metrics`) — **overturns plan §7 "keep forever"** | 8h reader unaffected | policy change | `delta-metrics-firehose-no-retention` |
| **AG-9** | Drop `iceberg_evaluation_reports` unless an offline owner claims it | offline-only, no live reader | `pg_dump` first | GPT 6 |
| **AG-10** | Gate/shorten `mbp_snapshots` (90d → few days or off-by-default flag) | zero readers today | policy/flag change | `mbp-snapshots-unconsumed` |
| **AG-11** | Shorten `bbo_quotes` retention 90d → 7-14d | 10-min reader unaffected | policy change | `bbo-retention-oversized` |
| **AG-12** | `options_daily_reference` do-not-migrate (DEAD); drop table + `oi_change_1d`/`vol_change_20m` columns, OR revive with a committed OI-shift reader | none today (dead) | `pg_dump` first | `dead-options-plumbing` |

Also flagged for approval (schema-honesty, disposal-adjacent): the `session_cvd` fake-zero NOT-NULL columns — keep-nullable / populate-from-tracker / rename `killzone_cvd` (`schema-tells-lies`); tune under AG-8.

### 3.6 Decommission path

After one full live session on booksmart-data passes verification (parity + green writes + WS brief-on-connect + `/signal_stats`):

- Remove `init_sqlite` / `create_options_tables` / `create_briefs_tables` and all `ensure_*_columns` machinery.
- Delete the `_set_sqlite_pragmas` **WAL pragma listener** from `core/database.py`.
- Drop `SQLITE_PATH` from config / compose / env files.
- Delete `options.db` (+ `-wal`/`-shm`) from the `/app/data` bind mount (archived per **AG-1**). **The volume stays** for logs / recordings / `calendar_state.json`.
- **Retire the script footgun** (`setup-db-wrong-sqlite-schema`): split or delete `scripts/setup_db.py` so it can never point at a live production `.db` again.
- **Retire the "DB Browser must stay closed while prod runs" standing ops rule** — the failure surface it guards against is gone.

This removes the WAL-on-bind-mount and file-lock failure surface entirely.

### 3.7 Where the families disagreed — and the recommendation

| # | Disagreement | Fable | Opus | GPT-5.5 | Recommendation |
|---|---|---|---|---|---|
| D1 | Separate DB vs schema | schema in existing DB (rebuts separate-DB: cross-joins need FDW otherwise) | schema in existing DB | schema, "unless isolation requires separate DB" | **Schema in existing DB.** Fable's cross-join rebuttal is decisive; revisit only on a hard isolation requirement. |
| D2 | `staging_*` naming | rename `staging_ → specialist_` for live-path tables | keep `staging_*` as-is | keep as-is | **Keep-as-is now, rename in a later pass.** Surgical-change discipline: a rename touches ~8 test files for cosmetic gain during a high-stakes cutover. |
| D3 | Retention windows | 180d specialist / shorter | 365-730d for calibration corpora | 180-365d hot then rollups; briefs/signals/level-reactions indefinite | **Conservative (longer) for calibration corpora** (`signal_attempts` 365d, `signals`/`level_reactions` 365-730d), **aggressive for bulk** (`options_strike_data` 30-90d, `staging_*` 30-90d). Confirm against Phase-0 measured volumes. |
| D4 | `options_daily_reference` | flagged DEAD (grep) | initially listed live | not in scope | **DEAD — do-not-migrate (AG-12).** Cross-examination overturned Opus's live listing; grep-confirmed zero callers. |
| D5 | Dual-write vs cold cutover | cold cutover (prod-down window) | cold cutover | offers dual-write for one release **OR** cold cutover | **Cold cutover** — prod is already down, which is the ideal window and avoids the live-file-copy crash-loop class. Dual-write adds a transient complexity the outage makes unnecessary. |
| D6 | AI storage-read path | live-only; storage = boot + offline + Telegram | live-only; N5 non-goal | **add** a storage-backed ContextProvider stale-fallback | **Live-primary, N5 non-goal for v1.** GPT's ContextProvider is the right **v2** and the only path that would justify keeping the §3.2 write-only tables; do not build it speculatively. |
| D7 | Ingest-loss surfacing | force-close interval + alert | (part of coverage fix) | dedicated `ingest_loss_events` table | **Adopt GPT's `ingest_loss_events` table** — it makes the coverage-fix loss signal durable and readable by the deploy health gate. |

---

## 4. Decision-Change Proposals

Every finding carrying `proposes_decision_change=true` (13). Each reverses or commits a plan/architecture/behaviour decision and needs **explicit user approval** before the sprint acts. Data-disposal specifics are the AG-n items in §3.5.

| # | Finding (tier) | Decision being changed | Proposed change | Gated because |
|---|---|---|---|---|
| DC-1 | `retire-sqlite-app-state-for-postgres` (CORR) | Storage engine for app-state | Retire `options.db`; land `booksmart_data` Postgres schema in the existing Timescale DB | One-way architecture commitment (this **confirms** the prior rather than reversing it, but is significant and irreversible-in-practice). Umbrella for all AG-n. |
| DC-2 | `write-only-derived-tables-no-reader` (CORR) | Charter scope: what ships to storage | "Every table names a backend reader or it does not enter the schema" — commit a reader for each Phase-E indicator table or drop it | Changes what the sprint persists; drops ~11 tables from the durable set unless readers are committed. |
| DC-3 | `delta-metrics-firehose-no-retention` (CORR) | Plan §7 "keep `delta_metrics`/`session_cvd` forever" | Add 14-30d bounded retention (+ `svi_metrics`); optionally downsample to 1 row/tf/min | **Reverses a locked plan decision** (§7); primary disk-pressure remedy (**AG-8**). |
| DC-4 | `single-gateway-no-failover` (CORR) | Bridge connection model | Ordered `RITHMIC_GATEWAYS` list + rotation policy on N consecutive failures | New operational behaviour + new env config; **requires verifying alternate gateway hostnames with Rithmic** before enabling. |
| DC-5 | `dual-history-plant-uncoordinated` (CORR) | HISTORY_PLANT session ownership / `BRIDGE_LIVE_BARS` default | Confirm real session budget with Rithmic; make ownership single-path OR separate creds OR default `BRIDGE_LIVE_BARS` off until proven | Touches a working prod path; needs vendor confirmation of the true concurrent-session limit. |
| DC-6 | `options-sqlite-retention-dead` (CORR) | Options-store retention policy | Every strike row gets a defined lifetime folded into booksmart-data retention (interim: wire `purge_old_data` + FK fix) | Changes retention behaviour; overlaps **AG-6** / **AG-12**. |
| DC-7 | `dead-options-plumbing` (CORR) | OI-shift / daily-reference capability | **Revive** (persist EOD OI + real `oi_shift_score`, commit a reader) **or drop** the table/columns/skew code | Data-disposal fork (**AG-12**) with an alternative capability-add; either path changes shipped behaviour. |
| DC-8 | `schema-tells-lies` (CONF) | Schema honesty of 3 areas | Nullable/populate `session_cvd` buy/sell + rename `killzone_cvd`; drop dead hedging columns; drop 7 writerless tables | Drops tables/columns (**AG-2/3/4/5**); renames a column semantics. |
| DC-9 | `mbp-snapshots-unconsumed` (CONF) | MBP capture + 90d retention | Gate behind off-by-default flag or drop; do not carry into booksmart-data | Stops a currently-running capture + reverses a retention choice (**AG-10**). |
| DC-10 | `bbo-retention-oversized` (CONF) | `bbo_quotes` 90d retention | Shorten to 7-14d (env-tunable via reconcile job) | Reverses a retention value chosen for a non-goal (backtesting) (**AG-11**). |
| DC-11 | `backfill-vs-compression-overlap` (CONF) | `compress_after` vs `BACKFILL_LOOKBACK_DAYS` | Set `compress_after` > lookback + margin (7-14d); deep-backfill before compression active | Changes a migration policy constant that governs whether deep-backfill can strand gaps. |
| DC-12 | `coverage-negative-id-scheme` (CONF) | `data_coverage` key design | Natural key `(data_type, instrument, start_ts, source)` + ON CONFLICT DO UPDATE; drop client negative-ids | Schema + writer-contract change (removes the UPDATE-by-id path). |
| DC-13 | `uoa-adv-session-premium-unread` (CONF) | `uoa_adv_state.session_premium` column | Give it a reader (premium/notional ADV) **or** omit from the booksmart-data schema | Reader-or-drop fork under the "every field names its reader" rule. |

---

## 5. Consumption Planning

Every finding carrying `adds_capability=true` (12). Each introduces data or a signal that **must be wired to a consumer or it becomes another write-only leak**. Backend + Telegram touch points enumerated; **frontend excluded** per charter (noted only as cutover risk where relevant).

| # | Finding (tier) | Capability added | Backend touch points | Telegram touch points |
|---|---|---|---|---|
| C-1 | `coverage-ledger-not-coupled-to-committed-writes` (CORR, **critical**) | Truthful `data_coverage` + explicit ingest-loss signal | `BatchWriter` accepted/rejected + drop/flush-failure signal → coverage force-close; **new `ingest_loss_events`** read by backfill planner, monitoring, deploy health gate | ingest-loss operational alert (feed/DB loss window) |
| C-2 | `retire-sqlite-app-state-for-postgres` (CORR) | Async PG app-state: MVCC reads, read-only roles, `pg_dump` backups, declarative retention | all app-state repos → async PG behind same signatures; host tools over `localhost:5432` read-only role | none direct (same read APIs feed `/signal_stats`, digests) |
| C-3 | `write-only-derived-tables-no-reader` (CORR) | A real read path for the indicator-output layer (or its removal) | commit a specialist-calibration / backtest query path per kept table; optional storage-backed ContextProvider (v2, §3.7 D6) | none direct (calibration feeds tier/threshold tuning surfaced in digests) |
| C-4 | `single-gateway-no-failover` (CORR) | Gateway failover + rotation visibility | `rithmic.status` gains `current_gateway` / `failed_gateway_count` / `last_gateway_error`; `monitoring/service.py` reads them | gateway-rotation / regional-outage alert |
| C-5 | `dead-options-plumbing` (CORR) | Day-over-day OI-shift / fresh-positioning dimension (revive branch) | persist EOD/first-fetch OI via daily job; compute `oi_change_1d` + real `oi_shift_score`; reader = hedging composite / options specialist | hedging narrative gains an OI-shift dimension (only if revived; else AG-12 drop) |
| C-6 | `uoa-oi-dimension-dead` (CORR) | Real volume/OI (opening-flow vs churn) discriminator in UOA | engine→detector per-symbol OI sink; `vol_oi_ratio` participates in severity; two `uoa_events` columns become non-zero | UOA alerts distinguish opening flow (volume>OI) from churn; conviction leans on a real dimension |
| C-7 | `signal-lifecycle-history-unpersisted` (CONF) | Durable signal outcome timeline | **new `signal_events`** table; readers = `signal_lab` outcome calibration, weekly digest aggregation | `/signal_stats` win-rate-by-tier / time-to-target / stop-before-target sequencing |
| C-8 | `emitted-alerts-not-persisted` (CONF) | Replayable Telegram alert stream | **new `flow_absorption_events` + `uoa_alerts`** tables; readers = signal calibration, daily digest, replay/audit | the exact FlowAbsorption / UOAAlert stream operators saw becomes measurable + replayable |
| C-9 | `uoa-single-classification-per-trade` (CONF) | Multi-label UOA on high-value trades | detector returns a list of classifications; each persisted to `uoa_events`; UOA calibration + AI context read all labels | one print surfaced as BLOCK **and** SHORT_DATED_OTM **and** volume-spike where applicable |
| C-10 | `snapshot-uoa-adapter-unwired` (CONF) | UOA under the OIC (snapshot) provider path | wire `UOASnapshotAdapter` into OptionsEngine with "volume-spike only" status + same EventBus path | UOA available (degraded, documented) under `OPTIONS_PROVIDER=oic` instead of silently absent |
| C-11 | `unbounded-nats-publish-backpressure` (CONF) | Bounded publisher + loss observability | bounded per-stream channel; metrics for queue depth / publish latency / dropped ticks / NATS reconnect state → `BridgeMetrics` → `rithmic.status` → monitoring | backpressure / dropped-tick alert during NATS slowness |
| C-12 | `no-backup-story` (CONF) | Disaster-recovery backup path | nightly `pg_dump` job (compose one-shot / host task) to a non-D: volume; restore runbook | backup-success/failure heartbeat (ops) |

---

## 6. Considered and Refuted

**Zero findings were refuted.** The cull was **52 unique → 52 survived, 0 refuted.** Every finding that entered reconciliation was either raised independently by ≥2 families (22 CORROBORATED) or confirmed at the code level by a second family (30 CONFIRMED). No finding was downgraded to REFUTED, and none to UNVERIFIED. This section is therefore empty of refuted items — recorded explicitly so the "0 refuted" figure is not silently hiding a discarded set.

**What "0 refuted" does NOT mean.** Several CONFIRMED findings survived **with caveats** the verifier attached during cross-examination. These are qualifications on scope, severity or a cited line — not refutations — and are surfaced here so approval decisions carry the full picture:

| Finding | Survived-with-caveat (verifier note) |
|---|---|
| `unbounded-nats-publish-backpressure` | `high` severity is arguable for a hardening item; NATS.Client.Core has internal command buffering, so the "unbounded memory" claim is partly library-dependent. The app-level gap (no explicit backpressure / drop policy / loss metric) is real. |
| `backfill-vs-compression-overlap` | Whether the compressed-chunk upsert **actually fails** is TimescaleDB-version-conditional (the finding acknowledges this). The fix (`compress_after` > lookback + margin) is version-independent hardening regardless. |
| `snapshot-uoa-adapter-unwired` | **Dormant** in the current NATS-based prod config; real only for the supported OIC provider path. The finding's claim that `run()` contains a snapshot-adapter hook is wrong — `run()` has none, which makes the gap **worse**, not better. |
| `uoa-single-classification-per-trade` | Minor miscite: the in-code TODO is at `detector.py:231-232`, not `:377` (which is the `check_short_dated_otm` def line). Substance fully holds. |
| `uoa-events-lack-source-identity` | "Discards source identity at `:1371`" is slightly imprecise — the NATS tick has no native trade_id. The collision (same ts+symbol+type → one row silently dropped) and no-traceability gap are fully verified. |
| `bbo-tie-first-write-wins` | Same-microsecond BBO collisions are realistic but **uncommon**; low severity as stated. Genuine spec deviation from plan §5.1. |
| `subscription-hashsets-unlocked`, `websocket-dispose-race`, `bbo-retention-oversized`, `backfill-vs-compression-overlap` | **Softest provenance** — Opus-raised, verified by the Opus-4.8 fallback reviewer (same-family) after GPT-5.5 hit quota. Each is a precise, code-located defect, but a cross-family (GPT-5.5) glance is advisable before build, consistent with the standing "Opus-reviewing-Opus is weaker" note. |

No family-internal culls were promoted into the shared channel and then reversed; the adjudication map contains no REFUTED verdicts to enumerate here.

---

_End of report. 52 findings (22 CORROBORATED · 30 CONFIRMED · 0 UNVERIFIED · 0 REFUTED). Engine verdict unanimous (3/3). 12 approval-gated disposal items (AG-1…AG-12), 13 decision-change proposals (DC-1…DC-13), 12 capability adds (C-1…C-12) awaiting approval before the booksmart-data build sprint._




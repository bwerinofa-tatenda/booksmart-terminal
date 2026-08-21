# REJECT

**Counts: 1 blocker / 2 major / 0 minor**

**Reviewed object:** `fa38f5bd..0f1ae357`, restricted to the 11 paths in the brief.

## Findings

### BLOCKER 1 — The production browser still cannot create a heat subscriber or consume a heat frame

This is the surviving Codex blocker. The server-side work closes the “pay 20 Hz with nobody watching” symptom, but it does not close the missing production consumer.

The backend now evaluates the subscriber predicate on every slot at `src/booksmart/heatmap/sampler.py:268` and skips sampling when it is false at `src/booksmart/heatmap/sampler.py:272`. `main.py` binds that predicate to `has_heat_subscribers` at `src/booksmart/main.py:2082` and `src/booksmart/main.py:2085`. The server counts only clients that explicitly requested `HEAT_COLUMN` at `src/booksmart/websocket/server.py:1113`.

However:

- `ConnectionManager` exposes `onHeatFrame` at `frontend/src/services/ws/ConnectionManager.ts:264`, but `WebSocketDataSource` does not pass an `onHeatFrame` callback when constructing it at `frontend/src/services/datasource/WebSocketDataSource.ts:25`.
- `HeatMailbox` exists only as an unattached class at `frontend/src/features/heatmap/heatMailbox.ts:22`. Its only wiring is in tests.
- Neither `BASE_TOPICS` nor any section topic includes heat at `frontend/src/services/ws/topics.ts:20` and `frontend/src/services/ws/topics.ts:31`.
- `ProductProvider` sends only those existing topic sets at `frontend/src/products/ProductProvider.tsx:58`.
- The plan explicitly defers the first frontend `HEAT_COLUMN` subscription to Step 3.5 at `docs/heatmap-poc-plan.md:2610` and `docs/heatmap-poc-plan.md:2844`.

Concrete failure scenario:

1. The staged NQ settings take effect on container recreation with `HEATMAP_LIVE_ENABLED=true` and a 50 ms interval.
2. A user opens every production route available in this revision.
3. The browser sends only base or section topics; none includes `HEAT_COLUMN`.
4. `has_heat_subscribers()` remains false.
5. The sampler skips every slot at `sampler.py:272`.
6. No heat column is produced, no binary frame reaches the browser, and no production mailbox receives anything.

Thus the deployed code remains incapable of demonstrating the heatmap POC through its production browser path. Deferring that route to Step 3.5 may be intentional sequencing, but it is not closure of the prior blocker.

Evidence command, against the pinned revision:

```powershell
git grep -n -E 'new HeatMailbox|onHeatFrame|HEAT_COLUMN' 0f1ae357 -- frontend/src |
  Select-String -NotMatch '\.test\.'

git show 0f1ae357:frontend/src/services/datasource/WebSocketDataSource.ts |
  Select-String -Pattern 'new ConnectionManager' -Context 0,14

git show 0f1ae357:frontend/src/services/ws/topics.ts |
  Select-String -Pattern 'BASE_TOPICS|SECTION_TOPICS|HEAT_COLUMN'
```

The first command finds the mailbox declaration and generic callback plumbing, but no production `new HeatMailbox`, no `WebSocketDataSource` callback, and no production heat subscription.

Required closure: wire an actual route through all four links—`HEAT_COLUMN` subscription, `WebSocketDataSource.onHeatFrame`, a product-keyed `HeatMailbox`, and a consumer—and pin it with an integration test. If that work must remain in Step 3.5, this fix set cannot be described as closing the prior production-consumer blocker.

---

### MAJOR 1 — A transient store callback failure silently corrupts every coarser tier containing that slot

Commit `c54d1069` correctly stops one exception from killing the sampler task, but the containment boundary is outside the whole call to `sample()` at `src/booksmart/heatmap/sampler.py:286`.

Inside `sample()`, the store accumulator is entered at `src/booksmart/heatmap/sampler.py:210`. `_accumulate()` advances tiers sequentially at `src/booksmart/heatmap/sampler.py:394` and calls the external `emit` callback while still inside each tier at `src/booksmart/heatmap/sampler.py:407` and `src/booksmart/heatmap/sampler.py:430`.

If tier 0's callback raises:

- tier 0 remains pending and can be retried;
- execution leaves `_accumulate()` immediately;
- tiers 1–4 never receive that slot;
- the outer loop catches the exception and continues.

The next successful slot therefore reproduces the same `(tier, timestamp)` sequence while the coarser frame contents are wrong. The new test cannot see this because its callback records only `(tier, ts_ms)` at `tests/heatmap/test_sampler.py:1216` and `tests/heatmap/test_sampler.py:1221`, then compares those tuples at `tests/heatmap/test_sampler.py:1246`. It never decodes the frames or checks `source_count`, `FLAG_PARTIAL`, or levels.

Concrete failure scenario:

- Interval: 1000 ms.
- Book: one BUY level of size 5.
- Samples: 0, 1000, 2000, and 3000 ms.
- The first tier-0 store callback raises because the writer queue is full.
- The 4-second tier should contain four sources and size 5.
- It instead contains three sources, is marked partial, and encodes size 3.

No-write reproduction run against the reviewed implementation:

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONDONTWRITEBYTECODE = '1'

@'
from types import SimpleNamespace

from booksmart.feeds.rithmic.order_book import SeedState
from booksmart.heatmap.column import FLAG_PARTIAL, decode_column
from booksmart.heatmap.sampler import ColumnSampler


class Book:
    def get_resting_levels(self):
        return [(100.0, "BUY", 5, 0.0)]

    def get_bbo(self):
        return SimpleNamespace(bid=100.0, ask=100.0)

    def seed_state(self, now_mono=None):
        return SeedState.SEEDED


def drive(fail_first):
    sampler = ColumnSampler(Book(), tick_size=1.0, interval_ms=1000)
    calls = 0
    tier_one = []

    def emit(frame, ts_ms, tier):
        nonlocal calls
        calls += 1
        if fail_first and calls == 1:
            raise RuntimeError("writer queue full")
        if tier == 1:
            column = decode_column(frame)
            tier_one.append((
                ts_ms,
                column.source_count,
                bool(column.flags & FLAG_PARTIAL),
                sum(column.levels.values()),
            ))

    for now_ms in (0, 1000, 2000, 3000):
        try:
            sampler.sample(now_ms, emit=emit)
        except RuntimeError:
            pass

    return calls, tier_one


print("clean ", drive(False))
print("failed", drive(True))
'@ | python -B -
```

Observed output:

```text
clean  (5, [(4000, 4, False, 5)])
failed (6, [(4000, 3, True, 3)])
```

Required closure: isolate failures per tier. A failed tier must retain its pending row for retry, while the remaining tiers still ingest the current slot. After all tiers have been processed, the first callback failure may be re-raised for the outer logging/recovery logic. The regression test must compare decoded frame contents, not only tier and timestamp.

---

### MAJOR 2 — The live-subscriber guard is correct but unpinned against being captured once

The new implementation explicitly says the predicate must be evaluated per slot because subscribers can arrive after the sampler starts at `src/booksmart/heatmap/sampler.py:268`. The tests do not exercise that transition.

The test named `test_run_still_samples_once_a_subscriber_arrives` begins at `tests/heatmap/test_sampler.py:999`, but it passes `live_wanted=lambda: True` at `tests/heatmap/test_sampler.py:1010`. No subscriber “arrives”; the predicate is true from the first evaluation. The complementary cases use a predicate that is always false. The wiring test at `tests/heatmap/test_store_wiring.py:483` checks only that the bound method is passed through.

A natural mutant therefore survives:

```python
wanted = live_wanted() if live_wanted is not None else True
while True:
    ...
    if emit is None and not wanted:
        continue
```

Concrete failure scenario under that mutant:

1. The NQ process starts with no heat subscriber, so the cached value is false.
2. A browser later subscribes to `HEAT_COLUMN`.
3. The server's current `has_heat_subscribers()` would now return true, but the sampler never asks again.
4. The sampler skips every subsequent slot and emits no heat frames until process restart.

The existing true-only and false-only tests produce the same observations under the mutant, so they cannot pin the documented dynamic behavior.

Evidence command in a detached worktree:

```powershell
$wt = Join-Path $env:TEMP 'booksmart-heat-gate-mutant'
git worktree add --detach $wt 0f1ae357
Set-Location $wt

@'
diff --git a/src/booksmart/heatmap/sampler.py b/src/booksmart/heatmap/sampler.py
--- a/src/booksmart/heatmap/sampler.py
+++ b/src/booksmart/heatmap/sampler.py
@@ -252,6 +252,7 @@ class ColumnSampler:
 
         k = 0
         failed_slots = 0
+        wanted = live_wanted() if live_wanted is not None else True
         while True:
             delay = t0 + k * period - self._monotonic()
             if delay > 0:
@@ -269,7 +270,7 @@ class ColumnSampler:
             # subscriber can arrive and leave while this loop runs. The grid
             # advanced above, so the sampler resumes on the same absolute clock
             # rather than re-anchoring to whenever somebody connected.
-            if emit is None and live_wanted is not None and not live_wanted():
+            if emit is None and not wanted:
                 continue
             # N4. One bad slot is not a reason to end the stream. Nothing
'@ | git apply -

$env:PYTHONPATH = "$wt/src"
$env:PYTHONDONTWRITEBYTECODE = '1'
python -B -m pytest -p no:cacheprovider `
  tests/heatmap/test_sampler.py `
  tests/heatmap/test_store_wiring.py -q
```

The focused suite has no dynamic false-to-true input that can distinguish this mutant from the reviewed implementation. The required test should start with a mutable false predicate, advance through at least one skipped slot, switch it to true, and then prove that the next aligned slot walks the book and emits.

## Prior-finding closure audit

The Codex report's detailed evidence was lost, so its surviving labels and counts are used only to identify the four reported concerns. They are not treated as citation evidence.

| Prior finding | Claimed closure | Re-review |
|---|---|---|
| Opus B1: scale window expands to 1,200 samples at 50 ms and stalls the loop | `75b08307`, `ff4705b8`, `da3aea65` | **Closed at the mechanism.** Only the first observation in an epoch second is appended at `sampler.py:357`; entries at or before the 60-second cutoff are pruned at `sampler.py:367`; p99 is computed from that bounded pool at `sampler.py:376`. |
| Opus B2: pay the 20 Hz walk with no usable subscriber | `133b24e4`, `339f2104` | **Cost mechanism closed; production composition remains open as Blocker 1.** The per-slot gate is before `sample()`, but no production frontend can make it true. |
| Opus M1: a never-subscribed client receives heat | `b36783d5`, `6e54b7a7` | **Closed.** Heat delivery now requires explicit membership at `server.py:911`–`server.py:920`; generic backward-compatible `_topics_allow()` no longer grants binary heat. |
| Opus M2: BENCH3 measures the wrong operations | No code commit among the 11 paths | **Not represented as code-closed.** The benchmark definition was amended outside this fix-set diff; the post-deploy BENCH3 run remains an acceptance item. I did not count it as a new code defect. |
| Opus M3: `has_heat_subscribers` can be implemented as “any client” | `133b24e4`, `339f2104` | **Current implementation closed; dynamic polling unpinned.** Explicit membership is correct at `server.py:1121`, but the false-to-true sampler behavior is Major 2. |
| Opus M4: heat-first drain mutation survives | `2eda0a66` | **Closed.** Heat remains the final mailbox after control, replay, and hot traffic in the drain path beginning at `server.py:943`; the slow-client test exercises a continuously refilled queue rather than an empty control. |
| Opus M5: unused tier ladder runs without a store consumer | `e299663c`, `dcb5c362` | **Closed.** `_accumulate()` is not entered when `emit` is absent at `sampler.py:198`–`sampler.py:211`. |
| Opus M6: live flag gates startup but not unused live-path cost | `133b24e4`, `339f2104` | **Closed for runtime cost.** The live predicate is checked before the book walk at `sampler.py:272`. |
| Opus N1: zero interval crashes | `16b8cb2b`, `61b9ac5d` | **Closed.** Constructor rejects non-positive intervals at `sampler.py:115`. |
| Opus N2: non-divisor interval corrupts rollups | `16b8cb2b`, `61b9ac5d` | **Closed.** Constructor requires `1000 % interval_ms == 0` at `sampler.py:115`. |
| Opus N3: stale “1 Hz” scale comment | `ff4705b8` | **Closed in the sampler.** The comment now defines seconds independently of cadence at `sampler.py:135`. |
| Opus N4: one exception ends the sampler forever | `1d1c095f`, `c54d1069` | **Liveness closed, but the new containment boundary causes Major 1.** The task survives; coarser stored contents do not. |
| Opus N5: 3.7% of grid slots missed at 20 Hz | Deliberately carried | **Still carried, as directed.** Not reported as a missed fix. |
| Opus N6: partial `Uint8Array` loses its offset | `6f9671e5`, `b8e179cc` | **Closed.** Whole views transfer their buffer; partial views use `decoded.slice().buffer` at `frontend/src/services/ws/protocol.ts:250`. |
| Opus N7: unreachable mailbox guard hides teardown invariant | `de5c0351`, `70efe96d` | **Closed.** Topics are removed before the mailbox at `server.py:861`–`server.py:883`; the unreachable mailbox-presence guard is gone. |
| Opus N8: deploy builds from the shared tree | Deliberately carried | **Still carried, as directed.** Not reported as a missed fix. |
| Opus N9: single-product test cannot detect wrong product keying | `ac56a9f3` | **Closed as a guard.** The new test drives independent GC and NQ workers and checks both product identities. |
| Codex blocker: no production browser subscriber/consumer | No closing production wiring commit | **Open: Blocker 1.** |
| Codex major: BENCH3 unbuilt/unrun | No code commit among the 11 paths | **Still a deployment acceptance item, not falsely treated here as completed code work.** |
| Codex minor 1: queued heat survives unsubscribe | `5e15ec67`, `749cabf8` | **Closed.** A successful unsubscribe clears the heat slot at `server.py:1356`–`server.py:1373`; validation occurs first, so rejected replacements preserve it. |
| Codex minor 2: interval unvalidated | `16b8cb2b`, `61b9ac5d` | **Closed.** Same constructor guard as Opus N1/N2. |

## Verification and review limits

Commands completed against the pinned range:

```text
git diff --check fa38f5bd..0f1ae357 -- <11 reviewed paths>
Exit code: 0
Output: empty

git diff --name-status 0f1ae357..HEAD -- <11 reviewed paths>
Exit code: 0
Output: empty

git status --short -- <11 reviewed paths>
Exit code: 0
Output: empty
```

The broad shared-tree check was not empty:

```text
git diff --name-status -- src frontend/src
M  frontend/src/features/options/optionsHistory.test.tsx
M  frontend/src/features/orderflow/lastSession.test.ts
```

Those two files were already modified by the other session and are outside the 11-path review scope. This review did not modify them or any reviewed file.

No pytest, Vitest, typecheck, or mutation suite was run in the shared working tree. The read-only sandbox prevents creating the detached worktree required by the brief. The store-corruption reproduction above was run through stdin with bytecode generation disabled and did not write to disk. No environment file was opened, no Compose command was run, and no frontend build was run.

I used a graph-oriented caller-to-consumer trace to follow the heat path from `ColumnSampler` through `WebSocketServer`, `ConnectionManager`, and `HeatMailbox`; that trace exposed Blocker 1. The graphify pipeline itself was not run because it writes `graphify-out`, which the read-only contract forbids.

## Refutation table

| Candidate considered | Why it was plausible | Why it was rejected |
|---|---|---|
| The scale window still retains 1,200 entries at 50 ms | The original implementation appended once per sample. | The reviewed code appends only when the epoch second changes at `sampler.py:357`; the deque is therefore bounded by seconds, not sampler calls. |
| The 60-second prune has an off-by-one and retains 61 buckets | Boundary conditions around `cutoff` often create this error. | At epoch `t`, entries `<= t-60` are removed at `sampler.py:368`, leaving at most `t-59` through `t`: 60 distinct seconds. |
| Taking only the first observation each second violates the fixed scale contract | A 20 Hz sampler has 20 possible observations per second. | The stated contract is a 60-second, cadence-independent observation window, and the implementation/test set consistently defines one observation per second. No contrary requirement was found. |
| The no-subscriber gate spins without awaiting | `continue` appears before the slot body. | `slot_ms` is assigned and `k` incremented before the gate at `sampler.py:266`–`sampler.py:272`; the next iteration targets the next grid slot. |
| The gate prevents persistence when no browser is connected | It is placed before `sample()`. | The gate condition begins with `emit is None` at `sampler.py:272`; a configured store writer keeps sampling regardless of live subscribers. |
| Skipping `_accumulate()` with no writer loses state if storage is enabled later | Removing work can discard a warm accumulator. | `emit` is bound once at sampler startup; enabling storage requires a new process and a fresh sampler. There is no runtime off-to-on transition. |
| A never-subscribed client still receives heat through backward-compatible `_topics_allow()` | `_topics_allow()` returns true when no topic set exists at `server.py:890`. | The heat-specific branch adds a second explicit-membership check at `server.py:911`–`server.py:920`. |
| `has_heat_subscribers()` still means “any connected client” | That was the natural mutation in the prior report. | It checks `HEAT_EVENT_TYPE in topics` for each recorded topic set at `server.py:1121`. |
| Teardown can expose a topic set after its heat mailbox is removed | The maps are separate and broadcasts index the mailbox directly. | `_forget_client()` is synchronous and removes topics first at `server.py:877`, then the mailbox at `server.py:883`; no `await` exposes an intermediate state. |
| A rejected replacement subscription clears a valid queued heat frame | The new clear is in the subscription handler. | The clear occurs after topic validation and only when the accepted replacement omits heat at `server.py:1369`–`server.py:1373`. |
| A successful unsubscribe leaves the old heat frame queued | Filtering happens when the frame is enqueued, not when drained. | The accepted unsubscribe explicitly assigns `None` to the per-client heat slot at `server.py:1373`. |
| An already-popped heat send can be recalled after unsubscribe | Read and drain tasks can interleave at an awaited socket send. | The prior defect concerned a frame still pending in the mailbox. Once a send is in flight there is no supported cancellation guarantee; no evidence showed an additional retained queue entry. |
| The per-client heat mailbox is unbounded | Slow clients previously motivated bounded hot queues. | Heat uses one replaceable slot at `server.py:926`–`server.py:928`; a newer frame evicts the older one. |
| Continuous heat traffic can starve control or hot traffic | A newly introduced mailbox can accidentally be drained first. | The heat slot is drained after control, replay, and hot queues in `_drain_client_queue`; the new slow-client test continuously refills traffic and checks ordering. |
| The partial-view frontend fix still transfers bytes outside the view | Transferring `decoded.buffer` ignores `byteOffset`. | Partial views use `decoded.slice().buffer` at `protocol.ts:250`; only a view spanning the entire buffer takes the zero-copy branch. |
| The partial-view fix unnecessarily copies whole WebSocket frames | The safe fix could have removed zero-copy transfer entirely. | The `whole` branch transfers the original buffer, while only subviews are copied at `protocol.ts:250`. |
| The interval guard accepts another corrupt cadence | Positive values can still truncate `1000 // interval_ms`. | The condition rejects every value that does not divide 1000 exactly at `sampler.py:115`; accepted values make the divisor exact. |
| The N4 exception handler swallows cancellation | It catches broadly around the slot. | It catches `Exception`, while `asyncio.CancelledError` is a `BaseException` on the supported Python runtime. The test sentinel deliberately models that distinction at `test_sampler.py:37`. |
| Persistent failures produce twenty tracebacks per second | The loop retries at 20 Hz. | Only the first consecutive failure logs a traceback at `sampler.py:296`–`sampler.py:299`; recovery logs the accumulated count at `sampler.py:300`. |
| The two-product mailbox test still reads one shared worker | A fake-worker harness can accidentally return its last-created worker for both products. | The test drives GC and NQ by distinct WebSocket URLs and asserts both product keys, so a constant product or last-worker lookup fails. |
| N5 and N8 were silently missed | Neither has a closing code commit in the fix list. | Both are explicitly carried forward by the brief and are not represented as closed in this report. |
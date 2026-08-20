# DDIA alignment sprint, 2026-08-09

Implementation plan for the findings of the *Designing Data-Intensive Applications* alignment audit.
Items are filed in `docs/work-inventory.md` as **#150 to #160** and sequenced there as **Phase 12**.
This document holds the evidence, the mechanism and the per-item implementation contract. The
inventory holds only the item and its slot.

⚠️ **PARTLY IMPLEMENTED. Corrected 2026-08-15: six of the eleven items have shipped**, and the
header below has read as a full backlog since 2026-08-09. Per `docs/work-inventory.md:957-967`:
**#150** already shipped (`49004b6`), **#151** shipped (`5ab596b`, `c185bdd`, `accc1fd`), **#152**
shipped (`77a4951`), **#153** shipped (`75be2b6`, `272673a`), **#156** shipped (`9c9cb99`,
`1f0a20b`), **#160** already shipped (`a8f9c68`). ~~**Still open: #154, #155, #157, #158, #159.**~~
**Corrected again 2026-08-20: #159 is CLOSED, refuted as filed (D295), so four are open and #154 is
the only one that is both open and ungated. Later the same day #154's detection half is BUILT
(`daaa7d0`, `6f48039`, D296) and its action half is blocked on a measurement that needs live MBO
data, which leaves #155, #157, and #158, all three of them gated.** This
document's own `:45` carries a correction written after #151 shipped, so the two halves of the file
have disagreed from the start.

~~**Nothing here is implemented.**~~ **Nothing here is a bug fix applied autonomously**, and that
half still holds: each item states its root cause and waits on an operator ruling, per the project
rule. Six of them got one.

---

## ⚠ READ FIRST: this sprint's largest finding belongs to T1, not to this sprint

**The audit located the mechanism behind Phase 10's gate item T1, and it is not where T1 was looking.**

T1 asks where 70 percent of the tick tape is lost, measured as the `trades` stream carrying
**GC 31.1 percent / NQ 28.0 percent / ES 25.0 percent** of what `minute_bars` reports for the same
window. It is filed at effort **L** with "mechanism deliberately not guessed at", and it gates T5
through T11.

`MessageRouter.HandleTrade` (`services/rithmic-bridge/src/Rithmic/MessageRouter.cs:145-188`) had,
**at the time of this audit**, three exits and each one was counted:

```csharp
_publisher?.RecordTradeFrameReceived();                       // frames_received++

if (trade.HasPresenceBits && (trade.PresenceBits & 1) == 0) {
    _publisher?.RecordTradeDroppedPresence(); return;         // dropped_presence++
}

if (!trade.HasTradePrice || trade.TradePrice <= 0 ||
    !trade.HasTradeSize  || trade.TradeSize  <= 0) {
    _publisher?.RecordTradeDroppedInvalid();  return;         // dropped_invalid++
}
...
_publisher.PublishTrade(tick);                                // trade_count++
```

`PublishTrade` (`NatsPublisher.cs:129-141`) calls `EnqueueTick` first and then increments
`_tradeCount` **unconditionally**, so `trade_count` means "accepted by the router", not "delivered to
NATS". The bounded-channel shed is counted separately as `nats_dropped_ticks`
(`NatsPublisher.cs:294-296`).

> **CORRECTION, 2026-08-09, after the split shipped (`5ab596b`, `accc1fd`).** Two things above are
> no longer accurate, and one of them was never accurate.
>
> **The count is eight, not three.** `dropped_invalid` was split into five conditions, and
> `PublishTrade` was always two exits rather than one: it branches on the symbol, so an option print
> increments `options_trade_count` where an outright increments `trade_count`. Exporting only the
> first is what made D167's 167,863 read as unexplained loss.
>
> **"No fourth exit" was stated unqualified, and that was wrong.** There is a further path out of
> the same handler: `catch (InvalidProtocolBufferException)` at `MessageRouter.cs:139`. It does not
> break the identity, because it sits **upstream** of `RecordTradeFrameReceived`, so a frame that
> never decoded is never counted as received in the first place. The identity closes over frames
> that decoded, which is the only population it can speak for. The distinction is pinned by
> `test_a_frame_that_never_decoded_is_not_in_the_ledger_at_all`.
>
> **Read the three `flagged_*` counters as an upper bound on lost tape.** What is proven is that the
> eight exits partition the received frames and that the labels are applied consistently to frames
> crafted in test. Whether an absent presence field really always means a statistic update is a
> claim about Rithmic that only the live counters can settle, and only after this has run against
> the real feed.

### The measurement already exists and is already in the decision log

D167 read `large_trade.pipeline_observability` live and recorded these four counters. It did not
connect them to T1, and it explicitly declined to file the drop as a defect, which was the right call
on the evidence it had.

| Term | Count | Share of frames received |
|---|---|---|
| `trade_frames_received` | 1,374,378 | 100 % |
| `trade_dropped_presence` | 247,065 | 18.0 % |
| `trade_dropped_invalid` | 578,952 | **42.1 %** |
| `trade_count` (accepted) | 380,498 | **27.7 %** |
| unaccounted | 167,863 | 12.2 % |

**The bridge accepts 27.7 percent of what Rithmic sends it. T1 measures the tape at 25 to 31
percent.** Those are the same number.

### What is settled, and what is not

**Settled: the presence check is correct against the vendor IDL.** `last_trade.proto:11-17` declares
`LAST_TRADE = 1, NET_CHANGE = 2, PRECENT_CHANGE = 4, VOLUME = 8, VWAP = 16`. A `LastTrade` frame with
the LAST_TRADE bit clear carries a net-change, percent-change, volume or VWAP update rather than a
print, so dropping it is right. The 247,065 are very probably not loss.

**Not settled, and this is the whole of T1's largest term: `trade_dropped_invalid` aliases at least
two causes and cannot distinguish them.** The presence branch is guarded on `HasPresenceBits`, so a
statistic-only frame that carries no `presence_bits` field at all skips that branch entirely and
lands in `invalid`. So the bucket holds:

- **(a)** statistic updates with no presence field, which are correct to drop; and
- **(b)** genuine prints whose price or size the bridge could not read, which would be real loss.

One counter, two causes, 42 percent of everything the vendor sends. This is the same defect shape as
the `DEFER_STATE` lesson: a single field cannot separate "could not answer" from "answered".

**Two limits that must be stated, because they bound what the counters can ever prove.**

1. **The counters are bridge-wide, not per-instrument.** One shared sidecar serves GC, ES and NQ, so
   these numbers cannot explain why T1's deficit differs by product (31.1 / 28.0 / 25.0).
2. **A frame is not a contract.** `frames_received` counts template messages; `minute_bars.volume`
   counts contracts. The two ratios agreeing in shape is suggestive, not proof. The sound comparison
   is summed `trade_size` over published trades against `minute_bars.volume` for the same window.

### Consequence for sequencing

T1 stops being an L-effort investigation with an unknown mechanism. It becomes: **split one counter
into its constituent conditions, then read it.** That is item **#151**, and it is the first thing in
this sprint because everything volume-anchored in Phase 10 waits behind T1.

**Correction on record.** An earlier framing in this session said the audit made T1 answerable from
existing logs alone. That was too strong. The existing counters locate the term but cannot resolve
it, because the largest bucket aliases two causes and none of the counters are per-product.

---

## How the audit was run

Twelve agents. Six audited one DDIA dimension each against the source; six adversarial verifiers then
re-opened every cited line with instructions to refute. Forty-six findings, 1.59 M subagent tokens,
579 tool calls.

**The verifiers changed the result, which is why they were run.** One finding was refuted outright
(a claimed silent-failure path in the compression guard, refuted by opening the callers the auditor
never read). Four were downgraded from high to medium once the verifier found a mitigation the
auditor missed. Several had their scope corrected: the order-book corruption claim shrank once
`_set_mbp_level` turned out to assign rather than increment.

Verdict split across the 46: **14 aligned, 6 deliberate divergences, 5 gaps, 21 risks.** Of the 21
risks, one is high and five are medium after verification.

---

## Part 1: the live-path safety defect

### #150. Feed staleness alerts the operator but never gates signal emission

**Severity: HIGH. The only finding that can put a wrong number in front of a trader with no way to
tell.**

`NatsFeed.last_tick_age_seconds()` (`src/booksmart/feeds/nats_feed.py:696-700`) is the one metric
that notices the vendor going dark while the transport stays healthy. It drives two things: a
CRITICAL Telegram alert at 120 seconds (`monitoring/service.py:78-109`, whose comment records the
2026-07-27 blackout of 3 h 36 m during which nothing fired), and a "STALE DATA, values below are
frozen" banner (`main.py:256-263`).

That banner is wired to exactly five call sites, and every one is a snapshot broadcaster: liquidity
(`main.py:4706`), SVI (`:4801`), delta (`:4853`) and hedging (`:4902`, `:4931`). **None is on the
signal path.**

Searched for the guard that would refute this:

- `grep -rn "last_tick_age" src/` returns only the feed, the monitoring rule and the banner helper.
- `grep -rn "last_tick_age|get_status()|nats_connected|is_connected" src/booksmart/signals/ src/booksmart/ai/`
  returns **zero hits**.
- The signal loop preamble (`main.py:5037-5127`) gates on `active_market_hours.is_open(now)` and on
  `_live_specialist_bias_is_current` (`main.py:538-561`), which is a 4500 s brief-age TTL, not a
  data-age test.
- The one candidate mitigation does not hold: `MinuteBarATR.atr_points`
  (`signals/geometry.py:265-271`) returns None on stale bars, but `orchestrator.py:4285-4292` passes
  it as one optional input to `plan_trade_geometry`, so a None ATR does not decline the plan.

**Why it bites.** During a vendor outage NATS stays up, the bridge keeps publishing status,
`is_connected()` keeps returning True and every indicator holds its last computed value. On a 600 s
cadence a 3 h 36 m blackout is roughly 21 slots, each building a context from frozen order-book,
delta, absorption and volume-profile state, each able to emit a directional signal with a stop and
targets. `AI_SPECIALIST_ENABLED` is `false` on all three services (`docker-compose.yml:18, 63, 99`)
but the mechanical path at `orchestrator.py:2913` keeps the cycle alive, so the loop still runs.

**The engineering point that outranks the fix.** A gate that declines silently converts one silent
failure into another. Emission is already sparse, so a gate with a bug that declines every slot would
be indistinguishable from a normal quiet market. **The decline must be recorded in `signal_attempts`
with its own reason string**, in the manner of the existing `NO_CURRENT_SPECIALIST_BIAS`. Without
that, this item is not shippable.

**Plumbing note.** `last_tick_age_seconds()` is already exported in the same `get_status()` dict
(`nats_feed.py:417-455`) that the monitoring service consumes, and the feed object is already in
scope at the signal slot. No new wiring is required.

---

## Part 2: the T1 contribution

### #151. `trade_dropped_invalid` aliases two causes; split it

See **READ FIRST** above for the full evidence. The change is to `MessageRouter.HandleTrade`:
replace the single `RecordTradeDroppedInvalid()` with counters for the distinguishable conditions,
at minimum:

- no `presence_bits` field present at all, and the payload carries no price or size;
- presence bit set, price missing or non-positive;
- presence bit set, size missing or non-positive.

Plus one check with no code change at all: confirm the identity
`frames_received == dropped_presence + dropped_invalid + trade_count + options_trade_count` closes.
D167's numbers leave 167,863 unaccounted, which is probably `options_trade_count` routed through the
same handler. **If it does not close, there is a fourth exit nobody has found**, and that is a larger
finding than the split.

**This is a C# change**, so it needs `dotnet build services/rithmic-bridge` and
`dotnet test services/rithmic-bridge`. Phase 9c records that no .NET SDK is installed on this host,
so this item carries a prerequisite: install an SDK, or build in the Docker SDK image. **That
prerequisite is the reason this item could stall, and it should be settled before the item starts.**

---

## Part 3: the rest, by dimension

Each entry gives the mechanism and the verifier's correction where one applies.

### #152. Postgres calls carry no deadline (faults, medium)

Both engines are created with `pool_size`, `max_overflow` and `pool_pre_ping` and nothing else
(`core/database.py:47-53`, `core/booksmart_data.py:113-119`). A grep by name for
`command_timeout|statement_timeout|pool_recycle|connect_args` across `src/` returns **one** hit, and
it is `check_same_thread` on the aiosqlite test engine. asyncpg defaults `command_timeout` to None,
so a query the server accepts and never answers is awaited forever.

Exactly two database reads in the tree are bounded: the cross-market render at 2.0 s
(`ai/orchestrator.py:47, 2590`) and the specialist history blocks at 1.0 s
(`ai/specialists/history.py:16`). Meanwhile the LLM path next to them carries four constants derived
from a 6,688-row measured latency history (`orchestrator.py:49-135`).

`pool_pre_ping` catches a dead connection and does nothing for a hung one, which is the failure this
host produces; `docker-compose.yml:196-207` records the 2026-07-20 SIGBUS from WSL2 bind-mount
flakiness. The verifier added that `recorder/batch_writer.py:236-241` awaits its flush with no
deadline either, so a hung database parks the writer task while the bounded deque sheds rows.

**One counterexample exists and should be credited**: `main.py:5116-5118` defines
`delta_db_failure_disable_after = 5`, the single place repeated database failure stops being retried.

Fix shape: `connect_args={"command_timeout": N}` at both engines, or a session `statement_timeout`.
One number at the engine covers every call site, which suits the minimal-blast-radius rule better
than wrapping individual awaits. Pick N from measurement, in the style already used for the LLM
constants.

### #153. `minute_bars` read paths ignore the `source` column the writers set (dataflow, medium)

Every write tags provenance (`feeds/bars/feed.py:230` live, `:312` history,
`backfill/orchestrator.py:322` and `:538` history). **No read path filters on it.** All six
repository read methods (`feeds/bars/repository.py:161-189, 191-223, 225-263, 265-284, 286-308,
310-339`) and the specialist history fetch (`ai/specialists/history.py:192-218`) select without a
source predicate. Exactly one component filters, and it is the gap detector
(`backfill/orchestrator.py:670-698`).

**It reaches live geometry.** The bar-series seed is unfiltered (`feeds/bars/feed.py:247-265`), and
`signals/geometry.py:177-192` withholds an ATR across a session gap by design, needing
`ATR_MIN_BUCKET_BARS = 12` per fifteen-minute bucket. A live-only series has zero bars in the CME
maintenance break, so contiguity fails and `atr_points()` returns None, which is the intended
fail-closed behaviour. A series seeded or healed from the history plant has bars in that bucket, so
contiguity holds and the ATR computes deflated. The window is 4.25 h exactly
(`geometry.py:275`: `(14+3)*900`).

**Two verifier corrections.** The ATR is the **last** of three stop sources
(`geometry.py:315-367`, docstring at `:332` reads "Last resort only"), so a deflated ATR sets a live
stop only when no recipe and no structural candidate qualifies. That is much narrower than the
auditor implied, and it is why this is medium and not high. It still lands unconditionally on the
persisted record (`orchestrator.py:4316-4318`). Separately, `feed.py:293-306` upserts healed history
bars into the in-memory series **before** persisting, so the pollution reaches the ATR without any
database read.

**One premise is not verifiable from this repo**: that the break is empty on live and populated in
the history plant rests on the operator's recorded measurement, not on anything in the tree.

Fix shape: do not blanket-filter, because the right source differs per consumer. Add a required
`sources` argument to the repository read methods so every caller states which tape it wants. The
bar-series seed asks for live only. Measure the ATR difference on a real evening window first, so
the change is sized against a number.

### #154. The exchange sequence number is decoded on the wire and discarded (streaming, medium)

✅ **HALF BUILT 2026-08-20, and the other half is blocked on a measurement rather than on effort. See
D296 and `tasks/ddia-154-mbo-sequence-2026-08-20.md`.** What shipped is the detection this section
asks for: the key is decoded on the MBO path, the last one seen is tracked per instrument, every tick
is classified, and the counters reach `get_status()`, the log, and `system_metrics`. What did not
ship is the last clause of the fix shape below, the forced `clear()` and the `ingest_loss_events`
row, and the reason is a fact this section does not carry: `process_mbo_event` returns immediately
once `_has_mbp_source` is set (`order_book.py:100-101`), so wherever MBP is present the level view
is MBP sourced and MBO writes nothing to it. Clearing that book on an MBO gap would discard a good
book and leave it to rebuild by delta. Two more facts change the shape of the detector itself: the
bridge stamps one sequence across every tick of a `DepthByOrder` batch, so a repeat is ordinary
rather than an anomaly, and an absent sequence arrives as literal zero, so it needs a counter of its
own or a feed that never populates the field reads as a perfect stream.

The bridge parses Rithmic's `sequence_number` and puts it on the wire model
(`MessageRouter.cs:298, 314`; `NormalizedTick.cs:82` = `[Key(18)]`). Python declares the key at
`nats_feed.py:88` and `grep -rn "_K_SEQUENCE_NUMBER" src/` returns **exactly one hit**, the
declaration. It is never read.

Four paths can shed a depth frame, and none resets the book; the only reset is `OrderBook.clear()`
on a NATS reconnect. A gap detector already exists in-tree at
`indicators/iceberg/assembler/match_event_assembler.py:200-238` and never sees a live tick.

**Three verifier corrections that cut this down.** `sequence_number` exists only on
`depth_by_order.proto:25`; `order_book.proto` has no sequence field, so on the primary MBP path there
is no exchange sequence to discard and the detector cannot be built there from what Rithmic sends.
MBP is not applied as an increment: `_set_mbp_level` (`order_book.py:214-225`) assigns outright, so a
lost frame self-heals on the next restatement of that price. Permanent corruption needs an MBO
delete, a lost BEGIN/END batch boundary, or a price whose only later update was its removal.

Fix shape is detection, not delivery, and it does not require JetStream: decode the key on the MBO
path, track last-seen per instrument, force `clear()` on a gap and write an `ingest_loss_events` row
so the loss is durable rather than inferred.

### #155. `HistoryPlantLease` is correct, tested, documented and wired to nothing (consistency, medium)

`HistoryPlantLease.cs:8-21` states the budget "is 1" and that it supersedes the gate in
`HistoryPlantClient`. `:28` is `new SemaphoreSlim(1,1)`; `:49-113` is the replay-priority and yield
protocol. `grep -rn "HistoryPlantLease|AcquireForReplayAsync|AcquireForLiveAsync" services/ --include=*.cs`
returns only the class itself and its test file.

Production still runs `HistoryPlantClient._historyPlantGate` (`:36-42`), declared under a comment
recording ">= 2 concurrent sessions are permitted" as UNCONFIRMED, awaited at `:90`. It serialises
replays against each other only. `LiveBarClient.cs:19` says "This is a SECOND HISTORY_PLANT login"
and takes no gate at all.

**The verifier found a shipped mitigation the audit missed**: `RITHMIC_HISTORY_SINGLE_OWNER`
(`RithmicConfig.cs:33-38, 111-122`) forces `LiveBarsEnabled = false`. It is defaulted off and absent
from `.env.example`, so it is almost certainly not set. The system is not defenceless, but the
coarse fix is not the lease.

Loss is availability only; Rithmic arbitrates by eviction, and the minute bars the live-bar client
would have carried are re-fetched and upserted on the natural key. **A tested lease that nothing
calls, sitting next to a live gate whose comment states the assumption the lease supersedes, is the
worst of the three possible states.** Either wire it and delete the gate in the same change, or
record a decision entry with an owner and a removal trigger.

This item is already half-present in Phase 8 as `RITHMIC_HISTORY_SINGLE_OWNER`, and it overlaps
Phase 10's **T4** (441 history-plant logins in 20 minutes after a restart). Sequence them together.

### #156. A failed flush destroys the batch, and the trade tape has no repair path (consistency, medium)

`flush_once` calls `_drain()` (`recorder/batch_writer.py:232`, `:306-315`), which removes rows from
the deque before any statement runs. The except branch (`:245-254`) increments `write_errors`, logs a
warning, calls `on_loss` and continues. No retry, no re-queue, no dead-letter.

Repair is asymmetric. Minute bars heal via the gap detector and the natural-key upsert. Trades do
not: `_write_synthetic_trades` calls `_live_trades_present` and a single surviving live row in the
window makes it skip synthesis and withhold coverage (`backfill/orchestrator.py:560-582`,
`:420-423`). So the range stays permanently unfillable, re-detected on every restart.

**The honest half of the design is correct and should be credited**: the coverage ledger never claims
a range it did not repair, so the hole is visible rather than silent. And the loss audit does not
share the fate of what it audits: when the `ingest_loss_events` row is itself dropped on overflow,
`_enqueue` still adds the count into `ingest_loss_rows` (`:150-158`).

Decision needed: either re-queue drained rows on a transient failure so a short outage costs latency
instead of data, or state in the orchestrator comment that a partially lost trade range is
unrepairable by design and the ledger hole is the intended permanent record. **Do not leave the
reader to infer which.**

### #157. Five directive rules cannot replay, because ctx and the ladder are not persisted (dataflow, medium)

`scripts/replay_mech_directive.py:9-21` states this itself: the ctx-only concepts and the whole
regime ladder were never persisted, so R1, R2, R5, R7 and R8 cannot fire in replay and REVERSAL_TOP
and REVERSAL_BOTTOM are unreachable. The order-by-order stream touches no disk at any setting
(`recorder/capture.py:161-187`; MBP gated behind `recorder_mbp_enabled = False` at `config.py:556`).

`ai/mech_directive.py:1-27` declares the synthesizer PURE and TOTAL, which is exactly the property
that would make it re-runnable, and it cannot be re-run at fidelity.

**This is why Phase 5's M5 has no baseline and why the mech-versus-brain comparison has not
finished.** The verifier downgraded it to medium on the grounds that the live shadow diff is durable:
`staging_mech_directives` appears in neither prune list, so it is retained indefinitely, and
`signals/repository.py:1213` already aggregates the diff. The evidence path is weaker than replay,
not absent.

Fix shape: do not store MBO. Persist a compressed ctx-plus-ladder blob on the
`staging_mech_directives` row, keyed on the `cycle_id` already there. The signal pipeline already
proves the pattern works (`signals/attempts.py` persists its own input snapshot).

### #158. No leader election for shared housekeeping (consistency, new)

`retention_reconcile_scheduled` and `data_coverage_audit_scheduled` are registered **unconditionally
in every product process** (`main.py:4097-4131`, daily 02:00 and Sunday 02:15), so all three fire at
the same instant against shared objects. `reconcile_retention_policies` issues
`remove_retention_policy` and `add_retention_policy` DDL (`main.py:1036-1041`), and
`prune_plain_tables` issues batched DELETEs against `public.*` and `booksmart_data.*` targets that
are not product-scoped (`main.py:1058-1090`).

`grep -n "is_primary|primary_product|housekeeping|owns_shared|leader" src/booksmart/main.py src/booksmart/config.py`
returns nothing, and `grep -rn "advisory_lock|pg_advisory" src/ --include=*.py` returns zero.

**This is the one place the product-partitioning argument that makes READ COMMITTED safe genuinely
breaks.** Three concurrent Timescale policy DDL transactions on one hypertable is a real
lock-contention and error path.

### #159. Cross-subject ordering can flip an inferred aggressor (streaming, new)

✅ **CLOSED 2026-08-20. REFUTED AS FILED on all three claims, and deliberately not re-filed smaller.
The full record with every line reference is D295 in `docs/work-inventory.md`; the short form is
here so this section is not read as live.**

- ❌ **The aggressor flip cannot fire.** `_infer_trade_side_from_context` reads the cached quote only
  at `nats_feed.py:1280-1285`, and that branch needs `last_trade_price` to be `None`, or the price to
  equal the last trade price with `last_trade_side` also `None`. Both fields are set on every trade
  at `:1019-1020` and reset nowhere in `src/`, so from the second trade of a process's life onward
  the tick rule at `:1272-1278` returns first. A late quote has nothing to flip.
- ❌ **MBO and MBP do not mutate one `OrderBook` from two tasks.** Both are enqueued to a single
  `asyncio.Queue` (`:219`, `:1022`) drained by one `stream()` consumer (`:434`). Separately, the
  collision this claim describes is already guarded: `process_mbo_event` returns at
  `order_book.py:100-101` once `_has_mbp_source` is set at `:257-258`, and the docstring at `:91-98`
  names the hazard in the same words this item uses.
- ✅ **The four subscriptions are real** (`:375-383`, and `nats/aio/subscription.py:88` and `:215`
  give each its own queue and task), so wire order is not preserved into `_event_queue`. The
  callback holds no `await` between reading the inference context and writing it back, so nothing
  interleaves inside it, and with the level view single-sourced the residue is bounded rather than
  permanent.

📊 **The measurement this item needed and never took is the inference rate.** `public.trades` carries
the computed `side` beside the wire `aggressor_raw` (`recorder/capture.py:368-377`). Over 30 days of
`source='live'`: **ES 10 of 8,150,402 and NQ 13 of 5,124,395, both 0.000%; GCZ6 34,914 of 767,065
(4.55%) and GCQ6 21,666 of 297,908 (7.27%)**. The path is dead on the CME index products and
load-bearing on gold, and the inferred population carries no directional skew worth the name. That
belongs in the market-dynamics ledger rather than in a defect item, and it is filed there.

~~The bridge preserves wire order across all four tick types through one channel drained by one task~~
(`NatsPublisher.cs:131, 156, 169, 175, 308`). Python then opens **four separate subscriptions**
(`nats_feed.py:319-326`), and nats-py runs one independent `_wait_for_msgs` task per subscription, so
trade-versus-BBO arrival order is not guaranteed.

That matters concretely: `nats_feed.py:855-878` infers a missing aggressor from the **cached** last
BBO, so a quote dispatched late relative to its trade can flip the inferred side. Trade side
accumulates permanently into CVD, delta, the volume profile and the SVI buckets. Separately, MBO and
MBP mutate the same `OrderBook` object from two different tasks.

Sequence after **#151**, because the bridge presence work touches the same aggressor field: the
bridge already collapses missing presence to a literal `0` for `Aggressor`, `Ssboe`, `Usecs` and
`Volume` (`MessageRouter.cs:164-185`, `NormalizedTick.cs:25-42`), which is what forces Python to
infer in the first place.

### #160. Three stale facts in AGENTS.md, one of them a STOP condition aimed at dead code

Cheapest item in the sprint and it protects every future session.

1. **`AGENTS.md:153` is stale on two of three items.** Migration 0020 gave both `market_briefs` and
   `system_metrics` an `instrument` column. Only `HedgingPressureModel.symbol` still stands.
2. **"No bridge healthcheck" is stale.** `docker-compose.yml:180-186` defines one on
   `/tmp/bridge-health`, touched every 5 s by the status loop (`NatsPublisher.cs:22`). The dependents
   still use `condition: service_started` (`:49, :86, :123`), so the readiness point survives, but
   the stated fact is wrong and a reader of AGENTS.md alone would deny the probe exists.
3. **A STOP condition points at a module that decodes nothing in production.** AGENTS.md lists "A
   Rithmic protobuf shape has changed and `feeds/rithmic/mbo_handler.py` is misaligned".
   `grep -rn "MBOHandler(" src/` returns nothing; the class is referenced only by its own module and
   its tests. The real vendor protobuf boundary is `services/rithmic-bridge/src/Proto/` plus
   `MessageRouter.cs`. **A STOP condition aimed at dead code is worse than no STOP condition**,
   because it sends the agent to the wrong file at exactly the moment precision matters.

---

## Part 4: what is deliberately NOT changing

Recorded so that a later session does not "fix" a decision that was examined and upheld.

| Decision | Verdict | Why it stays |
|---|---|---|
| **Core NATS, no JetStream** | Correct divergence | Confirmed at every layer: zero references in Python source, zero in C# source, and the server starts without `-js` (`docker-compose.yml:156`, `deploy/nats-server.conf`). A durable log over a full-rate tick tape buys durability nobody consumes and adds a stateful component plus an ack on the hot path. If one subject ever needs it, the candidate is `rithmic.front_month.>`, not the tape. |
| **Time-only partitioning, instrument via compression `segmentby`** | Aligned | One node, three products, heavily skewed to GC. A hash partition would give a fixed three-way split and cost planning time on every query. |
| **READ COMMITTED with no locks anywhere** | Correct divergence | Safety comes from product partitioning, not from single-threading. Where writers genuinely collide, `news/store.py:110-127` uses a unique constraint plus a savepoint. That is a coherent policy, not an accident. **#158 is the one exception and is filed.** |
| **14-day compression window** | Aligned, and it is the real reprocessing horizon | Migration 0016 widened it from 3 days against the measured backfill-lateness distribution, with the reasoning in the docstring. This is deliberate management of the exact Chapter 12 constraint. |
| **No continuous aggregates or materialised views** | Aligned | Zero across all 29 migrations. Every derivation is application code, which is the structural reason one indicator path can serve both live and replay with nothing to drift. |
| **Event-time windowing** | Aligned | Every window rolls on the Rithmic `ssboe`/`usecs` stamp. The wall clock is confined to freshness measures. |
| **Bounded, counted buffers everywhere** | Aligned | No unbounded queue on the hot path. The shed policy is argued per message type from what the downstream consumer does with it. |
| **Coverage ledger commits strictly after its data** | Aligned | It can lag, never lead. This is the correct answer to at-most-once delivery. |

## Filed, evidence kept, not scheduled

The audit produced 46 findings. The 11 above are the ones worth work. These were verified as real but
sized as low, and are recorded here only so they are not rediscovered as new:

`mbp_snapshots` conflict policy against `bbo_quotes` (no analytic reader today) · indicator event
tables indexed on timestamp without instrument · plain heaps pruned by DELETE rather than chunk-drop ·
bridge re-encode destroys protobuf presence (the upstream half of **#151**) · hand-copied MessagePack
tag tables in three Python modules with no shared definition · migrations are not
expand-migrate-contract · a duck-typed Rithmic decoder surviving in Python with no live caller
(the subject of **#160** item 3) · JSONL replay format with no producer · unclean process death loses
the write buffer silently · exchange timestamp compared against local wall clock at the capture
boundary · Telegram retries are not idempotent on a multi-part send · the consumer watchdog can miss
a whole-loop freeze · counter-derived live trade ids, so `ON CONFLICT` is not idempotency · Telegram
runtime knobs vanish on restart and leave two grids live at once · production `signals` and
`market_briefs` carry no lineage key while the staging tables that do expire sooner.

Unexamined surfaces the verifiers named, kept for whoever opens them: `compress_orderby` never set on
any hypertable · price stored as `DOUBLE PRECISION` in `trades` and `NUMERIC(12,4)` in the event
tables · ORM-versus-migration drift with no `autogenerate --check` · dual write to Telegram and the
database with no outbox · alert delivery sharing a failure domain with what it monitors · two engines
with no cross-engine atomicity · the options and UOA derived branch · `daily_bars` as a second
unreconciled derivation of the same quantity.

---

## Execution order

**Phase 12 in `docs/work-inventory.md`.** Two things run before the rest and one of them is a
prerequisite question, not work.

### ✅ Gate: settle the .NET prerequisite — DISSOLVED 2026-08-09, corrected here 2026-08-15

**#151 shipped** (`5ab596b`, `c185bdd`, review items at `accc1fd`, 189 of 189 passing), so the
prerequisite dissolved with it rather than being settled. **T1 is CLOSED** (D193,
`docs/work-inventory.md:850`). Nothing in Phase 10 is blocked by this gate any more.

~~Phase 9c records that no .NET SDK is installed on this host and the C# pass could not run. **#151 is
a C# change.** Install an SDK or commit to building in the Docker SDK image. Until this is answered,
**#151 cannot start and T1 stays open**, which keeps every volume-anchored item in Phase 10 blocked.~~

### First, and independent of everything

| Item | Why first |
|---|---|
| **#160** | Documentation only, zero risk, and it stops the next session being sent to dead code by a STOP condition. Do it while the prerequisite above is being settled. |
| **#150** | The only live-path safety defect. Small, self-contained, and the plumbing already exists. |

### Then, gated on the prerequisite

| Item | Why here |
|---|---|
| **#151** | Settles T1's largest term. Everything volume-anchored in Phase 10 waits behind it. |

### Then, ordered by what T1 returns

| Item | Condition |
|---|---|
| **#152** | Unconditional. Independent of T1 and of everything else here. |
| **#153** | Unconditional. Touches the live stop path, so it earns the same care as #150. |
| **#156**, **#154**, **#159** | **Only after T1 returns.** If the deficit is entirely at the bridge gate, these three are hygiene. If the transport is implicated, they become the root cause and outrank #152 and #153. |
| **#155** | Sequence with Phase 8's `RITHMIC_HISTORY_SINGLE_OWNER` and Phase 10's **T4**. Same resource, three filed items. |
| **#157** | Sequence into Phase 5, because it is the reason M5 has no baseline. Not a standalone item. |
| **#158** | Last. Real, but it needs one of the three product processes to be nominated as the housekeeping owner, which is a design ruling rather than a fix. |

### The one thing that reorders this

**If #151 shows the invalid bucket is mostly cause (b), real prints the bridge could not read**, then
the tape has been thin for the entire life of every calibration in the system. Every threshold
derived from received volume is then fitted to a fraction of the tape, which reaches the large-trade
floors, the delta stack and the volume profile alongside SVI. That would outrank everything in this
sprint and most of Phase 10.

**Nothing is being asserted.** The mechanism is located and the counter cannot resolve it, which is
precisely why splitting it comes first.

---

## Definition of done, every item

No item is complete until all seven hold. This is the protocol the operator set on 2026-08-09.

1. **Plan before edit.** The item's spec is in `tasks/todo.md` with success criteria written as a
   check that can pass or fail, never as "make it work".
2. **Red before green.** The failing test is written first and shown failing **for the stated
   reason**, then only enough code to pass it. For **#150** that means a test that emits a signal
   during a simulated blackout and fails, authored before the guard exists.
3. **Mutation on every guard.** Applied, killed, reverted and reported. A green test only proves the
   test and the code agree. Assertions come from the spec, never from the implementation.
4. **Verification with output shown.** `PYTHONPATH=src python -m pytest tests -q` and
   `ruff check .`. The `PYTHONPATH` prefix is not optional; the editable install points at the
   sibling repo. For **#151** add `dotnet build services/rithmic-bridge` and
   `dotnet test services/rithmic-bridge`.
5. **Review routing.** `opus-phase-reviewer` per commit as the default. **#150 and #153 touch the
   live emission path and earn the two-model council instead.** Both are small, so the council is
   cheap.
6. **`trace-to-request` run separately** from the defect review, so neither axis masks the other.
7. **Deploy reality.** Nothing here is config-only, so every item needs the image rebuild. **No
   migration is required by #150, #151, #152, #154, #158, #159 or #160.** **#153** may need one if
   the source argument becomes a stored default; **#157** needs a column on
   `staging_mech_directives`. Migration ordering is enforced by `scripts/deploy.ps1:544`, and a raw
   `compose up -d` bypasses it.

### Two standing hazards for this sprint specifically

- **#150 must record its decline.** A gate that suppresses silently is not shippable. The reason
  string goes into `signal_attempts` alongside `NO_CURRENT_SPECIALIST_BIAS`, or the item is not done.
- **#151 changes an observability surface, not behaviour**, so the red-before-green rule applies to
  the counter partition rather than to a signal. The test asserts that the four counters sum to
  `frames_received` for a crafted set of frames covering every exit.

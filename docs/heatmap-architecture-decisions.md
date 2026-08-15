# Heatmap architecture decision register

**Owner:** a two-model gate, by operator ruling 2026-08-12: **this agent (Opus 5, `max`) and Codex
`gpt-5.6-sol` at `ultra`**, ruling each fork independently. The operator reviews the result, so
every ruling carries the argument for the option chosen *and against the options rejected*.

**Divergence is the product.** Where both models rule the same way independently, that is cheap
confidence. Where they differ, the disagreement is recorded as a disagreement and handed up.

This is the **architecture gate**: the step between the evidence councils and `opus-planner`. It
exists because a plan bakes its architecture in silently, so a plan reviewer cannot reach these
forks without discarding the plan.

```
evidence councils  ->  THIS REGISTER  ->  opus-planner (max)  ->  council 2 (execution only)
```

## Evidence baseline

Rulings below stand on the study **as corrected**, not as originally written. Three sources, all
now on disk:

1. **§29**, the first council's corrections, written by the sibling session `840b6df4`, which ran
   the same conversation in parallel. It withdraws §27.10, §27.12's verdict column and §28.3's
   headline.
2. **§30**, a second, independent two-model panel run from this session, launched before §29
   existed and blind to it. It agrees with every §29 withdrawal, reached separately from the raw
   files, and adds five findings §29 does not contain.
3. Direct verification of the load-bearing citations, recorded inline below.

**What the corrections did to this register:** they removed the premise of two forks outright and
weakened the motivation of a third. That is the gate working as intended. Had these rulings been
folded into a plan first, the plan would have been built on §27.10 and §27.12.

---

## F1. Gateway primary. LIVE IN PRODUCTION.

**Decision:** keep `rprotocol-za` (Cape Town) as primary, or revert to `rprotocol-nyc`.

**Ruling: KEEP ZA. Confirmed, on a materially weaker basis than when first ruled.**

**What changed.** The original motivation was "99.3% delivered against 30.8%". That number is gone.
§29.4 establishes that both figures measure market-clock advancement rather than message delivery,
and §29.2 withdraws the headline comparison outright: at a 300-second window Cape Town's offered
load was **0.76x** of what New York faced, not above it. The honest size of the improvement is
**1.35x to 2.45x depending on timescale**, and §29.7 shows that feeding the table its own
application-layer RTT (90.7 ms, not the 31 ms ICMP floor) puts Cape Town at **0.79x of need, that
is, short**.

**Why keep it anyway, and this is now the whole argument.** One measurement survives every
correction and it is decisive on direction: **New York's lag never fell in any window anywhere in
1,802 seconds away from a reconnect.** Minimum change over 5 s is +0.31 s, over 30 s +14.04 s, over
60 s +32.94 s. A link holding 190 seconds of backlog with any spare capacity drains; New York never
did, at any backlog depth. Cape Town drained 24 seconds of backlog in 5 seconds at 6,393 msg/s,
twice, without a reconnect. A reconnect discards a backlog, it does not deliver it, so a lag
collapse carrying 31,963 messages in 5 seconds can only be catch-up. That is a qualitative
difference in kind, not a ratio that a window choice can manufacture.

**Why not revert.** The two states are not symmetric. New York is not an unproven alternative, it is
a **state proven broken**. Reverting resolves doubt about the new state by returning to one already
measured as failing.

**Why not "revert until a longer ZA run proves it".** Self-defeating: the longer run can only be
gathered on ZA.

**What this ruling explicitly does NOT claim,** because the study can no longer support it: that
Cape Town is sufficient for New York's offered load, that it is the only viable gateway, or that
the feed now delivers everything. **Cape Town has never been tested at the load that broke New
York.** It is better, by a bounded amount, in a way no confound explains away.

**What would overturn it:** a matched-load test (counterbalanced A/B/A at the same market times)
showing the gap inside measurement error, or ZA reconnects appearing at NYC's rate. Note the
rule-of-three bound: zero reconnects in 0.249 h gives a 95% upper bound of **12.0 reconnects/hr**,
exactly NYC's observed rate. The ZA run cannot yet distinguish "fixed" from "unchanged" on
reconnects alone; it is the drain behaviour that carries the ruling, not the zero.

**Reversibility: HIGH.** One `sed` on `.env.prod` plus a recreate. Rollback held:
`RITHMIC_GATEWAY=rprotocol-nyc.rithmic.com`,
`RITHMIC_GATEWAYS=rprotocol-nyc.rithmic.com,rprotocol-za.rithmic.com`.

**Codex (ultra) position:** ruled the evidence, not the fork. Its verdict on the evidence is
consistent with this ruling: "gateway/session selection clearly affects observed performance"
survives, "only Cape Town has enough capacity" does not.

---

## F2a. Failover order. CONFIRMED by three independent routes.

**Ruling: `za, sg, ie, nyc` stands, as a latency ranking and nothing more.**

**Why it is safe to rule while so much else moved.** The §27.12 table is `322.9 / rtt` throughout,
so the absolute byte rate cancels algebraically and the table is a ranking of reciprocal RTTs
wearing a verdict column. §29.7, my council and Codex reached this separately. The **ordering**
depends only on the RTT ranking; the **verdicts** depend on the withdrawn 4.5 MB/s requirement.

**Why not `za, nyc, sg`** (the order first proposed in §27.9): it puts the worse host first on the
one input not in dispute. Superseded.

**Correction carried into this ruling:** it was never a demonstrated *capacity* ranking, and the
study asserted it as one. It is a latency ranking used as a proxy.

**Known weakness, not yet fixed:** six of the eight rows used DNS-resolved connect times, and
§27.11 already showed a gateway can serve from an address its hostname does not return. **The RTTs
should be re-measured against `/proc/net/tcp6` per host.** Cheap, not yet done.

---

## F2b. Is a degraded fallback acceptable. PREMISE WITHDRAWN.

**Status: the question as posed no longer exists.** It asked what to do given that "no fallback
restores correct behaviour". §29.7 withdraws that claim along with "break-even is about 72 ms" and
"Cape Town is the only gateway below the line". Fallback viability is **unmeasured**, not
impossible.

**Ruling: keep the four-entry list. No further action on viability until a gateway is measured
under load.** Ruling in either direction now would be inventing a constraint.

**But a real defect surfaced in its place, and it is F6.**

---

## F3. MBO vs MBP. Unblocked in one direction, and now has a cheap decisive test.

**Ruling: no final ruling, but the fork has moved and the provisional lean has changed to
"MBP as the book, MBO as an overlay".**

**What changed, and it is the largest movement in the register.** §27.10, the claim that killed
MBO, is **withdrawn**. Its DELETE-vs-CHANGE asymmetry was manufactured by the probe: at
`probe_mbo_resync.py:114-118` an unknown CHANGE is counted and never inserted, so every later
modification of that order counts again, while an unknown DELETE is terminal and counts once. The
sibling session drove this directly: **a feed that lost exactly one message reports 100% CHANGE
orphans against 0% DELETE orphans**, and ten missing orders produce the same `orphan_change` as
one. So MBO is no longer disqualified.

**Why the lean nonetheless moved toward MBP.** Verified directly, not taken from a council:

* `MessageRouter.cs:253-272` copies every MBP level with **no cap** (`bidCount` is
  `book.BidPrice.Count`), and `NormalizedTick.cs:88-104` forwards all four MBP arrays plus
  `MbpUpdateType`. **The MBP path is already plumbed end to end.**
* MBP carries `SNAPSHOT_IMAGE` on subscribe and resubscribe; MBO has no equivalent at all.
* A liquidity heatmap renders **size at price over time**, which is MBP's native shape. Per-order
  identity is a feature, not the primitive.
* `mbp:NQU6` is the largest single stream in BENCH 2, larger than `mbo:NQU6`.

**Why not pure MBO (option A).** Its surviving advantage is per-order identity, and that advantage
is narrower than it appears: order priority **is** on the wire at `depth_by_order.proto:34`
(`depth_order_priority`) but is **not forwarded**, verified by grep against `NormalizedTick`. True
queue position is unavailable today on either path without a bridge change. MBO also carries an
unmeasured warm-up cost that MBP's snapshot bounds by construction.

**Why not pure MBP (option B).** It discards iceberg detection and any future queue-position work,
which the platform already invests in elsewhere. That is a real product loss and it is avoidable.

**New evidence, found during the frontend pass, and it weakens option A further.** §9 argues that
order count is an MBO differentiator: "because the book is MBO, this design gets 33 contracts across
7 orders for free", and 33-across-1 versus 33-across-7 is a genuine structural distinction for
iceberg and spoof reading. **That argument is wrong. MBP carries order count per level natively**,
at `services/rithmic-bridge/src/Proto/order_book.proto:35` and `:40`, as `bid_orders` and
`ask_orders` (`MNM_MARKET_DEPTH_BID_NO_OF_ORDERS`). No reconstruction is needed to obtain it.

The symmetry is exact and worth stating plainly, because it changes what the fork is about. Each
path has one extra field sitting on the wire that the bridge does not forward: MBO has
`depth_order_priority`, MBP has `bid_orders` and `ask_orders`. Verified by grep, `MessageRouter.cs`
and `NormalizedTick.cs` carry neither. **So both paths need one small bridge change to reach their
respective advantage, and the count-per-level half of MBO's case disappears.** What MBO uniquely
retains is the identity of an individual order across its lifetime, which is what queue position and
true iceberg tracking consume, and nothing else.

§9's `orderCount` field in the column frame therefore survives the fork whichever way it goes, which
is a point in favour of §9's advice to carry it from day one.

**Why option C.** It takes the snapshot-bounded, structurally orphan-immune stream as the picture
the heatmap draws, and keeps MBO for the per-order features that need it. The two are already
carried on the same connection, so this costs no additional bandwidth.

**The decisive test, and it is cheap.** One question, not two. §22 has already measured the routine
MBP update at **two price levels** and ruled both bridge source comments wrong, so there is no open
contradiction there. What remains unmeasured is **how many levels a `SNAPSHOT_IMAGE` carries**.
§22.2 establishes that MBP sends one on subscribe and resubscribe; nothing measures its depth, and
§22.1's "921 levels per side" running maximum is almost certainly it.

That single number decides the fork. If the snapshot is full depth, MBP gives a bounded, self-
healing book on every reconnect and option C is settled. If it is shallow, MBP updates are
two-level increments with a thin reseed, its structural advantage over MBO shrinks to the absence
of the orphan class, and F3 falls back to the BENCH 3 re-run on the ZA link. Running the MBO-vs-MBP
ladder diff from §7 alongside it costs nothing extra.

This is cheaper than the BENCH 3 re-run, it uses local NATS only, and it should go first.

**Reversibility: LOW**, which is why it stays open until that measurement exists.

---

## F4. Bridge placement. MOOT, recorded with a trigger.

**Ruling: unchanged. Moot while F1 holds.**

The case for colocation was instrumental: cut RTT, because RTT was believed binding. F1 cuts RTT
without moving anything. Recorded rather than dropped so it is picked up as a known deferral with
its reasoning intact.

**Triggers to reopen:** ZA measured insufficient under matched load; or F6's flap loop turning out
to be real and relocation being cheaper than the alternatives.

---

## F5. Subscription volume. PREMISE WITHDRAWN.

**Ruling: keep MBO and MBP on all three products. No reduction.**

**Why.** This fork existed only to fit the feed into a pipe that could not carry it, sized by the
4.5 MB/s requirement. §29.8 withdraws that requirement: it was `1.37 / 0.308`, and the 1.37 MB/s
was an interface counter carrying the Rithmic session, the live-bar session, both NATS connections
and ACKs. The plausible band is **0.09 to 0.35 MB/s**, and per message the discrepancy was 4.3x,
not 13x, because the two figures were taken at market rates differing by 3.2x that nobody
normalised for.

With no measured requirement there is no measured shortfall to cut coverage against. Reducing
subscriptions would pay a permanent product loss (GC is the flagship; ES and NQ feed cross-context)
to solve a problem that has not been shown to exist.

**What would reopen it:** an actual payload measurement (count `payload.Length + 4` inside
`ReadFrameAsync`, keyed by template id) showing a real shortfall at Cape Town under matched load.

---

## F6. NEW. The failover selector can flap, and the repoint aimed it at Cape Town.

> **Status 2026-08-12: CONFIRMED IN PRODUCTION, and moved to the defect register as §39 D5.** The
> bridge log carries the full chain with gateway identity on every attempt: ZA failed three
> consecutive times, the selector advanced to SG, SG connected and held for a minute, the 60-second
> timer fired `rithmic.session_stable_backoff_reset`, and the next reconnect went straight back to ZA
> and failed again within ten seconds. This heading is left in place as the record of where the
> defect was found; the current entry and the proposed change are at §39 D5.

**Raised by §30.2. Not present in §29. This is a defect, so it is surfaced and NOT patched.**

**Mechanism.** `GatewaySelector.ReportStableSession()` sets `_index = 0` unconditionally, and it is
called from a 60-second one-shot timer in `RithmicConnection.cs`. Any session surviving 60 seconds
returns the preference to the head of the list **and bypasses that gateway's own cooldown**.
Rotation away requires three consecutive *transport* failures; auth failures never rotate.

**Why it matters now.** Before the repoint the head of the list was New York. It is now Cape Town,
the one gateway with a documented 3 h 35 m outage. If Cape Town flaps on a timescale longer than
60 seconds and shorter than the cooldown, the selector keeps returning to it instead of settling on
the fallback. The behaviour is not new; the repoint pointed it at a different host.

**Not measured:** whether it fires in practice. It is a code reading and the control has not been
run.

**Finished but unapplied, per the no-autonomous-bug-fixes rule.** The decision the operator owns is
whether `ReportStableSession()` should reset the index at all, or only clear the failure counter.
The narrow change is to drop `_index = 0` and keep `_consecutiveTransportFailures = 0`, so a stable
session stops counting toward rotation without dragging the preference back to a flapping head.
**Not applied.** The test that would pin it: a fake selector driven through flap-recover-flap with
the 60 s timer fired between, asserting the index does not return to 0 while the head is in
cooldown.

---

---

# Frontend forks

Added 2026-08-12 after the operator asked whether frontend was in scope. **It was wrongly excluded.**
The first draft scoped the render path out as execution detail. That was an error: the forks below
are architectural, they are hard to reverse, and **F8 is coupled to F3**, so F3 cannot be closed
cleanly without it.

**Boundary held:** these rule transport, rendering technology and data lifetime. They do **not**
rule visual design, layout or interaction. Precedent: FX ships with no UI by operator ruling, with
visual surfaces designed by a separate session. The heatmap's *appearance* is not this register's
to decide, and `docs/frontend-v2-sprint-plan.md` remains the design authority (closed as work by
the 2026-08-07 ruling; not resurfaced here).

## Frontend forks: F7 to F14

**Read this preamble before any ruling below.** The first draft of F7 to F10 was written without
reading §4 to §14 of the study, which had already ruled every one of them in more detail, and
without the original brief, which named specific techniques. Two of the four first-draft rulings
were wrong and one rested on a false blocker. What follows replaces them. Where the study already
ruled, this register **records and stress-tests** the existing ruling rather than inventing a new
one; re-litigating settled work is how the first draft went wrong.

**A second correction, and it is larger than it looks.** The pipeline the brief asks to investigate,
React → WebSocket → Web Worker → TypedArrays → GPU, **is already built as far as the TypedArrays**.
`frontend/src/services/ws/` is 1,736 lines with tests: a dedicated worker owning one socket and
decoding off the main thread (`worker.ts`, 242 lines), binary MessagePack decode already live
(`codec.ts`), JWT subprotocol negotiation, backoff, and a close-before-open unauthorized route. Only
the GPU stage is missing. Several forks below are therefore not "choose an architecture" but "extend
one that exists", which is a materially different and cheaper question.

## F7. Rendering technology. FIRST RULING REVERSED.

**Decision:** canvas 2D with an `ImageData` buffer, WebGL2, WebGPU, or a charting library.

**Ruling: WebGL2, on a single dedicated canvas. This REVERSES the first draft's canvas 2D ruling.**

**Why the reversal.** The first draft ruled canvas 2D on the argument that "the work is titled GPU
heatmap and that framing presumes the answer", sizing the grid at roughly 200 price levels by 600
columns. §4 had already done that arithmetic properly and reached the opposite result: at 1000
columns by 400 price rows, canvas 2D must issue **400,000 `fillRect` calls per frame**, which will
not hold 60 fps. The first draft's smaller grid was assumed, not measured, and it was assumed small
enough to reach the answer it wanted. §4's version is the correct one.

**The decisive property, and it is the brief's own requirement.** The brief asks for a renderer
"whose cost depends on visible screen area rather than accumulated history". A texture-based
heatmap has exactly that cost model and canvas 2D does not: the GPU version uploads one column of
texels per sample interval and draws **two triangles**, with the fragment shader doing the lookup,
so frame cost is a function of screen pixels and is constant in history length. Canvas 2D's cost
scales with the number of visible cells. The requirement selects the technology; this is not a
preference.

**Sizing, from §4, for ES at a 0.25 tick and a ±200 tick window:** 400 visible price rows, allocate
1024; 2048 ring columns; `RG16UI` at 2048 × 1024 × 4 bytes = **8 MB** VRAM, 16 MB for two channels.
Per-column upload is `texSubImage2D` of 4 KB, 20 times a second, so **80 KB/s**. Trivial on any GPU
of the last decade.

**Why not WebGPU.** WebGL2 already provides integer textures (`R16UI`, `RG16UI`), `texelFetch` with
no filtering, and VAOs. That covers the heatmap, the price line and the axes. WebGPU buys compute
shaders, which nothing in this design needs, at the cost of a narrower browser floor and a second
code path. §4 ruled this and it holds. Revisit only on a measured wall.

**Why not a charting library.** None is installed, and §5's layering rule means a third-party canvas
is a foreign render loop the engine cannot coalesce.

**Why not canvas 2D, restated as the argument against the option I first chose.** It meets the
requirement only at grid sizes smaller than ES actually needs, and its failure mode is a frame-rate
cliff during exactly the bursts the surface exists to display.

**The blocker the first draft missed entirely.** §5 records that `ChartEngine` **explicitly forbids
a second synced canvas**, a rule written because a hybrid produced a class of bugs in v1. A WebGL
canvas under the 2D canvas reintroduces precisely that. §5's resolution is **B1: a dedicated
`HeatmapEngine` on a single WebGL2 canvas** drawing every layer itself and reusing `axes.ts`,
`view.ts` and `tokens.ts` for maths and theme, making the heatmap a sibling surface rather than an
overlay. B2, teaching `ChartEngine` to render its 2D pass into the WebGL canvas, is correct and
considerably more work.

**§13.3 flags B1 as needing operator confirmation rather than assumption. It is still unconfirmed
and it is carried below as an open item, not as a ruling.**

**What would overturn F7:** a measured frame budget showing the real grid is small enough for canvas
2D. That measurement is BENCH 4 and it has not run.

**Reversibility: MEDIUM.** One module behind a grid interface.

## F8. Transport to the browser. RULING SURVIVES, ITS STATED BLOCKER DOES NOT.

**Ruling: aggregate server-side into a fixed price-by-time grid, ship binary frames. This survives,
and §9 specifies it in more detail than the first draft did.**

**§9's pipeline, which is the ruling in full:** C# `BookState` and a `ColumnSampler` at 50 ms, a
binary column frame on a new `rithmic.heat.<product>.<exchange>` subject, a Python relay of opaque
bytes (§9 estimates ~40 lines in `server.py`), Caddy, the existing Web Worker, then `HeatmapEngine`.

**The structural argument that survives intact, and it is the best reason for this ruling.**
Server-side aggregation to a price-level-by-time grid makes **the wire format identical whether the
source is MBO or MBP**, because a per-order stream and a price-level stream collapse to the same
ladder over time. The frontend can therefore be specified, built and tested before F3 is ruled, and
F3's outcome cannot invalidate it.

**The first draft's blocker was false and is withdrawn.** It stated that `WS_PORT` 8765 is not
published in `docker-compose.yml` and that therefore "no browser can connect today". The port fact
is true and the conclusion does not follow. `deploy/Caddyfile:70-77` already routes `/ws/gc*`,
`/ws/es*` and `/ws/nq*` to `booksmart:8765`, `booksmart-es:8765` and `booksmart-nq:8765`, and its
own comment at :69 says the backend is reached "on its container's unpublished :8765". Browsers
connect through Caddy over TLS, not to the host port. **There is no compose change required and no
precondition here.**

**Are binary WebSockets through Caddy appropriate? Yes, and it is not a prediction, it is already
running.** `src/booksmart/websocket/server.py:627` returns `msgpack.packb(...)` and
`frontend/src/services/ws/codec.ts` decodes `ArrayBuffer` through `@msgpack/msgpack` today. Binary
frames traverse this exact Caddy path in production.

*Mechanism, not measured:* `deploy/Caddyfile:43` sets `encode zstd gzip`. That directive compresses
HTTP responses and does not apply to frames on a connection that has completed a WebSocket upgrade,
so compact binary column frames should pass through untouched. It is worth one confirmation on the
wire before Phase 2 depends on it, because a proxy that did recompress a hand-packed binary frame
would waste CPU on both ends for no size gain.

**Reversibility: LOW.** It shapes both ends.

## F9. Wire format for the column frame. NEW FORK, split out of F8.

**Decision:** custom binary, MessagePack, Protobuf, or FlatBuffers. JSON is not a candidate.

**Ruling: a custom little-endian binary frame for the column stream, MessagePack retained for
control and metadata frames. §9 ruled this; the reasoning below is the argument against each
rejected option, which §9 states only briefly.**

**CORRECTED 2026-08-12 by the Codex leg: §9's specific layout is broken, the format choice is not.**
§9 gives the payload as a sparse array of `(row: u16, qty: u16, orderCount: u8)` and justifies the
custom format because it "decodes into a `Uint16Array` view with zero parsing". It cannot: that
record is five bytes, so record `n` starts at byte `5n`, and a `Uint16Array` view needs an even byte
offset. Verified by execution, every odd record throws `start offset of Uint16Array should be a
multiple of 2`. As written the layout forces the per-field parsing it exists to avoid.

**Adopt separate numeric planes instead of a packed record:** all rows contiguous, then all
quantities, then all counts. One aligned view per plane, no padding, and a plane uploads straight
into a texture without a gather. A six-byte padded stride also works and is worse. Header keeps
magic, version, symbol id, column index, epoch ms, base tick, row count and the `RESYNC` flag.

**Why custom binary wins here specifically:** a hand-rolled layout decodes into a `Uint16Array`
**view** with zero parsing and zero copying. That is the whole argument, and it is exactly what the
brief's "TypedArrays" stage wants. A schema library must walk fields and allocate objects.

**Against MessagePack:** it is already a dependency and it is the right tool for the control frames,
so this is not a rejection of the library. For the column stream it encodes a homogeneous numeric
grid as a tagged structure, paying per-element type tags for elements that are all the same type,
and yields JavaScript objects rather than a typed-array view.

**Against Protobuf:** earns its place on heterogeneous, evolving, cross-language messages. This is
one homogeneous numeric grid with a version byte. It adds a code generation step and a dependency to
solve an evolution problem this frame does not have.

**Against FlatBuffers:** closest competitor, since it also gives zero-copy access. It still imposes a
schema compiler and a vtable indirection per access, to deliver what a fixed-layout struct gives
directly for a frame whose layout is fully known.

**Against JSON:** the brief says not to assume it and the brief is right. It would roughly triple
the bytes, force a parse per frame, and produce garbage-collected objects at 20 Hz.

**Reversibility: MEDIUM.** Both ends change together, but the header carries a version byte
precisely so they can.

## F10. Backpressure. NEW FORK, and the codebase has already ruled it.

**Decision:** how the client avoids an unbounded queue during ES bursts.

**Ruling: coalesce the liquidity column stream to the newest state and drop stale columns rather
than queueing. Never replay a backlog on resume.**

**CORRECTED 2026-08-12 by the Codex leg. The first draft said this "is not a new policy; it is the
policy this repo's WebSocket layer already runs". That was wrong and the correction is load-bearing
for the estimate.** What exists is the *classification*, not the *mechanism*.
`ConnectionManager.ts:158-162` stores a latest frame for late-subscriber replay and then dispatches
**every** frame to every listener regardless. Nothing suppresses, drops or bounds anything. So a
bounded mailbox per topic, keeping the newest replace-semantics frame and discarding what it
supersedes, is **new work** that the browser-side estimate must carry.

**The confirming evidence, which is stronger than an argument.**
`frontend/src/services/ws/latestFrameCache.ts` already encodes the exact distinction the brief
draws, and states the membership rule in its own header: **latest-state, replace-semantics** frames
"whose consumers read the whole frame as the CURRENT state (each frame fully supersedes the last)",
against **genuinely per-event, accumulating** streams where "a fresh subscriber must build up from
the ring / history, not from one stale frame". The allowlist at :28-37 already places `COB_SNAPSHOT`,
the order-book snapshot, in the coalescable bin, and the header text explicitly excludes `TRADE`,
`PRICE_TICK`, `LARGE_TRADE` and `UOA` from it.

So the brief's instinct, merge obsolete liquidity updates and handle trades separately because
individual executions may need retaining, matches a distinction this repo has already reasoned
about and written down, and a heatmap column is a `COB_SNAPSHOT`-class frame by the same test: each
column fully supersedes the last for its index. That classification is the right seam to build the
mechanism on. It is not the mechanism.

**The rest of the policy, from §7.5 and §10:** a suspended tab stops `requestAnimationFrame`, so on
resume the client discards the live ring entirely and re-requests the visible range rather than
replaying twenty minutes of columns. On a WebSocket drop the client keeps its tile cache, because
history is immutable, and discards only the live ring.

**The collision the operator should rule on, and it is the reason this fork is worth writing down.**
The brief's trade-retention half is currently **moot for this surface by the operator's own later
ruling**. §11 records trade bubbles as out of scope, 2026-08-10, and notes that descoping them
removed "the one overlay that needed per-event fidelity rather than sampled state, and with it the
separate trade-retention path in the worker", leaving every remaining stream coalescable. The
retention path returns if and only if trade bubbles return.

**RULED by the operator, 2026-08-12: bubbles stay out.** "i dont need bubbles, i have the large
trades overlay". `largeTrades` is a registered chart overlay
(`useOverlayData.ts:220-222`, `levelsOverlay.ts:255`), so aggression context comes from a surface
that already exists. Backpressure therefore stays a single uniform rule with no per-event retention
path anywhere in the worker.

**Reversibility: HIGH.** It is worker policy.

## F11. History and zoom. FIRST RULING SUPERSEDED BY §6.

**Ruling: the fixed-ratio server-side LOD pyramid of §6, with tiles cached client-side. This
supersedes the first draft's "server-side ring buffer, no persistence", which answered only the live
half and dropped the brief's multi-LOD historical zoom requirement entirely.**

Base 50 ms, each level aggregating 4 columns of the level below: L0 50 ms, L1 200 ms, L2 800 ms, L3
3.2 s, L4 12.8 s, L5 51.2 s. Six levels span 50 ms to a full 14 hour session. The renderer picks the
level where one column is nearest one screen pixel and **never uploads more columns than the canvas
is wide**, which is what makes pan and zoom independent of retention and satisfies the brief's
screen-area cost model on the history axis as well as the live one.

**The aggregation operator matters more than the tiering, and this is the subtle part.** Averaging
destroys the feature the heatmap exists to show: a 400-lot wall resting 2 seconds inside a 51-second
column averages to nothing. §6 stores **two channels per texel, time-weighted mean and max**, in one
`RG16UI` texture. Mean answers "how thick was the book here", max answers "was there ever a wall
here".

**Client requests whole tiles** of 512 columns keyed by `{level, tile_index}`, held as GPU textures
in an **LRU that is not optional** (§7.7). Live and history share one monotonic column index from
session open, so the live ring is simply the tail of L0 and history navigation needs no special case.

**On persistence, the first draft's instinct survives in reduced form.** §12 puts recording and the
pyramid in Phase 4, after a live-only ring in Phase 3, so the live picture does work first on memory
alone. The first draft was wrong to rule persistence out, not wrong to sequence it second.

**Reversibility: LOW for the addressing scheme, MEDIUM for the tiers.**

## F12. Which surface it lives on. ✅ RULED 2026-08-14. The heading below is superseded.

> ✅ **RULED BY THE OPERATOR, 2026-08-14T13:15, and this entry is F12's home so the ruling belongs
> here.** The heatmap **mounts behind the main chart** and spans **the chart's entire viewable range**,
> 3 days initially, with the stated intention of 7 days or more in a later sprint. Recorded at
> `docs/heatmap-poc-plan.md:116` (`af2eb24`) and in `tasks/operator-rulings.md` (`253be02`), and closed
> with its technical half as **D249** on 2026-08-15.
>
> **This entry was measured as open at 10:59 that morning and the ruling arrived at 13:15**, in direct
> response to the check that found it open (`docs/heatmap-feasibility.md` §61 and its correction box).
> It was never updated here, so three documents went on citing this heading as the authority for F12
> being deferred. **Written to this entry on 2026-08-15, which is a day and a half late for a ruling
> the register captured correctly on the day.** A ruling reaching the register is not the same as a
> ruling reaching the entry that owns the question.
>
> **The mechanism, which was the real gap and is answered:** a WebGL2 canvas behind a canvas-2D chart
> looked like the forbidden second-synced-canvas pattern. It is not, because the heatmap renders to an
> offscreen canvas and is blitted into the chart's own pass by `ChartEngine.registerOverlay` with
> `drawImage`, so nothing is synced to anything. It must register **first**, since anything registered
> earlier is drawn over. Feasibility §61.3. The span question is answered by the persisted column
> store's tier ladder, feasibility §61.5.
>
> **What is NOT settled by this:** raising the span past **7 days**, which is a retention question
> against the 8 GiB ceiling rather than a surface one. Ask it when that sprint is scheduled.

**Superseded ruling, kept as the record of what was open.** Still deferred, and still deliberately not
mine. §13.6 leaves it open in the same terms:
a new rail page, or a chart type inside the existing chart page. §5's B1 leans to a sibling surface,
and §13.3 asks the operator to confirm the single-canvas rule rather than assume it. Existing
features are `chart`, `flow`, `intel`, `options`, `orderflow`, `structure`, and no heatmap surface
exists.

**What is NOT deferred, because §11 already ruled it against the five screenshots.** The brief asked
where the resting-order bars with size numbers belong. §11 rules: **plot area, then the DOM ladder
gutter, then the price axis, with the ladder on the right**, immediately left of the axis, because
the eye already travels left to right into the newest column and the ladder continues that motion,
where on the left it would sit at the oldest data and read as unrelated. `ChartEngine` has the
mechanism already (`GUT = 136`, `RIGHT_EDGE_SLOTS = 4`); the heatmap wants roughly `GUT + 90` and a
larger right-edge margin so the newest column is not jammed against the ladder, both configurable
and tuned against a live tape rather than fixed now. **This directly answers the brief's question
about increasing the distance between the latest column and the price axis: yes, via the right-edge
margin.**

**The three palettes are also already ruled** and the brief's limit of three is met exactly: Abyss
(magma, default), Ice (mako), Polarity (two-sided diverging, the only one encoding side as well as
size). All perceptually uniform, with intensity clipped at a session percentile rather than the
running maximum so one 2000-lot print does not flatten the session's contrast.

## F13. POC product. RULED: NQ, and it corrects the study's own assumption.

**Ruling: model the design on NQ. Operator direction 2026-08-12, "model our work on the most
stressful product", combined with a measurement that names which product that actually is.**

§13.5 frames the choice as GC versus ES and calls ES "the honest stress test". §12 Phase 0 assumes
ES. **Both are wrong on this feed.** Over the same 1,799 second BENCH 3 run, MBO message volume was:

| product | DELETE | CHANGE | total | vs ES |
|---|---:|---:|---:|---:|
| NQ | 138,776 | 60,957 | **199,733** | **2.43x** |
| ES | 66,342 | 15,831 | 82,173 | 1.00x |
| GC | 12,965 | 17,955 | 30,920 | 0.38x |

These are message counts, so they are unaffected by the withdrawal of §27.10's orphan *rates*; only
the ratios computed from them were withdrawn, not the counts themselves. Independently,
`mbp:NQU6` was the **largest single stream in BENCH 2** at 424,383 messages, 27.2% of the whole run.

**So NQ carries roughly two and a half times ES's load and is the correct stress target.** Designing
against ES would have understated the peak by that factor, and the error would not have surfaced
until a late benchmark.

**What would overturn it:** a session where the relative order inverts. Worth re-checking at the
September ES and NQ roll, since contract life affects depth (see the roll-contamination result on
`minute_bars`).

**Reversibility: HIGH.** It is a choice of test target, not of design.

## F14. Does the Python runtime still need its MBO subscription. NEW FORK, surfaced from §13.7.

**Not ruled, and it is a replace-do-not-accumulate obligation rather than a design choice.** If the
bridge owns the book, `feeds/nats_feed.py`'s MBO consumption may be redundant, and removing it would
materially cut load on the Python runtime. It requires its own check of what depends on it, and it
is exactly the kind of superseded path the design principles require deleting in the same change
rather than leaving to accumulate.

---

## Corrections this register absorbed

Recorded because the reversals are the point of the gate.

| Was ruled | Now |
|---|---|
| F1 on "99.3% vs 30.8% delivered" | Both figures withdrawn. Ruling holds on drain behaviour instead |
| F2b "no fallback works, ZA is a single point of failure" | Claim withdrawn. Viability unmeasured |
| F3 blocked by "bad in the depth" | That finding withdrawn as a probe artefact. Lean moved to MBP-as-book |
| F5 gated on a 4.5 MB/s requirement | Requirement withdrawn. No reduction |
| §27.6 "Cape Town has a poor record on both axes" | Half withdrawn; its own source ruled the soak unattributable |
| **F7 canvas 2D over WebGL** | **REVERSED to WebGL2.** §4 had already sized it: canvas 2D needs 400,000 `fillRect` calls per frame at 1000×400 and cannot hold 60 fps |
| **F8 blocked by "`WS_PORT` is unpublished, no browser can connect"** | **Blocker withdrawn.** `deploy/Caddyfile:70-77` already routes `/ws/{gc,es,nq}*` to the containers' unpublished :8765. No compose change needed |
| **F9 "server-side ring buffer, no persistence"** | **Superseded by §6's LOD pyramid.** The first ruling answered only the live half and dropped multi-LOD historical zoom, an explicit brief requirement |
| **§9 "order count is an MBO differentiator"** | **Wrong.** MBP carries it natively as `bid_orders`/`ask_orders` (`order_book.proto:35,40`) |
| The whole frontend half treated as unruled | **Already ruled in §4 to §14**, which the first draft did not read. The register now records and stress-tests those rulings rather than re-inventing them |

## Next measurements, in the order they should run

1. **MBP snapshot depth and the MBO-vs-MBP ladder diff** (F3). Cheapest, most decisive, local NATS
   only, no Rithmic traffic and no mobile data.
2. **Re-measure gateway RTTs against `/proc/net/tcp6`**, not DNS (F2a).
3. **BENCH 3 re-run on the ZA link** with the distinct-id counters the sibling session already
   wired, for the steady-state orphan floor (F3's fallback if MBP is not full depth).
4. **Per-frame payload measurement** inside `ReadFrameAsync` (F5, and it closes §29.11's first open
   question).
5. **Confirm binary frames survive Caddy's `encode zstd gzip` unrecompressed** (F8). One wire
   capture. Mechanism says an upgraded WebSocket is unaffected by HTTP response compression, but
   Phase 2 depends on it and it is one observation.
6. **BENCH 4, the frame budget** (F7). It is the only measurement that could overturn WebGL2 back
   toward canvas 2D, and it cannot run until Phase 2 delivers real columns.

## Open items reserved for the operator, not ruled here

Four questions the gate deliberately does not answer, recorded so a planner does not answer them
silently by picking whichever is convenient.

1. **The single-canvas rule** (§13.3, F7). §5's B1 makes the heatmap its own WebGL2 surface rather
   than an overlay on `ChartEngine`, which respects the existing rule instead of arguing with it.
   §13.3 asks for operator confirmation rather than assumption, and it is still unconfirmed.
2. **Which surface it lives on** (§13.6, F12). New rail page, or a chart type inside the chart page.
3. **Do trade bubbles come back** (F10). The brief asks for per-execution retention; the operator's
   2026-08-10 ruling descoped bubbles and removed the retention path with them. The two are the same
   decision and it is a scope call.
4. ~~**ES or GC for the POC** (F13). GC is the primary product and the easier benchmark; ES is the
   honest stress test.~~ **Superseded: F13 is RULED NQ** (see F13 above). The entry is struck rather
   than deleted because the ruling's point is that the question as posed here offered the wrong two
   options, and the measurements since agree: NQ has the worst churn per resting level of the set at
   5.3 prices touched per level, against ES at 1.1, so ES is not the stress test this list assumed.

## Out of scope here

Nothing on the render path any more; F7 to F14 bring it inside the gate, because the original brief
specified it and §4 to §14 had already ruled it. What remains outside is the implementation plan
itself, which belongs to `opus-planner` and then council 2.

---

## Addendum, 2026-08-12. One new fork, one fork narrowed, two recorded constraints

Added after the original fourteen because §32's fact-check of the existing liquidity pipeline
changed what F3 is actually deciding, and opened a source question the original list did not contain.

### F15. NEW. Where the heatmap grid is sampled

**The question.** `indicators/liquidity/heatmap.py` already keeps a 60-minute ring of `DepthFrame` at
100 ms with 3000 levels (§32.1). Does the heatmap grid derive from that ring, or is it sampled
independently at the bridge?

| Option | For | Against |
|---|---|---|
| **A. Reuse `DepthFrame`** | one sampler, one cadence, no second view of the book; satisfies replace-do-not-accumulate | the renderer inherits whatever gaps the analytics path tolerates, and analytics may drop a frame without anyone noticing, where a heatmap column gap is visible; `dict[float, int]` per frame must be converted to a grid anyway |
| **B. Sample independently at the bridge** | guaranteed contiguous column stream; the grid is produced once, in C#, already in the shape the wire wants | two samplers over one book, which the project rules dislike; the two can disagree and nothing detects it |
| **C. Reuse the ring, add a contiguity guarantee to it** | one sampler, and the guarantee is stated rather than assumed | changes a live analytics path to serve a display path, which is exactly the coupling a new concern is supposed to avoid |

**Not ruled.** The deciding measurement is whether `_frames` is in fact contiguous in production, that
is, whether the 100 ms capture at `heatmap.py:167` ever misses an interval under NQ load. One count of
inter-frame timestamp gaps over a live NQ session settles it. If it is contiguous, A. If it drops
frames, B, because the operator's stability priority puts a visible column gap above sampler
tidiness.

**Reversibility: high.** The grid producer is one module either way; switching source is a change of
input, not of architecture.

**What this fork is NOT.** It is not "re-examine the existing pipeline". It works, it feeds live
signals, and rewriting it hits the STOP condition on deleting implemented logic that was not ours.
The fresh-eyes scope is this one question about its suitability as a source.

### F3, NARROWED. MBO is no longer load-bearing for any v1 marker

§32.6 changes the argument rather than the ruling. All three v1 markers (absorption, refill/iceberg,
pull-without-fill) are reachable from MBP depth plus the trade stream, both of which are already on
the wire. MBO's remaining unique contributions are queue position and exact per-order cancel
discrimination, and no v1 surface consumes either.

The hybrid lean stands, but its justification is now the opposite of what it was. Earlier the hybrid
was defended as "MBO buys the markers, so accept the fragility". It is now: **MBO buys nothing in v1,
so it can be added later behind evidence, and until then a degraded MBO stream changes nothing that
is drawn.** The §30 stability rule (MBP alone draws the texture, MBO only ever produces sparse
glyphs) stops being a discipline imposed on a hybrid and becomes a description of what the v1
actually is.

This also lowers the stakes on the still-pending `SNAPSHOT_IMAGE` depth measurement: it remains the
decisive measurement for F3, but a bad result no longer costs the marker set.

### Constraint C1. Markers are a detector, not a predictor

Recorded so a rebuild does not repeat the retired package. The dormant `indicators/iceberg/` is 3,472
lines across five subpackages because it identifies individual iceberg orders and predicts remaining
size (§32.3). The marker requires only "this level refilled after being consumed, N times". Any
rebuild that grows a per-order state machine has left the requirement.

### Constraint C2. The profile inherits the existing VP overlay settings

Operator ruling, 2026-08-12. The volume/delta profile uses the same settings surface as the current
volume profile overlay rather than gaining its own. Consequence: the profile is an extension of
`frontend/src/features/chart/overlays/vpProfile.ts`, not a new overlay module, which is both cheaper
and the reason C2 is a constraint rather than a fork.

### Constraint C3. Both profiles carry a greyscale option, and the two are set separately

Operator ruling, 2026-08-13. **Colour on the volume profile and colour on the delta profile are two
independent settings, each with a greyscale option of its own.** Not one switch covering both.

The separation is the whole of the requirement, so it is worth saying why it is not fussiness. The
two profiles encode different kinds of quantity. Volume is unsigned: one number per price, and
greyscale costs it nothing, because a single quantity maps onto lightness without losing anything.
Delta is signed: buy against sell, and its colour is carrying the sign, not the magnitude. Greyscale
on a signed quantity has to find somewhere else to put the sign, which is a real design question and
is why a trader may well want colour on one and grey on the other at the same time. A single shared
switch forecloses that combination for no gain.

This sits under C2, which ruled that the profile inherits the existing VP overlay settings surface
rather than gaining its own. C3 does not reopen C2: the two greyscale toggles go into that same
existing surface. It is two settings in an existing panel, not a new panel.

Where this lands in the work: it is a property of the profile the renderer draws, so it belongs to
the parked volume/delta profile sprint and does not touch anything on the heatmap critical path.

### F12b. RECORDED, not ruled. Alternative placements for the resting-size bars

The recommendation in §31.7's successor (cob bars inside the widened gutter, profile on the left)
stands. The operator raised two alternatives worth keeping on the record, because both have the
property of consuming no chart width at all, and chart width is the resource the profile also wants:

* cob bars drawn to the **right of** the price axis, with the hi/low GEX and other line labels
  alongside them, further right again;
* cob bars drawn **behind** the price axis as a background layer, labels unchanged.

Neither is ruled here. Both are compatible with every render decision already taken (they are 2D-pass
work in the existing gutter region, not heatmap-texture work), so this fork can be settled at
implementation time against a mockup rather than now.

### F16. NEW, UNRULED. The stack/pull directional mapping, and its touch-point checklist

Opened 2026-08-12 at operator request: the mapping has several touch points and all of them are to
be updated once it is settled. Recorded here so the ruling lands as a checklist rather than a search.

**The fork.** Two models assign opposite directions to the same four events, and the operator has
articulated both.

| Event | MAGNET model (resting orders attract price) | OBSTACLE model (resting orders must be consumed) |
|---|---|---|
| Stack above mid | BULLISH | BEARISH |
| Pull above mid | BEARISH | BULLISH |
| Stack below mid | BEARISH | BULLISH |
| Pull below mid | BULLISH | BEARISH |

They invert on all four arms.

**What this project currently encodes: the OBSTACLE model, coherently, everywhere.** *Confirmed.*

* `indicators/liquidity/dynamics.py:275-280` computes it.
* `skills/specialists/liquidity.md:112-114`, doctrine 4: "A wall building fast at a key level =
  committed defence (BULLISH below / BEARISH above by position)."
* `skills/specialists/liquidity.md:74-75`, CRB Continuation: "offers ahead keep PULLING while bids
  STACK below" is the up-continuation state.

The magnet model is encoded nowhere. Adopting it inverts the producer plus seven doctrine files plus
every worked example in six product prompt skills.

**A prior session already identified the tension and declined to rule it.**
`ai/mech_dimensions.py:438-441` records the mapping as "the producer's own ... *reading* of doctrine
4", and consumes it rather than re-deriving. The word "reading" is the tell.

**Two things the doctrine already has that the code does not.**

* *Distance.* Doctrine 6 (`:117-120`) says far depth is "noisy, frequently spoofed, and cannot be
  delete-checked. Do not act on it until price approaches." `dynamics.py` has no distance term at
  all; `side` is the binary `price > self._last_mid_price`. So a stack one tick away and a stack
  forty ticks away receive the same label, and the deterministic path that produces LONG/SHORT is the
  one that ignores the caveat.
* *Refill.* `skills/specialists/liquidity.md:249`: "REFILL IS THE SINGLE BEST REAL-VS-FAKE
  DISCRIMINATOR, WHEN COMPUTABLE." That is the §32.6 refill marker, and the hedge is what this work
  removes.

**A proposed replacement for the four-way sign flip, recorded not ruled.** Five states, of which two
are already the §32.5 work and the third input (distance) is free:

| Situation | Reading |
|---|---|
| Stack far from price | magnet / target |
| Stack at or near price | obstacle / defended level |
| Pull far from price | interest fading, weak |
| Pull near price, no trades at the level | never real, strong (pull-without-fill) |
| Pull near price, with trades at the level | absorption, opposite sign to today's label |

**Asymmetry, recorded as mechanism and not measured.** A stack commits capital at a price; a pull
withdraws one and withdrawal is free. In liquid futures the large majority of resting orders are
cancelled rather than filled, so a cancel sits near the null event and the rarer event carries more
information. This supports the operator's view that stacking is the stronger of the two, and argues
for asymmetric treatment rather than a symmetric sign flip. Nothing in this repo measures the
relative predictive weight, so this is an argument from information content only.

#### The checklist. Every touch point, sorted by what a ruling costs.

**Producer, the single authority**

- [ ] `src/booksmart/indicators/liquidity/dynamics.py:275-280`

**Acts on the label. The live signal path.**

- [ ] `src/booksmart/ai/mech_dimensions.py:470`: `_IMPLICATION_BIAS = {"BULLISH": "LONG",
      "BEARISH": "SHORT"}`. This is where the label becomes a trading bias.
- [ ] `src/booksmart/ai/mech_dimensions.py:613, 624-628`: stacking and pulling `implication` must
      AGREE before BREAKOUT is declared.
- [ ] `src/booksmart/ai/mech_dimensions.py:438-441, 645`: the explanatory comments that cite the
      current reading.
- [ ] `src/booksmart/ai/mech_directive.py:119-127`: evidence prose. R7 fires only on BREAKOUT and
      caps conviction at WEAK, so the state boundary is load-bearing.

**Persisted. The item most likely to be discovered late.**

- [ ] `src/booksmart/core/models.py:168`: `implication` is a DB column, and `models.py:539` plus
      `src/booksmart/websocket/history_api.py:369` serve it back out. Historical rows carry today's
      semantics. A flip needs a migration, a version marker, or an explicitly accepted discontinuity.
- [ ] `src/booksmart/core/types.py:471`: the dataclass field and its comment.

**Pass-through display, no logic**

- [ ] `src/booksmart/ai/prompt_builder.py:1590, 1603`
- [ ] `src/booksmart/telegram/formatters.py:725-726`
- NOT AFFECTED, verified by grep: `frontend/src/features/chart/overlays/stackPull.ts` does not read
  `implication`. It renders the events, not the direction.

**Doctrine prose, seven files**

- [ ] `skills/specialists/liquidity.md`: doctrines 4 and 6, and the CRB Continuation / Reversal /
      Balance states.
- [ ] `skills/es/market_macro.md`, `skills/gc/market_macro.md`, `skills/nq/market_macro.md`
- [ ] `skills/es/trader_expert.md`, `skills/gc/trader_expert.md`, `skills/nq/trader_expert.md`
      Each carries the `[STACKING@{price}#resistance]` marker vocabulary plus worked examples at
      concrete prices, so an inversion touches the examples and not only the rule.

**Cost note.** `mech_dimensions:624-628` tests whether the two labels AGREE, not what they say. Under
either model "stack below plus pull above" agree with each other, so a clean inversion flips the sign
without breaking any structural logic. The change is mechanical once the ruling exists.

**Reversibility: high for the code, low for the persisted rows.** Config ships on a container restart
and `./skills:/app/skills` is a bind mount, so the doctrine half is live the moment a container has
restarted. The DB column is the part that cannot be un-rung.

---

## F16, RULED by the operator 2026-08-12. Five states, and the design rule that keeps them honest

> **Schema check, 2026-08-12. The time-sensitive half is confirmed, and it is one column.**
>
> `LiquidityDynamicsModel` (`core/models.py:151-178`, table `liquidity_dynamics`) persists the labels
> `side`, `dominant` and `implication`, and the primitives `price_level`, `volume_delta`,
> `volume_before`, `volume_after`, `size_bucket`, `window_seconds` and `sample_count`. **It does not
> persist the mid price.**
>
> `side` is derived at `indicators/liquidity/dynamics.py:276` as `"SELL" if price >
> self._last_mid_price else "BUY"`, from a value passed in at `:114` and held at `:121`. Since the mid
> price is never written, `side` cannot be recomputed from a stored row, and a historical row
> therefore cannot be re-labelled under the five states. **Every row written before the column exists
> is permanently unre-labelable.** That is the whole of the time sensitivity, and it is one nullable
> numeric column plus the write.
>
> Recovering it by joining `minute_bars` on timestamp does not work, and the reason is worth stating
> so it is not tried. The decision `price > mid` is a boundary test, and markers cluster near the mid;
> a minute bar gives the mid to within a minute of price movement, which is an error centred exactly
> on the boundary that decides the label. For markers away from the mid the join is unnecessary, and
> for markers near it the join is a coin flip.
>
> **One negative worth recording so nobody chases it.** `liquidity_dynamics.order_count` is populated
> from `acc.order_count` (`dynamics.py:216`, `:303`, `:325`), which counts update events inside the
> window. It is *not* the order book's `AggregatedLevel.order_count`, so §39's D2 and D3 do not
> contaminate this table.
>
> The relabel half is unblocked and is a build task; it is not started here.

**Ruling.** The four-way sign flip at `dynamics.py:275-280` is replaced by the five-state model below,
conditional on the near/far boundary being defined and reliable. It is defined; 34.5 records exactly
how reliable, which is the part that stays open.

| `dominant` | distance | trades at price in window | State |
|---|---|---|---|
| STACKING | far | not consulted | magnet / target |
| STACKING | near | not consulted | obstacle / defended level |
| PULLING | far | not consulted | interest fading, weak |
| PULLING | near | none | never real (pull-without-fill) |
| PULLING | near | some | absorption |

Two independent binaries resolve two independent ambiguities: near/far settles the magnet-versus-
obstacle contradiction, trades-at-price settles the fill-versus-cancel one. Neither input is new data
and neither requires MBO.

### The near/far boundary already exists and is already calibrated per product

*Confirmed.* `dynamics.py` is the only module in `indicators/liquidity/` that does not band by
distance. Its four siblings do:

| Parameter | Default | Consumer | Per-product override |
|---|---|---|---|
| `near_max_ticks` | 100 | `clustering.py:866`, `if distance_ticks < ...` | yes, `products/templates.py:113` |
| `verified_band_dollars` | 50.0 | `cob.py:115` sets `far_unverified` | no |
| `naked_near_max_ticks` | 200 | `level_reaction.py:232` | yes, `products/templates.py:110` |
| `distance_clip_dollars` | 200.0 | `heatmap.py:_apply_distance_clip` | no |

`far_unverified` already propagates downstream: `tiering.py:118` downgrades a level's tier on it and
`prompt_builder.py:1538-1548` labels the block "unverified" to the LLM. Doctrine 6's "$50" is
`verified_band_dollars`. So the project already decided that far liquidity is less trustworthy and
already acts on that decision in four places.

**Recommendation: use `near_max_ticks`.** It is per-product templated and already means "near enough
to matter" in the sibling clustering module. Adding the distance term to `dynamics.py` is therefore
not new calibration; it makes the one outlier consistent with its siblings.

**The reliability caveat, stated rather than hidden.** `near_max_ticks = 100` was calibrated for
clustering, not for a magnet-versus-obstacle split. Reusing it is a defensible starting point, not a
proven boundary. The design rule below is what converts that from a permanent unknown into a
retrospective query.

### Implementation

Both inputs are already in scope at the call site, so no new plumbing:

```python
distance_ticks = abs(price - self._last_mid_price) / self.config.tick_size
near = distance_ticks < self.config.near_max_ticks
```

`_last_mid_price` is what `side` is already derived from, and `tick_size` is in the same config
object. `implication` stops being a two-input sign flip and becomes a three-input lookup.

### THE DESIGN RULE. Operator flagged this as important; it does not get dropped.

> **Persist the primitives, derive the classifications.**

Do not build T1, T2 and T3 (the triggers recorded at §32.5 for whether the exact MBO route is ever
worth building) as three separate studies. Build the implementation so that all three become
**queries instead of projects**. On each stack/pull event row, alongside the existing `implication`:

* `distance_ticks` from mid
* the raw volume delta, not only its sign
* trade volume printed at that price inside the window
* the window length used

Consequences, each concrete:

* **T1**, the ambiguity rate, becomes a `SELECT` over `trade_volume > 0` on pull events. The
  predicate is computed anyway to build pull-without-fill, so it costs one column.
* **T2**, window sensitivity, becomes a query **if and only if** events are emitted at the shortest
  window ever wanted and aggregated upward. That is exact: a longer window's `net_impact` is the sum,
  and "any trade printed" is the union. Today the code emits at one fixed window, so re-windowing is
  impossible without a re-run. **This is the one genuine design decision in the set: cheap to take
  now, expensive to retrofit.**
* **T3**, outcome separation, becomes a join of those rows against forward price. Not free, but it
  needs no new capture.
* **The near/far boundary itself becomes fittable.** With `distance_ticks` on the row, the boundary
  can be moved by evidence later instead of being asserted now. This is the direct answer to the
  reliability caveat above.

**Why none of this has ever been settled.** The DB persists `implication`, the *conclusion*, and
apparently none of the evidence that would let anyone check whether it was right. So no retrospective
study is possible on the history that exists. *Worth confirming the full column set on
`core/models.py` before designing the schema change*, but that is the shape of the problem, and it is
why the rule above matters more than the five states it supports.

### Blast radius

Unchanged from the F16 checklist above: one producer, four sites that act on the label, two persisted
sites, two pass-through display sites, seven doctrine files, and `stackPull.ts` not affected. The
checklist stands as written; this ruling fills in what each site changes to.

---

## F3, status update 2026-08-12. The snapshot seed is harder to obtain than assumed, and the fork's framing was wrong

Two measurements landed today. Neither rules F3, and both change what ruling it costs.

### What changed

**§34 removed the reason F3 looked easy.** The fork was posed as *MBP gives you readable aggregated
price levels, MBO gives you deltas you must reconstruct a book from*. That distinction is false. MBP
is also a delta stream, one price level per message, measured across 18,723 messages with a maximum
of one level a side and no exceptions. Book reconstruction is required on **both** arms of the fork.

MBP's real advantages survive, and they are different advantages than the ones recorded:

* a small stable key space (prices) against an unbounded churning one (order ids);
* transaction framing via BEGIN / MIDDLE / END, counts balanced exactly on two independent captures;
* a resync seed, `SNAPSHOT_IMAGE`, which MBO has no equivalent of.

This still favours MBP first, on better ground. It also raises the cost estimate on the MBP arm,
which §15 budgeted as if no reconstructor were needed.

**§35 removed the cheap way to measure the seed.** A duplicate subscribe is absorbed by the bridge
(`SubscriptionManager.cs:72`) and never reaches Rithmic, so the obvious probe (resubscribe an already
live symbol and watch) returns a guaranteed false negative. §22.2's "a snapshot arrives on every
subscribe and resubscribe" is corrected in §35.3.

### What this does to the F3 decision

The snapshot's **depth** is now the single deciding input, and it is more load-bearing than when F3
was written, because §34 established the snapshot is the *only* seed for a book that must be
reconstructed. Concretely:

* If the snapshot carries the full resting book, MBP-first is straightforwardly correct and the
  reconstructor's resync path is sound.
* If it carries only a top-N band, then after every reconnect the deep book is unknown until an
  update touches each far price, which for far levels may never happen. A heatmap would then be
  rendering a book it cannot vouch for above the fold, which collides directly with doctrine 6's
  near-is-trustworthy / far-is-suspect banding and with `far_unverified`. That is not fatal, but it
  is a constraint the render layer would have to carry honestly rather than paper over.

**F3 stays unruled.** It should not be ruled until the depth number exists.

### Mitigating fact, and it is a genuine improvement on the prior picture

Per §35.4 the seed is re-delivered on **every bridge reconnect**: `ClearAll()` wipes the dedupe set
and `ResubscribeFuturesAsync` replays the desired set through the real subscribe path. With 299
reconnects measured in the soak, resync is a routine event rather than an exceptional one. So the
resync *mechanism* is confirmed healthy and frequently exercised; only its *depth* is unmeasured.

### The measurement, finished but unapplied

Route (a) of §35.6 is the recommended one: subscribe a symbol that is not currently subscribed, so
the request takes the real path. Every leg of the safety argument was checked against source rather
than assumed (`CommandListener.cs:96`, `feeds/bars/feed.py:126`, `SubscriptionManager.cs:144-145`),
including the one that mattered, that `minute_bars` cannot be contaminated because the live-bar
subscription is per-symbol and not a wildcard. The live product feeds are untouched.

Publishing to `rithmic.command` remains an operator decision, so the probe is written and waiting
rather than run.

---

## F3, the deciding input now exists. Recommendation: rule MBP-first. 2026-08-12

§36 measured the last missing number, on a fresh `MESU6:CME` subscribe. The snapshot is the **full
book**, 1,429 bid and 619 ask price levels, delivered as **one 20,562-byte message 0.625 s after the
subscribe**, holding 97.6 % of every price the delta stream touched over the following three minutes.
No truncation, no round-number cap, no multi-message burst to assemble.

### The fork, restated on what is now measured rather than assumed

| | MBO (template 160) | MBP (template 156) |
|---|---|---|
| Unit of update | one order | one price level |
| Key space | order ids, unbounded, churns | prices, small and stable |
| Book reconstruction | required | required |
| Transaction framing | none observed | BEGIN / MIDDLE / END, balanced on 3 captures |
| Seed on connect | **none** (§24: enum is NEW/CHANGE/DELETE only) | **full book, 1 msg, 20 KB, 0.6 s** |
| Seed re-delivered | n/a | on every reconnect (§35.4) |
| Resync after a gap | impossible without a full re-send | seeded and cheap |

Both arms need a reconstructor, which is what §34 corrected and which raised the MBP arm's cost above
what §15 budgeted. That correction stands. But every other row favours MBP, and the seed row is now
the difference between a book that can be trusted after a reconnect and one that cannot.

### Recommendation

**Rule F3 as MBP-first**, with MBO deferred behind the T1/T2/T3 triggers already recorded at §32.5.
The reasons, in order of weight:

1. **Recoverability is solved and cheap.** A 20 KB full-book seed on every reconnect, and §35.4
   established reconnects are routine (299 in the soak), so the resync path is both necessary and
   exercised. MBO has no equivalent and §27's orphan work was circling exactly this hole.
2. **The key space is bounded.** Prices, integer-ticked, a few thousand at the extreme. Order ids
   are unbounded and churn continuously.
3. **Atomicity is free.** BEGIN..END framing arrives on the wire; a reconstructor applies a group as
   one unit rather than inventing its own consistency rule.
4. **Nothing in the heatmap's render path needs per-order identity.** The three markers §32.6 covered
   are all reachable without it. If T1/T2/T3 later show otherwise, MBO is an addition, not a rewrite,
   because the render layer consumes price-level aggregates either way.

**Residual risk, stated rather than buried.** MBP gives no queue position and no per-order lifetime,
so exact iceberg detection and true order-level spoof attribution stay out of reach on this arm. That
was already the recorded position at §32.5 and this ruling does not change it. What changed is that
the price paid for MBP is now known to be smaller than the study assumed, and the price paid for MBO
larger.

**Reversibility.** High. Choosing MBP-first commits to a price-keyed reconstructor and a render layer
fed by price-level aggregates. Adding MBO later feeds the same render layer from a second source; it
does not invalidate the reconstructor, the storage layout, or the LOD pyramid.

Still the operator's ruling to make. Everything needed to make it is above.

### One constraint §36 hands to F15

The book is strongly asymmetric, 1,452 live bid prices against 581 ask, with a deep tail of resting
bids down to 1.0 on an instrument trading near 7,780. Heatmap intensity normalised over the whole
book would be dominated by that tail and would wash out the levels near the money. **Normalisation
must be computed inside the visible or verified band.** F15 asks where the heatmap grid is sampled;
this is now a hard requirement on the answer rather than a preference.

---

## F3, the previous recommendation is WITHDRAWN as written. Not yet ruled. 2026-08-12

The "rule MBP-first" recommendation immediately above was checked adversarially before being ruled
and did not survive intact. §37 has the verification. This entry supersedes it; read them in order.

### What was wrong with it

Of the four reasons given, two do not hold:

1. **"Recoverability is solved and cheap."** Withdrawn. MBP has a seed, which MBO has none of, and
   that part stands. But `order_book.proto` carries **no sequence number** while
   `depth_by_order.proto:25` does, so an MBP consumer cannot detect that it lost a message. Recovery
   exists but is unprompted: nothing tells the book it needs repairing. And the repair is not
   implemented at all, see the defect below.
2. **"Atomicity is free."** Withdrawn. BEGIN..END framing is delivered, but a dropped BEGIN, MIDDLE
   or END is silently applied as a partial batch by the current state machine
   (`order_book.py:156-191`). Framing without loss detection does not give atomicity.

The other two stand: the key space is bounded and stable, and nothing in the render path needs
per-order identity.

**Also withdrawn:** "No truncation" as stated, because §36's 97.6 % comparison used the same stream on
both sides. §37.5 substitutes a stronger argument from the same data (the live book reached 1,454
levels, above the snapshot's 1,429, so a cap shared by image and deltas at or below 1,429 is
excluded) and states the narrower claim that survives.

### The blocker that is not about F3 at all

A live production defect, surfaced not patched. `SNAPSHOT_IMAGE` (type 3) is not a case the Python
book handles: `order_book.py:19-23` defines constants for 1, 2, 4, 5 and 6 only, so a snapshot falls
through `replace_mbp_levels` to `:191` and is **merged into the existing book rather than replacing
it**. Nothing clears the book on bridge restart either; the only restart callback wired is the options
feed resubscribe (`main.py:2334-2338`). With 299 reconnects measured in the soak, the live MBP book
accumulates phantom liquidity at stale prices routinely. Full chain at §37.2.

This has to be settled before F3 means anything, because F3 is a choice between two ways of feeding a
book and one of them is currently mis-seeded in production.

### What would close F3

1. **A decision on the snapshot-as-delta defect.** Operator's call, per the no-autonomous-fix rule.
   It is a production correctness issue independent of the heatmap.
2. **Product-local snapshot depth for GC, ES and NQ.** One micro contract in a pre-open window does
   not establish Rithmic's depth policy across product, exchange and session phase. The probe exists
   and the safety argument at §35.6 applies unchanged; run it on `GCG7:COMEX`, `ESZ6:CME`,
   `NQZ6:CME`, which take the real subscribe path because those keys are not in `_activeSubscriptions`.
3. **An explicit MBP integrity and resync contract**, covering: snapshot replacement semantics; how
   staleness is bounded given that loss is undetectable (a re-seed policy on a timer or on a
   trigger, since there is no signal to react to); what `order_count` reports, given
   `order_book.py:224` fabricates 1 on every MBP level; and per-symbol loss accounting, since
   `BridgeMetrics.cs:67` counts drops globally across all symbols and tick types.

### Where the fork stands on the evidence as it is

Still leaning MBP, on the one reason that came through untouched: **MBO has no seed, therefore no
repair path, and under the two measured loss points (`NatsPublisher.cs:303-304` bounded at 10,000,
`nats_feed.py:168` bounded at 50,000) a book that cannot be repaired degrades monotonically.** MBP's
inability to detect loss is a real cost, but detection without repair is the worse trade.

That is a lean, not a ruling. It should not be ruled until item 3 exists, because the integrity
contract is the thing the previous recommendation assumed rather than specified.

---

## F3, RULED by the operator 2026-08-12: MBP-first

**Ruling.** The heatmap is fed by MBP. A price-keyed book reconstructor, seeded by `SNAPSHOT_IMAGE`,
applying BEGIN..END groups atomically, feeding a render layer that consumes price-level aggregates.
MBO stays deferred behind the T1/T2/T3 triggers at §32.5.

Taken with §37 in hand, not before it. The operator acknowledged the withdrawn reasons and ruled
anyway, which is the right call on the merits: the fork asks *which feed*, and MBP wins that question
on the one reason that survived review. MBO has no seed, therefore no repair path, and under the two
measured loss points (`NatsPublisher.cs:303-304` bounded at 10,000, `nats_feed.py:168` bounded at
50,000) a book that cannot be repaired degrades monotonically. MBP cannot detect loss; MBO cannot
recover from it. Detection without repair is the worse trade.

### What the ruling does NOT resolve, and what changes status because of it

The three items listed in the withdrawal entry above were prerequisites for *ruling*. They are now
prerequisites for *building*. None is cancelled by the ruling; each is reclassified.

| Item | Was | Now |
|---|---|---|
| Snapshot-as-delta defect (§37.2) | blocked the ruling | **production bug, operator decision, independent of the heatmap** |
| GC/ES/NQ snapshot depth (§37.6) | blocked the ruling | **sizing input for the reconstructor, needed before build** |
| MBP integrity and resync contract (§37.8) | blocked the ruling | **a design deliverable on the MBP arm, owned by the plan** |

The third is the one most likely to be lost now that the fork is closed, so it is stated as a
requirement rather than a caveat. **The MBP arm ships with an integrity contract or it does not
ship.** It must specify, at minimum:

1. **Snapshot replacement semantics.** Type 3 replaces the side it carries; it does not merge. This
   is the defect at §37.2 stated as a requirement.
2. **How staleness is bounded when loss is undetectable.** There is no sequence number
   (`order_book.proto` has none, `depth_by_order.proto:25` does), so nothing will ever signal that a
   book went wrong. Bounding must therefore be a policy, not a reaction: a re-seed on a timer, on
   reconnect, or on a divergence check against BBO, whichever the plan chooses. Choosing none is
   choosing unbounded drift.
3. **What `order_count` reports.** `order_book.py:224` fabricates 1 on every MBP level. Either it
   reports unavailable on the MBP arm or every consumer is audited. It must not keep reporting 1.
4. **Per-symbol loss accounting.** `BridgeMetrics.cs:67` counts drops globally across all symbols and
   tick types, so today a drop cannot be attributed to the instrument whose book it corrupted.

### Consequences that follow immediately

* The MBO arm of the study is closed for now. §27's orphan work and the MBO-specific benches are
  parked, not deleted, behind T1/T2/T3.
* The render layer's input contract is settled: price-level aggregates, no per-order identity. §36.6's
  normalisation constraint (compute inside the visible or verified band, never over the whole book)
  is now binding on F15 rather than advisory.
* Reversibility is as recorded at §37.7: the aggregate texture and the LOD pyramid survive an MBO
  addition; the source-arbitration policy, `order_count` provenance and a raw event sidecar do not
  exist and would have to be designed. "High" was too strong; "moderate, and the expensive parts are
  outside the render layer" is accurate.

---

## F3 prerequisites, status after the 2026-08-12 probe round

Updating the three-row table above, which was written the moment the ruling landed.

| Prerequisite | Status |
|---|---|
| Snapshot-as-delta defect (§37.2) | **APPLIED 2026-08-12** on operator instruction, so the pending image rebuild ships it. 13 tests pass, xfail markers removed, ruff clean. §38.5, §38.8. |
| Snapshot depth, GC (§37.6) | **CLOSED.** 17 bid / 11 ask on GCG7:COMEX, one message, 353 bytes. §38.1. |
| Snapshot depth, ES and NQ (§37.6) | **CLOSED.** ESZ6:CME 77 / 44 in 1,285 bytes (99 % of peak); NQZ6:CME 31 / 23 in 618 bytes (94 %). Both a single message. §38.9. |
| Empty-snapshot filter (§38.8, §38.10) | **OPEN, and now measured.** The bridge publishes an empty MBP frame unconditionally (`MessageRouter.cs:253-298`), so the filter at `nats_feed.py:1164` and `recorder/capture.py:351` is reachable. Seven instruments spanning 2 to 1,429 levels all returned a snapshot carrying levels, so an empty type 3 has never been observed. Decide after a maintenance-break probe. Registered as **D1**. |
| `order_count` on both arms (§39 D2, D3) | **NEW, OPEN.** Fabricated as 1 on the MBP arm (`order_book.py:240`), and drifting on the MBO arm under MODIFY (`:99-102`, measured to reach zero orders on a level still holding size). D3 was not previously known. Surfaced, not patched. |
| MBP integrity and resync contract (§37.8) | **DELIVERED 2026-08-12.** All four items specified below. Item 2 turned out to be mostly answered rather than hard: both measured loss points are already counted and merely unattributable, so a symbol key on the existing counters converts internal loss into a re-seed trigger. The genuinely undetectable residue is Rithmic-wire loss only. |

**What the depth measurements change for the build.** Seven instruments now measured, snapshot depths
**2, 3, 5, 17, 31, 77 and 1,429**, spanning **714x**, each arriving as a single message sized to its
own book. So the reconstructor cannot assume a bounded level count, and the render layer's LOD pyramid
has to span nearly three orders of magnitude of depth on the same code path. That was an assumption
before; it is a measurement now.

It also settles the truncation question §36 and §37.5 both left open, and settles it more strongly
than the four-instrument set could. Snapshot depth as a fraction of peak simultaneous depth reads 67,
75, 83, 85, 94, 99, 98 percent across the seven, in depth order: **the ratio rises with depth.** A
fixed top-N cap predicts the opposite shape, since a cap truncates deep books and leaves thin ones
intact. The measured shape is what price drift during the watch predicts, because two levels of
movement is most of a three-level book and almost none of a 1,454-level one. The data now points
against a cap rather than merely failing to support one. §38.10.

Three further constraints fall out, all in §38.9 and none previously on the list:

* **Contract size does not predict depth, and predicts it backwards.** MES carries 18.5x more price
  levels than ES (1,429 against 77). Nothing may be sized off which contract is nominally larger.
* **Seed latency is unbounded in practice and unrelated to seed size.** 23.6 s on ES against 0.6 s on
  MES, the far larger image, and 0.8 s on NQ. The reconstructor will run un-seeded for tens of seconds
  after subscribe, applying deltas to an empty book, and the §37.8 contract has to say what it does in
  that window.
* **Churn per resting level varies 3x by product** (NQ 5.3, GC 3.0, ES 1.1). Dirty-region tracking and
  LOD invalidation sized on ES will be wrong on NQ, which is the stress case.

**And one that the incident changes.** Each bridge reconnect fires a fresh `SNAPSHOT_IMAGE`. Four
`subscriptions_cleared` cycles and 14 connection errors across three gateways were observed, and the
connection was still degrading at the last check, with heartbeat RTT reaching 63.5 s on a 60 s
interval (§38.7, which supersedes §38.4's narrower window). The snapshot defect is therefore not a
rare-path bug: it corrupts the live book hardest exactly when the connection is unstable, which is
also when a heatmap is most likely to be watched. That raises its priority above "found while studying
something else".

**The ES and NQ measurement is blocked on the incident, not on effort.** Do not re-run the probe until
the bridge holds a connection; during the storm it returns a zero that reads as a permissioning
failure and is not one (§38.3).

---

## The MBP integrity and resync contract (2026-08-12)

This is the deliverable the F3 ruling named as a ship gate: *the MBP arm ships with an integrity
contract or it does not ship*. It is written against the measurements now in hand rather than against
the assumptions that were available when it was first demanded. It covers the four required items in
the order they were specified, and it says at the end what it does not cover.

### The framing correction, which changes item 2 from hard to mostly answered

Item 2 has been carried since §37.8 as *bounding staleness given that loss is undetectable*, and
recorded as the hard one. That statement is true of the Rithmic wire and false of our own system, and
the difference is most of the work.

Both measured loss points are inside our process boundary, and **both are already counted**:

* **Bridge.** `NatsPublisher.cs:303-304` uses `TryWrite` on a bounded channel and calls
  `IncrementNatsDroppedTicks()` when it fails. The counter exists. It takes no arguments
  (`BridgeMetrics.cs:67`), so it cannot say which symbol.
* **Python.** `nats_feed.py:168` is an `asyncio.Queue(maxsize=50_000)`, and `:169-172` keep four
  counters: `_queue_overflow_drops`, `_queue_overflow_drops_by_type`, `_dropped_from_queue_by_type`
  and `_deserialize_drops_by_type`. Counted by event type. Not by symbol.

Neither point is undetectable. Both are **unattributable**, which is a different and far cheaper
problem: the mechanism is built and needs a key, not an invention. Add the symbol to both counters
and every loss that happens inside BookSmart becomes an event the reconstructor can react to in the
moment it happens, on the exact instrument it corrupted.

What is left genuinely undetectable afterwards is loss on the Rithmic wire between the exchange and
the bridge, where there is no sequence number on MBP (`order_book.proto` has none;
`depth_by_order.proto:25` shows MBO does) and no counter of ours. That residue is real, and it is a
residue rather than the whole surface.

**Consequence for priority.** D4 is not bookkeeping to be tidied later. It is the larger half of
item 2's answer, and it is the cheapest change in this document.

### Item 1. Snapshot replacement semantics: satisfied, with one dependency

**Required:** a type 3 `SNAPSHOT_IMAGE` replaces the book; it does not merge into it.

**Status: applied**, `feeds/rithmic/order_book.py:157-170`. The image clears `_levels`, discards any
open BEGIN..END batch as belonging to the pre-reconnect book, and applies itself as the whole book.

**Open dependency: D1.** An empty type 3 never reaches that code, because `nats_feed.py:1164` filters
it out first. Under merge semantics that was a dropped no-op; under replacement semantics the empty
snapshot is the *only* message that can ever say the book is now empty, since a delete requires an
explicit size-0 message for an exact price and no such message will arrive for a price that is gone.
**The contract is therefore complete for non-empty images and open for empty ones**, and it cannot be
closed until D1 is decided.

### Item 1b. The un-seeded window, which nothing previously specified

Seed latency is measured at **0.6 s to 23.6 s** after subscribe, unbounded in practice and unrelated
to snapshot size (23.6 s on ES against 0.6 s on the far larger MES image). Between subscribe and the
first snapshot, delta messages are already arriving.

**Required:** a book that has not yet received a snapshot is in an explicit `unseeded` state, and the
render layer draws **nothing** for it. It must not draw the book that the deltas have built.

The reason is that a partial book built from deltas alone is not visibly partial. It is a handful of
levels around the touch, which is indistinguishable from a genuinely thin book, and §38.10 measured
genuinely thin books at 2 and 3 levels on listed gold contracts. On ES that fragment would be
displayed as real for 23.6 seconds. There is no in-band way for the viewer to tell the difference, so
the distinction has to be carried in state rather than left to the picture.

### Item 2. How staleness is bounded

Three mechanisms, layered, in decreasing order of coverage and increasing order of cost.

1. **Re-seed on reconnect.** Already the behaviour: every reconnect issues a fresh subscribe and
   Rithmic answers with a snapshot. Covers the largest loss class at zero cost. Depends on item 1
   being correct, which is why the §38.5 fix was a prerequisite and not an aside.
2. **Re-seed on an attributed internal drop.** Once D4 gives both counters a symbol, any increment
   against this instrument marks its book suspect and triggers a re-seed. This is the mechanism that
   the framing correction above unlocks, and it turns the two measured loss points from silent
   corruption into a defined recovery.
3. **BBO divergence detection, debounced, for the residue.** The reconstructed book's best bid and
   best ask are compared against the independent `rithmic.bbo.{symbol}.{exchange}` stream, which is
   already subscribed. Persistent disagreement is the only available evidence of wire loss.

   **The debounce is not optional.** BBO and MBP are separate messages with independent timing, so
   instantaneous disagreement is the normal condition, not the alarm. A detector without a dwell
   threshold is a false-positive generator that will re-seed constantly, and each re-seed costs the
   dark window in item 1b. The threshold is a measurement nobody has taken; take it before choosing a
   number.

**Two options rejected, with reasons, so they are not rediscovered.**

* **Time-based level eviction is wrong for this product.** `_level_updated_mono` already timestamps
  every level, which makes ageing stale levels out look easy and nearly free. It would delete the
  signal. A resting wall that goes untouched for minutes is precisely the feature a liquidity heatmap
  exists to display, so an eviction timer removes real liquidity and calls it hygiene. Do not.
* **A periodic forced re-seed cannot be the routine mechanism.** The bridge command set has no
  snapshot request (`subscribe`, `unsubscribe`, `roll`, the options commands, `get_front_month`), so
  forcing an image means unsubscribe followed by subscribe, which pays the 0.6 s to 23.6 s dark window
  every time. Acceptable as a rare backstop scheduled into a quiet part of the session. Not
  acceptable on a short timer.

**The honest limit, stated rather than implied.** None of the three bounds staleness **deep in the
book**. Reconnect and attributed-drop re-seeds repair everything, but only when they fire; the BBO
control watches only the touch. A level twenty ticks away that lost its increment will stay wrong
until the next re-seed from cause 1 or 2, with no signal at all. The contract does not claim
otherwise, and any UI that implies per-level freshness would be overstating what is known.

### Item 3. What `order_count` reports

**Required:** it must stop reporting 1 as though it were a measurement.

The position is now worse than §37.8 recorded, because both arms are affected and only one was known
to be:

* **MBP arm: fabricated.** `order_book.py:240` sets `order_count=1` on every level (D2). MBP carries
  no order identity at all, so no better value exists. **It must report unavailable, not a number**,
  and since F3 ruled MBP-first this is the arm the heatmap actually runs on.
* **MBO arm: approximately real, and drifting.** `order_book.py:99-102` infers arrivals from the sign
  of a size delta, so a MODIFY that grows an order counts a new one and one that shrinks it counts a
  departure (D3). Measured: a single order shrinking from 10 to 6 leaves the level holding 6 lots and
  reporting zero orders.

**Required:** `order_count` carries provenance identifying which arm produced it; it is `None` on the
MBP arm; and the MBO value is not trusted by any consumer until D3 is fixed. Anything in the render
design that wanted "how many orders rest here" is unavailable on the arm being built, and should be
designed out rather than left to a constant.

### Item 4. Per-symbol loss accounting

**Required:** the drop counters on both sides key by symbol as well as tick type.
`IncrementNatsDroppedTicks()` gains a symbol and type argument; the four Python dicts at
`nats_feed.py:169-172` gain a symbol dimension. The second silent drop at `NatsPublisher.cs:293-300`,
which currently logs a MessagePack serialize failure and increments nothing, is counted too.

Its role is mechanism 2 of item 2, not reporting. That is the whole reason it is in a correctness
contract rather than an observability backlog.

### What this contract does not cover

* **Deep-book staleness has no detector.** Stated above; repeated here because it is the one thing a
  reader is most likely to assume was handled.
* **The BBO dwell threshold is unmeasured**, so mechanism 3 is specified but not yet parameterised.
* **Correlated loss is not analysed.** BBO and MBP share the Python queue and the bridge channel, so
  a saturated queue can drop both and leave the divergence check agreeing while both are stale. The
  §38.7 incident showed exactly that saturation, with 83 `coverage.ingest_loss_events_overflow`
  events on GC, so this is a live condition and not a hypothetical.
* **Nothing here is implemented.** All four items are requirements on the build. Items 1 and 1b are
  the only ones with code today, and item 1 is complete only for non-empty snapshots.

---

## What is actually open going into planning (2026-08-12)

Assembled so the planner starts from a list that has been checked rather than remembered. Checking it
corrected two entries I had been carrying as open.

**Two forks are already ruled and should not be re-opened.**

* **F9, wire format.** Ruled: a custom little-endian binary frame for the column stream, with
  MessagePack retained for control and metadata frames. §9 ruled it and F9 records the argument
  against each rejected option.
* **F10, backpressure.** Ruled: coalesce the liquidity column stream to the newest state, drop stale
  columns rather than queueing, and never replay a backlog on resume. What remains open under the F10
  heading is not backpressure at all; it is the separate **trade-bubbles scope call** listed below.

**Genuinely open, and the operator's to rule, not the planner's.**

| | Question | Why it is not a technical call |
|---|---|---|
| **F7 / §13.3** | Confirm the single-canvas rule | The design assumed it rather than asking. A confirmation, not a decision to derive. |
| **F12** | New rail page, or a chart type inside the chart page | Product placement. Existing surfaces are `chart`, `flow`, `intel`, `options`, `orderflow`, `structure`; none is a heatmap. |
| **F10's sibling** | Do trade bubbles come back | The brief asks for per-execution retention; the 2026-08-10 ruling descoped bubbles and removed the retention path. Same decision, and it is scope. |

**Genuinely open, and the plan should resolve these.**

* **F14, does the Python runtime still need its MBO subscription.** Recorded as a
  replace-do-not-accumulate obligation rather than a preference. Production subscribes MBO
  unconditionally at `nats_feed.py:341` and `:779` with no flag, so nothing gates it off today, and
  §39's D3 shows the MBO arm carries a live `order_count` defect that only matters if something still
  consumes it. The check of what depends on it has not been done and is a prerequisite to removing it.
* **F15, where the heatmap grid is sampled.** From the existing 60-minute `DepthFrame` ring at 100 ms
  and 3,000 levels, or independently at the bridge. §36.6's normalisation constraint became binding on
  this fork when F3 ruled, and §38.10's depth span of 714x is new input: a grid sized from one product
  will be wrong on another.

**One entry moves off this list entirely.** F6 is written as a fork and is not one. It is a defect in
`GatewaySelector.ReportStableSession()`, surfaced and not patched, and it now belongs to the defect
register at §39 as **D5** rather than to a list of design questions.

### The outstanding measurements, split by whether the build blocks them

The distinction matters, because treating all of them as prerequisites would stall planning on work
that cannot be done yet.

**Runnable now, and worth having before the plan is fixed:**

* The **BBO dwell threshold** for item 2's divergence detector. It is the one parameter the integrity
  contract specifies but cannot fill in, and it needs only a passive subscription to the existing BBO
  and MBP streams on one instrument.
* **F2a gateway RTTs.** The §38.7 incident produced the conditions this measurement wanted, and D5
  below needs its timing to be confirmed rather than inferred.
* The **empty-snapshot probe inside the CME maintenance break**, which decides D1.

**Blocked on the POC existing, and therefore outputs of phase 1 rather than inputs to it:**

* **BENCH 4** is defined at §263 as decode time per frame in the worker, `texSubImage2D` time and
  full-frame render time, measured in the browser. §384 names its deliverable as a live heatmap. It
  cannot be run before the thing it measures exists.
* Per-frame payload sizing depends on F9's frame layout being built, and F9's ruling is a format, not
  yet a schema with field widths.

Planning should not wait on either.

### F16, amendment 2026-08-13: the direction column, and two operator answers

**The ruling above, of 2026-08-12, stands and is not superseded.** A second session drafted a rival
F16 ruling on 2026-08-13, reached the same five states independently, and it has been deleted rather
than merged. There is one F16 ruling and it is the one above. What follows is only the part that
ruling left open, plus two answers the operator gave on 2026-08-13.

**Why anything was left open.** The five states name a *reading* of an event. `implication` on the
wire is a *direction*, and `ai/mech_dimensions.py:470` maps it through
`{"BULLISH": "LONG", "BEARISH": "SHORT"}`. "Magnet, a target at 4470" is not in that domain, so the
states cannot be written to the column as they stand. The operator ruled the mapping on 2026-08-13:

| State | `implication` emitted | Against today |
|---|---|---|
| STACKING, far | NEUTRAL, plus a target level carried separately | changed; today emits a full direction |
| STACKING, near | BULLISH below mid / BEARISH above | unchanged |
| PULLING, far | NEUTRAL, nothing emitted | changed |
| PULLING, near, no trades at the level | BULLISH above / BEARISH below, high confidence | same sign, now confirmed rather than assumed |
| PULLING, near, trades at the level | INVERTS: a bid eaten near price is BULLISH | flips today's label |

Two states keep today's sign, one inverts, two abstain. Today's code emits a direction for 100% of
events; this emits one for roughly 60%.

**A consequence accepted with the ruling, not discovered after it.** `mech_dimensions.py:624-628`
requires the stacking and pulling `implication` to AGREE before BREAKOUT is declared. More NEUTRAL
means fewer BREAKOUT declarations, so R7 (`mech_directive.py:580-588`) fires less often. This is a
conservatism change to the live directive and it is part of what was ruled.

**(c) The persisted column, and a correction to how it was put to the operator.** The operator
approved the scheme stamp. That approval was given against the weaker half of the problem: the
question was framed as "how do we keep two labelling schemes from mixing in one query", and the
stamp answers exactly that. The schema check recorded above found the harder half, which was not in
front of the operator when the question was asked: `liquidity_dynamics` never persists the mid
price, so neither `side` nor `distance_ticks` can be recomputed from a stored row, and **no scheme
stamp recovers them**. The stamp makes the discontinuity readable; only a persisted mid price makes
a row re-labelable. Every row written before that column exists is permanently outside any
retrospective study of this change. Both ship; if only one ships first it is the mid price, and the
stamp is the cheap rider on the same migration.

> **The stamp shipped 2026-08-13 in `314810e` as something else, and this is the ruling for that.**
> The paragraph above is left as written because it is the record of what was approved.
>
> The approved stamp answered "how do we keep two labelling schemes from mixing in one query", and
> that question turned out to be answered already by migration 0032. `marker_state IS NULL` means the
> four-way flip wrote the row and `NOT NULL` means the five states did, with no third case:
> `_classify_marker_state` returns a state on all five branches and its call site is unconditional,
> and there is exactly one write path into the table. A `label_scheme` version integer on top would
> be a second answer to a solved question.
>
> **What was still open is a different question, and the version integer would not have closed it.**
> The state turns on `distance_ticks < config.near_max_ticks`, and that threshold is per-product
> config: ES 32, NQ 250, GC the 100 default. A query pooling the three products is already pooling
> three different cuts, today, before any scheme change. `./config:/app/config` is a bind mount, so a
> template edit moves the cut for every subsequent row on a container restart, with no code change
> and no schema change, and nothing bumps a version integer on a yaml edit.
>
> **So 0033 persists `near_max_ticks` rather than a scheme version.** It closes the drift with no
> discipline required, and it does more than record the cut: with `mid_price` (0030),
> `distance_ticks` (0032) and this, a row is re-labelable at ANY threshold rather than only the one
> in force, which is what a research store needs. Two docstrings were corrected with it, in 0032 and
> in `core/types.py`, both of which claimed a row was re-labelable from the distance and the mid
> alone. That claim was wrong.
>
> **Reversible at zero cost, stated because this re-scopes an approved item.** 0031, 0032 and 0033
> are all unapplied and the live table carries none of their columns (measured against production
> 2026-08-13), so no F16 row exists. Rewriting 0033 as a version integer, or dropping it, is free
> until the rebuild. Eight mutations applied and killed, two of them defect classes this repo has
> shipped: a hardcoded threshold in place of config, and a migration naming the wrong schema.

**(d) The doctrine files: their own task.** Confirmed by the operator 2026-08-13.

**The task split, ruled 2026-08-13.** Three tasks, none of which needs the renderer:

1. **The mapping.** The producer at `dynamics.py:268-292`, the four sites that act on the label, the
   two pass-through display sites, and the migration carrying the mid-price column plus the scheme
   stamp.
2. **The fill-versus-cancel discrimination** (§32.4, §32.5). Its own task by operator ruling, because
   it is a different question: the mapping decides what a label means, this decides whether the
   label's input was measured correctly. Cheap route first, MBP plus trades, no MBO.
3. **The doctrine prose.** `skills/specialists/liquidity.md` doctrines 4 and 6 and the CRB states,
   then the six product prompt files. Their worked examples must be audited, not only their rules:
   an example that is now NEUTRAL teaches the wrong thing.

Tasks 1 and 2 both write `dynamics.py`, so they are sequential. Task 3 is independent and ships on a
container restart, since `./skills:/app/skills` is a bind mount.

### F12b. RULED by the operator, 2026-08-13. The gutter, and two granularity changes.

Four arrangements were drawn to scale against NQ geometry. The ruling is a fifth, assembled from
option C's axis and option A's slot; it is drawn as option D in the layout study artifact.

**Ruled.** Plot at the left, then a **110 px volume-profile band**, then the **74 px price axis with
resting size drawn as a tint behind the numbers**, then the label gutter. No chrome on the left edge.

- The resting-size band is **deleted, not moved**. Resting size survives as the axis backdrop, which
  is what option C proposed and what buys the width.
- The profile takes the slot the resting band vacated, at **110 px rather than that band's 90 px**,
  because a session profile carrying a buy/sell split needs more room than a live size bar does.
  *Superseded twice. Revision 3 put the profile back in the gutter at 105 px, and the operator ruled
  on 2026-08-13 that the profile is total volume with no split at all, so the reason given here for
  the extra width no longer holds. See the total-volume ruling below.*
- The **RESTING chips come out of the label gutter**, since the axis backdrop now carries that
  information.
- **Price rows move from 1.00 to the real NQ tick of 0.25.** Ruled as wanted, with the cost stated:
  at the same chart height a row falls from 15.5 px to 9.3 px, so the axis prints a number every
  fourth row and a tick on the rest, and the visible span drops from 24 points to 10.
- **The time axis gets one step finer.** Intent only. The step has to be a whole multiple of the
  heatmap's column bucket or labels land between columns, so the renderer sets the value.

**Why the collision does not simply move.** The profile and the axis backdrop are now adjacent, which
is the adjacency this study was opened to avoid. They are separated twice rather than once: the
backdrop is a flat 34% tint behind text while the profile is a solid two-tone bar in its own band,
and they grow in opposite directions, the profile leftward into the plot and the tint rightward
toward the labels.

**Correction to the width table that was put in front of the operator.** The first version reported
264 / 264 / 174 px of right-side chrome and concluded that options A and B cost the same. The
arithmetic was off by 10 px in every row, and the "plot width lost" column omitted the profile band
that A and C place on the **left** edge. Recomputed from the grid templates: A costs 120 left plus
274 right = **394 px**, B costs **274 px** all on the right, C costs 120 + 184 = **304 px**, and the
ruled layout costs **294 px**, all on the right. A and B match on the right side only. Of the three
that give the profile its own band, the ruled one is the narrowest. The conclusion that survived the
correction is the one about visual form, not the one about space.

**Consequence for the responsive fallback, which changes with that correction.** C was offered as the
narrow-viewport fallback while it looked like the cheapest. It is not, and it also spends its budget
on the left edge. Below roughly 1100 px of chart width the profile drops to an in-plot overlay
(option B) rather than moving to the far side.

**Left open, deliberately.** The label gutter's final width once the RESTING chips are gone
(`RESTING 412` was the widest chip in it; 110 px is now generous and about 86 px would do), and the
time-axis step, which follows the renderer rather than leads it.

**Not affected.** The heatmap renders inside the plot band in all four arrangements, so this can be
revisited after the renderer ships without touching it. Profile and delta profile inherit the
existing volume-profile overlay settings, so this decides placement only, not configuration.

### F12b, revision 2, 2026-08-13. The operator supplied a reference axis, and it moved four things.

The entry above was written from a drawing. The operator then supplied a screenshot of the axis they
actually wanted, and four of its clauses are superseded. **Where the two differ, this revision wins.**

**1. The price step comes from pixels, not from the instrument tick. This is the substantive change.**
The entry above read "more granular" as "go to the 0.25 NQ tick", drew 40 rows at 9.3 px each, and
then had to print a number on every fourth row with a bare tick on the rest. The reference shows the
opposite: **every row prints its own price**, majors carry the weight and minors recede, and it reads
cleanly because the row is never allowed to get short. The rule to build is therefore: hold row
height at a legibility floor of about 16 px, then take the finest step from a fixed ladder
(0.25, 0.5, 1, 2, 5, 10, 25) that still fills the height. That also makes the axis dynamic across
timeframes for free, which was the second half of what the operator asked for. The 9.3 px drawing and
the label-every-fourth-row rule are both withdrawn.

**2. Resting size is an intensity wash, not a bar.** Graded the way the heatmap grades: one hue per
side, a full-cell fill whose alpha carries the size, plus a saturated 3 px edge mark so a small level
stays findable. This is strictly better than what the entry above argued. That version drew a short
bar behind the numbers and defended it by saying the bar and the profile grew in opposite directions,
so they could be told apart. **A wash removes the argument instead of winning it**: it has no length
at all, so a quantity read by intensity cannot be confused with one read by length. It is also the
encoding the heatmap two bands away already uses, so the axis reads in the chart's own visual
language rather than introducing a second one. The mirrored-growth reasoning is withdrawn.

**3. The profile is 105 px, not 110.** Operator's number. Total right-side chrome falls to
105 + 74 + 110 = **289 px**, against C's 304 and A's 394. The value area is shaded between VAH and
VAL and the POC bar is drawn taller.

**4. The RESTING chips come back, narrowly.** Reversed on the operator's second thought, and the
reversal is not a return to the old state: **only the highest resting level on each side keeps a
chip.** The wash shows where size sits and roughly how much; the chip supplies the actual number on
the one level that matters. A chip on every resting row is what made the gutter unreadable to begin
with. Consequence: the label gutter stays at 110 px, and the note above about shrinking it to 86 px
is withdrawn, since `RESTING 412` is again the widest chip in it.

Unchanged from the entry above: the band order, the deletion of the resting band, the time-axis
intent with its step left to the renderer, and the corrected width table.

### F12b, revision 3, 2026-08-13. The wash is withdrawn. Bars get their own band.

The operator supplied a second reference, this time of the three right-hand bands as they want them,
and it retires the central idea of revision 2. **Where revisions 2 and 3 differ, this one wins.**

**What revision 2 got wrong, in the operator's own reading of it.** "Bars inside the price axis" was
taken to mean bars drawn underneath the price text, which became the intensity wash. That was not
what was asked for, and once drawn it was rejected on sight by the person who asked for it. The
defect is real and worth keeping: a tint faint enough to read numbers through cannot express much
size, and it destroys the exact figure, which is the thing a trader actually wants off a wall. **An
encoding that cannot carry the number is not a cheaper version of one that can.**

**Ruled band order. The profile does not move; everything outside it does:**

    plot + time axis | profile 105 | axis 74 | resting 90 | labels 110

- **Resting bars get their own 90 px band, outside the axis.** Right-anchored, growing left, with the
  size printed immediately to the left of each bar. Red above the last trade, green below.
- **The price axis is clean.** No wash, no backdrop. Every row prints its price, majors emphasised,
  minors receding, last trade highlighted. The pixel-floor step rule from revision 2 stands unchanged
  and is the one thing from it that survives intact.
- **No RESTING chips, permanently.** The bars band prints the size itself, so a chip repeating it one
  gutter over is duplication. This reverses revision 2's reversal and settles it.
- **The value area is carried by the profile bars, not by a band behind them.** Bars inside the value
  area are drawn at full strength and bars outside it recede; the POC bar is taller.
- **VAH, POC and VAL are named inside the profile band**, not in the label gutter, each in the colour
  its line carries across the plot. **All three get a dashed line**, where before only VAH and VAL
  had one, and POC keeps its own colour. The label gutter is left holding only what has no other
  representation anywhere on the chart: GEX HI, PDH, PDL, SESSION LOW.

**The width cost, stated rather than buried.** 105 + 74 + 90 + 110 = **379 px**, all of it on the
right, none on the left edge, so the plot stays one contiguous block. Against B's 274, C's 304 and
A's 394 it is the second most expensive of the five. What it buys is the printed size figure and a
profile that is not lying on top of the heatmap. The 105 px profile band is the whole of the gap, so
the narrow-viewport fallback is to drop the profile into the plot as an overlay, which turns this
into option B on width.

**Three things were drawn here that nobody asked for, and all three are withdrawn.** The profile was
moved to the left edge, its labels were moved into the label gutter rather than out of it, and every
gutter chip was given a leader line. The instruction was narrow and read the other way: shade the
bars, move the profile's labels *into the profile section*, keep the dashed VAH and VAL lines and add
one for POC. **The lesson is the same one revision 2 recorded**: the failure was not a bad design
call, it was answering a question the operator did not ask while the one they did ask stayed open.

**The collision this whole entry exists for is settled by separation, not by encoding.** The profile
and the resting bars sit on either side of the price axis, the one band between them that shares
neither their form nor their direction. They remain the same visual form, so keeping something
between them is the durable fix.

### F12b, revision 4, 2026-08-13. Two changes to the ruled drawing, and one test drawn beside it

**Changed in the ruled layout, E.**

- **The profile's level names lose their outlines.** VAH, POC and VAL keep their colours and keep the
  solid backing that lifts them off the bar behind them. The backing is doing a second job now, which
  is why it stays: it punches the gap the dashed line needs to stay readable where the name crosses it.
- **The VAH, POC and VAL lines carry across the profile band, not only the plot.** They are drawn at
  the same y the plot uses, the centre of the row, so a level reads as one line running the width of
  the chart rather than as a mark in the plot and a separate mark in the profile.

**Drawn beside it as a test, not ruled: F.** F is E in every respect but one. Every chip outline in
the chart comes off, in the label gutter as well as the profile, and every colour is kept. Nothing
else moves, so the only difference on the page is the difference under test.

**What the outline was doing, recorded so the trade is visible rather than a matter of taste.** It
gave every chip the same silhouette whatever the length of its text, which is what let the gutter be
scanned as a column instead of read line by line. Without it the chips are ragged and a short name
carries visibly less weight than a long one, where before the two were the same object at different
widths. Against that: seven outlines in a 110 px band is a lot of line for four pieces of
information, and taking them away leaves the colour to do the work alone, which is the honest test of
whether the colour was ever load bearing. POC is unaffected either way, since it is a filled chip
rather than an outlined one.

### F12b, revision 5, RULED 2026-08-13. Option F is the final gutter design

**F is ruled and the layout is locked.** The operator's words: the labels without borders are perfect,
add a colour-matched dash to each label, lock this in as the final design. E stays in the study as the
drawing F was ruled against, and is marked superseded there rather than deleted.

The ruled arrangement, left to right: **plot with the heatmap and the time axis, then the volume
profile at 105 px in the gutter against the plot, then the price axis at 74 px, then the resting-size
band at 90 px, then the label gutter at 110 px.** Inside the label gutter every outline is gone, every
colour is kept, and each label carries a short dash in its own colour immediately to its left. VAH,
POC and VAL are named inside the profile band, not in the label gutter, and their dashed lines run the
full width of the plot and the profile.

**Why the dash settles the trade revision 4 left open.** The objection to bare chips was that the
outline had given every chip the same silhouette whatever its text length, which is what let the
gutter be scanned as a column rather than read line by line. The dash returns exactly that and nothing
else: it is the same width on every row, so the left edge lines up again, at the cost of nine pixels
of stroke where an outline cost a whole perimeter. It also carries information the outline never did.
The dash is the same stroke the plot draws a level line with, in the level's own colour, so the label
and its line on the chart read as one object rather than as a name that happens to sit at the same
height. That makes the colour load bearing in both places at once, which is what revision 4 said the
test was actually for.

**Rendering note for the build.** The dash is one element per label row, fixed width, `border-top: 1px
dashed currentColor`, its colour taken from the same table the chip's text colour comes from. POC is a
filled chip rather than a coloured-text one and takes the dash in the POC colour like everything else.

### F12c. RULED by the operator, 2026-08-13. The volume profile is total volume, with no buy/sell split

**Ruled.** The volume profile draws **one unsigned total per price bin**. It does not draw buy against
sell, either as two bars or as one bar split into two colours. The operator's reason, and it is the
right one: the buy against sell question is already answered by the delta profile, so putting it in
both places spends the gutter twice on one fact.

**Two statements written before this ruling are now wrong and are corrected.**

- `docs/heatmap-feasibility.md` §31.7 read that a split buy/sell profile with a total behind it was
  "a rendering change to an existing overlay, not a new data path". The data-path half of that is
  still true and still useful. The design half is superseded: the split is not wanted.
- The width reasoning in the original F12b entry above justified 110 px on the grounds that a profile
  "carrying a buy/sell split needs more room". That reason is gone. The width is 105 px and it stands
  on the revision 3 gutter ruling, not on this.

**What it does not change.** `frontend/src/features/chart/overlays/vpProfile.ts:106-123` keeps
computing `buy` and `sell` separately and spreading each side through the bin grid independently. That
is not a split *view*, it is how `seed_bar` distributes volume, and the two sides' remainders divide
differently, so summing after the spread is not the same number as spreading the sum. The profile
renders `buy + sell` per bin. The delta profile is the consumer that needs the two apart.

**It makes C3 clean on the volume side.** A greyscale option on a signed quantity has to encode sign
somewhere, which on a single-hue ramp means either a midpoint or two ramps. An unsigned total has no
sign to encode, so the volume profile's greyscale is a plain single ramp. The delta profile keeps the
harder problem, and C3 already sets the two independently.

### F16, ordering confirmed by the operator 2026-08-13. No half build

The amendment above ordered the mapping first and the fill-versus-cancel discrimination second. **That
order is reversed.** The trade input lands first, the mapping second, the doctrine third. Put to the
operator with the measurement below and confirmed the same day, including the doctrine's position at
the end.

**The measurement that forced it.** Two inputs decide the five states and they are in very different
shape. Near/far is free: `near_max_ticks` is already a field of `HeatmapConfig` itself
(`indicators/liquidity/config.py:37`, default 100, per-product override at `products/templates.py:116`),
and `dynamics.py` already holds that config and already holds the mid at `:121`. Trades-at-price has
no path at all: `LiquidityMarker` has exactly two inputs, `on_frame` (`:110`) and `on_mbo_event`
(`:176`), and its only caller `LiquidityHeatmap` has `on_book_update` (`heatmap.py:163`) and
`on_mbo_event` (`:160`). The chain is book-only from end to end.

So three of the five states are buildable today and two are not, and **the two that are not are the
two that carry opposite signs from each other**. Without the trades binary, PULLING-near is not less
precise, it is undecidable. Shipping the mapping first would force that branch either to abstain or
to keep today's sign, and today's sign is precisely the one the ruling inverts on the absorption
branch. A half build would emit a confident direction that the finished build reverses, which is
worse than the four-way flip it replaces, because the four-way flip is at least consistent.

**The doctrine runs last for the same class of reason.** Prose describing states the code does not
yet emit misleads the LLM more than stale prose does: the stale version is at least a true
description of what the producer is sending.

### F16, tasks A and B BUILT 2026-08-13. Three decisions the ruling did not settle

Task A shipped as `efab316` (the trade input), task B as `f8d74e0` (the five states), task C the
same day (the doctrine, everywhere it exists). Three calls were made inside the build that the ruling
left open, recorded here rather than only in the commit messages.

**1. `marker_state` is the "target level carried separately", and no target-price field was added.**
The ruling says STACKING-far emits NEUTRAL "plus a target level carried separately". A far stack's
target is its own price, which the event already carries as `price_level`. A second field holding the
same float would be a column that can only ever disagree with another column. `marker_state ==
"MAGNET_TARGET"` is what tells a consumer to read `price_level` as a target rather than as the site
of an event, and it does the same job for the other four states at no extra cost.

**2. Medium distance is grouped with far.** `clustering.py` has a three-band ladder
(`near_max_ticks`, `medium_max_ticks`); F16's mapping is a binary. The cut is `distance_ticks <
near_max_ticks`, matching `clustering.py:866` exactly so a marker and a key level at one price report
one distance. Doctrine 6's test is whether price has approached, and medium is by construction not
approached, so medium abstains. That is the conservative direction, and it is a decision rather than
something the ruling settled.

**3. The state reaches the LLM prompt and the Telegram card in task B, not task C.** Task C owns the
doctrine prose; the field itself is a producer surface. Shipping the states without them would have
put a column of unexplained NEUTRAL in front of the model, which is worse than either the old
labelling or the finished one. `_state_token` in `prompt_builder.py` renders nothing for an event
written by the old scheme, so no old-shaped payload changes.

**What the build confirmed rather than assumed.** `mech_dimensions.py` needed no behaviour change:
`_prospective_break` reads `if implication not in _IMPLICATION_BIAS: continue`, and the agreement test
below it compares against a value already inside that domain, so NEUTRAL abstains through the
existing membership test. Two tests now pin it, because the abstention is load-bearing where it used
to be unreachable. Two NEUTRAL markers AGREE with each other on a string comparison, so the
membership test is the only thing standing between a far-book pair and a BREAKOUT with a direction
invented from levels price has not approached.

**Still unmeasured, and it is the accepted consequence, not a defect.** More NEUTRAL means fewer
BREAKOUT declarations and R7 firing less often. The before-and-after count on one replay has to run
inside a container, so it joins the queued measurements. Nothing in the build is evidence about the
size of that change.

### F16 task C, the doctrine. What it found that the ruling did not anticipate

The doctrine went into seven model-facing files under `skills/`, four design sources and references
under `docs/`, and two golden-hash test files. Three things came out of writing it that are worth
keeping.

**A prerequisite change to the payload, not just the prose.** The doctrine grades ABSORPTION by size,
because a level that went away against four lots absorbed nothing. Task A added `traded_volume` for
exactly that reason and it had no renderer, so `_state_token` now prints `412trd` on ABSORPTION and
on nothing else. The other four states are decided without the number: two ignore trades entirely,
and `PULL_UNFILLED` means it is zero by definition.

**ABSORPTION's sign is per-emission, and the doctrine had to say so.** The existing conflict rule
already carried a defence-being-EATEN exception, which reads as bullish for a resistance being
consumed. F16 calls that same event BEARISH while the level is still above the mid. Both are right
and they are the same fact at different moments: once price gets through, that price sits below the
mid and the next marker there reads the other way. The sign comes from where the level sits when the
marker is emitted. Left unstated, a reader would have taken the two as contradicting.

**The `PULLING@` invalidation fires on the event that confirms the read.** `bias_tracker._eval_dynamics`
matched only on `at_key_level` and price proximity, so a `PULLING@` token fired identically on
`PULL_UNFILLED` (the level was never real), `ABSORPTION` (the level was FILLED, which usually
confirms a lean) and `INTEREST_FADING` (far from price, NEUTRAL). Probed and confirmed. This
pre-dates F16, since the bucket always mixed the three, but `marker_state` is the first field that
could tell them apart. **FIXED 2026-08-13 in `c90ecfd`, on the operator's authorisation**: the token
now matches `PULL_UNFILLED` only. The prompt files still describe what the token does rather than
what it ought to do, and point at `ABSORPTION_BROKEN@` and the level-reaction terminals for an
invalidation that should test an outcome rather than the disappearance of size; that guidance is
unaffected, since it was never about the two states the token now declines.

**The accepted consequence is unmeasured and is now live.** Narrowing the token makes every armed
invalidation fire less often, so leans live longer. The size of that is not measured, and it joins
the BREAKOUT before/after count in the queued-measurement list.

**Two rulings taken while applying it, both departures from the drafted fix, both reversible.**

- **A marker carrying no `marker_state` does NOT match**, where the draft admitted one. The draft's
  reason was that a row written before F16 would make an armed trigger go silently dead across the
  deploy, and that reason was wrong about where the bucket comes from: `context_engine.py:151-155`
  rebuilds `heatmap_dynamics` per snapshot from an in-memory `get_heatmap_summary` call, so no
  persisted row reaches it and no pre-F16 marker can appear in it. The fallback therefore guarded an
  impossible input. `evaluate_trigger` already returns False on missing data rather than a
  fabricated flip, so the conservative behaviour falls out of the module instead of being
  special-cased. A mutation restoring the fallback dies on exactly one test, which is what pins the
  ruling rather than merely recording it.
- **`STACKING@` is NOT narrowed.** Its two states, `DEFENDED_LEVEL` and `MAGNET_TARGET`, are the
  same directional fact at two distances rather than opposites, so a far build at a price is still a
  build at that price. Only the pulling bucket holds members that contradict each other. A mutation
  applying the filter to both kinds dies on exactly one test.

**A second reader of the same bucket, FIXED 2026-08-13 in `d9b2fdc`, and it was worse than first
reported.** `mech_dimensions._prospective_break` accepted any directional pulling entry as evidence a
level is about to break, and `ABSORPTION` near price is directional. Two things in the first writeup
of it were wrong:

- **It does not pre-date F16; F16 introduced it.** Before `f8d74e0` every pull took one sign per
  side, identical to today's `PULL_UNFILLED`, so the pulling bucket had no inverted arm and this
  function was consistent. `ABSORPTION` is the first pulling state whose sign deliberately inverts.
- **The open question about `INTEREST_FADING` was answerable by reading and the answer is no
  change.** It publishes NEUTRAL, and the `_IMPLICATION_BIAS` membership test already drops it.

**And the defect is not coarseness, it is self-contradiction.** `_break_bias` rules that a realized
break of a RESISTANCE is LONG and of a SUPPORT is SHORT. `PULL_UNFILLED` matches that on both sides;
`ABSORPTION` inverts it on both. So the finding could read `state=BREAKOUT,
primary_level_role=SUPPORT, bias=LONG`, a support about to give way and go long, with R2 reading that
role. Precedence does not catch it: `ABSORPTION_WALL` is tested first and is the right state, but
`_absorption_wall` takes no `dynamics`, so a marker never reaches it. Routing markers there was
considered and deliberately not done, since that state's bar is the absorption indicator's own events
plus a level-reaction repetition.

The filter names the one bad state rather than whitelisting good ones, which is the opposite default
from the `PULLING@` fix and deliberate: a stateless row was written by the four-way flip and is a
correct reading. Seven mutations, seven killed; the whitelist form dies on five tests, so the choice
is pinned rather than argued.

A third site, `trigger.py._check_dynamics`, writes a coarse `PULLING_AT_LEVEL` attribution label; it
is descriptive rather than decisional and is recorded in the task file as not a defect.

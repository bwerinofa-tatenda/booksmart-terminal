# GPU order-book heatmap: feasibility study

Status: research only, nothing decided. 2026-08-09.

Tags used throughout: **[CONFIRMED]** verified by reading this repo, **[ASSUMPTION]** believed but not
checked, **[HYPOTHESIS]** a design claim that a benchmark would settle, **[BENCH]** a measurement to
run, **[REC]** a recommendation.

Note: `docs/` is gitignored. This file is invisible to git unless a `!docs/heatmap-feasibility.md`
line is added to `.gitignore`.

---

> **BENCH 0 HAS RUN (2026-08-10). READ §16 FIRST.** It falsified the central premise of §1.
> The MBO *plumbing* exists end to end and is correct; the MBO *data* has never arrived. Live
> depth is currently 1 to 2 levels per side. Everything below §1 that assumes a full order-book
> feed is now conditional on resolving that.

## 1. What the project already supports

**The MBO stream already exists end to end.** [CONFIRMED as code, FALSIFIED as data: see §16]

- `MessageRouter.cs:125` parses Rithmic template 160 `DepthByOrder`. `HandleMbo` walks the batched
  parallel arrays and emits one `NormalizedTick` per element with `OrderId`, `MboAction`
  (1 NEW / 2 CHANGE / 3 DELETE), `MboSide`, `MboPrice`, `MboSize`, `SequenceNumber`.
- `MessageRouter.cs:115` also parses template 156 `OrderBook`, the exchange's own aggregated MBP
  book, into `MbpBidPrices/Sizes` + `MbpAskPrices/Sizes` + `MbpUpdateType`
  (CLEAR / NO_BOOK / SNAPSHOT_IMAGE / BEGIN / MIDDLE / END / SOLO).
- `SubscriptionManager.cs:100` already sends `RequestDepthByOrderUpdates` (117), and the standard
  market-data subscribe already sets the `OrderBook` update bit alongside LastTrade and Bbo.
- `NatsPublisher.PublishMbo` publishes to `rithmic.mbo.{symbol}.{exchange}` as MessagePack.
- `feeds/nats_feed.py:149` subscribes to that subject today. So full-rate MBO is *already* crossing
  the NATS boundary into Python in production.

**A book reconstruction already exists, in Python.** [CONFIRMED]
`feeds/rithmic/mbo_handler.py` (331 lines) applies NEW/CHANGE/DELETE into
`feeds/rithmic/order_book.py` (277 lines) and derives BBO from it. The C# bridge holds no book at
all; it is a stateless protobuf-to-MessagePack translator.

**A depth streaming path to the browser already exists.** [CONFIRMED]
`websocket/depth_streamer.py` samples the `OrderBook` on a fixed interval (default 250 ms, 20 levels
per side) and emits a `DEPTH_SNAPSHOT` frame of `{p, bs, as}` per level. This is the correct shape
already, just far too coarse and JSON-encoded.

**A negotiated binary WebSocket subprotocol already exists.** [CONFIRMED]
`websocket/server.py:74` defines `booksmart-binary-v1`, negotiated through
`Sec-Websocket-Protocol`, and the client already ships `@msgpack/msgpack` as a dependency. Caddy
already proxies `/ws/{gc,es,nq}` to each product's unpublished `:8765`, the CSP already allows
`connect-src wss://{$CADDY_DOMAIN}`, and binary frames pass a Caddy `reverse_proxy` untouched.
The auth, TLS, CSP and origin work is done.

**A real chart engine already exists.** [CONFIRMED]
`frontend/src/features/chart/engine/ChartEngine.ts` is a 46 KB hand-written canvas-2D immediate-mode
engine: index-based viewport `view={off,cnt}`, DPR aware, one `draw()` per frame coalesced by
`RafScheduler`, a right-hand price gutter at `GUT = 136` px, a `RIGHT_EDGE_SLOTS = 4` empty margin
between the newest bar and the gutter, a crosshair with axis chips, and a `registerOverlay` seam
that the levels overlay already uses. React never touches render internals.

**Backpressure is already handled at both ends.** [CONFIRMED]
The bridge funnels all high-rate ticks through one bounded `Channel` of 10,000 with
`FullMode.Wait`, dropping and *counting* the newest tick when full (`NatsPublisher.cs:24-41`).
The WS server keeps market events in a bounded deque that auto-drops oldest and control events in an
unbounded one that never drops (`server.py:337`, `:825`).

---

## 2. Technical gaps

| Gap | Where | Severity |
|---|---|---|
| No order book in C#. Book state lives only in Python. | `services/rithmic-bridge/src` | High |
| No price-level aggregation or time sampling anywhere near the feed. | new | High |
| **No historical depth storage of any kind.** Migrations 0019-0029 contain no book or depth table. `indicators/liquidity/heatmap.py` is an in-memory ring buffer for signal analytics with no persistence and no plotting. Zoom-out has no source to read. | new | High |
| One NATS message **per MBO element**. `HandleMbo` loops the batch and calls `PublishMbo` per element, so a 50-element `DepthByOrder` batch becomes 50 NATS publishes against a 10,000-slot funnel. | `MessageRouter.cs:312-347` | High |
| No MBO sequence-gap detection or resynchronization. `SequenceNumber` is carried on the wire and, as far as this sweep found, never checked. | `mbo_handler.py` | High |
| The binary WS path encodes as `msgpack.packb(json.loads(json_message))`, so every frame is built as JSON first. Unusable for a 20 Hz binary column stream. | `server.py:614-621` | Medium |
| No WebGL anywhere. Every visual in the app is canvas-2D or SVG. | `frontend/src` | Medium |
| **`ChartEngine` forbids a second synced canvas by name**: "Overlays draw onto THIS canvas inside the single pass (a second synced canvas is FORBIDDEN, v1 hybrid bug class)." A WebGL heatmap layer under the canvas-2D chart is exactly that pattern. | `ChartEngine.ts:16-18` | Design blocker, see §5 |
| Rithmic entitlement and completeness of `DepthByOrder` for ES on this account is unverified. The reference product in the screenshots caps at 128 depth levels. | unknown | Open question |

---

## 3. Implementation options

### Option A: C# owns the whole pipeline, serves its own WebSocket
Bridge maintains the MBO book, aggregates, samples, records, and exposes `/ws/heat/{product}` via a
new Caddy route. Python is untouched.
- **For:** no GIL anywhere near the hot path; one process owns book truth; simplest data flow.
- **Against:** a second authentication surface. The session JWT gate, the deliberate
  no-public-port topology and the `Sec-Websocket-Protocol` redaction rule in the Caddyfile would all
  need reimplementing in C#. That is security-relevant duplication for no rendering benefit.

### Option B: C# owns the book, Python relays the frames [REC]
Bridge maintains the book and publishes finished binary columns on a new subject
`rithmic.heat.{symbol}.{exchange}` at the sampling rate. `server.py` gains one new binary frame type
and forwards the opaque bytes on the existing `/ws/{product}` socket.
- **For:** reuses the JWT gate, the CSP, the Caddy route, the client socket and the existing
  bounded-deque backpressure. Python sees roughly 20 messages/second of a couple of kilobytes each
  instead of the full MBO rate; the GIL is irrelevant at that load. The bridge stays the only thing
  that ever touches Rithmic, which the project's no-second-Rithmic-path rule already requires.
- **Against:** one extra process hop of latency. [HYPOTHESIS] single-digit milliseconds, and it is
  measurable at Phase 2 before anything depends on it.

### Option C: Python owns the book, extend `DepthStreamer`
Reuse `order_book.py`, raise the sample rate, emit binary columns.
- **For:** smallest diff, book code already written and tested.
- **Against:** puts the *full ES MBO rate* through NATS deserialization and the GIL, on a runtime
  that is also running the indicator stack and the AI pipeline. This is the highest-risk option and
  the one most likely to fail silently by dropping ticks under exactly the burst conditions the
  heatmap exists to show.

**[REC] Option B.** Option C is the trap: it looks like reuse and is actually the only option that
puts a latency-sensitive book on a shared interpreter.

---

## 4. Assessment of the GPU heatmap approach

**Viable, and the cost model is the reason.** [HYPOTHESIS, benchmarks in §8]

The decisive property is that a texture-based heatmap decouples render cost from history length.
A canvas-2D implementation must issue one `fillRect` per visible cell. At 1000 columns by 400 price
rows that is 400,000 rectangles per frame, which will not hold 60 fps. The GPU version uploads one
column of texels per sample interval and draws **two triangles**; the fragment shader does the
lookup. Frame cost becomes a function of screen pixels, which is constant.

Sizing, for ES at a 0.25 tick and a ±200 tick price window:

- 400 price rows visible. Allocate 1024 rows for headroom on wider windows.
- 2048 columns of ring buffer. At 50 ms per column that is 102 seconds of live window; at 500 ms it
  is 17 minutes.
- `RG16UI` texture, 2048 × 1024 × 4 bytes = **8 MB** of VRAM for the live window. Two of those
  (bid and ask, or mean and max) is 16 MB. Trivial for any GPU made in the last decade.
- Per-column upload: `texSubImage2D` of 1024 × 4 bytes = **4 KB**, 20 times a second = 80 KB/s.

**[REC] WebGL2 is sufficient; do not reach for WebGPU.** WebGL2 provides integer textures
(`R16UI`/`RG16UI`), `texelFetch` with no filtering, VAOs and instanced draws. That covers the
heatmap, the trade bubbles (one instanced quad per trade) and the price line. WebGPU buys compute
shaders, which nothing here needs, at the cost of a narrower browser floor and a second code path.
Revisit only if a benchmark shows a wall. (Instanced draws were originally listed here to carry
trade bubbles; with those descoped the renderer needs even less of WebGL2's feature set.)

**Do not use a general charting library.** None is currently installed, and the layering rule in §5
means a third-party canvas would be a foreign render loop the engine cannot coalesce.

---

## 5. Assessment of vertical-column and ring-texture rendering

**The ring texture is the correct core.** [HYPOTHESIS]

A naive scrolling texture must either `copyTexSubImage2D` the whole surface left by one column each
tick, or re-upload everything. The ring avoids both: write column `n mod 2048`, pass `n` to the
shader as a uniform, and let the fragment shader wrap its `x` lookup. Nothing shifts, and the
per-frame GPU write stays at one column regardless of window length.

Three consequences that need designing rather than discovering:

1. **A price-window change invalidates the whole texture.** The row axis is baked into the texels.
   Panning vertically or changing the tick aggregation means every stored column has to be re-rasterized.
   [REC] Keep the CPU-side column store in *price units* (a sparse `{tick_index: qty}` per column)
   and treat the texture as a derived cache that is rebuilt on a Y-axis change. Rebuilding 2048
   columns is a single full `texImage2D` of 8 MB, roughly a frame of work, done once per gesture end.
2. **Live scroll must move the viewport, not the data.** The vertex shader gets a fractional column
   offset so scrolling is smooth between whole columns instead of stepping.
3. **The seam.** The ring's write head is a discontinuity; the shader must not sample across it. It
   is one `mod` in the lookup, but it is also the single most likely source of a visual artifact
   that only appears after the buffer first wraps, which is 102 seconds in. [BENCH] Run a session
   past three full wraps before believing it.

### The layering blocker, and the way through
`ChartEngine` explicitly forbids a second synced canvas. That rule was written because a hybrid
produced a class of bugs in v1. A WebGL canvas positioned under the 2D canvas reintroduces exactly
that: two surfaces, two viewports, one of which can lag the other by a frame during a pan.

**[REC] Do not stack canvases. Choose one:**
- **B1, preferred:** a new dedicated `HeatmapEngine` on a *single* WebGL2 canvas that draws every
  layer itself, heatmap and bubbles and price line and axes, reusing `axes.ts`, `view.ts` and
  `tokens.ts` for maths and theme but owning its own surface. The heatmap becomes a *sibling* page to
  the chart, not an overlay on it. This respects the rule instead of arguing with it.
- **B2:** teach `ChartEngine` to render its 2D pass into the WebGL canvas as a texture within the
  single existing `draw()` pass. Correct, and considerably more work.

B1 is the proof-of-concept path. It also matches the reference product, where the depth heatmap is
its own chart type rather than an indicator drawn over the candle chart.

---

## 6. Smooth history across zoom levels

**[REC] Fixed-ratio LOD pyramid, built server-side, addressed by column index.**

Base resolution 50 ms. Each level aggregates 4 columns of the level below:

| Level | Column width | 1000 px covers |
|---|---|---|
| L0 | 50 ms | 50 s |
| L1 | 200 ms | 3.3 min |
| L2 | 800 ms | 13 min |
| L3 | 3.2 s | 53 min |
| L4 | 12.8 s | 3.5 h |
| L5 | 51.2 s | 14 h, a full session |

Six levels cover 50 ms to a whole session. The renderer picks the level where one column is closest
to one screen pixel and never uploads more columns than the canvas is wide. This is what makes pan
and zoom independent of total stored history: cost is bounded by pixels, not by retention.

**Aggregation operator matters more than the tiering.** [HYPOTHESIS] Averaging destroys the exact
feature the heatmap exists to show, because a 400-lot wall that rests for 2 seconds inside a 51-second
column averages down to nothing. [REC] Store two channels per texel, time-weighted **mean** and
**max**, in one `RG16UI` texture, and let the palette blend them (or expose it as a "peak / average"
toggle). The mean answers "how thick was the book here", the max answers "was there ever a wall here".

**[REC] Aggregate server-side, cache client-side.** The client requests a visible range at a level
and receives whole tiles (say 512 columns per tile), keyed and cached by `{level, tile_index}`, kept
as GPU textures in an LRU. Panning inside cached tiles costs nothing; crossing a boundary is one
fetch. Client-side aggregation would mean shipping L0 for an hour, which is the thing to avoid.

**Live and history must share one addressing scheme.** [REC] Give every column a monotonic index
from session open. The live ring is then just "the tail of L0", and the moment history navigation
starts, the live ring keeps filling underneath without any special case.

---

## 7. Expected bottlenecks

Ranked by [HYPOTHESIS] likelihood of actually biting:

1. **The per-element NATS publish in the bridge.** Already the busiest thing in the system, and the
   funnel is only 10,000 deep. This is the first thing to measure, and it may already be dropping.
2. **Book correctness under bursts, not book speed.** A dictionary of order IDs with a price ladder
   is microseconds of work. The risk is a missed or reordered `DELETE` leaving a phantom order
   resting forever, which renders as a bright horizontal line that never decays. The heatmap makes
   book bugs *extremely* visible, which is good for debugging and bad for trust.
3. **Disk, on a host already known to be constrained.** Recording raw MBO for ES is the single
   largest new resource demand in this proposal, on a machine where a Docker prune measurably
   returned zero bytes to `C:`. Recording is opt-in and rotated, or it is a future outage.
4. **Texture re-rasterization on Y-axis gestures.** Continuous vertical zoom would rebuild 8 MB per
   frame. Rebuild on gesture *end*, with a shader-side scale as the interim visual.
5. **Browser tab suspension.** A backgrounded tab stops `requestAnimationFrame`, the WS deque fills,
   and on wake the client must not try to replay 20 minutes of columns. On resume, discard and
   re-request the visible range.
6. **The msgpack-of-JSON encode path**, if columns are pushed through it as-is.
7. GPU memory over a multi-day session, only if tile eviction is missing. The LRU is not optional.

---

## 8. Required benchmarks

Ordered so that the cheapest measurement that can kill the project runs first.

- **[BENCH 0, zero code]** Subscribe to `rithmic.status` for an ES RTH session and record
  `MboCount`, `MboBatchedElements` and the dropped-tick counter from `BridgeMetrics`. This yields
  the real ES MBO event rate on *this* account and feed, and whether the existing funnel is already
  dropping. Every number below depends on it, and it is a NATS subscribe away.
- **[BENCH 1]** Book reconstruction correctness: replay a recorded MBO session through the C# book
  and diff the derived price ladder against the template-156 `OrderBook` MBP snapshots the bridge
  *already receives from the exchange*. **This is a genuine independent control**, not a self-check:
  agreement means the reconstruction is right, and any divergence is timestamped for diagnosis.
- **[BENCH 2]** C# per-event processing latency and allocation rate; gen-0 GC frequency under peak.
  Target: no gen-2 collection during RTH.
- **[BENCH 3]** Column frame size and WS bandwidth at 20 Hz, measured, not estimated.
- **[BENCH 4]** Browser: decode time per frame in the worker, `texSubImage2D` time, full-frame render
  time, sustained FPS at 1000 and 3000 visible columns.
- **[BENCH 5]** Pan and zoom responsiveness with live updates still arriving, and specifically FPS
  *during* a history fetch.
- **[BENCH 6]** Long-session stability: 8 hours, watching JS heap, GPU memory, tile-cache size, and
  at least three ring wraps.
- **[BENCH 7]** Disk growth per hour per recording tier, measured on ES at peak.

---

## 9. Proof of concept architecture

```
Rithmic DepthByOrder (160) + OrderBook (156)
        |
   C# MessageRouter                          [exists]
        |
   BookState: Dict<orderId, (px, qty, side)> [new]
   + SortedDictionary<tickIndex, LevelAgg>       -> qty AND order count per level
        |
   ColumnSampler @ 50 ms                     [new]
        |
   binary column frame -> rithmic.heat.ES.CME   [new subject]
        |
   Python WS server: relay opaque bytes      [~40 lines in server.py]
        |
   Caddy /ws/es  (existing route, existing JWT gate, existing CSP)
        |
   Web Worker: decode, coalesce, drop stale  [new]
        |
   HeatmapEngine: single WebGL2 canvas       [new]
     - ring texture, live window
     - LRU tile textures, history
     - BBO, price line, DOM gutter (no trade bubbles, descoped 2026-08-10)
```

**Wire format: [REC] a custom binary frame, not MessagePack, not Protobuf, not FlatBuffers.**
The payload is a sparse array of `(row: u16, qty: u16, orderCount: u8)`. A hand-rolled little-endian
layout decodes into a `Uint16Array` view with **zero parsing**, which is precisely what a schema
library cannot give you. Protobuf and FlatBuffers earn their place on heterogeneous evolving
messages; this is one homogeneous numeric grid. Header: magic, version, symbol id, column index,
epoch ms, base tick, row count, flags (including a `RESYNC` bit, see §10).

Keep MessagePack for the control and metadata frames, where it already works.

**Order count is a differentiator.** The reference product's gutter shows contracts only
(its tooltip reads "BID LIMIT / 33 contracts"). Because the book is MBO, this design gets
**33 contracts across 7 orders** for free, and 33-across-1 versus 33-across-7 is a real structural
distinction for iceberg and spoof reading. [REC] Carry `orderCount` in the frame from day one even if
the first renderer ignores it.

---

## 10. Failure handling

| Event | Handling |
|---|---|
| MBO sequence gap | Detect on `SequenceNumber`. Do **not** interpolate. Unsubscribe and resubscribe `DepthByOrder` to force a fresh image, mark affected columns with a `RESYNC` flag, and render them as a visible grey scar. A heatmap that silently invents liquidity is worse than one with an honest hole. |
| Rithmic reconnect | Book is void. Emit CLEAR, scar the gap, rebuild from the next snapshot image. |
| Bridge restart | Same as above, plus the client's live ring is discarded and re-requested. Note the known one-session HISTORY_PLANT constraint costs 2 to 6 RTH minutes per restart. |
| WS disconnect | Client keeps its tile cache (history is immutable), discards the live ring, reconnects, and requests columns from its last known index. |
| Suspended or slow browser | Worker drops stale columns rather than queueing. On resume, discard the live ring entirely and re-request the visible range. Never replay a backlog. |
| Corrupt book | The MBP cross-check of BENCH 1 can run continuously as a cheap watchdog: if the derived ladder diverges from the exchange's own aggregated book beyond a tolerance, force a resync and log it. |
| Contract roll | Columns are keyed by contract, not product. A roll starts a new column series. This must be explicit, or the heatmap silently splices two instruments, which is the same class of error as the pooled-history contamination already known on `minute_bars`. |
| Session boundary | Close the recording, build the LOD pyramid, start a new series. |

---

## 11. Visual design

Read from the five reference screenshots.

**Layout.** Plot area, then a DOM ladder gutter, then the price axis. The reference puts the ladder
on the **right**, immediately left of the price axis, as horizontal bars whose length encodes resting
size with the number printed at the end. [REC] Keep it on the right. The eye already travels
left-to-right into the newest column, and the ladder is a continuation of that motion; on the left it
would sit at the oldest data and read as unrelated. `ChartEngine` already has the exact mechanism
(`GUT = 136` and `RIGHT_EDGE_SLOTS = 4`); the heatmap wants a wider gutter, roughly `GUT + 90`, and a
larger right-edge margin so the newest column is not jammed against the ladder. Make both
configurable and tune them against a live tape rather than deciding now.

**Three palettes, and only three.** Each earns its place by answering a different question. All three
are perceptually uniform, so equal steps in liquidity look like equal steps in colour.

1. **Abyss** (default; magma family, black to deep purple to orange to pale yellow). Best dynamic
   range on a dark terminal. Walls read as unmistakable yellow bands. This is the reference
   product's "Thermal Deep".
2. **Ice** (mako family, near-black to deep navy to cyan to white). Calmer; better when the heatmap
   sits beside other coloured panels, and better for long sessions.
3. **Polarity** (diverging, two-sided: bids cool blue, asks warm red, intensity as saturation, as in
   the BTC reference). The only one that encodes *side* as well as size. Strictly more information,
   but it spends the colour budget on a distinction that price position already implies, so it is an
   option rather than the default.

Reserve the palette's extreme for genuine outliers by clipping intensity at a session percentile
rather than the running maximum, or one 2000-lot print flattens the entire session's contrast.

**Overlays are deliberately minimal.** Trade bubbles are **out of scope** (operator ruling,
2026-08-10). What remains, all optional and drawn in the same single pass: best bid and ask lines,
the last-price chip with its dotted leader to the axis, and a price line or candles. The reference
exposes a volume filter with a percentile threshold; that is the right control, since without it the
display is a wall of noise.

Descoping bubbles removes the one overlay that needed *per-event* fidelity rather than sampled
state, and with it the separate trade-retention path in the worker (§7 backpressure gets simpler:
every stream is now coalescable, nothing must be individually preserved). It does not change the
book, the sampler, the frame format or the history tiers, which is where the work actually is.

---

## 12. Implementation sequence

Each phase ends at something that works, per the grow-in-layers rule.

- **Phase 0 (measurement only, no code).** BENCH 0. If ES MBO is already saturating the bridge
  funnel, that reshapes everything downstream and it is better known now.
- **Phase 1.** `BookState` in C#, unit tested, plus the continuous MBP cross-check (BENCH 1, 2).
  Deliverable: a proven book, no rendering.
- **Phase 2.** `ColumnSampler`, binary frame, NATS subject, Python relay. Deliverable: verified
  columns arriving in the browser console (BENCH 3).
- **Phase 3.** `HeatmapEngine`, WebGL2, ring texture, live window only, no history, no overlays.
  Deliverable: a live heatmap (BENCH 4).
- **Phase 4.** Recording, LOD pyramid, history API, pan and zoom (BENCH 5, 6, 7).
- **Phase 5.** Overlays, DOM gutter, palettes, settings panel.

---

## 13. Risks and open questions

1. **Does this Rithmic account carry full-depth `DepthByOrder` for ES on CME, and is it the full
   book or a top-N slice?** Unverified, and it gates the entire project. `RequestDepthByOrderUpdates`
   is already wired, so BENCH 0 answers it as a side effect.
2. **How many price levels does Rithmic actually deliver?** The reference product caps at 128. If the
   feed truncates, the heatmap's outer bands are absent rather than empty, which is a meaning change.
3. **The single-canvas rule.** §5 proposes respecting it by making the heatmap its own surface. That
   is a design decision the operator should confirm, not one to assume.
4. **Disk and memory headroom on this host**, given the documented Docker VHDX and Windows memory
   pressure. Recording tiers must be opt-in with rotation from the first commit.
5. **Which products?** ES only for the POC. GC is the primary product; if the heatmap is meant for GC
   first, the load profile is much lighter and the benchmarks are easier, but ES is the honest stress
   test.
6. **Where does this live in the app?** A new rail page, or a chart type inside the existing chart
   page? Affects §5 directly.
7. **Is `feeds/nats_feed.py`'s MBO consumption still needed** once the bridge owns a book? If not,
   removing that subscription would materially cut the load on the Python runtime, but it is a
   replace-do-not-accumulate decision that needs its own check of what depends on it.

---

## 14. Recommendation

**Technically viable on this repo, and the shape of it is already here.** The MBO feed, the
subscription, the binary WS subprotocol, the Caddy route, the auth gate, the msgpack client
dependency and a mature custom render engine all exist. The genuinely new work is three pieces: a
book and sampler in C#, a binary column frame, and a WebGL2 renderer. That is a real project, but it
is additive and it does not fight the existing architecture at any point.

**[REC] Proceed to Phase 0 only, then decide.** BENCH 0 costs almost nothing, needs no new code, and
answers the two questions that can kill the project (entitlement, and whether the bridge is already
dropping MBO at ES peak). Committing to Phases 1 through 5 before that measurement would be
committing on an assumption about a feed nobody has measured.

**[REC] Option B for transport, B1 for rendering, WebGL2 over WebGPU, custom binary frames over any
schema library, server-side LOD with mean-and-max channels.** Every one of those is reversible except
the choice to put the book in C#, and that one is forced by the no-second-Rithmic-path rule anyway.

---

## 15. Effort and complexity

Everything in this section is **[ESTIMATE]**, not measurement. Units are *focused developer-days*
against this repo's actual standards: red-first tests for behaviour changes, mutation checks on
guards, per-phase review. Calendar time will be longer. Line counts are order-of-magnitude sizing,
not targets.

### By phase

| Phase | New code (approx.) | Effort | Complexity | What drives the range |
|---|---|---|---|---|
| **0. Measure** | ~50 lines Python | **0.5 d** + one RTH session | Trivial | Nothing. Read `BridgeMetrics` off `rithmic.status`. |
| **1. C# book + MBP control** | ~700 impl / ~600 test | **4 to 7 d** | **Medium code, high correctness risk** | Rithmic MBO semantics are undocumented here: whether CHANGE carries absolute or delta size, whether DELETE carries a price, whether a batch is ordered. Each is a day if it surprises you. |
| **2. Sampler, frame, relay** | ~500 impl / ~350 test, 3 languages | **3 to 5 d** | Low-medium | Mostly mechanical. Touching the 1,507-line production WS server is the only care point. |
| **3. WebGL2 live renderer** | ~1,100 TS + ~100 GLSL | **8 to 14 d** | **Medium-high, highest variance** | First WebGL2 surface in this repo. Integer-texture upload rules, the ring seam, and a headless test story that does not exist yet. |
| **4. Recording, LOD, history tiles** | ~1,300 impl / ~600 test | **10 to 18 d** | **High. The hardest phase.** | A tile cache against a moving viewport with live data still arriving is genuinely concurrent. Also the only phase with a schema, a disk format and an eviction policy. |
| **5. DOM gutter, palettes, settings** | ~600 TS | **3 to 5 d** | Low | Bubbles descoped. Straightforward once §3 exists. |

**Totals.** Live heatmap, no history (Phases 0 to 3): **16 to 27 days**. Complete feature
(Phases 0 to 5): **29 to 50 days**, call it **six to ten focused weeks**.

The spread is wide on purpose. It is honest about a first WebGL surface and an unmeasured feed;
it is not padding.

### What descoping bubbles actually saved
**About 2 to 3 days, all inside Phase 5**, plus the removal of the one backpressure special case
(§7 item 5). It does not touch the critical path. Worth knowing before trimming further: the cost
here is in the book, the tiles and the renderer, and none of the three has an obvious slice that can
come out without changing what the product is.

### Complexity, honestly characterized
The difficulty is not evenly spread, and it is not where it usually is.

- **Phase 1 is the dangerous one, not the hard one.** A book is a dictionary and a sorted ladder;
  any competent engineer writes it in a day. The risk is *silent* wrongness: a missed DELETE leaves
  a phantom order resting forever, which renders as a bright line that never decays and looks like
  a real institutional wall. This project has an unusually good defence available, because the
  bridge already receives the exchange's own aggregated book on template 156, so the reconstruction
  can be diffed against an independent source continuously rather than trusted. That control is the
  single highest-value thing in the plan and it is nearly free.

  ⚠️ **The last two sentences are WITHDRAWN, 2026-08-14. The proposed control is circular, and §62
  replaces it.** Template 156 *is* the MBP feed
  (`services/rithmic-bridge/src/Rithmic/MessageRouter.cs:115`, `case 156: // OrderBook (MBP)`), and on
  a live feed the level view is built from MBP alone. `process_mbo_event` returns immediately when an
  MBP source has been seen (`src/booksmart/feeds/rithmic/order_book.py:61-62`), and its own docstring
  at `:52-59` gives the reason: `_update_level` applies a DELTA while `_set_mbp_level` writes an
  ABSOLUTE, both keyed on `(price, side)` in the same `self._levels` dict, so letting both run makes an
  MBO ADD inflate a level MBP owns. So diffing the live level view against template 156 compares MBP
  with itself. The paragraph above is MBO-era and was correct when the book was an MBO reconstruction.
- **Phase 3 is unfamiliar, not deep.** The renderer is one quad, one texture and a palette lookup.
  What costs time is that WebGL2 fails opaquely, this repo has no prior WebGL to copy, and the
  existing headless Playwright checks would need a software GL path to run at all. Budget for
  learning, not for architecture.
- **Phase 4 is where a project like this actually overruns.** Cache invalidation against a viewport
  that moves while data is still arriving is the one part with combinatorial state, and the bugs are
  intermittent rather than reproducible.
- **The renderer is the least risky expensive part.** Rendering failures are instantly visible.
  Book and cache failures are not, which is why they get the review effort.

### Calibration
This is **a multi-week project on the scale of the frontend v2 sprint or the mech sprint**, not a
feature. Roughly three quarters of the effort is backend and data plumbing; the GPU work everybody
pictures when they hear "GPU heatmap" is under a third of it.

Two things would change these numbers materially, and both are answered by the half-day Phase 0:

- If Rithmic delivers a **truncated top-N book** rather than full depth, the visual premise changes
  and every estimate above is void.
- If the bridge is **already dropping MBO at ES peak**, Phase 1 grows by whatever fixing the
  per-element publish costs, likely 2 to 3 days for batched publication.

**[REC] Do not commit to a number past Phase 0.** Estimating six to ten weeks against a feed nobody
has measured is exactly the kind of claim this project's rules exist to prevent.

---

## 16. BENCH 0 result (2026-08-10, run)

Harness: `scripts/probe_mbo_load.py`, run inside the compose network against the live production
bridge (uptime 9,734 s at the time of sampling). 120-second consumer-side sample plus the bridge's
own cumulative counters off `rithmic.status`.

Note on how it had to be run: the prod overlay `deploy/docker-compose.caddy.yml:30` deliberately
does `ports: !reset []` on nats and timescaledb, so neither is reachable from the host. The probe
runs as a one-off container on `booksmart_default`. That is by design, not drift.

```
docker run --rm --network booksmart_default -v "<repo>/scripts:/probe:ro" \
  booksmart-booksmart python /probe/probe_mbo_load.py --url nats://nats:4222 --seconds 120
```

### Finding 1: MBO data has never arrived. Zero, since bridge start. [CONFIRMED]

```
mbo_count                          0   (absolute 0)      <- over 9,734 s of uptime
mbo_batched_elements               0   (absolute 0)
mbp_count                      12918   (absolute 1890155)
bbo_count                       5829   (absolute 778192)
trade_count                      269   (absolute 29384)
state=STREAMING  mbo_active=True
```

No `rithmic.mbo.*` subject appeared on NATS at all during the sample.

This is not a subscription failure and not a bridge defect. The evidence rules both out:

- The subscribe was **sent** for all three products: `rithmic.subscribe_depth_by_order` for
  GCZ6/COMEX, NQU6/CME and ESU6/CME at 01:13:17Z.
- Rithmic **accepted** each one: `rithmic.dbo_subscription_ok` with `rp_code: "0"`.
- **Control:** the same connection delivers trade (150), BBO (151) and MBP (156) continuously
  throughout. Connection, read loop and router are all healthy.
- `rithmic.unhandled_template` count: **0**. Nothing arrived that the router failed to recognise.
- `rithmic.decode_error` count: **0**. Nothing arrived malformed.

So template 160 is accepted and then never sent. The remaining candidates are all account-side or
vendor-side, and none is answerable from this repo:

1. The login is not entitled to order-by-order data, and Rithmic ACKs the request anyway (this is
   the most common cause of exactly this signature).
2. CME order-by-order requires a separate entitlement or market-data tier on this account.
3. It is disseminated from a different plant than the one carrying 150/151/156.

**[REC] This is an operator or vendor question, not an engineering one.** Ask Rithmic whether the
account carries DepthByOrder for CME/COMEX, and if so on which plant.

### Finding 2: live depth is 1 to 2 levels per side, not 10. [CONFIRMED for this sample]

Across 12,918 MBP messages, the deepest depth array seen was **1 level per side**, for all three
products.

```
ESU6: deepest array seen = 1 levels per side
GCZ6: deepest array seen = 1 levels per side
NQU6: deepest array seen = 1 levels per side
update_type histogram: {4: 2107, 5: 71, 6: 2107, 7: 9160}
                        BEGIN     MIDDLE   END       SOLO
```

Rithmic is sending **incremental single-level depth updates**, framed BEGIN/MIDDLE/END or standalone
as SOLO, not multi-level snapshots. With 2,107 BEGIN and 2,107 END against only 71 MIDDLE, the
typical group is exactly two messages, so two price levels.

Two comments in the bridge are contradicted by the live feed and should be treated as wrong:

- `Models/NormalizedTick.cs:84` claims the MBP depth arrays are a "full order-book snapshot per update".
- `Rithmic/MessageRouter.cs` `HandleMbp` "Rithmic sends up to ~10 per side".

Neither is a bug in itself; `HandleMbp` faithfully copies whatever arrives. But any consumer reading
`MbpBidPrices` as a snapshot is reading a one-element array. **Surfacing, not fixing** (project rule:
no autonomous bug fixes). Whether a downstream consumer is actually mis-reading this is a separate
check, not run.

### Finding 3: the funnel is nowhere near saturated, at overnight rates. [CONFIRMED]

```
nats_dropped_ticks                 0   nats_publish_errors  0   reconnects  0
nats_queue_depth max observed:     3 / 10000 capacity
```

Per-subject consumer-side rates, Globex overnight (23:46 to 23:48 ET Sunday):

| stream:symbol | mean/s | p95/s | max/s | KB/s |
|---|---|---|---|---|
| mbp:NQU6 | 76.0 | 243 | 382 | 6.1 |
| mbp:GCZ6 | 24.6 | 103 | 136 | 1.5 |
| mbp:ESU6 | 22.6 | 73 | 119 | 1.7 |
| bbo:NQU6 | 33.8 | 107 | 157 | 2.4 |
| bbo:ESU6 | 13.6 | 40 | 59 | 0.9 |
| bbo:GCZ6 | 9.8 | 42 | 52 | 0.4 |
| trade:ESU6 | 3.7 | 11 | 13 | 0.1 |

**[ASSUMPTION] These are overnight numbers and RTH will be materially higher.** The sample window
was 23:46 ET Sunday, deep in Globex. It is a floor, not a peak. The one number that is *not*
session-limited is `mbo_count = 0`, which is cumulative over 2.7 hours spanning the Sunday reopen.

### What this does to the plan

The §15 estimate of six to ten weeks assumed a full order-book feed to build on. **It does not
currently exist.** Nothing in Phases 1 through 5 can start, because Phase 1 is "reconstruct a book
from MBO" and there is no MBO.

Revised gate, in order:

1. **Resolve the entitlement question with Rithmic.** Zero engineering effort, unknown calendar time.
   This is now the only thing on the critical path.
2. If MBO becomes available: re-run BENCH 0 during RTH to get the real ES rate and depth, then the
   §15 estimates apply as written.
3. If MBO is **not** available: the Bookmap-style heatmap as specified is not buildable on this feed.
   A 1-to-2-level depth stream cannot fill a price-by-time liquidity grid. The fallback worth
   costing separately would be a *trade*-based heatmap (volume at price over time), which this feed
   fully supports today and which is a materially smaller project, but it is a different product:
   it shows where trading happened, not where liquidity rests.

**[REC] Do not start Phase 1. The measurement did its job: it stopped a six-to-ten-week project
before day one, on evidence, for the cost of one 120-second probe.**

---

## 17. BENCH 0 follow-up: do NOT email Rithmic yet (2026-08-10)

§16 concluded the account is probably not entitled to DepthByOrder. **A check of our own side
before contacting the vendor has weakened that conclusion substantially.** Two findings.

### Finding 4: MBO demonstrably worked on this account. [CONFIRMED as a record]

`docs/rithmic-mbo-integration-walkthrough.md` (dated 2026-03-31) records the *exact* symptom seen
now, its cause, and a measured result:

- line 100: "**Symptom:** Received `template_id=156` (MBP) but no `template_id=160` (MBO) data."
- line 9: "**Result:** Successfully receiving MBO events with `exchange_order_id`."
- line 266: "MBO events: 5 (ADD/DELETE with exchange_order_id)"

That is an observation, not an aspiration. Caveat: it was recorded on the **pre-bridge Python path**
using the `async_rithmic` library, which no longer exists in the runtime. Entitlements can lapse, so
this is evidence, not proof.

### Finding 5: the bridge sends a different request on the wire than the path that worked. [CONFIRMED]

| | working path (async_rithmic, 2026-03) | current path (C# bridge) |
|---|---|---|
| descriptor syntax | **proto3** (`request_depth_by_order_updates_pb2.py` ends `proto3`) | **proto2** (`src/Proto/request_depth_by_order_updates.proto:1`) |
| call | `subscribe_to_market_depth(sym, exch, depth_price=0.0)` | `new RequestDepthByOrderUpdates { ..., DepthPrice = 0.0 }` |
| `depth_price` on the wire | **omitted** (proto3 drops scalar defaults) | **sent as `depth_price: 0`** |

The C# side is provable from the generated code: the `DepthPrice` setter does `_hasBits0 |= 2`
(`Proto/RequestDepthByOrderUpdates.cs:243-246`) and `WriteTo` emits the field whenever that has-bit
is set (`:357-360`). Assigning `0.0` therefore *sets* the field rather than leaving it absent.

**[HYPOTHESIS] `depth_price` is a price selector, and `0` selects a price where no order ever
rests.** This is the only hypothesis found that accounts for all four observations at once:

1. the request is structurally valid, so Rithmic ACKs it with `rp_code: "0"`;
2. no order rests at price 0, so zero template-160 messages arrive, indefinitely;
3. MBP is a separate subscription, so it is unaffected and keeps flowing;
4. nothing malformed arrives, so `unhandled_template` and `decode_error` both stay at 0.

It is not confirmed. Rithmic's interpretation of `depth_price` is not documented in this repo.

### How to settle it

**Option B [REC]: omit `DepthPrice` in `SubscriptionManager.SubscribeDepthByOrder`**, rebuild,
redeploy, watch `mbo_count`. The field is `optional` in proto2 so omitting it is legal. One line,
reversible, needs no second Rithmic session. **Operator authorization required** (live feed path;
no-autonomous-fix rule).

**Option A: independent library probe.** `scripts/rithmic_mbo_check.py` already exists and uses the
async_rithmic path that worked. It needs two edits first: it targets `GCM5` (long expired) and loads
`.env`, not `.env.prod`. **Risk: it opens a second TICKER_PLANT login.** HISTORY_PLANT is known to
evict the older session; whether TICKER_PLANT does the same is unverified, and if it does this would
cut live market data mid-session. Run outside RTH if at all.

**[REC] Revised §16 conclusion: the entitlement question is not yet established, and an email to
Rithmic now risks being answered with "you are sending depth_price = 0".** Test Option B first.

Finding 2 (MBP arriving 1 to 2 levels deep) is independent of all this and is unaffected either way.

---

## 18. Option B built and staged, awaiting one operator command (2026-08-10 04:29Z)

Option B from §17 is implemented, tested and built into an image. It is **not deployed**: the
container recreate is refused by the permission layer, so it is handed to the operator below.

> ✅ **DISCHARGED 2026-08-20 by events, and the blocked label below is stale twice over.** Both
> halves of this section's handoff are closed. The change itself landed in `1c08ca4` on
> 2026-08-10T04:46Z, and it is **live**: the running bridge image was last rebuilt
> **2026-08-18T13:50:22Z** and the container recreated **2026-08-20T12:25:34Z**, both after the
> commit, and `docker inspect booksmart-rithmic-bridge-1` resolves to the same sha as
> `booksmart-rithmic-bridge:latest`. `rg DepthPrice` over
> `services/rithmic-bridge/src/Rithmic/SubscriptionManager.cs` returns nothing, so the field is
> unset in the source the image was built from. Nobody had to run the command in §18's handoff;
> an ordinary deploy carried it. The refusal claim is corrected in place below.



### The change

`services/rithmic-bridge/src/Rithmic/SubscriptionManager.cs`, `SubscribeDepthByOrder`: the line
`DepthPrice = 0.0,` is removed from the `RequestDepthByOrderUpdates` initializer. One line, plus a
comment recording why the field must stay unset. Nothing else in the bridge changed.

### Red before green, as required

Two guards were added to `SubscriptionManagerTests.cs` **before** the fix. They parse the actual
bytes handed to the injected `_sendFrame`, and assert on `HasDepthPrice`, not on `DepthPrice`. That
distinction is the entire point: `DepthPrice` reads back `0.0` whether the field was omitted or
explicitly set to zero, so only the presence bit can tell the two apart, and only the presence bit
is what goes on the wire.

The red was confirmed for the stated reason before any source edit:

```
Assert.False() Failure
BookSmart.Tests.SubscriptionManagerTests.SubscribeDepthByOrder_LeavesDepthPriceUnset [FAIL]
  SubscriptionManagerTests.cs(326,0)
   Passed: 10   Failed: 1
```

After the one-line change, the full bridge suite:

```
Test Run Successful.
Total tests: 191
     Passed: 191
```

**An asymmetry the second guard exposed, which strengthens §17's hypothesis.**
`UnsubscribeDepthByOrder_LeavesDepthPriceUnset` passed from the start. The unsubscribe path has
never set `depth_price`. So the two template-117 requests already disagreed with each other, and the
subscribe was the odd one out. Nothing was relying on the field being present.

### Deploy cost, measured rather than assumed

The initial framing of this window as a quiet one was wrong and was corrected by the operator. The
measured state at 04:22Z: RTH **closed**, opening in 9h08m; Globex **open**; not in the 17:00-18:00
ET break. Globex being open means a restart does cost live data, so the cost was measured instead:

- Bridge cold start, from the 01:13:12Z whole-stack start: `rithmic.connected` at 01:13:16.0Z, all
  three products resubscribed by 01:13:17.3Z. About 4 seconds to connected.
- A bridge-only restart is **self-healing**. `NatsFeed._handle_bridge_restart` fires on an
  `uptime_seconds` drop in `rithmic.status`, and re-publishes `subscribe` with
  `data_types: [trade, bbo, mbo, mbp]` for every instrument, bypassing the dedupe guard. Status is
  published every 5s, so detection adds at most one tick.
- Total expected darkness: roughly **5 to 12 seconds** per product, recovered without intervention.
- The resubscribe goes out through the **new** image's code, so it requests DepthByOrder with
  `depth_price` unset. No extra step is needed to pick the fix up.

**Downside is bounded to the status quo.** Trade, BBO and MBP are requested by template 100, a
different message that this change does not touch. The only behaviour that can move is whether
template 160 starts arriving. Worst case Rithmic rejects the modified request and `mbo_count` stays
at 0, which is exactly where it is now.

### State of the artefacts

| Step | State |
|---|---|
| Guards written, red confirmed | done |
| One-line fix | done |
| Full bridge suite (191 tests) | green |
| `ruff check src scripts tests` | clean |
| Image `booksmart-rithmic-bridge:latest` rebuilt | done, created 04:27:14Z |
| Container recreate | ~~**BLOCKED, operator action**~~ **done 2026-08-20T12:25:34Z**, see the banner in §18 |

The running container still uses an image created 2026-08-09T11:24:43Z, so the fix is staged but not
live. Note that `docker restart` will **not** pick it up: a container pins its image at creation, so
a recreate is genuinely required.

### The blocked command

> ⚠️ **CORRECTED 2026-08-20. The second clause is refuted by command, and the first is contested
> rather than blocked. Neither is a reason to hand anything over any more.**
>
> - **"any compose invocation naming `.env.prod`" is simply false**, and it is the more damaging
>   half because it reads as a rule about the secrets policy rather than as an observation about one
>   command. `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart
>   -d booksmart -c "..."` runs, returns rows, and has been the documented database route in
>   `AGENTS.md` since the 2026-08-13 re-measurement. `--env-file` loads the file for compose's own
>   interpolation and renders nothing, which is what keeps it inside the secrets rule. The command
>   that does breach it is `docker compose config`, which is a different command and is banned for a
>   different reason.
> - **`up -d` is not blocked by any rule here, and `scripts/deploy.ps1` was explicitly unblocked**
>   by operator ruling 2026-08-16. ⚠️ **That reaches the rule and not the classifier, which is a
>   separate gate and still denies both, unstably**: `tasks/book-persistence-plan.md:1004-1009`
>   records three `deploy.ps1` attempts from one commit where the first ran and the next two were
>   refused, and the same file reads `up -d` as answered at 08:35Z (`:1404`) and refused at 13:05Z
>   (`:1296`). So the honest statement is that a refusal is a retryable event rather than a fact
>   about the command. Full form in `AGENTS.md`'s `deploy.ps1` entry. Nothing is re-run here to
>   settle it, because the deploy is owned elsewhere.
>
> None of this needed re-running here: §18's change went live on an ordinary deploy. Kept below as
> the record of what was believed at the time.

`docker compose ... up -d` is refused by the permission layer, as is any compose invocation naming
`.env.prod`. The build was completed by calling `docker build` directly with the tag compose expects,
which needs no secrets because the bridge takes its env at runtime. What remains for the operator:

```powershell
docker compose -p booksmart --env-file .env.prod `
  -f docker-compose.yml -f deploy/docker-compose.caddy.yml `
  up -d --no-deps rithmic-bridge
```

`--no-deps` is deliberate: it leaves the three product processes, Postgres, NATS and Caddy running.

### The verification, and what each outcome means

```bash
python scripts/probe_mbo_load.py --seconds 120
```

- `mbo_count` climbing off 0 and `rithmic.mbo.*` subjects appearing: §17 confirmed, the account has
  DepthByOrder, and the entitlement question is closed without contacting Rithmic. The §15 estimates
  then apply and BENCH 0 should be re-run during RTH (13:30-20:00Z) for real ES peak rates and true
  book depth, since the overnight sample cannot size the renderer.
- `mbo_count` still 0 with `rithmic.dbo_subscription_ok` and `rp_code: "0"` again: our side is now
  demonstrably clean, the request matches the shape that worked on this account in March 2026, and
  the email to Rithmic can be sent without the "you sent depth_price = 0" answer. Quote the ACK and
  the zero count.

Either way the next action is decided by one 120-second measurement.

---

## 20. BENCH 1: the book reconstructs, and the heatmap is viable (2026-08-10 05:40Z)

BENCH 0 proved template 160 arrives and how fast. It did not prove the messages are *sufficient* to
maintain a book, which is the only property the heatmap actually needs. `scripts/probe_mbo_book.py`
builds the book from the live stream and measures it. Session state at capture: Globex open, Asian
session, RTH still ~8h out, so every rate here is a floor.

### Finding 1: reconstruction works, with no missing fields anywhere

```
-- field completeness on NEW (all three are required) --
  ESU6     missing id=0 price=0 size=0  [OK]
  GCZ6     missing id=0 price=0 size=0  [OK]
  NQU6     missing id=0 price=0 size=0  [OK]
```

Every NEW carried an order id, a price and a size, across roughly 11,000 applied updates. The
inferred tick came out at 0.25 for ES and NQ and 0.10 for GC, which are the correct contract ticks
and independently validate that the price field is being decoded correctly rather than merely being
present.

### Finding 2: depth is real, and §16's MBP problem is dissolved rather than solved

```
-- near-market depth (the part that actually gets rendered) --
symbol       best bid   best ask  bid<=20t  ask<=20t  bid<=50t  ask<=50t
ESU6          7789.00    7789.25        11        12        16        14
GCZ6          4401.90    4402.20        20        19        30        28
NQU6         29904.75   29905.75        16        20        30        30
```

Full-book totals ran 30 to 90 distinct price levels per side, spanning 594 to 1910 ticks. The book
is dense near the inside and sparse far out, which is exactly the shape a heatmap renders: 11 to 20
levels per side inside 20 ticks, 14 to 30 inside 50.

Set against MBP's 1 level per side, this closes the largest risk in §16. It is worth being precise
about how it closed: MBP is still truncated to 1 level and nothing fixed that. It stopped mattering,
because MBO carries every individual order and the book is derived rather than delivered.

### Finding 3: the book converges from cold with no snapshot

Joining mid-session starts with an empty book, so early DELETEs and CHANGEs reference orders we
never saw. That rate decays as resting orders reveal themselves through their own updates:

```
  GCZ6     18% 10% 7% 3% 0% 0% 0% 0% 0% 0% 0% 0%     (per 10s bucket)
  NQU6      8%  3% 0% 2% 5% 0% 3% 0% 7% 7% 1% 1%
  ESU6     23%  7% 15% 13% 14% 0% 6% 0% 13% 17% 1% 0%
```

GC converges to 0% by ~40s and holds it. NQ settles into low single digits. ES stays noisy, which is
consistent with it being the thinnest of the three overnight rather than with anything structural;
it should be re-checked during RTH. **Warm-up is bounded at roughly 30 to 60 seconds**, so no
snapshot mechanism is required for a first version. One would still be worth having later, purely to
shorten warm-up.

### Finding 4: the sequence gaps are almost certainly not our data

Raw counts look alarming. GC skipped 24,309 sequence numbers in 120 seconds while applying 4,172
updates. Read naively that says we are losing most of the feed, which would sink the whole project.
It is very probably wrong, on three independent grounds.

```
-- sequence delta distribution --
symbol           0       1       2       3     4-5    6-10   11-50     51+
ESU6          2.7%   82.3%    9.7%    3.0%    1.9%    0.4%    0.0%    0.0%
GCZ6          1.2%   26.5%   13.2%   11.4%   13.5%   18.0%   15.1%    1.1%
NQU6          3.7%   30.9%   17.6%   11.3%   13.5%   14.0%    8.9%    0.3%
```

1. **The shape is wrong for loss.** Dropping bursts produces mostly delta 1 with a heavy tail of
   large jumps. GC and NQ instead show a smooth spread across 2 through 50 with almost nothing above
   51 (1.1% and 0.3%). That is the signature of a counter incremented by traffic we never subscribed
   to, not of us missing our own.
2. **The convergence control refutes loss directly, and this is the strongest of the three.** GC
   reaches 0% unknown-order references and *stays* at 0% for eight consecutive buckets, during the
   same window in which it "skipped" 24,309 sequence numbers. A book cannot be maintained with zero
   unknown references while most of its updates are missing. The two observations are incompatible,
   and the convergence one is measured against the book itself.
3. **Our own funnel dropped nothing.** `nats_dropped_ticks = 0` and queue depth peaked at 0 of
   10,000, so whatever the gaps are, they are not our backpressure.

ES being 82.3% contiguous while GC and NQ are not is unexplained and is the loose end. It is the
reason this is stated as a strong inference rather than a settled fact.

**[assumption, load-bearing] `sequence_number` is scoped more broadly than our subscription.** It
comes straight off the DepthByOrder frame (`MessageRouter.cs:335`, Rithmic's
`MNM_SEQUENCE_NUMBER`). Confirm it with Rithmic before any gap-detection or recovery logic is built
on it, because a gap detector wired to a shared counter would fire constantly and force pointless
book rebuilds. This is now the cheapest question to ask them, and it is worth asking since we no
longer need to ask about entitlement at all.

### What this changes

The heatmap is **viable on the data we already have**. Every structural precondition is met: order
ids, prices, sizes, a lifecycle, real depth, and bounded warm-up. What remains open is throughput
sizing, which needs the RTH re-run, and the sequence-scope question above.

---

## 21. Session continuity: the fork is merged, this is the main line (2026-08-11 13:35Z)

This study was worked in two Claude sessions that carried the **identical** name, "Research GPU
heatmap implementation for order book". That is not a coincidence and it will happen again: the
title is generated once and inherited by any continuation, so a session and its child are
indistinguishable in the resume list. Recording the split here because it caused a real error.

| | session `9b6f97bf` | session `ae736b5a` |
|---|---|---|
| role | original, and **the main line from now on** | continuation, now dormant |
| covered | §1-§18, brief through the staged fix | §19-§20, deploy through BENCH 1 |
| active | 2026-08-09 19:26 to 2026-08-10 04:29, resumed 08-11 | 2026-08-10 04:19 to 08:52 |

`9b6f97bf` compacted at 04:19 on 08-10; `ae736b5a` was created from that compaction 33 seconds
later and ran ahead. When `9b6f97bf` was resumed on 08-11 it still believed the deploy was pending
and re-issued an instruction the operator had already carried out a day earlier. **The failure mode
to remember: a resumed session is not stale in any way it can detect from the inside.** Its context
is internally consistent and simply predates reality. Verify live state against the system before
acting on any resumed plan, exactly as §18's own commands did.

### Verified state, re-checked against the repo on 2026-08-11 rather than taken from the transcript

- Bridge running the fixed image, created `2026-08-10T04:27:14Z`, restarted 08-11 12:39:49Z and
  resubscribing DepthByOrder for GCZ6, NQU6 and ESU6 at 12:39:56Z.
- `grep DepthPrice services/rithmic-bridge/src/Rithmic/SubscriptionManager.cs` returns nothing.
- Four commits present on `main`, no longer contiguous because the other working-tree session
  committed in between: `e3ed9a0` BENCH 0 probe, `1c08ca4` the fix, `3ab7d30` the lessons entry,
  `b66e758` BENCH 1 probe.
- Both probes are tracked in git. Only the study itself is not.

### Outstanding, in priority order

1. **Throughput sizing at RTH.** The only thing blocking the renderer budget. Every rate in §16,
   §19 and §20 is an overnight floor and must not be used to size anything. Capture started
   2026-08-11 13:35Z, five minutes into the open.
2. **ES convergence re-check** in a thick session. Overnight it was too thin to read, so whether it
   settles is still unknown; if it does not settle in a busy tape that is structural and changes the
   warm-up story from "bounded at 30-60s" to "needs a snapshot mechanism".
3. **The `MNM_SEQUENCE_NUMBER` scope question** for Rithmic. The only remaining reason to contact
   them, and it is not about entitlement. Do not build gap detection on that counter until it is
   answered: if it is scoped more broadly than our subscription, a detector would fire constantly and
   trigger pointless book rebuilds.

### One unmitigated risk, deliberately not acted on

**This file is untracked and always has been.** `.gitignore:77` ignores `docs/*` wholesale, so all
21 sections, the three palettes, the effort model and every benchmark exist only in the working
tree. Tracking it needs one line, `!docs/heatmap-feasibility.md`. That has not been added because
`.gitignore` currently carries **uncommitted modifications belonging to the concurrent session**, so
staging it would sweep their work into a heatmap commit. This is an operator decision, not an
autonomous one. Until it is taken, the study is one `git clean` away from gone.

---

## 22. RTH re-measurement overturns §16 and §20 (2026-08-11 13:35Z)

Both earlier benchmark sections were run on overnight tape. Re-running them at the RTH open
contradicts two of their conclusions. Recorded here in full rather than edited into §16 and §20 in
place, so that the reversal itself stays visible; a study that quietly rewrites its own findings
loses the record of how confident it was and why.

**BENCH 0, 601s across the 13:35Z open** (`python scripts/probe_mbo_load.py --seconds 600`):

```
stream:symbol       total   mean/s   p95/s   max/s     KB/s
mbo:NQU6           202075    340.8     639    1040     30.2
mbp:NQU6           237551    400.6     756    1275     32.8
bbo:NQU6           109433    184.2     355     539     13.3
mbp:ESU6            85226    144.0     271     840     11.8
mbo:ESU6            77117    130.3     247     788     11.5
mbo:GCZ6            17562     31.5     102     229      2.7
aggregate ~1,410 msg/s, ~115 KB/s
nats_dropped_ticks 0, nats_publish_errors 0, queue peak 487 / 10000
289,337 DepthByOrder frames -> 295,073 NATS publishes (mean batch 1.0)
```

*measured.* The transport is comfortable at the open. Peak aggregate is roughly an order of
magnitude below the bounded channel's capacity, and nothing dropped. §7's ranking of bottlenecks
stands: the transport is not one.

### 22.1 §16 was wrong about MBP depth, and it was a thin-tape artefact

§16 recorded "1 level per side" and treated truncation as an open question. At RTH the same probe
reads **ES 921, GC 734, NQ 1557 levels per side**. Rithmic delivers the full book, not a top-N
slice. *confirmed.* §16's open question is closed: no depth request tuning is needed, and the
renderer must be sized for a book of order 10^3 levels per side rather than 10^1.

The lesson is the same one already in `tasks/lessons.md` from this session: a measurement taken
outside RTH is a measurement of an empty market, and its shape does not survive the open.

### 22.2 §20 was wrong that v1 needs no snapshot mechanism

The `update_type` histogram over the same window:

```
{3: 6, 4: 53409, 5: 3886, 6: 53409, 7: 237967}
 1=CLEAR 2=NO_BOOK 3=SNAPSHOT_IMAGE 4=BEGIN 5=MIDDLE 6=END 7=SOLO
```

`SNAPSHOT_IMAGE` appears exactly 6 times against a reconnect delta of 2, over 3 products. Two
reconnects times three products is six. *confirmed:* Rithmic sends a full-depth snapshot on every
subscribe and every resubscribe.

§20 concluded that the book converges from the incremental stream within 30 to 60 seconds and that
v1 could therefore skip snapshot handling. That conclusion is withdrawn. A snapshot arrives whether
or not we want one, and ignoring it is not neutral: it is the one message that can correct an
accumulated error, and dropping it guarantees the error persists. **Consume the snapshot from day
one.** This is now a design requirement, not an optimisation.

### 22.3 The crossed books were the probe's defect, not the exchange's

BENCH 1 reported all three books crossed, which is impossible in reality:

```
ES  bid 7780.00 > ask 7776.25
GC  bid 4457.70 > ask 4449.90
NQ  bid 29737.00 > ask 29693.50
```

Root cause, read from the probe rather than inferred: `scripts/probe_mbo_book.py` has no CLEAR
handling, does not consume `SNAPSHOT_IMAGE`, and never resets on reconnect. It accumulates from the
first message it ever sees, forever. Three reconnects inside the 605s window stranded orders whose
DELETE messages arrived on a connection the probe was no longer reading. Those orders sit in the
book permanently and poison both sides.

*confirmed.* This is a defect in the benchmark script, not in production and not in the exchange
feed. Nothing in the product reconstructs an MBO book yet, so there is nothing live to fix.

Two consequences worth carrying forward. First, the earlier reading of the ES 281,639-tick span as
"a junk far-limit order, clamp the axis" was wrong, and clamping would have hidden a reconstruction
bug rather than fixed a display problem. Axis clamping is still worth doing, but as a display
decision only, never as a correctness measure. Second, §20's convergence figures were measured on
this same unreset book, so **the ES non-convergence it reported (11% 2% 2% 2% 14% 7% 1% 3% 1% 0%
19% 4%) is not evidence about the feed.** It is evidence about a probe that never resyncs. The
convergence question is reopened and must be re-measured against a probe that consumes snapshots.

### 22.4 What still holds from §20

Sequence contiguity, unaffected by the book-state defect because it is read off the message stream
directly: `delta == 1` on **ES 82.2%**, GC 27.2%, NQ 28.7%. ES being contiguous means its gaps are
real losses rather than a shared counter; GC and NQ at under 30% is consistent with
`MNM_SEQUENCE_NUMBER` being scoped more broadly than our subscription. That question is still the
only reason to contact Rithmic, and gap detection must not be built on this counter until it is
answered. Field completeness was clean on all three products.

---

## 23. BENCH 2: the feed is running about three minutes behind real time (2026-08-11 14:07Z)

This section exists because of a question that was supposed to be a small one. §22's reconnect
counter raised two hypotheses for the RTH heartbeat timeouts, and they demanded opposite fixes:

- **H1** our read loop is genuinely ~100s behind, so the heartbeat response is stuck behind a
  backlog and the whole tick stream is stale by the same amount.
- **H2** the tick stream is current and only the heartbeat reply is late.

Under H2 the fix is to reset the liveness timer on any received frame. Under H1 that same fix is
harmful: it removes the reconnect, which is the only symptom exposing the staleness, and leaves the
product reading a book minutes old with no alarm. So the two had to be separated before either was
applied.

`scripts/probe_feed_latency.py` measures `lag = wall_clock_at_consumer - (Ssboe + Usecs / 1e6)` per
tick. The bridge populates `Ssboe` from Rithmic's own timestamp on every message type
(`MessageRouter.cs:215, 241, 283, 344`), so the field is available without touching the bridge.

### 23.1 The result

*measured.* Lag is not ~100s. It is larger, and it grows:

```
14:06:13Z   132.0s      (60s capture, lag rising ~1.0s per second of wall clock)
14:07:33Z   190.9s      (12s capture, all four types, all three symbols)
```

The raw dump is the clearer statement. Over 11.8 seconds of wall clock the feed advanced **3
seconds of market time**, with only 4 distinct `ssboe` values across 1,552 NQ MBO messages:

```
rithmic.mbo:NQU6   n=1552  uniq_ssboe=4  span=3s  wall=11.8s  lag_last=190.9s
rithmic.mbp:ESU6   n=547   uniq_ssboe=4  span=3s  wall=11.8s  lag_last=190.9s
rithmic.trade:GCZ6 n=17    uniq_ssboe=3  span=2s  wall=7.5s   lag_last=189.4s
```

The feed is delivering roughly a quarter of real time and falling further behind at about 0.75
seconds per second. Every stream and every symbol carries the same lag to within 1.5 seconds, which
places the cause upstream of the per-symbol split, on the single shared connection.

### 23.2 What it is not

Each of these was checked rather than assumed, because the obvious readings are all wrong.

- **Not a clock artefact.** Host UTC read 1786457224 (14:07:04Z) against a container clock of
  1786457253 (14:07:33Z) 29 seconds later. The two agree. The probe also reports the global minimum
  lag over a run as an explicit skew floor, and only lag *changes* are interpreted.
- **Not a units error.** `ssboe` 1786457062 is 14:04:22Z on the same epoch as the host clock, so the
  162-second gap is a real delay in the same units, not a scale mistake.
- **Not the bridge being compute-bound.** `docker stats` reads 13.24% CPU and 96 MB on
  `booksmart-rithmic-bridge-1`, with `NanoCpus=0` and no cpuset, on an 8-core host.
- **Not the bridge's internal funnel.** BENCH 0 measured the bounded channel peaking at 487 of
  10,000 with `nats_dropped_ticks 0` and `nats_publish_errors 0`. A blocked reader would pin it at
  capacity.
- **Not a backlog in our socket.** `/proc/net/tcp6` inside the bridge shows `tx_queue=0 rx_queue=0`
  on all four established sockets, including both Rithmic connections on port 443. We have read
  everything the network has delivered to us.

*confirmed.* The backlog is not on our side. The bridge is keeping up with everything that arrives;
what arrives is already about three minutes old.

### 23.3 The arithmetic forces a sawtooth, and it inverts the pending fix

The bridge started at 12:39:49Z. At 14:07 that is 87 minutes of uptime. If lag accrued at the
observed 0.75s per second for the whole time, the feed would now be about 65 minutes behind, not
three. So something resets it periodically, and the only candidate present is the reconnect.

*hypothesis, under test.* Lag climbs at roughly 0.75s/s until it reaches the 150s heartbeat timeout
in `HeartbeatManager.ProactiveHeartbeatLoop`, the connection drops, the backlog is discarded, the
resubscribe brings a fresh `SNAPSHOT_IMAGE`, and lag returns to near zero. The cycle repeats. The
predicted period is 150 / 0.75 ~ 200 seconds, or about 17 reconnects per hour; §22 measured 11 per
hour in RTH and about 1 per hour outside it, which is the right order and the right direction.

If that holds, then **the heartbeat timeout is not a false alarm. It is the only mechanism currently
stopping the feed from falling arbitrarily far behind**, and the recommendation to reset the
liveness timer on any received frame is not merely unhelpful, it is the single most damaging change
available: it would remove the recovery and let lag grow without bound, silently. That
recommendation is withdrawn pending the result.

BENCH 2 is running a 30-minute capture correlating per-second lag against the reconnect counter on
`rithmic.status`, printing the 180 seconds of lag before each reconnect. A sawtooth confirms it. A
flat line through a reconnect refutes it and revives H2.

### 23.4 What this means for the heatmap

Three things, all of which change the design rather than the schedule.

1. **Feed age is a first-class rendered quantity.** A heatmap is a picture of the book *now*. If the
   data is three minutes old the picture is a confident, detailed lie, and nothing on screen says
   so. The renderer must display lag derived from `Ssboe` and degrade visibly past a threshold. This
   is not a nice-to-have; it is the difference between a tool and a hazard.
2. **§22.2's snapshot requirement gets stronger.** If reconnects are this frequent by design, the
   book is being rebuilt every few minutes in normal operation. Snapshot consumption is the hot
   path, not the recovery path.
3. **The §20 convergence numbers are unusable for a second reason.** They were measured across a
   window containing three of these resets, on a probe that did not reset with them.

### 23.5 The control still outstanding

Every measurement here is internal: it compares a Rithmic timestamp against our clock. It does not
independently establish that the *market* has moved on. The honest statement of what is confirmed is
"the timestamps on the data reaching us are three minutes behind our clock, and the gap is growing".
Distinguishing "Rithmic stamps late" from "Rithmic sends late" needs one external price check
against any independent quote for GC or ES at a known wall-clock instant. Until that is run, treat
the staleness as strongly evidenced rather than proven.

### 23.6 Blast radius beyond this study

This is a research probe that has surfaced something outside its own scope, so it is recorded here
and reported rather than acted on. The bridge feeds all three live products. If the tick stream is
minutes stale during RTH, then every specialist, signal and brief built on it is reasoning about a
market state that has already moved, and nothing in the product currently compares `Ssboe` against
wall clock to notice. `BridgeMetrics.LastTradeSsboe` is already published on `rithmic.status`
(`NatsPublisher.cs:139`), so the monitoring gap is one comparison wide, not a new pipeline.

### 23.7 This is not a regression from the MBO fix, and that was checked

The MBO subscription went live when this container was created at 2026-08-10T09:00:28Z, and the
heartbeat problems begin at 2026-08-10T10. An hour apart is close enough to be suspicious, and the
MBO firehose is roughly half of all message volume, so the obvious worry is that enabling it is what
broke the feed. It is not, and the control is already in the repo:

- `docs/work-inventory.md:978` and D110 both record the **2026-07-20/21/22 soak: ES 68% / NQ 71% /
  GC 74% tick-feed uptime, 299 reconnects.** That is three weeks before MBO existed on this account,
  at a reconnect rate of the same order as today's.
- D110 concluded from an independent direction, the SVI warm-up failure classes, that **"the deploy
  does not unlock M1; feed stability does"**, and identified `warmup` (the tracker resetting because
  the feed keeps dropping) as 94.4% of all degradations.

*confirmed.* The condition predates MBO. What is new here is not the problem but its mechanism:
prior work measured reconnects and uptime percentages, and none of it measured how old the data
actually was between reconnects. That number is what §23.1 adds.

Hourly count of `rithmic.heartbeat_slow` plus `rithmic.heartbeat_timeout` from the bridge log, which
shows the load correlation plainly:

```
08-10T10..T19   12 30 20 23 20 20 28 27 22 28     (active hours)
08-10T20..08-11T05   8 . 1 . 3 . 1 1 . 6          (overnight)
08-11T06..T13    8 13 22 9 7 14 18 30             (back into active hours)
```

Totals since 08-10T09: 1,403 healthy heartbeats, 293 slow, 111 timeouts, 120 connection loops
started. It degrades with volume and recovers overnight, which is consistent with a queue that
builds under load and drains when the tape thins.

### 23.8 Two facts for the operator that I cannot resolve alone

**The gateway is `rprotocol-nyc.rithmic.com` and the system reports as `"Rithmic Paper Trading"`.**
Whether that is intended for a data-only account is an operator question, not an inference I should
make. It matters here because a paper-trading environment carries no obligation to deliver market
data at production quality or latency, so if this feed is expected to be production-grade, the
system name is the first thing to check. If it is deliberate, then the lag measured in §23.1 may
simply be what this environment provides, which would change the heatmap's viability question from
"can we render it" to "is this data worth rendering".

**A second, independent lag already exists downstream and compounds with this one.** D146 measured
the ES indicator queue at p99 50,000 events against an arrival rate of 138/s, which is a six-minute
backlog, and concluded it fills "because the consumer **stops draining**", not because it is
marginally slow. That is inside the product containers, after NATS, and it is separate from the
bridge-side lag measured here. A signal built at the end of both paths is reading a market state
that is old twice over. Neither measurement was aware of the other.

Related and worth not repeating: D134 (2026-07-29) **retracted** the "single gateway, no failover"
attribution for the soak outages, on the grounds that "rotation is armed and host changes do occur;
the connect failures are local socket errors, which rotating hosts cannot fix." So the tempting
explanation for §23 is already refuted, and the `rx_queue=0` reading in §23.2 does not sit
comfortably with a purely local socket fault either. The cause is still open.

---

## 24. Correction to §22.2: the MBO stream has no snapshot (2026-08-11 14:45Z)

§22.2 concluded "consume the snapshot from day one" and called it a design requirement. That
conclusion is right about MBP and **not available for MBO**, which is the stream a per-order heatmap
is actually built on. The distinction was lost because both streams have a field the bridge maps to
a byte and both were being read as if they were the same enum.

Read from the generated descriptor rather than inferred:

```
DepthByOrder.Types.UpdateType   NEW = 1, CHANGE = 2, DELETE = 3        (template 160, MBO)
OrderBook update_type           1=CLEAR 2=NO_BOOK 3=SNAPSHOT_IMAGE
                                4=BEGIN 5=MIDDLE 6=END 7=SOLO          (template 156, MBP)
```

*confirmed.* The MBO stream carries three values and none of them is a snapshot, a clear, or a
begin/end marker. `MessageRouter.cs:347` maps `MboAction = (byte)dbo.UpdateType[i]` directly, which
is why BENCH 0's MBO action histogram is `{1: 122551, 2: 51869, 3: 122334}` and never shows a 4
through 7. The six `SNAPSHOT_IMAGE` messages counted in §22.2 were all MBP.

So the requirement as written cannot be implemented. A per-order book has nothing to resync from,
and §22.3's fix for the crossed books ("the fix is snapshot resync") does not exist on this stream.

### 24.1 What this leaves, and why it decides the heatmap

Two possibilities remain, and they are not close in consequence.

1. **Rithmic re-sends the resting book as a burst of NEW messages on resubscribe.** This is the
   normal DepthByOrder convention and would be the missing snapshot in all but name. The book then
   recovers after every reconnect and an MBO heatmap is viable.
2. **Rithmic sends only what happens after you subscribe.** Then the resting book is never
   transmitted, the reconstruction is permanently partial, and it degrades with every reconnect. At
   the 11 to 17 reconnects per hour measured in §22 and §23, an MBO heatmap could never be made
   correct on this feed, whatever the renderer does.

Nothing in the study so far distinguishes them, and BENCH 1's convergence numbers cannot, because
§22.3 established they were measured on a book that never reset.

`scripts/probe_mbo_resync.py` (BENCH 3) is running to settle it. It measures the **orphan rate**:
the share of DELETE and CHANGE messages naming an order id we never saw a NEW for. This is the
honest convergence metric because it asks the book the question the renderer will ask it. A
converged book knows about the orders the exchange is removing. BENCH 1's percentage was a
book-size delta, which drifts towards zero whenever arrivals and departures balance, whether the
book is right or not; that is a second reason its numbers said nothing.

The read is unambiguous in both directions. Orphan share falling towards zero with age since reset
means possibility 1 and a bounded warm-up. Orphan share flat and non-zero means possibility 2 and a
heatmap that cannot be made correct. A large NEW burst in the first seconds after a break is
possibility 1 caught directly.

### 24.2 A detector detail that §23 forces

BENCH 3 resets its book on a forward jump in `Ssboe`, not on the `reconnects` counter from
`rithmic.status`. The counter is generated live by the bridge while the tick stream runs about three
minutes behind it (§23.1), so the status signal arrives long before the corresponding break reaches
us in the data. Resetting on it would rebuild the book at the wrong moment and manufacture exactly
the orphans the probe is trying to count. Both detectors are recorded so the offset between them is
itself measurable, which is a free check on §23.

---

## 25. BENCH 2 result: the sawtooth is confirmed, and it inverts the fix (2026-08-11 14:40Z)

§23.3 predicted that lag climbs until the heartbeat timeout fires, the reconnect discards the
backlog, and the cycle repeats. The run was killed at 1,320 of 1,800 seconds by a Docker engine
wedge, which was enough.

```
[ 119s] p50=140.5s  p95=182.7s  max=187.7s   reconnects=0     climbing
[ 239s] p50=220.4s  p95=264.8s  max=268.4s   reconnects=0     climbing
        !! reconnect 11 @ 14:13:45Z, 12 @ 14:13:50Z
[ 359s] p50= 35.6s  p95= 83.1s  max= 89.7s                    COLLAPSED
[ 479s] p50=141.7s  p95=176.4s  max=182.6s                    climbing
        !! reconnect 13 @ 14:18:15Z
[ 599s] p50= 50.8s  p95=191.7s  max=194.1s                    COLLAPSED
[ 719s] p50=117.4s  p95=160.9s  max=164.5s                    climbing
        !! reconnect 14 @ 14:23:25Z
[ 839s] p50=188.1s  p95=224.0s  max=228.2s
[ 959s] p50= 61.2s  p95=111.1s  max=117.4s                    COLLAPSED
[1079s] p50=174.4s  p95=209.2s  max=212.7s                    climbing
        !! reconnect 15 @ 14:29:06Z
[1199s] p50=224.6s  p95=258.0s  max=261.2s
[1319s] p50= 68.5s  p95=105.0s  max=109.0s                    COLLAPSED
```

*confirmed.* Five reconnects in 1,320s is 13.6 per hour, inside the 11 to 17 predicted in §23.3.
Every one is followed by a collapse in lag and then a fresh climb. **H1 holds and H2 is refuted.**

Two things the prediction got wrong, both worth keeping.

**Lag never returns to zero.** The post-reconnect floor is 35 to 68 seconds, not the near-zero the
model assumed. So a freshly reconnected feed is already about a minute behind, and the reconnect
recovers most of the backlog but not all of it. Whatever produces the residual is not explained.

**The peak exceeds the 150s heartbeat timeout, reaching 220 to 270s.** That is not a contradiction:
the timeout is armed by heartbeat round-trip time, not by data lag, and the two are related but not
equal. It does mean the data can be four minutes stale while the connection is still considered
healthy.

### 25.1 The item 1 recommendation is formally withdrawn and reversed

The original recommendation was to reset the liveness timer on any received frame rather than only
on template 19. On this evidence that change would remove the only mechanism currently recovering
the feed, and lag would grow without bound instead of sawtoothing. **The reconnect is load-bearing.**

This is the second time in this investigation that the obvious fix was the harmful one, and both
times the thing that caught it was a measurement rather than a review. Recorded plainly because it
is the argument for council 1 attacking evidence before council 2 attacks a plan built on it.

Nothing has been changed in `HeartbeatManager`. Per the project rule, this is surfaced rather than
patched, and the correct fix is not yet known because the cause of the accumulation is still open.

### 25.2 The cause of the accumulation is still open, and one hypothesis died

*refuted.* Throughput is not capped. If a bandwidth or rate limit were holding us at ~115 KB/s, the
per-second aggregate would sit pinned; instead max/p50 is 3.72 over the RTH window and 4.01 over the
longer session window, with only 0.17% and 0.11% of seconds within 10% of the maximum, and hourly
means of 1,363 and 826 msg/s. A stream that bursts to four times its median is not throttled.

That refutation points somewhere useful. If lag grows at 0.75s/s we are consuming market time at
roughly a quarter of real time, so our received message rate in the lagging state should be about a
quarter of the true rate, and the post-reconnect catch-up should run at several times the median.
**The measured burst ratio of 3.7 to 4.0 is exactly that shape.** The next measurement is therefore
already available rather than needing a new probe: BENCH 2 now writes per-second per-stream counts
alongside reconnect markers, so message rate immediately after a reconnect can be compared against
the steady-lagging rate directly. If the ratio is ~4, the picture is a connection that degrades from
full rate to quarter rate over its life and is restored by reconnecting, which is a very different
defect from a queue.

### 25.3 Operational note: the probes lost a window, and that is fixed

The Docker engine wedged at about 14:39Z with a `500 Internal Server Error` on the named pipe, and
the whole stack restarted. Both probes accumulated their results in memory and wrote their JSONL
only after drain, so the killed BENCH 3 lost everything and BENCH 2 survived only through its
stdout. Both now append per-second records as the run proceeds and flush explicitly, and
discontinuities are written the moment they are detected. Counters in BENCH 3 are cumulative, so a
truncated file is still a complete answer up to its final row. `wsl --shutdown` was not run: it is
the manual recovery and it takes the live stack down, which is an operator decision.

---

## 26. BENCH 2 + BENCH 3: the backlog is discarded, and about 70% of the tape never arrives (2026-08-11 15:05Z)

§25.2 proposed that the connection degrades from full rate to quarter rate over its life and that
the post-reconnect burst is a catch-up. Both halves are wrong, and the truth is worse.

**Delivery rate does not vary with lag.** Mean messages per second, bucketed by the lag at which
they arrived, over 592 seconds:

```
lag band     seconds   mean msg/s
0-30s            111          887
30-60s           132         1019
60-90s            96          997
90-120s           78         1008
120-150s          76          801
150-180s          91          982
180-210s           7          903
```

*refuted.* There is no degradation with lag and no rate deficit that develops over the connection's
life. We receive a flat ~900 to 1,000 msg/s whether we are 10 seconds behind or 200.

**There is no catch-up at a reconnect.** Post/pre message-rate ratio across the two reconnects in
the window: **0.82** and **1.07**. If the backlog were being delivered after a reconnect, the rate
would spike; it does not move.

### 26.1 So the backlog is discarded, and the loss is measurable

If lag collapses by ~180s at a reconnect and no extra messages arrive, the only remaining
possibility is that the missing market time is skipped. BENCH 3 measures that directly, as a forward
jump in `Ssboe` on the MBO stream:

```
{"t": 1786459776, "data_break": "ESU6", "gap": 182.14, "orders_discarded":  770}
{"t": 1786459776, "data_break": "NQU6", "gap": 182.12, "orders_discarded":  733}
{"t": 1786459776, "data_break": "GCZ6", "gap": 182.42, "orders_discarded":  112}
{"t": 1786460040, "data_break": "ESU6", "gap": 187.26, "orders_discarded": 1024}
{"t": 1786460040, "data_break": "NQU6", "gap": 187.26, "orders_discarded":  522}
{"t": 1786460042, "data_break": "GCZ6", "gap": 187.35, "orders_discarded":  134}
```

*confirmed.* All three products jump by the same amount at the same instant, which places it on the
shared connection rather than in any per-symbol path.

The arithmetic, from two independent directions that agree:

```
cycle length (break to break)        1786460040 - 1786459776 = 264s wall
market time skipped at the break                       187.3s
market time actually delivered            264 - 187.3 =  76.7s   = 29.0%

cross-check from lag alone:
lag climbs from ~37s to ~220s over the cycle           +183s
market time consumed                      264 - 183   =   81s    = 30.7%
```

**Between 29% and 31% of the tape reaches us. Roughly 70% of all market data is never delivered and
never will be.** At the measured 13.6 reconnects per hour this is the steady state, not an incident.

**The obvious innocent reading is refuted by the same data.** A 182-second forward jump would be
explained entirely by the connection simply being *down* for 182 seconds, with nothing skipped and
nothing lost. It was not. BENCH 2's per-second buckets contain **592 populated seconds across a
597-second span**, so there is no hole anywhere in the window longer than about five seconds, and
data flowed continuously straight through both breaks. The connection was up and delivering the
whole time; what it was delivering was three-minute-old market state, and at the break the interval
it had not yet delivered was dropped rather than sent.

`orders_discarded` records what this costs the book directly: 770 then 1,024 resting ES orders
thrown away at a break, 733 then 522 on NQ.

### 26.2 Why the earlier throttle refutation was too hasty, and what is still open

§25.2 refuted a rate cap on the grounds that per-second aggregates burst to 3.7x their median. That
reasoning was wrong: a token-bucket limiter permits exactly that, short bursts against a constrained
long-run mean. The correct reading of the flat rate-versus-lag table above is that we are held near
a constant mean regardless of demand, which is what a rate limit looks like. **The refutation in
§25.2 is withdrawn; a rate limit is back on the table and is now the leading hypothesis.**

What remains genuinely open is where the limit lives. `rx_queue=0` on both Rithmic sockets, 13% CPU
and a 487/10,000 internal channel place it upstream of us, so the candidates are Rithmic's per
session sender or something in the network path. That is not resolvable from inside the bridge.

This is where the `"Rithmic Paper Trading"` system name in §23.8 stops being a curiosity. A demo or
paper environment delivering a rate-limited subset of the tape is an ordinary product tier, and it
would explain every measurement in this section without anything being broken at all.

### 26.3 A prediction from §24.2 that did not hold, recorded because it was wrong

§24.2 argued that the `rithmic.status` reconnect counter would fire about three minutes before the
corresponding break reached us in the data, and that resetting the book on the status signal would
therefore rebuild it at the wrong moment. Measured, the two detectors are **5 seconds apart**
(status at 1786459771, data break at 1786459776), not three minutes.

The reasoning was wrong in a specific and instructive way. The break is detected on the *arrival* of
the first post-reconnect message, and that message arrives immediately after the reconnect carrying
a fresh timestamp. The three-minute offset applies to the data that was in flight, not to the moment
the discontinuity becomes visible. The data-side detector is still the correct one to reset on, for
a different reason than the one given: it is the signal that the skip has actually happened.

### 26.4 What this does to the heatmap

It moves the question, exactly as §23.8 warned it might. A GPU heatmap renders the evolution of
resting liquidity through time. On a feed that delivers 29% of market time in ~77-second fragments
separated by ~183-second holes, the picture is not a lower-resolution version of the real book; it
is a sequence of unrelated three-minute-apart snapshots with continuous-looking interpolation
between them. Every visual property the design depends on, persistence of a resting level, a wall
building or pulling, absorption at a price, is a claim about continuity across exactly the intervals
that are missing.

**No renderer can fix this, and no amount of GPU work is the bottleneck.** The feasibility question
for the heatmap is now upstream of everything in §1 to §22: whether this account can obtain a feed
that delivers the tape. That is not an engineering decision and it is not mine to make.

Nothing has been changed. Per the project rule this is surfaced with its evidence rather than acted
on, and the action it implies is a conversation with Rithmic about the account tier, not a code fix.

---

## 27. The shortfall is measured and a 30 ms gateway is serving; the mechanism is still open (2026-08-11 15:30Z)

> **Heading corrected.** It read "Root cause found: the link is TCP-window-limited". §27.11 withdrew
> the window explanation as circular within this same section, and §29.8 shows its congestion-window
> replacement has no positive evidence either. The delivered-fraction *measurement* stands; the
> *mechanism* was never established, and the heading claimed it twice over.

Both probes survived a second Docker engine wedge (`unexpected EOF`, 16:39:45+02:00) with their
data intact, which is what the incremental-write change was for. BENCH 2 kept 1,407 of ~1,438
seconds; BENCH 3 kept 27 snapshots and 15 data-break rows. Everything below is from those files,
`docs/bench2-latency-2026-08-11.jsonl` and `docs/bench3-resync-2026-08-11.jsonl`.

### 27.1 The cycle is a metronome, and that is the tell

Five reconnects, at bridge uptimes of 541, 811, 1091, 1371 and 1642 seconds. The intervals are
**270, 280, 280 and 271 seconds**. Lag at each one, per-second maximum on a 10-second stride,
from 60 s before to 20 s after:

```
  #2 14:49:31Z   143.9  152.3  159.6  166.3  173.5  178.9 | 2.8   6.3  14.7
  #3 14:54:01Z   155.4  160.3  167.1  173.2  179.5  184.3 | 7.8  15.8  24.2
  #4 14:58:42Z   159.8  169.9  176.9  182.1  188.6  193.4 | 3.3  10.6  15.9
  #5 15:03:22Z   149.4  157.9  166.4  173.4  180.3  186.2 | 4.6  11.1  18.9
  #6 15:07:52Z   145.1  153.3  160.0  167.1  171.9  175.7 | 8.7  13.8  21.2
```

Monotone climb, then a drop to single digits. This **corrects the 35 to 68 s post-reconnect
residual reported in §25**: with the reset detected on the data side rather than the status
counter, the true post-reconnect lag is **2.8 to 8.7 s**. The reconnect does clear the backlog
essentially completely. It is the climb that is the problem, not the floor.

Lag over the whole run: min 0.0 s, p25 42.7 s, p50 86.4 s, p75 133.0 s, p95 175.7 s, max 193.4 s.
Clock-skew floor is **-0.058 s**, so the absolute numbers are trustworthy and not a skew artefact.

### 27.2 Delivery rate is flat across every lag band: there is no catch-up

| lag band | mean delivery | seconds observed |
|---|---:|---:|
| 0 to 30 s | 839.6 msg/s | 235 |
| 30 to 60 s | 860.3 msg/s | 273 |
| 60 to 90 s | 879.1 msg/s | 231 |
| 90 to 120 s | 905.5 msg/s | 214 |
| 120 to 150 s | 838.3 msg/s | 204 |
| 150 to 180 s | 815.0 msg/s | 206 |
| 180 to 210 s | 872.8 msg/s | 43 |

The consumer is **never** given data faster than about 860 msg/s, no matter how far behind it is.
A backlogged TCP connection that had spare capacity would drain at the link rate. This one does
not, at any depth of backlog. That is a hard ceiling, not a transient.

### 27.3 The delivered fraction: 30.8%, from the slope of six independent ramps

The full 1800 s run completed (six reconnects, uptimes 541, 811, 1091, 1371, 1642, 1937 s) and
supplies a sharper method than the two estimates first written here. Each reconnect is preceded by
170 s of lag samples on a 10 s stride. The slope of that ramp **is** the answer directly: if lag
grows by `s` seconds per second of wall clock, then market time is being consumed at `1 - s`.

| reconnect | lag start | lag end | slope | delivered |
|---|---:|---:|---:|---:|
| #2 14:49:31Z | 63.34 | 178.88 | 0.680 | 32.0% |
| #3 14:54:01Z | 62.21 | 184.25 | 0.718 | 28.2% |
| #4 14:58:42Z | 76.39 | 193.37 | 0.688 | 31.2% |
| #5 15:03:22Z | 69.60 | 186.23 | 0.686 | 31.4% |
| #6 15:07:52Z | 60.31 | 175.69 | 0.679 | 32.1% |
| #7 15:12:47Z | 91.09 | 210.67 | 0.703 | 29.7% |

**Mean 30.8%, range 28.2% to 32.1%**, over six independent ramps. Implied shortfall **3.25x**.

Every ramp is **linear**: the largest deviation from a straight-line fit is 5.2 to 11.0 s over a
115 to 122 s climb, so 4 to 9%. That linearity is itself evidence. A constant lag slope means a
constant delivery rate, which is what a hard ceiling produces; congestion collapse or variable
loss would bend the curve.

Two earlier routes, kept because they were derived independently and agree: lag accumulation over
a full cycle gave ~36%, and BENCH 3's data-break gaps (mean 188 s skipped against a 275 s cycle)
gave ~32%. BENCH 3's orphan curve also has a **maximum age-since-reset bucket of 87 s**, which is
the same delivered window seen by a different probe with a different metric.

**About 31% of the tape reaches us. Roughly two thirds never arrives.**

### 27.3.1 The lag is identical on all twelve streams, which rules out per-subscription throttling

Per-second worst lag, distributed over the full run:

| stream | p50 | p95 | p99 | max |
|---|---:|---:|---:|---:|
| bbo:ESU6 | 86.73 | 181.59 | 201.61 | 210.67 |
| bbo:GCZ6 | 86.51 | 183.32 | 203.15 | 210.52 |
| bbo:NQU6 | 86.61 | 181.59 | 201.61 | 210.67 |
| mbo:ESU6 | 86.61 | 181.59 | 201.61 | 210.66 |
| mbo:GCZ6 | 86.15 | 182.68 | 202.52 | 210.53 |
| mbo:NQU6 | 86.65 | 181.38 | 201.61 | 210.67 |
| mbp:ESU6 | 86.64 | 181.59 | 201.61 | 210.67 |
| mbp:GCZ6 | 86.38 | 182.45 | 202.52 | 210.60 |
| mbp:NQU6 | 86.66 | 181.59 | 201.61 | 210.67 |
| trade:ESU6 | 88.71 | 184.70 | 203.06 | 210.23 |
| trade:GCZ6 | 87.25 | 188.05 | 198.85 | 209.24 |
| trade:NQU6 | 87.77 | 182.08 | 201.95 | 210.66 |

Twelve streams, three products, four message types, and the p50 spans 86.15 to 88.71 s: a spread
of under 3%. The maxima agree to within 1.4 s out of 210. **Everything falls behind together, as
one unit.** That eliminates any per-symbol or per-subscription rate limit, and any explanation
that singles out the MBO stream for its volume. It is one shared socket, and it is the socket that
is the constraint. Only 18 ticks in 1800 s lacked `Ssboe`, so the sample is essentially complete.

### 27.4 The mechanism: window over round trip, and it lands exactly on the measured rate

Measured on the live bridge process:

* heartbeat RTT p50 = **231 ms** (1,404 healthy heartbeats; p90 944 ms, p99 4,448 ms)
* bridge RX = 27,375,750 bytes in 20 s = **1.37 MB/s**, 2,381 pkt/s
* implied TCP window ~ **316 KB** (window scaling is negotiated and working)

> **WITHDRAWN, see §27.11.** The paragraph below reasons in a circle: the 316 KB window was
> derived from the measured throughput and RTT, then used to explain that same throughput.
> `Recv-Q` was later measured at zero on every sample, which rules the receive window out
> entirely. The real limit is the congestion window on a 222 ms path at 0.0165% loss. The
> remedy does not change; the mechanism does.

A single TCP stream cannot exceed window / RTT. Here that is
**316 KB / 0.231 s = 1.37 MB/s**, which is the throughput actually measured, to the digit. The
connection is **window-limited**, which is the textbook signature and not something a server-side
rate limiter would land on by coincidence. This is what finally distinguishes the two candidates
left open in §26.2: it is our path, not an entitlement cap. It is also consistent with the
operator's correction that the account is paid with the full data suite.

Requirement: at 30.8% delivered (§27.3) the shortfall is **3.25x**, so about 4.5 MB/s
(~36 Mbit/s) is needed against the 1.37 MB/s available.

The p99 RTT of 4,448 ms against a p50 of 231 ms is a 19x inflation under load, which is the
bufferbloat signature and explains the rest: the heartbeat reply sits behind ~180 s of queued
market data, `HeartbeatManager`'s 150 s liveness timer fires, the bridge reconnects, the kernel
socket buffer is discarded, lag resets to ~5 s, and the cycle restarts. Every element of that
chain is now measured rather than inferred.

### 27.5 A 30 ms gateway is up and answering TLS

Every published Rithmic gateway, TCP connect time and TLS handshake, measured from this host:

| gateway | ip | tcp rtt | tls |
|---|---|---:|---|
| **`rprotocol-za`** (Cape Town) | 13.245.157.84 | **30 ms** | OK |
| `rprotocol-sg` | 13.212.238.177 | 143 ms | OK |
| `rprotocol-ie` | 63.34.162.229 | 189 ms | OK |
| `rprotocol-nyc` (**in use**) | 38.65.1.119 | 234 ms | OK |
| `rprotocol` (Chicago) | 184.105.22.231 | 234 ms | OK |
| `rprotocol-in` | 13.127.128.129 | 247 ms | OK |
| `rprotocol-au` | 13.236.52.92 | 338 ms | OK |
| `rprotocol-br` | 54.94.122.132 | 342 ms | OK |
| `rprotocol-de` | DNS FAIL | - | - |

The operator is in South Africa. Cape Town is **7.8x closer** in round-trip terms. With the same
window, the ceiling rises from 1.37 MB/s to roughly **10.7 MB/s**, against a measured need of
~4.5 MB/s. **7.8x available against 3.25x required** leaves 2.4x of headroom, which matters
because the estimate should not need to be exactly right in order to work.

### 27.6 The reliability caveat, which is not small

`docs/rithmic-gateway-incident-report-2026-07-27.md` records that this account **was** on Cape
Town and was moved off it. On 2026-07-27 it failed at the **TLS layer** (TCP 443 accepted, server
closed without a ServerHello), market data stopped at 16:59:18Z, and it was manually repointed to
NYC at 20:35Z: a **3 h 35 m 50 s** blackout, with eight shorter outages preceding it. Chicago
failed in the same window; nyc, ie, de and sg were healthy at that moment.

So the choice is not simply "closer is better". It is a **latency-for-reliability trade**, and the
2026-07-20/22 soak (ES 68% / NQ 71% / GC 74% uptime, 299 reconnects) was measured **while on Cape
Town**, so that gateway has a poor record here on both axes. Two things have to be said honestly
against the recommendation below:

1. The 32-36% delivery deficit has **never been measured on Cape Town**. It is possible, though on
   this evidence unlikely, that the sawtooth predates the NYC repoint. No lag probe existed before
   today, so there is no direct measurement either way.
2. A healthy TLS handshake today is **one sample**, and the 2026-07-27 failure was precisely a TLS
   failure. It says the gateway is serving now; it says nothing about next Tuesday.

`rprotocol-sg` at 143 ms and `rprotocol-ie` at 189 ms are the intermediate fallbacks if Cape Town
proves unstable again. Singapore alone would be a 1.6x improvement, which is short of the 3.0x
needed and therefore would reduce the sawtooth without removing it.

**Read §27.9 before weighing this section.** An ordered failover list already exists in the bridge
and already contains Cape Town, which turns the whole trade above from "accept a worse gateway" to
"reorder a list that already has an automatic fallback". It does not make the 2026-07-27 history
irrelevant, but it does mean a repeat costs a failover rather than a blackout.

### 27.7 BENCH 3 result: no snapshot, no resubscribe burst, permanently partial

NEW rate in the first 3 s after a reset, against the steady-state rate at age 20-30 s:

| symbol | first 3 s | age 20-30 s | ratio |
|---|---:|---:|---:|
| ESU6 | 364.0/s | 514.3/s | **0.71x** |
| GCZ6 | 69.3/s | 61.5/s | **1.13x** |
| NQU6 | 1002.0/s | 947.8/s | **1.06x** |

If Rithmic re-sent the resting book on resubscribe, the first seconds would carry a burst many
times steady state. They do not; ES is actually **slower**. **Rithmic does not re-send the resting
book.** §24.1 possibility 1 is refuted and possibility 2 is confirmed: an MBO book here has
nothing to resync from, and after every break the reconstruction is missing whatever was resting.

Orphan share (DELETE or CHANGE naming an order id never seen NEW) against age since reset:

| symbol | 0-2s | 2-5s | 5-10s | 10-20s | 20-40s | 40-60s | 60-90s |
|---|---:|---:|---:|---:|---:|---:|---:|
| ESU6 | 52% | 26% | 24% | 18% | 19% | 20% | 18% |
| GCZ6 | 72% | 73% | 65% | 55% | 52% | 43% | 37% |
| NQU6 | 35% | 24% | 16% | 10% | 10% | 9% | 7% |

Cumulative over the run: ES 20.15%, GC 46.25%, NQ 10.30%. Final books were uncrossed on all three
(ES 7775.25/7776.25, GC 4456.60/4456.90, NQ 29736.50/29737.25), confirming again that §20's
crossed books were BENCH 1's own defect.

Three readings, in order of how much they matter:

1. **GC is the worst case, and GC is the flagship product.** GC is the only one where CHANGE
   (9,867) exceeds NEW (6,871): its book is slow and persistent, so most of its activity touches
   orders that were resting before we started, which are exactly the orders we can never learn
   about. ES and NQ churn fast enough to heal themselves. **Reconstruction quality is inversely
   proportional to book persistence**, and the product we care most about has the most persistent
   book. Any plan that validates the heatmap on ES and infers GC will be wrong in the optimistic
   direction.
2. **The curve falls and then flattens**, on ES from 10 s onward and on NQ from about 20 s. NQ is
   still drifting down at 7%; ES is flat at 18-20%; GC is still falling steeply at 37% and has not
   reached its floor.
3. **The steady-state orphan rate is unmeasured, and cannot be measured on this connection.** No
   book was ever allowed to age past 98 s (the figure was 87 s until §29.9 corrected it from the
   partial run), because the reconnect always came first. Whether ES's
   18% plateau is a genuine floor or an artefact of resetting every ~90 s of exchange time is the
   single most important open question in the study, and **it cannot be answered until the
   connection stops breaking**.

### 27.8 What this does to the heatmap, and what it does to the plan

The two open threads have collapsed into one experiment. The bandwidth shortfall causes the
reconnects; the reconnects cap book age at 87 s; the 87 s cap is why the orphan floor is
unmeasurable. Repointing the gateway is therefore not merely a performance fix, it is **the
enabling measurement** for the last unanswered feasibility question. It should be done before
council 1, because council 1's remit is to attack the evidence and this is a known hole in it.

Nothing here changes the §14 recommendation on its own. It does change the risk register: the
heatmap was previously blocked on an unknown, and is now blocked on a specific, testable,
one-line configuration change with a quantified expected effect.

### 27.9 Surfaced, not applied (per the no-autonomous-fix rule)

The change is two keys in `.env.prod`, which is an operator action for two independent reasons: it
is the live trading path, and the file may not be opened by the file tools at all.

**The failover list already exists, and it changes this from a swap into a reorder.** Read live
off the container:

    RITHMIC_GATEWAY=rprotocol-nyc.rithmic.com
    RITHMIC_GATEWAYS=rprotocol-nyc.rithmic.com,rprotocol-za.rithmic.com

`RithmicConfig.cs:51-61` parses `RITHMIC_GATEWAYS` as an **ordered** failover list, and Cape Town
is already in it, sitting second. So the change is to move it to the front, not to adopt an
untried host. That is the direct answer to §27.6: if Cape Town fails at TLS again the way it did
on 2026-07-27, the bridge fails over to NYC **automatically**, instead of needing the 3 h 35 m
manual repoint that incident actually required. The reliability objection argues for reordering
the list, not against moving.

`NormalizeGateway` (`RithmicConfig.cs:138-143`) accepts either a bare hostname or a full URI, so
the bare form below matches the live convention.

    # inspect the current values without echoing the file
    grep -n "RITHMIC_GATEWAY" .env.prod | sed 's/=.*/=<redacted>/'

    # targeted in-place edits, two keys, no file contents echoed
    sed -i 's|^RITHMIC_GATEWAY=.*|RITHMIC_GATEWAY=rprotocol-za.rithmic.com|' .env.prod
    sed -i 's|^RITHMIC_GATEWAYS=.*|RITHMIC_GATEWAYS=rprotocol-za.rithmic.com,rprotocol-sg.rithmic.com,rprotocol-ie.rithmic.com,rprotocol-nyc.rithmic.com|' .env.prod

    # restart the bridge; the gateway is read at connect
    docker compose restart rithmic-bridge

The list is ordered by RTT ascending (§27.12). Singapore at 143 ms belongs **before** New York at
234 ms, not after it. Verify the result against `/proc/net/tcp6` rather than DNS (§27.11):

    docker exec booksmart-rithmic-bridge-1 sh -c 'awk "\$3 ~ /:01BB/ {print \$3}" /proc/net/tcp6'

Verification, which is the same probe that produced §27.1 and takes 10 minutes rather than 30
because the readout is unambiguous:

    docker run --rm --network booksmart_default -v "$PWD/scripts:/scripts:ro" \
      booksmart-booksmart python /scripts/probe_feed_latency.py \
        --url nats://nats:4222 --seconds 600 --out /scripts/bench2-za.jsonl

Pass condition: **lag stays flat in single-digit seconds and the reconnect count stays at zero for
the full 600 s.** Fail condition: the sawtooth is unchanged, which would refute §27.4 and send the
diagnosis back to a server-side cap. Either result is worth having; the failing one is worth more,
because it is the only remaining way to distinguish the two.

Rollback is the same `sed` with `rprotocol-nyc.rithmic.com` and a second `restart`, so the blast
radius is one container and about 30 seconds.

### 27.10 The orphans are CHANGEs, not DELETEs, and that is the heatmap's problem exactly

> **WITHDRAWN by §29.6.** The arithmetic below is correct and reproduces exactly. The inference
> does not survive: the probe never inserts an order on an unknown CHANGE
> (`scripts/probe_mbo_resync.py:114-118`), so `orphan_change` counts events while `orphan_delete`
> counts distinct orders. The asymmetry is guaranteed for any book with persistent orders, on a
> perfect feed. Do not use this section's touch-versus-depth reading.

BENCH 3 ran to completion (1799 s, six resets per symbol, 18 data breaks against 6 status
reconnects, so one break per symbol per reconnect). The cumulative orphan rates moved by less than
0.7 points on roughly double the sample (ES 20.15 to 20.37%, GC 46.25 to 46.36%, NQ 10.30 to
9.67%), so they are stable estimates rather than a short-window artefact.

Splitting the orphans by message type is what the earlier partial run could not do:

| symbol | DELETE orphan | CHANGE orphan | ratio | CHANGE/NEW |
|---|---:|---:|---:|---:|
| ESU6 | 4,775/66,342 = **7.2%** | 11,965/15,831 = **75.6%** | 10.5x | 0.24 |
| GCZ6 | 1,760/12,965 = **13.6%** | 12,574/17,955 = **70.0%** | 5.2x | 1.39 |
| NQU6 | 4,079/138,776 = **2.9%** | 15,237/60,957 = **25.0%** | 8.5x | 0.44 |

DELETE resolves 86 to 97% of the time. CHANGE resolves only 24 to 75% of the time. Between 71%
and 88% of all orphans are CHANGEs.

**The reading.** An order we see deleted is usually one we saw created: short-lived, aggressive,
near the touch, high churn, born and dead inside our delivered window. An order we see modified is
usually one we never saw created: long-resting, sitting in the depth, already on the book before
the window opened. So the reconstruction is not uniformly degraded. It is:

* **good at the touch**, where the book turns over fast enough to rebuild itself, and
* **bad in the depth**, where orders persist across the breaks that we cannot see across.

That is the worst possible shape for this project, because **a liquidity heatmap is a picture of
long-resting depth**. The part of the book that reconstructs cleanly is the part a heatmap does
not need; the part that reconstructs badly is the product. A naive check on best bid and best ask
would pass, which is exactly why §20's book-size delta looked fine and why BENCH 1 was misleading.

GC is again the extreme, and again it is the flagship: it is the only product where CHANGE exceeds
NEW (ratio 1.39), meaning its book is modified more often than it is added to, and 88% of its
orphans are CHANGEs. GC's depth is the most persistent, therefore the most invisible.

**Confound, stated because it bounds the claim.** The probe counts orphan *events*, not distinct
orphan order ids. One unknown long-resting order modified ten times contributes ten orphan
CHANGEs. The CHANGE column is therefore an **upper bound** on how much of the book is missing, and
the number that would tighten it is the count of distinct unseen ids, weighted by resting size.
That is a small change to `probe_mbo_resync.py` (a `set` of orphan ids alongside the counters).
**Make the code change now, run it later.** Re-running BENCH 3 on this connection would only
re-measure the broken state; the distinct-id count is worth having on a healthy link, where it
answers whether the residue is a bounded warm-up or a permanent hole.

**What it does not change.** The direction of the fix is unaffected. Every one of these orphans
traces back to a break, the breaks trace back to the bandwidth shortfall, and the shortfall has a
candidate remedy in §27.5. If the connection stops breaking, the depth stops being discarded, and
this entire section becomes a warm-up cost paid once at subscribe rather than every 275 seconds.

**Detector timing, closing §26.3.** Data-side breaks land within 1 to 2 s of the status-side
reconnect (14:54:00Z vs #3 at 14:54:01Z; 15:07:58Z vs #6 at 15:07:52Z). The prediction in §24.2
that the status counter would lead the data break by ~3 minutes was wrong, for the reason recorded
in §26.3: the break is detected on the *arrival* of the first post-reconnect message, not on the
market timestamp it carries.

### 27.11 CORRECTION to §27.4: it is not our window, it is congestion control on a long path

§27.4 concluded that the connection is receiver-window-limited, on the arithmetic
`316 KB / 0.231 s = 1.37 MB/s`. **That reasoning is circular and the conclusion is withdrawn.**
Any throughput `T` at any RTT `R` implies a "window" of `T x R`; deriving the window from the
throughput and then explaining the throughput by the window proves nothing. The claim needed a
measurement of the buffer, and it never had one.

The measurements that were missing, taken on the live bridge:

| measurement | value | what it eliminates |
|---|---|---|
| `Recv-Q` on both Rithmic sockets, 6 samples over 12 s | **0, every sample** | receiver window, and the app being slow |
| bridge container CPU | **3.1% then 14.8%** of 8 cores | the bridge being processing-bound |
| `tcp_rmem` max in the container | 6 MB (we use a fraction) | a kernel buffer cap |
| TCP retransmits, 30 s delta | **7 of 42,417 segments = 0.0165%** | a lossless path |
| `EstabResets` / `InErrs`, 30 s | 0 / 0 | connection churn as a cause |

**`Recv-Q` is flat zero.** If the receive window were the binding constraint, the kernel would be
holding data the application had not yet read, and `Recv-Q` would be large. It is empty on every
sample, so the bridge drains everything the kernel receives, instantly, and is still 3.25x behind.
The data is not arriving in the first place. Raising the receive buffer would therefore change
nothing, which also disposes of the "larger window makes NYC work" idea floated in §27.5.

**The real mechanism is the congestion window, not the receive window.** A path with 0.0165% loss
at 222 ms RTT is a textbook long-fat-network limit. The Mathis relation,
`BW ~ MSS / (RTT x sqrt(p))`, gives `1460 / (0.222 x 0.01285) = 0.51 MB/s` for a single Reno-style
stream; the measured 1.37 MB/s across two connections under CUBIC sits in the right region, above
the Reno bound as expected. The loss is small in absolute terms and decisive at this RTT, which is
precisely the property that makes long-haul single-stream TCP the wrong tool for a firehose.

**The remedy is unchanged and the case for it is stronger.** Under a congestion-window limit,
throughput scales as `1 / (RTT x sqrt(p))`, so cutting RTT from 222 ms to 31 ms raises the ceiling
by **7.2x** on RTT alone, before counting the lower loss a shorter path with fewer hops would also
bring. The earlier estimate happened to land in the right place for the wrong reason. What has
actually improved is that two competing explanations on our own side, the window and the read
loop, are now measured out rather than argued away.

**One hypothesis survives alongside it, and only the experiment separates them.** A server-side
rate limit at Rithmic would also produce `Recv-Q = 0`. Retransmits at 0.0165% are evidence of
genuine congestion rather than a pure token bucket, which favours the path explanation, but it is
not conclusive. Repointing to Cape Town discriminates cleanly: under the path explanation
throughput rises sharply; under a rate limit nothing moves. That is the same experiment §27.9
already proposed, now carrying more information than when it was written.

**The endpoint is not the address the hostname resolves to.** The bridge is connected to
**216.66.0.132** and **216.66.0.135** on port 443, decoded from `/proc/net/tcp6`, while
`rprotocol-nyc.rithmic.com` resolves to 38.65.1.119. Re-measured RTT to the addresses that matter:

| address | rtt | note |
|---|---:|---|
| 216.66.0.132 | **222 ms** | live connection |
| 216.66.0.135 | **222 ms** | live connection |
| 38.65.1.119 | 235 ms | what the nyc hostname resolves to |
| 13.245.157.84 | **31 ms** | Cape Town |

222 ms agrees with the 231 ms heartbeat p50 measured at the application layer, so the RTT figures
used throughout §27 are sound. But the gateway table in §27.5 measured DNS-resolved addresses, and
at least one gateway does not serve traffic from the address its name returns. **Any repoint must
be verified against `/proc/net/tcp6` after the restart**, not against DNS, or the change could be
recorded as applied while the bridge talks to something else.

### 27.12 Failover order: by RTT ascending, and no fallback actually works

> **VERDICT COLUMN WITHDRAWN by §29.7.** The table is `322.9 / rtt` throughout, so it is a ranking
> of reciprocal RTTs, not a set of measurements, and six of its eight rows used DNS-resolved RTTs to
> hosts the bridge may never talk to. Substituting the application-layer RTT that §28.5 actually
> measured (90.7 ms) puts Cape Town at 0.79x of need, that is, "short". The RTT *ordering* of the
> failover list stands; the verdicts and "break-even is about 72 ms" do not.

Ceiling per gateway, on the congestion-limited model, against the 4.5 MB/s requirement:

| gateway | rtt | ceiling | vs need | verdict |
|---|---:|---:|---:|---|
| **`rprotocol-za`** Cape Town | 31 ms | 10.79 MB/s | 2.40x | **works** |
| `rprotocol-sg` Singapore | 143 ms | 2.26 MB/s | 0.50x | short |
| `rprotocol-ie` Ireland | 189 ms | 1.71 MB/s | 0.38x | short |
| `rprotocol-nyc` New York | 234 ms | 1.38 MB/s | 0.31x | short |
| `rprotocol` Chicago | 234 ms | 1.38 MB/s | 0.31x | short |
| `rprotocol-in` Mumbai | 247 ms | 1.31 MB/s | 0.29x | short |
| `rprotocol-au` Sydney | 338 ms | 0.96 MB/s | 0.21x | short |
| `rprotocol-br` Sao Paulo | 342 ms | 0.95 MB/s | 0.21x | short |

**Break-even is about 72 ms, and Cape Town is the only published gateway below the line.**

Two consequences, and the second is the uncomfortable one:

1. **Order the failover list by RTT ascending**: `za, sg, ie, nyc`. Singapore before New York is
   correct, because at 143 ms it delivers roughly 2.26 MB/s against New York's 1.38, which would
   cut the lag slope from 0.70 to about 0.50 and stretch the reconnect cycle from ~275 s to ~450 s.
   The earlier suggestion of `za, nyc, sg` in §27.9 put the worse host first and is superseded.
2. **No fallback restores correct behaviour.** Every alternative is a degraded mode; Singapore is
   the least degraded, not a working one. So Cape Town is a **single point of failure for the
   heatmap**, on a gateway with a 3 h 35 m outage in its recent history (§27.6). A heatmap built on
   this feed inherits that exposure, and the plan has to state it rather than discover it in
   production. The honest options are to accept the exposure with automatic failover to a degraded
   mode, to reduce the subscription volume so a 143 ms path suffices, or to move the bridge to a
   host near a gateway. Choosing among those is a plan decision, not a research one, and it belongs
   to council 2.

## 28. The Cape Town result: the path is a large part of the shortfall, and moving it helps a lot

> **Read §29 alongside this section.** Council 1 withdrew §28.3's headline sentence and the
> 100.01% delivered figure, and qualified the rest. The regime change is real; its size is between
> 1.35x and 2.45x depending on the measurement window, and it has not been shown sufficient for the
> load New York actually carried. The original title of this section claimed the path "is fixable",
> which the evidence does not support.

BENCH 2 was re-run against `rprotocol-za.rithmic.com` after the repoint of §27.9 was applied and
verified (§28.5). This is the experiment §27.11 said would separate the two surviving hypotheses,
a congestion-limited long path against a Rithmic-side rate limit. It separates them cleanly.

Run: `docs/bench2-ZA-2026-08-11.jsonl`, 897 s wall, 17:52:27Z to 18:07:24Z, same 12 streams, same
probe, same three symbols. The control is the New York run of the same day,
`docs/bench2-latency-2026-08-11.jsonl`, 1801 s, 14:45:15Z to 15:15:16Z.

### 28.1 Headline: the feed goes from delivering a third of the market to delivering all of it

| measurement | New York | Cape Town |
|---|---:|---:|
| reconnects | **6** | **0** |
| lag p50 | 86.1 s | **7.6 s** |
| lag p10 / p25 | 19.6 s / 44.0 s | **0.4 s / 1.2 s** |
| lag p90 / p95 | 170.6 s / 181.0 s | 52.8 s / 82.6 s |
| lag max | 210.6 s | 92.0 s |
| seconds above 30 s lag (populated-second denominator) | 83.9% | 19.7% |
| seconds above 30 s **or carrying nothing** (wall denominator, §29.5) | 84.2% | **44.7%** |
| delivered fraction, ramp-slope method | 32.6% (7 ramps) | not applicable, see below |
| delivered fraction, trough-to-trough | not measurable, resets | ~~100.01%~~ endpoints selected on the outcome, §29.3 |
| delivered fraction, all 584 s windows (median / whole run) | not measurable, resets | **98.1% / 93.8%** |
| mean delivery rate | 865 msg/s | 1,172 msg/s |
| **peak sustained, 30 s window** | **1,483 msg/s** | **3,503 msg/s** |
| peak sustained, 10 s window | 1,932 msg/s | 4,505 msg/s |

The single most important row is the last pair. Cape Town's best 30-second window carries **2.36x**
New York's best 30-second window, and 4.05x New York's mean. Delivery capacity, not market
activity, is what changed.

### 28.2 The regimes are qualitatively different, not just quantitatively

New York never caught up. Its seven ramps run 148 to 285 seconds each, slopes 0.614 to 0.716, and
each one ends only at a reconnect. There is no falling stretch anywhere in the 30 minutes worth
reporting. The backlog was never drained; it was **discarded**.

That gives a second, independent measurement of the shortfall. Summing every lag drop larger than
60 s gives **1,127 s of market time thrown away across 6 resets in a 1,801 s run, 63% of it**, so
37% was delivered. The ramp-slope method said 32.6%. ~~Two methods that share no arithmetic agree
within 5 points, which is the strongest the delivered-fraction claim has been.~~ **Corrected by
§29.4: they share all of their arithmetic.** Wall time decomposes into market time consumed plus
market time discarded at breaks; the ramp method measures the first term and the discard method
measures the second and subtracts. They are complements of one decomposition of one lag trace, so
their agreement is arithmetic, not corroboration. The delivered fraction rests on one measurement.

Cape Town does catch up, repeatedly. Its rising stretches are short, 27 to 55 s, and each is
followed by a drain:

| offset | behaviour | slope | implied delivery |
|---|---|---:|---:|
| +328 s | rise 14.6 s over 27 s | +0.541 | 45.9% |
| **+395 s** | **fall 86.0 s over 49 s** | **-1.755** | **275.5%** |
| +544 s | rise 19.7 s over 47 s | +0.420 | 58.0% |
| +705 s | fall 11.5 s over 39 s | -0.295 | 129.5% |
| +822 s | rise 21.5 s over 30 s | +0.716 | 28.4% |

Delivery above 100% is the definition of catching up, and it is exactly what New York could never
do at any backlog depth (§27.2). The instantaneous rate still falls below the market rate during
bursts, which is what produces the excursions to 92 s; the difference is that the link now has the
surplus to work the backlog off afterwards.

**Over the run as a whole it comes out level.** Trough to trough, +147 s to +731 s, lag moves
**-0.07 s across 584 s**, a delivered fraction of 100.01%. The whole-run OLS trend is +0.0069 s/s,
which extrapolates to about 3 minutes of accrued lag over a 6.5-hour session, and that figure is
biased upward because the run ended in the middle of a rising excursion. Treat the honest reading
as "level, within the resolution of a 15-minute sample", not as a proven zero.

### 28.3 Why the time-of-day confound does not overturn this

> **HEADLINE SENTENCE WITHDRAWN by §29.1 and §29.2.** The confound was not answered, it was
> dismissed. Its measured size is **1.99x** in offered load. The 3,503 msg/s figure below is correct
> but is a 30-second burst set against a 30-minute sustained demand; at a 300-second window Cape
> Town's 1,773 msg/s is **0.76x** of what New York faced, not 1.34x above it. The second paragraph
> below, that everything here is a lower bound, is the part that survives.

The two runs are three hours apart, 10:45 ET against 13:52 ET, and market activity differs. That
confound is real and it has to be answered rather than waved at, because a quieter market would
also produce lower lag.

It is answered by the rate figures, which point the other way. New York delivered 865 msg/s at a
delivered fraction of about a third, so the **true market rate in the New York window was roughly
2,620 msg/s**. Cape Town demonstrated **3,503 msg/s sustained over 30 seconds** while draining its
backlog. Cape Town's demonstrated capacity therefore exceeds the demand New York actually faced, by
about 1.34x, and it does so measured rather than extrapolated. A quiet market cannot explain a
higher ceiling; it can only explain a lower load.

**What the confound does still cost us.** Cape Town was never saturated, so we have a lower bound
on its capacity and not a ceiling. It was tested at roughly 45% of the load New York carried. The
claim that survives is "capacity is at least 3,503 msg/s, which is above the demand observed in the
control window". The claim that does not survive is any statement about headroom at a genuine
volume peak, for example a CPI or FOMC print. That needs a run during one.

### 28.4 The delivery is bursty, and this is new

31% of the Cape Town run's seconds carry no messages at all, in 279 empty seconds spread across
short runs of 10 to 14 s. New York had 34 empty seconds in 1,801. During RTH, across 12 streams,
a genuinely empty second is implausible, so this is arrival burstiness rather than market silence,
and it is the expected signature of a congestion-controlled link alternating between a limited
window and a recovery burst.

*Mechanism, not measured directly.* No packet capture was taken; the burst structure is inferred
from the arrival pattern and the drain slopes.

For the heatmap this matters in a specific way. Burstiness does not lose data, and the
trough-to-trough figure says nothing is being dropped. It does mean the **display would jump**:
a heatmap fed by this stream advances in bursts, and at p90 it renders a picture of the book
52.8 seconds old. Complete, but late.

### 28.5 What was applied, and how it was verified

Applied to `.env.prod` under operator approval, then the container recreated with
`--env-file .env.prod` (a `restart` would not have worked, because `env_file:` is read at container
creation):

```
RITHMIC_GATEWAY=rprotocol-za.rithmic.com
RITHMIC_GATEWAYS=rprotocol-za.rithmic.com,rprotocol-sg.rithmic.com,rprotocol-ie.rithmic.com,rprotocol-nyc.rithmic.com
```

Rollback values, captured before the edit:
`RITHMIC_GATEWAY=rprotocol-nyc.rithmic.com`,
`RITHMIC_GATEWAYS=rprotocol-nyc.rithmic.com,rprotocol-za.rithmic.com`.

Verified against the socket table rather than DNS, per the warning in §27.11:

* all three Rithmic connections terminate on **13.245.157.84** (Cape Town), decoded from
  `/proc/net/tcp6`
* container recreated 17:50:49Z; `state STREAMING`, `current_gateway rprotocol-za`,
  `gateway_rotations 0`, `nats_dropped_ticks 0`
* application-layer heartbeat RTT **90.7 ms** (n=4) against 231 ms on New York

The heartbeat RTT is worth a note: 90.7 ms, not the 31 ms that ICMP to 13.245.157.84 reported.
The gap is application-layer queuing on top of the network path, so **31 ms is the floor and
90.7 ms is what the session actually experiences.** Any ceiling computed from 31 ms overstates the
gain. The measured 2.36x improvement in sustained throughput is the number to use, not the 7.2x
that §27.11 projected from RTT alone.

### 28.6 What this does to §27.10, the orphan finding

§27.10 is the study's most consequential claim: reconstruction is good at the touch and bad in the
depth, which is the worst possible shape for a heatmap. Every orphan in that measurement traced to
a break, and §27.10 said so, adding that if the connection stops breaking, "this entire section
becomes a warm-up cost paid once at subscribe rather than every 275 seconds."

Cape Town produced **zero reconnects in 897 s**, against 6 in 1,801 s. The antecedent of that
conditional is now satisfied for at least a 15-minute window. **This does not confirm the
consequent.** What it does is make the acceptance test runnable, and that test is BENCH 3 on this
link, with the distinct-orphan-id instrumentation added to `scripts/probe_mbo_resync.py` (§27.10's
owed item, coded and not yet wired into the report). Two outcomes:

* the orphan rate decays toward a floor as the book warms up, and the residue is a one-off
  subscribe cost, in which case the heatmap is viable on this feed
* the orphan rate settles on a persistent non-zero floor, in which case there is a hole in the
  depth that no amount of bandwidth closes, and the MBP stream's snapshot becomes mandatory

**Nothing in the Cape Town run distinguishes these.** BENCH 3 has never observed a reconstructed
book older than 98 seconds of exchange time (§29.9 corrects the 87 s figure this section
carried), so the steady-state floor remains *not measured and it
matters*. That is the single most valuable measurement still outstanding.

### 28.7 What the repoint does not fix

* **The excursions survive.** Four episodes above 30 s lag, peaking at 92.0 s. They are now under
  the 150 s heartbeat timeout, which is why the reconnects stopped, but the lag still climbs and
  recovers. A heatmap on this feed is complete and intermittently a minute and a half late.
* **The single-point-of-failure conclusion of §27.12 stands, and hardens.** Cape Town is the only
  gateway measured to keep up. The failover list now names Singapore, Ireland and New York, and
  every one of them is a degraded mode rather than a working one.
* **Absolute byte-rate figures are still in doubt.** The 1.37 MB/s of §27.4 and the 0.10 MB/s
  re-measurement differ by 13x and the discrepancy is unresolved. Every MB/s number in §27.4,
  §27.5 and §27.12 inherits it, including the 4.5 MB/s requirement and the per-gateway ceiling
  table. **The message-rate figures in this section were measured directly from the probe's own
  counters and do not depend on any byte-rate estimate**, which is why §28 is stated in msg/s
  throughout. Both councils were handed the discrepancy.

### 28.8 The acceptance test is blocked by a startup race, not by anything in this study

BENCH 3 on the healthy link is named in §28.6 as the most valuable measurement still outstanding.
It cannot be run at the time of writing, and the reason is worth recording because it is a
production defect rather than a research obstacle.

State at 06:47Z on 2026-08-12, from `rithmic.status`:

```
state STREAMING   current_gateway rprotocol-za.rithmic.com
reconnects 0      gateway_rotations 0     uptime_seconds 806
heartbeat_rtt_ms 43.7
mbo_active false
trade_count 0  bbo_count 0  mbo_count 0  mbp_count 0  trade_frames_received 0
```

The bridge is connected to Cape Town and healthy. It is receiving nothing, because it holds no
subscriptions. Counting every command it has received since the restart gives 497 `history_replay`,
11 `subscribe_options_underlying`, and **3 `subscribe`, all three timestamped 2026-08-11T17:50:56Z**,
which is yesterday's container creation. None since.

**Sequence, from container metadata and the bridge's own log.**

| time (UTC) | event |
|---|---|
| 06:29:29.9 | the three product containers start |
| 06:29:31.0 | bridge starts, `rithmic.config_loaded`, gateway `rprotocol-za` |
| 06:29:35.8 | `rithmic.fatal` "can not connect uris: nats://nats:4222", then `rithmic.process_exit` |
| ~06:29:36 | products publish `subscribe` to `rithmic.command`, inferred, see below |
| 06:29:56.4 | Docker restarts the bridge, `RestartCount=1`; NATS connects this time |
| 06:29:56.6 | `nats.status_publisher_started`; the command listener is live from here on |
| 06:41:56 onward | `history_replay` commands arrive and are served normally |

The products publish their subscriptions once, at startup, into a NATS core subject. NATS core is
fire and forget: a message published with no subscriber is discarded silently, with no error to
either side. The bridge was dead for those 21 seconds, so the commands went nowhere, and nothing
retries them. The products then park on a feed that will never produce a tick, which is what all
three are doing now, emitting `Feed consumer watchdog armed` and nothing else.

**The corroborating detail is yesterday's timing.** On 2026-08-11 the bridge was created at
17:50:49Z and the three `subscribe` commands arrived at 17:50:56Z, seven seconds later. Today the
products started at 06:29:29Z, so the same seven-second offset puts their publish at about
06:29:36Z, inside the window where the bridge was in the middle of `rithmic.process_exit`. The
offsets agree to the second.

*Mechanism, not measured.* The publish itself was not observed. The product containers logged
nothing matching subscribe, NATS or command in that window, so the inference rests on the yesterday
control and on the absence of any other explanation for a bridge that serves `history_replay`
happily while holding no tick subscriptions. The measurement that would settle it is a subscriber
on `rithmic.command` across a controlled restart.

**Why this is a compose problem and not a bug in either component.** All three product services
declare the bridge with `condition: service_started`, so compose waits only for the process to
exist, never for it to be ready. The bridge in turn has no dependency ordering on NATS at all, so
it can start before NATS accepts connections and exit. The healthcheck added at
`docker-compose.yml:180-186` does not help here, because nothing waits on it.

**Consequence for this study, stated plainly.** Every measurement in §28 was taken while the
subscriptions from yesterday's clean start were still live. Those measurements stand. But the
acceptance test in §28.6 needs MBO flowing, so it waits on the feed being restored, and any future
run has to confirm `mbo_active true` and non-zero `mbo_count` in `rithmic.status` **before** it
starts, or it will silently measure an empty stream and report a perfect orphan rate of zero.
Add that gate to the BENCH 3 procedure.

**One number this does improve.** Heartbeat RTT to Cape Town is **43.7 ms** on an idle link, against
the 90.7 ms measured yesterday under load and the 31 ms ICMP floor. That supports reading the
90.7 ms figure in §28.5 as network path plus queuing delay under load rather than as the path
itself, and it puts the idle application-layer RTT within 13 ms of ICMP.

## 29. Council 1 corrections: what §27 and §28 got wrong

Council 1 ran as a two-model panel (Opus blind first, then Codex `gpt-5.6-sol`). It overturned three
conclusions and qualified a fourth. Every number below was recomputed here from the raw artefacts
before being accepted; where the council's figure and mine differ, mine is given and the difference
noted. Sections §27.10, §27.12 and the headline sentence of §28.3 are withdrawn.

### 29.1 The confound has a size, it is about 2x, and §28.3 never stated it

§28.3 dismissed the time-of-day confound. It should have measured it. Offered load, expressed as
messages per second of **market time consumed** (wall clock minus the exchange-time jumps at each
break, so the loss mechanism cancels):

| stream | NY /s of market time | ZA /s of market time | NY/ZA |
|---|---:|---:|---:|
| mbo:NQU6 | 539.6 | 251.4 | 2.15x |
| mbp:NQU6 | 636.2 | 293.5 | 2.17x |
| mbo:ESU6 | 239.1 | 120.5 | 1.98x |
| trade:ESU6 | 24.6 | 11.8 | 2.09x |
| **mbo:GCZ6** | **61.9** | **53.5** | **1.16x** |
| **trade:GCZ6** | **1.7** | **1.7** | **0.95x** |
| **TOTAL** | **2,336** | **1,172** | **1.99x** |

New York's market time consumed was 667 s of a 1,801 s run, so 37.0% delivered by this route. The
six in-run ES break gaps are 187.3, 200.3, 192.5, 179.1, 216.3 and 158.4 s.

**The confound is the same size as the improvement.** Demand fell 1.99x while the claimed capacity
gain was 2.36x. Both moved, and §28 attributed all of it to capacity.

**One refinement the council did not draw out, offered with its own limitation.** The load drop is
almost entirely ES and NQ. GC, the flagship, was level at 1.11x across its four streams, and its
trade rate was actually 5% *higher* in the Cape Town window. GC's median lag still fell from 86.5 s
to 8.0 s. That is a 10.8x improvement at unchanged product-level demand. **It is not independent
evidence**, because all twelve streams share one TCP connection, so GC benefits from ES and NQ
becoming quieter on the same pipe. It is worth recording as consistent with the capacity reading
rather than as proof of it.

### 29.2 §28.3's headline sentence is withdrawn: the ratio is an artefact of a 30-second window

§28.3 said Cape Town's 3,503 msg/s "exceeds the demand New York actually faced, by about 1.34x".
The 3,503 figure is correct. The comparison is not, because it sets a 30-second burst against a
30-minute sustained demand, and the ratio is a strong function of window width:

| window | NY peak | ZA peak | ratio |
|---|---:|---:|---:|
| 5 s | 2,610 | 6,393 | 2.45x |
| 30 s | 1,483 | 3,503 | **2.36x** |
| 300 s | 1,025 | 1,773 | 1.73x |
| 600 s | 950 | 1,403 | 1.48x |
| whole run | 865 | 1,172 | 1.35x |

30 s is the window that maximises the ratio, and it was the one quoted. At 300 s, Cape Town's
demonstrated throughput of 1,773 msg/s is **0.76x** the 2,336 msg/s New York actually faced, not
1.34x above it. §28.4's own description of the link alternating between a limited state and a
recovery burst is exactly why a burst figure cannot be carried to a sustained demand.

**The corrected claim: Cape Town has not been shown to handle New York's load.** It handled
1,172 msg/s cleanly. Its most defensible sustained capacity figure, the 300 s peak measured while
draining a backlog and therefore capacity-limited rather than demand-limited, is 1,773 msg/s. The
New York window demanded 2,336. The gap is real and unclosed.

### 29.3 "Delivering all of it" was an estimator with endpoints chosen on the outcome

§28.1's table reports a trough-to-trough delivered fraction of 100.01% over +147 s to +731 s. Those
endpoints were selected because they are troughs. Across **all 133** 584-second windows in the run:

| min | p10 | median | p90 | max | whole run, first to last |
|---:|---:|---:|---:|---:|---:|
| 95.4% | 96.7% | **98.1%** | 101.1% | 103.0% | **93.8%** |

The quoted value sits near the 85th percentile of what the run can produce. This is the recorded
trap about never bounding a group by its own outcome, and it was walked into in §28.1 while §28.2
half-retracted it in prose. The honest range is **93.8% to 98.1%**, which over a 6.5-hour session
is 7 to 24 minutes of market time lost, not zero. The section title "the path is fixable" and the
100.01% row both overstate this.

### 29.4 The delivered-fraction methods are one method, not two, and they cannot see message loss

**False corroboration.** §27.3 offered three routes and §28.2 claimed "two methods that share no
arithmetic agree within 5 points". They share all of it. Over a run with resets, wall time
decomposes into market time consumed plus market time discarded at breaks. The ramp-slope method
measures the first term; the lag-drop-sum method measures the second and subtracts it from the
whole. They are complements of one decomposition of one lag trace and can differ only through
endpoint handling and ramp nonlinearity. Three statements of one measurement are not three
measurements. **This is a repeated pattern in the document, not a single slip**, and the 87 s figure
in §27.3 was a third instance.

**The metric is blind to loss inside a delivered window.** `probe_feed_latency.py` measures
`wall - (Ssboe + Usecs/1e6)`, which tracks how fast delivered timestamp time advances. If 20% of
messages inside a delivered window were dropped, the lag trace would be unchanged or would improve.
Only the loss of a whole contiguous interval of exchange time is visible. So "about 70% of the tape
never arrives" is sound as a statement about skipped windows, resting on the unstated assumption
that skipped windows had the same message density as delivered ones. But **§28.4's "burstiness does
not lose data, nothing is being dropped" is a completeness claim this method cannot make**, and it
is withdrawn. The one direct drop counter cited, `nats_dropped_ticks 0`, was read at container
recreate time, when it is necessarily zero.

### 29.5 The 19.7% figure excludes the 279 seconds in which nothing arrived

`probe_feed_latency.py` writes a row only for seconds carrying at least one message, so a second
with nothing on all twelve streams vanishes from every percentile. Cape Town has 619 populated
seconds of an 898-second span, so **279 seconds, 31.1%, are missing**; New York has 35 of 1,802,
1.9%. The gap rates differ by 16x, so the percentile comparison is not like for like.

| | document denominator | wall-clock denominator |
|---|---:|---:|
| New York | 83.9% | 84.2% |
| Cape Town | **19.7%** | **44.7%** |

Still a large improvement, and §28.4's reading that an empty second across twelve streams during RTH
is the link stalling rather than market silence is the right one. But on that reading the seconds
in which nothing arrived belong in the numerator too, and 19.7% understates the residual problem by
more than a factor of two.

### 29.6 §27.10 is WITHDRAWN: the orphan asymmetry is manufactured by the probe

This is the largest correction in the study, because §27.10 was its most consequential claim: that
reconstruction is good at the touch and bad in the depth, which would be fatal for a heatmap. The
arithmetic in §27.10 is correct and reproduces exactly. **The inference does not survive**, for
three independent reasons, any one of which is sufficient.

**(a) The two columns do not count the same kind of thing.** At
`scripts/probe_mbo_resync.py:114-118`, a CHANGE naming an unknown order id increments
`orphan_change` and does **not** insert the order into `self.orders`. The order therefore stays
unknown for the rest of the reset window, and every later CHANGE on it is counted again. At
`:126-131` a DELETE of an unknown id is counted once and the id is gone forever. So
`orphan_delete` counts distinct unseen orders that died in-window, while `orphan_change` counts
**events**. The ratio `orphan_change / orphan_delete` is ES 2.51, GC 7.14, NQ 3.74, which is simply
the mean number of modifications per unseen order. **This metric is guaranteed to show CHANGE far
above DELETE for any book with persistent orders, on a perfect feed, from a single missed NEW.**

**(b) The denominators are drawn from different populations.** ES has 66,342 DELETEs against 66,207
NEWs, so about 92% of DELETEs are of orders we watched being created; that population cannot be
orphaned by construction and it dilutes the DELETE rate. The CHANGE denominator is 15,831, four
times smaller, and drawn only from orders that lived long enough to be modified. Most of the
claimed 10.5x ratio is this.

**(c) A real renderer has more information than the probe.** Every MBO tick, CHANGE included,
carries side, price and size (`services/rithmic-bridge/src/Rithmic/MessageRouter.cs:337-352` sets
`MboSide`, `MboPrice` and `MboSize` on every element). A reconstructor materialises the order on the
first unknown CHANGE and is correct about it from then on. The probe deliberately does not, so it
reports as permanent damage something the product recovers from in one message.

**The benign reading is at least as well supported.** Distinct unseen orders per reset are ES 796,
GC 293, NQ 680, against books discarded at each break of ES 479 to 1,024, GC 112 to 467, NQ 519 to
751. The unseen population is approximately the size of the book that was thrown away, which is a
bounded one-off warm-up cost, exactly what §27.10 said would be the case if the breaks stopped.

Also withdrawn as unmeasured: §27.10 asserted that DELETE means short-lived and near the touch and
CHANGE means long-resting in the depth. **The probe records neither resting age nor distance from
the touch.** Orders are amended and cancelled at every depth. That sentence had no measurement
behind it and should have carried a label.

#### 29.6.1 The artefact demonstrated, not argued

The reasoning above is a code reading. It was then run. `Book` was driven directly with a
**perfect feed that lost exactly one message**: one order's NEW is missed, that order is then
modified ten times, and one order we did see is created and deleted normally.

| counter | value |
|---|---:|
| `orphan_change` (events) | 10 of 10 CHANGEs = **100%** |
| `orphan_delete` | 0 of 1 DELETE = **0%** |
| `orphan_change_distinct` (new) | **1** |

**One dropped message produces an infinite DELETE-versus-CHANGE asymmetry**, which is the exact
shape §27.10 read as evidence that the depth is permanently damaged and the touch is fine. A second
run with ten distinct unseen orders modified once each produces an **identical** `orphan_change` of
10, so the old column cannot separate one missing order from ten. The new column reports 1 against
10 and separates them.

This does not prove the feed is healthy. It proves §27.10's numbers are compatible with almost any
amount of real damage, including nearly none, so they cannot support the conclusion drawn from them.

### 29.7 §27.12's verdict column is WITHDRAWN, and §28.5 is what withdraws it

The gateway ceiling table is not a set of measurements. Every ceiling is `322.9 / rtt` and every
"vs need" is `234 / (3.25 x rtt)`, so the MB/s cancels and the table is a ranking of reciprocal
RTTs printed with a verdict column. It therefore survives the byte-rate problem in §29.8. It does
not survive §28.5.

§28.5 measured the application-layer heartbeat RTT to Cape Town at 90.7 ms and correctly said 31 ms
is the floor while 90.7 ms is what the session experiences. Substituting that into the table's own
model gives Cape Town **3.56 MB/s against a 4.5 MB/s need, 0.79x, that is, short.** The study as it
stood asserted both that Cape Town is the only gateway above break-even and that the RTT input which
put it there is the wrong one.

Withdrawn: "break-even is about 72 ms", "Cape Town is the only published gateway below the line",
"no fallback actually works", and the specific claim that Singapore would stretch the reconnect
cycle from 275 s to 450 s. **The RTT ordering of the failover list stands** as a latency ranking; it
was never a demonstrated capacity ranking. Six of the eight rows used DNS-resolved TCP connect
times, which §27.11 had already shown can name a host the bridge never talks to.

Note in the model's favour: with app-layer RTT it predicts 231/90.7 = 2.55x against a measured
2.36x, a good fit. With ICMP RTT it predicts 7.2x. The 1/RTT model is probably sound and the inputs
were wrong.

### 29.8 The byte-rate discrepancy is 4.3x per message, not 13x, and 0.10 MB/s is the plausible end

Accepted from the council, not independently re-derived here. Three lines converge: the study's own
BENCH 0 table measures about 71 bytes per NormalizedTick on the NATS side; MBO batching runs at
about 1.02 elements per frame, so a delivered tick is roughly a frame; and 1.37 MB/s at New York's
865 msg/s implies 1,584 bytes per tick, which this wire format does not produce. Plausible band:
**0.09 to 0.35 MB/s**. Also, the two figures were taken at different market rates, 865 against about
270 msg/s, a factor of 3.2 nobody normalised for, so **per message the gap is 4.3x, not 13x**. The
most likely mechanism is that `/proc/net/dev` is an interface counter carrying the Rithmic session,
the live-bar session, both NATS connections and ACKs, so it never was a feed-payload measurement.

Withdrawn with it: the 4.5 MB/s and 36 Mbit/s requirement, the 10.79 MB/s Cape Town ceiling, and
"2.4x of headroom". **Everything in §28 is stated in msg/s and is unaffected.**

**§27.11's mechanism is weakened, not confirmed.** Its Mathis calculation offered 1.37 MB/s as
sitting above the Reno bound of 0.51 MB/s "as expected". At the corrected 0.10 to 0.35 MB/s it sits
*below* that bound by 3x to 10x, which points at something upstream of TCP pacing the sender rather
than at a congestion window. §27.11 remains an improvement on §27.4 in that it is not circular and
makes a falsifiable prediction, but it has no positive evidence for its mechanism, only the absence
of two competitors. The Cape Town result excludes a fixed account-wide cap near 865 msg/s; a
gateway-specific cap, a per-session backend limit, or stale server-side state cleared by the
container recreate all remain live.

### 29.9 Two data-integrity defects in the study's own artefacts

**`docs/bench3-resync-2026-08-11.jsonl` mixes two runs.** It holds 21 `data_break` rows while its
own footer says 18. The run started at t=1786459799 (from the earliest `t - elapsed`), and exactly
three break rows predate it: NQU6 gap 182.1, GCZ6 182.4, ESU6 182.1, all at t=1786459776, 23 seconds
before the run. `probe_mbo_resync.py` opens the output with mode `"a"` and writes no run marker. The
snapshot rows are internally consistent and every §27.10 orphan figure is unaffected, but any
re-analysis that sums all `data_break` rows silently mixes runs; doing so moves the delivered
fraction from 37.0% to 27.0%.

**The 87-second maximum is wrong.** §27.3, §27.7 and §28.6 all state that no reconstructed book was
observed past 87 seconds of exchange time. The final file's maximum age-since-reset bucket is
**98** for all three symbols. 87 came from the partial run and was never updated. The §27.7
orphan-by-age table is from the same partial run; its tails are close but its 0-to-2-second bucket
is off by 6 to 14 points.

### 29.10 What survives, and what it now rests on

**"New York could not keep up and Cape Town is materially better."** Survives, and the cleanest
support is a measurement neither the document nor the confound touches: **New York's lag never fell
in any window anywhere in 1,802 seconds away from a reconnect.** Minimum change over 5 s is +0.31 s,
over 30 s +14.04 s, over 60 s +32.94 s. A link holding 190 seconds of backlog with spare capacity
drains; New York never did, at any backlog depth. Cape Town drained 24 seconds of backlog in 5
seconds at 6,393 msg/s, twice, without a reconnect, which also confirms the zero-reconnect reading
is genuine rather than a probe that stopped seeing status: a reconnect discards a backlog, it does
not deliver it, so a lag collapse carrying 31,963 messages in 5 seconds can only be catch-up.

It rests on message counts and the lag trace alone, no byte rates, and it is bounded by §29.2: the
improvement is real, its size is between 1.35x and 2.45x depending on timescale, and it has not been
shown sufficient for New York's offered load.

**"The MBO stream has no snapshot and no resubscribe burst" (§27.7).** Survives. Exposure-normalised
NEW rates after a reset are ES 0.71 to 0.79x, GC 1.06 to 1.18x, NQ 0.96 to 1.13x of steady state.
Both council legs agree.

**"The steady-state orphan floor is unmeasured."** Survives, and after §29.6 it is the only orphan
claim that does. What remains is a warm-up cost of unknown duration, correctly labelled *not
measured and it matters*.

**What the study can no longer say:** that the depth reconstructs worse than the touch; that Cape
Town is the only viable gateway; that no fallback works; that the feed delivers 100% of market time;
that nothing is being dropped; and that the confound was answered.

### 29.11 Open questions the council could not close

1. **Which interface and interval produced each byte figure.** Reproducible from either a wrong
   interval or a counter carrying non-feed sockets, and the two cannot be separated from the
   artefacts. Settle by counting `payload.Length + 4` inside `ReadFrameAsync`, keyed by template id.
2. **Whether the probe's own NATS subscription dropped during the Cape Town bursts.** `nats-py`
   drops silently on `pending_msgs_limit` unless `error_cb` is set, and neither probe sets one. At
   6,393 msg/s peaks this is not negligible. It would depress Cape Town's counts, so it biases
   §29.1 *against* the capacity reading rather than for it, but it does threaten §28.4's
   completeness claim, which §29.4 has already withdrawn on other grounds.
3. **Whether MBP's snapshot can seed an MBO book at all.** §28.6 offers it as the fallback if the
   orphan floor is non-zero. MBP carries aggregated size per level, not per-order ids, so it can
   bound total resting size at a price but cannot place individual orders. If that is right the
   fallback path is unsound, and it is a plan-level question for council 2.

## 30. A second independent council: what the first one did not reach

This session ran a separate two-model panel in parallel with the one recorded in §29: Opus 5 at
`max` reviewing blind, and Codex `gpt-5.6-sol` at `ultra` recomputing every headline from the raw
artefacts. It was launched before §29 existed and did not see it.

**That the two panels agree is itself a result worth recording.** §27.10's probe artefact, the
byte-rate resolution toward 0.10 MB/s, the two-run BENCH 3 file and the delivered-fraction
estimator problem were each found twice, by different models, from the raw files, with no shared
context. §29 stands exactly as written and nothing below reopens it. Recorded here is only what
§29 does not contain.

### 30.1 MBP is probably the primitive, and this answers §29.11's open question 3

§29.11 asks whether an MBP snapshot can seed an MBO book, and answers that it carries aggregated
size per level rather than per-order ids, so it cannot place individual orders and the fallback may
be unsound. That reasoning is correct and the question is the wrong one. **A liquidity heatmap
renders size at price over time. It does not render order identity.** MBP is that shape natively,
so it is not a seed for the MBO path, it is a candidate replacement for it.

Verified here directly, not taken from the council:

* `services/rithmic-bridge/src/Rithmic/MessageRouter.cs:253-272` copies every MBP level with **no
  cap**: `bidCount` is `book.BidPrice.Count`.
* `services/rithmic-bridge/src/Models/NormalizedTick.cs:88-104` forwards `MbpBidPrices`,
  `MbpBidSizes`, `MbpAskPrices`, `MbpAskSizes` and `MbpUpdateType`.
* So **the MBP path is already plumbed end to end** and needs no bridge work to evaluate.

From the council, against the artefact: `mbp:NQU6` is the **largest single stream** in BENCH 2 at
424,383 messages, 27.2% of the run, larger than `mbo:NQU6`.

**Why it matters structurally.** MBP carries `SNAPSHOT_IMAGE` on subscribe and on resubscribe
(§22.2), where MBO has no equivalent at all (§24). Every MBP update states absolute size at a
price rather than a delta against an order whose creation we may never have seen, so **the orphan
class that §27.10 was built on cannot exist on it**. The warm-up cost that §29.10 leaves standing
as the last surviving orphan claim would be bounded by the snapshot rather than unmeasured.

**What MBO still buys, so this is a genuine fork and not a rout.** Per-order identity, which is
what iceberg detection and queue-position work consume, and which the tooltip design in §7 assumed.
One qualification on that: order priority **is** on the wire, at
`services/rithmic-bridge/src/Proto/depth_by_order.proto:34` (`depth_order_priority`), but it is
**not forwarded**. `NormalizedTick` has no priority field, verified by grep. So true queue position
is unavailable today on either path without a bridge change, and the MBO advantage is narrower than
it looks.

**Correction to an earlier draft of this section, which §22 already answers.** This section first
presented the two bridge comments (`NormalizedTick.cs:84` "full order-book snapshot per update"
against `MessageRouter.cs:257` "up to ~10 per side") as an open contradiction to be settled by
measurement. It is not open. §22 measured it: the typical MBP group is exactly two messages, so
**two price levels**, and it rules both comments wrong. A routine MBP update is a small incremental
group, not a depth image.

*Not measured and it matters:* that leaves exactly one open question, and it is the one this
section turns on. **How many levels does a `SNAPSHOT_IMAGE` carry?** §22.2 establishes that MBP
sends one on subscribe and resubscribe; nothing measures its depth. §22.1's "921 levels per side"
is a running maximum (§30.4) and is therefore almost certainly a snapshot frame rather than a
routine update, which if confirmed is the strongest single piece of evidence for this section.
Reconstruction quality on MBP is also untested, and the MBO-vs-MBP ladder diff proposed in §7 was
never run.

### 30.2 The failover list can flap, and the repoint is what points it at Cape Town

`GatewaySelector.ReportStableSession()` sets `_index = 0` unconditionally, and it is called from a
60-second one-shot timer in `RithmicConnection.cs`. **Any session surviving 60 seconds returns the
preference to the head of the list and bypasses that gateway's own cooldown.** Rotation away from a
gateway requires three consecutive *transport* failures, and only transport failures; auth failures
never rotate.

Before the repoint the head of the list was New York. It is now Cape Town. If Cape Town flaps on a
timescale longer than 60 seconds and shorter than the cooldown, the selector keeps returning to it
rather than settling on the fallback. Given the one documented 3 h 35 m Cape Town outage, that is
the failure mode that matters here. The behaviour is not new and the repoint did not introduce it;
the repoint pointed it at a different host.

*Not measured:* whether this actually fires in practice. It is a reading of the code, and the
control (a deliberate ZA flap) has not been run.

### 30.3 The metronome has a quantitative mechanism, and §27.4's distribution is truncated by the log level

Two halves, and the first is a gain rather than a correction.

**The mechanism §27.4 should have given.** `HeartbeatManager` uses a 30 s send interval and a 150 s
timeout, and serialises on a single pending heartbeat. Under a FIFO queue the reply RTT is the
queue depth, which is lag divided by the delivered fraction. With the measured `lag(t) = 3 + 0.69t`,
the second heartbeat of a cycle is sent near t = 136 s and its reply is due near t = 312 s, past the
150 s timeout, so the timeout fires near **t = 286 s**. The observed cycle is 270 to 295 s. This
*derives* the metronome from the lag ramp instead of asserting that the two are connected.

**The distribution behind §27.4 is a ceiling, not a measurement.** `HeartbeatManager` logs
`rithmic.heartbeat_slow` above 5,000 ms and `rithmic.heartbeat` below it. §27.4's percentiles are
taken over healthy heartbeats only, so they are **truncated at 5,000 ms by construction** and the
quoted p99 of 4,448 ms is the ceiling rather than a tail. The real tail is the 293 slow plus 111
timeouts recorded in §23, that is, **22.3% of all heartbeats exceeded 5 s**, so the "19x inflation
under load" in §27.5 understates it substantially. The 231 ms healthy median remains sound as an
RTT input; it is simply not evidence about queueing, which is what it was used for.

### 30.4 Two supporting figures are running maxima or subset statistics

* **§22.1's "ES 921, GC 734, NQ 1557 levels per side" is a running maximum** kept by
  `scripts/probe_mbo_load.py`, not a routine shape. Internal check: at 921 levels per side the ES
  MBP stream alone would be about 3.13 MB/s on NATS, against BENCH 0's measured 0.0115 MB/s. The
  bridge's own comment at `MessageRouter.cs:257` reads "Rithmic sends up to ~10 per side". So the
  instruction to size the renderer for 10^3 levels per side is wrong for routine updates, while the
  deep arrays are almost certainly the snapshot frames, which cuts in favour of §30.1.
* **§27.3.1's twelve-stream agreement eliminates per-symbol throttling and nothing else.** Every
  element downstream of the socket is equally shared: one bridge process, one bounded channel, one
  NATS connection, one probe event loop. The consumer-side alternative is refuted separately and
  convincingly, by the same probe sustaining 13,317 messages in a single second on Cape Town, but it
  is not refuted by this argument.

### 30.5 §27.6 overstates Cape Town's record against its own source

§27.6 cites the 2026-07-20/22 soak (ES 68%, NQ 71%, GC 74% uptime, 299 reconnects) to conclude that
Cape Town "has a poor record here on both axes". `docs/rithmic-gateway-incident-report-2026-07-27.md`
rules that same soak unsafe to attribute to the gateway, citing the retraction that the connect
failures were local socket errors. The 3 h 35 m TLS outage survives as the one documented Cape Town
failure; the second axis does not.

This matters because §27.6 is the section that made Cape Town look like a risky choice of primary,
and it is the section a reader would use to argue against the repoint.

### 30.6 Checks that passed, recorded so nobody re-runs them

* Every MessagePack integer key in both probes matches the C# `[Key(N)]` attributes: type 0,
  symbol 1, `Ssboe` 3, `Usecs` 4, order id 13, action 14, side 15, price 16, size 17, sequence 18.
  MBO action values NEW/CHANGE/DELETE = 1/2/3 match the protobuf.
* Reconnect uptime intervals reproduce as 270, 280, 280, 271, 295 s.
* The twelve streams' p50 lags reproduce within 2.977%, so §27.3.1's "within 3%" holds, narrowly.
* **The consumer is not the New York bottleneck.** Directly refuted: the same probe on the same host
  processed 13,317 messages in one second and sustained 2,516 msg/s on Cape Town, and the New York
  lag collapses are synchronised with bridge reconnects that no downstream buffer would notice.
* `probe_feed_latency.py`'s flush bookkeeping is internally consistent and duplicated no rows.
  One caveat for future runs: normal flushing happens only on the 120 s reporting cadence, so an
  abrupt kill loses up to a full reporting interval, not the 2 s the incremental-write change
  implied.

## 31. The frontend half, verified against the code rather than assumed (2026-08-12)

§4 to §14 ruled the frontend from the reference screenshots and from a reading of the render engine.
This section checks those rulings against the frontend and deploy source directly. **Most of them
survive untouched, one is wrong, and the largest finding is that more of the proposed pipeline
already exists than §9 credits.**

The architecture register at `docs/heatmap-architecture-decisions.md` carries the forks themselves.
Recorded here is only what was measured or read off disk.

### 31.1 The React → WebSocket → Worker → TypedArrays pipeline is already built

§9 draws the browser half as three new boxes. Two of them exist. `frontend/src/services/ws/` is
**1,736 lines with tests**:

* `worker.ts` (242 lines) owns one `WebSocket` on a dedicated worker so decode runs off the main
  thread, and handles subprotocol negotiation, reconnect and backoff, and a close-before-open route
  to unauthorized.
* `codec.ts` decodes **binary frames already**: a `string` goes to `JSON.parse`, an `ArrayBuffer` or
  `Uint8Array` goes to `@msgpack/msgpack`.
* `protocol.ts`, `reconnectPolicy.ts`, `rpc.ts`, `backoff.ts`, `topics.ts` and
  `subscribeSafety.ts` fill in the rest, each with a test file.

So the genuinely new browser work is **the GPU stage alone**, plus a binary decode path beside the
existing MessagePack one. §9's estimate of the browser work is too high, and its "Web Worker:
decode, coalesce, drop stale [new]" box should read *extend*, not *new*.

### 31.2 Binary WebSockets through Caddy are not a question, they are in production

The transport §9 proposes is already the transport this product runs.

* `deploy/Caddyfile:70-77` routes `/ws/gc*`, `/ws/es*` and `/ws/nq*` to `booksmart:8765`,
  `booksmart-es:8765` and `booksmart-nq:8765`. §9's claim of an existing Caddy route is **correct**.
* `src/booksmart/websocket/server.py:627` returns `msgpack.packb(json.loads(...), use_bin_type=True)`,
  so binary frames traverse this path today.
* The CSP at `:65` scopes `connect-src` to `'self' wss://{$CADDY_DOMAIN}`, and the JWT rides as
  `Sec-Websocket-Protocol: booksmart-auth.<jwt>`. Both already accommodate a new `/ws/*` stream.

**A correction to an earlier note of mine, which was wrong in its conclusion though not its fact.**
An earlier draft of the architecture register recorded that `WS_PORT` 8765 is not published in
`docker-compose.yml` and concluded that "no browser can connect today", calling it a precondition
for frontend work. The port fact is true. The conclusion does not follow, and the Caddyfile says so
in its own comment at `:69`: the backend is reached "on its container's unpublished :8765". Browsers
connect through Caddy over TLS. There is no compose change required.

*Mechanism, not measured:* `deploy/Caddyfile:43` sets `encode zstd gzip`. That compresses HTTP
responses and does not apply to frames on a connection that has completed a WebSocket upgrade, so a
hand-packed binary column frame should pass through untouched. Worth one wire capture before Phase 2
leans on it, because a proxy that did recompress a compact binary frame would burn CPU at both ends
for no size gain.

### 31.3 §9's order-count differentiator is wrong, and it matters for §3's fork

§9 argues that carrying `orderCount` in the column frame is an MBO dividend: "because the book is
MBO, this design gets **33 contracts across 7 orders** for free", where the reference product's
gutter shows contracts only. The structural point stands, 33-across-1 reads differently from
33-across-7. The attribution does not.

**MBP carries order count per level natively**, at
`services/rithmic-bridge/src/Proto/order_book.proto:35` and `:40`:

```
repeated int32 bid_orders = 154401;  // MNM_MARKET_DEPTH_BID_NO_OF_ORDERS
repeated int32 ask_orders = 154402;  // MNM_MARKET_DEPTH_ASK_NO_OF_ORDERS
```

No book reconstruction is required to obtain it.

**The two paths are symmetric in an exact and useful way.** Each has one extra field on the wire
that the bridge does not forward: MBO has `depth_order_priority` (§30.1), MBP has `bid_orders` and
`ask_orders`. Verified by grep, neither `MessageRouter.cs` nor `NormalizedTick.cs` carries either.
So both need one small bridge change to reach their advantage, and **the count-per-level half of
MBO's case disappears**. What MBO uniquely keeps is the identity of an individual order across its
lifetime, which is what queue position and true iceberg tracking consume.

The practical consequence is a small one in the right direction: `orderCount` survives in the frame
whichever way §3 is ruled, so §9's advice to carry it from day one is safe either way.

### 31.4 The backpressure CLASSIFICATION exists; the backpressure MECHANISM does not

**Corrected 2026-08-12, by the Codex leg of the architecture gate, against an overclaim in the
first draft of this section.** The first draft was titled "the backpressure policy already exists as
a written rule in this repo" and concluded that coalescing "needs no new argument here". That is
wrong, and the distinction it missed is the one that matters: what exists is the **semantic
classification** of which frame types are replace-semantics, which is genuinely reusable. What does
**not** exist is any mechanism that acts on it under load.

`ConnectionManager.ts:158-162` is the whole of it:

```
if (isLatestOnlyTopic(eventType)) {
  this.latestFrames.set(eventType, frame);     // stored for LATE-SUBSCRIBER replay
}
const cbs = this.listeners.get(eventType);
if (cbs) for (const cb of cbs) cb(frame);      // ...and EVERY frame still dispatches
```

The cache is a replay buffer for a subscriber that mounts after a connect-only frame arrived. It
never suppresses a frame, never drops a stale one, and never bounds a queue. The worker forwards
everything. **So bounded mailboxes and drop-stale coalescing are new required work, not existing
behaviour**, and the estimate for the browser half must carry them.

What survives from the first draft is the part that was actually useful: the repo has already
reasoned about which streams may be collapsed and which may not, and it already places
`COB_SNAPSHOT` in the collapsible bin. That classification is the right seam to build the mechanism
on. It is not the mechanism.

The rest of this subsection stands as originally written.

### 31.4.1 The classification itself, which is what is reusable

The brief asks that the frontend not accumulate an unbounded queue during ES bursts, that obsolete
liquidity updates be merged so the renderer moves toward the newest state, and notes that trades may
need separate handling because individual executions may need retaining.

`frontend/src/services/ws/latestFrameCache.ts` already draws exactly that line, and states it as a
membership rule in its header. **Latest-state, replace-semantics** frames are those "whose consumers
read the whole frame as the CURRENT state (each frame fully supersedes the last)"; the allowlist at
`:28-37` includes `COB_SNAPSHOT`, the order-book snapshot, alongside `DELTA`, `SVI` and
`REGIME_UPDATE`. It **excludes** "genuinely per-event / ACCUMULATING streams (TRADE / PRICE_TICK /
UOA / LARGE_TRADE*  …)", where "a fresh subscriber must build up from the ring / history, not from
one stale frame".

A heatmap column is a `COB_SNAPSHOT`-class frame by that same test: each column fully supersedes the
last for its index. So the coalescing policy needs no new *argument*, only new *code*: a bounded
mailbox per topic that keeps the newest frame of a replace-semantics type and discards what it
supersedes, sitting between the worker's decode and its `postMessage`.

### 31.4.2 The §9 wire format cannot back the typed-array view it claims

Also found by the Codex leg, also confirmed by execution rather than argument. §9 specifies the
column payload as a sparse array of `(row: u16, qty: u16, orderCount: u8)` and justifies the custom
format on the grounds that it "decodes into a `Uint16Array` view with **zero parsing**".

**It cannot.** That record is five bytes, so record `n` begins at byte `5n`, and a `Uint16Array`
view requires a byte offset that is a multiple of two. Verified directly:

```
record 0  offset  0  -> Uint16Array OK
record 1  offset  5  -> THROWS: start offset of Uint16Array should be a multiple of 2
record 2  offset 10  -> Uint16Array OK
record 3  offset 15  -> THROWS
```

Every odd record is unreachable as a view, so the format as written forces exactly the per-field
parsing it was chosen to avoid. The reasoning for a custom binary frame over MessagePack, Protobuf
and FlatBuffers is unaffected; the specific layout is wrong.

**Two fixes, and the second is better.** Padding to a six-byte stride (`u16 row, u16 qty, u8 count,
u8 pad`) restores alignment at a cost of one wasted byte per level. Better is **separate numeric
planes**: all rows, then all quantities, then all counts, each contiguous. That gives one aligned
typed-array view per plane with no padding, and it is also the layout the GPU wants, since a
contiguous plane uploads straight into a texture without a gather step. §9's `RESYNC` flag, version
byte and header are unaffected either way.

**One collision the operator should see.** The brief's trade-retention half is currently moot for
this surface, by the operator's own later ruling. §11 records trade bubbles as out of scope
(2026-08-10) and notes that descoping them removed "the one overlay that needed per-event fidelity
rather than sampled state, and with it the separate trade-retention path in the worker". The
retention path returns if and only if bubbles return. That is a scope decision, not an architecture
one.

### 31.5 What §4 to §14 got right, recorded so it is not re-litigated

Checked and left alone: the WebGL2-over-WebGPU ruling and its 8 MB / 80 KB/s sizing (§4); the ring
texture as the core, and the `ChartEngine` single-canvas blocker with B1 as the way through (§5);
the six-level LOD pyramid with time-weighted mean and max in one `RG16UI` texture, and one monotonic
column index shared by live and history (§6); the custom binary frame over MessagePack, Protobuf and
FlatBuffers for the column stream, with MessagePack retained for control frames (§9); the failure
matrix, and specifically the `RESYNC` scar rather than interpolation (§10); the ladder on the right
with a widened gutter, and the three palettes (§11).

**§13's open questions are still open**, and three of them are operator calls rather than technical
ones: whether B1's separate surface is accepted (§13.3), where the heatmap lives (§13.6), and
whether the POC runs on ES or GC (§13.5). §13.7, whether `feeds/nats_feed.py` still needs its MBO
subscription once the bridge owns a book, is a replace-do-not-accumulate obligation and needs its
own dependency check.

### 31.6 There is already a liquidity heatmap in this codebase, and it is the COB source

Confirmed 2026-08-12, following the Codex leg's F14 dependency trace. This was missed by every
earlier pass, including §1's "what the project already supports".

`src/booksmart/indicators/liquidity/heatmap.py` describes itself as a "Liquidity Heatmap engine,
rolling frame buffer with persistent zone analytics", maintaining "a time-indexed ring buffer of
depth snapshots (DepthFrames)" and coordinating a clusterer and a marker detector. Its docstring
ends "No plotting. All output feeds the ContextEngine for signal generation."

**So the server-side time-indexed ring of depth frames that §6 and §9 propose to build already
exists and runs in production.** It has no renderer. The GPU heatmap is therefore a renderer for a
pipeline that already runs, not a new pipeline, and §15's effort estimate should be revisited on
that basis.

It is also the source of the frontend's COB overlay: `heatmap.py:445` and `:465` call
`build_cob_snapshot`, which becomes the `COB_SNAPSHOT` event that `frontend/src/features/chart/
overlays/cob.ts` renders as right-aligned resting-size bars.

*Not measured and it matters:* those DepthFrames are sized and retained for signal generation, not
for a 50 ms display. Frame interval, ring depth and price resolution all need reading before any
plan assumes reuse. Reuse is a hypothesis here, not a finding.

**The MBO dependency, traced end to end.** `main.py:5958` calls `heatmap.on_mbo_event(event.action)`
passing **only the action string**, and `heatmap.py:160-161` forwards it to the marker's counter.
Nothing reconstructs a book from MBO: the aggregate `OrderBook` at `main.py:5954` is fed by both
`process_mbo_event` and the MBP `OrderBookSnapshot` branch. MBO's sole unique output downstream is
the add/delete/modify tally that `dynamics.py:575` emits as `mbo_event_counts_last_interval` and
`prompt_builder.py:1612` renders into the prompt.

**This strengthens F3 toward MBP.** The Python side already merges both streams into one book, and
removing MBO would cost exactly one prompt field, which must be explicitly retired or replaced with
an MBP level-change metric in the same change rather than silently dropped.

### 31.7 The delta profile needs no new data, and the gutter contention has a resolution

`frontend/src/features/chart/overlays/vpProfile.ts:108-109` already computes `buy` and `sell`
separately from `bar.bidVolume` and `bar.askVolume`, and spreads each side through the bin grid
independently. The delta profile is therefore a rendering change to an existing overlay, not a new
data path.

**Corrected 2026-08-13 by ruling F12c.** This section originally concluded that "a split buy/sell
profile with a total behind it" was the cheap change. The data-path finding survives; the design does
not. The operator ruled that **the volume profile draws total volume only**, with no buy against sell
split in any form, because the delta profile already answers that question and drawing it twice spends
the gutter twice on one fact. The overlay keeps computing the two sides apart, since `seed_bar`
spreads each side separately and their remainders divide differently, so the profile renders
`buy + sell` per bin rather than spreading a pre-summed total. The delta profile is the consumer that
needs the two sides kept apart.

**Three surfaces want the right-hand strip, and two of them are the same information:**

| surface | quantity | time base |
|---|---|---|
| heatmap newest column | resting size | now |
| `cob` bars | resting size, filtered to significant blocks | now |
| volume / delta profile | traded volume | session |

*Proposal, operator brainstorm 2026-08-12, not yet ruled:* drop the `cob` bars from the gutter,
let the heatmap's newest column carry that job, and give the freed gutter to the delta profile.
The `cob` "RESTING {size}" chips survive as a hover readout rather than permanent bars. Named
levels only on the axis, with VAH, VAL and POC extending across the plot.

This also supersedes §11's instruction to widen the gutter to `GUT + 90` for a DOM ladder. The
gutter already holds `cob`, and a full DOM ladder duplicates the heatmap's rightmost column: it adds
readable precision, not information. Precision belongs in a hover readout.

The profile itself is a separate sprint and can ship before, after or without the heatmap. What the
heatmap work needs from it is the space allocation above, not the implementation.

---

## 32. The existing liquidity pipeline, the iceberg package and stack/pull, checked against source (2026-08-12)

§31.6 recorded that a server-side depth ring already exists. Three operator claims about the
surrounding code were then put up for fact-check. Recorded here is what the source says.

### 32.1 "Orders of magnitude simpler" is not accurate on resolution, and reuse still fails

`src/booksmart/indicators/liquidity/config.py:19-25`:

```python
frame_interval_ms: int = 100
buffer_minutes: int = 60
max_frames: int = 36000
tick_size: float = 0.10
depth_levels: int = 3000
```

| Property | Existing pipeline | Study proposes | Ratio |
|---|---|---|---|
| Time resolution | 100 ms | 50 ms | existing 2x coarser |
| Retention | 60 min | 102 s live ring | existing 35x richer |
| Depth | 3000 levels | 1024 rows | existing deeper |

*Measured.* On the three numbers that would make it simpler it is equal-or-richer on two. The
"orders of magnitude" framing does not survive.

**What does disqualify reuse is structural.** (1) `DepthFrame` (`heatmap.py:36-45`) holds
`bid_levels: dict[float, int]` per frame, so the buffer is 36,000 Python dicts where a renderer needs
a fixed price-by-time integer grid uploadable to a texture in one call. (2) `self._frames` (`:76`) is
private and no consumer reads it; every consumer reads derived analytics, and `build_cob_snapshot`
(`:445`, `:465`) emits current top-of-book blocks, not a time series. (3) Its own docstring says
"No plotting" and its purpose is zone characterisation for `ContextEngine`; sampling enough to
characterise a zone is not the same obligation as emitting every column in order with no gaps.

**Revision to §31.6's flagged caveat.** §31.6 left §15's effort estimate and the "C# book and sampler
is the largest new component" claim unverified. Having read the parameters: the C#-side estimate
stands, because this pipeline is Python and downstream of NATS and does not remove the grid sampler.
What it removes is the research half. 100 ms / 60 min / 3000 levels is a prior choice by someone
solving a nearby problem, which is a data point rather than a guess.

### 32.2 Persistence: the LOD tiles are a real improvement, bounded to shape

*Mechanism.* `_frames` is 60 minutes in RAM and dies with the process, so a restart costs an hour of
history and nothing older than an hour is answerable at all. The §6 pyramid requires sealed immutable
tiles on disk to serve zoom; those same tiles make historical depth queryable for machine analysis at
no extra cost.

*Bound, and the reason F11 divides the two rulers:* tiles hold time-weighted mean and max per texel,
not raw frames. This improves persistence for **shape over time**, not for **exact state at an
instant**. Any analytic needing the exact per-price dict will not recover it from a tile.

### 32.3 Iceberg: dormant and over-built are confirmed; the academic-paper origin is not attested

* *Confirmed.* `src/booksmart/indicators/iceberg/__init__.py:1` reads
  `"""Dormant iceberg detection and prediction package."""`. Not imported by `main.py`, not named in
  any `config/templates/*.yaml`. 3,472 lines across assembler, detector, estimator, evaluation,
  prediction.
* *Confirmed by structure.* Largest files are `assembler/match_event_assembler.py` (538),
  `detector/native/fsm.py` (355), `types.py` (290), `detector/synthetic/tranche_dag_builder.py` (273).
  A per-order finite state machine, a tranche DAG builder, and an `evaluation/` subpackage carrying
  `ClassificationMetrics`, `EvaluationReport` and `PerMethodPair`. That is the shape of a research
  harness comparing detection methods, not of an indicator emitting a marker.
* *Not measured and it matters:* the claim that it derives from an academic paper. A grep of the whole
  package for `paper|et al|arxiv|journal|doi|academic|cite` returns nothing. The code carries no
  citation, so the origin is not recoverable from the repo. Recorded as operator recollection.

**Consequence for a rebuild.** The old package identifies individual iceberg orders and predicts
remaining size. The heatmap marker needs only "this level refilled after being consumed, N times".
That is a detector, not a predictor, and it needs no per-order FSM. Rebuild scope is one detector.

### 32.4 stack/pull cannot separate a cancel from a fill, and that is the whole of spoof/pull's value

`indicators/liquidity/dynamics.py:205-221` is a per-price aggregate volume delta over a window:

```python
delta = vol_now - vol_old
if delta > 0: acc.stacking_count += 1
else:         acc.pulling_count += 1
```

and `:275-280` maps it to a direction:

```python
dominant = "STACKING" if acc.net_impact > 0 else "PULLING"
side = "SELL" if price > self._last_mid_price else "BUY"
if side == "BUY":
    implication = "BULLISH" if dominant == "STACKING" else "BEARISH"
```

*Confirmed.* No order identity is required, which is why it runs on MBP. It inherits MBP's one blind
spot: aggregated size falling cannot distinguish a cancel from a fill. `dynamics.py` contains no
trade cross-reference; the single `fill_pct` occurrence at `:493` is window completeness
(`sample_count / trend_shift_lookback_frames`) and is unrelated to order fills.

**SURFACED, not patched** (project rule: bugs are surfaced with root cause, the operator decides).
A bid bought through and a bid whose owner cancels both register as `PULLING`, and `:279` labels both
`BEARISH`. These are opposite events: a bid consumed by aggressive selling was defended and absorbed;
a bid withdrawn before trade was never real. **Root cause:** `_accumulators` are keyed on price and
fed only from `bid_levels` / `ask_levels` deltas, so no trade at that price can enter the
calculation. This is the limit of an MBP-only measure, not a coding error. A cheap correction exists
that needs no MBO, in 32.5.

**Prerequisite shipped 2026-08-12, `959643e`: the mid a marker was labelled from is now stored.** The
`side` line quoted above is a boundary test against `self._last_mid_price`, and until now the row
written to `liquidity_dynamics` carried the answer without the input. Any relabelling of history, which
is what replacing this four-way label with the five states in 32.5 requires, has to redo that boundary
test, and it cannot. Recovering the mid afterwards by joining `minute_bars` on timestamp does not
rescue it: markers cluster near the touch, so the join's error is centred exactly on the boundary that
decides the answer, and the rows it gets wrong are precisely the rows the relabelling is about.

The stored value is read from the same attribute in the same expression that produced the stored
`side`, so the two cannot disagree. Migration 0030 adds the column and **has not been applied**
(`alembic current` reports `0029 (head)`), which makes this a hard deploy ordering constraint: the
migration must land before any image carrying the writer, or every insert into `liquidity_dynamics`
fails. This does not fix 32.4; it stops the fix from being unavailable later.

### 32.5 Ruling the spoof/pull complexity question: buy pull-without-fill, not "spoof detection"

As a separate indicator, spoof/pull does not earn its complexity; as the correction to 32.4 it does,
and it is the same work. The valuable primitive is **pull-without-fill**, reachable two ways:

| Route | Mechanism | Cost | Failure mode |
|---|---|---|---|
| Cheap | size fell at price P this window AND no trade printed at P this window | MBP + trades already on the wire | wrong when a level both fills and cancels inside one window |
| Exact | MBO DELETE with no matching execution | needs order identity and the MBO path | none of substance; costs the MBO dependency |

*Recommendation, following grow-in-layers and the operator's stability priority:* build the cheap
route first as a correction inside the existing stack/pull, and take the MBO route only if the cheap
one proves the signal worth sharpening.

### 32.6 Consequence for F3: all three markers are reachable without MBO

| Marker | Data required | Needs MBO |
|---|---|---|
| Absorption (level consumed, price does not pass through) | MBP depth + trades | no |
| Refill / iceberg (consumed and restored repeatedly) | MBP depth + trades | no |
| Pull-without-fill | MBP depth + trades (cheap); MBO (exact) | not for v1 |

This narrows F3 materially. §31 and the register both treated MBO as the hybrid's load-bearing half.
It is not: MBO's remaining unique contributions are queue position and exact per-order cancels,
neither of which any v1 marker consumes. The hybrid stays the target, but MBO becomes optional, so
**a degraded MBO stream changes nothing on the chart** rather than degrading the markers. That is the
stability property earned structurally instead of promised, and it is the strongest argument yet for
the §30 stability rule that MBP alone draws the texture.

---

## 33. F3's deciding measurement: source side answered, wire side blocked (2026-08-12)

The single measurement named as decisive for fork F3 is **how many price levels an MBP
`SNAPSHOT_IMAGE` carries**. It was attempted on 2026-08-12. Half of it is now answered from source
and is a result on its own; the other half is blocked by a live production outage unrelated to this
work, recorded at 33.4.

### 33.1 The MBP wire contract, read off the bridge source

All four *confirmed*, each against the file and line named.

1. **Codec is MessagePack with integer keys, not JSON.**
   `services/rithmic-bridge/src/Nats/NatsPublisher.cs:293` is
   `data = MessagePackSerializer.Serialize(tick);` inside `EnqueueTick`, which is what `PublishMbp`
   calls at `:181-184`. JSON is used only for `rithmic.status` and history. Decode with
   `msgpack.unpackb(msg.data, raw=False, strict_map_key=False)`.

2. **Field map**, from `Models/NormalizedTick.cs`: `0`=Type (4=MBP), `1`=Symbol, `2`=Exchange,
   `3`=Ssboe, `4`=Usecs, `9`-`12`=legacy top-of-book, **`19`=MbpBidPrices (double[]),
   `20`=MbpBidSizes (int[]), `21`=MbpAskPrices (double[]), `22`=MbpAskSizes (int[]),
   `23`=MbpUpdateType (byte)**, `24`=OpenInterest.

3. **The snapshot flag survives normalization.** `Rithmic/MessageRouter.cs:295`:
   `MbpUpdateType = book.HasUpdateType ? (byte)book.UpdateType : (byte)0,`
   An earlier grep of `MessageRouter.cs` for "snapshot" found nothing only because the enum is cast
   to a byte and never named. From `Proto/order_book.proto`: 1=CLEAR_ORDER_BOOK, 2=NO_BOOK,
   **3=SNAPSHOT_IMAGE**, 4=BEGIN, 5=MIDDLE, 6=END, 7=SOLO. Key `23 == 0` means the optional
   protobuf field was absent, not that it was a snapshot.

4. **The bridge does not truncate depth.** `MessageRouter.cs:253-268` (`HandleMbp`) copies
   `Math.Min(book.BidPrice.Count, book.BidSize.Count)` levels per side, with no cap and no `Take(N)`.
   **Depth on NATS is depth from Rithmic.** This removes a whole class of doubt about F3: whatever a
   snapshot carries, the bridge forwards all of it.

**Two source defects found while reading, SURFACED not fixed.**

* `MessageRouter.cs:258` comments "Filter out zero-price or zero-size entries to minimise payload."
  The loop beneath it does **no filtering**; it copies every index. The comment is wrong. A probe must
  therefore count levels twice, raw array length and non-zero, because a raw length may be padded.
* `MessageRouter.cs:257` comments "Rithmic sends up to ~10 per side". §22.1 measured a running max of
  921 / 734 / 1557 levels per side on ES / GC / NQ. Either the comment is wrong or those maxima are
  cumulative rather than per-message. *Not measured and it matters:* this is the same ambiguity the
  headline number would settle.

### 33.2 Why the prior captures cannot answer it offline

`scripts/probe_mbo_load.py` keeps `mbp_max_levels` per symbol (`:67`) and `mbp_update_types` (`:65`)
as two **separate, never-joined** counters, so §22.1's per-side maxima cannot be attributed to
`SNAPSHOT_IMAGE`. §30.4 already said as much, marked "almost certainly", which was an inference.
The `docs/bench0-*.jsonl` captures hold per-second message counts with no `update_type` field, so
there is nothing to re-analyse. The measurement genuinely requires live traffic.

### 33.3 The probe is written and waiting

`scripts/probe_mbp_depth.py`. Read-only; it subscribes and never publishes. It streams every record
to disk line-buffered, writes a progress row every `--interval` seconds carrying the running max, and
writes each deep frame the moment it arrives. Run when the feed is live:

```
python scripts/probe_mbp_depth.py --seconds 300 --interval 30 --out mbp_depth_raw.jsonl
```

Per §22.2 a snapshot arrives on every subscribe and resubscribe, so the first MBP frame per symbol
after a resubscribe should carry `update_type=3` and the answer lands within seconds of the feed
returning.

### 33.4 The blocker: the feed has been dark since 06:29 UTC

*Measured 11:38 UTC 2026-08-12.* A 30 second sniff of `>` on NATS returned exactly one subject,
`rithmic.status`, six times. Nothing else at all. The bridge's own counters agree: `mbp_count=0`,
`mbo_count=0`, `trade_count=0`, `bbo_count=0`, `symbol=''`, alongside `state='STREAMING'`,
`heartbeat_rtt_ms=35.5`, `reconnects=0`, `uptime_seconds=18529`. So the Rithmic link is healthy and
the bridge simply holds no subscription. `nats_dropped_ticks=0` and `nats_publish_errors=0` confirm
there was nothing to publish rather than a publish that failed.

Root cause is a boot-order race in production, unrelated to this study and recorded in full in the
report to the operator rather than here. The consequence for F3 is only this: **the deciding
measurement is one command away and cannot run until the feed returns.**

### 33.5 What this does to F3 in the meantime

The source-side result is not neutral. Before it, two live doubts sat under the MBP option: that the
bridge might drop the snapshot marker, and that it might truncate depth on the way to NATS. Both are
now closed, and both closed in MBP's favour. What remains open is a property of the exchange feed
rather than of this codebase, which is a better place for the remaining risk to sit.

Combined with §32.6, which showed every v1 marker reachable without MBO, the MBP-first reading is now
supported on both halves it was previously only assumed on. F3 is not ruled here, because the
snapshot depth number is still the honest deciding evidence and it is still unmeasured.

---

## 34. MEASURED: MBP is an incremental per-price stream, not a levels snapshot stream (2026-08-12)

The single most consequential measurement in this study so far, and it corrects §22 and the framing
of F3 that every later section inherited.

### 34.1 The measurement

*Measured 2026-08-12, roughly 11:58 to 12:02 UTC, on the live feed, all three products.* Two captures,
90 s and 45 s, subscribing to `rithmic.mbp.>` and decoding every message.

**Every MBP message carries at most ONE price level per side.** Across 6,504 messages in the 45 s
capture and 12,219 in the 90 s capture, `max raw levels a side` is **1** for every product and every
update type, without exception.

The 45 s distribution, complete and untruncated:

| Symbol | update_type | messages | max levels a side |
|---|---|---|---|
| NQU6 | SOLO | 1654 | 1 |
| GCZ6 | SOLO | 1385 | 1 |
| ESU6 | SOLO | 1108 | 1 |
| GCZ6 | BEGIN | 660 | 1 |
| GCZ6 | END | 660 | 1 |
| NQU6 | BEGIN | 388 | 1 |
| NQU6 | END | 388 | 1 |
| ESU6 | BEGIN | 93 | 1 |
| ESU6 | END | 93 | 1 |
| ESU6 | MIDDLE | 46 | 1 |
| GCZ6 | MIDDLE | 21 | 1 |
| NQU6 | MIDDLE | 8 | 1 |

A representative payload, verbatim, at 85 bytes:

```
type=list len=25
  [0] 4            (Type = MBP)      [11] 29855.0   [12] 1   (legacy top-of-book)
  [1] 'NQU6'  [2] 'CME'              [19] []        [20] []  (bid prices / sizes: EMPTY)
  [3] 1786536141   [4] 479589        [21] [29855.0] [22] [1] (ask prices / sizes: ONE)
                                     [23] 7         (update_type = SOLO)
```

Within each message the side distribution is roughly `bid_nonzero=0 ask_nonzero=1` or
`bid_nonzero=1 ask_nonzero=0` in nearly equal share, with a third bucket at `0/0` (a price whose size
went to zero, that is a delete) and a single message in each 90 s capture carrying both sides.

**Two structural facts follow.**

* `BEGIN` / `MIDDLE` / `END` frame a multi-update transaction, and the counts balance exactly:
  GC 660/660, NQ 388/388, ES 93/93. `SOLO` is a single-update transaction. So the stream carries
  atomicity information, and a reconstructor should apply a BEGIN..END group as one unit.
* **No `SNAPSHOT_IMAGE`, no `CLEAR_ORDER_BOOK`, no `NO_BOOK` appeared in either capture.** Both
  captures began after the subscribe. Per §22.2 the snapshot fires on subscribe and resubscribe, so a
  steady-state capture cannot contain one by construction.

**The wire format is a MessagePack ARRAY, not a map.** `MessagePackSerializer.Serialize(tick)` on a
`[Key(n)]`-annotated type emits a positional array, so index equals key and there are no key bytes on
the wire. This corrects §33.1 item 2, which described the field map as "integer keys" and implied a
map. It also silently breaks any decoder written against a dict, which is exactly how the first probe
attempt produced 3.4 MB of `TypeError: '<' not supported between instances of 'str' and 'int'` and
zero data.

### 34.2 What this corrects

* **§22's "routine MBP update at TWO price levels" is wrong.** It is one price on one side. The two
  was most likely a count of the bid and ask arrays rather than of levels.
* **`MessageRouter.cs:257`'s comment "Rithmic sends up to ~10 per side" is wrong** for routine
  updates, which never exceed one.
* **§22.1's running maxima of 921 / 734 / 1557 levels per side cannot be per-message.** No single
  message exceeds one level. They are cumulative maxima over a reconstructed book. §30.4 suspected
  this and marked it "almost certainly"; it is now settled from the other direction.

### 34.3 What this does to F3, which is a bigger change than it first looks

The study, and every section built on it, treated MBP as *aggregated price levels you can read a book
off* and MBO as *deltas you must reconstruct a book from*. **That distinction is false.** Both are
delta streams. The real difference is what they are keyed on and what they can be seeded from:

| | MBO (template 160) | MBP (template 156) |
|---|---|---|
| Unit of update | one order | one price level |
| Key space | order ids, unbounded, churns | prices, small, stable |
| Book reconstruction | required | **required** |
| Transaction framing | none observed | BEGIN / MIDDLE / END, balanced |
| Seed on connect | **none** (§24: enum has only NEW/CHANGE/DELETE) | `SNAPSHOT_IMAGE` on subscribe |
| Resync after reconnect | impossible without a full re-send | snapshot on resubscribe |

So MBP's advantage over MBO is **not** that it avoids reconstruction. It is that reconstruction is
cheaper (small stable key space), atomic (transaction framed), and above all **recoverable** (there
is something to resync from). MBO has none of those, which is what §27's orphan work was circling.

This strengthens the MBP-first reading rather than weakening it, but it moves the argument onto
honest ground and it raises the cost estimate: a price-keyed book reconstructor with BEGIN..END
transaction handling is real work that §15 did not budget, on either side of the fork.

**It also promotes the snapshot depth question from "decisive" to "load-bearing".** The snapshot is
now known to be the *only* seed for the book. If it is shallow, a reconstructor can never know the
deep book except by waiting for an update to touch every price, which for far levels may be never.
That measurement remains unmade: it requires catching a resubscribe, which requires publishing to
`rithmic.command`, which is an operator decision.

### 34.4 Probe

`C:\Users\Tatenda Bwerinofa\.claude\jobs\daa1c241\tmp\mbp_depth.py`, read-only, subscribes only.
Decodes the positional array, tallies level counts and update types per symbol, and keeps any frame
exceeding five levels a side. Takes a seconds argument. The earlier
`scripts/probe_mbp_depth.py` is **broken** and should not be trusted: it decodes as a dict and
therefore drops every message.

---

## 35. MEASURED: a duplicate subscribe never reaches Rithmic, so the negative snapshot result is a bridge artefact (2026-08-12)

Operator-authorised. This section exists because a negative result was produced that would have been
badly misread if recorded at face value.

### 35.1 The measurement

*Measured 2026-08-12, on the live feed, after the 11:53:37 UTC recovery subscribe.* Listen first on
`rithmic.mbp.GCZ6.COMEX`, then publish one subscribe command byte-identical to the one the product
itself publishes at boot (`nats_feed.py:331-336`), then record 45 s.

| | |
|---|---|
| GCZ6 MBP messages in the 45 s after the publish | 5,075 |
| `SNAPSHOT_IMAGE` (update_type 3) | **0** |
| `CLEAR_ORDER_BOOK` + `NO_BOOK` (1, 2) | **0** |
| SOLO / BEGIN / END / MIDDLE | 2,689 / 1,190 / 1,190 / 6 |

BEGIN and END balance exactly again, 1,190 each, which reproduces §34's transaction-framing result on
an independent capture.

### 35.2 The explanation, from source, and it is not a Rithmic behaviour

`SubscriptionManager.cs:67-78`, verbatim:

```csharp
    public async Task SubscribeMarketData(string symbol, string exchange, CancellationToken ct)
    {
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
            return;
        }
```

`GCZ6:COMEX` entered `_activeSubscriptions` at 11:53:37, when the recovery subscribe was accepted;
that acceptance is proved independently by the feed resuming at that moment. Every later identical
subscribe is therefore a duplicate, `Add` returns false, and the method returns before it ever builds
a `RequestMarketDataUpdate`. **Rithmic was never asked, so no snapshot could arrive.** The result says
nothing whatever about whether Rithmic sends snapshots.

The `_log.Debug` line that would have confirmed this from the log side is suppressed: `Program.cs:11`
configures `.MinimumLevel.Information()`, and a scan of 3,000 recent bridge lines returns no
Debug-level record of any kind. Its absence is not evidence either way. The source read is the
evidence.

### 35.3 What this corrects in §22.2

§22.2 states that a snapshot arrives "on every subscribe and resubscribe". The resubscribe half is
**false as written**. The corrected form:

> A `SNAPSHOT_IMAGE` arrives on every subscribe the bridge actually forwards, which is the first
> subscribe for a given symbol on a given Rithmic connection. A duplicate subscribe on a live
> connection is absorbed by the bridge and produces nothing.

### 35.4 The reconnect path is sound, and it is a real and frequent snapshot source

This is the part that turns the finding from a defect into a design note. `SubscriptionManager.cs:279-287`:

```csharp
    public void ClearAll()
    {
        lock (_subsLock)
        {
            _activeSubscriptions.Clear();
            _activeMboSubscriptions.Clear();
        }
```

and `ResubscribeFuturesAsync` (`:296-313`) replays from `_desiredFutures`, which deliberately survives
`ClearAll`. So on a reconnect the dedupe set is wiped and every desired symbol gets a genuine fresh
subscribe, which does reach Rithmic. The dedupe is scoped to one connection on purpose, and the
doc comment at `:273-277` says so.

Consequence for the heatmap design, and it is a favourable one: **in production a fresh snapshot
already arrives after every bridge reconnect.** The soak measured 299 reconnects, so snapshots are not
rare events that a design has to engineer around; they are routine and have simply never been
captured. A reconstructor's resync path is therefore exercised often, which is good for reliability
and bad for anyone assuming reconnects are exceptional.

### 35.5 Two incidental results from the same capture

* **`tick_size = 0.10` for GC is corroborated on the wire.** Prices run 4467.4 to 4494.0 in 0.1
  increments, matching `liquidity/config.py`'s `tick_size: float = 0.10` rather than the 0.1 being a
  display convention.
* **A price-level delete is encoded in band as a zero size, not as an absence.** A representative
  frame is `bid=[(4467.400000000001, 0)]`. The reconstructor must treat size 0 as "remove this price",
  and must not treat a zero-size entry as a level worth storing. The float shows the prices arrive as
  IEEE doubles, so a reconstructor keyed on the raw double will scatter keys; key on integer ticks.
* **The per-product message rate is not stable.** GC alone ran 2,726 MBP messages per 45 s in the
  §34 capture and 5,075 per 45 s here, a factor of 1.9 within about fifteen minutes and both inside
  the same pre-open window. Any frame or bandwidth budget must be sized on a peak, not on a single
  sample. This reinforces BENCH 4 rather than replacing it.

### 35.6 Three routes to the snapshot depth measurement, ranked

**(a) Subscribe a symbol that is not currently subscribed. Recommended.** A symbol absent from
`_activeSubscriptions` takes the real path, so Rithmic is asked and the snapshot arrives. The safety
argument, each part checked rather than assumed:

* `CommandListener.cs:96` gates MBO on `data_types`, so omitting `"mbo"` subscribes market data only.
* `feeds/bars/feed.py:126` subscribes to the exact subject `rithmic.bars.live.{symbol}.{exchange}`,
  not a wildcard, so a foreign symbol's live bars reach no subscriber. Core NATS discards them.
  **`minute_bars` cannot be contaminated**, which was the one risk worth checking given that the
  history pool holds one contract per product.
* Nothing in the product pipeline consumes `rithmic.*.{foreign symbol}.*` either, for the same reason.
* Fully reversible: `unsubscribe` removes the key from both `_activeSubscriptions` and
  `_desiredFutures` (`:144-145`), so it does not survive a reconnect.
* The live GCZ6, ESU6 and NQU6 feeds are untouched throughout.

The residual cost is one extra Rithmic market-data subscription for the duration of the capture.

**(b) Wait for a natural reconnect.** Free and completely passive, and by §35.4 it will happen. The
cost is that it needs a standing capture running to catch an unpredictable moment.

**(c) Unsubscribe then resubscribe GCZ6.** Would work, and briefly stops the live GC feed. Not during
the session, and route (a) makes it unnecessary.

### 35.7 Why this measurement stays load-bearing

Unchanged from §34.3, and now sharper. §34 established that MBP is a delta stream and that the
snapshot is the **only** seed for the book. §35.4 establishes that the seed is re-delivered on every
reconnect, so the resync story is healthy. What is still unknown is the seed's **depth**: if
`SNAPSHOT_IMAGE` carries only a top-N band rather than the full book, then after every reconnect the
deep book is unknown until an update happens to touch each far price, which for far levels may be
never. That directly bounds what a heatmap can honestly render above the fold after a reconnect, and
it is the F3 input that is still missing.

---

## 36. MEASURED and DECISIVE: the MBP snapshot is the full book, in ONE message, for 20 KB (2026-08-12)

F3's deciding input. Operator-authorised, run on a fresh symbol so it took the real subscribe path
rather than §35's dedupe short circuit.

### 36.1 The measurement

*Measured 2026-08-12 on the live feed.* Fresh subscribe to `MESU6:CME` (Micro E-mini S&P, front
month, chosen because it is deep and is not one of the three product symbols), market data only, no
MBO, 180 s, then unsubscribe. 30,454 MBP messages.

| update_type | messages | max raw levels a side |
|---|---|---|
| SOLO | 23,743 | 1 |
| BEGIN | 3,123 | 1 |
| END | 3,123 | 1 |
| MIDDLE | 464 | 1 |
| **SNAPSHOT_IMAGE** | **1** | **1,429** |

BEGIN and END balance exactly again (3,123 each), a third independent confirmation of the transaction
framing.

### 36.2 The snapshot is one message, and it is the one message type that carries many levels

This **extends** §34 rather than contradicting it, and §34's wording needs the qualifier:

> §34's "every MBP message carries at most ONE price level per side" is true of every **routine**
> update, across 48,000-plus messages now. It is false of `SNAPSHOT_IMAGE`, which carries the entire
> book in a single message. §34 could not have seen this: both its captures began after the subscribe,
> so by construction no snapshot was in them.

A reconstructor must therefore handle two shapes on the same subject: a one-level delta and a
whole-book image. That is a small amount of extra code, and it is much better news than the
alternative, because there is no multi-message burst to assemble, order, or time out on.

### 36.3 The snapshot is the FULL book, not a top-N band

| | |
|---|---|
| snapshot distinct BID prices | 1,429 |
| snapshot distinct ASK prices | 619 |
| prices ever touched in the following 180 s | bid 1,464, ask 629 |
| peak live levels a side during the window | 1,454 |
| snapshot bid range | 1.0 to 7,776.75 |
| snapshot ask range | 7,777.0 to 14,824.0 |

The snapshot holds 97.6 % of every bid price the delta stream touched over the next three minutes,
and the small remainder is explained by price drifting up during the window (the book's bid maximum
ends at 7,782.5, above the snapshot's 7,776.75). There is no round-number signature: 1,429 and 619 are
not 10, 20, 50 or 100, so no fixed cap is being applied.

The price span is the strongest evidence. Bids run from **1.0** and asks to **14,824.0** on an
instrument trading near 7,780. That is consistent with the whole resting depth of market, including
far-from-market lottery orders, rather than any banded or truncated subset.

**So the seed is complete.** The concern raised in §34.3 and §35.7, that a shallow seed would leave
the deep book unknowable after a reconnect, does not arise. This is the single most favourable result
in the study so far.

> **Do not rely on that sentence as written. See §37.5 and §46.2.** It rests on one instrument, and on
> a comparison that used the same stream on both sides, which cannot exclude a cap shared by the image
> and the deltas. §37.5 states the narrower claim that survives. §46.2 supplies the independent
> cross-product control §37.6 asked for, and the completeness conclusion now rests on that instead.

### 36.4 What it costs, which is almost nothing

| | |
|---|---|
| snapshot size on the wire | 20,562 bytes, one message |
| bytes per level | about 10 |
| latency from subscribe to snapshot | 0.625 s |
| routine delta rate, one instrument | 169 messages/s (30,454 in 180 s) |

A 20 KB full-book seed delivered in one message under a second is cheap enough that resync cost can
be dropped from the risk register. **That last clause is withdrawn outright, see §37.5:** §37.2 and
§37.3 are precisely that cost, and §46.3 adds a case where a subscribe returns no snapshot at all.
The 169/s delta rate on a deep, liquid instrument is the number
that matters for the frame budget, and it should be read alongside §35.5's finding that per-product
rates swing by a factor of two within minutes.

### 36.5 Corrections this forces, one of which is a latent trap

* **`MessageRouter.cs:257`, "Rithmic sends up to ~10 per side", is wrong by a factor of 143.** The
  code is fine; it copies `book.BidPrice.Count` with no cap. Only the comment misleads.
* **`MessageRouter.cs:258`, "Filter out zero-price or zero-size entries to minimise payload",
  describes something the code does not do, and MUST NOT do.** Read `:259-276`: every entry is copied
  unconditionally. That is correct, because §35.5 established that **size 0 is the delete encoding**.
  A tidy-up that made the code match its own comment would silently discard every delete, and a
  reconstructed book would then only ever grow. Recorded as a defect in the comment, not patched, per
  the standing rule that bugs are surfaced rather than fixed autonomously. It is the comment that
  should go, not the behaviour.
* **§22.1's running maxima of 921 / 734 / 1,557 levels a side are now explained and are the right
  order of magnitude.** They are reconstructed-book maxima, as §30.4 and §34.2 suspected, and 1,454
  peak on MES sits squarely among them.

### 36.6 What it means for the renderer, which is the actual subject of this study

Three consequences, all favourable, and one constraint.

* **The visible fraction of the book is tiny, which is the premise the original brief rested on.**
  The book spans 1.0 to 14,824.0, roughly 59,000 ticks at MES's 0.25. A chart shows a few hundred
  ticks. So a renderer whose cost scales with visible screen area rather than book size is not merely
  an optimisation here, it is the difference between two and three orders of magnitude of work. The
  brief's instinct was right.
* **`depth_levels: 3000` in `liquidity/config.py` is adequate**, with peak observed depth 1,454 a
  side. Not comfortable by a wide margin, but not a live constraint either. *(Rests on one pre-open
  peak on one micro contract, see §37.5. §46.2 measures GC, ES and NQ at 15 to 77 levels, far below
  it, so the margin is much wider than this line claims for the products that matter.)*
* **The far tail is junk, and the project already has the machinery to say so.** Bids resting at 1.0
  are not information about where price will go. This is precisely what `verified_band_dollars: 50.0`
  and `distance_clip_dollars: 200.0` exist for, and it is direct empirical support for doctrine 6's
  near-is-trustworthy / far-is-suspect banding, which until now was asserted rather than measured. It
  also independently supports the F16 ruling: a distance term is not a refinement, it is the
  difference between reading the book and reading its noise floor.
* **The constraint is colour scaling.** The book is strongly asymmetric, 1,452 live bid prices against
  581 ask at the end of the window. Any heatmap intensity normalised over the whole book would be
  dominated by the deep low-ball bid tail and would wash out the levels near the money. Normalisation
  must be computed inside the visible or verified band, not over the book. That is a render-layer
  decision this measurement forces, and it belongs in the F15 sampling question.

### 36.7 Probe

`C:\Users\Tatenda Bwerinofa\.claude\jobs\daa1c241\tmp\snapshot_depth.py`. Subscribes a fresh symbol,
unsubscribes in a `finally`, aborts if the symbol is already live (which would make the result
meaningless per §35.2), and compares snapshot depth against the reconstructed book so a thin book
cannot be mistaken for a truncated snapshot. Takes `[SYMBOL] [EXCHANGE] [SECONDS]`.

---

## 37. The F3 ruling was checked before it was made, and it did not survive intact (2026-08-12)

An independent adversarial review was run against §34, §35, §36 and the F3 recommendation before the
ruling was taken. Every finding below was re-verified here against source rather than accepted. Two of
the four reasons given for MBP-first were overstated, one measurement argument was weak, and **a live
production defect was found in the existing MBP path.**

### 37.1 CONFIRMED and decisive: MBP carries no sequence number, MBO does

```
services/rithmic-bridge/src/Proto/depth_by_order.proto:25
    optional uint64  sequence_number  = 112002;   // PB_OFFSET + MNM_SEQUENCE_NUMBER
```

`order_book.proto` (template 156, MBP) has **no** sequence field of any kind; a grep for
`sequence` returns nothing in it, only timestamps. So the two arms of F3 have exactly inverted
integrity properties, and the study had recorded only half of that:

| | MBO (template 160) | MBP (template 156) |
|---|---|---|
| Detect a dropped message | **yes**, sequence gap | **no**, impossible from the wire |
| Repair a corrupted book | **no**, there is no seed | **yes**, `SNAPSHOT_IMAGE` |

This does not by itself flip the fork. Detection without a repair path leaves you knowing the book is
wrong and unable to fix it, which is worse than a repair path you must trigger on a policy rather
than on a signal. But §36's framing, that MBP's recoverability settles the integrity question,
was wrong. It settles half of it and leaves the other half genuinely open.

### 37.2 LIVE PRODUCTION DEFECT: a SNAPSHOT_IMAGE is currently applied as a delta

Not a heatmap-design issue. This is in the running system today. Surfaced, not patched, per the
standing rule.

`src/booksmart/feeds/rithmic/order_book.py:19-23` defines the MBP update types Python knows about:

```python
_MBP_CLEAR = 1
_MBP_NO_BOOK = 2
_MBP_BEGIN = 4
_MBP_MIDDLE = 5
_MBP_END = 6
```

**There is no constant for 3.** `SNAPSHOT_IMAGE` is not a case the Python side knows exists. In
`replace_mbp_levels`, `:148` clears the book only for `_MBP_CLEAR` and `_MBP_NO_BOOK`; a type 3
message matches none of the branches at `:148`, `:162`, `:170`, `:177` or `:186` and falls through to
`:191`:

```python
        self._apply_mbp_updates(bids, asks)
```

which merges the levels into whatever is already there. The full chain, each link verified:

1. The bridge reconnects. `SubscriptionManager.ClearAll()` wipes the dedupe set and
   `ResubscribeFuturesAsync` replays a genuine fresh subscribe (§35.4).
2. Rithmic answers with a `SNAPSHOT_IMAGE`: the whole book, 1,429 levels on the instrument measured
   in §36.
3. Python receives it as an `OrderBookSnapshot` and calls `replace_mbp_levels` at `main.py:5965`,
   the single call site, passing `update_type=event.update_type`.
4. The snapshot is merged into the **pre-restart** book instead of replacing it.
5. Nothing cleared that pre-restart book. The only registered bridge-restart callback is the options
   feed resubscribe (`main.py:2334-2338`); no book clear is wired to restart detection.
6. Any price that existed before the restart and no longer exists **survives indefinitely**, because
   a delete requires an explicit size-0 message for that exact price (§35.5), which will never arrive
   for a price that is gone.

The method is named `replace_mbp_levels` and its one behaviour that would justify the name is the one
it does not implement. The soak measured 299 reconnects, so this fires routinely rather than rarely,
and the resulting book is monotonically accumulating phantom liquidity at stale prices. That is
exactly the failure mode a liquidity heatmap is least able to tolerate and most likely to render
convincingly.

### 37.3 CONFIRMED: two silent loss points, and the code already says what they cost

`nats_feed.py:933-935`, a comment in the existing code:

> Nothing else is replaceable. A trade accumulates into CVD, delta, the volume profile and the SVI
> volume buckets, so a lost one is wrong forever; MBO/MBP carry increments, so a lost one corrupts
> the book.

The two places it can happen:

* **Bridge.** `NatsPublisher.cs:27,35-38` is a bounded channel, capacity 10,000, `FullMode = Wait`.
  `:303-304` uses `TryWrite`, which returns false when full, so the **newest** tick is discarded and
  `IncrementNatsDroppedTicks()` fires. That counter takes no arguments
  (`BridgeMetrics.cs:67`), so it is **global across every symbol and every tick type**: it can tell
  you something was dropped, never that your instrument's MBP stream lost an increment. A second
  silent drop sits at `:293-300`, where a MessagePack serialize failure logs and returns.
* **Python.** `nats_feed.py:168`, `asyncio.Queue(maxsize=50_000)`. On overflow a BBO is shed, and
  everything else evicts the oldest queued event. Drops here are counted **by event type**, which is
  better than the bridge, but still not by symbol.

Combined with 37.1, the position is: an MBP book can be corrupted at two points, and neither the wire
nor the metrics can tell the consumer that its own book is now wrong.

### 37.4 CONFIRMED: `order_count` is fabricated on the MBP path

`order_book.py:224`:

```python
        self._levels[key] = AggregatedLevel(price=price, side=side, total_size=size, order_count=1)
```

Every MBP-fed level reports exactly one order. Any consumer reading `order_count`,
`bid_order_counts` or `ask_order_counts` from an MBP-fed book is reading a constant, not a
measurement. It is not marked as unavailable, it is reported as 1. Anything in the heatmap design
that wanted "how many orders rest here" is unavailable on the MBP arm and currently looks available.

### 37.5 §36 overclaimed, and the better argument was available in the same data

**The weak argument.** §36 concluded "full book, no truncation" from the snapshot's 1,429 bid prices
covering 97.6 % of the 1,464 prices the delta stream touched over the next 180 s. That comparison is
not an independent control: an upstream cap applied to both the image and the updates would produce
the same agreement. The objection is correct and the wording at §36.3 and the register's "No
truncation" must be withdrawn as stated.

**The stronger argument, from the same capture.** The reconstructed live book reached a peak of
**1,454 levels on a side, above the snapshot's 1,429.** If a single cap governed both the image and
the deltas, the live book could not have exceeded the value at which the image was truncated. So a
shared cap at or below 1,429 is excluded by the data. What remains unfalsified is a snapshot-only cap
sitting just above 1,429, which is contrived rather than impossible. Together with the 1.0 to
14,824.0 span, which excludes any near-market top-N band, the corrected claim is:

> The snapshot is not a near-market band, and is not truncated by any cap shared with the delta
> stream at or below 1,429 levels. Whether an absolute snapshot-only ceiling exists somewhat above
> that is unmeasured. For rendering purposes the visible band is a few hundred ticks, far inside any
> such ceiling, so the practical conclusion holds on narrower evidence than §36 claimed.

**Three further overclaims, all conceded.** §36's "resync cost can be dropped from the risk register"
is withdrawn outright; 37.2 and 37.3 are precisely that cost. "Seed re-delivered on every reconnect"
proves a fresh *request* is issued, not that a snapshot was observed in the response, which has been
measured exactly once and on a subscribe rather than a reconnect. "`depth_levels: 3000` is adequate"
rests on one pre-open peak on one micro contract.

### 37.6 UNPROVEN: one micro contract does not establish the products

§36's fresh-snapshot evidence is a single 180 s `MESU6:CME` subscription in a pre-open window. The
bridge path is product-neutral (`SubscriptionManager.cs:65-97`, `MessageRouter.cs:253-297`), which
makes the result plausibly general, but it cannot establish that Rithmic's upstream depth policy is
invariant across product, exchange and session phase. GC on COMEX is the product this study cares
about most and it is the one with no measurement.

This is cheap to close: the same probe on a non-front-month contract of each product (for example
`GCG7:COMEX`, `ESZ6:CME`, `NQZ6:CME`) takes the real subscribe path because those keys are absent
from `_activeSubscriptions`, and the §35.6 safety argument applies unchanged.

### 37.7 UNPROVEN: "reversibility: high" understates the work

One `order_book` object currently accepts both feeds (`main.py:5953-5969`): `process_mbo_event` on an
`OrderBookEvent`, `replace_mbp_levels` on an `OrderBookSnapshot`. Adding MBO later is therefore not
simply a second writer. It needs an authoritative-source and failover policy, provenance on
`order_count` (which 37.4 shows is synthetic on one arm and real on the other), and a raw event
sidecar for anything wanting order identity, queue position or lifetime, because mean/max LOD tiles
cannot recover identities. The aggregate texture and the LOD pyramid do survive, so the claim is not
false, but "high" was asserted rather than designed.

### 37.8 Where this leaves F3

Not ruled. The fork itself still leans MBP, for the reason that survived untouched: MBO has no seed
at all, so it has no repair path, and a book that cannot be repaired degrades monotonically under the
loss measured in 37.3. But the ruling as drafted rested on four reasons and two of them were wrong.
The corrected position and what would close it are in the register.

---

## 38. Product-local snapshot depth, a self-correction, and a live incident (2026-08-12)

Run after the F3 ruling, to close §37.6. One of three products measured; the other two were blocked by
an infrastructure failure that turned out to matter more than the measurement.

### 38.1 MEASURED: GCG7:COMEX, and it settles the cap question

Fresh subscribe, 120 s, 13,778 MBP messages.

| | GCG7:COMEX (gold, 2nd month) | MESU6:CME (§36) |
|---|---|---|
| `SNAPSHOT_IMAGE` messages | 1 | 1 |
| snapshot bid / ask levels | **17 / 11** | **1,429 / 619** |
| snapshot bytes | **353** | **20,562** |
| peak live levels a side (120 s / 180 s) | 20 | 1,454 |
| live at end, bid / ask | 18 / 12 | 1,452 / 581 |
| snapshot latency after publish | 5.718 s | 0.625 s |
| bid range | 3,620.6 to 4,513.1 | 1.0 to 7,776.75 |

**This closes the truncation question properly, which §36 and §37.5 both failed to do.** The two
snapshots differ by a factor of **84** in level count and **58** in bytes. A cap, shared or
snapshot-only, would impose a ceiling both instruments hit. Instead each snapshot is sized to its own
book. A ceiling would have to sit above 1,429 and therefore never binds on GCG7's 17. The snapshot is
instrument-proportional, and Codex's objection at §37.5, which was correct against the argument as
stated, does not survive a second instrument.

Both are also single messages, on books three orders of magnitude apart in depth. That makes
"a snapshot is one self-contained image" a measured property rather than an n=1 observation, which is
what the fix at 38.5 depends on. Reinforcing it: Rithmic has a multi-message framing mechanism
(BEGIN / MIDDLE / END) and did not use it for either snapshot.

### 38.2 SELF-CORRECTION: the probe's own verdict line was wrong

The probe printed `-> SNAPSHOT IS TRUNCATED` for GCG7. **That verdict is a false positive and the
probe's heuristic is at fault, not the data.** It compared the snapshot's 17 levels against 59
"distinct prices ever touched" over 120 s. Ever-touched counts cumulative churn: every price that
appeared at any moment in the window, including ones created and deleted many times over. It is not
simultaneous depth.

The correct denominator is **peak simultaneous live levels**:

| | snapshot | peak live | ratio |
|---|---|---|---|
| GCG7 | 17 | 20 | 85 % |
| MESU6 | 1,429 | 1,454 | 98 % |

Both are consistent with a full book, with the shortfall explained by price drifting during the
window. The heuristic misfires exactly where it was supposed to help, on a thin book with high churn,
which is the case it was written for. GCG7's book is genuinely about 18 to 20 levels deep; it is not
a truncated view of a deeper one.

### 38.3 NOT MEASURED: ES and NQ, and the reason is not permissioning

`ESZ6:CME` and `NQZ6:CME` both returned zero MBP messages in 120 s. That is not evidence about those
contracts. The bridge log shows `NQZ6` was accepted and subscribed
(`rithmic.subscribe_market_data`, 13:34:24, `futures_count=4`) and still produced nothing, because
the Rithmic connection was failing throughout. See 38.4. Both remain unmeasured.

### 38.4 LIVE INCIDENT, found while probing: reconnect storm plus a wedged Docker daemon

*Observed 2026-08-12, roughly 13:32 to 13:41 UTC.* Bucketed per minute on the log's own UTC timestamp
field, not on `docker logs --since`, which is unreliable here.

| Minute (UTC) | events |
|---|---|
| 13:32 | `connection_error` 1 |
| 13:33 | `connection_error` 3 |
| 13:34 | `connected`, `subscriptions_cleared`, `futures_resubscribe` |
| 13:35 | `connected`, `subscriptions_cleared`, `futures_resubscribe` |
| 13:41 | `connection_error`, `connected`, `subscriptions_cleared`, `futures_resubscribe` |

Errors by gateway: **ZA 4, SG 1**, all `System.Net.Sockets.SocketException (11): Resource temporarily
unavailable` on connect to `rprotocol-za.rithmic.com:443` and `rprotocol-sg.rithmic.com:443`. That is
EAGAIN on a socket connect, which is resource exhaustion rather than a refused or reset connection.
**Three full reconnect cycles in ten minutes.**

The host tooling failed at the same time, on three independent probes:

* `docker ps` returns `500 Internal Server Error` from the Docker Desktop engine pipe.
* `docker logs --tail 4000` did not return inside 120 s.
* A NATS client on `localhost:4222` returned repeated `TimeoutError` on connect, so the stack is not
  observable from the host at all.

This matches the recorded Windows-side memory-pressure wedge rather than a VM or OOM fault, and it is
consistent with F6's finding that the failover selector flaps. The two halves are plausibly one root
cause: host resource pressure makes both the container's outbound connects and the daemon's API fail.
Not proven to be one cause, and stated as a hypothesis.

**Why this belongs in a heatmap study.** Each of those three cycles emits `subscriptions_cleared` then
`futures_resubscribe`, which per §35.4 produces a genuine fresh subscribe and therefore a fresh
`SNAPSHOT_IMAGE`. Per §37.2 each of those snapshots is currently **merged into the stale book rather
than replacing it**. So the defect fired three times in ten minutes, during the exact conditions where
book accuracy matters most and where the operator is least able to see it. The defect is not a
background nuisance that fires on rare reconnects; it fires hardest during an incident.

### 38.5 The snapshot defect, finished but unapplied

Root cause is §37.2. The change and its proof:

* **Red first.** Two tests added to `tests/feeds/rithmic/test_order_book_mbp.py`, shown failing for
  the stated reason before any source change: `assert 5 == 0` (a pre-snapshot bid at 3,299.0 survived
  the image) and `assert 12 == 0` (a batch left open by the disconnect was applied rather than
  discarded).
* **The change.** `docs/fix-mbp-snapshot-replace.patch`, 1,324 bytes. It adds `_MBP_SNAPSHOT = 3` and
  one branch that mirrors the existing clear branch and then applies the image: clear `_levels`,
  clear the age stamps, drop any open batch, apply. Deliberately minimal, and it depends on the
  snapshot being one self-contained message, which 38.1 now establishes on two instruments.
* **Proved.** With the patch applied and `--runxfail`, all **13** tests in the file pass, the 11
  pre-existing ones included. The patch was then reverted; `src/` is untouched.
* **Pinned, not patched.** Both tests carry `xfail(strict=True)` naming the open defect, so the suite
  stays green for the session sharing this tree while the defect cannot be quietly forgotten. Strict
  mode means they will fail loudly as XPASS the moment the fix lands, which is the signal to delete
  the marker. Suite at the time of writing: **5,123 passed, 2 xfailed**;
  `ruff check src scripts tests` passes, and still passes now.

  **That pass count is already stale, and the reason matters more than the number.** Re-run an hour
  later: **5,424 passed, 1 failed, 27 skipped, 2 xfailed**. The extra ~300 tests and the one failure
  both belong to the session sharing this working tree, not to this work.
  `tests/integration/test_monitoring_feed_staleness.py::TestFeedThatNeverStarted::test_waiting_since_subscribe_fires_critical`
  fails `assert 0 == 1`, which is a red-first test written ahead of its implementation: the collector
  half exists (`nats_feed.py:735` `seconds_since_subscribe`, consumed at `monitoring/service.py:481`)
  and the threshold half does not fire yet. That is the correct mid-cycle state for the rule this repo
  binds, not a defect, and it is not touched here. **Lesson for anyone reading a suite count in this
  document: on a shared tree with no branches, a pass count is a timestamp, not a property.** Verify
  the file you care about rather than the total.

### 38.6 The boot-race defect: already fixed in this working tree, and not by me

**Correcting my own carried-forward assumption.** I had this queued as an open defect to package the
way 38.5 was packaged. It is not open. `git diff src/booksmart/feeds/nats_feed.py` shows it fixed,
uncommitted, in this shared working tree, with tests, written by the session sharing the tree. Two
sessions on one tree with no branches means nothing warns you, so this is recorded here as much for
the method as for the result: I checked the diff before writing about the file, and the check is what
caught it.

The fix is also **better than the one I was going to propose**, so the comparison is worth keeping.

| | what I was going to propose | what is in the tree |
|---|---|---|
| Trigger | tick staleness passes a threshold | the running bridge's start time is later than our last subscribe |
| New state | a periodic reconciliation task | one field, `_last_subscribe_at` |
| Calibration | a threshold the operator must choose | **none** |
| Quiet market / holiday / CME break | can fire falsely, which is what the threshold is fighting | cannot fire; no tick is consulted |
| Clock skew across containers | not involved | not involved: `uptime_seconds` is a duration, so `now - uptime` is computed entirely on this process's clock |

The mechanism replaces the old uptime-drop comparison at `_on_status_message`. The old form asked
"did uptime go backwards", which needs a previous status to compare against, and `:836-838` admitted
the hole in its own comment: *"No previous status (first message) or a missing/non-numeric uptime never
triggers."* That is exactly the boot race. The bridge holding our commands died before publishing any
status, so the replacement's first status had nothing to fall from and read as a normal first message.
The new form asks "can the bridge now running possibly be holding our subscriptions", which needs no
history and answers correctly on the first status message. It subsumes the plain restart case rather
than sitting beside it.

Their test file states the case list directly, and it includes the boot race by name:
`test_bridge_started_after_our_subscribe_resends_on_first_status`, alongside a restart mid-session, a
bridge that was already running when we subscribed (must not trigger), a repeat status from the same
instance (must not re-trigger), and missing or non-numeric uptime. Its header also makes the
red-first point that every case drives through `subscribe()` rather than setting
`_subscribed_instruments` directly, because setting it directly skips the very field the detection
reads. `tests/integration/test_monitoring_feed_staleness.py` is modified in the same tree, which
covers the second half I had queued: the alert that distinguishes bridge reachable from bridge
delivering.

**Consequence for this study.** The heatmap arm needs no work here and the item is closed, not
deferred. One caveat that survives, and it is the same one as 38.4: this fix restores the
subscription, and restoring the subscription produces a fresh `SNAPSHOT_IMAGE`. Until 38.5 is applied,
every recovery this fix performs feeds a snapshot into the merge defect. **The two are coupled: the
boot-race fix increases how often the snapshot defect fires.** That is an argument for applying 38.5,
not against this one.

**The outage window, now measured rather than reported.** I first wrote that I could not reconcile
their 5h11m against my earlier 5h24m and would assert neither. That was the right call for one
paragraph and the wrong place to leave it, because the evidence was one command away. The GC product
log carries a declined specialist slot every 10 minutes with its reason:

```
grep "age=never" <gc.log> | head -1   ->  2026-08-12T06:50:00Z
grep "age=never" <gc.log> | tail -1   ->  2026-08-12T11:50:00Z
```

31 consecutive slots declined `reason=feed_stale age=never threshold=120s`, 06:50 to 11:50 inclusive.
The 06:40 slot was not declined and the 12:00 slot was not declined, so the outage began in
(06:40, 06:50] and ended in [11:50, 12:00). **That bounds it at 5h00m to 5h20m.** Their 5h11m falls
inside the bound; my 5h24m does not, since it would need recovery after 12:04. **Their number is
right and mine was wrong**, and `age=never` is the exact signature their fix removes.

### 38.7 The incident did not clear, and it is now the study's blocking item

Re-probed at 14:40 UTC, after the Docker daemon recovered. **The stack is up and the Rithmic
connection is not well.** This supersedes the "roughly 13:32 to 13:41" framing at 38.4, which turned
out to be the first of several bursts rather than the whole event.

**Recovered.** `docker ps` answers again; all eight containers report Up. The GC feed is delivering:
no `age=never` since 11:50.

**Not recovered.** Errors continued well past the daemon recovery, and a third gateway joined:

| Minute (UTC) | connection_error | connected | subs_cleared | resubscribe |
|---|---|---|---|---|
| 13:32 to 13:41 (38.4) | 5 | 3 | 3 | 3 |
| 13:45 | 4 | | | |
| 13:46 | 2 | | | |
| 13:48 | 1 | | | |
| 13:49 | 1 | | | |
| 13:50 | 1 | 1 | 1 | |

Totals since the log window opened: **14 `connection_error`, 4 `connected`, 4 `subscriptions_cleared`,
3 `futures_resubscribe`**, across gateways **ZA 7, SG 4, IE 2**. Note the asymmetry in the last two
columns: four clears against three resubscribes.

**The heartbeat is the clearest measure, and it is degrading, not recovering.** RTT on a 60 s interval:

| 13:51:08 | 13:51:52 | 13:52:52 | 13:53:22 | 13:54:01 | 13:54:43 | 13:55:54 | 13:57:27 |
|---|---|---|---|---|---|---|---|
| 3,327 ms | 14,116 ms | 30,340 ms | 34 ms | 8,717 ms | 12,165 ms | 40,978 ms | **63,518 ms** |

A round trip taking longer than the interval between round trips means heartbeats overlap; the
connection is nominally established and functionally unusable. The single 34 ms reading is why a
one-shot probe would have called this healthy.

**Real data loss, and the loss record itself is overflowing.** On the GC product: **83
`coverage.ingest_loss_events_overflow` events, latest 13:51**, each reading *"a data-loss event could
not be persisted"*. That is second-order: the primary loss is not the log line, it is that the row
recording the loss could not be written, so the loss becomes unattributable after the fact. Compare
§37.3, where the loss points were identified from source as *silent*. This is the same silence
observed live, and it is worse than predicted, because the mechanism meant to make it visible is the
thing saturating. There was also one genuine staleness decline at **13:40, `age=323s`**, so the storm
cost about 5.4 minutes of GC data on top of the morning outage.

**Consequences for the study, and they are not small.**

1. **§38.3 stays open and is not cheaply closable.** ES and NQ snapshot depth needs a stable
   connection. Re-running the probe during this would produce another zero and another non-result.
2. **The snapshot defect (38.5) is firing repeatedly right now.** Four `subscriptions_cleared` cycles
   means four fresh `SNAPSHOT_IMAGE` messages, each merged into a stale book rather than replacing it.
   Unstable connections are exactly when a heatmap most needs a correct book.
3. **§37.8 item 2 is no longer a design abstraction.** "How is staleness bounded when loss is
   undetectable" now has a live worked example: undetectable loss, at volume, with the accounting
   saturated. Any MBP integrity contract has to survive this, not just the quiet case.
4. **F2a's gateway RTT work has a real number attached.** 63.5 s is not a latency budget question; it
   is the failover selector declining to move off a dead path, which F6 already flagged as flapping.

**Operator decisions, and none of these is mine to take.** Stated with root cause so each is one word:

* **The connection storm.** Three gateways failing with EAGAIN on connect, plus a wedging daemon, is
  consistent with host resource pressure rather than a Rithmic-side outage; it matches the recorded
  wedge signature. The recorded recovery is `wsl --shutdown` then `docker restart booksmart-caddy-1`.
  I have not run either: the first is a full stack outage and the second is a container restart, and
  both are the operator's call during a trading session.
* **`docker compose` cannot be used for this without `--env-file .env.prod`**, which fails
  interpolation on `GC_TELEGRAM_BOT_TOKEN` otherwise. I read no `.env` file and used `docker logs` on
  container names instead.
* **Host NATS is still unreachable** (`empty response from server when expecting INFO message` on
  `localhost:4222`), which is the stale port-proxy half of the wedge. Every measurement above
  therefore came from container logs, not from the bus. Any probe needing NATS from the host is
  blocked until that restart happens.

### 38.8 The snapshot fix is applied, and one layer up there is a second instance of the same bug

**Applied 2026-08-12** on operator instruction, so that the pending image rebuild ships it. `src/`
now matches `docs/fix-mbp-snapshot-replace.patch` exactly (verified by reading both), and the two
`xfail(strict=True)` markers are removed, since the tests they pinned now describe implemented
behaviour rather than an open defect.

**Blast radius is one call site.** `rg 'replace_mbp_levels' src/` returns the definition and
`main.py:5965`. Nothing else calls it, so the change cannot reach a consumer that wanted the merge.

**The adjacent defect, surfaced not fixed.** Two sites drop an MBP message whose level lists are both
empty, unless it is a clear or no-book control:

```
src/booksmart/feeds/nats_feed.py:1164   if not bids and not asks and update_type not in (1, 2):
src/booksmart/recorder/capture.py:351   if not bids and not asks and update_type not in (1, 2):
```

`update_type` 3 is not in `(1, 2)`. So **an empty `SNAPSHOT_IMAGE` is discarded before it reaches the
book.** An empty image is the exchange saying "this book is now empty", which is precisely when the
stale book most needs clearing, and the filter drops it on the floor. It is the same failure as §37.2
(a snapshot not treated as authoritative) one layer upstream, and my fix does not reach it, because
the message never arrives.

Not patched, per the no-autonomous-fix rule, and this one also has a genuine open question rather than
an obvious change: whether an empty type 3 ever actually occurs on these instruments, or whether the
filter is harmlessly unreachable. That is a measurement, not a judgement, and it needs the same stable
connection §38.3 is waiting on. Both observed snapshots so far were non-empty (17/11 and 1,429/619).

### 38.9 CLOSED: ES measured, and the route that got it does not need the host at all

The connection recovered on its own by 15:02 UTC. Heartbeat RTT over the eight samples to 15:05:
1,827, 1,154, 401, 298, **27**, 317, **25**, 2,991 ms, with no `heartbeat_slow` and no
`connection_error`. Against the 63,518 ms peak at 13:57 that is a different machine. Nothing was
restarted to achieve it.

**The host was never the blocker, which I had wrong in 38.7.** Running the probe inside the compose
network bypasses the stale Docker Desktop port proxy completely:

```
docker run --rm --network booksmart_default -e NATS_URL=nats://nats:4222 \
  -v "<repo>/scripts:/probe:ro" booksmart-booksmart \
  python /probe/probe_mbp_snapshot_depth.py ESZ6 CME 120
```

`scripts/` is not in the image, hence the mount. The probe now reads `NATS_URL` for exactly this. So
the wedge restart was never a prerequisite for §38.3, and listing it as one in 38.7 was wrong: it
made an operator decision look load-bearing when a different route was already available and already
documented in this file.

**All four products measured**, ES and NQ each 120 s on a fresh subscribe:

| | GCG7:COMEX | **NQZ6:CME** | **ESZ6:CME** | MESU6:CME |
|---|---|---|---|---|
| `SNAPSHOT_IMAGE` messages | 1 | **1** | **1** | 1 |
| snapshot bid / ask | 17 / 11 | **31 / 23** | **77 / 44** | 1,429 / 619 |
| snapshot bytes | 353 | **618** | **1,285** | 20,562 |
| peak simultaneous a side | 20 | **33** | **78** | 1,454 |
| snapshot vs peak | 85 % | **94 %** | **99 %** | 98 % |
| prices ever touched | 59 | **176** | 84 | n/a |
| latency after publish | 5.718 s | **0.790 s** | **23.645 s** | 0.625 s |

**The no-cap conclusion is now settled rather than argued.** Four instruments, snapshot depths 17,
31, 77 and 1,429, spanning **84x**, each a single message sized to its own book, each at 85 % or
better of peak simultaneous depth. A cap would have to bind on all four and binds on none. §36 and
§37.5 both failed to settle this; four points settle it.

**NQ retroactively proves the 38.2 correction was load-bearing, not pedantry.** Its churn is the
worst of the set: **176 distinct prices ever touched against a peak simultaneous depth of 33**, a
ratio of 5.3. The original heuristic compared snapshot depth against ever-touched and flagged
truncation above 1.5x, so it would have reported NQ's complete 31-level snapshot as `SNAPSHOT IS
TRUNCATED` at 5.7x, even more confidently than the GCG7 false positive that exposed the bug. Two of
four instruments would have been misreported by the version of the probe that produced the first
result in this study. A measurement tool that fails on the fast-churning thin books it was written
for is worse than no tool, because it fails loudly and in the direction of a conclusion.

**Three things to carry into the build.**

1. **Contract size does not predict book depth, and predicts it backwards.** MES, the micro, carries
   **18.5x more price levels** than ES, the full-size contract (1,429 against 77). Nothing may be
   sized off which contract is nominally larger.
2. **Seed latency is unbounded in practice and unrelated to seed size.** 23.6 s on ES against 0.6 s on
   MES, the far larger image, and 0.8 s on NQ. A reconstructor that assumes the snapshot arrives
   promptly after subscribe will run un-seeded for tens of seconds, applying deltas to an empty book.
   That interval needs a defined behaviour, and it belongs in the §37.8 integrity contract.
3. **Churn per unit depth varies by 3x across products** (NQ 5.3 prices touched per resting level,
   ES 1.1, GC 3.0). Any per-level allocation, dirty-region tracking or LOD invalidation strategy sized
   on one product will be wrong on another, and NQ is the stress case, not ES.

---

## 38.10 The empty-snapshot filter: reachable in principle, not observed in seven instruments

This section answers the factual question left open by §38.8, and reports one finding that §38.8
could not have anticipated: the snapshot-replace fix of §38.5 **raised** the severity of the filter
defect rather than leaving it unchanged.

### The bridge does publish an empty MBP frame

`services/rithmic-bridge/src/Rithmic/MessageRouter.cs:253-298` (`HandleMbp`) has no empty-array
guard. It sizes two arrays from `book.BidPrice.Count` and `book.AskPrice.Count`, copies whatever is
there, and calls `_publisher.PublishMbp(tick)` unconditionally. A template-156 message carrying zero
levels on both sides is therefore published to NATS exactly like any other. *Mechanism, read from the
source.*

So the filter at `feeds/nats_feed.py:1164` and its duplicate at `recorder/capture.py:351` is not
made unreachable by anything upstream in our own code:

```python
if not bids and not asks and update_type not in (1, 2):
    return None  # Empty MBP frame - skip
```

Type 3 is not in `(1, 2)`, so an empty `SNAPSHOT_IMAGE` is discarded before it reaches the book.

Unrelated and worth one line so nobody re-reads it as a defect: the comment at `MessageRouter.cs:258`
says the handler filters out zero-price or zero-size entries to minimise payload. The loop below it
does no filtering of any kind. The comment is stale; the behaviour of copying everything is the
behaviour the reconstructor needs, because size 0 is the delete encoding.

### Rithmic was never observed to send one

Seven instruments have now been subscribed fresh and watched. Every one returned a `SNAPSHOT_IMAGE`
carrying levels. None was empty.

| | GCZ8 | GCZ9 | GCZ7 | GCG7 | NQZ6 | ESZ6 | MESU6 |
|---|---|---|---|---|---|---|---|
| snapshot bid / ask | **2 / 2** | **3 / 2** | **5 / 2** | 17 / 11 | 31 / 23 | 77 / 44 | 1,429 / 619 |
| snapshot bytes | **109** | **119** | **139** | 353 | 618 | 1,285 | 20,562 |
| peak simultaneous, bid | **3** | **4** | **6** | 20 | 33 | 78 | 1,454 |
| snapshot vs peak | **67 %** | **75 %** | **83 %** | 85 % | 94 % | 99 % | 98 % |
| latency after publish | **0.740 s** | **0.854 s** | **0.794 s** | 5.718 s | 0.790 s | 23.645 s | 0.625 s |

The three new instruments are deliberately the thinnest listed gold contracts, out to December 2029,
chosen because an unquoted book was the most likely way to produce an empty snapshot during the
trading day. All three are quoted. GCZ9 is five sessions of listing away from the front month and
still carried three bid levels and two ask levels.

**This is a bounded negative, not an absence.** The conditions that would plausibly produce an empty
book are the CME maintenance break, a halt, and a symbol that is listed but has never been quoted.
None of the three is reachable during RTH, which is when all seven probes ran. Recorded as *not
measured and it matters*, with a defined trigger: subscribe one instrument fresh inside the
maintenance break and record the `update_type` that arrives. The hypothesis worth testing there is
that Rithmic encodes an empty book as `NO_BOOK` (type 2), which the filter already exempts, and never
as an empty type 3, which would make the defect latent rather than live.

### The cap hypothesis is now contradicted, not merely unsupported

§38.9 settled the no-cap question on four instruments spanning 84x. Seven instruments span **1,429
against 2, a factor of 714**, and each snapshot is still one message sized to its own book. A
109-byte snapshot and a 20,562-byte snapshot come off the same code path.

The extended set also does something the four-instrument set could not. Read the *snapshot vs peak*
row in order: 67, 75, 83, 85, 94, 99, 98 percent. The ratio **rises** with depth. A fixed top-N cap
predicts the opposite shape, because a cap truncates deep books and leaves thin ones whole, so the
ratio would fall as depth rises. The drift explanation predicts exactly the measured shape, because a
couple of levels of price movement during the watch is most of a three-level book and almost none of
a 1,454-level one. The data is no longer silent on the cap hypothesis; it points against it.

One methodological note. GCZ7's snapshot depth of 5 tripped the probe's own round-number warning,
which asks for a second instrument of different depth before concluding a cap. GCZ8 at 2 and GCZ9 at
3 killed it in the same batch. The warning fired correctly and the control answered it, which is the
behaviour §38.2 rewrote the heuristic to get.

### What the snapshot-replace fix did to this defect

Before the fix of §38.5, an empty type 3 being dropped was close to inert. The snapshot merged into
the existing book, so an empty one contributed nothing whether it was delivered or discarded; the
filter removed a message that would have been a no-op anyway.

After the fix, the snapshot is the reset. `replace_mbp_levels` clears `_levels`, drops any open batch,
and applies the image as the whole book. An empty snapshot is then precisely the encoding of *the
book is now empty*, and it is the only message that can say so, because the argument in the fix's own
comment applies with full force here: a delete needs an explicit size-0 message for an exact price,
and that message will never arrive for a price that no longer exists. Discarding an empty snapshot
therefore leaves the previous book resting in memory permanently, with no subsequent message able to
clear it.

The fix did not create this defect and does not make it fire; it converts it from a dropped no-op
into a dropped reset. That is a real change of severity and it is the reason this stays on the open
list rather than being closed by the seven negative probes.

**Handed to the operator finished but unapplied, per the no-autonomous-fix rule.** The change is one
token on each of two lines, `(1, 2)` becoming `(1, 2, 3)` at `feeds/nats_feed.py:1164` and
`recorder/capture.py:351`, with the comment above each extended to say that a snapshot is a reset and
an empty one is a legitimate reset to nothing. The test that pins it constructs an MBP frame with
`update_type=3` and both level arrays empty, asserts a snapshot object is returned rather than
`None`, and mutates by reverting the tuple to `(1, 2)` to confirm the assertion fails. It is not
applied because the empty type 3 has never been observed, so applying it now would be a behaviour
change to the live ingest path justified by a mechanism rather than by a measurement, and the
maintenance-break probe above is the measurement that should decide it.

---

## 39. Open defect register (2026-08-12)

These are scattered across §37 and §38 in the order they were found, which is the wrong order for
deciding anything. This section is the single list. Nothing here is patched; each is surfaced with
its root cause and the change that would fix it, and the decision on each is the operator's.

Two entries changed status while this was assembled. **D3** is new, found while checking the line
numbers that the §38.5 fix shifted. **D5** was carried as fork F6, is not a fork, and moved here once
the bridge log confirmed it executing in production.

| | Site | Defect | Class | Live? |
|---|---|---|---|---|
| **D1** | `feeds/nats_feed.py:1164`, `recorder/capture.py:351` | an empty `SNAPSHOT_IMAGE` is discarded | mechanism confirmed, occurrence not observed | **instrumented `6e5a747`**, fix still open |
| **D2** | `feeds/rithmic/order_book.py:240` | `order_count` is fabricated as 1 on every MBP level | measured | yes |
| **D3** | `feeds/rithmic/order_book.py:99-102` | `order_count` drifts on the MBO arm under MODIFY | measured | **FIXED `f528dd0`**, not yet deployed |
| **D4** | `Metrics/BridgeMetrics.cs:67`, `Nats/NatsPublisher.cs:293-300` | drop accounting is global, not per-symbol | measured | yes |
| **D5** | `Rithmic/GatewaySelector.cs:89-95`, `RithmicConnection.cs:178-189` | a 60 s stable session returns the selector to a gateway that just failed, bypassing its cooldown | measured in production | yes |
| **D6** | `recorder/capture.py:356-357` | every recorded MBP frame is truncated to ten levels a side, snapshots included | mechanism confirmed | latent, nothing replays these rows yet |

**Nothing in this register has reached production yet, including the §38.5 snapshot fix that predates
it.** Measured on 2026-08-12:

```
image booksmart-booksmart     created 2026-08-10T09:00:08Z
container booksmart-booksmart-1 created 2026-08-10T09:00:31Z
```

The containers report "Up 4 hours", which reads as a recent deploy and is not one. They were
restarted, not recreated, and a restart reuses the existing image. This is the documented auto-heal
behaviour, and the "Up" column is the wrong field to read: `.Created` is the one that answers whether
an image landed. Every fix recorded here as fixed is fixed **in the tree**, and the running system
still carries the original behaviour until an image is built and the containers are recreated.

### D1. Empty snapshot discarded

Full treatment in §38.10. The bridge publishes an empty MBP frame unconditionally, so the filter is
reachable; seven instruments spanning 2 to 1,429 levels all returned a snapshot carrying levels, so
it has never been seen to fire. The §38.5 fix converted this from a dropped no-op into a dropped
reset, which is why it stays open despite seven negative probes. Change and mutation test are written
out in §38.10. **Decide after the maintenance-break probe**, not before.

**Instrumented, `6e5a747`. The behaviour change is still open.** The discard now increments a counter
keyed by `(symbol, update_type)` and logs the first occurrence, then every thousandth. Nothing else
changed: the same frames are discarded, and CLEAR and NO_BOOK still propagate.

The key carries the update type rather than counting globally, because the consequence is entirely a
property of the type. Discarding an empty `SNAPSHOT_IMAGE` drops a book reset; discarding an empty
`SOLO` drops nothing. A single number would mix a harmless event with a serious one and answer
neither question, and it would do so in the direction that hides the problem, since the harmless case
is the common one.

This is worth separating from the fix on its own merits. The question the seven probes could not
settle was *does this ever happen*, and seven negatives bound that answer without giving it. A
counter converts it from something only a probe can attack into something production answers by
itself, and it does so without touching the ingest path's behaviour, which is the part that carries
risk. The remaining decision, whether an empty snapshot should be propagated as a reset rather than
dropped, is unchanged and still the operator's.

The recorder's duplicate of this filter at `capture.py:351` is deliberately **not** instrumented. Both
read the same NATS stream, so a second counter answers the same question twice.

### D6. The replay tape truncates every MBP frame to ten levels a side (new)

`recorder/capture.py:356-357` writes `bids[:10]` and `asks[:10]` into each recorded row. The
truncation is silent, applies to `SNAPSHOT_IMAGE` frames as much as to deltas, and there is nothing in
the row to say it happened.

For the recorder's original purpose this is a reasonable cap. For a heatmap it is a hard ceiling. The
snapshot depth measured in §38.10 spans 2 to 1,429 levels across seven instruments, and both of the
instruments this project targets sit far above ten: NQZ6 seeded at 31 bid and 23 ask, ESZ6 at 77 and
44. A tape recorded through this path therefore cannot reconstruct the book that produced it, and the
error is not a uniform loss of resolution. It removes the outer book and keeps the touch, which is
precisely the part of a heatmap that carries the information, since a heatmap exists to show resting
size away from the touch.

Two details make it worse than a flat cap. Truncating a **snapshot** caps the seed, and any level
outside the top ten that is never touched again by a delta stays missing for the rest of the tape
rather than being filled in. And truncating a **batched** frame (BEGIN/MIDDLE/END) drops arbitrary
members of a batch rather than the deepest levels, because the batch is not ordered by distance from
the touch.

*Mechanism, not measured.* No replay path currently consumes these rows: `FEED_MODE=replay`
(`main.py:1894`) is a separate feed, and every other use of the word "replay" in the tree refers to
bar history through the bridge. So this is latent today. It becomes load-bearing the moment the
heatmap's history layer is built, which is exactly when a tape recorded now would be the only record
of the past, and the cap would already have been applied to it irreversibly.

That timing is the reason it is registered now rather than with the history work. **Every hour the
recorder runs before this is decided produces a tape that no later fix can repair.** The change is a
one-line cap raise or removal, but it is a change to the recording path and the storage cost scales
with it, so it is the operator's call.

### D2. `order_count` is a constant on the MBP arm

`order_book.py:240` constructs every MBP-fed level with `order_count=1`. Note the line moved from
`:224` to `:240` when the snapshot fix landed; §37.4 cites the old number. Any consumer reading
`order_count`, `bid_order_counts` or `ask_order_counts` off an MBP-fed book reads a constant that is
not marked as unavailable. Since F3 ruled MBP-first, this is the arm the heatmap will actually run
on, so "how many orders rest here" is not available to the design and currently looks available.

The honest fix is `order_count=None` plus a provenance flag, not a better guess, because MBP carries
no order identity at all. That is a type change across the consumers and belongs in the F3 build, not
in a patch.

### D3. `order_count` drifts on the MBO arm under MODIFY (new)

§37.7 says `order_count` is "synthetic on one arm and real on the other". The first half is right and
the second half is not quite. `_update_level` is fed a size delta and infers order arrivals from its
sign:

```python
        level.total_size += size_delta
        if size_delta > 0:
            level.order_count += 1
        elif size_delta < 0:
            level.order_count = max(0, level.order_count - 1)
```

ADD and DELETE reach it with a whole order's size, so both are correct. MODIFY does not.
`order_book.py:62-68` computes `size_delta = event.size - old_order.size` and passes that through,
so a modify that **increases** an order's size increments the count although no order arrived, and
one that **decreases** it decrements the count although no order left. Only a modify to an identical
size is correct, and only by accident.

It is live, not latent, on two counts. `nats_feed.py:100` maps the wire's `CHANGE` to `"MODIFY"`, and
`depth_by_order.proto:17` shows `CHANGE = 2` is a real update type rather than a defensive branch.
Production subscribes MBO unconditionally at `nats_feed.py:341` and `:779`, with no feature flag,
so nothing gates the path off.

Both directions were run against the real `OrderBook` through `process_mbo_event`, not reasoned:

```
after ADD(10)  total_size= 10  order_count=1
MODIFY->6      total_size=  6  order_count=0     <- size resting, zero orders
MODIFY->3      total_size=  3  order_count=0
MODIFY->1      total_size=  1  order_count=0

after 2 ADDs   total_size= 10  order_count=2
a grows 5->9   total_size= 14  order_count=3     <- still 2 orders
```

*Measured.* The floor bites on the first size-decreasing modify, not after several: a single order
shrinking from 10 to 6 leaves the level holding 6 lots and reporting zero orders, a state no real
book can be in. In the other direction one order growing inflates the count without limit, so on a
level where sizes are revised upward the count reads high and on one revised downward it reads zero.
Both are silent.

That first transcript is the test. Feed one order id ADD(10) then MODIFY(6) and assert
`order_count == 1`; it returns 0 today. The mutation is to delete the `elif` branch, which the same
test must also catch, and the second transcript is the independent arm that the `if` branch needs,
since a test built only from shrinking orders would leave the growth bug unpinned.

The fix is to stop inferring arrivals from the delta sign and use the event action, which
`process_mbo_event` already has in hand before it computes the delta. That is a small change, but it
is a behaviour change on the live ingest path, so it is the operator's call.

**Status: fixed and pinned, `f528dd0`.** `_update_level` now takes an explicit `order_delta`
alongside the size delta. ADD passes `+1`, DELETE passes `-1`, MODIFY passes `0`. The two transcripts
above are the two test arms, in `tests/feeds/rithmic/test_order_book_mbo.py`, and they were written
and run red before the fix: the shrinking arm returned 0 where 1 is correct, the growing arm returned
3 where 2 is correct.

Three things came out of the work that were not visible when the defect was written up.

The first is a third arm that neither transcript covers. `main.py:5954` and `main.py:5965` feed the
**same** `OrderBook` instance from both streams, and `_set_mbp_level` at `order_book.py:251` pops a
level out of `_levels` without touching `_orders`. An MBP frame can therefore delete a level while
the MBO order behind it survives, and a later MODIFY on that order reaches `_update_level` with no
level to update and an order delta of zero. Rebuilding the level from that would recreate the
impossible state by a different route, so the rebuild is floored at one order. This path is reachable
in production, not defensive: it needs only that both streams are subscribed, which they are.

The second is that the developer manual documented the drift as intended. `dm-04` said the counter
was "best-effort" and "can drift if MODIFY events change size in complex ways". That is a description
of the defect written as though it were a design, and it is the reason the defect survived: anyone
checking the behaviour against the documentation would have found them in agreement. It is corrected
in the same commit. The general lesson is worth more than the fix: **documentation that describes a
defect accurately makes the defect unfindable by review.**

The third is the mutation result. Five mutations, all killed: restoring the sign inference on MODIFY,
zeroing the ADD delta, zeroing the DELETE delta, dropping the rebuild floor, and freezing the count
entirely. The fourth of those is the one that matters, because it is the only evidence that the
mixed-stream arm is load-bearing rather than a test of a branch that never runs.

This does **not** touch D2. Levels built from MBP still carry `order_count=1` regardless of the orders
behind them, and since F3 ruled MBP-first, D2 is the one that governs what the heatmap will actually
read. D3 was the cheaper and smaller of the two, and fixing it does not reduce D2's importance.

### D4. Drop accounting cannot tell you your own book is wrong

`IncrementNatsDroppedTicks()` takes no arguments (`BridgeMetrics.cs:67`), so the counter is global
across every symbol and every tick type. It can report that something was dropped, never that this
instrument's MBP stream lost an increment. A second drop at `NatsPublisher.cs:293-300` logs a
MessagePack serialize failure and returns, incrementing nothing at all. The Python side counts by
event type (`nats_feed.py:168`), which is better and still not by symbol.

This one is not really a bug to patch; it is the missing input to the §37.8 integrity contract. MBP
carries no sequence number, so a per-symbol drop counter is the only signal available that a book may
have lost an increment. Designing the contract without it means designing a resync trigger with no
trigger. It is listed here so it is decided as part of that contract rather than rediscovered inside
it.

**Status 2026-08-12: deliberately NOT patched, and the execution order was corrected to match.** The
fix series had carried D4 as two patch steps, a bridge half and a Python half, both adding a symbol
dimension to the drop counters. Re-reading this entry before starting them, its own ruling says not
to, and the ruling holds: a per-symbol counter is only useful once something consumes it, and what
consumes it is the resync trigger the §37.8 contract has not specified yet. Shipping the counter first
fixes the key shape before the contract that reads it exists. D4 moves into the F3 build alongside D2,
which is deferred for the same reason.

### D5. The gateway selector returns to a failing gateway after 60 seconds (confirmed in production)

Carried until now as **F6**, a fork. It is not a fork, it is a defect, and it is now measured rather
than reasoned. Moved here.

**Mechanism.** `RithmicConnection.cs:178` waits 60 seconds, then `:185-189` checks `IsConnected &&
_authenticated` and calls `_gatewaySelector.ReportStableSession()`, which sets `_index = 0`
unconditionally (`GatewaySelector.cs:89-95`). Any session that survives one minute returns the
preference to the head of the list **and bypasses the head gateway's own cooldown**, regardless of how
recently that gateway failed.

**Measured, from the bridge's own log during the §38.7 incident.** The full chain, with the gateway
identity on every attempt:

```
13:32:40  connecting  rprotocol-za   ->  connection_error 13:32:54
13:32:56  connecting  rprotocol-za   ->  connection_error 13:33:11
13:33:15  connecting  rprotocol-za   ->  connection_error 13:33:29
13:33:36  connecting  rprotocol-sg   ->  connection_error 13:33:45
13:34:04  connecting  rprotocol-sg   ->  CONNECTED        13:34:24
13:34:56  connecting  rprotocol-sg   ->  CONNECTED        13:35:00
13:36:00  rithmic.session_stable_backoff_reset            <- 60 s later, _index = 0
13:41:16  connecting  rprotocol-za   ->  connection_error 13:41:26
13:41:28  connecting  rprotocol-za
```

ZA failed three consecutive times, the selector advanced to SG, SG connected and held for a minute,
and the reset sent the next reconnect **straight back to ZA**, which failed again within ten seconds.
That is the defect executing end to end, not a mechanism that could execute.

**The rate control.** `rithmic.session_stable_backoff_reset` fired 8 times on `RithmicConnection`
across the captured log. Four of those fall inside the 28 minutes from 13:36 to 14:04, against one in
the preceding seven hours (06:30:59 to 13:36:00). The reset is rare when the connection is healthy
and repeated when it is not, which is the wrong way round: it is most active exactly when returning
to a known-bad gateway is most harmful.

**Do not conflate the two connections.** The log carries 16 reset events, but 8 are
`rithmic.live_bar_session_stable_backoff_reset` from `BookSmart.Rithmic.LiveBarClient`, a separate
connection with its own selector state. Only the 8 `RithmicConnection` events bear on the tick feed.

**Why it matters to this study rather than only to ops.** Every reconnect fires a fresh
`SNAPSHOT_IMAGE`, so a selector that manufactures extra reconnects manufactures extra re-seeds, each
costing the 0.6 s to 23.6 s un-seeded window in the integrity contract's item 1b. The heatmap's worst
rendering behaviour and this defect's firing condition are the same condition.

**Surfaced, not patched**, per the no-autonomous-fix rule. The change is to make
`ReportStableSession()` clear the failure counter without resetting `_index`, or to reset `_index`
only to a gateway whose cooldown has expired; which of the two is a policy question about whether the
head gateway is preferred on latency or merely first in a list, and that is the operator's to answer.

**Status 2026-08-12: fixed and pinned, `2d0ee9c`.** Of the two options above the second was taken, so
the documented "prefer the primary" behaviour survives and only the cooldown bypass is removed:
`ReportStableSession()` still returns to gateway 0, unless gateway 0 is inside its own cooldown window,
in which case the working gateway is kept. Deleting `_index = 0` outright would have removed the
preference entirely, which is a larger semantic change than the defect requires. Bridge suite 203/203,
mutations 4/4 killed.

Three things came out of doing it that the write-up above did not have.

**The existing test asserted the defect.** `StableSession_ResetsToPrimary` built its scenario by
rotating away from `gwA`, which is the one action that puts `gwA` on cooldown, then asserted the
selector returns to `gwA` regardless. That assertion *is* the bypass. The test was green because the
test and the defect agreed, and every review that read it saw the bypass written down as the expected
result. Applying the fix turned it red, which is how it was found. It now covers the case the reset
actually exists for, using a zero cooldown to reach the off-primary state without cooling the primary,
and the cooldown case is a separate test. This is the third instance in this repo of a green reviewed
test encoding the behaviour it was supposed to guard.

**The first version of the streak test was vacuous, and only mutation caught it.** It called
`ReportStableSession()` after exactly three transport failures, but `ReportTransportFailure()` zeroes
the streak itself on the rotating failure, so the counter was already zero and the reset had nothing to
clear. The mutation that deletes `_consecutiveTransportFailures = 0` survived. The repaired test leaves
a partial streak of two standing at the call, and needs a **third gateway** to detect it: with two
gateways the rotation a missed reset would cause is unreachable, because the only alternative is the
cooling primary, so `Rotations` cannot separate the two behaviours at all.

**The bridge cannot be tested on this host.** Only the .NET 8 *runtime* is installed
(`C:\Program Files\dotnet`, no `sdk` directory), so the `dotnet build` and `dotnet test` commands in
`AGENTS.md` fail with "No .NET SDKs were found". The cached `mcr.microsoft.com/dotnet/sdk:8.0` image
runs them with the service directory bind-mounted, which is how the 203 above were produced:

```
docker run --rm -v "<repo>/services/rithmic-bridge:/src" -w /src \
    mcr.microsoft.com/dotnet/sdk:8.0 dotnet test --nologo
```

**Not deployed.** This is bridge code, so it needs a bridge image rebuild, not a container restart.

### One status change: §37.6 is closed

§37.6 recorded "one micro contract does not establish the products" as UNPROVEN and named the exact
work that would close it: the same probe on `GCG7:COMEX`, `ESZ6:CME` and `NQZ6:CME`. All three ran in
§38.9, plus three far-dated gold contracts in §38.10. **§37.6 is closed by measurement.** Its
heading above still reads UNPROVEN and is left as written, because the sections are a record of what
was known when; this line is the correction.

---

## 40. The BBO-versus-MBP dwell threshold, measured (2026-08-12)

The MBP integrity and resync contract specifies three detection mechanisms. Mechanism 3 compares the
reconstructed book's top against the independent `rithmic.bbo` stream, because MBP carries no sequence
number and that comparison is the only available evidence of wire loss. The contract could specify the
mechanism and not its one parameter: the dwell threshold above which disagreement means loss rather
than timing.

That parameter cannot be guessed, and the reason is structural. BBO and MBP are separate messages with
independent arrival times, so instantaneous disagreement is not an error, it is the resting state
between two updates of the same fact. A detector with no dwell threshold re-seeds continuously, and
every re-seed costs the 0.6 s to 23.6 s un-seeded window measured earlier in this study. The
threshold has to sit above the natural interleaving or the cure is worse than the disease.

`scripts/probe_bbo_mbp_divergence.py` measures the distribution of disagreement durations. It runs
**passive** when the symbol is already publishing: it issues no subscribe, adds no load, and syncs on
the first BBO agreement instead of on a snapshot seed. That is not a compromise; it is better, because
it measures the instrument production actually carries rather than a proxy nobody is watching.

### 40.1 The healthy baseline

Production NQU6 on CME, 300 s, passive:

```
   time to first sync    : 0.089s
   BBO messages compared : 35286
   of those, disagreeing : 7099  (20.1 %)
   divergence episodes   : 3661
   episode duration p50  : 0.0 ms
   episode duration p90  : 0.4 ms
   episode duration p99  : 32.5 ms
   episode duration max  : 465.8 ms
   total time diverged   : 5.04s of 300s
```

*Measured.* The shape is the finding, and it is worth stating in words because the two headline
numbers point in opposite directions. **A fifth of all BBO messages disagree with the reconstructed
book, and yet the book is wrong for only 1.7 percent of the elapsed time.** Both are true because the
disagreements are extremely short: half of them last under a millisecond and 99 percent are gone
within 33 ms. Roughly twelve of these episodes open and close every second.

This settles the question the contract left open. A detector keying on instantaneous disagreement
would fire on one message in five and re-seed about twelve times a second, and at a floor of 0.6 s of
blindness per re-seed it would spend more than the whole session un-seeded. The dwell threshold is
not a refinement of mechanism 3. Without it, mechanism 3 does not work at all.

### 40.2 A real loss event arrived uninvited

The 600 s confirmation run was contaminated, and the contamination turned out to be more useful than
the clean run would have been. Partway through, the NATS container was restarted:

```
nats started: 2026-08-12T18:09:07Z   restarts: 0
```

The probe logged `UnexpectedEOF` and then `ConnectionRefusedError` against `172.18.0.2:4222`, and its
longest divergence episode was **51,750.8 ms** against a healthy maximum of 465.8 ms, a factor of 111.
The run's other numbers move exactly as that explanation predicts: total time diverged rose to 61.10 s
of 600 s, and subtracting the single outage episode leaves 9.35 s over 600 s, or 1.56 percent, against
the healthy run's 1.7 percent. The rest of the tape was normal.

So the contaminated run is not a baseline, and it is not useless either. It is a **positive control**,
the arm this measurement would otherwise have lacked. A dwell detector is supposed to distinguish
ordinary interleaving from real loss, and every earlier number in this section describes only the
ordinary case. This event shows the two populations are separated by two orders of magnitude, not by a
judgement call. Any threshold between 500 ms and 50 s catches the outage and none of the noise.

It is also a finding about the product in its own right, independent of the heatmap. **For those 52
seconds every MBP consumer held a book it had no way of knowing was stale.** That is the exact
condition the integrity contract exists to make visible, it occurred in production on the day the
contract was being parameterised, and nothing in the running system recorded it as anything other than
a reconnect.

### 40.3 Threshold table

From the 600 s run. The "false re-seeds" column is an upper bound because it counts the genuine outage
episode among them:

```
     threshold   episodes over   per hour   blind time per hour (at 0.6s each)
         25 ms              73      438.0      262.8s
         50 ms              43      258.0      154.8s
        100 ms              23      138.0       82.8s
        200 ms              11       66.0       39.6s
        300 ms               3       18.0       10.8s
        500 ms               2       12.0        7.2s
        750 ms               1        6.0        3.6s
       1000 ms               1        6.0        3.6s
```

The blind-time column uses 0.6 s, the *fastest* re-seed measured, so it is the optimistic bound. At the
measured worst case of 23.6 s a 25 ms threshold would demand more blindness per hour than an hour
contains, which is another way of saying it is not a threshold at all.

### 40.4 The clean 600 s run

The 600 s run was repeated on a healthy connection, and it is the arm that was actually missing.
Production NQU6 on CME, passive:

```
   time to first sync    : 0.106s
   BBO messages compared : 60761
   of those, disagreeing : 12995  (21.4 %)
   divergence episodes   : 6558
   episode duration p50  : 0.0 ms
   episode duration p90  : 0.5 ms
   episode duration p99  : 24.6 ms
   episode duration max  : 417.6 ms
   total time diverged   : 7.71s of 600s

     threshold   false re-seeds   per hour   blind time per hour
         25 ms               65      390.0             234.0s
         50 ms               36      216.0             129.6s
        100 ms               17      102.0              61.2s
        200 ms                3       18.0              10.8s
        300 ms                1        6.0               3.6s
        500 ms                0        0.0               0.0s
        750 ms                0        0.0               0.0s
       1000 ms                0        0.0               0.0s
```

*Measured.* It reproduces the 300 s run closely on a sample twice the size: 21.4 percent of messages
disagreeing against 20.1, p99 of 24.6 ms against 32.5, and 1.29 percent of elapsed time diverged
against 1.7. The shape found in §40.1 is not an artefact of a short window.

The tail is the new information. Nothing on this run exceeded 500 ms. Across the two clean runs, 900
seconds of healthy tape carrying about 10,200 divergence episodes, the single longest was 465.8 ms.

### 40.5 Threshold recommendation, revised to 750 ms

**Recommendation: 750 ms**, revised up from the 500 ms in the first draft of this section. The clean
run is what moved it, and the argument is margin rather than count. Both values produce zero false
re-seeds across all 900 s of healthy tape, so the count no longer separates them. What separates them
is how close each sits to the largest healthy episode actually observed. 500 ms clears 465.8 ms by 7
percent, so any ordinary interleaving episode a fraction longer than the worst one seen in fifteen
minutes trips the detector, and over a full session that is likely to happen repeatedly. 750 ms clears
it by 61 percent.

The cost of that margin is 250 ms of extra detection latency, and it is close to free. The real loss
event in §40.2 lasted 51.75 s, so the difference is one percent of the thing being detected, on a
display surface refreshing at 20 Hz. The two populations are separated by two orders of magnitude,
which means the threshold can be placed for false-positive safety without measurably weakening
detection. When one side of a trade-off is nearly free, take it.

*Not measured and it matters:* this is still one instrument on one connection, and the healthy maximum
that the whole argument turns on is a single episode. The 750 ms figure is a defensible starting value,
not a calibrated one. It should be re-measured on ES and GC before it is treated as a product constant,
GC especially, since it is the thinner book and its interleaving may not resemble NQ's. The detector
should count its own firings so the false-positive rate is observable in production rather than
inferred from a table.

---

## 41. F2a: the configured primary gateway cannot complete a handshake (2026-08-12)

D5 was written as a selector defect: a stable session resets the preference to the head of the gateway
list and bypasses that gateway's cooldown. Fixing it raised the question the fix could not answer, and
which nothing in the bridge has ever measured. **Is the head gateway actually the one you want?** The
selector prefers it on position alone.

`scripts/probe_gateway_rtt.py` answers it at the transport layer. `RithmicConfig.GetWssUri` dials
`wss://{gateway}:443/`, so the probe completes a TCP connection and a TLS handshake to each configured
gateway on port 443 and times both separately. It sends no Rithmic protocol, presents no credential
and logs in to nothing, so it cannot disturb a live session or take a login slot.

Twelve samples per gateway, run on `booksmart_default` so the egress path matches the bridge's:

```
gateway                        resolved          tcp p50  tls p50 tcp fail tls fail
rprotocol-za.rithmic.com       13.245.157.84        32.2        -        0       12
rprotocol-sg.rithmic.com       13.212.238.177      318.1    321.9        0        0
rprotocol-ie.rithmic.com       34.254.173.171      191.1    193.6        0        0
rprotocol-nyc.rithmic.com      216.66.0.132        221.4    224.3        0        0

  rprotocol-za.rithmic.com  SSLEOFError: [SSL: UNEXPECTED_EOF_WHILE_READING]
```

*Measured.* **The configured primary accepts TCP in 32 ms, six times faster than anything else on the
list, and then aborts every one of twelve TLS handshakes.** It is the nearest gateway by a wide margin
and it is the one gateway the bridge cannot use.

This is not a new theory about the 2026-08-11 incident, it is the same observation from a second
vantage point a day later. The bridge's own log has ZA returning `connection_error` on three
consecutive attempts before the selector moved to SG. The probe reproduces that from the same network,
at the same layer the bridge uses, and names the failure: the handshake, not the route.

### 41.1 The rotation order is positional, so the feed sits on the worst usable path

`RITHMIC_GATEWAYS` is `za,sg,ie,nyc` and `ReportTransportFailure` advances to the *next* index, not to
the *best* candidate. With ZA unusable the first rotation lands on SG at 318 ms, and SG is the slowest
of the three gateways that work. IE would serve the same session at 191 ms, **127 ms faster**, and is
skipped only because it is third in a list.

So the bridge is currently paying about 127 ms of avoidable round-trip on every request, on a feed
whose whole purpose in this study is timely book state. That cost is invisible in the logs, because
nothing rejects a working connection for being slow.

### 41.2 What this does to the D5 fix, stated against the fix rather than for it

The D5 fix stops `ReportStableSession()` from bypassing the cooldown, and that is a real improvement:
the 60-second return to a dead gateway is gone. **It does not stop the return.** The cooldown is five
minutes and the preference is still positional, so once ZA's cooldown expires the next stable session
resets to ZA, ZA fails its three attempts, and the selector rotates to SG again. The loop's period
goes from about a minute to about five, and every iteration still costs a reconnect, which by §38's
accounting costs a fresh `SNAPSHOT_IMAGE` and its 0.6 s to 23.6 s un-seeded window.

The fix is worth keeping on those terms and should not be described as more than it is. While the
primary is dead, a positional preference will keep going back to it.

### 41.3 Operator decisions, with root cause so each is one word

**Surfaced, not patched**, per the no-autonomous-fix rule. Three separable questions:

1. **Is ZA supposed to be down?** If it is a Rithmic-side outage this is a support ticket, not a code
   change. If ZA was decommissioned or the account was moved off it, the fix is to drop it from
   `RITHMIC_GATEWAYS` and the whole loop disappears with it. Nothing in the repo can answer this.
2. **Should the list order be corrected now?** Reordering to `ie,nyc,sg` puts the fastest usable
   gateway at the head and costs nothing but an env change and a bridge restart. It leaves ZA out
   until question 1 is answered.
3. **Should the preference be measured rather than positional?** The selector could rank by observed
   handshake success and RTT instead of list index. That is a design change to the failover policy and
   belongs in a plan, not in this fix series.

*Not measured and it matters:* this is one host, one network and one day, and it cannot distinguish
"ZA is down for everyone" from "ZA is unreachable from this network". The bridge shares this network,
so the operational conclusion is unchanged either way, but the support ticket in question 1 needs the
distinction and a second vantage point would settle it. The RTT figures are transport only; they do
not include Rithmic-side processing, so they bound the achievable improvement rather than predict it.

---

## 42. The fix series is deployed, and what the first live evidence says (2026-08-12)

**This section has been rewritten. Its first two drafts said the fix series was committed and not
running, which was true when they were written at 18:20 UTC and is false now.** The deploy landed at
18:42:12Z. Both earlier drafts are kept below as §42.2 rather than deleted, because the reason the
first attempt was refused is a better record than the fact that the second one worked.

### 42.1 What is actually running

Every container was recreated at `2026-08-12T18:42:12Z` and every one is on the image its tag points at:

```
booksmart-booksmart-1        LIVE   running == tagnow
booksmart-booksmart-es-1     LIVE   running == tagnow
booksmart-booksmart-nq-1     LIVE   running == tagnow
booksmart-rithmic-bridge-1   LIVE   running == tagnow
```

`alembic current` returns `0030 (head)`. *Measured.*

The image comparison is necessary but not sufficient, because a tag can be moved without the code in it
being what the commit graph says. So the three changes were read out of the **running** container
rather than off disk:

| Change | Probe inside `booksmart-booksmart-1` | Result |
| --- | --- | --- |
| D3 order-count fix (`f528dd0`) | `grep -c mid_price core/models.py` | 2 |
| D1 empty-MBP instrumentation (`6e5a747`) | `grep -c empty_mbp_discards feeds/nats_feed.py` | 7 |
| F16 mid-price writer (`959643e`) | `grep -c 'mid_price=self._last_mid_price'` | 1 |

D5 is bridge code and rides the `rithmic-bridge` container, which was recreated in the same pass. So
**D3, D1, F16, D5 and migration 0030 are all in production.** The commits landed at 18:35 UTC, ahead of
the 18:42 build, which is the only reason a single deploy carried all of them.

### 42.2 The deploy that was refused first, and why that was the gate working

An earlier deploy ran at 18:08 UTC and stopped on purpose. `scripts/deploy.ps1:543` applies
`alembic upgrade head` from the freshly built image before any live container is touched, and it failed:

```
ERROR: 'alembic upgrade head' FAILED. The live app is UNTOUCHED (still on the previous image).
```

It failed on **a defect in migration 0030, which is mine.** 0030 qualified `liquidity_dynamics` with
schema `booksmart_data`, and the table is not there: 0005 creates it unqualified, 0014 moved a named
list of seventeen tables into `booksmart_data` and this is not one of them, and
`LiquidityDynamicsModel` declares no schema. `alembic upgrade head` raised `UndefinedTableError` on
`ALTER TABLE booksmart_data.liquidity_dynamics`. Corrected in `c8d1fa9`, with a test that reads the
schema off the `op` call rather than off a module constant, so it also catches the kwarg being inlined.

The stale containers that state left behind were **the gate working**. The deploy was refused at the
last point where refusing is free, which is the behaviour that exists because of the 2026-06-15 crash
loop. The first draft of this section read those stale containers as the restart-never-recreates trap
recorded for the auto-heal. That trap is real and it is not what happened here, and the difference
matters: the correct response was to fix the migration and re-run the deploy, not to reach for a
recreate. Reading the state as neglect would have inverted the lesson.

Two things are worth carrying forward from that attempt. F16 is the one change that requires 0030 to
have been applied first, so the ordering constraint is real and `deploy.ps1` is what enforces it. And
the image built at 18:08 contains the **broken** 0030, because `deploy.ps1` builds before it migrates
and the tree was not corrected until 18:27. That is moot for a re-run, and stops being moot the moment
anyone migrates from a stale image by hand.

### 42.3 The sequence, which is one command

An earlier draft of this section hand-rolled a build, migrate and recreate sequence out of `docker
compose` calls. **That was wrong to publish, and the reason is worth more than the commands were.**
`scripts/deploy.ps1` already owns this procedure and does it better than a three-line recipe can. It
builds into `dist.next` and swaps atomically, applies the migration with `--no-deps` from the freshly
built image at `:544` before any live container is touched, aborts the whole deploy if that fails at
`:546`, checks health afterwards, and keeps the previous image tag so `-Rollback` works. Writing a
parallel sequence next to it invites someone to run the version with no gates.

```powershell
.\scripts\deploy.ps1              # and .\scripts\deploy.ps1 -Rollback if it goes wrong
```

Verification afterwards, each chosen because its failure mode is silent. These are the commands that
produced §42.1:

```bash
# Schema moved. Expect 0030 (head).
docker compose -p booksmart --env-file .env.prod exec booksmart alembic current

# Containers actually moved onto the new image. Expect the two IDs to match for every service.
for n in booksmart-booksmart-1 booksmart-booksmart-es-1 \
         booksmart-booksmart-nq-1 booksmart-rithmic-bridge-1; do
  echo "$n $(docker inspect $n --format '{{.Image}}') \
$(docker image inspect $(docker inspect $n --format '{{.Config.Image}}') --format '{{.Id}}')"
done

# The code is in the RUNNING container, not just in the tag. A tag can be moved.
docker compose -p booksmart --env-file .env.prod exec booksmart \
  grep -c empty_mbp_discards /app/src/booksmart/feeds/nats_feed.py
```

### 42.4 D1's first live evidence is zero, and it does not close the question

`mbp.empty_frame_discarded` appears **0 times on all three products** since the deploy. That is the
counter `6e5a747` added, and it is the measurement D1's behaviour change was waiting for.

It is not an answer yet, and reading it as one would repeat the mistake §17 made. The window is
seventeen minutes of ordinary RTH tape, which is exactly the condition under which all seven earlier
probes also found nothing. The three conditions that should produce an empty book are the maintenance
break, a halt, and an unquoted symbol, and none of them occurred in the window. The probe scheduled
inside the 21:00 to 22:00 UTC COMEX break is still the deciding test.

What the zero does establish is that the counter is reachable and does not fire spuriously on healthy
tape, which is worth having before it is trusted as a trigger.

### 42.5 The recreate dropped 1.49 million events, and a third of them were MBO

Surfaced, not fixed, per the no-autonomous-fix rule. This began after the 18:42 recreate, is not caused
by any of the changes deployed, and had ended on all three products by 19:29Z.

**Two corrections to this section's own earlier drafts, because it was wrong twice in different ways.**

The first draft quoted the log line as `event queue full, dropping oldest`. No such string exists. The
real statement is `nats_feed.py:1027-1031`, `"NATS event queue overflow: dropped=%d maxsize=%d"`. The
counts in that draft were correct readings taken mid-flight; only the string was wrong, and it was
wrong because it was written from memory instead of from the source. That matters more than a citation
slip: grepping the invented string returns zero on a live, ongoing incident, so the check reported
"clear" for twenty minutes while the incident ran. It is a silent-failure check of exactly the kind
`feedback-no-claim-without-a-command` exists to prevent.

The second draft then said ES had broken the control and was dropping indefinitely. It had not. ES
stopped between 19:28:37 and 19:29:38, which the draft could not see because it was reading the
every-1000-drops warning rather than the per-minute observability line that carries the real state.
**Both errors have the same shape**: a hand-built check preferred over the instrument the system
already provides.

**The instrument to use is `large_trade.pipeline_observability`** (`logger=booksmart.main`, emitted
about once a minute). It carries `queue_overflow_drops`, a full `queue_overflow_drops_by_type`, a
separate `dropped_from_queue_by_type`, and `deserialize_drops_by_type`. All three of D12's counters
are in one line, per minute, already. Nothing needed to be built to see this.

Final totals, each confirmed stopped by two consecutive unchanged samples:

| container | total dropped | mbp | **mbo** | bbo | trade | deserialize errors |
| --- | --- | --- | --- | --- | --- | --- |
| `booksmart-1` (GC) | 108,581 | 50,625 | **39,194** | 18,020 | 742 | 0 |
| `booksmart-es-1` | 491,091 | 188,912 | **173,894** | 107,260 | 21,025 | 0 |
| `booksmart-nq-1` | 894,687 | 384,008 | **336,146** | 166,381 | 8,152 | 0 |

**1,494,359 events dropped in total**, including 29,919 trades, which is signal-path data and not only
book data.

**The control holds, and the cause is the startup seed.** `backfill.seeder` replays history through the
same `nats_feed` queue the live tick path drains:

```
GC  seed.complete 19:09:47.767  ( 8.907s)   drops end 19:09:52   ->  5s later
NQ  seed.complete 19:09:48.385  (22.265s)   drops end 19:09:53   ->  5s later
ES  seed.complete 19:10:46.712  (33.557s)   drops end ~19:29     -> 18m later, backlog drain
```

ES took eighteen minutes to drain rather than five. Its seed was the longest of the three and its log
carries a `backfill.chunk_retry instrument=ESU...` line the other two do not, so the ordering is
consistent with a longer replay leaving a deeper backlog. That is an explanation of the shape and not a
measurement of the drain rate; nothing here pins it.

**The finding worth acting on is the by-type split.** MBO is 36.1% of GC's drops, 35.4% of ES's and
37.6% of NQ's. That consistency across three products with different volumes is the point: **over a
third of everything this incident destroyed was MBO**, a stream that F14 proposes to delete outright,
that the council measured as live at 340.8 msg/s per instrument, and that is concurrently corrupting
the book through the `_levels` collision. Deleting MBO would have cut this incident by more than a
third and removed the collision in the same change. F14's value was argued on bandwidth and on
correctness; this is a third argument, measured, that neither document makes.

**Why it matters to this study specifically.** §37.8's integrity contract rests on the Python side
being able to tell a client when the book may be wrong. `_queue_overflow_drops_by_type` is one of the
counters D12 reads, and here it moved 1.49 million times across a window in which the renderer would
have drawn a clean book throughout. A SUSPECT flag that marks only the column during which the counter
moved would have marked nearly every column for eighteen minutes and conveyed nothing. That is the
council's design objection to D12 arriving as a live example rather than an argument.

`deserialize_errors` is 0 on all three, so D12's third counter stayed clean and the council's point
about it remains untested rather than refuted.

*Not measured and it matters:* the D3 and D1 changes have never executed against live Rithmic traffic.
Every claim about them in §38 and §39 rests on tests and on reading the source. The first deploy is
also their first execution, so the `mbp.empty_frame_discarded` count in the third verification command
is the first real evidence either way, and a count of zero across a maintenance break would be the
result that closes D1 rather than a result that proves nothing.

---

## 43. Both fixes to the two errors were themselves defective (2026-08-12)

Two errors were made and corrected earlier today: migration 0030 qualified a table with a schema it is
not in, and the first `probe_gateway_rtt.py` collapsed TCP and TLS into one failure count. An
independent read-only pass was run over both corrections. **It found a residual defect in each one, and
both reproduce.**

### 43.1 The migration guard pinned one spelling of the defect, not the defect

`tests/test_migration_0030_schema.py` asserted that the `op` call passes no `schema=` kwarg. Mutation
tested:

```
BASELINE (unmutated)                 rc=0  2 passed
M1 schema kwarg via constant         KILLED
M2 schema kwarg on drop only         KILLED
M3 qualified table name, no kwarg    SURVIVED   <-- 2 passed
```

M3 is `op.add_column("booksmart_data.liquidity_dynamics", ...)` with no kwarg. Alembic emits the same
qualified `ALTER TABLE` and the deploy aborts identically, so the guard was pinning a spelling rather
than the failure. `27b83a4` adds the table-name assertion; all three are killed after it.

This is the same shape as `new-guard-unpins-the-old-guard` in reverse. A guard written against the
exact form of the bug that occurred does not cover the form that did not occur, and nothing about a
green run tells you which you have. The mutation did.

### 43.2 The probe crashed on the one input that would matter most

The reporting block indexes `rows[head]` on the path where the head is neither usable nor in `broken`.
A DNS failure `continue`s before the row is written, so a head that does not resolve is in neither
collection:

```
configured head : head-that-fails-dns.invalid
fastest usable  : gw-ok.example
>>> KeyError('head-that-fails-dns.invalid') RAISED
```

Reproduced with a fake resolver. Fixed in `4f8fe9e`, which returns 1 and names the finding.

The cost of leaving it is not the crash. It is that a `KeyError` from a diagnostic reads as a broken
probe, so the run gets discarded and re-run rather than reported, and the actual finding, that the
configured primary has no address at all, never reaches anyone. That is the same failure mode as the
original TCP/TLS conflation: both turn a real result into an apparent tool malfunction.

### 43.3 The verifier could not run anything, and said so

*Worth recording as a procedure note.* The verifying pass had no working `python`, `ruff` or `docker`
in its shell. It reported both fixes **INCOMPLETE** rather than passing them on static reading, and
named exactly which claims were unverified at runtime. Its static findings were right, and both were
confirmed here by execution.

The lesson runs the other way from the usual one. The value came from a verifier that refused to
convert "I read it and it looks correct" into a pass. Had it done so, both residual defects would have
shipped behind a clean verification. `feedback-no-claim-without-a-command` is normally a rule about
what I may assert; this is the same rule holding on a reviewer, and it is what made the review useful
rather than reassuring.

---

## 44. The maintenance-break test: control taken, break run scheduled (2026-08-12)

D1 asks whether an empty MBP frame ever actually arrives, and the answer decides whether the discard at
`nats_feed.py:1186` needs to become a behaviour change or stays instrumentation. Seven probes during
RTH have found nothing, which is the expected result under the only conditions available in RTH, so it
is evidence of very little. The deciding conditions are the maintenance break, a halt, and an unquoted
symbol.

### 44.1 The control, taken today rather than assumed

An earlier scheduled run was killed during its wait and measured nothing, which cost only time. Before
re-scheduling, the control was taken live at 19:28Z on `GCG7:COMEX`:

```
SNAPSHOT_IMAGE          1   max raw levels a side = 22
   max raw levels in ONE msg: bid 22  ask 16
   total burst bytes        : 457
   snapshot depth 22 vs PEAK SIMULTANEOUS depth 23  (96%)
```

*Measured.* One message, non-empty, 96% of peak simultaneous depth. §38.1 measured 17 bid / 11 ask on
the same instrument days earlier, so the shape is stable and the number moves with the book.

**`GCG7` is the right instrument for this and the reason is not obvious.** It was doubted here on the
grounds that the front month is `GCZ6` (confirmed live: `rithmic.front_month_published ... GC ->
GCZ6`), so a probe on `GCG7` looked like it would measure an empty book because the symbol is unquoted,
which is one of the three conditions under test and would have answered D1 falsely. That was wrong.
`GCG7` quotes perfectly well, and it was chosen precisely because production is **not** subscribed to
it, so a fresh subscribe exercises the real subscribe path instead of silently joining an existing
subscription. Checking that before "fixing" the default cost one grep and saved the measurement.

The control also fixes the transport. `nats://localhost:4222` from the host fails with
`NoServersError`, which is the stale Docker Desktop port proxy recorded in §38.7. The route that works
is the compose network:

```
docker run --rm --network booksmart_default -e NATS_URL=nats://nats:4222 \
  -v "<repo>\scripts:/probe:ro" booksmart-booksmart \
  python /probe/probe_mbp_snapshot_depth.py GCG7 COMEX 25
```

### 44.2 What the break run will and will not settle

Two runs are scheduled inside the 21:00 to 22:00Z break, at 21:05Z and 21:40Z, both on `GCG7` so the
only variable against the 19:28Z control is the break itself. The second run exists because a snapshot
taken in the first minutes of a break can still be the pre-break book held open, which would read as a
non-empty result for a reason that has nothing to do with the question.

This settles the **fresh-subscribe** case only: what a new subscriber receives when the market is shut.
The **established-subscription** case is already covered for free and needs nothing scheduled, because
D1's counter is live in production and the three product containers hold their MBP subscriptions
straight through the break. `mbp.empty_frame_discarded` is at zero on all three as of 19:26Z. If it is
still zero at 22:00Z, that is the established-subscription half answered by the deployment rather than
by a probe.

Neither run touches the halt case or the unquoted-symbol case, and no result here should be read as
covering them.

---

## 45. STOP: MBO and MBP write the same dict, and it is corrupting the live book (2026-08-12)

Raised by the council against `docs/heatmap-poc-plan.md` as its Risk 1, and confirmed here
independently at source, in a reproduction, and against live telemetry. **Finished but unapplied**, per
the no-autonomous-fix rule. This is not a heatmap matter; it is a live signal-path defect on all three
products, and the heatmap study only found it.

### 45.1 The mechanism

Two writers, one dictionary, one key space. `feeds/rithmic/order_book.py`:

```
:116  level.total_size += size_delta                      # _update_level, the MBO path: a DELTA
:255  self._levels[key] = AggregatedLevel(..., total_size=size, order_count=1)
                                                          # _set_mbp_level, the MBP path: an ABSOLUTE
```

Both key on `(price, side)`. `main.py:5953-5971` drives both from one loop, on one `order_book`
instance, with **no flag, no branch and no gate**:

```python
elif isinstance(event, OrderBookEvent):        # MBO
    order_book.process_mbo_event(event)
    ...
elif isinstance(event, OrderBookSnapshot):     # MBP
    order_book.replace_mbp_levels(event.bids, event.asks, update_type=event.update_type)
```

### 45.2 Reproduced against the real class, both directions

*Measured.* Not a reading of the source, and not the council's word for it:

```
=== A: MBP absolute, then an MBO ADD on the same price ===
  after MBP snapshot 500       -> 500
  after MBO ADD 10             -> 510   (MBP truth is 500)

=== B: MBO ADD, MBP absolute, then the MBO DELETE arrives ===
  after MBO ADD 400            -> 400
  after MBP absolute 400       -> 400
  after MBO DELETE             -> 0     (MBP truth is 400)
  level still present?         -> False
```

**Case B is the severe one.** The level is not merely wrong, it is removed from the book. A price with
400 lots resting reads as empty to every consumer of `get_depth`, `get_resting_levels`,
`get_level_volume` and `get_total_depth`. Case A merely inflates.

### 45.3 It is live, and §17's "latent" is superseded

`docs/heatmap-poc-plan.md:106-110` treats the collision as latent because MBO returns nothing. §17
labelled that `[HYPOTHESIS]` and said it was unconfirmed; §22 then measured `mbo:NQU6` at 340.8/s. The
overflow incident in §42.5 is a third, independent confirmation from a different instrument entirely:

```
queue_overflow_drops_by_type   NQ  "mbo": 336,146      ES  "mbo": 173,894      GC  "mbo": 39,194
```

Events cannot be dropped from a queue they never entered. MBO is flowing on all three products.

### 45.4 The change, and its real blast radius

**The surgical change is one line: delete `order_book.process_mbo_event(event)` at `main.py:5954`,**
keeping `heatmap.on_mbo_event(event.action)` on the line below, which only counts actions and does not
touch the book. MBP then becomes the sole writer, which is what F3 already ruled and what §22's
400.6/s plus a seeding `SNAPSHOT_IMAGE` supports.

`_orders` is internal: it is read only by `process_mbo_event` itself and by `OrderBook.order_count()`,
and **nothing in `src/` calls that method**, so the order-level view is not consumed anywhere.

**The one real consequence, stated precisely.** `AggregatedLevel.order_count` is a different thing from
`OrderBook.order_count()` and it *is* consumed, at `indicators/liquidity/heatmap.py:184-185`. Measured:

```
MBP-written order_count      -> 1  (placeholder, _set_mbp_level hardcodes it)
MBO-written order_count      -> 3  (real count)
```

So removing MBO makes every level's `order_count` a constant 1. That is the council's Risk 2 and D3's
provenance problem, and it stops being latent the moment this change lands. It is not an argument
against the change: an `order_count` of 1 everywhere is *honest*, where today's value is a real count
maintained on top of a corrupted size. But `heatmap.py:184-185` should be read before, not after.

**The alternative** is to split `_levels` into an MBO-derived and an MBP-derived map and let readers
choose. That preserves `order_count` and costs a new concern in the class, a decision about which map
each of the six read methods uses, and a resync story for two maps rather than one. It is the larger
change and it is the one to pick only if `order_count` provenance turns out to be load-bearing.

### 45.5 Why this is not patched here

Three separate rules point the same way, which is unusual enough to record. The no-autonomous-fix rule
binds on any found bug. The STOP conditions bind on deleting substantial implemented logic that was not
mine, and `process_mbo_event` is 80 lines of working order-book reconstruction. And the council's Risk 1
says a live-corrupting MBO is a STOP-and-report finding rather than something to roll into a deploy.

What is needed is one word on which of 45.4's two shapes to take. The one-line version can be pinned
red-first with a test built from the reproduction above, and that test is worth writing either way,
because it fails today on `main`.

**Ruled and applied 2026-08-12. Neither shape survived contact with the tree; see §46.5.**

---

## 46. The Codex review, the control it asked for, and D1 answered (2026-08-12)

### 46.1 The verdict: do not rule yet, on six claims

An adversarial second opinion was run against the MBP-first architecture ruling, read-only, on the
tree. It returned:

| | Claim under review | Verdict |
|---|---|---|
| A | MBP-first is the right fork | **UNPROVEN.** Supported at bridge level, since MBP has `SNAPSHOT_IMAGE` while MBO's enum is only NEW/CHANGE/DELETE. But the deciding "full book" evidence is `MESU6`-only. |
| B | The snapshot is not truncated | **REFUTED.** Snapshot coverage against subsequently touched prices is not an independent control, because one shared upstream cap can limit the image and the updates alike. |
| C | Resync is detectable | **CONFIRMED.** MBP carries no sequence number; template 156 has timestamps only, and the normalized sequence field is populated for MBO alone. The bridge queue is bounded and lossy. |
| D | Reversibility is high | **UNPROVEN.** Reintroducing MBO later needs separate book adapters, an authoritative-source policy, a raw MBO sidecar for any identity feature, and provenance for order counts. |
| E | Zero-size deletes survive the bridge | **CONFIRMED.** No filter at `MessageRouter.cs:264-276`; size 0 reaches Python. One FIFO drain, so no intentional reordering. `Math.Min` at `:259-260` can still silently drop unmatched trailing entries. |
| F | Five load-bearing overclaims | **CONFIRMED.** Listed at §37.5, which already conceded all five before this review ran. |

Its bottom line was **"do not rule yet"**, wanting two things: independent product-local snapshot-depth
evidence for GC, ES and NQ, and a specified MBP integrity contract. The first is now supplied below.

**A trap found while verifying E, and it is the most dangerous line in the bridge.**
`MessageRouter.cs:258` reads:

```csharp
// Filter out zero-price or zero-size entries to minimise payload.
```

The loops directly beneath it, `:263-276`, copy **every** entry unconditionally. There is no filter.
The code is right and the comment is wrong, and the direction matters: **size 0 is the MBP delete
encoding**, consumed by `_set_mbp_level`'s `if size <= 0: self._levels.pop(key, None)`. A contributor
who reads the comment, notices the mismatch and makes the code obey it would silently break every MBP
delete, so levels would rest forever and the heatmap would show liquidity that has already been pulled.
It is a stale comment, not a defect, and it is left in place rather than edited here because it is
outside this study and belongs to whoever next touches that file. Recorded so the trap is written down.

**One correction to the review itself.** Its finding F reads the claims at their original §36 sites
without §37.5's withdrawals, which predate it. The claims and their retractions were both already in
the document; what was missing was any signal at the point of claim, and §36 now carries three forward
pointers so a reader cannot take a withdrawn sentence at face value.

### 46.2 The cross-product control: no shared cap, and §37.6 closes

§37.6 asked for exactly one thing: the same probe on a non-front-month contract of each product. Run
2026-08-12, three products simultaneously so time of day is not a confound, plus the GCG7 control from
§44.1 and a fourth GC contract taken minutes later.

| Contract | Taken | Snapshot depth | Peak simultaneous | Coverage | Burst bytes |
|---|---|---|---|---|---|
| `ESZ6:CME` | 20:24Z | 76 bid / 41 ask | bid 77 / ask 46 | **99 %** | 1,245 |
| `NQZ6:CME` | 20:24Z | 35 bid / 26 ask | bid 36 / ask 28 | **97 %** | 688 |
| `GCG7:COMEX` | 19:28Z | 22 bid / 16 ask | bid 23 | **96 %** | 457 |
| `GCJ7:COMEX` | 20:35Z | 15 bid / 11 ask | bid 16 / ask 12 | **94 %** | 329 |

*Measured.* Four contracts, three products, four different depths: **76, 35, 22, 15**. None is a round
number. Each sits within one level of its own instrument's peak simultaneous depth.

**This is the independent control finding B said was missing, and it refutes the cap hypothesis.** A
fixed top-N cap must bind at the same N on every instrument; that is what makes it a cap. Four
instruments returning four unrelated depths, each tracking its own book to within a level, is not
consistent with any shared ceiling at or below 76. The §36 conclusion therefore survives, but it now
rests on cross-product variation rather than on the same-stream comparison that could not exclude a
shared cap. **§37.6 is closed.** Codex's finding A, which turned on the evidence being `MESU6`-only,
is answered by the same table.

A second consequence, for the renderer rather than the protocol: the products this study actually
targets peak at **15 to 77 levels a side**, not the 1,454 measured on MES. `depth_levels: 3000` is not
a near constraint for GC, ES or NQ; it is two orders of magnitude clear.

### 46.3 A second subscribe to the same contract returns no snapshot

Unplanned, and it is the most consequential finding of the session.

A third probe on `GCG7` at 20:24Z returned **465 MBP messages and zero `SNAPSHOT_IMAGE`**, where the
same contract on the same route had returned one at 19:28Z. Two explanations fitted and were
confounded: GCG7 was a **second-touch** contract, and its book was **shallow** (4 levels a side against
ES's 77).

The discriminator was a never-touched contract of the same product in the same minute. `GCJ7` at
20:35Z, book of 16 levels, **returned a snapshot**. Shallow-book is refuted; second-touch survives.

The break window then supplied **two** controlled pairs, 35 minutes apart, each pairing a touched
contract against a never-touched one of the same product within a minute of each other. This is
stronger than the discriminator, because market state is held constant inside each pair:

| Instant | Contract | History | Watch | Result |
|---|---|---|---|---|
| 21:05Z | `GCG7` | 3rd touch (19:28Z, 20:24Z) | 300 s | **0 messages of any kind** |
| 21:06Z | `GCM7` | never touched | 60 s | **1 `SNAPSHOT_IMAGE`**, 4 bid / 1 ask, 119 bytes |
| 21:40Z | `GCG7` | 4th touch | 300 s | **0 messages of any kind** |
| 21:41Z | `GCQ7` | never touched | 60 s | **1 `NO_BOOK`**, 0 levels |

The touched contract gets five minutes of silence; the fresh contract beside it gets an answer within
about a second, on both occasions, and the fresh answers differ from each other (`SNAPSHOT_IMAGE` on a
quoted contract, `NO_BOOK` on an unquoted one), which shows Rithmic was discriminating rather than
emitting a canned reply.

**The re-subscribe failure has two shapes and they are one defect.** At 20:24Z, with the market
trading, GCG7 returned 465 messages and no image. In the break it returned nothing at all. The
difference is only that a shut market generates no deltas either; what is constant across all three
re-subscribes is that **no `SNAPSHOT_IMAGE` arrives**. Deltas resume because they are broadcast to a
stream Rithmic still considers live. The image is the thing tied to establishing a subscription, and
that is what is not repeated.

**The mechanism, measured rather than inferred.** The bridge log settles where the image is lost, and
it is not the bridge. `SubscriptionManager.SubscribeMarketData` dedupes on `symbol:exchange` at `:72`,
logging `rithmic.already_subscribed` at **Debug** and returning without asking Rithmic; but
`UnsubscribeMarketData` at `:138-145` removes the key, so a later subscribe passes the local dedupe.
Both halves are visible in the log:

```
21:05:40.095Z nats.command_received        subscribe GCG7 COMEX
21:05:40.095Z rithmic.subscribe_market_data GCG7 COMEX update_bits=7   <- reached Rithmic
21:05:56.327Z nats.command_received        subscribe GCG7 COMEX
                                                                       <- no rithmic.* line: deduped
```

So on the second touch the bridge **did** ask Rithmic, with the same `update_bits=7` as a first touch,
and Rithmic answered with nothing. The image is withheld upstream. The same pair repeats at
21:40:48.729Z and 21:41:02.819Z.

The 16-second gap is two probes overlapping by accident, and it is useful: it caught the local dedupe
path in the same window as the upstream one, so the two can be told apart rather than assumed.

**The control the probe itself demands, now run.** `probe_mbp_snapshot_depth.py:113-116` warns that a
failing Rithmic connection produces this exact silence on a valid symbol. It does not apply here. The
bridge log carries no `connection_error` of any kind between 19:11Z and 21:50Z; the last errors are
`rithmic.live_bar_connection_error`, `rp_code=[13, permission denied]`, ending 19:07Z, and those are
the **HISTORY_PLANT** live-bar client, a different plant from the market-data one under test. The
positive controls are stronger still: GCM7 at 21:06Z and GCQ7 at 21:41Z each returned a message from
the same bridge in the same minutes as GCG7's two silences.

**Two consequences.**

1. **Codex's overclaim 3 is confirmed by measurement, not just by argument.** "Seed re-delivered on
   every reconnect" is false as stated. A subscribe is not a guarantee of a snapshot. Any resync design
   that assumes one will hang silently on the case where none arrives, and it must therefore carry a
   timeout and a fallback rather than waiting.
2. **Probe methodology.** A contract is single-use for snapshot measurement within a session. The
   script's own `ABORT` guard did not catch it, because that guard listens for two seconds and a quiet
   pre-break book can be silent that long. **A re-probe of a touched contract measures the re-subscribe
   path, not the contract**, so it is void as depth evidence while still being a real result about
   re-subscribing. The break runs are the worked example: `break_run.sh` pointed both of them at GCG7,
   which is exactly the mistake §37.6 and item 2 of the work list warned about, and the only reason the
   break question got answered at all is that GCM7 and GCQ7 were run alongside on clean contracts.

**What is still not known.** Every re-subscribe measured here follows an explicit unsubscribe from this
same probe. Whether a snapshot returns after a genuine bridge reconnect, where Rithmic's own session
state is torn down rather than asked to drop one stream, is **not measured and it matters**: that is
the case the reconstructor actually depends on. The safe design is the same either way, since a
timeout and a fallback cover both, but the claim "reconnect re-delivers the seed" remains unproven in
the direction that counts.

### 46.4 D1 answered: Rithmic signals an empty book with NO_BOOK, not an empty frame

The discard under review is `nats_feed.py:1186`:

```python
if not bids and not asks and update_type not in (1, 2):
```

so CLEAR (1) and NO_BOOK (2) are already exempted and propagated; only an empty frame of some *other*
type is dropped. D1 asks whether such a frame ever actually arrives.

Four pieces of evidence, three of them new:

- **`GCM7`, in the break, quoted, first touch:** one message, a `SNAPSHOT_IMAGE` carrying 4 bid and 1
  ask. A shut market returns a **populated** snapshot, because resting orders persist through it.
- **`GCQ7`, in the break, first touch, and it has no book at all:** one message, **`NO_BOOK`**, zero
  levels. This is the unquoted-symbol case that §44.2 said neither run would reach, delivered by
  accident, and it is the informative one. **When there is genuinely nothing to send, Rithmic sends the
  dedicated control message rather than an empty frame of another type.**
- **All three production containers, counted over their full logs rather than a `--since` window:**
  `mbp.empty_frame_discarded` = **0 / 0 / 0**, straight through the break. The counter logs on the
  first occurrence, so a zero here is a real zero and not a threshold artefact.
- `GCG7`'s two in-break runs returned nothing, and that is **not** evidence about the break. Both are
  re-subscribes and belong to §46.3. Reading them as a break result would have been the error: the
  contract that carries the most break coverage here, ten minutes of watch across two runs, is the one
  contract whose silence has a different cause.

**C7 is ruled: the discard stays instrumentation and does not become a behaviour change.** The protocol
already has a first-class way to say "no book", the code already exempts and propagates it, and the
frame the discard guards has not appeared in a break, on a bookless instrument, or across three
continuous production subscriptions. Keeping the counter costs nothing and remains the detector if that
ever changes.

**Stated honestly:** this is a strong negative, not a proof. The halt case is still untested, and "not
observed under the conditions that should produce it" is weaker than "cannot occur". The counter is
what would tell us otherwise, which is the reason to keep it.

### 46.5 §45 is fixed, and the shape recommended in §45.4 was wrong

Shipped as `ca993d8`. **Neither of §45.4's two shapes was correct, and the reason is in the tree rather
than in the analysis.**

§45.4 recommended deleting `order_book.process_mbo_event(event)` from the event loop, on the ground
that MBP is the sole writer. That is right for the live path and wrong overall: **`synthetic_feed.py`
and `replay_feed.py` emit only `OrderBookEvent` and never `OrderBookSnapshot`**, the sole construction
site of one being `nats_feed.py:1202`. `_seed_order_book` builds a deliberate `depth_levels` x
`orders_per_level` book from MBO ADDs. Deleting the call therefore leaves `FEED_MODE=synthetic`, a
command AGENTS.md documents, with a permanently empty book, silently. The full suite stayed green
across that change, so nothing would have caught it.

The rule is not "MBO never writes". It is **"MBO never writes a book that has an MBP source"**, and
that is a precedence question belonging to the class that owns `_levels`:

- `OrderBook._has_mbp_source` is set by the first MBP message of any kind, before the branches, so an
  empty snapshot or a bare clear counts.
- `process_mbo_event` returns immediately once it is set. Simulator feeds never set it and are
  unaffected.
- It is **sticky across `clear()`**, deliberately. It records a property of the feed, not of the book's
  contents, so a reconnect cannot reopen the collision window until the next snapshot lands.

This is also the "authoritative-source policy" Codex's finding D said was missing, in the smallest form
that resolves the live defect.

**Red first, then killed.** Both collision tests failed on `main` reproducing §45.2's measured numbers
exactly: `assert 0 == 400` for the vanishing price and `assert 510 == 500` for the inflated level.
Three mutations, each killed by the test that targets it, and M3 by exactly one test, which shows the
reconnect guard is load-bearing on its own rather than masked by the others.

| Mutation | Result |
|---|---|
| M1 drop the early return in `process_mbo_event` | KILLED by 4 tests |
| M2 never set the flag in `replace_mbp_levels` | KILLED by 4 tests |
| M3 reset the flag on `clear()` | KILLED by `test_the_mbp_source_survives_a_reconnect_clear` |

Gate: **5,459 passed, 27 skipped, exit 0**, ruff clean.

**One existing test was rewritten, and it is worth recording why.**
`test_a_modify_rebuilding_an_mbp_wiped_level_still_counts_one_order` asserted the opposite of the fix,
and its own docstring named the dual-writer wiring as its premise. It was pinning a *symptom* of the
collision: a MODIFY resurrecting a price MBP had deliberately deleted, with the order count floored so
the resurrected level looked plausible. It now pins the invariant that replaced it. Its four MBO-only
siblings are untouched and still cover the `order_count` floor.

**Two things left deliberately alone**, both pre-existing and neither caused by this change:
`heatmap.on_book_update(order_book)` and `level_reaction_monitor.on_book(order_book)` still run in the
MBO branch on a book that MBO no longer modifies, which is redundant work at the MBO message rate; and
`main.py` carries an em dash in a shutdown log string.

### 46.6 What this session changes for the POC plan's council REJECT

`docs/heatmap-poc-plan-council-review.md` returned **REJECT** with five blockers. Three of them move
today, and one of the council's own prescribed fixes is undermined by §46.3. The plan itself is
unchanged and still **NOT approved and NOT started**; this subsection only records status, because the
rewrite is the planning step the operator asked to be paused before.

| Blocker | Status after this session |
|---|---|
| 1. The F14 premise is false; §22 measures MBO live | Unchanged, and still correct. |
| 2. Risk 1 has already fired, so the plan cannot execute | **Resolved.** The defect is fixed in `ca993d8` and written up at §45 and §46.5. Their reproduction is line-for-line the one in §45.2. |
| 3. S2 and Step 0.12 unachievable; Risk 5 backwards | Unchanged. Both C# sites still subscribe MBO with no `data_types` check. |
| 4. `mark_unseeded()` keys on process uptime | Unchanged as a defect, but **their fix no longer works as written**; see below. |
| 5. The sampler's naive `sleep(0.05)` guarantees scars | Unchanged. Still a one-line fix. |

**Blocker 4's prescribed fix collides with §46.3, and this is the new finding.** The council says to
"derive unseeded from the condition itself (no `SNAPSHOT_IMAGE` since the last CLEAR, `NO_BOOK` or
subscribe), not from a process-uptime proxy". That is right about the proxy and wrong about the
replacement, because §46.3 measured that **a re-subscribe does not deliver a `SNAPSHOT_IMAGE` at all**.
Under the proposed rule a book that reconnects and re-subscribes latches unseeded permanently and the
heatmap renders nothing for the rest of the session, which is a worse failure than the one being fixed:
it is silent, total and indistinguishable from a dead feed.

Neither leg could have caught this. The council reviewed on 2026-08-12 before the 21:05Z and 21:40Z
pairs were taken, and the plan's own §37.5 still recorded the seed as re-delivered on every reconnect.

The condition-derived rule is still the right direction. It needs the timeout and fallback §46.3
already argued for: unseeded latches on CLEAR, `NO_BOOK` or subscribe, clears on `SNAPSHOT_IMAGE`, and
**escalates to a distinct visible state after a bounded wait** rather than waiting forever. The wait
should be sized from §44.1's measured 0.6 s to 23.6 s seed latency, not guessed.

**Council open question 4 is answered.** They listed "whether the full-suite failure is pollution or
ordering. It passes alone; not bisected." It is **neither**. It was a torn read of the shared working
tree: the other session's commit `16345ea` added `warm_up_buckets` to `tracker.py` and `tests/test_svi.py`
together at 19:00:34Z, four minutes after the failing run ended, and `sys.modules` held the stale
tracker across 3,609 collected tests. Full diagnosis in `tasks/lessons.md`. Nothing to bisect, and no
pollution to find.

---

## 47. The plan is rewritten, and six facts the rewrite established (2026-08-13)

`docs/heatmap-poc-plan.md` is now **rev 2**, written against the council's eight-item "What the plan
should be instead" list. All eight are addressed in the plan itself and the mapping table is its §0, so
it is not repeated here. What belongs in the study is the handful of measurements and source facts the
rewrite had to establish to close those items, because each one is reusable outside the plan.

### 47.1 §22.2 and §46.3 are not in conflict, and the difference is the connection

This is the finding that unblocked the council's blocker 4, and it looked like a contradiction for a day.

* §22.2 measured `SNAPSHOT_IMAGE` arriving on **every** reconnect: 6 images against a reconnect delta of
  2, over 3 products, in one 601 s window.
* §46.3 measured a **re-subscribe returning no image at all**, on two controlled pairs.

Both are right, because they are different paths. A connection-level reconnect re-subscribes on a
**fresh** connection, so Rithmic's dedupe state, which is per-connection, does not suppress the image.
The withheld-image case in §46.3 is a **command-driven** re-subscribe over a connection that already
carried that contract: a roll, or a manual unsubscribe followed by a subscribe.

*Mechanism, not measured directly.* The per-connection scoping is inferred from the two results plus the
bridge's own `SubscriptionManager` dedupe on `symbol:exchange`, not read off a Rithmic specification.
What is measured is that the two paths behave differently, and that is enough to design against: **a
seeding rule may wait for an image after a reconnect, but must never wait forever after a re-subscribe.**

### 47.2 `rithmic.status` already exposes the bridge-side MBO state, so the F14 orphan is measurable

`BridgeMetrics.cs:109` publishes `MboActive` and the status payload carries `MboCount`; the serializer
uses `SnakeCaseLower` (`:194`), so on the wire they are `mbo_active` and `mbo_count`. `Program.cs:136`
sets `metrics.MboActive = connection.Subscriptions.ActiveMboSubscriptions.Count > 0`.

*Confirmed by reading the source.* This matters because F14 removes MBO on the Python side only, and the
bridge keeps subscribing regardless (`RithmicConnection.cs:101-102`). Without this field the residue is
an assumption; with it, the orphan is a number today and its removal trigger is observable with no C#
change and no new instrumentation. The plan's §5.1 uses `mbo_active == false` as exactly that trigger.

### 47.3 The bridge publishes three connection states, at 1 Hz, which bounds any detector built on them

`Program.cs:128-132`: `state` is `STREAMING` once authenticated, `CONNECTING` while the socket is open
pre-auth, `DISCONNECTED` otherwise, refreshed every 1000 ms. Python already reads it and already tests
membership of `("STREAMING", "CONNECTED")` at `nats_feed.py:427-430`.

*Confirmed.* Two consequences. First, an **in-process** Rithmic reconnect is observable from Python with
no new plumbing, which is what the council's blocker 4 needed and what the bridge's `uptime_seconds`
cannot provide. Second, the 1 Hz refresh is a hard floor: a sub-second reconnect can pass unobserved, so
any freshness rule built on `state` alone has a sub-second blind window and needs the book's own CLEAR,
`NO_BOOK` and `clear()` triggers underneath it.

### 47.4 MBO is about 37 percent of NQ's Python tick queue, and that is now F14's leading argument

`ca993d8` fixed the `_levels` collision by precedence, which removed F14's corruption argument. What
replaces it is queue competition, computed from §22's BENCH 0 over the same 601 s window:

```
mbo:NQU6  202,075     mbp:NQU6  237,551     bbo:NQU6  109,433
MBO share of those three: 202,075 / 549,059 = 36.8 %
```

`NatsFeed` puts every tick type on one bounded `asyncio.Queue(maxsize=50_000)` (`nats_feed.py:190`).
Every MBO message is received, MessagePack-decoded and enqueued, then discarded by the early return at
`order_book.py:61-62`. Under saturation it evicts MBP, which is the heatmap's only input. Not
hypothetical as a condition: §38.7 measured 83 `coverage.ingest_loss_events_overflow` events on GC.

*Measured for the share; mechanism for the eviction.* Nobody has yet observed MBP specifically evicted by
MBO pressure, so the second half is a mechanism claim rather than a measurement, and BENCH 3 is where it
would become visible.

### 47.5 Emptying `RITHMIC_INSTRUMENTS` cannot disarm the connect-loop MBO subscribe

The council left this open, noting the value was not read because the redaction rule binds. It does not
need to be read. `RithmicConnection.cs:101-102` calls `SubscribeMarketData` and `SubscribeDepthByOrder`
on **the same iteration of the same loop**, so emptying the instrument list removes trade and BBO for
every product along with MBO.

*Confirmed by reading the source.* The open question is closed as **no**, and no `.env` file was opened
to close it.

### 47.6 One refinement to the council's reading of the C# gating

The council wrote that the C# MBO sites have "no `data_types` check". That is right for
`RithmicConnection.cs:101-102` (the connect loop) and for `CommandListener.cs:119-121` (the `roll` case).
It is **wrong** for the third: `CommandListener.cs:96-97`, the `subscribe` case, **is** gated,
`if (cmd.DataTypes?.Contains("mbo") == true)`. Two ungated paths, not three. It does not change the
conclusion, since the connect loop alone is sufficient to keep MBO flowing, but a future reader chasing
the C# half should know which site is already correct.

## 48. §34 corroborated independently at nine times the sample, and what it still cannot settle (2026-08-13)

A second session ran a long MBP capture overnight without knowing §34 had been written, and it
reproduces §34 exactly. Recording it here as corroboration, not as a finding: **§34 is the section
that owns this result** and nothing below changes it.

*Measured 2026-08-13, 960 s of continuous capture inside the `booksmart` container, subscribing to
`rithmic.mbp.>` and decoding every message.* **166,671 messages, 0 decode errors.**

| | §34 (2026-08-12) | this capture (2026-08-13) |
|---|---|---|
| messages | 18,723 across two windows | 166,671 across one 16-minute window |
| widest array, any side, any message | 1 | **1** |
| largest payload | 85 bytes quoted | **97 bytes** |
| by product | GC / NQ / ES all 1 | GCZ6 99,722, NQU6 53,438, ESU6 13,511, all 1 |

The level-count histogram is degenerate: `1 level -> 166671 messages`, no other bucket. Sampled every
120 s throughout, the widest array never moved off 1 at any point in the window. The update_type
histogram is 7 (SOLO) 94,468, 4 (BEGIN) 35,571, 6 (END) 35,571, 5 (MIDDLE) 1,061; BEGIN and END are
equal to the message, which is what a well-formed bracketed stream should look like.

**What it does not settle, and why the run was inconclusive on its own question.** The capture was
started to hunt a `SNAPSHOT_IMAGE` (update_type 3) and saw **zero** in 166,671 messages. That is not
evidence of absence: `rithmic.status` reported `reconnects: 3` at both ends of the window, so no
reconnect occurred and no subscribe was issued, which are the only two events that would produce one.
§35 and §36 had already answered this by the harder route: a duplicate subscribe never reaches
Rithmic, so the negative was a bridge artefact, and the snapshot when it does arrive is the full book
in one message at about 20 KB. **Read §36 as the answer.** This section only confirms that a steady
stream carries no snapshots, which is the uninteresting half.

### 48.1 Correction: the host cannot reach NATS BY DESIGN, and the first explanation given was wrong

The probes in this section all had to run inside a container, because `localhost:4222` times out from
the host. That was first written up as the compose-drift trap in `AGENTS.md`, auto-heal restarting a
container rather than recreating it so a `ports:` change never lands. **That explanation is wrong and
is retracted here.** It was reached by reading `docker ps` and `docker-compose.yml` and stopping,
which is exactly the shape of a premise not verified.

What the evidence actually says, measured 2026-08-13:

- `docker inspect booksmart-nats-1` returns `HostPortBindings={}`, and `Created=2026-08-12T18:09`.
  The `ports: - "4222:4222"` line in `docker-compose.yml:150-151` was committed on 2026-08-05 in
  `44fbdbe`. A container created a week *after* the line, with no binding at all, cannot be a
  container that missed a recreate.
- The compose labels name the real cause. The stack is built from **two** files:
  `docker-compose.yml` and `deploy/docker-compose.caddy.yml`.
- `deploy/docker-compose.caddy.yml:29-33` clears them deliberately:

  ```yaml
  nats:
    ports: !reset []
  timescaledb:
    ports: !reset []
  ```

  Its own comment gives the reason: the base compose publishes nats (4222/8222, no auth) and
  timescaledb (5432, default password) for local dev, and on a public VPS that contradicts "Caddy is
  the only exposed service", so the prod overlay wipes the host mappings. `!reset []` is a Compose
  merge reset rather than an append. It is a P10 security-review decision, not drift.

**Consequence for anyone probing this stack.** Restarting or recreating `nats` will not publish the
port, and a recreate on the live stack was very nearly done on that wrong premise. Probes run inside
a container (`docker compose exec booksmart python ...`), which is the correct method here and not a
workaround. `timescaledb` on 5432 is closed for the same reason and by the same two lines.

**What still stands from the original note.** Nothing about the drift trap; only the operational fact
that host-side NATS tooling does not work against the production stack.

## 49. F16 is built end to end, and writing its doctrine found a live-path defect (2026-08-13)

**Read §49.1 before the rest of this section.** Everything below is true of the tree. None of it is
true of the running system, and for part of one day the live prompt said otherwise.

F16's three tasks all landed today: the trade input (`efab316`), the five-state mapping (`f8d74e0`),
and the doctrine everywhere it exists. The design calls and the full surface list are in
`docs/heatmap-architecture-decisions.md` and `tasks/f16-five-state-2026-08-13.md`; three things
belong here because they change what a later session should expect from the running system.

**The producer now enforces near/far, so doctrine 6 stopped being reader advice.** A marker beyond
`near_max_ticks` arrives as `MAGNET_TARGET` or `INTEREST_FADING` and carries `implication: NEUTRAL`.
The direction the four-way sign flip used to invent for far depth is no longer offered to anyone,
which is the whole point: it was a direction taken on a level price had not approached and could not
be delete-checked against.

**GAP-1 is partly closed, for the markers only.** The marker path carries its own trade count and
splits on it, so for a marker the no-print question is answered at the producer rather than by the
Cumulative Delta cross-read. It is UNSIGNED volume, so it says whether anything traded, not who
lifted whom. S6_PHANTOM and `heatmap_removed_levels` are untouched and the gap stands there.

**The defect. `bias_tracker._eval_dynamics` matched a `PULLING@` token on `at_key_level` and price
proximity only, never on `marker_state`.** Probed and confirmed: the token fired identically on
`PULL_UNFILLED`, on `ABSORPTION` and on `INTEREST_FADING`. Since the doctrine says a `PULLING@` at
the level a lean rested on cancels that lean, and `ABSORPTION` there means the level was FILLED, the
invalidation fired on the event that confirms the read. This pre-dates F16 - the bucket always mixed
the three - and only became fixable once a field distinguished them.

### 49.1 CORRECTION: F16 is in the tree and not in the system, and the prompt said otherwise for a day (2026-08-13)

**Nothing above is deployed.** `src/` needs an image rebuild and has not had one. Measured that day
in all three product containers: **zero** files under `/app/src/booksmart/indicators/liquidity/`
mention `marker_state`. No live marker carries a state, the four-way sign flip is still what runs,
and every "now" in the paragraphs above describes the tree.

**The doctrine half shipped anyway, because `skills/` is a bind mount.** `./skills:/app/skills` is
mounted on all three product services and `_load_skill` runs on every prompt build, so the seven
skill files `d98be62` touched reached the live model with no deploy and no restart. For part of
2026-08-13 the prompt told the model that a far marker "arrives as `MAGNET_TARGET`", that
`implication: NEUTRAL` is enforced before it sees it, and that the unwanted direction "is never
offered" - about an emitter that stamps none of it. That is worse than the doctrine being absent,
because it withdraws a direction the model was in fact still being handed, so the far-depth reads it
was meant to suppress went out unlabelled instead.

**Withdrawn in two commits**, `6c25e41` for `skills/specialists/liquidity.md` and `1ecdc01` for the
six product skills. The three later commits on those files are preserved, and the golden pins were
recomputed rather than reverse applied, because a pin is a function of the whole assembled prompt
and has no per-commit share to give back. Verified after: zero files under `/app/skills/` in any of
the three containers carry any of the five state names, against a positive control on the same path
of 15 files found and `STACKING` in 7.

**Re-apply both at deploy, in the same change as the image rebuild**, by reverting those two
commits. Until then the live doctrine is the four-way sign flip, which is what the live code does.

**The rule this sets for the rest of the heatmap work**, since F17 onward keeps touching both
halves: a change spanning `src/` and a bind mount ships in two pieces on two clocks, and the
bind-mounted piece has no gate at all. Decide at write time which half goes live immediately, and
say in the commit how the two get back in step.

---

## 50. The `PULLING@` fix is applied, and applying it found a second, worse reader (2026-08-13)

Both readers are fixed in the tree and neither fix is deployed. §49.1 applies to this section too.

**Reader one, fixed in `c90ecfd`** with the operator's authorisation: `PULLING@` now matches
`PULL_UNFILLED` only. Five tests through the public `parse_trigger` / `evaluate_trigger` path, three
of them red beforehand; six mutations applied and all six killed, two of them dying on exactly one
test each, which is what says those two tests pin decisions rather than describe them.

**The drafted fix was wrong in one place, and applying it is what exposed that.** The draft admitted
a marker carrying no `marker_state`, so that a trigger armed before the deploy would not go silently
dead. That premise does not hold: `context_engine.py:151-155` rebuilds `heatmap_dynamics` on every
snapshot from an in-memory `get_heatmap_summary` call, so no persisted row reaches the bucket and a
pre-F16 marker cannot appear in it. The fallback guarded an input the architecture makes impossible,
and the module's own rule, that missing data returns False rather than a fabricated flip, already
covered it. **A compatibility shim is a claim about a data path and needs the same probe as any
other claim.** Written from a plausible deploy story rather than from the producer, it would have
permanently widened the guard against a case that cannot occur.

**Reader two is the worse one, fixed in `d9b2fdc`.** `mech_dimensions._prospective_break` reads the
same bucket and accepted any directional pulling entry as evidence a level is about to break, which
under F16 admits `ABSORPTION`. **The defect is self-contradiction, not coarseness.** `_break_bias`
rules a realized break of a RESISTANCE LONG and of a SUPPORT SHORT; `PULL_UNFILLED` matches on both
sides and `ABSORPTION` inverts on both, so the published finding could be `state=BREAKOUT,
role=SUPPORT, bias=LONG`, and R2 reads that role. `ABSORPTION_WALL` has higher precedence and is the
correct state for this input, but `_absorption_wall` takes no `dynamics`, so a marker cannot reach
it.

**Two corrections to the first writeup of reader two**, kept because both errors are the recurring
kind. It is **not** pre-existing: before `f8d74e0` every pull took one sign per side, identical to
today's `PULL_UNFILLED`, so the bucket held no inverted arm and the function was consistent; F16
introduced the contradiction. And the open question it left was answerable by reading, since
`INTEREST_FADING` publishes NEUTRAL and the existing membership test already drops it, as the
function's own docstring says. Both survived because a finding was carried forward on the strength
of having been written down. **Re-derive a finding before acting on it**, which is the same shape as
the shim above: a plausible claim about a mechanism, never checked against the mechanism.

**A third reader is not a defect**, recorded so it is not re-found as one:
`trigger.py._check_dynamics` (`:237-259`) writes `PULLING_AT_LEVEL:{price}` attribution labels
without reading the state. Nothing branches on the label, so it is coarse rather than false.

**Two queued measurements, both needing a container.** Narrowing the token makes armed invalidations
fire less often, so leans live longer, and the size is unmeasured. Alongside it, the BREAKOUT
before-and-after count on one replay, F16's other accepted consequence.

## 51. How a probe reaches production, measured rather than assumed (2026-08-13)

Every measurement in this document had to get at a running system somehow, and the POC plan's
verification steps were written against a transport that cannot run. The transports are worth
recording once, because the next plan will need them and because getting this wrong reads as a
blocked probe rather than as a mistake.

**Two transports are closed, and both are closed harder than expected.**

- **A file under `scripts/` cannot run in a product container.** The Dockerfile's `COPY` block is
  `pyproject.toml`, `src/`, `alembic/`, `alembic.ini`, `skills/`, `config/`, and stops there.
  `scripts/` is also mounted nowhere: `rg '\./scripts|/app/scripts' *.yml` returns no matches. So it
  is absent from the image *and* absent from every compose file, which is one more door shut than
  `AGENTS.md` records.
  ⚠️ **Half of this expired on 2026-08-20 and the two halves now disagree, so measure which side of
  the rebuild you are on rather than trusting either sentence.** `2a051f1` (2026-08-20T17:29:07Z)
  added `COPY scripts/ scripts/` at `Dockerfile:27`, so the sentence above is false of the **repo**.
  It is still true of what is **deployed**: the product image was built at 2026-08-20T12:25:12Z,
  about five hours before that commit, and `ls -d /app/scripts` inside `booksmart-booksmart-1`
  answers `No such file or directory`. The mount half is unchanged and stays true either way. The
  discriminator is `docker image inspect booksmart-booksmart --format '{{.Created}}'` against
  `git log -1 --format=%cI 2a051f1`.
- **The NATS host port does not exist in production.** `deploy/docker-compose.caddy.yml:29-30` sets
  `nats: ports: !reset []`, wiping the merged mapping, and `deploy/HARDENING.md:91-95` documents
  that as the intent. This is not a variant configuration that a deploy might skip:
  `scripts/deploy.ps1:16` hardcodes `-f docker-compose.yml -f deploy/docker-compose.caddy.yml`, so
  the reset is unconditional on the only deploy path. A host-side subscriber has nothing to attach
  to.
  ✅ **This bullet was right, and it stayed unread for seven days while `AGENTS.md` carried a wrong
  cause for the same measured symptom.** D323 (2026-08-20) re-derived exactly what is written here,
  after the D279 bullet in `AGENTS.md` had explained the closed port as an accident of container
  age, which implied a recreate would republish it. It would not, for the reason stated above: the
  reset is a deliberate P10 boundary applied on every deploy. Worth carrying as the pattern rather
  than the fact, because the fact is now recorded twice: a correct cause in one document does not
  reach a wrong cause in another, and only the wrong one was being read.

**One transport is open, and it is enough.** *Measured.* Inline Python inside a product container
needs no file in the image and no published port:

```
docker compose --env-file .env.prod -p booksmart exec -T booksmart-nq python -c "<code>"
```

Run against the live stack it printed `CONNECTED nats://nats:4222` and then a real frame,
`rithmic.mbp.ESU6.CME` at 85 bytes, inside an 8 s wait. The container sits on the compose network,
where NATS is reachable by service name regardless of what the host mapping does. Alongside it,
`exec -T timescaledb psql` is open for the database half, re-measured the same day in `AGENTS.md`.

So the full matrix is: **no script files, no host port, and inline `python -c` from inside a
container carries everything.** A verification step that wants the bus should be written in that
form from the start.

**The general rule this is the second instance of.** Two true facts about a system compose into a
false conclusion very easily. Here, *`scripts/` is not in the image* and *the host port is reset*
are both correct, and *therefore this cannot be measured in production* does not follow, because
neither fact touches the path that actually works. `AGENTS.md` already carries the standing form of
this after two-thirds of its blocked-probe list turned out to be wrong on re-test: **re-test a
blocked probe before repeating that it is blocked.** The failure mode is that a wrong database name,
a shell path rewrite and a real refusal are indistinguishable from the error text, so an untested
inference and a measured wall read identically in a report. Add the compositional form to it: a wall
inferred from two facts, neither of which was a wall on its own, is not a measurement.

## 52. Four facts the POC council established about the book and the bridge (2026-08-13)

The two-model council on the POC plan measured against the live stack and traced the C# bridge. Four
of its findings are facts about this system rather than defects in that plan, so they are recorded
here where the next plan will find them. The plan defects stay in the plan.

**1. The routine daily CME break clears the order book, and no image follows.** *Measured, plus
mechanism.* `disconnect_market_feeds` calls `reset_market_runtime_state`, which calls
`order_book.clear()` (`main.py:5456`), and the log line one line later is the `Market feeds
disconnected: %s` that the council observed at 20:15:09Z and again at 21:00:12Z with the bridge
reporting `reconnects: 0`. The reopen re-subscribes on the same connection, and §46.3 measured on two
controlled pairs that a same-connection unsubscribe-then-subscribe returns **no** snapshot. Combined
with the zero type-3 messages in steady state that §48 found across 166,671 messages and that the
council re-confirmed on all three products, this says: **twice a day the book is emptied and then
rebuilt from deltas alone, with no image to anchor it.** That is a book-integrity fact independent of
any heatmap, and nothing today marks or reports it.

**2. `_queue_overflow_drops_by_type` counts events that were not dropped.** *Mechanism, traced.*
`nats_feed.py:984-988` increments the counter on `QueueFull` **before** deciding what to shed. A BBO
then sheds and returns (`:1004-1006`), but everything else evicts the oldest event (`:1008-1012`,
counted separately and by the *evicted* event's type) and re-enqueues at `:1016-1017`, which cannot
fail because a slot was just freed. So an MBP arriving at a full queue **always survives while
stamping `_queue_overflow_drops_by_type["mbp"] += 1`**, and the event actually lost is usually a
trade, landing in `_dropped_from_queue_by_type["trade"]`. Any future analysis that reads the overflow
counter as evidence of book corruption is reading a metric that means the opposite. The two counters
that do evidence it are `_dropped_from_queue_by_type["mbp"]` and `_deserialize_drops_by_type["mbp"]`.

**3. The bridge publishes status every 5 s; the 1 Hz figure is internal sampling.**
*Mechanism, traced.* `Program.cs:143` samples metrics at 1 Hz, but `NatsPublisher.cs:373` is
`await Task.Delay(TimeSpan.FromSeconds(5), ct)`, so 5 s is the cadence anything in Python can
observe. Any reconnect completing inside that window is invisible on `rithmic.status`. Also
`metrics.MboActive` is one global boolean over all instruments (`Program.cs:136`), so it cannot
report a single product's state: ES or GC keep it true while NQ is not subscribed.

**4. The bridge's DepthByOrder lifecycle is asymmetric across the three commands.** *Mechanism,
traced.* `CommandListener.cs`: **subscribe** gates `SubscribeDepthByOrder` on
`cmd.DataTypes?.Contains("mbo")` (`:96-97`), **unsubscribe** calls `UnsubscribeDepthByOrder`
unconditionally (`:106`), and **roll** calls `SubscribeDepthByOrder` on the new symbol
unconditionally (`:121`). So a Python-side decision to stop requesting MBO does not produce the
stable state one would expect: the bridge keeps its subscription until the first unsubscribe tears
it down, and the next contract roll silently arms it again. **A capability withdrawn on the Python
side is not withdrawn at the bridge; it oscillates with the session and roll calendar.** Worth
knowing before any future change that stops requesting a data type.

**What these four have in common**, and why they are together: each is a place where the observable
signal and the underlying state disagree. A counter that names the wrong event, a status topic with
a 5 s blind window and a global flag, a subscription that reappears on a roll, and a book that is
silently delta-only for most of the day. **This document's measurements are only as good as the
instruments, so an instrument defect is a feasibility finding.**

## 53. §46.3 is solved: the market-data unsubscribe has never worked (2026-08-13)

**This is not fixed.** It is a defect in the C# bridge and the project rule is that the operator
rules on the fix. The change and the test are given at the end so the decision is one word.

§46.3 measured four times that a re-subscribe to a touched contract returns no `SNAPSHOT_IMAGE`, and
concluded, correctly but without a cause, that "the image is withheld upstream". The cause is now
measured, and it is not upstream policy. **We never actually unsubscribe.**

**The proof chain, each link measured.**

1. **Source.** `SubscriptionManager.SubscribeMarketData` builds its request with
   `UpdateBits = updateBits` (`:86-93`, LastTrade | Bbo | OrderBook = 7).
   `UnsubscribeMarketData` builds the same message type **without the field** (`:149-155`).
   Protobuf omits an unset field, so the frame goes out with no update bits.
2. **Rithmic rejects it, and names the field.** Every unsubscribe draws
   `rithmic.subscription_error` carrying `rp_code "1010, update bits field is missing."`. That event
   is emitted only by `HandleMarketDataResponse(ResponseMarketDataUpdate)`
   (`MessageRouter.cs:373-385`), so it is the reply to the market-data request and to nothing else.
   Observed 3 of 3 products at 21:00:02.885Z (ESU6), 21:00:12.743Z (NQU6), 21:00:20.203Z (GCZ6).
3. **The bridge does not notice.** `:145` removes the key from `_activeSubscriptions` *before* the
   frame is sent, and nothing reconciles that set against the response. Local state says
   unsubscribed; Rithmic's says subscribed.
4. **The subscription is still live 53 minutes later.** The bridge log from 20:21:59Z to 21:52:59Z
   contains the three unsubscribes at 21:00 and **zero `rithmic.subscribe_market_data` events after
   them**. At 21:53:24Z, ESU6 and NQU6 were still publishing MBP, and GCZ6 was quoting 4280.5 a
   minute earlier. Data resumed at about 21:48 when the market reopened, with nothing re-subscribed.

**The control is inside the measurement, which is what makes it strong.** The same command sends two
unsubscribes microseconds apart, on one connection, for one symbol. `UnsubscribeDepthByOrder`
returns `rp_code "0"` (`rithmic.dbo_subscription_ok`, `MessageRouter.cs:405-417`) and **MBO genuinely
stops**: `mbo_active` reads `false`. `UnsubscribeMarketData` is rejected and **market data genuinely
continues**. One accepted and took effect, one rejected and did not, under identical conditions. No
appeal to market state, connection health or timing can explain that split.

**What it explains.** A re-subscribe is not a new subscription, because the old one was never
released, so no image is owed and none is sent. Deltas continue for the same reason. That is exactly
the shape §46.3 recorded and could not account for: 465 messages and no image with the market
trading, silence in the break. §46.3's own evidence contained the clue and it was not followed:
it quoted the *subscribe* reaching Rithmic and asked why Rithmic stayed quiet, without ever checking
the response to the *unsubscribe* that was supposed to have released the stream.

**What it implies, and this is the part that matters for the POC.** The POC plan's operator decision
4 asks the operator to accept that no re-seed lever exists and to design marking-only around that
absence. **The lever may exist and be one field away.** If the unsubscribe carried `UpdateBits`,
Rithmic should accept it, the stream should genuinely tear down, and the next subscribe should be a
genuine new subscription owed a snapshot, which is what §46.3's fresh-contract controls (GCJ7 and
GCM7 both returned images) say a genuine new subscription gets. *Not measured and it matters:* that
last step is an inference from the fresh-contract behaviour, not an observation, and it cannot be
observed without the fix.

**Scope is wider than the heatmap.** Every unsubscribe path is affected. On a contract roll,
`UnsubscribeMarketData(oldSymbol)` also fails, so the retired contract keeps streaming into a book
keyed `(price, side)` with no instrument dimension. The stale-contract contamination is therefore
worse than a reading of the Python docstring suggests: the old data is not merely left queued to
drain, it keeps being produced. Subscriptions also accumulate at Rithmic for the life of a bridge
session, which is a leak nothing currently reports.

**The change, applied 2026-08-13 on operator authorisation.** The mask is now a single private
constant, `MarketDataUpdateBits` (`LastTrade | Bbo | OrderBook`), read by the subscribe and the
unsubscribe alike, so the two cannot drift apart again; drifting apart is what produced the defect,
and holding the value at one site is what stops a later edit from reopening it.

**The test that pins it is a unit test**, which corrects the first version of this section: it
claimed an integration test was unavoidable because every unit-level fake would accept a malformed
frame. That was wrong. `SubscriptionManager` takes its `sendFrame` as a constructor delegate, so the
test collects the real serialised bytes and parses them back with
`RequestMarketDataUpdate.Parser.ParseFrom`. There is no fake in the path; the assertion is made
against the same wire image Rithmic would have received. Two assertions, because the descriptors are
proto2 and the accessor cannot tell an absent field from one set to zero: `unsub.HasUpdateBits` for
presence, and `Assert.Equal(sub.UpdateBits, unsub.UpdateBits)` for the value.

Red first, then two mutations, each applied, killed and reverted:

| step | result |
| --- | --- |
| red, before the fix | fails on `HasUpdateBits`, message `unsubscribe must carry update_bits; Rithmic rejects it with rp_code 1010 otherwise` |
| fix applied | 204 of 204 green |
| mutation 1, drop `UpdateBits` | kills the presence assertion |
| mutation 2, send `LastTrade` alone | kills the equality assertion, `Expected: 7, Actual: 1` |

Mutation 2 is the one worth having. The presence guard sits in front of the equality guard, and a
guard in front can leave the one behind it unpinned; sending a wrong-but-present mask passes the
first assertion and dies on the second, so both are load-bearing.

An integration test is still worth writing, but it now proves a different thing: that Rithmic
answers `rp_code 0` and the data actually stops. The unit test proves our frame is well formed. The
integration test would prove the counterparty agrees, and it cannot run before the image is rebuilt.

**Applying it needs a `rithmic-bridge` image rebuild**, so it does not ship with a container restart;
deployment is held at the operator's instruction.

## 54. The 22:00Z reopen was watched and the watcher could not read what it caught (2026-08-13)

An observer ran inside the `booksmart` container from 21:47:44Z to 22:07:25Z, subscribed to the
wildcard `rithmic.mbp.>` so it covered all three products, printing a cumulative message count every
30 seconds. It was aimed at one question: does the CME reopen deliver a book snapshot
(`update_type == 3`), which would be a re-seed lever that costs nothing to use.

It did not answer that question. The parser indexed the msgpack payload as a dictionary and the
payload is a list, so every single message raised `AttributeError` and was counted as unparsed. No
field was ever decoded. The run is a null result on the question it was built for, and the reason is
our bug, not the feed's behaviour.

What the counter still shows, because a message that fails to parse is a message that arrived:

| time (UTC) | cumulative | per 30s bucket |
| --- | --- | --- |
| 21:48:46 | 1 | first message |
| 21:57:53 | 421 | about 20 |
| 21:59:54 | 775 | 43 |
| 22:00:24 | 14,814 | **14,039** |
| 22:00:54 | 21,550 | 6,736 |
| 22:07:25 | 64,059 | about 3,000 |

So the reopen is visible as a step of roughly 300 times the pre-reopen rate inside a single
30-second bucket at the 22:00 boundary. That is worth having on its own: the pre-reopen trickle of
about 40 messages per 30 seconds across all three products confirms the break is near-silent rather
than empty, and MBP does not stop being published during it.

**It is not evidence either way on the re-seed question.** A snapshot and a burst of deltas are
indistinguishable from a message count. The measurement stands open, and re-running it is cheap:
the fix is to index the payload as a list against the `_K_*` constants, where `[23]` is
`update_type`, and to bucket on that field rather than on a total. Recorded here rather than
retried immediately because the bridge fix in §53 changes what the reopen will do; measuring the
old behaviour now would answer a question about a version we are about to replace.

## 55. Codex cross-checked §53 and found a second defect the fix does not touch (2026-08-14)

Run against the repo read-only at high effort, on the four questions that could overturn the fix.
Verdicts: the causal claim **CONFIRMED**; sending the same mask on unsubscribe **CONFIRMED** as the
in-repo pattern, since template 105 retrieves the mask it stored at subscribe time and re-sends it,
and the full mask is exactly the set being removed rather than an additive instruction; the
pre-send local removal **CONFIRMED as a separate defect**; and the fix **UNPROVEN operationally**,
because a unit test cannot show a live `rp_code 0` and a stream that actually stops. That last one
is the same boundary §53 already draws and is not a new objection.

**The finding worth acting on is the third.** All three unsubscribe paths drop their local state
before the frame is sent, and none of them reconcile on the response:

| path | template | removes at | sends at |
| --- | --- | --- | --- |
| `UnsubscribeMarketData` | 100 | `:150-151` | `:164` |
| `UnsubscribeDepthByOrder` | 117 | `:176-177` | `:189` |
| `UnsubscribeOptionsByUnderlyingAsync` | 105 | `:231` | `:234` |

So the §53 defect had two independent causes and the fix removes one. The malformed frame is gone;
the pattern that let a rejected frame pass unnoticed is not. Any future rejection, or a send that
throws, still leaves the bridge's view and Rithmic's view divergent with nothing reporting it.

**Reconciling is not a small change, and this is the part Codex understated.** It said template-101
responses are only logged. They are, at `MessageRouter.cs:373-385`, but the reason is structural:
`response_market_data_update.proto` declares three fields, `template_id`, `user_msg` and `rp_code`,
and **no symbol and no exchange**. The handler cannot attribute a response to a request because the
descriptor gives it nothing to attribute with. The three errors on 2026-08-13 were tied to their
three unsubscribes by timestamp alone.

⚠️ **The sentence that stood here was wrong, and §56 replaces it.** It concluded that a
reconciliation fix therefore starts at the descriptor. It does not. The refuting fact is in the list
of three fields two sentences above, and I wrote that list without seeing it: `user_msg` **is** the
correlation channel. It sits on the request and the response at the same field number, and this repo
already uses it that way on this exact socket. No descriptor change is needed.

Not fixed, and not in this change's scope. Raised for the operator as the next decision.

## 56. The pre-send mutation is fixed at six sites, and the reject half is one measurement away (2026-08-14)

Operator instruction: "fix the pre-send removal defect too". Applied, pushed at `c935b0b`.

**It was six sites, not the three Codex named, and the three it missed are the worse half.** Every
subscribe also mutates before it sends:

| method | template | mutation | consequence when the send throws |
| --- | --- | --- | --- |
| `SubscribeMarketData` | 100 | add `_activeSubscriptions` | believes subscribed; the `alreadySent` guard then blocks every retry |
| `SubscribeDepthByOrder` | 117 | add `_activeMboSubscriptions` | same, for MBO |
| `SubscribeOptionsByUnderlyingAsync` | 105 | add `_byUnderlyingSubs` | believes the chain is subscribed |
| `UnsubscribeMarketData` | 100 | remove | believes released, still streaming |
| `UnsubscribeDepthByOrder` | 117 | remove | same |
| `UnsubscribeOptionsByUnderlyingAsync` | 105 | remove | same |

On the unsubscribe side a failed send leaves a stream running that nobody is reading. On the
subscribe side the dedup guard reads exactly the state the failed send left behind and
short-circuits, so one dropped frame keeps a symbol **dark until the next reconnect** and no retry
can reach the wire. That is the more damaging direction and neither Codex nor §55 named it.

**Compensating rollback, not reordering.** Moving the mutation after the send would drop the
atomicity that makes the dedup guards work, so two concurrent callers could both decide they were
first and both transmit. The mutation stays under the lock and is undone in a `catch`, in one
`SendOrRollbackAsync` helper shared by all six, for the same reason `MarketDataUpdateBits` is one
constant: six copies of a rule drift, one does not.

**Only the belief rolls back, never the intent.** `_activeSubscriptions` and
`_activeMboSubscriptions` model what Rithmic is believed to hold, so they roll back.
`_desiredFutures` and `_desiredMbo` model what was commanded and are deliberately left alone: after a
failed unsubscribe the intent to unsubscribe still stands, and after a failed subscribe the intent to
subscribe still stands and is exactly what the reconnect replay uses to recover.
`_byUnderlyingSubs` conflates the two, so it restores the **previous** entry rather than removing the
key, because the subscribe path is an indexer assignment and a bare remove would strand a chain
Rithmic still holds.

Red first, then a mutation per guard, each applied, killed and reverted:

| mutation | died |
| --- | --- |
| red, before the fix | all six, each on its own assertion |
| helper swallows instead of rethrowing | all six, on `Assert.ThrowsAsync` |
| neuter `SubscribeMarketData` rollback | that test only |
| neuter `SubscribeDepthByOrder` rollback | that test only |
| neuter `UnsubscribeMarketData` rollback | that test only |
| neuter `UnsubscribeDepthByOrder` rollback | that test only |
| drop the `else Remove` branch, options subscribe | that test only |
| naive bare `Remove` instead of restoring the prior entry | the overwrite test only |
| neuter `UnsubscribeOptionsByUnderlyingAsync` rollback | that test only |

Each per-site mutation killed exactly one test, which is the evidence that the tests discriminate
between sites rather than one broad test covering for the rest. The eighth row is a guard that the
red run could not have pinned, because before the fix there was no rollback to be naive about; it
exists because writing the comment about the overwrite case exposed a branch no test reached. 211 of
211 green with everything reverted.

### The reject half, finished but unapplied

A frame that was **sent and then rejected** is still unreconciled, and that is the case that actually
bit us on 2026-08-13. It needs the response attributed back to its request.

**§55 said that starts at the descriptor. That was wrong.** `user_msg` is `repeated string 132760` on
both `request_market_data_update.proto` and `response_market_data_update.proto`, and it is the
correlation channel. **No descriptor change is needed**, and the mechanism is not a hypothesis about
Rithmic: this repo already depends on it, on this exact socket. `RithmicConnection.cs:63-64` builds
`SubscriptionManager` and `FrontMonthResolver` from the same `SendFrameAsync`, and both correlate
through `user_msg`, at `FrontMonthResolver.cs:156` and `:185-188` for template 113 to 114, and in
`SubscriptionManager._pendingSearches` (`:60-67`, whose own comment says "echoed via user_msg") for
109 to 110.

**The one fact that is missing**, and it is *not measured and it matters*: whether template **101**
echoes it. 109 and 113 do. 101 is a different response and nothing here has ever put a `user_msg` on
a template-100 request, so the empty `user_msg` on the three rejections proves nothing either way.
There was nothing to echo.

**Why I did not just build it.** Measuring means putting a new field on a live market-data request.
If Rithmic rejects a template-100 subscribe carrying `user_msg`, every product goes dark, and
shipping a mechanism that silently does nothing is the exact defect class §53 just closed.

**The staged version that makes it safe, for the operator to accept or decline.** Put the correlation
id on the **unsubscribe only**, first. The downside is bounded by what is already true: that path has
never worked, so a rejection costs nothing that is not already lost. Then one deploy answers it,
because `HandleMarketDataResponse` already logs `user_msg`. A non-empty echo carrying our id means
the full reconciliation is buildable and safe to extend to the subscribe path; an empty one means the
route is closed and the answer cost one field on a call that was already failing.

Not applied. It changes what goes on the wire to a live venue, so it is the operator's call.

## 57. Both plan gates existed only in a transcript, and one of them says REJECT (2026-08-14)

Two gate reports on `docs/heatmap-poc-plan.md` were produced, read, acted on in conversation, and
never written to a file. They are now recovered verbatim and tracked:

| File | Agent | Verdict | Findings |
|---|---|---|---|
| `docs/heatmap-poc-plan-gate-design-completeness.md` | `opus-planner` | **READY WITH GAPS** | F1 to F14 |
| `docs/heatmap-poc-plan-council-2-review.md` | `opus-reviewer` council | **REJECT** | 20: B1-B5, M1-M8, 7 minors |

**Count, corrected twice and now taken from the document.** I first reported 20 from a compacted
summary. On recovering the file I said 12, which was wrong: that came from a grep matching only the
blocker headings, and it dropped M8 and all seven minors. The file's own cull line reads "20
verified", and 5 blockers plus 8 majors plus 7 minors is 20. The first number was right.

**So the answer to "are the plans a green light to build" is no, for one document.** The POC plan
carries five unresolved blockers, and four of the five are the same failure shape: a state machine
whose bad state is absorbing, or a trigger keyed on a counter that moves when nothing is wrong.

- **B1** D10 trigger 5 fires on the return to healthy, which normally arrives *after* the snapshot
  has re-seeded, so the trigger destroys the valid book it exists to protect.
- **B2** after the routine daily break the book can never return to `SEEDED`; `UNCONFIRMED` is
  absorbing, and step S5 certifies that outcome as success.
- **B3** D12's `SUSPECT` bit clears only on a `SNAPSHOT_IMAGE`, which does not occur in steady
  state, so the first firing is permanent.
- **B4** D12 keys `SUSPECT` on `_queue_overflow_drops_by_type`, which increments for an MBP message
  that was then successfully enqueued, so the flag fires precisely when the book is intact.
- **B5** D10's stated limit on trigger 5 is wrong in both its cadence and its bound.

B2, B3 and M6 turn on premises the rebuilt bridge is about to test. Rev 3 was written the same day
without waiting for it, and handles them by refusing to assume either way: see §58.

**Why they never touched the disk, since the loss is the more useful finding than the recovery.**
Four causes, in order of how much each one is worth fixing:

1. `opus-planner` and `opus-reviewer` are defined to *return findings, not edits*. A subagent report
   lands in context and nowhere else. That is the mechanism, and it is working as designed.
2. The precedent existed and I broke it. Council 1's review was written to
   `docs/heatmap-poc-plan-council-review.md` at the time. Nothing made council 2 follow it.
3. The proximate cause was the pivot: §53's live defect arrived mid-gate and took the session.
4. **The real failure is the alerting one.** I reported the *task* as pending, "rev 3 unwritten",
   through several turns. I never reported the *artifact* as at risk, that the findings existed only
   in a context window and would not survive compaction. A pending task reads as a schedule item. A
   volatile artifact is an incident, and it was never described as one.

The standing rule that closes cause 1, and the one thing here that generalizes past this sprint, is
now in `AGENTS.md`: a gate or review subagent's report is written to a tracked file before the next
action. Recorded also in `tasks/lessons.md`.

---

## 58. Rev 3 of the POC plan, and the five things measured while writing it (2026-08-14)

`docs/heatmap-poc-plan.md` is now rev 3, written against both gates of §57. It is **not reviewed**, so
nothing in it is settled. What belongs here is not the plan's contents but the facts that were measured
to write it, because each one outlives the plan.

**1. `NormalizedTick` carries no connection identity, so blocker B1 costs a bridge rebuild.** Read in
full: 25 keys, `Key(0) Type` through `Key(24) OpenInterest`, with `SequenceNumber` at `Key(18)` MBO-only
and `MbpUpdateType` at `Key(23)`. Nothing on the data path says which Rithmic connection a tick came
from. B1's defect is that D10's trigger 5 fired on a **status** message, which publishes every 5 s on a
different NATS subject with no ordering relation to the book data, so the healthy-return status normally
arrives *after* the snapshot has already re-seeded and destroys the valid book it was meant to protect.
The only fix that closes it is a generation counter stamped on the tick itself, which is a C# field and a
new image. That cost is what collapsed the bridge-side MBO orphan into the same change: rev 2 had
accepted the orphan on the sole ground that closing it needed a rebuild, and once the rebuild is
happening anyway the ground is gone.

**2. The bridge never publishes the string `"CONNECTED"`.** The status values are `"CONNECTING"`
(`BridgeMetrics.cs:91`) and the three at `Program.cs:130-132`. Rev 2's D10 listed `"CONNECTED"` in its
healthy set, so the trigger it gated would never have fired at all. Worth recording separately from B1
because it is the second independent reason the status-edge design was unbuildable, and it would have
failed silently.

**3. `_enqueue_event` treats a quote and a book update oppositely, and rev 2 had the asymmetry
backwards.** Read at `nats_feed.py:1004-1017`. On a full queue an incoming `BBOEvent` is **shed** and the
queue left untouched (`:1004-1006`); anything else **evicts the oldest queued event and is enqueued in
its place** (`:1008-1017`), which with `maxsize > 0` cannot fail. Two consequences. The overflow counter
`_queue_overflow_drops_by_type` is stamped at `:985-988` *before* that branch, so its `"mbp"` key counts
messages that then survive, which is blocker B4: a guaranteed false positive. Its `"bbo"` key has the
opposite property and counts a real loss. Same counter, two keys, two different truths, so it must be
read per key and never in aggregate. And under saturation the *quote* goes stale while the book stays
current, so a BBO-versus-book divergence check fires at peak load on a book that is fine. Rev 2's Risk 6
said saturation would leave the check "agreeing while both are stale", which is the opposite failure.

**4. `ConnectionManager.dispatch` cannot see a non-event worker message.** `dispatch` (`:144-163`) takes a
`Record<string, unknown>` and is reached from exactly one place, `case 'event'` at `:127` of the
`onWorkerMessage` switch (`:111-141`). A new `WorkerMessage` variant falls off the end of that switch and
is discarded before `dispatch` is entered. Rev 2 placed the heat branch inside `dispatch`, ahead of the
`eventType` string check at `:150-151`; that is unreachable code, and the frames would have vanished with
the codec, the transfer and the mailbox all working correctly. General form: on this client the switch is
the dispatch boundary, and `dispatch` is the event-frame handler underneath it.

**5. The §53 fix is in the tree, and it is narrow.** `SubscriptionManager.UnsubscribeMarketData:198-205`
now sets `UpdateBits = MarketDataUpdateBits`. `UnsubscribeDepthByOrder:226-232` legitimately has no such
field and was never affected. Confirming the source is not confirming the deploy: the running container
predates both commits, so the plan's Step 0.2a carries a precondition that checks the fixed bridge is the
one running before it reads the result. A stale container returns exactly the shape of a refuted
hypothesis.

**One documentation defect worth naming, because it was self-inflicted and nearly shipped.** The design
gate numbered its findings F1 to F14, and this study already uses F-numbers for its own open questions.
Five collide outright: F3, F8, F10, F12 and F14 each mean two different things. In rev 2's text "F10"
appeared twice within twenty lines meaning both, and "F14" appeared twenty-two times meaning both. Rev 3
renumbers the gate's findings `G1` to `G14` in the plan only; the gate report keeps its own numbering as
the artifact. The lesson is not about letters: **two documents that each own a numbering space will
collide the moment one starts citing the other, and the collision reads as a typo rather than an
ambiguity.**

---

## 59. The gutter plan's time-axis hand-off was applied, and it does not bind the POC (2026-08-14)

`docs/chart-gutter-redesign-plan.md` §9 was written with the sentence "This section is written to be pasted
into `docs/heatmap-poc-plan.md` as it stands", and it never was. It is now `docs/heatmap-poc-plan.md` §3.3.

**The constraint.** The operator's ruling at `gutter-contention.html:644-648` says a time-axis label step
"has to be a whole multiple of the heatmap's column bucket, or labels land between columns", and leaves the
value to the renderer. Against D3's 50 ms cadence and D4's `absIdx = Math.floor(epoch_ms / 50)`, the
legality rule is `step_ms % 50 === 0`. Every natural step passes; 1 s is 20 columns and 1 min is 1,200. The
one construction that fails is the obvious one, deriving the step as `span / 8`, which produces an arbitrary
millisecond value and puts the label out of register with the pixels beneath it.

**Three things the application established that neither plan knew.**

1. **No step in the POC plan draws a time axis.** Phase 3 mounts the engine on a dev-only route (D19) and
   names the F12 mount out of scope. So the constraint binds F12's eventual mount and the gutter redesign's
   own axis work, and enforcing it inside Phase 3 would have been inventing work. The pointer went on the
   out-of-scope line instead, which is where the mount is named.
2. **The hand-off's own citations had drifted about 140 lines.** It cited `docs/heatmap-poc-plan.md:237-242`
   for D3 and `:244-267` for D4; at HEAD those decisions sit at `:379` and `:386`, because rev 3 added
   roughly 700 lines above them. Pasted unchanged, it would have pointed a reader at D1's ruling text. They
   are repointed to **decision numbers**, which do not move.
3. **The gutter plan's zero-occurrence measurement still held.** Re-run against the rev 3 file before the
   paste: `time axis`, `time-axis`, `column bucket`, `whole multiple`, `axis step`, `gutter`,
   `volume profile` and `delta profile` all score zero. So the constraint genuinely had no home here.

**The pattern, and it is the same one as §57.** A ruling that lives in exactly one section of exactly one
plan, addressed to a document it was never written into, is lost by default. §57 was two gate reports that
existed only in a transcript. This was a hand-off that existed only in the sender. Both were recoverable
cheaply and neither would have been noticed by anyone reading the receiving document. **A cross-document
hand-off is not delivered until it is in the receiving file**, and the sender should carry an applied
marker so it is not pasted twice; §9 now does.

---

## 60. Drawing the thing found two design facts and nine source conflicts (2026-08-14)

An explainer artifact was built for the operator, which meant rendering the heatmap rather than describing
it. Drawing a design exercises it differently from reviewing a design, and two things fell out that five
gates and two councils did not raise. Both concern **D8's normalisation**, which is the part of the design
that had never been drawn.

**1. Clipping collapses the wall / iceberg distinction. *Mechanism*, and it follows from the ruled design.**
D8 clips intensity at `scale_ref`, the p99. So every level above the p99 lands on the same colour. A
resting wall and a refilling iceberg both saturate to the top of the ramp and are the same brightness. What
separates them on screen is **thickness**, not intensity: a wall is size stacked across several adjacent
prices, an iceberg is one price refilled repeatedly. This is not a defect and no change follows from it,
but it means "read the bright bands" is the wrong instruction to give a trader; the shape carries the
information, not the colour.

**2. A rolling p99 `scale_ref` may be bistable. *Not measured, and it matters.*** This is the sharper one
and it needs its evidence label read carefully: it was measured on a **synthetic** tape the artifact
generated for its own figure, not on a real book, so it is a mechanism with a number attached to invented
data. The mechanism: a wall occupies a few percent of the occupied rows, which is exactly where the p99
knee sits, so the reference tracks **the wall** rather than the field behind it. On that synthetic script a
rolling p99 swung **5.8x over 240 s**, and pulling the wall roughly halved the reference, which brightens
the entire visible field at the next recompute. **On screen that reads as a rendering fault, not as a
market event**, which is the worst available failure for a display whose whole job is to be believed.

This does not change D8, and nothing should be built off it. It changes what BENCH 3 is for. §6 already
carries "Is `scale_ref` stationary within a session?" as an open measurement fed by Step 1.6; this gives
that row a **specific mechanism to test for** rather than a general question, and a specific event to
bucket on. Step 1.6 already reports the level-size distribution behind `scale_ref`; the addition is to
report it **around a wall being pulled**, not only in aggregate. Recorded as an open measurement, not as a
finding against the plan.

**Nine places the source documents disagree.** All are readable conflicts, not measurements. Four were
already known and are listed for completeness; four were found by the agent; the ninth was found by the
operator, afterwards, by looking at the picture, and is the only one that has been fixed.

| Conflict | Status |
|---|---|
| **Volume profile direction.** `chart-gutter-redesign-plan.md` §1 and its §3.1 band table both had band 1's bars growing **rightward from the plot's edge**. `vp-dp-sprint-plan.md` VD2 and all five `profileBand(...)` call sites in `gutter-contention.html`, including option F at `:1342` which is the ruling, have them **right-anchored against the price axis, growing leftward**. | **New, operator-found, and the only one FIXED** (`d05ecf6`). Rightward from the plot's edge puts the volume bars against the plot and the delta against the axis, which is the mirror VD2 rejects by name. Authority was never in doubt: VD14 gives the VP/DP sprint everything drawn in the 105 px slot and the gutter redesign only the slot, so the gutter plan was describing contents it does not own. §1's wording carried the tell, "right-anchored against the plot's edge and growing rightward", where the anchor word survived a direction flip; the table then encoded the flip with no contradiction left to notice. |
| **F8 vs D2 on where the sampler lives.** F8's pipeline names a C# `BookState` and a `ColumnSampler` publishing on `rithmic.heat.<product>.<exchange>` with Python relaying opaque bytes. D2 rules there is no book class in C# at all and puts the sampler in Python against the existing `OrderBook`, over the existing WebSocket. | **New.** The plan supersedes, but F8 still reads as current to anyone who opens the decisions file first. |
| **Ring sizing.** F7 gives 2048 columns, 8 MB, 80 KB/s. D17 and D7 give 2400, 19.7 MB, 82 KB/s. | **New.** The study's "only appears after the buffer first wraps, which is 102 seconds in" is computed off 2048 and is stale against D17's 120 s. |
| **LOD vs the POC.** §6 and F11 design a six-level LOD pyramid with `RG16UI` carrying time-weighted mean and max. The POC ships live only, no pyramid, and D6's two channels are bid and ask. | **New.** Not a contradiction so much as an unmarked scope boundary; `RG16UI` means two different things in the two documents. |
| **Chart timeframe against ring depth.** The finest chart timeframe is `1M`, sixty seconds (`frontend/src/features/chart/aggregate.ts:19`, `TF_SECONDS`). The ring is 2,400 columns at 50 ms, which is 120 seconds. So a chart-mounted heatmap at full ring depth spans **two candles**. | **New, and the most consequential.** No document mentions it. It does not touch the POC, which mounts on a dev route, but it is a real question for F12's mount: either the heatmap shows far less time than the chart around it, or the mount needs a story for the mismatch. The artifact drew 5 s bars for legibility and says so in its caption. Note the agent cited this as `chartSettings.ts:30`, which is the wrong file; the citation above is the verified one. |
| **Palette.** F12 rules three palettes including Polarity, which encodes side. D18 rules one intensity ramp on `bid + ask`, no side hue. | Known. D18 says "for the POC" and is a deferral, not a reversal. |
| **Gutter width.** F12 wants roughly `GUT + 90` (226 px) of chrome; §31.7 supersedes §11 and drops the `cob` bars; the ruled grid is 379 / 274. | Known, and now settled by the gutter redesign plan §1, which is the authority. |
| **`gutter-contention.html` contradicts itself** at `:551`, `:589` and `:796`. | Known and recorded in the gutter plan §0: `:589` is the ruling ("Ruled 2026-08-13 · FINAL"), the other two are stale and nothing in the file marks them so. |
| **Timezone.** The column address is anchored to UTC midnight (D4) while `axes.ts:94` sets `AXIS_TZ = 'Africa/Harare'`. | Known, and **closed on the same day** by §59's hand-off: it is now the second numbered fact in the POC plan's §3.3. |

**The transferable point.** Six of these nine are the same shape: an early exploratory document and a later
ruling both read as current, and nothing in the earlier one says it was superseded. The plan is not at
fault and the study is not wrong; the sequence is just invisible from inside any one file. **A ruling that
supersedes an earlier section should edit that section, not only outrank it.**

**The volume profile row is the worked example of that, and it is worth reading twice**, because it is the
one case where the shape produced a defect rather than an ambiguity. Nothing about it was hard. The ruled
drawing said one thing in five places, the owning sprint plan said the same thing twice and named the
alternative it was rejecting, and the non-owning plan said the opposite in two places. It had survived a
reconciliation pass on 2026-08-13 that was specifically about the boundary between those two documents and
that deleted the gutter plan's G12. **A boundary reconciliation that checks who owns what does not check
whether the non-owner's description is correct**, and the non-owner's description is the one an implementer
reads, because it sits in the document whose §1 describes the thing being built.

**And it was caught by looking at a picture.** The artifact drew the volume profile left-anchored because it
read the gutter plan and followed it faithfully, which means the render was a *test* of the plans rather
than a summary of them, and it failed the test visibly. Neither council, neither gate, nor the
reconciliation caught this; the operator caught it in one glance at a figure. That is the argument for
drawing a design before building it, and it is a stronger argument than the two design facts at the top of
this section, because those were reasoning and this was evidence.

**One caveat about that same artifact, recorded so the conclusion is not read as broader than it is.** Its
verification harness measured the canvas pixel by pixel, checked for NaN coordinates and out-of-source
blits, and fired every interactive path, and it still shipped a CSS defect that rendered a whole section one
word per line: a two-column grid holding three grid items, so the body text auto-placed into the 15 px
marker column. The harness was real and it proved what it measured. **A verification harness should say what
it does not cover**, or its green reads as coverage it never had.

---

## 61. F12 was unruled at 10:59 and RULED at 13:15 the same day, and "the background of the main chart" needed a mechanism nobody had named (2026-08-14, heading corrected 2026-08-15)

> ⚠️ **THE ORIGINAL HEADING READ "F12 is not ruled, and 'the background of the main chart' needs a
> mechanism nobody has named", AND IT IS THE ORIGIN OF THE WHOLE F12 CONFUSION. Corrected 2026-08-15.**
> F12 **is** ruled: behind the main chart, spanning the chart's entire viewable range, 3 days for now.
> §61.5 closes the technical half and D249 records both.
>
> **The heading was true when it was written and false two hours later, and the timestamps are the
> proof.** `fdfd689` at 2026-08-14T10:59:31+02:00 wrote this section, measuring correctly that no such
> ruling existed. `af2eb24` at **13:15:26** recorded four rulings the operator gave that day, whose own
> commit subject is "record the four rulings the poc plan predates"; the first of them is F12.
> `253be02` at **13:30:53** created `tasks/operator-rulings.md` carrying the same. **So this section did
> not miss a ruling; it PROMPTED one.** The operator read "the ruling half is not in the record" and
> ruled it.
>
> **What it then cost, because a stale heading is not a harmless one.** Nothing updated §61's title or
> §61.1's, so `docs/heatmap-poc-plan.md:164` went on saying "F12 is still genuinely unruled" 48 lines
> below its own ruling box, and `docs/implementation-order-2026-08-15.md` carried F12 as an open
> operator decision gating the largest parked plan in the repo. A heading outlives the paragraph under
> it, gets cited on its own, and is the last thing a correction reaches. **Correct the heading first.**
>
> Everything below §61.2 is unaffected: the mechanism question and the geometry problem were real, the
> `registerOverlay` answer in §61.3 is what makes the ruled mount legal, and §61.4's residual is closed
> on its merits in §61.5 rather than by the ruling.

The operator asked me to double-check a recollection: that the heatmap was decided to sit in the background
of the main chart, and that the "waiting for a verdict" note against it was stale. The stale half is right;
the ruling half is not in the record. Checking it turned up a mechanism question and a geometry problem,
and the geometry problem is the one that matters.

### 61.1 The record did not contain that ruling at 10:59, and it did at 13:15. *Heading corrected 2026-08-15; it read "The record does not contain that ruling, and it is not a filing error"*

*Measured.* Both documents still carry F12 as open, in their own words:

- `docs/heatmap-architecture-decisions.md:505` heads the entry "**F12. Which surface it lives on. STILL
  DEFERRED, but the design half is already answered**", and `:507` reads "Ruling: still deferred, and still
  deliberately not mine."
- `docs/heatmap-poc-plan.md:112-119` lists F12 as blocking ambiguity 1, and `:782` records D19, which mounts
  Phase 3 on a dev-only route specifically to keep F12 open.

What *was* ruled in this area is **F12b** and **F12c**, at `docs/heatmap-architecture-decisions.md:1543`
onwards: five revisions of the gutter drawing, ending in option F, plus the volume profile being one
unsigned total per bin. Those rule what the gutter looks like, not which surface hosts the heatmap. F12 and
F12b are one character apart and the F12b thread is far longer and much more recently touched, which is a
sufficient explanation for the recollection without anyone having decided anything.

**So the operator's correction stands on its first half.** The "waiting for a verdict" framing is stale;
no council verdict is outstanding against F12. It is waiting on an operator ruling, which is a different
thing and has been true since the entry was written.

✅ **And it stopped being true at 13:15 the same day, which is the sentence this section never got.**
The operator ruled it, and the recollection this section set out to refute turned out to be the answer
they wanted rather than a filing error: behind the main chart, entire viewable range. The F12/F12b
one-character trap above is still real and still worth knowing, and it is no longer the explanation for
anything, because there is now a direct ruling on F12 itself.

### 61.2 The naive reading of "background of the main chart" is the configuration this study already named as a blocker

*Mechanism.* The heatmap is specified as WebGL2 in a canvas of its own: `docs/heatmap-poc-plan.md:171`
("rendered on a WebGL2 ring texture in a dedicated canvas") and `:1529` (`HeatmapEngine.ts`, "its own
`<canvas>`, WebGL2 context"). The chart is canvas-2D. Putting the first behind the second, sized and scrolled
with it, is a second canvas synced to the chart's, and that is forbidden by name in two places:

- `frontend/src/features/chart/engine/ChartEngine.ts:15-17`: "Overlays draw onto THIS canvas inside the
  single pass (a second synced canvas is FORBIDDEN, v1 hybrid bug class)."
- `frontend/src/features/chart/engine/types.ts:170-172` restates it on `DrawContext` itself.

This study's own line `:78` already classified that arrangement as a design blocker. So the naive reading of
the recollection is the one arrangement the record actively refuses.

### 61.3 A third configuration exists, and neither document considers it

`docs/heatmap-poc-plan.md:115-119` weighs exactly two readings: a standalone `HeatmapEngine` on its own route
(fine), and a heatmap panel inside the chart section sharing the chart's price axis (the forbidden pattern).
There is a third, and it is what makes the operator's recollection buildable.

*Mechanism.* The engine already has a seam for drawing into its own pass:

- `frontend/src/features/chart/engine/ChartEngine.ts:307`, `registerOverlay(overlay: Overlay)`, "Register an
  overlay draw fn into the single pass (D22 seam)".
- `frontend/src/features/chart/engine/types.ts:215-217`: `Overlay` is `{ draw: (dc: DrawContext) => void }`.
- `frontend/src/features/chart/engine/types.ts:173-174`: `DrawContext.ctx` is a `CanvasRenderingContext2D`.

`drawImage` on a 2D context accepts an `HTMLCanvasElement` whatever context that element carries, including a
WebGL2 one. So the heatmap can render to a **detached** canvas that is never added to the document, and a
registered overlay can blit it into the chart's single pass as the first overlay, under the candles. There is
then one canvas in the DOM and nothing is synced to anything, so the rule as written is satisfied rather than
worked around. The rule exists to stop two live canvases drifting out of alignment, and a blit inside the one
pass cannot drift, because it happens at the moment the pass computes its own geometry.

**Two costs, named rather than measured.** *Not measured and it matters.* One full-plot `drawImage` per chart
frame, whose cost scales with plot area and is a GPU-to-GPU copy in the common case but a readback in the bad
case. And the overlay ordering becomes load-bearing: registered after any other overlay, the heatmap paints
over the thing it is supposed to sit behind.

### 61.4 The span mismatch is the real problem with mounting it on the chart, and nothing in either document records it

*Measured.* This is the finding worth carrying forward, and it is independent of which mechanism above wins.

- The finest chart timeframe is `1M`, 60 seconds, at `frontend/src/features/chart/aggregate.ts:19`
  (`TF_SECONDS`).
- The heatmap ring is 2,400 columns at 50 ms per column, from D3 and D4 in `docs/heatmap-poc-plan.md:237-267`.
  That is **120 seconds** of tape at full depth.

**So the heatmap's entire history is two candles wide on the finest chart timeframe.** On a chart showing 200
bars it would occupy one percent of the plot width, which is not a background; it is a smear against the right
edge. The two surfaces are built to different time bases and the mismatch is roughly two orders of magnitude
at typical zoom.

That does not kill the idea, and it is not an argument for the standalone route either. It says the decision
F12 actually needs is not "which page" but **"what does the heatmap's x axis do when it is mounted behind an
axis that is not its own"**, and there are only a few answers: the ring grows to cover the visible span, the
heatmap draws only over the last two candles and is honest about it, or the chart gains a sub-minute timeframe
so the two bases can meet. Each has a different cost and none is recorded anywhere.

**This is now the blocking half of F12.** The surface question was always going to be a preference. This one
is arithmetic, and it was invisible while F12 was filed as "waiting on the operator", because nobody was
asking what mounting it would actually require.

### 61.5 CLOSED 2026-08-15. The answer is the column store, and it was approved on the same day §61.4 was written

*Mechanism, and the arithmetic is checked below.* §61.4 offers three answers and says none is recorded: grow
the ring, draw over the last two candles, or give the chart a sub-minute timeframe. **There is a fourth, it
is better than all three, and it was approved the same day this section was written**: the heatmap does not
read the ring for anything but the live tail. It reads `public.heatmap_columns`, and the server picks the
resolution from the span.

**Why this was missed, and it is the failure mode `AGENTS.md` names rather than an oversight in the
arithmetic.** Three rulings landed on 2026-08-14 and each one is correctly recorded in its own home:
`docs/heatmap-poc-plan.md:116` carries the surface ruling, `:121` carries level-of-detail, `:126` carries the
store's approval, and `tasks/book-persistence-plan.md` builds it. What never happened is the **connection**.
§61.4 was written against a ring-only world, states its premise honestly as "the heatmap ring is 2,400 columns
at 50 ms", and then nothing came back to it once the store made that premise false. An orphaned ruling is not
a wrong ruling; it is a right one filed where the question cannot see it.

**The arithmetic, at the default `max_columns` of 2600 and the ladder `TIER_SECONDS = (1, 4, 16, 64, 256)`
(`tasks/book-persistence-plan.md` A-D3 and A-D24).** The rule is the smallest tier `i` with
`span_s / TIER_SECONDS[i] <= max_columns`:

| Chart shows | Span | Tier picked | Column duration | Columns returned | Heatmap columns per 60 s candle |
|---|---|---|---|---|---|
| 3 days (the ruled default) | 259,200 s | 4 | 256 s | 1,013 | 0.23 |
| 200 candles at `1M` | 12,000 s | 2 | 16 s | 750 | 3.75 |
| 60 candles at `1M` | 3,600 s | 1 | 4 s | 900 | 15 |
| 30 minutes | 1,800 s | 0 | 1 s | 1,800 | 60 |

**So the mismatch inverts.** §61.4's finding was that the heatmap is two candles wide. With the store the
heatmap covers exactly the chart's span at every zoom, and from 200 candles inward it is **finer** than the
candles rather than coarser. At the 3-day default it is coarser, at 0.23 columns per candle, which is correct
and is the whole point of level-of-detail: a 1,600 px plot over 3 days is 162 seconds per pixel, so a 256 s
column is a little over one and a half pixels and anything finer is undrawable. The two surfaces were never
built to different time bases in the sense that mattered; the ring was, and the ring is not the history
source. It is the live tail, joined at the seam by A-D17.

**Each of §61.4's three options, and why the store beats it.** *Grow the ring* is the same idea done in
memory: 3 days at 50 ms is 5,184,000 columns and 21.2 GB, which §65.4 already refused. *Draw over the last two
candles* keeps the 120 s smear and abandons the ruled span. *A sub-minute chart timeframe* changes the chart
to fit the heatmap's constraint rather than removing the constraint, and it does nothing for the 3-day view,
which is the one that was ruled.

**What genuinely remains, stated so it is not read as fully closed.** *Measured.* Retention is **7 days**
(`retention_heatmap_days`, A-D13, created by migration 0035 itself), and the persistence plan already sized
the coarsest tier to serve the whole of it in one reply: 7 days at tier 4 is 2,363 columns and 2.91 MB. So the
ruled 3 days fits with room, and the ruling's own "extensible to 7 days or more in a later sprint" is free up
to 7 and **is not free past it**. Past 7 days the store holds nothing, so the span raise is a retention raise,
and that lands against the 8 GiB physical-size ceiling in A-D21, whose headroom depends on a compression ratio
that stays *not measured and it matters* until A4 step 6 harvests it. **That is the question to ask when the
7+ day sprint is scheduled, and it is a sizing question rather than a design one.**

**One implementation constraint carried forward from §61.3, unchanged.** The mount is
`ChartEngine.registerOverlay` with a `drawImage` blit of an offscreen WebGL2 canvas into the chart's own pass.
Overlay registration order is load-bearing, since anything registered earlier is drawn over, so the heatmap
registers **first**. That is a coding detail, not an open question.

---

## 62. The phantom defence, replaced; and the re-seed lever's precondition is now satisfied (2026-08-14)

§461-470 above proposed diffing the reconstructed book against template 156 and called it "the single
highest-value thing in the plan". That is withdrawn as circular; the reasoning is in the marked note there.
This section says what is left, and records a second measurement that unblocks Step 0.2a.

### 62.1 What actually defends against a phantom level

*Mechanism.* Strip the circular control and the position is thinner than the study claimed, but not empty.

- **The MBO reconstruction is not dead, and it is not a control either.** It still runs, and it still builds
  the book, on any feed carrying no MBP at all; `src/booksmart/feeds/rithmic/order_book.py:58-59` names the
  simulator as exactly that case. So it is exercised in tests and unexercised in production. That is worth
  knowing before anyone proposes reviving it as the independent source: on the live feed it has been mute
  since the `_has_mbp_source` guard went in, so it carries no production evidence of its own correctness.
- **The one genuinely independent source is the BBO stream**, which arrives as its own message rather than
  being derived from the book. That is what D21 already uses, and it is the mechanism the 750 ms dwell
  parameter belongs to.
- **Its coverage is the limitation, and it is a real one.** *Not measured and it matters.* BBO compares the
  **top of book only**. A phantom resting at a price ten ticks away from the touch is invisible to it, and a
  phantom is most misleading precisely when it sits off the touch, because that is what renders as a wall.
  So the defence covers the case that matters least and misses the case the whole concern was about.

**What follows for the plan.** A level whose update is lost upstream stays stale until that price trades or
updates again, and nothing currently detects that. The honest options are to accept it and say so in the
renderer's own documentation, or to add a decay so a level that has not been confirmed within some window
stops being drawn at full intensity. The second is a real design decision with a false-negative cost and it
is not in any plan. Neither is free, and calling the old control "nearly free" is what hid the choice.

### 62.2 Step 0.2a's precondition is satisfied. *Measured, 2026-08-14.*

`docs/heatmap-poc-plan.md:128-132` says the re-seed question was never really answered, because every
unsubscribe in the earlier measurements was rejected by Rithmic for a missing `update_bits` field, so the
subscription never dropped and the following subscribe was a duplicate on a live stream, which is owed no
image. It notes the lever "may work" with `cef154e` deployed. It is deployed:

| link in the chain | value |
|---|---|
| `cef154e`, "send update_bits on market data unsubscribe" | committed 2026-08-13T22:10:04Z |
| `c935b0b`, last touch of `SubscriptionManager.cs` | committed 2026-08-13T23:00:47Z |
| bridge image built | 2026-08-14T05:55:00Z |
| `booksmart-rithmic-bridge-1` created | 2026-08-14T08:26:50Z |
| started, and still running | 2026-08-14T08:27:26Z, `Running=true` |

The image postdates both commits and the container was created from that image, so this is not the
config-ships-on-restart case; the code is genuinely in the running process. The source carries it at
`services/rithmic-bridge/src/Rithmic/SubscriptionManager.cs:39-42` (`MarketDataUpdateBits`) and `:137`
(`UpdateBits = MarketDataUpdateBits`), with the reason stated at `:33`: template 100 requires `update_bits`
on both directions.

**So the measurement is now available and it was not before.** What it costs is unchanged and is the reason
it has not been run here: a working unsubscribe genuinely drops the product's trade and BBO feed for the
0.6 s to 23.6 s seed latency the study measured, on a live product. That is an operator decision, not a
session decision, and it is the only one of the open items that carries a cost to *measure* rather than a
cost to implement.

---

## 63. The dwell threshold measured on ES and GC, and what the MBP wire actually carries (2026-08-14)

Three probes, 300 seconds, run concurrently against the live feed on 2026-08-14. Both divergence runs took
the **passive** branch, so no subscribe and no unsubscribe was issued and the feed was not disturbed.

### 63.1 Front months, established from the tape rather than from config

*Measured.* Reading back the live subjects on `rithmic.mbp.>` over 25 s:

| product | subject | messages in 25 s |
|---|---|---:|
| NQ | `rithmic.mbp.NQU6.CME` | 1,731 |
| GC | `rithmic.mbp.GCZ6.COMEX` | 1,424 |
| ES | `rithmic.mbp.ESU6.CME` | 627 |

**GC is carrying `GCZ6`**, which confirms the repoint held and the interim `GCQ6` pin is not what production
is on.

### 63.2 D21's 750 ms dwell holds on both products, and nothing in the data earns it over 100 ms

*Measured*, 300 s per product, concurrent.

| | ES (`ESU6.CME`) | GC (`GCZ6.COMEX`) |
|---|---:|---:|
| BBO messages compared | 4,116 | 3,467 |
| of those, disagreeing | 171 (4.2%) | 583 (16.8%) |
| divergence episodes | 87 | 394 |
| episode p50 | 0.0 ms | 0.0 ms |
| episode p90 | 0.1 ms | 0.0 ms |
| episode p99 | 55.4 ms | 46.8 ms |
| **episode max** | **55.4 ms** | **1,188.1 ms** |
| total time diverged | 0.11 s of 300 s | 1.41 s of 300 s |

**The headline: 750 ms is safe on both.** On ES it sits 13.5x above the entire measured distribution, not
merely above p99, and produces zero false re-seeds. On GC it clears p99 by 16x.

**But the parameter is not earned by this data, and that is the finding worth carrying.** The false-re-seed
count on GC is **1 at every threshold from 100 ms to 1000 ms**, because the only offending episode is the
single 1,188 ms tail event, which survives all of them. On ES the count is 0 from 100 ms upward. So on this
sample **100 ms performs identically to 750 ms on both products**, and a tighter threshold would detect real
wire loss roughly seven times sooner. 750 ms is defensible, and it is also unexamined; the choice between it
and 100 ms costs nothing either way on this evidence, which means the evidence does not choose.

**One residual on GC.** That 1,188 ms episode, roughly p99.75 of 394, fires one false re-seed per 300 s. It
projects to 12 per hour and about 7.2 s of blind time per hour, which is 0.2% of the hour. Whether that is
acceptable is a product call and it is not made anywhere.

**The products genuinely differ, which vindicates the plan's worry in direction if not in outcome.** GC
disagrees on 16.8% of BBO messages against ES's 4.2%, and has 4.5x the episode rate. The plan flagged that a
parameter measured on NQ on one connection may not transfer. It does transfer, but not because the products
are alike; it transfers because GC's extra disagreement is almost entirely sub-millisecond. Mean episode is
3.6 ms on GC and 1.3 ms on ES against a p50 of 0.0 ms on both, so the distribution is a spike at zero with a
thin tail. That is the shape the dwell mechanism assumes, and it is now measured rather than assumed.

### 63.3 The MBP wire carries ONE price level per side per message, and one side is usually empty

*Measured.* 39,631 MBP messages over 300 s across all three products, zero decode errors:

- **Maximum array length on every depth key is 1.** Keys 19 and 20 (bid prices, bid sizes) and 21 and 22
  (ask prices, ask sizes) never exceeded a single element, in 39,631 of 39,631 messages, with no exception.
- **Largest payload ever observed: 97 bytes.**
- In every sampled payload one side is empty and the other carries the single level, so a message is a
  one-sided, one-level update.

**This is not the bridge truncating.** `services/rithmic-bridge/src/Rithmic/MessageRouter.cs:265-296` copies
the arrays through verbatim with no cap. One level per message is what Rithmic sends.

Update-type histogram over the same 39,631:

| type | count | share |
|---|---:|---:|
| SOLO (7) | 24,241 | 61.2% |
| BEGIN (4) | 7,563 | 19.1% |
| END (6) | 7,563 | 19.1% |
| MIDDLE (5) | 264 | 0.67% |
| **SNAPSHOT_IMAGE (3)** | **0** | **0%** |
| CLEAR (1), NO_BOOK (2) | 0 | 0% |

BEGIN and END are exactly equal, so every batch opened and closed; there were 7,563 batches and only 3.5% of
them carried a MIDDLE at all. The typical batch is two messages and two levels.

### 63.4 No SNAPSHOT_IMAGE reaches a passive observer, and that raises Step 0.2a's stakes rather than settling them

*Measured, and the negative is structural rather than a probe defect.* Not one SNAPSHOT_IMAGE arrived in
39,631 messages. Rithmic emits one in response to a **fresh subscribe**, and all three products were already
subscribed by production, so a passive observer sees the incremental stream and never the seed. The same
cause is why the divergence probe fell back to sync-on-first-agreement and printed no seed-latency line.

Total book depth is an *accumulated* quantity on this feed, not a transmitted one, because the only message
that would state the book's full extent is the snapshot.

⚠️ **Correction to this subsection as first written, same day. It said D7's 1024-row reservation was
"neither confirmed nor refuted", which understates what is already on record.** §38.1 and §38.2 above
measured MBP snapshot depth on two instruments by exactly the route a passive probe cannot take, a fresh
subscribe to a contract production was not carrying:

| instrument | snapshot levels | peak simultaneous live | ratio |
|---|---:|---:|---:|
| GCG7 | 17 | 20 | 85% |
| MESU6 | **1,429** | 1,454 | 98% |

So three things are already measured and this run does not change them: **a snapshot is one self-contained
message** (Rithmic has BEGIN/MIDDLE/END framing available and used it for neither), **it is sized to its own
book** rather than to a fixed ceiling, and it is **not truncated**; §38.2 is a self-correction retracting a
truncation verdict that came from comparing against ever-touched prices instead of peak simultaneous depth.

**And the MESU6 number bears directly on D7.** The plan sets `row_count = 1024` with `texRows = 2048`
(`docs/heatmap-poc-plan.md:771`). A measured book reached **1,429 simultaneous live levels**, which is above
the row count and below the texture allowance. That is not a refutation, because D7's rows cover a
price-scoped band around mid rather than the whole book, and MESU6 is not a POC product. It is the reason the
band-versus-book question has to be asked explicitly instead of assumed: whole-book depth on a real contract
already exceeds `row_count`, so the band's adequacy rests entirely on how much of the book falls outside it.

**What is genuinely missing is narrower than "unmeasured": it is ES and NQ.** §38.3 records that `ESZ6` and
`NQZ6` both returned zero MBP messages in 120 s, and that this was **not** permissioning: the bridge accepted
and subscribed `NQZ6` and produced nothing because the Rithmic connection was failing throughout, the
reconnect storm at §38.4. Those are the two products F13 rules the POC is modelled on, so their absence is
the gap that matters. **The connection is healthy now**, which this run establishes independently: 39,631
MBP messages, zero decode errors, all three products. So the measurement that was contaminated by an outage
on 2026-08-12 is available today by the same technique that produced the GCG7 and MESU6 rows.

---

## 64. `scale_ref` is stationary on live tape, and §60's 5.8x swing does not reproduce (2026-08-14)

⚠️ **Read §72 before citing this section's GEOMETRY. The `scale_ref` finding stands; the level counts
and the out-of-band share below are superseded for any sizing question (2026-08-21).** Everything here
is measured on a book reconstructed from updates alone, which by construction holds only the levels
that changed while it was watching, and levels change near the price. A snapshot-seeded image of the
same product, taken on the ungraceful-stop path §64.2 asked for, returns **3.50x the in-band levels**
and **48.6% out of band against the 1.397% recorded below, a factor of 34.8**. A stationary reference
stays stationary either way, so `scale_ref` is unaffected; what does not survive is the use of these
counts to size the store, and §72 carries the corrected sizing table.

§60 found D8's rolling p99 swinging **5.8x over 240 s** and labelled it *not measured and it matters*,
because the tape behind it was synthetic. If real, the palette rebases every few minutes and the display
reads as a rendering fault. `scripts/probe_scale_ref.py` (commit `3f276fd`) measures it on live tape.

**The band is not a probe choice.** D7 pins it: `row_count = 1024`, `base_tick = round(mid / tick_size) - 512`
recomputed per column, levels outside dropped. Out-of-band levels were 1.605% on NQ and 1.397% on GC, so the
band width can move the percentile cut by at most about 1.5 percentile points. **One genuine choice was made
and it is the right one:** the window is fed **per sampled column**, not per MBP message, because feeding it
per message weights the reference by update frequency rather than by what is on screen.

*Measured*, 600 s per product, 12,000 columns each, 05:05 to 05:17 ET.

| | NQ (`NQU6`) | GC (`GCZ6`) |
|---|---:|---:|
| in-band level samples | 2,435,860 | 2,307,386 |
| non-zero levels per column | 203.0 | 192.3 |
| recomputes | 60 | 60 |
| `scale_ref` min / median / max | 19 / 28 / 35 | 8 / 11 / 41 |
| **max ratio, any two** | **1.84x** | **5.12x** |
| max ratio after warm-up | 1.25x | 1.56x |
| recomputes that changed it | 5 of 59 | 17 of 59 |

**The answer is no, it does not reproduce.** NQ moved 1.84x across the whole run and sat on a single value,
28, for the last 390 s unchanged. GC's headline 5.12x is **one spike, not a regime**: the series runs
`9 -> 41 -> 10` at t=40, 50, 60 and never approaches 41 again; from t=60 to t=600 it lies in `[9, 14]`.
§60's finding was a swing sustained over 240 s. This is an excursion gone by the next recompute.

**And the one spike is probably an artifact of the instrument, which is inference rather than measurement.**
The probe is passive, so with no `SNAPSHOT_IMAGE` (§63.4) the book fills from increments. GC carried about
62 then 79 non-zero levels per column over t=10 to 30 against a 192.3 run average, so the t=50 recompute
draws on tape from roughly t=25 to t=50, when the reconstructed book was about a third of its eventual
density. A thinner book gives any single large resting level roughly three times its true weight at the p99
knee. Both NQ steps that moved at all sit in or just after the same warm-up. **A snapshot-seeded run would
settle it**, and §63.4 says how one becomes available.

### 64.1 M5's cost question is answered, and both branches of its framing were wrong

`docs/heatmap-poc-plan.md` asked whether `scale_ref` moves every column, making the per-slot ring copy pure
cost, or twice a day, making it nearly free.

**Neither was reachable.** It recomputes only once per 200 columns by construction, so "every column" was
never possible. Measured, it *changes* about **once every 35 s on GC and once every two minutes on NQ**
(after warm-up: one per 39 s and one per 265 s). So M5's `Uint16Array(2400)` is nearly free at live rates and
stays. That closes the open-measurements row on its own terms.

### 64.2 What this does not cover, stated because the gap is the interesting part

*Not measured and it matters.* The window was **overnight ETH**, four and a half hours before the RTH open,
one 10-minute window per product. **The regime §60 is actually about, a wall placed and then pulled, is an
open phenomenon.** So the overnight baseline is now solid and the case that motivated the concern is still
untested. Depth is also a lower bound throughout, for the no-snapshot reason above.

The honest summary: the alarming number came from synthetic data, live overnight tape is calm, and the one
live excursion large enough to matter appeared exactly where the instrument is weakest. None of that clears
the open.

**The consequence is bigger than the band width.** A consumer that never receives a snapshot knows only the
levels that happened to update while it was watching. Every level resting quietly since before the consumer
attached is invisible to it, and stays invisible until it changes. That is the same hole as §62.1's phantom
problem approached from the other side: there, a level that should have died stays drawn; here, a level that
exists was never drawn at all. Both are unobservable to the BBO control, which sees only the touch. **This
makes the re-seed lever more important than the plan treats it**, because it is the only mechanism that
would ever give the renderer a complete book.

**This gap is now closed. See §67**, which measures the same reference across the 13:30Z open and answers it:
§60 does not reproduce there either.

### 63.5 Two comments in the bridge assert the opposite of what the wire does

*Measured, and surfaced rather than fixed.*

- `services/rithmic-bridge/src/Models/NormalizedTick.cs:84`: "MBP depth arrays (type=4), full order-book
  snapshot per update".
- `services/rithmic-bridge/src/Rithmic/MessageRouter.cs:290`: "Full depth arrays for order-book
  reconstruction".

Neither is true in steady state; both describe a snapshot that arrives only on a fresh subscribe. The code is
correct, since it copies whatever arrives, and the reconstruction downstream does accumulate correctly. The
comments are what would mislead someone sizing a buffer or reasoning about how much of the book a message
carries, which is exactly the question D7 asks. Left alone under the no-autonomous-fix rule.

---

## 65. The book is never persisted, the persistence path exists and is off, and switching it on would not fix it (2026-08-14)

Raised by the operator as major, and correctly: "this also means levels disappear on the weekend so i cant
even do analysis over the weekend". Both halves of that are true, and the cause is not the one the sentence
in §63.4 implies. Investigated end to end below.

### 65.1 Root cause: the book is a per-process dict with no writer and no reader

*Measured.*

`OrderBook()` is constructed at exactly one site in the whole tree, `src/booksmart/main.py:1900`. Its state is
`self._levels`, a plain dict at `order_book.py:38`. Nothing writes it to storage and nothing reloads it:

- `get_snapshot()` (`order_book.py:323`) has **no caller anywhere in `src/`**. The only `.get_snapshot()` call
  site is `websocket/server.py:1491`, and that resolves to `DepthStreamer.get_snapshot`
  (`websocket/depth_streamer.py:39`), a different method on a different object.
- `_load_snapshots` exists once in the tree, in `options/feeds/replay_feed.py:99`, and is about options replay.
  There is no order-book equivalent.

So the reconstructed book lives and dies with the Python process. The only thing that ever re-seeds it is a
Rithmic `SNAPSHOT_IMAGE`, and §63.3 measured that at **0% of the wire for a passive observer**; it arrives only
on a fresh subscribe. The bridge does re-subscribe on reconnect (`RithmicConnection.cs:113-114`,
`ResubscribeFuturesAsync` / `ResubscribeByUnderlyingAsync`, reached from `LiveBarClient.cs:162`), which yields
the asymmetry that explains the operator's experience:

| what restarts | fresh subscribe issued? | book re-seeded? |
| --- | --- | --- |
| the bridge | yes | yes, full snapshot |
| Python only | no | **no**, it attaches mid-stream and accumulates deltas |

A Python-only restart therefore starts from an empty book and only ever learns about a price level when
something at that level *changes*. A wall that rests untouched is invisible for as long as it rests, which is
precisely the case where it matters most.

### 65.2 A persistence path already exists, is wired end to end, and is switched off

*Measured.* This was not expected and it changes the shape of the answer.

- Table `mbp_snapshots` (`core/models.py:389-396`): `ts`, `instrument`, `bids` JSONB, `asks` JSONB, `update_type`.
- Writer: `recorder/capture.py:396-398`, through `recorder/batch_writer.py`.
- Retention already configured: `main.py:1092`, `retention_mbp_days`, default 90 in `config.py:542`.
- Coverage tracking already wired: `recorder/coverage.py:28` maps it to `"mbp"`.
- Gate: `config.py:532`, `recorder_mbp_enabled: bool = False`. When false the recorder does not even subscribe
  the subject (`capture.py:171-174`), so no rows land.

Production state, queried directly:

```
SELECT count(*), min(ts), max(ts) FROM mbp_snapshots;
  2045 | 2026-07-08 12:21:47+00 | 2026-07-08 13:07:29+00
```

2,045 rows total, all inside one 46-minute window five weeks ago, nothing since. It was switched on once, then
off. The recorder itself is healthy and busy: 1,951,850 `trades` rows and 22,233,436 `bbo_quotes` rows in the
last two days, most recent stamp `2026-08-14 09:39:01+00`. So this is a flag, not a broken component.

### 65.3 But flipping the flag would NOT give a replayable book, for two independent reasons

*Measured.* This is the part that matters, and it is why the recommendation below is not "set the flag".

**Reason one: the rows are single-level deltas, not snapshots.** The table's name is a misnomer. Grouping the
2,045 recorded rows by array length:

| instrument | bid levels | ask levels | update_type | rows |
| --- | --- | --- | --- | --- |
| GCQ6 | 0 | 1 | 6 | 577 |
| GCQ6 | 0 | 1 | 7 | 569 |
| GCQ6 | 1 | 0 | 6 | 477 |
| GCQ6 | 1 | 0 | 7 | 422 |

Every row carries exactly one price level on exactly one side. Not one row carries two levels, and not one
carries both sides. That is the same finding as §63.3, arrived at independently on a different date and through
a different instrument, so the one-level-per-message shape of the MBP wire is now measured twice five weeks
apart. The `bids[:10]` / `asks[:10]` cap at `capture.py:356-357` never binds, because there is never a second
level to cap.

**Reason two: the 1-second throttle discards the deltas it does not keep.** `capture.py:236-240` buckets by
`int(ts) // mbp_sample_seconds` and keeps the **last** row per instrument per bucket, emitting the previous one
only when the bucket rolls. Last-write-wins is correct for a snapshot stream and catastrophic for a delta
stream: one dropped delta leaves that price level permanently wrong for the whole remainder of the replay, with
nothing to correct it, because the correction was the message that got dropped.

Measured discard rate. Passive count of `rithmic.mbp.>` over 90 seconds this morning in ETH:

| instrument | msg/s | bytes/msg |
| --- | --- | --- |
| NQU6 | 55.1 | 84.9 |
| GCZ6 | 29.9 | 86.9 |
| ESU6 | 14.9 | 84.8 |

At `recorder_mbp_sample_seconds = 1` the recorder would keep 1 of 55 NQ messages and throw away 54. The stored
tape would be a 98% lossy delta stream, which is not a lossy book, it is not a book at all.

**And the stored rows already show the discard happening.** Update types are `1=CLEAR, 2=NO_BOOK,
3=SNAPSHOT_IMAGE, 4=BEGIN, 5=MIDDLE, 6=END, 7=SOLO` (`Proto/order_book.proto:19`,
`Models/NormalizedTick.cs:102`). The live wire carries all of `4, 5, 6, 7`: measured passively over 60 s,
ESU6 ran 52 BEGIN / 14 MIDDLE / 52 END / 627 SOLO and NQU6 ran 408 / 61 / 408 / 2,463. The stored tape holds
**1,054 END and 991 SOLO and not one BEGIN or MIDDLE**. BEGIN and END are exactly equal on the wire, because
they bracket the same batches, so a store that kept a representative sample would hold them in equal numbers
too. It holds zero. That is the throttle keeping whichever message happened to land last in each second, which
is overwhelmingly a batch terminator, and dropping every message that opened or continued the batch. The
missing BEGIN rows are the discarded 54 of 55, visible directly in the archive.

*Not measured and it matters:* those rates are the overnight ETH session. The RTH multiplier is unmeasured, and
every storage figure below scales with it.

### 65.4 The weekend requirement and the F12 3-day ruling are the same requirement

The operator ruled on F12 in the same message: "no i want the heatmap to show over the charts entire viewable
range (for now i think its 3 days)". That ruling and the weekend request are one problem wearing two hats. Both
ask the heatmap to show a span that is not in memory, and neither can be served by the live ring.

**The 3-day ruling cannot be met by scaling the ring.** The arithmetic, which the plan has not yet stated:

- 3 days = 259,200 s. At the ring's 50 ms column that is **5,184,000 columns** against today's 2,400, a factor
  of **2,160**.
- The CPU-side ring is `Uint16Array(2400 * 1024 * 2)` = 9.83 MB. Scaled naively that is **21.2 GB**. Not
  implementable, on the GPU or off it.

**But the ruling is met easily once you look at the pixel budget, and this is the resolving fact.** A chart plot
area is roughly 1,600 px wide. Over 3 days that is **162 seconds per pixel**. Any resolution finer than 162 s
per column at that zoom is not merely expensive, it is *invisible*: it cannot be drawn. Conversely the 50 ms ring
is only fully resolvable when the visible span is about `1600 x 50 ms` = **80 seconds**.

So the heatmap must be **level-of-detail**, with column duration derived from the visible span rather than fixed
at 50 ms. That is a design change to the POC plan and it is the honest reading of the F12 ruling, which is
achievable exactly as stated once column duration is allowed to scale.

### 65.5 Recommended shape: two tiers, live ring plus a persisted column store

Surfaced, not built, per the no-autonomous-fix rule. Three options, with the recommendation first.

**Option A, recommended: persist derived heatmap COLUMNS, not raw MBP deltas.**

Sample the already-reconstructed `OrderBook` at a fixed cadence and store the resulting column: for each price
row in the band, the size resting there. The producer is nearly built already, since `DepthStreamer`
(`websocket/depth_streamer.py`) samples the book at 250 ms for the WebSocket; it needs a wider `n_levels` than
its current 20 and a database sink instead of a wire frame.

- Size, at 1 column/s and the measured ~200 non-zero levels per book (ledger 1.7), 4 bytes per level as an
  int16 price offset plus a uint16 size: **~69 MB per product per day**, ~207 MB/day for three products, so
  **~0.6 GB for the 3-day view** and ~2.9 GB at 14-day retention, before Timescale compression.
- It answers both questions at once. Zoomed-out and weekend views read the store; the live tail reads the ring.
- Decisive property: **a column store is gap-tolerant and idempotent.** A missing column is a blank stripe in
  the picture. A missing delta, in option B, is a corrupted book from that point forward. Given the throttle bug
  above, that difference is the whole argument.

**Option B: record the full untruncated MBP delta stream and replay it.** Requires removing the 1-second
throttle, not just the flag. ~8.3M rows/day across three products at the measured ETH rate, and as JSONB rows
with a two-column primary key that is roughly **1.7 GB/day uncompressed**, higher in RTH. Replay is
delta-application, so it needs a seed it does not have (§63.3) and is unforgiving of any gap. Higher cost,
worse failure mode. Not recommended.

**Option C: close the seed gap only.** Have the Python side request a fresh subscribe on startup so Rithmic
emits a `SNAPSHOT_IMAGE`. This is the §62 re-seed lever, whose precondition is already deployed. It fixes the
cold-start blindness in 65.1 and does nothing at all for history or the weekend. It is complementary to A, not
an alternative: A needs a correct book to sample, and C is what makes the book correct at startup.

**Recommendation: C then A.** C makes the live book trustworthy, A makes it durable, and A is what the F12
ruling requires regardless.

*Unavoidable, and worth stating plainly:* the last three days cannot be recovered. Nothing recorded them.
Whatever gets built, its history starts on the day it is switched on.

---

## 66. The back-month probe was stopped at pre-flight, and the pre-flight found a live defect (2026-08-14)

The plan was to subscribe a back month (`ESZ6`, `NQZ6`) to force a fresh Rithmic subscribe and so obtain the
`SNAPSHOT_IMAGE` that D7's 1024-row band depends on, since §63.3 established a passive observer never sees one.
The brief required proving first that back-month traffic could not contaminate a live product. It could, so
nothing was published. **No subscribe command was sent and no stray subscription exists.**

### 66.1 The capture recorder ingests any contract sharing a product root

*Measured, and surfaced rather than fixed, per the no-autonomous-fix rule.*

Two facts compose into the defect:

- `capture.py:112-121` wildcards the **symbol** token and pins only the exchange:
  `rithmic.{data_type}.*.{exchange}`. So the ES recorder is subscribed to `rithmic.trade.*.CME`.
- `capture.py:135-144` gates on a **root prefix**, not on the active contract:
  `return symbol.startswith(self._instrument_root)`. `"ESZ6".startswith("ES")` is `True`.

`_futures_symbol_in_scope` is doing the job its docstring describes, which is separating ES from NQ and from
the `MES`/`MNQ` micros. It was never a front-month filter and does not claim to be. The gap is that nothing
else is one either, so any contract on the right exchange sharing the right root is written to `public.trades`
and `public.bbo_quotes` with `"source": "live"` hardcoded at `capture.py:294`.

### 66.2 It has already happened, and the residue is bounded

*Measured directly against production.*

| table | instrument | rows | first | last |
| --- | --- | --- | --- | --- |
| `bbo_quotes` | ESZ6 | 80,021 | 2026-08-12 15:06:54Z | 2026-08-13 00:30:06Z |
| `bbo_quotes` | NQZ6 | 208,919 | 2026-08-12 15:09:30Z | 2026-08-13 00:30:05Z |
| `trades` | ESZ6 | 71 | 2026-08-12 15:06:54Z | 2026-08-13 00:09:23Z |
| `trades` | NQZ6 | 130 | 2026-08-12 15:09:30Z | 2026-08-13 00:26:51Z |

289,141 back-month rows sitting in the live capture tables. **Nothing has arrived since 2026-08-13 00:30Z**, so
this is residue and not an ongoing leak.

The 9.4-hour span identifies the source. `SubscriptionManager.cs:32-38` documents that an unsubscribe omitting
`update_bits` is rejected by Rithmic with `rp_code "1010, update bits field is missing"` while the stream keeps
flowing, and that `UnsubscribeMarketData` dropped its local key anyway, "so the bridge believes a subscription
is released that is not". Some earlier probe subscribed those two back months, unsubscribed, was silently
refused, and streamed until something restarted. `cef154e` added `UpdateBits = MarketDataUpdateBits` at `:204`
and `c935b0b` added the send rollback; §62 verified both deployed. So the leak is fixed and the ingestion path
that turned the leak into stored rows is not.

This matters beyond tidiness: pooled multi-contract rows skew every distribution computed over them, which is
the same failure the roll-contamination work already had to unwind once.

### 66.3 The method would not have answered D7 even if it had been safe

Worth recording, because it redirects the measurement rather than merely blocking it. The two existing depth
data points line up as **front month against back month**, not as product: GCG7, a back month, gave 17 bid and
20 ask levels; MESU6, a front month, gave 1,429 and 1,454. If snapshot depth tracks contract liquidity, then a
thin `ESZ6` would have returned a GCG7-shaped number that says nothing about the book D7's band actually has to
hold, which is `ESU6`'s.

The replacement instrument is passive. `scripts/probe_mbp_snapshot_passive.py` (`64e3d08`) publishes on no
subject, attaches to the front month, and reports full snapshot geometry the moment the tape re-seeds by
itself. A bridge restart, a product container restart or a roll each trigger one, via `_handle_bridge_restart`
at `nats_feed.py:791-812`.

**D7 verdict: still unmeasured on ES and NQ.** The 1024-row band is neither confirmed nor refuted there.

Confirmed on the way past: no `SNAPSHOT_IMAGE` on an already-subscribed symbol, now measured on ES and NQ
specifically (ESU6 745 MBP messages, NQU6 3,340, zero type-3 in either over 60 s), which closes §63.3's
remaining product gap even though it leaves D7's open.

### 66.4 Two decisions for the operator, both finished but unapplied

1. **The 289,141 rows.** `DELETE FROM public.trades WHERE instrument IN ('ESZ6','NQZ6')` and the same on
   `public.bbo_quotes` clears them. Deleting live data is the operator's call, not an agent's.
2. **The scoping gap in `capture.py`.** Nothing prevents a recurrence; the next back-month subscription for any
   reason writes the same rows. The narrow fix is to compare against the active contract rather than the root
   prefix. Surfaced, not written.
3. Related and smaller: `scripts/probe_mbp_snapshot_depth.py` carries a safety note clearing the product feeds
   and the bar feed while never considering `recorder/capture.py`. That omission is what produced the rows, and
   the note will mislead the next session that reads it.

### 66.5 Both decisions are now ruled (2026-08-14)

Transcribed from `tasks/operator-rulings.md`, which is the register of record. It was held there for a
few minutes because a council agent held this file open for reading at the moment the ruling was given.

**Decision 1, the 289,141 rows: delete them, but fix the scoping first.** The evidence they were ever
here survives in 66.2 above, which is the only reason deleting them is safe. Deleting before the fix
just means measuring the leak again later.

**Decision 2, the scoping gap: filter to the resolved front month, and also admit the next contract
while both are legitimately live across a roll.** Not front-month-only, and not
record-everything-and-filter-at-read. Note that this is *not* the "narrow fix" item 2 above proposed;
comparing against the active contract alone is precisely the option that was rejected, and the reason
is worth keeping because no code records it:

- The roll is the one window research cannot rebuild afterwards. The history plant deletes expired
  contracts (`rp_code 7`), so the live recorder holds the only surviving tail of the outgoing month.
  An exact front-month match drops that tail mid-session, permanently.
- An exact match rests the entire filter on the Rithmic front-month flag, which has **no liquidity
  gate**. That flag flipping early is what darkened GC for four days. Admitting both contracts across
  the roll turns an early flip into degraded data rather than lost data.
- Recording everything and tagging would keep writing the rows decision 1 just approved for deletion,
  making the cleanup recurring rather than a one-off.

**What it costs.** A calendar lookup for the next contract, and roughly double the rows for the overlap
window only. `src/booksmart/core/active_instrument.py` already resolves the front month three ways
(calendar, live `rithmic.front_month` subscription, on-demand pull) and already owns the calendar, so
this leans on existing machinery. The recorder currently holds only a bare `_instrument_root` string
(`recorder/capture.py:83`) and will need the provider injected.

**Still unwritten.** Both remain finished-but-unapplied under the no-autonomous-fixes rule. The shape
is ruled; the code is not written.

## 67. §64.2's open is closed: `scale_ref` across the RTH open does not reproduce §60 either (2026-08-14)

§64.2 named its own gap and it was the sharp one: the whole of §64 was measured **overnight ETH**,
05:05 to 05:17 ET, and it said so plainly, that *"the regime §60 is actually about, a wall placed and
then pulled, is an open phenomenon"* and remained untested. The operator ruled a re-run across the
13:25Z open. This is that run.

**How it was collected, because it is not the clean path.** Both probe containers were killed by
Docker wedge #31 at 13:52:43Z, 2 minutes 18 seconds before their 1800 s window closed, and
`probe_scale_ref.py` prints its whole summary block only after the sampling loop, so the aggregates
were destroyed. The series was reconstructed from the exited containers' stdout before they could be
pruned. **The reconstruction is complete, not a subsample**: `probe_scale_ref.py:254-258` appends to
`series` and prints inside the same `if columns % RECOMPUTE_EVERY == 0` block, and `RECOMPUTE_EVERY`
is 200 columns at 50 ms, so every recompute prints and the 10-second cadence in the log is the
recompute cadence. What is lost is the final 180 s and the end-of-run counters (`MBP messages
consumed`, `columns sampled`, in-band and out-of-band totals). Raw captures and the full change-point
series are in `docs/heatmap-scaleref-probe-2026-08-14.md`.

*Measured*, 1610 s per product, 162 recomputes each, 09:25 to 09:52 ET, spanning the 09:30 open.

| | NQ overnight (§64) | NQ open | GC overnight (§64) | GC open |
|---|---:|---:|---:|---:|
| `scale_ref` min / median / max | 19 / 28 / 35 | 14 / 22 / 30 | 8 / 11 / 41 | 21 / 27 / 41 |
| **max ratio, any two** | 1.84x | **2.14x** | 5.12x | **1.95x** |
| recomputes that changed it | 5 of 59 | 54 of 161 | 17 of 59 | 30 of 161 |
| mean interval between changes | about 120 s | **about 30 s** | about 35 s | **about 54 s** |

**The answer is still no.** §60 found 5.8x sustained over 240 s. The open tops out at 2.14x on NQ and
1.95x on GC over a window 2.7x longer than §64's. The concern does not reproduce at the open any more
than it did overnight, and §64's headline survives contact with the case it admitted it had not tested.

**And it holds on §60's own window, not only on the looser whole-run one.** The figures above are the
maximum ratio between any two recomputes across 1,610 s, which is a harder test than §60 set but a
different one. Re-parsing the same series on §60's actual metric, the worst swing inside **any rolling
240 s window** is **1.43x on NQ and 1.95x on GC**. So the refutation does not depend on the choice of
window: on the exact statistic §60 reported as 5.8x, live open tape gives at most 1.95x.

**§64's warm-up inference is confirmed.** It argued GC's 5.12x was one spike at t=50 drawn from a
book about a third of its eventual density, and that a longer run would not repeat it. It did not:
GC's whole-run ratio here is 1.95x, and its minimum is 21 rather than 8. The thin-book artifact is
real and §64 identified it correctly.

**§64.1's per-product ordering inverts, and that is new.** §64.1 has GC moving about once per 35 s
and NQ once per two minutes. At the open GC slows to once per 54 s and NQ speeds up to once per 30 s,
so NQ becomes the twitchier of the two by a factor of four against its own overnight rate. The
conclusion §64.1 drew is unaffected, because one change per 30 s still makes M5's `Uint16Array(2400)`
per-slot ring copy nearly free. The *reason* it is free has changed, so do not carry the "GC is the
fast one" framing forward.

**The open itself is not the event.** Neither product jumped at 13:30:00Z (t≈299). GC sat flat at 27
from t=180 to t=400 straight through the bell; NQ oscillated in [15, 20] across it. GC's move came at
t=430, about two minutes after the open. Whatever drives `scale_ref` here, the opening print is not it.

**The one excursion worth naming, and it comes with a confound.** GC ran `28 → 41 → 21` across t=870
to t=990, holding near 40 for about 70 s. Unlike §64's spike this happened **15 minutes into a mature
book**, so it is not the thin-book artifact; it is the shape §60 worried about at roughly a third of
its magnitude. *Not measured and it matters:* that excursion sits at 13:39:31 to 13:41:31Z, and the
Docker engine returned its first error at 13:41:44Z with the minute-bar pipeline already frozen since
13:28:00Z (t≈179). So the entire run after t≈179 was measured on a degrading host. Arguing against
contamination: the probe held an exact 10.0 s cadence to t=1620, its window stayed full, and it never
touches Postgres, so a database-write stall would not reach it. That is inference, not measurement.
**Do not build on this excursion without a clean re-run.**

**What is still open.** The same thing §64 left open: every run so far is PASSIVE with no
`SNAPSHOT_IMAGE`, so depth is a lower bound throughout and the book fills from increments. §63.4 says
how a snapshot-seeded run becomes available, and that is the run that would settle both the warm-up
question and this one. A clean re-run across an open, on a host that is not wedging, is now worth more
than another overnight window.

---

## 68. Gate 3 rejected the persistence plan and settled two sizing questions on the way (2026-08-15)

`tasks/book-persistence-plan.md` rev 3 went to a two-model council and was rejected: 39 raw findings,
9 merged pairs, 3 refuted and 6 demoted, leaving 5 blockers, 11 majors and 10 minors in
`docs/book-persistence-plan-council-3-review.md`. Both legs reached REJECT independently before either
saw the other. Most of that belongs to the plan and stays in the report. Four things belong here,
because they are facts about the system rather than about the document.

This is also the first council that can be shown to have run at the recorded routing. The reviewer
definition specified `--effort high` from the day it was written, so gate 2's second leg ran one tier
below the routing with nothing in its output naming the tier. It is fixed at `840cc7e`, and gate 3's
report records its dispatch line verbatim next to the output it produced.

### 68.1 The sizing arithmetic is exact, and the story attached to it was wrong twice

Both legs re-derived every figure from scratch and the plan reconciles to four decimals. Independently
re-derived again here from the BKH2 frame, which is `40 + 4N` bytes with about 96 bytes of row overhead
on top, and a ladder of 1 s, 4 s, 16 s, 64 s and 256 s tiers giving 115,088 columns per product per day.

*Measured*, three products:

| Levels N | row bytes | GiB/day | GiB at 7 days |
|---:|---:|---:|---:|
| 203 (the measured depth) | 948 | 0.3048 | 2.134 |
| 1,024 (band full) | 4,232 | 1.3608 | 9.526 |
| 2,048 (band crossed) | 8,328 | 2.6779 | 18.745 |

**N = 1,024 is not the crossed book.** *Mechanism*, and the code is explicit about it:
`src/booksmart/feeds/rithmic/order_book.py:117` and `:270` set `key = (price, side)`, and its own
comment at `:56` says the levels are keyed that way. So a 1,024-row band holds up to **2,048** entries,
one per side at every price. One entry per row is the ordinary deep-book case, bids below the touch and
asks above it, not a pathology. The crossed representable maximum is the 2,048 row.

**The 8 GiB alarm compares two different quantities.** The table above is an uncompressed estimate. The
gauge the alarm reads is `SUM(total_bytes)` from `hypertable_detailed_size`, which is the compressed
actual. *Not measured and it matters:* nobody has measured the compression ratio on a packed `bytea`
column, so 9.53 GiB of uncompressed rows does not establish that the physical gauge crosses 8 GiB. The
ceiling is defensible as a physical-size warning. It is not an occupancy detector and it is not a
runaway detector, and the headroom it actually buys is unknown until that ratio is measured.

### 68.2 The pytest baseline is green, so the red harness is genuinely separate

*Measured* at HEAD during the gate: **5,669 passed, 27 skipped, 0 failed, 482.50 s**. The skip count
matches what the plan's A0 baseline assumes, which was the point of running it. The PowerShell
migration harness is still red at its hard-coded head `0022` against alembic head `0034`, and this
result is what allows that to be treated as one isolated red rather than a suite-wide STOP.

### 68.3 `RECORDER_ENABLED` is absent from `.env.prod` and defaults to true

*Measured* by name-only redacted grep: the variable does not appear in `.env.prod`, and
`src/booksmart/config.py:526` reads `recorder_enabled: bool = True`. This is what scopes gate 3's
second blocker. The plan's proposed heatmap-only mode never starts the batch writer's flush loop, never
stops it, installs no loss callback (that lives at `src/booksmart/recorder/coverage.py:64`, inside
`if recorder_enabled:`) and reports no metrics, because `MonitoringService` gates the recorder gauges
on the same object. Silent data loss, on exactly the configuration the mode exists to enable. Because
the variable is absent and defaults true, that path is latent in production and live in staging.

### 68.4 What the gate could not settle

Read these as the queue, not as gaps in the gate. It declined to run the one probe that would be
invasive on live tape, which is correct.

- Whether Rithmic re-emits `SNAPSHOT_IMAGE` after a reseed. This is C2, and it is an invasive live gate.
  It is the same open that §67 ends on, reached from the other direction.
- What the book does at session close.
- ✅ Whether permessage-deflate is on for the base64 reply path. **Closed by §71**: it is, on the
  library default, with a 12-bit window, and the reply crosses the wire smaller than the bytes it was
  read from.
- The compression ratio on a packed `bytea`, which is §68.1's open restated as a number somebody has to
  go and measure.
- The level counts a snapshot-seeded book actually reaches, which is the depth half of §67's open.

---

## 69. The §66 back-month defect is fixed, and mutation found a fifth guard nobody had counted (2026-08-15)

§66 stopped a probe at pre-flight and found a live defect instead: the capture recorder filters futures
ticks on `symbol.startswith(self._instrument_root)`, and `"ESZ6".startswith("ES")` is `True`, so every
contract month sharing a root was written to `public.trades` and `public.bbo_quotes`. The measured cost
was 289,141 back-month rows across ESZ6 and NQZ6 between 2026-08-12 15:06Z and 2026-08-13 00:30Z. The
operator ruled on 2026-08-14 that the recorder scopes to the resolved front month and also admits the
next contract while both are live across a roll: not front-month-only, and not
record-everything-filter-at-read.

### 69.1 What was built

`CaptureRecorder` gains a contract filter that composes with, rather than replaces, the root filter
(`recorder/capture.py:192-212`). The root filter separates products; the contract filter separates
months. With no provider attached the recorder behaves exactly as before, which is what keeps GC and
every bare construction byte-identical.

The scope itself (`:166-190`) is the union of the resolved front month and, when `should_roll()` is
true, the calendar's next two contracts. Union and not intersection, deliberately: during a roll the
Rithmic flag and the calendar can disagree, and the ruling is that an early flag flip degrades the data
rather than losing it. It is cached per trading date because the tick path calls it on every trade and
every quote, and resolving the front month walks the calendar.

The provider is injected after construction (`set_active_instrument_provider`, `:145`) rather than
passed in, because `main.py` builds the recorder at `:1870` and the provider does not exist until
`:1964`, and the provider is a process singleton that must not be constructed twice. The wiring is
`main.py:1973-1974`. There is exactly one way to attach it; the constructor argument that briefly
existed alongside the setter was removed rather than kept for the tests.

### 69.2 Mutation results, including the one that survived

Four mutants, each applied to the source, run, and reverted.

| # | Mutation | Killed by |
|---|---|---|
| 1 | `_contract_scope` drops the roll arm | `test_next_contract_is_kept_during_the_roll_window` |
| 2 | `_futures_symbol_in_scope` returns `True` instead of testing the scope | `test_back_month_is_dropped_outside_the_roll_window`, and the failure names `ESZ6` |
| 3 | `set_active_instrument_provider` does not store the provider | `test_back_month_is_dropped_outside_the_roll_window` |
| 4 | the setter registers no roll listener | **nothing. It survived.** |

Two of these are worth reading rather than counting.

**A mutant killed a test I did not write for it.** Removing the root check left all three of the new
tests green and killed `test_recorder_drops_foreign_root_futures_tick` in `tests/test_wp10_fix_b_esnq.py`
instead. The reason is that with a provider attached the contract filter is strictly narrower than the
root filter, so `NQM6` is dropped either way and the new tests cannot see the difference. The root check
is pinned by the WP10 test, which builds a recorder with no provider and therefore reaches the root check
as the only filter. The new test that looked like a root-filter guard pins the composition of the two,
which is a weaker claim, and its docstring now says so.

**Mutant 4 survived, and the guard it names is the one that matters most.** The scope cache is keyed on
the trading date, so without an explicit invalidation on the roll signal the recorder holds the pre-roll
scope until the date changes. That inverts the entire fix: it would drop ticks for the contract that had
just become the front month. Losing live rows on the active contract is a worse failure than the
back-month over-capture being fixed here, and it is reachable outside a roll window, because the bridge
flag can flip while `should_roll()` is still `False`. That is the early-flag case the scope union is
written for. `test_a_mid_session_roll_invalidates_the_cached_scope` now kills it, driving the roll
through the real provider path (`set_feed` at `active_instrument.py:258`, `_on_feed_front_month_change`
at `:443`, `_fire_change_listeners_sync` at `:489`) from a stub standing in for the bridge at the far
edge. Against the mutant it fails on the new front month being dropped, with both premise assertions
passing first, so the failure is the recorder's and not the provider's.

The general lesson, and it is the §68 lesson one level down: **a cache added next to a guard is a second
guard, and a count of the guards taken from the diff will miss it.** The three tests were written against
the three branches of the filter. The cache is not a branch of the filter; it is an optimisation, and
optimisations do not look like guards until they are wrong.

### 69.3 What this unblocks

The 289,141 rows can now be deleted. That deletion was ruled to wait until the writer stops producing
them, on the plain argument that deleting rows a running process is still writing is a loop rather than a
fix. The fix is in the tree, so the remaining gate on the deletion is the deploy, and there is no deploy
lag as of today (`docs/implementation-order-2026-08-15.md` §1 carries the measurement).

---

## 70. Gate 4 closed the persistence plan's design question and left exactly one thing open (2026-08-15)

⚠️ **Amended later the same day by §70.5, which corrects two claims below.** The gate ran **three**
passes, not two, because the Codex leg was run twice; and the "one finding that would have taken a
product down" in §70.2 is not the finding that turned out to matter most. Read §70.5 before acting
on §70.1 or §70.2. §70.3 and §70.4 stand unchanged.

The record needs this because §68 ends with rev 3 rejected and rev 4 unwritten, and the answer changed
twice on the same day. Rev 4 was written, gated, and superseded by rev 5 inside about twelve hours.

### 70.1 The verdicts, and why the agreement matters more than the findings

Council gate 4 (`docs/book-persistence-plan-council-4-review.md`) ran two legs that never saw each
other: Opus 5 blind at `max`, and `gpt-5.6-sol` through the Codex companion at `high`. They returned
**the same two verdicts**: NEEDS-FIXES on the released scope, REJECT on the contested scope.
Consolidation changed neither.

More useful than either verdict: **both legs independently confirmed that rev 4's answer to gate 3's
blocker 2 is correct.** Leg B raised the "zero rows" direction as a candidate finding and then culled
it; leg A verified the same mechanism before reading rev 4's version. The mechanism, re-derived here
at commit `d1f6c65`, is that `flush_once()` is reached from nowhere but `run()`
(`recorder/batch_writer.py:257`, `:259`, `:262`), so a heatmap-only writer with no `run()` task writes
**zero rows from the first second** rather than dropping rows past the queue bound. *Measured.*

So after three consecutive rejections on design, **the design stopped being what fails.** What failed
at gate 4 was the apparatus: stale anchors, a stale precondition, a self-contradicting effort banner,
a handoff that does not run, and two ordering conflicts. That is a different kind of gate outcome and
it is worth recording as such, because it changes what a fifth pass would be for.

### 70.2 The one finding that would have taken a product down

*Mechanism.* A-D28, rev 4's answer to blocker 2, prescribed renaming `batch_writer_task` to
`writer_task` and named three lifecycle sites. There are four. The done-callback at
`main.py:5786-5789` sits on the statement immediately after the task creation, so applying the rename
to the producer alone raises `NameError` before recorder startup, on the `recorder_enabled=True` path
that the whole of Part A exists to turn on. Leg B found it; leg A did not, having found instead that
none of the decision's six code anchors resolved at HEAD.

Two lessons the ledger should keep separate. The first is that **a decision whose subject is
incomplete enumeration reproduced incomplete enumeration one level up**, which is what made it worth
a blocker rather than a correction. The second is about anchors: the same six line numbers were wrong
across three revisions of this plan, because an anchor with no commit beside it goes stale silently
and re-reading it never disagrees with anything. Rev 5 names a commit on every anchor. *Mechanism.*

### 70.3 The two decisions taken, and the one that was refused

Under the standing autonomy ruling (`tasks/operator-rulings.md:111`), rev 5 closed both open design
items. Both legs had found that rev 4 handed them back when the ruling authorised taking them.

- **A-D30, from O3: A4 activation waits on C2 passing.** This is the recommendation already in this
  document at `:6658`, *"Recommendation: C then A"*, with `:6656` giving the reason. Rev 3 had
  departed from it and recorded no decision for the departure. The cost is accepted rather than
  glossed: if C2 fails, the archive never starts.
- **A-D31, from O1: POC Phase 3 owns the history reader outright**, written into
  `docs/heatmap-poc-plan.md` as **D24** because that plan owns the engine, the texture and the F12
  mount. The arithmetic decides it and it is arithmetic already on record here: F12 spans the chart's
  viewable range, initially three days, while the live ring holds 2,400 columns at 50 ms, or 120
  seconds. A Phase 3 that only fixes its ingestion seam draws nothing older than two minutes, so
  "market closed, chart opens, last 3 days visible" stays unmet with no document queued to pick it
  up. *Mechanism.*

**What was refused, and the boundary is the point.** O2, the red migration harness, was NOT decided.
Rev 4 had written a four-part repair described as finished but unapplied, needing one word. Both legs
established it does not work: it deletes the revision literals and keeps the object assertions, but
`Assert-0022Reverted` (`scripts/test_migrations_timescale.ps1:238-250`) asserts that 0022's tables are
**absent** after `downgrade -1`, which is only true when 0022 is the head. At `0034` the downgrade
lands on `0033`, the tables are still there, and `:243` throws. The repair moves the failure from
`:219` to `:243`. Because the harness was already red before any of this work started, which is a STOP
condition, rev 5 records **four options and picks none**.

That boundary is the useful part for the ledger: the same ruling that authorised taking O1 and O3
does not reach O2, because one is a design choice with a recommendation on record and the other is a
pre-existing defect. *Convention.*

### 70.4 What is now startable

Rev 5's schedule row 1, C0 and A0 baselines in one run, is **blocked by nothing**. Rev 4 said it was
blocked by an implementation hold the operator had already lifted, which was gate 4's blocker B1 and
is the reason this matters: a plan can read as fully stopped while being fully startable, and nothing
in the document disagreed with itself loudly enough to catch it. A3 steps 5, 8 and 9 wait on O2 and
nothing else in either part does.

### 70.5 Correction: the gate had three passes, and the finding that matters most is a shutdown race

Written the same day as the rest of section 70 and after it. Two things above are wrong, and the
second is the useful one.

**First, the mechanical correction.** §70.1 says gate 4 ran two legs. It ran **three passes**: Opus
5 blind at `max`, then `gpt-5.6-sol` through the Codex companion **twice**, at 08:11 and again at
08:40, because the reviewing agent was killed by a session limit and re-ran the leg. The agent saved
the second run to `.codex-leg-b.txt` in the repo root; the recovery went to Codex's rollout store
instead and consolidated the first, on the argument that the 08:11 dispatch sat 92 seconds after leg
A was written. The inference was fine and its premise was never checked. `.codex-leg-b.txt` is now
section 2A of the gate report and is the leg B of record; the recovered run stays as section 2,
relabelled, because three of its findings had already changed the plan.

The one claim in §70.1 that survives all of this intact, and is now stronger for it: **all three
passes returned the same two verdicts independently, and all three confirmed rev 4's answer to gate
3's blocker 2.** Four independent confirmations of the `flush_once()` mechanism, counting this
document's own re-derivation. *Measured.*

**Second, and this is the part worth carrying forward. §70.2 named the wrong finding as the gate's
worst.** The missing done-callback is a `NameError` at startup: loud, immediate, impossible to ship
past a single manual run. The finding the second Codex run produced and nothing else reached is a
**silent shutdown race**, and on this system that is the more dangerous shape by a wide margin.

*Mechanism.* The plan's A4 starts a `ColumnSampler` task whose `emit` is bound straight to
`BatchWriter.add("heatmap_columns", row)`, and then never binds, cancels or awaits that task.
`src/booksmart/main.py` already settles this question for every other producer: `:6196-6220` cancels
**twenty-two** tasks, including the optional ones behind `if recorder_task:` and
`if options_stream_task:`, (⚠️ **corrected 2026-08-15 by council gate 5 major F7**, which read the
range rather than trusting it: this entry, and `tasks/book-persistence-plan.md`'s A-D32 which it
fed, both said "thirteen tasks" over `:6206-6220`. The run starts at `:6196` with `feed_task`, ten
lines earlier, and holds nineteen unconditional cancels plus three conditional ones. Both halves of
the citation were wrong and the direction is the same in each: the convention A-D32 argues from is
**broader** than the plan claimed, so the argument survives and gets stronger. The lesson is the
transferable half: a count in prose goes stale the next time a producer is added, and a range does
not, so cite the range.)
and only after that does `:6226-6234` stop the writer and await its final flush with a 5-second
timeout. The ordering is the design. Producers stop, then the last `flush_once()` runs, so the flush
is the final thing to touch the queue. A sampler that is never cancelled runs straight through
`writer.stop()` and can enqueue into a queue that nothing will drain again. The row is lost, and
**no counter moves**: `rows_dropped` counts queue-bound rejections inside `_enqueue`, not rows that
were accepted and never flushed. *Mechanism.*

Three things make this worth a ledger entry rather than a plan footnote.

- **It costs data at exactly the moment data is most expensive.** Every clean shutdown is a session
  boundary, and the tail of a session is the part a restart cannot reconstruct. This document's own
  §"stored-trade frontier" material is the same shape of loss arriving by a different route.
- **It is invisible to the test that was written to catch this class of bug.** A4's
  `test_rows_reach_the_database_in_heatmap_only_mode` does assert the tail is flushed at shutdown,
  and it passes, because it hands `emit` one row by hand and never starts the sampler task. A green
  test that exercises the writer but not the producer cannot see a producer-versus-writer race. The
  fix is a test that starts the sampler for real and asserts on **rows reaching the session**, never
  on `sampler_task.cancelled()`, which is true even when the cancellation lands too late.
- **The convention it breaks is one this repository already had.** Nothing new had to be invented to
  find it. Thirteen existing lines say what shutdown ordering looks like here, and the plan simply
  did not join them.

*Convention, with one deliberate departure.* A-D32 cancels **and awaits** the sampler, where the
twelve producer cancels beside it do not await. A bare `.cancel()` only schedules the cancellation;
it lands before the writer stops today because two awaits happen to sit between `:6221` and `:6223`,
the second of them conditional. That is a property of unrelated lines, and a persistence guarantee
should not rest on one.

**What this changes about how a gate is read here.** §70.1 concluded that after three rejections the
design had stopped being what fails, and that gate 4 was about apparatus. That reading was drawn
from two passes; the third pass found a design defect. The honest version is narrower: **a gate
finds what its passes happen to look at, and a killed leg is not a leg you have.** Re-running it was
the right call and the recovery was the shortcut. *Convention.*

### 70.6 The stale-reference sweep, and why two fix lists left the plan reading as blocked

Written after §70.5, on the same day, and it is about the document rather than about the system. It
belongs here because the failure it describes has now happened twice in this plan and once in the
autoheal work, and the shape is the same every time.

**What was found.** With rev 6's six findings applied, the plan was read end to end for
contradictions rather than for defects. It carried **twenty-seven** stale cross-references, twenty-six of
them in four classes, every one of them a place where a decision had been taken and the sections that restate it
had not been swept:

- **O3 as an open operator item, in seven places**, after A-D30 closed it. One of them was A4 step
  5's own banner, reading "**Rev 4 does not choose**" directly above the step rev 5 had gated on C2.
- **O1 as an open operator item, in eight places**, after A-D31 closed it. Four sit in the clause
  audit, where the row's substance is still correct and only its framing had expired.
- **"A fourth council gate" as the release condition, in seven places.** Gate 4 has run. It
  **rejected** the contested scope. So the condition that releases A3 to A7 was written as satisfied
  by the event that did the opposite of satisfying it, and a reader checking whether the gate had
  happened would have found that it had.
- **O2 blocking "steps 5 and 9", in four places**, after rev 5 added step 8.

Plus two singles: the operator's implementation hold survived in two paragraphs after gate 4's
blocker B1 lifted it, and schedule row 9a was blocked by O3 rather than by the C2 gate that replaced
it.

**Why it is worth a section.** Not one of the twenty-six changes a decision, a mechanism, or a
number. Every single one changes what a reader believes is **startable**, and they all point the
same way: work that is released reads as blocked. That direction is not a coincidence and it is the
part to carry forward. A revision applies a fix list by editing the sections the findings name. The
sections that merely *restate* a decision are not in the finding list, because the finding was about
the decision and not about its echoes, so a document accumulates stale echoes at exactly the rate it
is corrected. **The more gates a plan passes, the more of them it has.** *Mechanism.*

**The worked example is M6, and it is the whole argument in one finding.** Rev 4 was internally
consistent: it had not decided O3, and both places that discussed a failed C2 said "A still
proceeds", which was rev 3's answer. Rev 5 decided O3 the other way as A-D30 and swept neither. So
the act of *correcting* the plan is what made it contradict itself, and the contradiction survived
into a revision only because the corrected leg B happened to look at those two lines. Nothing
systematic would have caught it. That is why **A-D33 adds a third axis to gate 5**: the earlier gates
asked whether the plan is right and whether its phases compose, and neither asks whether its
cross-references still say what its decisions say.

**One of the twenty-seven points the other way, and it is the one that could have cost something.**
The twenty-six above all make released work read as blocked, which is expensive but safe. Schedule
row 7h is the inverse. It is A3's harness edit, it has been blocked by "O2, then steps 2, 6b" since
rev 4 created it, and steps 2 and 6b are both RELEASED. So all three of its blockers could clear
while A3 itself was still rejected, and the row would have read as startable. It was the only
CONTESTED row in the table with no path to a gate: five name the gate directly and five inherit it
through a predecessor.

The Ordering section's rule always covered it, in the sentence that says A3 to A7 need a gate before
any of them starts. That is the part worth keeping: **a rule two hundred lines away does not correct
a blocker column, because the column is what an implementer reads as the answer.** A document with
both a rule and a table has to keep them agreeing, and only the table gets read at the moment of
starting work. *Convention.*

**What to do about it, stated as a rule rather than as a lesson.** After applying any fix list to a
long plan, grep for the identifiers of every item the list closed and for the gate number the list
was produced by. Both are mechanical, both take one command, and both find echoes that no reviewer
reading for defects will report, because an echo is not a defect until someone acts on it. This is
the same instrument as the `AGENTS.md` rule that a gate report is written to disk before the next
action: cheap, mechanical, and aimed at a failure that only shows up later. *Convention.*

### 70.7 O2 closed, and the harness gap the chosen option leaves open

The persistence plan's last open operator item closed on 2026-08-15. Recorded here rather than only
in the plan because the thing it decides is a property of the **migration harness**, which outlives
this plan and is what stands between a bad schema change and the production Timescale volume.

**The defect.** `scripts/test_migrations_timescale.ps1` has one idempotence leg: `downgrade -1`, then
assert that migration 0022's tables are gone, then `upgrade head`. That is coherent only while 0022
is the head. The head is `0034`, so `downgrade -1` lands on `0033`, where 0022's tables are still
present, and `:243` asserts the opposite of the truth. **This is not a stale-literal defect even
though it presents as one**, which is what two earlier passes got wrong: the block encodes a
structural assumption, that head-minus-one is the 0021-to-0022 boundary, and the two literals are
where the assumption shows. *Measured, by reading the file at `d1f6c65`.*

**The ruling: downgrade to `0021` by revision.** `Assert-0022Reverted` then asserts about the segment
it was written for, and the downgrade target sits next to the assertions it feeds instead of four
hundred lines away, which is what let the two drift apart in the first place.

⚠️ **The paragraph below overstated the cost, and council gate 5 caught it. The sentence it replaces
read "no migration's downgrade between `0023` and `0034` is exercised, nor any future one", and that
is false in both magnitude and DIRECTION.** Corrected here rather than in the plan first, because this
section outranks the plan and is the one whose job is precision. *Measured 2026-08-15*, by asking
alembic rather than by reading the harness:

```
ScriptDirectory.iterate_revisions('0034', '0021')
  -> 13 revisions: 0034 0033 0032 0031 0030 0029 0028 0027 0026 0025 0024 0023 0022
```

**The gap it leaves, restated correctly.** `downgrade 0021` from head **executes thirteen
`downgrade()` bodies**, `0034` through `0022`, so a hard failure in any of them still fails the
harness. What option 1 removes is **per-revision assertion, not execution**: nothing checks that any
individual migration in that span undid what it should, only that the whole span ran without raising
and landed on `0021`. And the direction matters, because the old form was worse on this axis too:
`downgrade -1` from head executed exactly **one** body, `0034`'s, and then made `0022`-specific
assertions against a database still holding `0022`'s objects. So option 1 takes executed downgrade
bodies from **one to thirteen** and takes the assertions from wrong to right. The residual gap is
real but it is the narrow one: no per-revision assertion across `0023` to `0034`, nor any future one.
A3 step 5 restores per-revision assertion for `0035` alone, by adding `Assert-0035Applied` and
`Assert-0035Reverted`, because `0035` is the migration that plan introduces.

**Why the wrong version was written, since the error is the interesting part.** The reasoning ran
"the harness has one idempotence leg, so retargeting that leg abandons what it used to cover", which
treats the leg as a fixed quantity of coverage that gets pointed somewhere else. It is not: the leg's
coverage is a function of how far it travels, and lengthening the downgrade lengthened it. The claim
was never measured, only reasoned, and it sat in the paragraph whose whole purpose was to be honest
about a cost. *Measured.*

Closing the gap costs one additional block and does not conflict with the ruling, since the two
blocks test different segments: `downgrade -1`, assert the revision equals the head's own parent,
`upgrade head`, assert the expected tables are back, with no 0022-specific assertion in it. It is not
built, because what the harness tests is the substance of the decision that was ruled and therefore
the operator's, not a coding detail inside it. *Convention.*

**The reason this one could not be taken autonomously, which is the part that generalises.** On the
same day the operator turned autonomous bug fixes **on**, and this bug still went back to them. The
ruling moves the bar from ask-first to root-cause-plus-red-test-plus-mutation, and it expressly keeps
the STOP conditions above itself; `AGENTS.md:392` is "a test was already failing before your changes
started". So the two rules compose exactly as intended rather than colliding: **a bug you introduce
or discover in your own working area is yours to fix, and a red you inherited is evidence about the
system that somebody else has to interpret.** The plan had carried a second ground for the same
handoff, the no-autonomous-fixes rule itself, and that ground evaporated within hours of being
restated. The item survived on the other one. *Convention.*

---

## 71. permessage-deflate is on, and it more than pays base64 back (2026-08-16)

This closes §68.4's third bullet, "whether permessage-deflate is on for the base64 reply path", and
it is A5 step 3 of `tasks/book-persistence-plan.md`, which the plan wrote as "one live observation,
not an assumption" against council open question 3. The plan's reasoning was that the server passes
no `compression` argument to `websockets.serve` (`src/booksmart/websocket/server.py:464-476`), so the
library default decides, and nobody had looked at what the default does.

### 71.1 How it was measured, because the on-wire number is the whole point

A computed answer would have been worthless here: compressing the JSON with `zlib` and quoting the
ratio assumes the very parameters the question is about. So the real `WebSocketServer` was started on
an ephemeral port with a fake column repository, a **byte-counting TCP proxy** was put between it and
a real `websockets` client, and the bytes were counted on the socket. The client raised its incoming
cap to 64 MiB first, because its 1 MiB default would have failed the run for the wrong reason. One
`get_heatmap_columns` request, 2,600 columns, tier 0, counters reset after the on-connect frames had
drained. `websockets` 14.2. *Measured.*

### 71.2 It is negotiated, and the window is smaller than anyone would assume

```
PerMessageDeflate(remote_no_context_takeover=False, local_no_context_takeover=False,
                  remote_max_window_bits=12, local_max_window_bits=12)
```

So the answer to the open question is **yes**, on the default, with no code change. *Measured.*

The finding inside the finding is `max_window_bits=12`. That is a **4 KiB** history window, not the
32 KiB the protocol allows, because the library trades ratio for per-connection memory by default. At
a 200-entry book a BKH2 column is 840 bytes, so the window reaches back about five columns. Every
number below is therefore a floor rather than a ceiling: this path could be made to compress
considerably better by asking for a wider window, at a memory cost per connection that nobody has
priced. *Mechanism.*

### 71.3 The numbers

Raw is the stored `bytea` as it leaves the query, JSON is the complete reply message before the
extension sees it, wire is what crossed the socket.

| entries per column | raw bytes | JSON bytes | on the wire | JSON / raw | wire / raw |
| --- | --- | --- | --- | --- | --- |
| 40 | 520,000 | 785,435 | 198,110 | 1.510 | **0.381** |
| 200 | 2,184,000 | 3,000,635 | 1,207,724 | 1.374 | **0.553** |
| 1024 | 10,743,200 | 14,419,835 | 7,823,541 | 1.342 | **0.728** |

**The reply is smaller on the wire than the bytes it was read from, in every case.** A-D14's base64
choice costs nothing on the wire at all; what it costs is CPU and peak memory on both ends, which is
where it should be argued, and it was never chosen on bytes in the first place. **A-D14 does not
change.** *Measured.*

**A correction the plan should carry: the expansion is not 1.334x.** The plan says base64 costs 4/3
and that a deflate-less wire would pay "the 1.334x in full". The 4/3 is right for the frame bytes and
wrong for the message, because the JSON envelope adds a fixed cost per column, about 32 bytes for
`{"ts": ..., "b64": "..."}`, and that cost does not scale with the frame. So the message expansion
runs from 1.342x at a saturated book to **1.510x** at a thin one, and it is worst exactly where the
columns are cheapest. *Measured.*

### 71.4 What this changes for A6 and A7, which is the reason to record it

**Which of A-D15's two caps binds is a function of density, and it flips inside the observed range.**
A column is 200 bytes at 40 entries, 840 at 200 and 4,132 at 1024. Against the 8 MiB raw budget that
is 41,943, 9,986 and 2,030 columns; the 4,096-column cap binds in the first two cases and the byte
cap binds in the third. Neither is the safety net on its own. *Measured.*

**Every Python client that reads this reply must raise `max_size`, and A7 is not where that happens.**
⚠️ This paragraph was headed *"A7 must set `max_size` explicitly and the browser is not the reason"*
when it was written on 2026-08-16, and that heading is refuted by its own body. A7 is a TypeScript
module reached through the browser's `WebSocket`, which has no `max_size` knob to set; the sentence
that states the obligation already says *any Python client*. Corrected when A7 was built. A reply at
the byte cap and a saturated book is about 5.8 MiB on the wire and **11.3 MB decompressed**, and
`max_size` in the `websockets` library bounds the message after decompression. Any Python client,
which means every e2e test and every probe, refuses that at its 1 MiB default. Note also that the
server's own `max_size=2 * 1024 * 1024` (`server.py:472`) bounds **incoming** frames only and does not
cap the reply, so nothing on the server side will catch this. *Mechanism.*

### 71.5 The caveat, stated rather than buried

**The frames are synthetic and this is not measured on real gold.** The store is off on all three
products and 0035 is not applied to production, so no real BKH2 frame exists anywhere yet. Entries
per column is a parameter here, not an observation, and the sizes inside each entry were drawn from a
plausible small-lot distribution rather than from tape. Deflate's ratio is driven by exactly that
distribution, so the three rows in §71.3 could move in either direction on real data.

What settles it is one repeat of this probe after A4 step 5 turns the store on for one product. The
binary answer in §71.2 does not depend on any of it, and neither does §71.4's `max_size` conclusion,
which follows from the caps rather than from the ratio. *Not measured and it matters.*

The other §68.4 open this does **not** close: the compression ratio on a packed `bytea` at rest in
Postgres, which is §68.1's question about storage rather than about the wire.

### 71.6 The third column, CPU, and what the binary transcode actually buys (2026-08-16)

§71.1 to §71.5 measured the wire and stopped there, which left A-D14's cost argued on bytes alone.
The A5 phase review measured the CPU side of the same maximal request. The numbers below are its
finding F8 and the report is `docs/book-persistence-a5-phase-review.md`, committed at `d7727c8`. At
the byte cap with a saturated book (4,136-byte frames):

```
cols=2028  message=11.26 MB  msgpack=11.23 MB
build=32 ms  json.dumps=28 ms  transcode(json.loads+packb)=26 ms  TOTAL blocking=86 ms
```

*Measured.*

**The binary transcode buys 0.3 percent for 26 ms of it.** The frontend negotiates
`booksmart-binary-v1` (`frontend/src/services/ws/protocol.ts:8`), so `_send_to_client` runs
`msgpack.packb(json.loads(json_message))` over the 11.26 MB string. MessagePack cannot compress a
base64 payload, so 11.26 MB becomes 11.23 MB. This is the third column A-D14 argued without: the
choice costs nothing on the wire (§71.3), and on this path it costs about 86 ms of CPU per maximal
reply. *Measured.*

**All 86 ms is synchronous on the loop that also serves the live tape**, which carries a 20 Hz depth
tick. Nothing in the reply path is wrapped in `asyncio.to_thread`. *Mechanism.*

**And the reply lands in the control deque, which is unbounded and never dropped.** Requests are
handled one at a time per connection, but the drain task is independent, so an authenticated client
that pipelines faster than its socket drains accumulates 11.26 MB per in-flight reply in server
memory with no cap. *Mechanism.*

**Related, bounded, and worth stating because A-D15's rationale reads as though it were not true.**
The byte cap is applied in Python **after** the full `LIMIT` fetch, so a saturated 4,096-column
request reads 4,096 x 4,136 = 16.94 MB out of Postgres and discards 8.55 MB of it. A-D15 chose a
pre-base64 budget to avoid reading rows, encoding them and then discarding the work; the
encode-then-discard half is genuinely avoided and the read-then-discard half is not. It is bounded
at roughly 2x, so it is a note rather than a defect, and it is what makes the column ceiling the
figure that actually bounds the DB read. *Measured.*

## 72. The snapshot-seeded run §64.2 asked for: the book is 3.5x denser than the passive probe saw, and half of it is out of band (2026-08-21)

§64.2 closed on "**A snapshot-seeded run would settle it**", and §63.4 said how one becomes
available. C3 step 11 built the re-seed lever, step 12 fired it on the live wire, and this section is
step 14's harvest of what it returned. **§64's passive figures were lower bounds, as that section
said, and both were low: one by a factor of three and a half, the other by a factor of thirty-five.**

### 72.1 What produced the image, because the provenance is what makes it a snapshot

Rithmic sends one `SNAPSHOT_IMAGE` per subscription and the bridge de-duplicates a repeat subscribe,
so the only route to a second image is to cycle the subscription. A **graceful** stop publishes an
unsubscribe on the way out, which drops the bridge's key and makes the next boot's subscribe a first
subscription that Rithmic owes an image; that path re-seeds on its own and never reaches the lever.
The lever's domain is a stop that sends no unsubscribe.

GC's product container was killed with `docker kill` at 2026-08-21 08:57Z and restarted explicitly,
`restart: unless-stopped` having been measured not to revive a killed container. The bridge logged no
Information-level `rithmic.subscribe_market_data` on the boot, which is the dedup firing and is the
precondition the lever exists for, and the reconstructed book sat at **118 levels** from tick
accumulation alone, against the 1,266 a graceful restart returns. The lever then published, the
bridge cycled the subscription 505 ms later, and the image arrived **1.390 s** after the request.

*Measured*, one run, from the `booksmart-booksmart-1` and `booksmart-rithmic-bridge-1` logs.

### 72.2 The geometry, against §64's passive figures for the same product and the same band

The band is D7's, unchanged. `_GEOMETRY_TICKS = 512` in `feeds/book_reseed.py` counts levels within
`512 * tick_size` of the mid, which is §64's `round(mid / tick_size) - 512` window over 1,024 rows to
within a rounding step and its inclusive endpoint. So `near_mid_levels` and §64's "non-zero levels
per column" are the same quantity counted on two different books.

| GC (`GCZ6`) | §64, passive, 12,000 columns | §72, snapshot-seeded, one image | ratio |
|---|---:|---:|---:|
| in-band levels | 192.3 | **673** | **3.50x** |
| out-of-band share | 1.397% | **48.6%** | **34.8x** |
| total resting levels | not measurable | 1,310 (840 bid, 470 ask) | |
| price span | not measurable | 1000.0 to 6000.0 | |

*Measured.* The line is `book.reseed_seeded: GCZ6:COMEX elapsed_s=1.390 bid_levels=840 ask_levels=470
min_price=1000.0 max_price=6000.0 near_mid_levels=673` at 08:58:10.4405Z. GC traded 4637.1 to 4642
over the six minutes around it across 512 live prints, so the band spans roughly 4,589 to 4,691.

**The out-of-band number is the one that moves a design decision, and the explanation is not that
§64 was wrong.** A passive reconstruction contains exactly the levels that changed while it was
watching, and levels change near the price. It is biased toward the touch by construction, and the
far book is invisible to it in full: 637 levels here, running down to 1000.0 and up to 6000.0.
§64's 1.397% is the out-of-band rate *of the levels a passive probe can see*, which is not the
out-of-band rate of the book.

### 72.3 What this moves, and none of it breaks the design

The plan's own open, the "sizing rests on a lower bound" bullet in `tasks/book-persistence-plan.md`,
predicted three consequences if the seeded count came in much higher. All three land. A fourth is
new and is the one to watch.

**The sizing table gains a measured row, and the row that was measured becomes historical.** At
`136 + 4N` stored bytes per column and 115,087.5 columns per product per day:

| N | bytes/column | MB/day/product | GiB/day, 3 products | GiB at 3 days | GiB at 7 days |
|---:|---:|---:|---:|---:|---:|
| 203 (§64, passive) | 948 | 109.10 | 0.3048 | 0.915 | 2.134 |
| **673 (§72, seeded)** | **2,828** | **325.47** | **0.9093** | **2.728** | **6.365** |
| 1,024 (non-crossed bound) | 4,232 | 487.05 | 1.3608 | 4.082 | 9.525 |

N is *measured*; every other cell is arithmetic on it.

**The TOAST crossover is crossed.** §71's operational note put it near N = 480, where the row reaches
the roughly 2 KB `toast_tuple_target`. At N = 673 the row is 2,828 bytes, so the bytea is compressed
or moved out of line as the normal case rather than the edge case. That is a read-cost property to
know about, not a design dependency, exactly as the note says.

**A-D15's byte cap now binds, where at the passive density the column cap bound.** The crossover
between the two caps is exact: 8 MiB over 4,096 columns is 2,048 bytes per column, and `40 + 4N`
reaches 2,048 at **N = 502**. §64's 203 sits below it, giving 9,845 columns, so the 4,096-column cap
binds. §72's 673 sits above it, giving 3,070 columns, so the byte cap binds. The crossover falls
between the two measurements, which is why which cap binds could not be settled from §64 alone.

**The `dropped` counter's expected reading moves by two orders of magnitude.** The plan predicted
"about 3 per column rather than anywhere near 65,535". Measured, it is about **637**. The u16 does
not saturate and the codec is unaffected, but any calibration or alert built on a single-digit
expectation would read a healthy column as broken.

**And A-D21's headroom is the new one.** The 7-day uncompressed steady state moves from 2.134 GiB to
6.365 GiB against an 8 GiB per-table ceiling. The two sides are still not in the same units, since
the ceiling is compared against compressed bytes on disk while the table above is uncompressed, so
this is not a breach. It does mean A4 step 6's compression-ratio harvest stops being a nice-to-have:
the headroom was a factor of four before this section and is not obviously comfortable now.

### 72.4 What this does not cover

*Not measured and it matters.* **One image, one product, one instant, against a 12,000-column
average.** It does not say whether 3.50x is stable through the session, whether the ratio is larger
at the RTH open, or whether the S&P and the Nasdaq sit anywhere near it. The window is also the same
overnight ETH window §64.2 already flagged as the narrow part of that measurement: four and a half
hours before the open.

**ES and NQ still owe their geometry**, and each needs the same ungraceful stop on its own container.
`BOOK_RESEED_ENABLED` is `"false"` on both, so NQ's arrives as a by-product of C3 step 13's control
and ES's needs a run of its own. Until they land, the sizing table above is GC's number applied to
three products, which is what §64's was too.

**The 3.50x is not a correction factor.** It is one measurement of the gap between two instruments on
one product, and nothing here says that gap is multiplicative or that it holds anywhere else.
Anything needing the seeded density on ES or NQ has to seed ES or NQ.

**What the 1000.0 and 6000.0 extremes ARE has not been checked, and it is worth saying which
conclusions that touches.** The log line reports what the reconstructed book holds after the image,
and those are its `min_price` and `max_price`. Whether the far entries are genuine deep limit orders
or something the snapshot pads the book with is not established here, and there is no cheap probe
for it: the book lives inside the running process, the heatmap store is off, and `mbp_snapshots`
carries single-level deltas rather than the image. **Every consequence in §72.3 survives either
way**, because each one is driven by a count the store will actually see. The in-band 673 is
unaffected by what sits outside the band at all, so the sizing table, the TOAST crossing, and the
A-D15 crossover are untouched; and `dropped` counts whatever the book holds, real or not, so its
expected reading of about 637 is right regardless. **What would change is the interpretation in
§72.2**, where a padded book would mean the 48.6% overstates how much genuine resting depth a
passive consumer misses. Settling it needs one dump of the far entries with their sizes, which is
cheap to add to the next seeded run on ES or NQ.

## 73. Seeding NQ: the in-band density generalises to within 5%, the out-of-band share does not (2026-08-24)

§72.4 named three things it could not cover and put the sharpest first: *"ES and NQ still owe their
geometry."* This section is step 14's harvest of NQ's, taken on the ungraceful-stop path as arm 2 of
C3 step 13's control. **It is the first chance to ask whether §72's numbers were GC's or the
market's, and the answer is one of each.**

### 73.1 What produced the image

`booksmart-booksmart-nq-1` was killed with `docker kill` at 2026-08-24 08:12:37.100Z and restarted
explicitly 549 ms later. The run is informative rather than merely completed, and two readings say
so rather than one: **zero market-data `reason=connection_lost` in the window**, so no reconnect
cycle contaminates it, and **zero `action=unsubscribe` after t0**, so the stop really did send no
unsubscribe and the bridge's dedup was in play. The reconstructed book sat at **196 levels** from
tick accumulation alone. The lever published, and the image arrived **1.137 s** after the request,
against GC's 1.390 s.

*Measured*, one run, from the `booksmart-booksmart-nq-1` log. The line is
`book.reseed_seeded: NQU6:CME elapsed_s=1.137 bid_levels=1222 ask_levels=994 min_price=500.0
max_price=295370.0 near_mid_levels=642` at 08:13:11.823503Z.

**The control that makes the 196 mean something is move 1, on the same container three days
earlier.** A graceful boot logged `book.reseed_skipped_seeded: NQU6:CME level_count=2008`, which is
the lever evaluating and correctly standing down. So 196 against 2008 is the measurement, and
neither number carries it alone: an ungraceful stop leaves the book at about a tenth of what a
graceful one preserves, and the lever refills it.

### 73.2 The geometry, against §64's passive figures for NQ and against §72's GC image

NQ traded **29,164.50 to 29,188.25** over the six minutes around the image across **457** live
prints (`public.trades`, `ts` between 08:10 and 08:16Z). At `tick_size=0.25` the D7 band is 512
ticks either side of the mid, so roughly **29,048 to 29,304**.

| | §64 passive, NQ | §73 seeded, NQ | ratio | §72 seeded, GC |
|---|---:|---:|---:|---:|
| in-band levels | 203.0 | **642** | **3.16x** | 673 |
| out-of-band share | 1.605% | **71.0%** | **44.3x** | 48.6% |
| total resting levels | not measurable | **2,216** (1,222 bid, 994 ask) | | 1,310 |
| price span | not measurable | **500.0 to 295,370.0** | | 1000.0 to 6000.0 |

**One of §72's two headline numbers generalises and the other does not, and the split is the
finding.** The passive undercount is close to the same on both products, 3.16x against 3.50x, so
§64's method-bias is a property of passive reconstruction rather than of gold. The **far book is
per-product**: NQ's image carries 2,216 resting levels against GC's 1,310, and 71.0% of them fall
outside the band where GC puts 48.6%.

### 73.3 What this moves

**§72.4's closing caveat is answered in the direction that keeps the sizing table.** It said the
table was "GC's number applied to three products". At N = 642 against N = 673 the products differ by
**4.6%**, so applying GC's row to NQ was never far wrong. The row is added rather than the table
being rebuilt:

| N | bytes/column | MB/day/product | GiB/day, 3 products | GiB at 3 days | GiB at 7 days |
|---:|---:|---:|---:|---:|---:|
| 203 (§64, passive) | 948 | 109.10 | 0.3048 | 0.915 | 2.134 |
| **642 (§73, NQ seeded)** | **2,704** | **311.20** | **0.8695** | **2.608** | **6.086** |
| 673 (§72, GC seeded) | 2,828 | 325.47 | 0.9093 | 2.728 | 6.365 |
| 1,024 (non-crossed bound) | 4,232 | 487.05 | 1.3608 | 4.082 | 9.525 |

N is *measured*; every other cell is arithmetic on it at `136 + 4N` bytes and 115,087.5 columns per
product per day.

**Both crossovers §72.3 identified stay on the same side.** N = 642 is above the roughly N = 480
TOAST crossing and above the exact N = 502 where A-D15's byte cap overtakes the column cap, so
neither conclusion is sensitive to which of the two seeded measurements you use. That is worth
stating because §72 could not know it: with one measurement, a crossover falling between the passive
and seeded numbers is a coin toss on which side the truth lands.

**The `dropped` counter's expected reading is product-dependent and NQ's is the larger.** GC's is
about 637 per column; NQ's is **1,574**. Still two orders of magnitude below the u16 ceiling, so the
codec is unaffected, but a fixed alert threshold calibrated on GC would read a healthy NQ column as
broken. **This is the reading that most argues against a single constant across products.**

### 73.4 What this does not cover, and one new question

**ES still owes its image, and it owes it as a rollout step rather than as a restart.**
`docker-compose.yml` reads `BOOK_RESEED_ENABLED: "false"` on the ES service by design, since step 13
keeps a second product off as the control. Killing ES today would log an empty book and no
`book.reseed_*` line at all, so it would cost live tape and return nothing.

⚠️ **NEW, and it is §72.4's open question arriving with a much sharper edge on this product.** GC's
extremes, 1000.0 and 6000.0 around a price near 4,640, are wide but readable as genuine deep limit
orders at round numbers. NQ's are not symmetric in that way: **500.0 is 1.7% of the traded price and
295,370.0 is 10.1 times it.** Two observations follow, each of them *inference* rather than
measurement. First, the
low end keeps the round-number character that made GC's readable, and 500.0 is exactly the kind of
price a resting far order sits at. Second, **295,370.0 divided by ten is 29,537.0, which is 1.2%
above the session high**, so a single decimal-scaling slip on one entry would reproduce the observed
maximum almost exactly. If that is what it is, the two ends have *different* explanations and a
single probe aimed at "is the span real" answers neither cleanly.

🔑 **What it touches, and what it does not.** Everything in §73.3 is driven by counts the store will
actually see, so the sizing row, both crossovers and the `dropped` expectation hold either way, and
so does the 642. What moves is the 71.0%, which becomes an **upper bound** on how much genuine
resting depth a passive view misses if any far entry is an artifact. Tracked as **DE-19** in
`docs/work-inventory.md`. §72.4 already named the settling probe and it is unchanged: one dump of
the far entries with their sizes, added to the next seeded run.

---

## 74. The 24-hour harvest: §72's model holds to 1%, and the compression it omits pays back the headroom it took (2026-08-25)

Row 9b of `tasks/book-persistence-plan.md` asked for a 24-hour size and a compression ratio, and
§72.3 named the second of those as the thing that decides "how much headroom the 8 GiB ceiling
actually buys". Both are now *measured*, on GC, from the store that row 9a turned on at
2026-08-24 10:22:48Z.

**The window and its controls.** Exactly 2026-08-24 12:00:00Z to 2026-08-25 12:00:00Z, chosen to
start after the row 9a recreate settled and to close before anything else touched the stack. Two
controls make it one vintage rather than a straddle, which §72's own plan warned would "measure
neither": `git log` over `src/booksmart/heatmap` and `src/booksmart/indicators/liquidity` since the
prior image build returns **empty**, so the frame encoder did not change under the sample; and the
GC container ran unrecreated for the whole window, the next recreate landing at 2026-08-25
18:13:40Z, six hours after the window closed. Sizes are read through `hypertable_size()`, never
`pg_total_relation_size()`, which undercounts a hypertable by about 38x.

### 74.1 The model is confirmed on both terms it predicts

| Quantity | §72 predicts | Measured | Agreement |
|---|---:|---:|---:|
| columns per product per day | 115,087.5 | 114,688 | **99.65%** |
| stored bytes per column, at the N actually seen | 2,642.8 | 2,620.9 | **99.17%** |

The column count is the stronger of the two, because 115,087.5 is not a fitted number: it is
`86,400 + 21,600 + 5,400 + 1,350 + 337.5`, the exact five-tier cascade at 1, 4, 16, 64, and 256
seconds. Measuring 99.65% of it confirms the ladder is running at its designed cadence on all five
tiers at once, which no earlier row had shown on live data.

The byte figure is quoted against the N actually observed rather than against §72's 673. Tier-0
`level_count` averaged **626.7** over the window, 6.9% under the seeded 673, so `136 + 4N` predicts
2,642.8 rather than 2,828. Against that, the codec is accurate to within 1%. *The 673 itself is not
refuted*: it was a seeded-run maximum and this is a 24-hour mean over every book state including the
thin ones.

### 74.2 There are two compression mechanisms here, one of them does nothing, and §72's table
counts neither

This is the finding worth carrying, because the two are easy to conflate and they differ by more
than a factor of four.

**Per-row TOAST compression achieves nothing.** `avg(octet_length(frame))` divided by
`avg(pg_column_size(frame))` is **0.999** on every one of the five tiers. §72.3 correctly predicted
the TOAST *threshold* would be crossed at N = 673, and it is, but crossing it buys no bytes: the
packed `bytea` is already dense, so there is no redundancy inside a single frame for a per-row codec
to find.

**TimescaleDB columnar compression achieves 4.43x**, read from `chunk_compression_stats` rather than
inferred from chunk sizes:

| chunk | before | after | ratio |
|---|---:|---:|---:|
| `_hyper_32_745_chunk` | 21 MB | 4,888 kB | 4.39 |
| `_hyper_32_746_chunk` | 78 MB | 22 MB | 3.50 |
| `_hyper_32_747_chunk` | 77 MB | 13 MB | 6.16 |
| **aggregate** | **176 MB** | **39.8 MB** | **4.43** |

*Mechanism.* The reason one works and the other does not is that the redundancy is **across** rows,
not inside them. Consecutive order-book frames a second apart are nearly the same book, so a
columnar codec that stores one column of the table contiguously sees long runs of near-identical
bytes, while a per-row codec sees a single dense frame with nothing to exploit. Any future estimate
that reasons from "the bytea is compressed" without saying which mechanism is meant will be wrong by
about 4.4x in whichever direction it guessed.

⚠️ **The 3.50 to 6.16 spread between two adjacent full chunks is not explained and it matters**, since
a 76% swing sets how conservative the ceiling arithmetic has to be. The obvious candidate is book
activity, a quiet overnight chunk compressing better than an RTH one, and chunk interval here is
about 6 hours so each chunk does sit in a different part of the session. That is *not measured*:
three chunks is not enough to separate activity from chunk boundary effects, and the honest reading
is that the ratio is somewhere near 4 and varies by session phase.

### 74.3 A-D21's headroom, in the units the ceiling is actually stated in

§72.3 flagged that its own table could not answer this, "since the ceiling is compared against
compressed bytes on disk while the table above is uncompressed". Both sides are now on disk and
compressed.

On-disk cost is **3,114 bytes per row uncompressed**, which is 1.19x the 2,621-byte payload once
page and index overhead are counted, falling to **704 bytes per row** compressed. Retention is
enforced rather than assumed: the policy on this hypertable is `drop_after: 7 days`, with
`compress_after: 12:00:00` running every 3 hours, so between 12 and 15 hours sits uncompressed at
any time and the rest is compressed.

| | uncompressed | measured steady state |
|---|---:|---:|
| MiB per day per product | 341.8 | 77.2 |
| 7 days, 1 product | 2.34 GiB | **about 0.69 GiB** |
| 7 days, 3 products | **6.365 GiB (§72)** | **about 2.0 GiB** |
| against the 8 GiB ceiling | 80% occupied | **about 25% occupied** |

**So the headroom §72 watched fall is restored.** It reports "a factor of four before this section
and not obviously comfortable now" at 6.365 GiB; measured on disk it is **about 4x again**, in the
range 3.9x to 4.1x depending on whether the uncompressed tail is taken at 12 or 15 hours. The
ceiling is not breached and is not close to breached. Note what changed and what did not: §72's
arithmetic was right, and the reason its conclusion moved is that its table has **no compression
term at all**, which was known and stated at the time.

### 74.4 What this does not cover

**The three-product figure extrapolates GC's geometry to ES and NQ, and that is arithmetic rather
than measurement.** §73 already showed the in-band density generalises to NQ within 5% while the
out-of-band share does not, and NQ's `dropped` runs at 1,574 against GC's 637. The store is enabled
on GC alone, so the honest statement is one product measured and two assumed similar. Row 9b's other
half, turning the store on for ES and NQ, is exactly the step that closes this, and it is
recommended and unapplied for the reason recorded in **D410**.
✅ **CLOSED 2026-08-26 by §75, and the assumption was optimistic rather than wrong.** The store is
now on for all three products and the extrapolation was tested against measurement: the column
**rate** generalises exactly, at 803 / 803 / 801 per ten minutes, but the column **size** does not,
ES running **+28.3%** on GC's payload and NQ **-6.8%**. That moves the 7-day three-product steady
state from about 2.0 GiB to **about 2.3 GiB**, leaving about 3.5x headroom rather than about 4x. The
conclusion of §74.3 is unchanged and its number is 15% light. Read §75 rather than this paragraph.

**The compression ratio is a three-chunk sample from one product over 33.5 hours**, taken in the
first two days of the table's life. A ratio measured before the table has ever reached its 7-day
retention horizon is a ratio on a young table.

🔑 **A false lead, cleared, so it is not re-derived.** A `db.pgdata_growth_gb_per_day` WARNING was
firing during the harvest at 6.30 GB/day, which reads as a storage problem arriving exactly when a
new store was turned on. It is **not** this table. `heatmap_columns` is 319 MB of a 14 GB database,
2.3%, and it is the only hypertable of the twelve with a 7-day retention. The growth is
`bbo_quotes`, at 7,942 MB and 57% of the volume, which holds 48 days against a 90-day retention and
so has not yet reached its plateau. The metric itself is a short-window derivative and reads 0.00 at
some point in every hour while peaking at 26, so its instantaneous value should not be quoted as a
rate; the two-day average of `pgdata_bytes` moved 11.17 GB to 14 GB over the same period, which is
the figure to reason from. Whether that alert is calibrated to fire on anything actionable is a
separate question from this section's, and is tracked as **DE-32** in `docs/work-inventory.md`.

## 75. All three products measured: the extrapolation held, and it was optimistic by about 15% (2026-08-26)

§74.4 named its own open item precisely: "the three-product figure extrapolates GC's geometry to ES
and NQ, and that is arithmetic rather than measurement", and it named the step that would close it,
"row 9b's other half, turning the store on for ES and NQ". That half is now done and deployed, so
this section is that measurement. **The headline is that §74.3's conclusion survives and its number
moves**: 7-day steady state goes from the extrapolated **about 2.0 GiB** to a measured **about 2.3
GiB**, which is about **29% of the 8 GiB ceiling** rather than about 25%, leaving **about 3.5x**
headroom rather than about 4x.

### 75.1 The column RATE generalises exactly, because it is a property of the clock

`ESU6` 803, `GCZ6` 803, `NQU6` 801 columns per ten minutes. That is one column per 750 ms on all
three, which is the configured cadence, and the agreement is not evidence about the products: the
sampler is timer-driven and emits whether or not the book changed, so the count is a function of the
clock alone. It is worth stating only because it is the half of §72's model that could have been
wrong and is not, and because it isolates the remaining question to bytes per column.

### 75.2 The column SIZE does not generalise, and ES is the one that matters

Measured directly with `pg_column_size` over a 30-minute window rather than inferred from chunk
totals, which is what makes it per-product at all:

| | `ESU6` | `GCZ6` | `NQU6` |
|---|---:|---:|---:|
| mean payload bytes | **3,670.9** | 2,861.2 | 2,666.2 |
| standard deviation | 579.8 | 424.2 | 348.4 |
| maximum | 3,844 | 3,512 | 3,500 |
| against GC | **+28.3%** | 1.00 | -6.8% |

**ES carries a materially heavier book than gold and NQ carries a slightly lighter one.** §73 had
already found that in-band density generalises to NQ within 5% while the out-of-band share does not,
so the direction is not a surprise; the size of it is. ES is also the widest in dispersion, and its
mean sits within 5% of its own maximum, which says the ES column is close to saturated most of the
time rather than occasionally spiking.

⚠️ **One column of that query is NOT comparable across products and should not be read as one.** The
row counts in the same 30-minute window were ES 2,347, GC 1,450 and NQ 2,332, which looks like GC
producing a third fewer columns. It is not: that window straddles **D419**'s fix, which reached GC at
06:25:23Z, and GC's earlier rows are stamped in the past and fall outside the window. The ten-minute
counts in §75.1, taken wholly after the fix, are the comparable ones and they agree to two rows.

### 75.3 A-D21's headroom, re-stated on three measured products

Applying §74.3's measured 1.19x page-and-index overhead to each product's own payload gives on-disk
uncompressed costs of ES 4,368, GC 3,405 and NQ 3,173 bytes per row, a three-product mean of
**3,649** against the **3,405** §74.3 extrapolated from gold alone. That is the whole of the 15%:
**the model was not wrong about gold, it was wrong to assume ES looked like gold.**

Compression re-measured on this table at **4.61x** (122,381 rows in 79 MB compressed against 99,126
rows in 295 MB uncompressed, so 676.9 against 3,120.6 bytes per row), which corroborates §74.2's
4.43x independently and on a larger sample.

| | §74.3, extrapolated | §75, measured |
|---|---:|---:|
| 7 days, 3 products | about 2.0 GiB | **about 2.3 GiB** |
| against the 8 GiB ceiling | about 25% occupied | **about 29% occupied** |
| headroom | about 4x | **about 3.5x** |

**The ceiling is not breached and is not close to breached**, which is §74.3's finding unchanged. The
honest summary is that turning the store on for all three products cost about 15% more disk than the
arithmetic predicted, and that the prediction was still good enough to have decided correctly.

### 75.4 What this still does not cover

**The compression ratio remains a ratio on a young table.** §74.4's caveat stands untouched: the
table's oldest row is 2026-08-24 10:23Z, so it has never reached its 7-day retention horizon and the
policy has never dropped a chunk. The steady state above is a projection from a table that has not
yet reached one.

**ES and NQ have hours of history, not days.** The store reached them at 05:32:12Z and D419's fix
reached GC at 06:25:23Z, so the per-product payload figures are a 30-minute window inside a single
session. ES's book is not the same width at 03:00 as at 15:00, and this measurement does not span a
full session, let alone a week. Treat the +28.3% as the right sign and the right order of magnitude
rather than as a constant.

# Chart drawing tools — spec

**Status:** ✅ **RULED 2026-07-27 — build to this document.**
**Date:** 2026-07-27, amended same day for the rulings · **Author:** implementation session
**Why this exists:** the D80 audit found drawing tools were never in any plan — every occurrence is a
bare line (`bug-register-2026-07-24.md:900`, the Phase 7 list, `work-inventory.md:1066`). Five
questions were undecided and the item could not be started until they were ruled. The operator ruled
the process: *"I draft the spec, you rule."* Each section states a ruling and the evidence for it.

**The operator's rulings (§7) amended two sections** — `§3` now **interpolates** between bar centres
instead of snapping to them, and `§4` moves drawings to a **dedicated `drawings.v1` settings key** with
a **150/product** cap instead of sharing `ui.v1` at 60. Both sections below are rewritten to match;
§7 records what was ruled.

---

## 0 · Scope

Three tools, per `bug-register-2026-07-24.md:900` ("horizontal / vertical / trend lines"):

| Tool | Anchors | Spans |
|---|---|---|
| **Horizontal line** | one price | full pane width |
| **Vertical line** | one time | full pane height |
| **Trend line** | two (time, price) points | between its anchors |

**Explicitly NOT in v1:** fibs, rectangles, channels, text labels, measure/ruler, multi-select,
grouping, copy-paste, undo history. Each is its own interaction model; none is asked for anywhere.

---

## 1 · Hit-testing and selection

⚖️ **RULING: hit-test in SCREEN space, 6 px tolerance, reusing the geometry the draw pass just
produced. Topmost-first, first hit wins. Single selection only.**

**Screen space, not data space.** A data-space tolerance means a different thing at every zoom and on
every product — GC ticks 0.1, ES/NQ 0.25, so "within 0.5 points" is a fat target on one chart and an
unhittable one on another, and on 1D vs 1M the same tolerance differs by three orders of magnitude in
pixels. The operator aims a cursor, which is a pixel device.

**No second projection.** The layer already computes each visible drawing's screen segment in order to
stroke it. It caches that (`{id, x1, y1, x2, y2}`) at the end of each draw and hit-tests against the
cache — point-to-segment distance, which is ~8 lines. Hit-testing therefore cannot disagree with what
is painted, because it *is* what was painted.

**Single selection.** Multi-select implies marquee, group move, and group delete — three interactions
nothing has asked for. One selected object at a time; clicking empty pane clears it.

---

## 2 · Drag handles

⚖️ **RULING: handles appear only on the SELECTED object. Trend = 2 endpoint handles + body drag;
horizontal = drag in y only; vertical = drag in x only. Endpoint hit beats body hit. No rotation, no
midpoint handle.**

Always-on handles across a dozen drawings is visual noise on a chart that already carries level
lines, gutter chips, pins and session shading. Selection is the disclosure.

Handle radius 8 px vs the 6 px body tolerance, and **endpoint tested first**, so a grab near an end
always resizes rather than translating — the failure everyone hits otherwise is dragging the whole
line when they meant to move one end.

Horizontal and vertical lines have no endpoints (they span the pane), so they get **one** degree of
freedom each and the whole line is the handle. A horizontal line cannot be dragged sideways: there is
nothing sideways about it, and allowing it would silently turn it into a trend line.

---

## 3 · Anchoring — price/time vs pixel  *(the decisive one)*

⚖️ **RULING: anchors are `(time_epoch_s, price)` in DATA space. Never pixels. Never bar index.**

Three independent reasons, each read off the engine:

1. **The y range is recomputed every single draw** from the visible slice —
   `computeYRange(vb)`, `ChartEngine.ts:753`, candles-fit per the 2026-07-18 operator order. A pixel
   y-anchor therefore slides vertically on every pan and on every new bar. The drawing would not stay
   on the price it was drawn at, which is the only thing a drawing is for.
2. **x is INDEX-based and the index space gets re-based.** `i2x(i) = ((i+0.5)/slots)·(W−gut)`, and a
   scroll-back history prepend shifts every index. The engine *already* has to re-anchor an in-flight
   drag's `dragStartOff` by the prepend delta for exactly this reason (`ChartEngine.ts:212`). A
   bar-index anchor would teleport on every older-history page.
3. **A timeframe change re-buckets the buffer** (`aggregateBars`, `aggregate.ts:88`), so index 10 on
   5M is a different instant from index 10 on 15M. A time anchor survives the switch; an index anchor
   silently moves the line.

**Projection at draw time** — price → `dc.px2y(price)`, which already exists. Time needs a **new
helper**, per the ruling below.

⚖️ **RULING (amended — operator ruled 2C): time→x INTERPOLATES between bar centres. Do not reuse
`visibleIndexForTs` for drawings.**

The draft accepted the snap and justified it with a *time* framing — "invisible on 1M, ±half-day on
1D". **That framing was wrong and it inverted the decision.** The error is a function of pixels, not
of calendar span:

> `i2x(i) = ((i+0.5)/slots)·(W−gut)`, so adjacent bar centres are `(W−gut)/slots` apart and the worst
> snap error is **half a slot**, `(W−gut)/(2·slots)`. At a typical ~150 slots across ~1100 px that is a
> **7.3 px step and a ±3.7 px error — the same on 1M as on 1D.** There is no timeframe at which it
> becomes invisible.

±3.7 px is **more than half the 6 px hit tolerance of §1**. So the snap is not merely cosmetic: an
endpoint lands measurably away from where the pointer released, and the object you then try to grab has
moved relative to where you last saw your own cursor. Snapping is the wrong default for a *freehand*
tool — it is right for marks that describe a bar (pins, prints) and wrong for marks the operator places
by eye.

**Mechanism.** A `tsToFracIndex(vb, ts): number` beside `visibleIndexForTs`, returning a **fractional**
index: find the containing bar `i`, then `i + (ts − t_i) / (t_{i+1} − t_i)`. `i2x` is pure arithmetic
and accepts the float unchanged. Past the last bar, fall back to the timeframe's nominal bar duration
for the denominator. **`visibleIndexForTs` is left byte-unchanged** — pins keep snapping, which is
correct for them; this is a second rule for a second purpose, not a replacement.

**Out-of-range must return a fractional index, not −1.** `visibleIndexForTs` returns −1 off-screen,
which is how pins correctly vanish. Drawings must clip instead (see below), so the helper returns the
extrapolated fractional index and the layer clips against the pane rect.

**Off-screen anchors CLIP, they do not cull.** A trend line with one endpoint panned off screen must
still draw across the pane. This is deliberately different from pins, which are point marks and
correctly vanish (`visibleIndexForTs` returns −1). A drawing that disappears when you pan is
indistinguishable from a drawing you lost.

---

## 4 · Persistence scope

⚖️ **RULING (amended — operator ruled 3C + 4B): PER PRODUCT, NOT per timeframe. A `bs.drawings.v1`
persist slice mirrored into its OWN server key `drawings.v1` — NOT folded into `ui.v1`. Hard cap
**150** drawings per product, enforced client-side, refuse-and-toast at the cap — never silently
evict.**

**Per product** — a price level on GC is meaningless on NQ. Same reasoning that made
`eventFilters.minSize`, `largeTradesGear.minPrintSize` and `cobGear.minBlockSize` per-product.

**Not per timeframe** — a support line drawn on 15M is the same line on 1H. The operator drew a
*level*, not a 15M level. Timeframe-scoping would hide their work on a TF switch, which reads as data
loss, and it is the reason anchoring is time-based in §3.

**Server sync** — every other setting follows the operator across machines via `SettingsSync`
(D17), and drawings are the thing they would most miss. Shape copies `bs.eventFilters.v1` (D82), the
most recent precedent: `persist` middleware for localStorage, a `coerceDrawings` pass so a malformed
server blob cannot reach the canvas — per ENTRY, since one junk drawing must not cost the operator
the other 149.

**Its own server key, not `ui.v1`.** `set_settings` writes whatever keys it is handed —
`session.merge(UserSettingModel(key=str(key), …))`, `history_api.py:1520`, no whitelist — and
`get_settings` takes an arbitrary `keys` list. **So `drawings.v1` needs zero backend change.** The
reason to separate it is blast radius: drawings are the only setting that grows without bound with
use, and a single blob means the thing that can overflow shares a byte budget with every preference
the operator has ever set.

⚠️ **The separation only works if it is a SEPARATE RPC CALL.** `set_settings` size-checks **all**
values before writing **any** of them:

```python
for value in entries.values():
    if len(json.dumps(value).encode("utf-8")) > _SETTINGS_VALUE_MAX_BYTES:
        raise BadRequestError("value_too_large")
```

Batching `{ui.v1: …, drawings.v1: …}` into one `entries` map therefore gives **storage isolation but
not failure isolation** — one over-cap drawings blob aborts the write of `ui.v1` too, which is
precisely the coupling the dedicated key exists to break. `SettingsSync.push()` must issue **two
independent `set_settings` calls**, each with its own `.catch()`, so a rejected drawings push cannot
take the preferences push down with it.

**The cap is arithmetic, not a guess.** The API rejects any single settings value over
**65,536 bytes** (`_SETTINGS_VALUE_MAX_BYTES`, `history_api.py:107`). A drawing serialises to roughly
110 bytes (`{"id":…,"t":"trend","a":{"ts":…,"px":…},"b":{…},"c":"acc"}`), so **150 per product ×
3 products ≈ 49.5 KB** — 76% of the budget, and now the *only* occupant of it since `ui.v1` (measured
3,422 bytes on the live DB, 2026-07-27) has moved out. That margin is real but it is not generous: if
the cap is ever raised past ~180/product, split the key per product (`drawings.v1.GC`, `.ES`, `.NQ`),
which buys each its own 64 KiB. Not done now — three keys is three round-trips for a limit nothing is
near.

⚠️ **The failure mode the cap exists to prevent.** `set_settings` raises
`BadRequestError("value_too_large")`, and `SettingsSync.push()` swallows every rejection in a bare
`.catch()` (`settingsSync.ts:204`) so the operator can keep working offline. An over-cap blob
therefore stops syncing **silently and permanently** — local drawings keep working, the other machine
quietly diverges, and nothing ever says so. The cap must be client-side for that reason alone.

**At the cap: refuse the new drawing and toast.** Evicting the oldest would delete work the operator
did by hand, to make room for work they are doing by hand. Refusing is annoying; deleting is worse.

---

## 5 · Living inside the D22 single-draw-pass seam

⚖️ **RULING: ONE registered `Overlay` for paint + ONE explicit pointer-arbitration hook on the
engine. No second canvas. No bare `addEventListener` on the canvas element.**

The forbidden thing is already written down (`ChartEngine.ts:16` — "a second synced canvas is
FORBIDDEN — v1 hybrid bug class") and the paint half is easy: `registerOverlay({draw})` puts the
drawings in the same post-price pass as pins (`ChartEngine.ts:921`), and `engine.invalidate()` rides
the existing rAF coalescer, so a live drag redraws at frame rate at no extra cost.

**The interaction half is the real seam, and it needs an engine change.** The engine already owns
`pointerdown/move/up` on the canvas for drag-to-pan, claims `e.button === 0`, and calls
`setPointerCapture` (`ChartEngine.ts:481-541`). A drawing layer that adds its own listeners would
*race* it: both claim the same primary-button press, and whichever captures the pointer starves the
other. Adding a listener is the obvious move and it is the wrong one.

Instead: a single optional **`PointerClient`** the engine consults **before** it starts a pan.

```ts
interface PointerClient {
  /** true = "I own this press" → the engine does NOT pan and routes move/up here. */
  onPointerDown(e: PointerEvent, dc: HitContext): boolean;
  onPointerMove(e: PointerEvent, dc: HitContext): void;
  onPointerUp(e: PointerEvent): void;
  onHoverMove?(e: PointerEvent, dc: HitContext): void; // cursor affordance only
}
```

Pan runs exactly when the client declines, so **drag-to-pan is unchanged whenever no tool is armed
and nothing is selected** — the default experience does not regress. ~30 lines in the engine, and it
is the *only* engine change.

**`DrawContext` gains the two inverses.** The layer cannot compute them: `hi`/`lo`/`padT`/`padB`/
`slots`/`GUT` live in the engine. Only the forward maps were exposed.

`y2px(y)` is a pure **extraction** — the crosshair price chip computed the identical expression inline
(`ChartEngine.ts:964`) and now calls the one copy.

⚠️ `x2i(px)` is **new arithmetic, not a dedup — the draft was wrong to imply otherwise.** The
crosshair's index at `:443` looks like the same inverse but answers a different question: it floors
`(x/plotW)·slots` to find *which slot contains x*, whereas `i2x(i) = ((i+0.5)/slots)·plotW` inverts to
`(x/plotW)·slots − 0.5`. **Half a slot apart.** Merging them would have moved the crosshair onto the
neighbouring bar across half of every slot. So `x2i` is its own function, returns a **fractional**
index (rounding it would re-snap a placed anchor, the error §3 exists to remove), and
`handleMouseMove` is left alone.

**Tool mode is TRANSIENT.** `CursorMode = 'cross' | 'pointer'` is *persisted* in
`chartSettings` (`store/chartSettings.ts:12`); adding `'draw'` there would boot the terminal into draw
mode days later. The armed tool is local toolbar state, and it **auto-clears after one placement** —
one drag places one line, then the cursor returns to the previous mode.

---

## 6 · Build order

| # | Step | Verify | Shipped |
|---|---|---|---|
| 1 | `store/drawings.ts` + coercion + 150-cap; second `settingsSync` key `drawings.v1` pushed in its **own** `set_settings` call | unit: cap refuses at 150, malformed blob → defaults, per-product isolation; **a rejected drawings push leaves `ui.v1` synced** | `c6a3392` |
| 2 | `DrawContext.y2px`/`x2i` extracted; crosshair rewired to them | existing engine tests stay green (pure refactor) | `53ae947` |
| 3 | `tsToFracIndex(vb, ts)` + `i2x` accepting a float; `visibleIndexForTs` untouched | unit: a ts exactly on a bar open → integer index matching `visibleIndexForTs`; a ts mid-bar → fractional; past the last bar → extrapolates on nominal duration, never −1 | `1705954` |
| 4 | `PointerClient` hook in `ChartEngine` | unit: declining client → pan unchanged; claiming client → no pan, move/up routed | `c6db1d5` |
| 5 | `overlays/drawings.ts` — paint + screen-geometry cache | unit: clip-not-cull, TF change keeps a line on its price/time | `7512c52` |
| 6 | Interaction: place → select → drag → delete (`Del`/`Backspace`) | RTL: place, reselect after a pan, endpoint-beats-body | `7c2e293` |
| 7 | Toolbar segment (3 tools + clear-all) | render test | this commit |

**Two things the build added that the spec did not name**, both recorded here so the
document stays the whole story:

- **`fracIndexToTs`** — the inverse of §3's helper. The drag path has no alternative: `x2i`
  gives a fractional index, an anchor is stored in data space, so a move must land back on a
  *time*. It extrapolates past both ends the same way the forward map does, so dragging an
  endpoint off-window is a real move rather than a silent clamp onto the edge bar.
- **Escape disarms, and a press under 3 px places nothing.** §5 ruled the tool transient and
  auto-clearing but named no way out of an armed tool that hasn't been used, and a click with
  no drag would otherwise leave a zero-length trend line that is invisible and ungrabbable.

Gates as usual: `npx vitest run`, `npx tsc -b --force` (the solution-file trap — plain `--noEmit`
typechecks nothing), eslint against the 16 pre-existing, `npm run build` = the deploy.

---

## 7 · Rulings — operator, 2026-07-27

| # | Question | Ruled |
|---|---|---|
| 1 | **§0 scope** — three tools, or fewer/more? | **Three as specified** — horizontal line, vertical line, trend line. |
| 2 | **§3 anchoring** — accept the bar-centre snap, or interpolate? | **Interpolate.** The snap error is ±3.7 px *at every timeframe*, more than half the 6 px hit tolerance. §3 rewritten. |
| 3 | **§4 server sync** — fold into `ui.v1`, or a dedicated key? | **Dedicated `drawings.v1`.** Needs no backend change; needs a **separate `set_settings` call** to actually isolate failure. §4 rewritten. |
| 4 | **§4 cap** — 60/product, or another number? | **150/product**, refuse-and-toast, never evict. ≈49.5 KB of the 65,536-byte budget. |
| 5 | **§5 seam** — is the `PointerClient` engine hook acceptable? | **Accepted.** The alternative is the forbidden second canvas. |

Build to this document.

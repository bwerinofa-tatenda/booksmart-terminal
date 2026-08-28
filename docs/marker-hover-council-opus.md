# MH9 council - OPUS leg

Subject: the chart marker hover-card sprint, `b060899d..087235a7`, restricted to
`frontend/src/features/chart` (plus `store/chartSettings.ts` and
`store/overlaySettings.ts`, which the same range touches). The request is
`docs/work-inventory.md:2348-2704`, decision **D453**.

```
STATUS: complete
LAST UPDATED: leg finished - defects, trace-to-request, test quality and verdict
              all written; refutation pass done and the cull stated.
LEGS: opus: blind review COMPLETE (this file). codex: run by the caller
      concurrently on the same brief; not dispatched from here, not read here,
      and NOT consolidated here. This file is ONE leg, not the council verdict.
CONFIRMED: O1-O6 (defects), O7 (nit), T1-T4 (test quality), R1-R2 + four
           observations (trace-to-request)
OUTSTANDING: nothing for this leg. Consolidation with the Codex leg is the
             caller's step.
```

**VERDICT: NEEDS-FIXES.** Two blockers, **O1** and **O2**. Neither of the two
constraints the brief named as automatic blockers is violated: the D22
single-post-price-draw-pass seam holds (no second canvas anywhere in the range,
every producer draws inside the one pass and pushes into the per-frame indexes),
and the perf gate at `ChartToolbar.tsx:9-11` holds (`useMarkerInfo.ts` writes the
card through `writeMarkerCard` and `style` only, holds no React state, and
`ChartPage.tsx:57` mounts it beside the host rather than through a render). The
two blockers are user-visible correctness defects the sprint introduced.

**Cull: 24 raw candidates -> 13 verified, 11 refuted**, plus one open question I could not settle. The refuted list is at the
end with the reason for each, because three of them are the ones a reader will
form independently.

---

## Ground truth for the citations

`git diff 087235a7 -- frontend/src/features/chart` is empty **except**
`engine/types.ts`, which has gained 26 lines *after* `:377` from `dfbb193d`, an
unrelated heatmap commit by the other session on this tree. Every `types.ts`
citation below is at or under `:377`, so it resolves identically against
`087235a7` and against the working copy. Every other file is byte-identical.

## Gates I ran

| Gate | Result |
|---|---|
| `npx tsc -b` in `frontend/` | exit 0, clean |
| `npx vitest run src/features/chart src/store/chartSettings.test.ts` | 43 files, **774 passed**, 0 failed |
| `npx vitest run` (whole frontend) | 2 files / 10 tests failed, **all** in `src/features/heatmap/chart/heatRegions.test.ts` |

The 10 failures are not this sprint's. `git status` shows
`frontend/src/features/heatmap/chart/heatRegions.ts` modified in the working
tree by the other session; the file is outside the reviewed path and outside the
reviewed range. MH9's own acceptance gate (`:2699-2703`) is met.

---

# 1. Defects, most severe first

## O1 - BLOCKER - `.mkcard { display: flex }` defeats the `hidden` attribute that is the card's only hide mechanism

`chart.css:374` (`.mkcard`, the block at `:371-382`) against
`MarkerInfoCard.tsx:44`, `:59`, `:90`.

The host is hidden by the `hidden` content attribute and by nothing else:
`MarkerInfoCard` renders `<div ref={hostRef} className="mkcard" hidden … />`,
`writeMarkerCard` clears with `host.hidden = true; host.replaceChildren();` and
shows with `host.hidden = false`. `hidden` works only because the UA stylesheet
carries `[hidden] { display: none }`, and that is a **normal user-agent**
declaration. `.mkcard { display: flex }` is a **normal author** declaration.
Cascade origin outranks specificity for normal declarations, so the author rule
wins and the element is never `display: none`.

MDN states it outright on the `hidden` attribute page: *"changing the value of
the CSS `display` property on a hidden element will override the hidden state.
For instance, elements styled `display: block` will be displayed despite the
hidden attribute's presence."* `flex` is the same class of declaration as
`block`.

**Nothing re-asserts it.** `grep -rn "hidden\]" frontend/src/` returns nothing:
there is no author `[hidden]` rule and no CSS reset in the bundle
(`main.tsx:2-7` imports three fontsource sheets, `theme/tokens.css` and
`theme/base.css`, and none of them touches `[hidden]`).

**Concrete failure.** Open the chart. `MarkerInfoCard` mounts with `hidden` set,
no children, and no inline `left`/`top`. `display: flex` still applies, so the
element lays out: content box 0x0, plus `border: 1px solid var(--line)` on four
sides, so a **2x2 CSS px box** with `background: var(--bg2)` (`#14171C` on dark),
`border-radius: 4px` and `box-shadow: var(--shadow-float)`
(`0 4px 12px rgb(0 0 0 / .45)`, `tokens.css:27`). With `left`/`top` unset it takes
its static position, and its four preceding siblings inside `#chartwrap` are all
absolutely positioned and therefore out of flow (`#cv` at `chart.css:60-67`,
`#lvl-gutter` at `:71-77`, `#histpill` at `:192-198`, `#chartctl` at `:237-243`),
so its static position is the origin of `#chartwrap`'s content box - **the chart's
top-left corner** - where it renders as a small dark rounded dot with a 12px drop
shadow, on every load, before any hover.

Then hover a large trade and move away. `writeMarkerCard(host, null, null)` sets
`hidden` and empties the children but **does not reset `left`/`top` and does not
remove `data-tone`**, so the same 2x2 shadowed dot now parks wherever the last
card was placed. It repeats after every pointer leave, wheel, press, `Escape` and
product switch - that is, after every clear path MH6 lists.

**Verdict: CONFIRMED.** Mechanism traced to the cascade rule, corroborated
against MDN, and the absence of any competing author rule measured.

**Why no test catches it, and this is the second half of the finding.** I probed
jsdom 29.1.1 directly (the version this suite runs on):

```
[hidden].mkcard display = none      <- jsdom's answer
plain   .mkcard display = flex      <- the control: jsdom DID parse and apply the author rule
```

jsdom applies the UA `[hidden]` rule **over** the author rule, which is the
opposite of the cascade's origin order. The control matters: it rules out "jsdom
ignored the stylesheet" and isolates the divergence to origin precedence
specifically. So every render arm in the suite agrees with the defect, and no
jsdom-hosted test can ever disagree. See **T1**.

**Fix.** Give the element a hide rule the author origin actually carries. The
minimal one is `.mkcard[hidden] { display: none }` in `chart.css`, next to the
block it repairs. A defensive second half is to reset `left`/`top` in
`writeMarkerCard`'s clear branch so a stale position cannot survive a hide - that
also removes the exposure in **O5**.

---

## O2 - BLOCKER - the card labels every GEX ladder strike `GEX WALL`, and five of the seven are not walls

`markerCardContent.ts:76` (`LEVEL_LABEL.gex`) against `overlays/gex.ts:54-93` and
`engine/levelsOverlay.ts:144-151`.

`LEVEL_LABEL` is keyed on `LevelLine.cls` alone:

```ts
gex: { label: 'GEX WALL', accent: 'neutral' },
```

`gex.ts` pushes **three different kinds** of line under `cls: 'gex'`:

| site | what it is | `d` |
|---|---|---|
| `gex.ts:55-61` | the call wall | `CALL WALL · <signed>` |
| `gex.ts:63-69` | the put wall | `PUT WALL · <signed>` |
| `gex.ts:83-93` | the **top-5 |GEX| ladder strikes**, explicitly `!wallStrikes.has(r.strike)` | `GEX · <signed>` |

`levelsOverlay.ts:145-151` iterates `levels.gex` and calls `pushLine(l, x0, W - gut)`
for **every** member, so all seven land in the band index as `kind: 'level'`.

**Concrete failure.** GEX is on by default (`types.ts:232`,
`defaultOverlayFlags()` returns `gex: true`). A normal GC chart draws two walls at
alpha 0.8 and five ladder strikes at alpha 0.5 - the dimmer stroke is there
precisely to say "field, not wall" (`gex.ts:72-75`). Hover any of the five and the
card reads:

```
GEX WALL
@ 3450.50
GEX · +340K
```

The label asserts a wall. The line is not a wall, the drawn line already says so
by being dim, and the gutter chip already says so by printing `GEX ·` rather than
`CALL WALL ·`. The card is the only surface that gets it wrong, and it gets it
wrong on the majority of the lines it covers.

This is the same failure class MH3b was opened to fix - *"there are markers like
level reaction where each marker is not quite the same"* (`:2512-2513`) - reached
by a different route, so the sprint fixed it for reactions and shipped it for GEX.

**Verdict: CONFIRMED.** Traced end to end from the producer to the card.

**Fix.** The discriminator is already on the row and needs nothing fetched. Either
give the ladder strikes their own `LevelClass` (a `gexf`, mirroring how `zg` is
separated from `gex`), or - smaller and local to the card - derive the label from
`l.d`'s own prefix, which is what the gutter chip already renders. Either way
`accent` stays neutral.

---

## O3 - MAJOR - nothing takes the card down on a resize or a view change, and the stale card can leave the plot rect entirely

`ChartEngine.ts:242` (`this.ro = new ResizeObserver(() => this.scheduler.flush())`)
and `ChartController.ts:708` (`if (n > prevN) this.engine.setView(followLive(…))`),
against MH6 at `:2662`: *"Never overlaps the price gutter or the time axis. Clamp
to the plot rect."*

Every clear site in the engine is pointer- or state-driven: `mouseleave`
(`:218-225`), pointer-down claim and pan (`:806`, `:820`), wheel (`:887`), the
toggle (`:311`), and `clearMarkerCard` for the product switch (`:738`). A **geometry**
change is not among them. The `ResizeObserver` only flushes a draw; `setView` and
`applyLiveView` only invalidate. The card holds its absolute `left`/`top` and its
content, and `markerShown` stays true, so nothing re-resolves until the pointer
moves again - which it need not, because the trader is holding still to read the
card.

**Concrete failure, the everyday one.** 1-minute chart, live. Trader hovers a
large-trade bubble at 10:28:33; the card appears anchored to it. At 10:29:00 the
new bar closes, `followLive` shifts the view by one bar, and every mark moves left
by one bar width. The card does not move. It now points at empty canvas, and its
own top-left may sit over a different mark. Small displacement, but it happens
every bar.

**Concrete failure, the expensive one.** Chart pane 1600 px wide, plot about 1490
after the 110 px label band. Trader hovers a mark near the right edge; the card is
placed and clamped, say `left: 1320px`. The window is narrowed to 900 px - or the
intel rail expands, or devtools opens, or a sibling panel changes height, none of
which involve the pointer. `plotRect().w` drops to about 790. The card is still at
`left: 1320px`. **`#chartwrap` has no `overflow: hidden`** (`chart.css:55-59` is
`flex: 1; position: relative; min-height: 0`), so with `z-index: 5` the card now
paints outside the chart pane altogether, over whatever is beside it. That is a
direct violation of the clamp-to-the-plot-rect rule, arrived at by the geometry
moving rather than by the placement being wrong.

**Verdict: CONFIRMED.** Traced: the observer's callback is `scheduler.flush()` and
nothing else, and `clearMarkerInfo` has exactly the six call sites listed above.

**Fix.** `clearMarkerInfo()` from the `ResizeObserver` callback, before the flush.
The card is a hover artifact and the pointer is by definition not moving during a
resize, so clearing is the honest answer rather than repositioning. The live-bar
case is the same one line if the clear is put in `setView`/`applyLiveView`; if that
is judged too aggressive, `#chartwrap { overflow: hidden }` at least contains the
worst case. Note that **O1**'s fix makes this strictly better too, because a
`left`/`top` reset on clear removes the stale coordinate.

---

## O4 - MINOR - the card covers the mark it describes on any large-trade bubble at 59.5% of the visible maximum or above

`cardPlacement.ts:10` (`CARD_OFFSET_PX = 12`) and `:48-49` (`clears`), against
`overlays/format.ts:34-38` (`relativeRadius`) and MH6 at `:2659-2661`: *"so it
never leaves the plot and **never covers the mark it describes**."*

`clears()` is a **point** test:

```ts
const clears = (px, py) => mark.x < px || mark.x > px + card.w || mark.y < py || mark.y > py + card.h;
```

It asks whether the mark's *centre* is outside the card rect. The mark is a disc.
`relativeRadius` returns `max(6, min(22, 22*sqrt(v/max)))`, and
`store/overlaySettings.ts:158` makes `largeTradesGear.sizeMode: 'relative'` the
default with `lt: true` (`types.ts:232`), so a 22 px radius is the ordinary case
for the largest print in view, not an edge case.

The preferred placement is above-and-right, so the card's nearest corner sits at
`(mark.x + 12, mark.y - 12)`, at distance `sqrt(12^2 + 12^2) = 16.97` px from the
centre. Any bubble with `r > 16.97` therefore has the card's corner **inside** it.
Solving `22*sqrt(v/max) > 16.97` gives `v/max > 0.595`.

**Concrete failure.** Visible maximum print 400 lots; hover a 250-lot print
(62.5% of it, so `r = 17.4`). The card's bottom-left corner overlaps the bubble by
about half a pixel of radius; at `v = max` (`r = 22`) the corner sits 5 px inside
the drawn circle, clipping the bubble's upper-right quadrant. The mark being
described is partly under the thing describing it.

**Verdict: CONFIRMED** as a violation of the spec sentence, **minor** in
consequence: it is a corner clipping the edge of a bubble, not an occlusion of the
mark's identity, and the mark's centre and colour stay visible. Reported because
the spec states the invariant absolutely and a commit
(`060b6138 fix(chart): keep the card off the mark it describes`) was already spent
on it.

**Fix.** Carry the hit's `r` into `placeCard` and inflate the offset to
`max(CARD_OFFSET_PX, r + a few px)`, or make `clears()` a disc-vs-rect test. See
**T4** - the exhaustive sweep that guards this invariant is a point test too, so
it will need widening in the same change or it will bless the old behaviour.

---

## O5 - MINOR - absorption pins draw as squares and hit-test as discs, so the corners of a large pin are unreachable

`overlays/pins.ts:76` (`x.rect(X - r, Y - r, r * 2, r * 2)`) and `:87`
(`pushHit?.({ x: X, y: Y, r, kind, mark: p })`), against
`overlays/hitIndex.ts` (`hitRadius(r) = max(r + 3, 6)`).

The drawn square has half-side `r`, so its corners are at `r*sqrt(2)` from the
centre. The hit disc has radius `r + 3`. The corners fall outside the disc
whenever `r*sqrt(2) > r + 3`, i.e. `r > 7.24`. `relativeRadius` floors at 6 and
caps at 22, and `pinsGear.sizeMode` defaults to `'relative'`
(`store/overlaySettings.ts:162`), so this is true of most absorption pins once
they are drawn at all.

**Concrete failure.** Overlay popover, pins on. The largest absorption event in
view draws a 44x44 px square. Its hit disc has radius 25. The pointer at the
square's top-right corner is 31.1 px from the centre, inside a mark the trader can
plainly see, and `pickHit` returns null - or worse, returns some other mark whose
disc does happen to cover that point, so the card describes a different event.

Sweep pins are the mirror case and are fine: a diamond of half-diagonal `r` lies
wholly inside the disc, so the disc over-covers it, which is what the 3 px slop is
for.

**Verdict: CONFIRMED.** Downgraded to minor because `pins` defaults to `false`
(`types.ts:232`), so the trader must enable the overlay, and the unreachable
region is four corner caps rather than anything near the centre.

**Fix.** Either draw the absorption mark as a disc, or push
`r * Math.SQRT2` for the square case so the hit disc circumscribes what was drawn.
The second is one expression at the push site and keeps the drawn shape.

---

## O6 - MINOR - a non-primary-button press leaves the card up

`ChartEngine.ts:790`: `if (e.button !== 0) return;` returns from
`handlePointerDown` **before** either `clearMarkerInfo()` call (`:806`, `:820`).
The two other early returns at `:793` (`n === 0`) and `:796` (`plotW <= 0`) have
the same shape but are unreachable with a card up, because with no bars or no plot
there is nothing indexed.

**Concrete failure.** Hover a large-trade bubble; the card appears. Right-click to
open the browser context menu. `handlePointerDown` returns at `:790`, no clear
runs, and the card stays on the canvas underneath or beside the menu. It survives
until the pointer leaves the canvas, which a context-menu interaction need not do.

**Verdict: CONFIRMED** mechanically. **Minor**, and stated honestly: MH6's
suppression list at `:2667` is *"Hidden on pointer leave, on wheel, on pan, and on
`Escape`"* - a right-click is not on it, so this is a gap in the behaviour rather
than a miss against the spec.

**Fix.** Move `clearMarkerInfo()` above the `e.button !== 0` guard, or add a
`contextmenu` listener that clears. One line either way.

---

## O7 - NIT - `destroy()` leaves a booked hover frame outstanding

`ChartEngine.ts:643-666` cancels `flashRaf` and disposes the scheduler but never
cancels `markerHoverRaf`, which is booked directly through `this.raf.request`
(`:712-715`) rather than through the scheduler.

I could not make this misbehave and I am reporting it as a nit rather than a
defect: `destroy()` sets `disposed = true` at `:644` **before** anything else, and
`resolveMarkerHover` opens with `if (this.disposed || !this.markerHoverLive) return;`
(`:729`), with `markerInfoSink` nulled at `:663` as a second guard. So the stray
callback fires once and does nothing. It costs one dead rAF per engine teardown
and it would show up as a phantom pending frame in any test that counts bookings
after a destroy. Three lines to close, and it makes the teardown say what it means.

---

# 2. trace-to-request

Run separately from the defect axis, against D453's own MH1-MH9 enumeration.

## What the spec asked for that is MISSING

**R1 - MH7's content sketch is half-delivered, and the missing halves are not the
same kind of thing.** `:2680-2683` sketches *"`GEX WALL` / `ZERO GAMMA` **with the
DTE scope** for walls; `CONTRACT ROLL` **with the from/to contracts** for the roll
marker."*

- The **roll** card says `front month changed` and no more
  (`markerCardContent.ts:180-181`). This is a **reasoned** deviation and I am not
  faulting it: `rollMarker.ts:73-74` and the card's own comment both record that
  the client is given only the epoch (`HELLO.product.roll_epoch`), so the pair is
  not on the wire and inventing it would be worse. Correctly handled.
- The **DTE scope** on GEX walls and zero gamma is simply **absent**, and nothing
  in the range records a decision about it. The card renders `@ price` plus `l.d`,
  and `l.d` carries the GEX magnitude (`gex.ts:58,66,87,100`), never the bucket the
  ladder was selected from. A trader hovering a call wall cannot tell which DTE
  bucket produced it, which is the one piece of scope an options level needs.

The sketch is explicitly *"not locked"*, so this is a gap to rule on rather than a
defect. It should be either implemented or written down as declined.

**R2 - the `ZERO GAMMA` card's only detail row is `ZERO-Γ`.** `LEVEL_LABEL.zg`
gives the label `ZERO GAMMA` (`markerCardContent.ts:77`) and the detail row is
`l.d`, which `gex.ts:100` sets to the string `ZERO-Γ`. So the card reads
`ZERO GAMMA` / `@ 3450.50` / `ZERO-Γ` - the third line restates the first. That
row is right for the gutter chip, which has no label above it, and redundant on a
card that does. This is the same root as R1: reading `l.d` through for every level
class was the right general call, and the two options classes are where it does
not land.

## What is here that NOBODY asked for

Nothing in the marker-card implementation itself. The sprint is tightly scoped:
every production file in the range maps onto an MH item, and the four `⚖️ FILLED`
decisions that could have grown scope (the icon button rather than a `Seg`, the
store field, the offset rule, the suppression list) are all implemented at the
size the spec set. `settingsSync` needed no change, as `:2651` predicted, and
`services/settingsSync.ts:120-125` coerces the server blob through
`withChartDefaults`, so the "syncs for free" claim is not merely true but
defended.

**But the RANGE is not the sprint, and the brief's framing of it is wrong.**
`b060899d..087235a7` restricted to `frontend/src/features/chart` is 61 commits, and
at least five of them are other ruled work riding in the same range:

| commit | what it is |
|---|---|
| `975c346a` | D456, the absorption anchor moved to `last_trade_time` |
| `0d1e628d` | D459, the `cob` overlay flag defaulted on, `OVERLAY_DEFAULTS_REV` bumped |
| `ef0cc53a` | D462-chart, six per-category label toggles |
| `eef53702` | D463, a merged COB block draws its own bar |
| `2d2f8514` | an options zero-gamma fix, one line of `gex.test.ts` |

All five are ruled rows in `docs/work-inventory.md`, so this is scope
**commingling**, not unauthorised work. It matters for two practical reasons: a
reviewer told "this is the whole MH1-MH9 sprint" will attribute those changes to
D453 and review them against the wrong spec; and a revert of the sprint would take
four unrelated rulings with it.

## What implements a DIFFERENT READING of the request

**Checked and clean, including the one that looks wrong.** `markerCardContent.ts:39`
reads `lastSide`:

```ts
const stacking = (c: LqmCluster): boolean => c.net > 0 || (c.net === 0 && c.lastSide === 'stack');
```

MH4 at `:2628-2630` says in terms: *"the label follows the NET, not `lastSide`
… `lastSide` stays in the type for the existing draw code; **the card must not
read it**."* Taken alone that is a direct contradiction. It is **not** a finding:
`:2468-2475` ratifies the deviation on 2026-08-28, on the ground that
`levelsOverlay.ts:251` draws the zero-net marker from `lastSide`, so the literal
reading renders a red PULL card on a green triangle. The code reads `lastSide`
only at `net === 0`, which is exactly the ratified scope and no wider. Correct as
shipped.

Two more that read as deviations and are not:

- **MH3's sub-gate `BUY`/`SELL` row** (`:2490`) names `tradeMarks.ts` as a pusher
  (`:2449`), and `tradeMarks.ts` pushes nothing. D383 partitions both rings into
  one array that `largeTrades.ts` draws, and `alertGrade` at
  `markerCardContent.ts:30` (`Number.isFinite(threshold)`) is what separates
  `LARGE BUY` from plain `BUY`. The spec sentence is stale, the behaviour is right.
- **`qualifier` has no renderer** is flagged at `:2567-2569` as a consequence to
  carry into MH3b's card work. It is carried: `markerCardContent.ts:122` composes
  `Tier n · naked`. Closed.

One observation rather than a finding: **MH4's card describes an overlay that is
off by default.** `lqm: false` (`types.ts:232`, operator order 2026-07-18), so the
stack/pull cluster card - which MH4 spends its whole section and one `⚖️ FILLED`
decision on - is reachable only after the trader enables the overlay. That
predates the sprint and is not its doing, but it is worth knowing when judging
where the sprint's effort went.

---

# 3. Test quality

The suite is genuinely strong in places. `overlays/hitIndex.test.ts` pins the tie
in **both** insertion orders and carries a "skips a nearer mark that does not cover
the point" control; `overlays/bandIndex.test.ts` exercises both slop sides, the
long axis, and a line inside a block; `cardPlacement.test.ts` sweeps 475,576 marks
across six geometries and documents why the single shipped geometry could never
show the F3 defect. The findings below are specific, not a general verdict.

## T1 - every visibility assertion reads the `hidden` ATTRIBUTE, so none of them can see O1

`MarkerInfoCard.test.tsx:43-45` asserts `mount().hidden === true`.
`useMarkerInfo.test.tsx` asserts `c.host.hidden` at `:131`, `:166`, `:178`, `:191`,
`:233` and `:241`. Every one reads the IDL attribute, which `writeMarkerCard` sets
directly. **The arm would be green with the card fully visible**, in jsdom and in a
real browser alike, because it never asks what the element renders as.

This is doubly blind here: jsdom's own answer for `.mkcard[hidden]` is
`display: none` (measured above), the opposite of the browser's, so even switching
to `getComputedStyle` would not catch it in this harness. The instrument that does
work is already in the same file - `MarkerInfoCard.test.tsx`'s two styling arms
assert against the **stylesheet text**, which is a real check of what the author
origin declares. A `.mkcard[hidden] { display: none }` rule asserted the same way
would pin the fix.

## T2 - `markerCardContent.test.ts:380-383` blesses O2

```ts
it('names the two options levels apart from the key levels', () => {
  expect(markerCardContent(level({ cls: 'gex' }), 1).label).toBe('GEX WALL');
  expect(markerCardContent(level({ cls: 'zg' }), 1).label).toBe('ZERO GAMMA');
});
```

The premise - that every `cls: 'gex'` line is a wall - is never asserted anywhere,
and it is false at the producer for five of seven lines. The test builds its own
`LevelLine` fixture, so it can never disagree with `gex.ts`. This is the exact
shape the brief warns about: an arm that pins the implementation's behaviour
rather than the requirement's, and that will now also **resist** the fix for O2.

## T3 - the perf gate is never exercised on the marker hover path

`chartPerf.test.tsx:186-195` asserts `commits === 0` for a 500-trade burst, and its
own comment says the scenario *"never moves the pointer"* - the comment is there
precisely because MH6b added a second kind of rAF booking that would otherwise
confuse the frame count.

So the sprint touched the perf gate's subject matter, correctly updated the gate's
*reasoning*, and left the new hot path itself unpinned. Nothing in the suite
asserts that a `pointermove` over a mark produces zero React commits. The
implementation is right - `useMarkerInfo` holds no state and `ChartPage.tsx:57`
mounts the hook, not a render - but a future change to `useState` inside `show()`
would pass every test in the repo, and decision #1 of D453 (`:2385-2390`) exists to
forbid exactly that.

## T4 - the never-covers sweep is a point test, so it cannot see O4

`cardPlacement.test.ts:93-95` and the sweep's `coversMark` at `:144-145`:

```ts
const coversMark = (p, m, c) => m.x >= p.x && m.x <= right(p, c) && m.y >= p.y && m.y <= bottom(p, c);
```

`m` is a `Point`. The mark's radius never enters, so 475,576 swept marks all report
"clear" against a card whose corner sits 5 px inside a 22 px bubble. The file
**knows** the mark is a disc - `:153-156` says so explicitly - but uses that fact
only to justify a strict comparison in `canAvoid`, not to widen the invariant it is
checking. Worth saying plainly: this is a well-built harness measuring a slightly
wrong property, which is harder to spot than a weak one.

---

# 4. Open questions

One item, neither confirmed nor refuted; listed separately on purpose.

- **`writeMarkerCard` rebuilds the card's whole DOM subtree via `replaceChildren`
  on every frame of a sustained hover, and `useMarkerInfo.ts:44` forces a synchronous
  layout in the same callback.** Both are bounded to one per animation frame and only
  while the pointer is over a mark, and the perf gate as written is about React
  renders, so I did not raise it as a violation. Whether a per-frame subtree rebuild
  plus a forced reflow is inside this project's intended budget for that path is a
  judgement I do not have the measurement to make. It could be settled by comparing
  the previous hit against the new one and returning early when they are the same
  object.

---

# 5. Refuted, with reasons

11 candidates I formed and then killed. Three of these are, I expect, the ones an
independent reader forms first, so the reasons matter as much as the findings.

1. **`tradeMarks.ts` never pushes a hit, so MH3's sub-gate row is unimplemented.**
   Refuted: D383 partitions both rings into one array drawn by `largeTrades.ts`, and
   `alertGrade` (`markerCardContent.ts:30`) is the discriminator. The spec sentence
   naming `tradeMarks.ts` is what is stale.
2. **A COB band's anchor lands in the right chrome, outside `plotRect()`, so its
   card clamps flush to the plot edge.** Refuted by working the arithmetic:
   `hitMark` anchors a horizontal band at the pointer x (about 740 on an 800 px
   canvas), `placeCard` sees `740 + 12 + 160 > 700`, flips to `leftX = 568`, and
   `clears(568, y)` is true because `740 > 728`. The card lands inside the plot,
   left of the bar, uncovered. Correct as written.
3. **`LEVEL_LABEL[l.cls]` can be `undefined` and throw inside a pointermove.**
   Refuted: `LevelClass` is a closed five-member union (`types.ts:76`), all five are
   mapped, and the one producer that could synthesise a role
   (`historyLevels.ts:100`) is deliberately not pushed into the band index
   (`levelsOverlay.ts:160-163`).
4. **MH6's "hidden on pan" is unmet, because `panBy`/`zoomBy` never clear.**
   Refuted: both are reachable only from `ChartControlBar` buttons
   (`ChartControlBar.tsx:29,32,39,47`), there is no keyboard pan, and every engine
   listener including `mouseleave` is on `this.canvas` (`ChartEngine.ts:231-239`), so
   reaching a button means leaving the canvas and clearing first. The drag path
   clears at `:820`.
5. **The hover rAF resolves before the draw rAF, so `hitMark` reads a stale index.**
   Refuted: reading the last *painted* frame's index is the correct behaviour, not a
   bug - the pending draw has not painted yet. `queueMarkerHover` at `:684` books
   before `invalidate()` at `:694` deliberately.
6. **`markerShown` desynchronises when `useMarkerInfo` suppresses the card for an
   armed tool.** Refuted: the engine believes a card is up when none is, and the
   only consequence is that a later `clearMarkerInfo` passes its gate and publishes a
   redundant `null`. Harmless in both directions.
7. **`pickBand` compares a y-distance against an x-distance when a horizontal and a
   vertical band overlap.** Refuted as benign: it is a real category mismatch, but
   both slops are 3 px and both distances are bounded by half-thickness plus slop, so
   the only cases it decides are near-ties that any rule would decide arbitrarily.
8. **The MH4 card reads `lastSide` against an explicit `⚖️ FILLED` prohibition.**
   Refuted: ratified at `:2468-2475` on 2026-08-28, and the code's read is confined
   to `net === 0`, which is exactly the ratified scope.
9. **MH3b's `qualifier` has no renderer, as `:2567-2569` warns.** Refuted:
   `markerCardContent.ts:122` renders it.
10. **jsdom returns `display: none` for `.mkcard[hidden]`, so O1 is wrong.**
    Refuted by the control: jsdom returns `flex` for a plain `.mkcard`, proving it
    parsed and applied the author rule, so the divergence is specifically cascade
    origin - which jsdom does not model and browsers do. MDN's `hidden` page states
    the browser behaviour directly. This is the case where the mechanical gate is the
    thing that is wrong.
11. **The per-frame `replaceChildren` and forced layout violate the perf gate.**
    Refuted as a *gate* violation: the gate at `ChartToolbar.tsx:9-11` is about React
    re-renders on the hot path, and there are none. Retained as an open question
    above rather than dropped.

---

# 6. What I verified, and what I could not

**Verified by running it:** `npx tsc -b` (clean); the chart-scoped vitest suite
(774 passing); the whole-frontend suite (10 failures, isolated to another
session's uncommitted `heatRegions.ts` and outside this range); a direct jsdom
29.1.1 cascade probe with a control; the byte-identity of the reviewed path
against `087235a7`; and the commit inventory of the range.

**Verified by reading, end to end:** `ChartEngine.ts` hover lifecycle and every
`clearMarkerInfo` call site; both pickers; `markerCardContent.ts` all eight cases;
`cardPlacement.ts`; `useMarkerInfo.ts`; `MarkerInfoCard.tsx`; the `.mkcard` CSS
block; all five band and disc producers; `chartSettings.ts` and its migration; the
whole of D453.

**Could not check:**

- **Any actual browser rendering.** There is no browser on this host and no
  screenshot in the range, so O1, O3 and O4 are traced from the CSS cascade,
  `getBoundingClientRect` arithmetic and the token values rather than seen. O1's
  mechanism is corroborated against MDN; O4 is pure arithmetic from
  `relativeRadius`'s own bounds. A single manual look at a live chart would settle
  all three in seconds and is the cheapest next step.
- **The visual spec artifact** linked from `tasks/todo.md`, per the brief. Nothing
  here is judged against a mockup.
- **The `.NET` and Python gates**, which MH9 (`:2702-2703`) correctly says are
  unaffected because nothing under `src/` is touched. I confirmed the range touches
  no Python.

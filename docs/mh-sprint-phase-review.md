# MH sprint phase review (MH1, MH2, MH5, MH6a, MH6b)

```
STATUS: complete
LAST UPDATED: verdict, cull, open questions and the two operator-section items written;
  every attack surface worked and every finding verified or refuted
CHECKED: docs/work-inventory.md:2348-2635 (spec) and :482 (D453); tasks/todo.md MH block;
  hitIndex.ts + hitIndex.test.ts, cardPlacement.ts + cardPlacement.test.ts,
  MarkerInfoCard.tsx + MarkerInfoCard.test.tsx, chartSettings.ts, ChartPage.tsx,
  ChartPage.settings.test.tsx, ChartToolbar.tsx + ChartToolbar.test.tsx,
  engine/types.ts, ChartEngine.ts (hover sink, mousemove, hitContext, draw order,
  pushHit gate, destroy), ChartEngine.test.ts (hit-index describe and the whole
  hover-sink describe incl. the four arms ca732765 added), pins.ts, largeTrades.ts,
  tradeMarks.ts, levelsOverlay.ts, useOverlayData.ts registration order,
  ChartController.ts (setMarkerInfo, setMarkerInfoSink, resetForProduct, destroy),
  settingsSync.ts, chart.css (.mkcard :366-437, #chartwrap :55-58),
  chartPerf.test.tsx, and the 18 commits' file lists.
  CLEAN, verified, no finding: the pushHit optional-call claim (attack 4); destroy()
  against a booked frame (attack 2); the comment budget across the whole sprint diff;
  no emoji and no en dash in any added line; the hoverEngine harness; hitIndex.test.ts
  and ChartToolbar.test.tsx; the spec's tradeMarks.ts pusher; the 1b1d2051 foreign-work
  sweep, real but already diagnosed and recorded by the implementer.
CONFIRMED: F1 (major), F2 (major), F3 (minor), F4 (major), F5 (minor), F6 (minor),
  F7 (minor). Nine theories refuted. Two items routed to the operator.
OUTSTANDING: nothing. Review closed.
```

**Revision under review: `ea43419e`.** Every `file:line` below resolves with
`git show ea43419e:<path>`. Verified at the start of the run: `git diff ea43419e f6b77ef3
-- frontend/` is empty, so the working copy and the review revision are identical for
every file in scope and the numbers hold either way.

**Reviewer scope.** The 18 commits named by the caller. `975c346a`, `a1984278` and
`c885bbca` belong to another session; anything found under `frontend/src/features/intel/`
goes in a separate "not mine" section, not in the findings.

## Verdict

**fix-first.** F1 is a live user-visible defect that makes the whole feature dead on every
browser that already holds a `bs.chartSettings.v1` blob, and F2 and F4 both go live with
the next commit. None of this touches an irreversible operation, the live trading or
emission path, or a whole-plan close, so it does not need `opus-reviewer` at max.

## Cull

**18 raw -> 7 verified -> 9 refuted -> 2 routed to the operator.**

Refuted: the routine-coverage version of F3, the `pushHit` optional-call doubt, the
`destroy()`-vs-booked-frame doubt, the `1b1d2051` red-before-green integrity breach
(real, already recorded), the comment budget, emoji and en dash, the spec's `tradeMarks.ts`
pusher, the null-stub shape in the hover harness, and a NaN-radius path in `pickHit`.

## Findings

### F1 [major] `frontend/src/store/chartSettings.ts:73-92` and `frontend/src/features/chart/ChartPage.tsx:27` - `markerInfo` is `undefined`, not `true`, for every browser that has ever used the chart

**What breaks.** `bs.chartSettings.v1` is a `persist` store with no `version` and no
`migrate`. zustand's default `merge` is shallow
(`frontend/node_modules/zustand/middleware.js:337`), so a persisted `byProduct` replaces
the default `byProduct` wholesale rather than merging per product. A blob written before
MH5 carries `{timeframe, type, cursor, wheel}` and no `markerInfo`.

`ChartPage.tsx:27` reads the raw slice (`s.byProduct[active] ?? CHART_DEFAULTS`), not
`withChartDefaults`, and the `??` never fires because the product key IS present. So
`chart.markerInfo === undefined`, and:

- `ChartPage.tsx:66` calls `controller.setMarkerInfo(undefined)`.
- `ChartEngine.ts:299-303` stores it and, because it is falsy, calls `clearMarkerInfo()`.
- `ChartEngine.ts:1167` then evaluates `this.markerInfo ? ... : undefined` as `undefined`,
  so **the hit index is never built**.
- `ChartEngine.ts:677` `markerHoverLive` is false, so **the hover is dead**.
- `ChartToolbar.tsx:103` renders `aria-pressed={undefined}`, so the attribute is omitted
  entirely and the button shows no pressed state either way.

That is a direct departure from the FILLED decision at `docs/work-inventory.md:2579-2585`,
"state lives in the existing per-product `chartSettings` slice as `markerInfo: boolean`,
**default `true`** ... an off-by-default control is one nobody finds."

**Measured, not reasoned.** Probe run against the repo's own zustand build, replaying a
pre-MH5 blob through the same middleware options the store uses:

```
rehydrated gc slice: {"timeframe":"5M","type":"candles","cursor":"cross","wheel":"zoom"}
markerInfo value    : undefined
typeof              : undefined
engine would build index? NO  <-- feature dead
aria-pressed attr    : OMITTED (button shows no state)
```

**How far it reaches, stated honestly.** `services/settingsSync.ts:120-128` DOES repair it:
the inbound `applyBlob` runs every product's slice through `withChartDefaults`, which
coerces the missing field to `true`. So a logged-in session whose server blob exists gets
the field back after `hydrate()` resolves. It is not repaired when `mock` is true
(`settingsSync.ts:222` returns before the fetch), when the server has no blob under that
key (`:230`), or when the request throws (`:243`); and it is wrong for the whole window
between mount and the hydrate round-trip in every case, during which the engine has
already been told `undefined`.

**Why the tests do not see it.** `chartSettings.test.ts:21-38` tests `withChartDefaults`
in isolation, which is correct and passes. Nothing tests the `persist` restore path for
this slice - and the repo already has the pattern for exactly this, at
`store/eventFilters.migration.test.ts` with `eventFiltersRev` / `migrateProductEventFilter`
and the explicit reasoning at `settingsSync.ts:138-142` about reading a blob at the
version it was written at. MH5 added a field to a persisted slice without taking that
route.

**Suggested fix.** Either give the store `version: 1` plus a `migrate` that runs each
product through `withChartDefaults`, or make `ChartPage`/`ChartToolbar`/`SettingsPage`
read through `withChartDefaults(s.byProduct[p])` instead of the raw slice. The first is
the one the repo already has precedent for. Add an arm that rehydrates a pre-MH5 blob and
asserts `markerInfo === true`.

**Confidence: high.** Verified empirically against the shipped zustand, and the three
consumer sites were read.

### F2 [major] `frontend/src/features/chart/engine/ChartEngine.ts:658-694` - a `mouseleave` or a `wheel` that lands between the booking and the frame re-shows the card instead of clearing it

**What breaks.** `queueMarkerHover` books one rAF and returns. `clearMarkerInfo` is
synchronous and does nothing about the booking. Of the five clear sites, three set a latch
that `markerHoverLive` (`:676-678`) reads and two do not:

| clear site | latch set | queued frame cancelled? |
|---|---|---|
| `handlePointerDown` pan (`:759`) | `dragging = true` | yes |
| `handlePointerDown` client claim (`:745`) | `clientOwnsPointer = true` | yes |
| `setMarkerInfo(false)` (`:301`) | `markerInfo = false` | yes |
| **`onMouseLeave` (`:213`)** | **none** | **no** |
| **`handleWheel` (`:826`)** | **none** | **no** |

**The concrete sequence.**

1. `mousemove` at (200,150), over a mark. `markerHoverQueued = true`, one frame booked,
   `markerPtX/Y` recorded.
2. The pointer crosses the canvas edge. `mouseleave` fires. `clearMarkerInfo()` runs -
   and if a card was up it correctly hides it.
3. The booked frame fires. `markerHoverQueued = false`, `resolveMarkerHover()` runs.
   `disposed` is false and `markerHoverLive` is still true, so it hit-tests the recorded
   position, sets `markerShown = true` and calls `sink(hit)`.

**The card is now on screen with the pointer off the chart, and nothing takes it down.**
No further `mouseleave` can fire (the pointer is already outside), so it persists until
the user re-enters the canvas and moves over empty space, or presses, or wheels. This is
precisely the failure the comment at `:211-212` says the synchronous clear exists to
prevent: *"a card that outlives it by a frame is the one left stuck to the edge of the
plot."* The clear is synchronous; the resolve behind it is not.

The exit is the common case, not a narrow race: a browser fires a final `mousemove` at
the last inside position and then `mouseleave`, both well inside one 16 ms frame.

The wheel arm is the same shape with an extra consequence: the hover callback was booked
before `handleWheel` called `invalidate()`, so it runs ahead of the scheduler's draw and
resolves against the **pre-zoom** index, publishing a card anchored on coordinates the
very next frame invalidates. The spec's suppression list
(`docs/work-inventory.md:2599`) says the card is hidden on wheel.

**Why 19 of 19 mutants did not catch it.** Every arm in the hover-sink describe
(`ChartEngine.test.ts:2455-2660`) runs `h.frame()` **before** the leave or the wheel, so
the booking flag is already clear by the time the clear site runs. That includes all four
arms `ca732765` added to close the mutation survivors; the closest of them,
`'cancels a queued resolve when the toggle goes off before the frame'` (`:2540`), is
exactly this interleaving on the one clear site that HAS a latch, which is why it kills
its mutant and why the two without a latch stayed invisible. The breaking interleaving is
`move -> leave -> frame`, and no arm expresses it. A mutation pass cannot invent an
ordering the arms never express.

**Suggested fix.** Either give the two latch-less clears a cancellation - store the rAF
handle in `queueMarkerHover` and `raf.cancel` it in `clearMarkerInfo` (and reset
`markerHoverQueued`) - or add a monotonic "clear epoch" the resolve compares against the
epoch at booking time. The handle already has a precedent in this file: `flashRaf`
(`:157`, `:584-587`) is tracked for exactly this reason. Pin it with
`move(200,150); mouseleave; frame(); expect(seen).toEqual([])` and the same for wheel.
Note that `clearMarkerInfo` returns early when `!markerShown`, so a cancellation put
inside it must sit **above** that guard: the booking exists whether or not a card is up.

**Confidence: high** on the code path (it is fully determined by the source and all five
clear sites were read). **Latent at HEAD**: no production code installs a marker info sink
yet (`setMarkerInfoSink` has no caller outside `ChartController` and the tests, and
`tasks/todo.md` records "the hook half of MH6b next"), so this cannot show a card to a
trader today. It goes live the moment that hook lands.

### F3 [minor] `frontend/src/features/chart/cardPlacement.ts:33-45` - the card can cover the mark it describes, and `cardPlacement.test.ts:99-105` is a sweep that cannot see it

**What breaks.** The FILLED decision at `docs/work-inventory.md:2591-2594` states the
placement rule "so it never leaves the plot and **never covers the mark it describes**".
`placeCard` flips first and clamps second, and the clamp is unconditional, so when both
axes' clamps bind at once the card lands on top of its own mark.

The mechanism, per axis. The preferred x is `mark.x + 12`, which is right of the mark, so
it can only cover the mark if the right clamp drags it back to `plot.x + plot.w - card.w`
and that value is at or left of `mark.x`. The flipped x is `mark.x - 12 - card.w`, whose
right edge is `mark.x - 12`, so it can only cover if the left clamp pushes it to `plot.x`
and `plot.x + card.w >= mark.x`. Same shape on y. Coverage needs one of those on **each**
axis simultaneously, which is why it is invisible at a normal chart size and appears only
when the plot is small in both dimensions at once - roughly `plot.h < 2*card.h + 12` and
`plot.w < 2*card.w + 24`.

**Measured against the real module**, not a transcription: `npx vite-node` importing
`src/features/chart/cardPlacement.ts` directly.

```
OFFSET 12
placed at {"x":0,"y":80} covers mark? true   <- plot {x:0,y:18,w:300,h:150}, card {w:160,h:88}, mark {x:129,y:80}
covering marks 1216 of 45451                 <- 2.7% of that plot's mark positions
test-fixture covering marks 0 of 188139      <- PLOT 526x356 with CARD 160x64
```

A wider hunt over card sizes {140,160,200,260} x {56,64,88,110} against plot sizes
{120,200,260,300,340,380,420,526} x {90,120,150,180,220,260,356} found **273 combinations**
whose mark sweep contains at least one covering placement, worst at `card 140x56` in a
`200x90` plot (3128 of 18291, 17.1%). The companion "never leaves the plot" property held
everywhere except plots narrower than the card, which is the deliberate behaviour the
comment at `:39-40` documents.

**Reachability, stated honestly.** `chart.css:55-58` is `#chartwrap { flex: 1;
min-height: 0 }`, so the pane genuinely can shrink to nothing; but with a card of the
height the `.mkcard` rules produce (label + one or two rows + time at 0.5625-0.6875rem,
roughly 56 to 70px) the height condition needs a plot under about 150px, i.e. a canvas
under about 195px after `PAD_T 18` and `PAD_B 26`. That is a very short window. **This is
a correctness gap against a stated decision, not a defect a trader is likely to meet.**

**The test-quality half, which is the more useful finding.** `cardPlacement.test.ts:84-106`
has two sweeps, `'never returns a rect outside the plot'` and `'never covers the mark it
describes'`. Both iterate densely over **mark positions** while holding `CARD` fixed at
`{w:160,h:64}` and `PLOT` fixed at `{x:0,y:18,w:526,h:356}`. At that one size the second
property is unconditionally true - 0 of 188139 above - so the arm is a positive control
that cannot fail, and no mutation of the clamp order or the flip thresholds can be
expressed through it. This is shape two of what attack 6 asked for. The `wide` fixture at
`:54-60` (`{w:460,h:64}`) does vary the card but asserts only `p.x === PLOT.x` and the
right edge, so it does not reach the property either.

**Suggested fix.** Either clamp only on the axis whose flip did not already resolve the
overflow, or re-check coverage after clamping and fall back to the opposite side on the
axis that has room. Whichever is chosen, parameterise both sweeps over a small matrix of
card and plot sizes including at least one plot smaller than `2*card` on both axes, so
the arm can fail.

**Confidence: high** on the behaviour (measured through the shipped module) and **high**
on the test shape. **Medium** that it matters in production, because the pane size it
needs is extreme and no production code calls `placeCard` yet.

### F4 [major] `frontend/src/features/chart/ChartPage.settings.test.tsx:88-98` - the guard written to close the dead-toggle gap covers ONE of the four wires, and its name says otherwise

This is attack 7's answer, and it is the same seam in the same file.

**What breaks.** `7d1d7df5` added the file whose docstring says, correctly, that "nothing
pins the one step between the store and the engine, which is a single `useEffect` in
`ChartPage`, and a setting that is simply never handed over fails no test anywhere". It
then declares five spies - `setChartType` (`:23`), `setCursorMode` (`:24`),
`setWheelMode` (`:25`), `setMarkerInfo` (`:26`), `setMarketClosed` (`:27`) - wires all
five into the proxy at `:29-35`, and **asserts two of them**. `setChartType`,
`setWheelMode` and `setMarketClosed` appear nowhere in an `expect`.

The first test is named `'hands over every stored setting on mount, marker info
included'`. It does not. Delete `ChartPage.tsx:56-58` (`setChartType`), `:62-64`
(`setWheelMode`) or `:68-72` (`setMarketClosed`) and **the whole suite stays green** -
which is, line for line, the condition that let MH5's toggle ship inert.

**Verified by grep across all of `frontend/src`**, not by assumption. The only occurrences
of those three identifiers in any test file are the five declaration/registration lines in
this file, plus `ChartEngine.test.ts:850,858,933` and `:1193,1208,1212` which call
`engine.setWheelMode` / `engine.setMarketClosed` directly to drive engine behaviour (they
pin what the engine does once told, not that anyone tells it), plus
`useChartHistory.test.tsx:378` which calls `controller.setWheelMode('zoom')` as a test
driver. Nothing asserts the wire.

**Why this is major rather than minor.** A missing guard on code that happens to be
correct today is usually minor. This one is not, for three reasons: the failure mode is
proven-live in this exact file within the last 24 hours; the test's NAME asserts the
coverage, so a future reader checking "is the wire pinned?" gets a false yes, which is
worse than an absent test; and the spies are already declared, so the fix is three lines.

**Suggested fix.** Assert all four with non-default values, for the reason the file's own
comment at `:94-97` gives: `set('gc', {type:'bars', wheel:'pan', cursor:'pointer',
markerInfo:false})`, then `expect(setChartType).toHaveBeenCalledWith('bars')` and
`expect(setWheelMode).toHaveBeenCalledWith('pan')`. `setMarketClosed` needs the
`useMarketState` mock flipped to `{open:false}` in its own arm to be asserted on a
non-default. Then the test's name is true.

**Confidence: high.** Settled by grep over the whole `src` tree; no reasoning step.

### F5 [minor] `frontend/src/features/chart/MarkerInfoCard.tsx:87` - the accent bar element is produced, styled and consumed, and pinned by nothing

Attack 7 again, second instance, and the smaller one.

**What breaks.** `host.replaceChildren(el('i', 'bar'), body)` at `:87` is the only place
the accent bar exists. `chart.css:386-401` gives `.mkcard .bar` its `width: 3px` and
colours it from `.mkcard[data-tone='bull'|'bear'|'neutral'|'warn'] .bar`. So `accent` ->
`host.dataset.tone` -> CSS -> `.bar` is a four-link chain and the last link has no arm.

`MarkerInfoCard.test.tsx:57-61` is named `'carries the accent tone on the card, so the bar
colours from CSS alone'` and asserts only `host.dataset.tone === 'bear'`. **Grep: the
string `bar` occurs exactly once in the marker test files, inside that test's name.**
Remove `el('i','bar')` from `:87` and the suite stays green while every card loses the one
element `data-tone` exists to drive - the "3px accent bar" the spec's bubble anatomy names.

Element ORDER is load-bearing too and is equally unpinned: `.mkcard` is `display: flex`
and `.bar` is `flex: none; width: 3px`, so the bar renders flush left only because it is
passed to `replaceChildren` before `body`. Swapping the two arguments moves the accent to
the right edge and no test notices.

**Suggested fix.** In the tone arm, add
`expect(host.firstElementChild?.className).toBe('bar')`. One line, kills both mutants.

**Confidence: high.** Verified by reading the writer and grepping the tests.

### F6 [minor] `frontend/src/features/chart/engine/ChartEngine.ts:630-648` - two to three `getBoundingClientRect()` per `mousemove` once the sink is live, and the perf gate cannot see any of it

**What breaks.** `handleMouseMove` now reads the canvas box up to three times for one
event:

- `:635` `this.hitContext(e)` - `hitContext:463` falls back to
  `this.canvas.getBoundingClientRect()` because no rect is passed here.
- `:638` `this.queueMarkerHover(e)` - `:660` takes its own rect.
- `:641` the crosshair path takes a third.

`hitContext` additionally reads `this.wrap.clientWidth/clientHeight` at `:452-453`. The
sprint added the middle one. It also placed `queueMarkerHover(e)` **before** the
`cursorMode !== 'cross'` early return at `:639`, which is correct for the feature (the card
must work in pointer mode) but means `pointer` mode goes from **zero** layout reads per
move to one.

**How much this costs, reasoned rather than guessed.** All the reads are of the same box
inside one task with no intervening style or DOM mutation, so the first flushes layout if
anything is dirty and the rest are served from the cached box. The marginal cost is small.
It is still avoidable, and the file already carries the fix pattern: `hitContext` takes an
optional `rect` (`:449`) and `handlePointerDown:740` already passes one. Hoisting a single
`const r = this.canvas.getBoundingClientRect()` to the top of `handleMouseMove` and
threading it into `hitContext(e, r)` and `queueMarkerHover(e, r)` removes two of the three
with no behaviour change.

**The gate does not cover this, and that is the part worth acting on.**
`chartPerf.test.tsx` publishes 500 TRADEs and never dispatches a `mousemove`, so
`queueMarkerHover` is never entered and the hover path contributes nothing to any of its
four assertions. Two consequences:

- The claim "the hover path is within the perf budget" has no mechanical backing at HEAD.
- `:189` `expect(pendingFrames()).toBe(1)` will **fail** the moment a test moves the mouse
  with a sink installed, because `queueMarkerHover` books its own rAF beside the
  scheduler's. That is not a defect - `:193` `expect(drawSpy).toHaveBeenCalledTimes(1)`
  pins the thing that matters, one draw - but `:191` `expect(drawn).toBe(1)` counts
  *flushed callbacks*, not draws, so the two lines will disagree about what "1" means as
  soon as the hook lands.

**Suggested fix.** Hoist the rect. Separately, when the MH6b hook lands, extend the gate
with a mousemove burst asserting one hit-test per frame and still one draw, and split
`:191` into a callback count and the existing draw count so the intent survives.

**Confidence: high** on the call counts (read from the source, three call sites) and on
the gate's blind spot (the test file contains no mousemove). **Low-to-medium** that the
duplicate rects are measurably expensive; I did not benchmark it and I am not claiming a
number.

### F7 [minor] `frontend/src/features/chart/ChartController.ts:556-574` - a product switch leaves the card on screen describing the previous product's mark

**What breaks.** `resetForProduct` clears every buffer, calls `setBars([])`,
`setSeeded(false)` and bumps the generation, and touches no marker state. The engine's
`markerShown` stays `true` and no `sink(null)` is sent. The next `draw()` empties `hits`
(`ChartEngine.ts:966`, above the seeded bail), so the index is correct - but the card
element is written by the sink, not by the draw, so it keeps showing the old product's
content until the pointer moves again, presses, leaves or wheels.

`ChartPage.tsx:65-67` does not rescue it: the effect's deps are `[controller,
chart.markerInfo]`, and both products' slices normally hold `true`, so switching product
does not re-run it.

The FILLED suppression list (`docs/work-inventory.md:2599`) names pointer leave, wheel,
pan and `Escape`. A product switch is not on it, and I read that as an omission from the
list rather than a decision, because every other member is there to stop a card outliving
the thing it describes and this is the largest instance of exactly that.

**Suggested fix.** One line in `resetForProduct`: expose the engine's clear (or reuse the
`setMarkerInfo` clear path) and call it, with an arm that shows a card, resets, and
asserts the sink saw `null`.

**Confidence: high** on the mechanism. **Latent**, like F2, until the hook installs a sink.

## Refuted

- **F3's first version was WRONG and is recorded here rather than dropped.** I first
  theorised that the unconditional clamp makes the card cover its mark *routinely*, and
  specifically that the test file's own `wide` fixture (`{w:460,h:64}`, mark
  `{x:300,y:200}`, `PLOT 526x356`) already violated it. The probe refuted it: `covers its
  mark? false`, and **0%** across plot widths 526/300/220/180 and heights 356/240/200/160
  at realistic card sizes. The error was assuming one axis' clamp is enough; coverage
  needs both. The surviving F3 above is the much narrower real region found by the
  exhaustive hunt.
- **Attack 4, the `pushHit` optional-call claim: NOT a finding, the claim holds.** All
  five call sites are written in the optional form - `pins.ts:87`, `:116`, `:158`,
  `largeTrades.ts:99`, `levelsOverlay.ts:228` - and each destructures `pushHit` off `dc`
  first, which does not change the semantics. Measured: a nullish callee evaluates the
  argument **0** times over 5 calls, a real callee 5 times. So an overlay allocates
  nothing per mark while the toggle is off.
- **Attack 2, `destroy()` against a booked frame: NOT a finding.** The rAF handle from
  `queueMarkerHover` is never stored so it cannot be cancelled, and the callback does
  fire after `destroy()`. It is harmless twice over: `resolveMarkerHover:682` returns on
  `this.disposed`, and `destroy:623` nulls `markerInfoSink` so `markerHoverLive` would be
  false anyway. Nothing torn down is touched. The only residue is the closure holding the
  engine for at most one frame.
- **The `1b1d2051` foreign-work sweep is REAL but is NOT a new finding: the implementer
  already found it, diagnosed it correctly, and recorded it.** `1b1d2051 test(chart): pin
  the marker info toggle` says "MH5 red, committed alone" and carries **twelve** files, of
  which nine are D456's absorption `last_trade_time` anchor work belonging to the other
  session - `overlays/data.ts`, `overlays/hydrate.ts`, `useOverlayData.ts`,
  `services/mock/fixtures/events.ts`, `services/mock/history.ts`, `types/events.ts`, and
  three backend files (`websocket/history_api.py`, `websocket/serializers.py`,
  `tests/websocket/test_frontend_contract.py`). I traced it expecting a red-before-green
  integrity finding. `c85d158a` records the mechanism (a shared index across a long gate,
  `git add` reserving nothing) and `809841c8` corrects the over-claim that D456 lost its
  red, showing `975c346a` touches neither production file so five arms were genuinely red
  there. **Residue worth one line and no more:** the commit message is now permanently
  false about "committed alone", and nothing in git points from it to the lessons entry.
  I checked the other 17 commits for the same shape with `git show --name-only`; this is
  the only one.
- **Red before green otherwise holds.** Each `feat`/`fix` commit is preceded by its own
  `test` commit, and every red commit that touches a production file does so only to ship
  the null stub or type that lets the arms fail on behaviour rather than on collection -
  which each commit body states explicitly (`11297b63`, `1d86d3f2`, `1b1d2051`,
  `82f513d4`, `d9637819`). `8574c08a` (the dead-toggle fix) is preceded by `7d1d7df5`,
  its red.
- **Comment budget: clean, measured, no finding.** `scripts/comment_budget.py:232`
  filters the diff to `*.py`, so no TypeScript in this sprint was ever gated by it; I
  applied the rule's thresholds by hand instead. Across the 18 commits' frontend diff:
  **1512 added lines, 281 of them comment (18.6%)**, per-commit maximum **46.3%**
  (`ae93b9c0`), all under the 50% cap, with a net of +273 comment lines so the floor is
  cleared and the ratio does apply. Added `//` blocks over the 3-line cap: **four**, all
  in test files, longest **6 lines** (`cardPlacement.test.ts:70`). Added JSDoc blocks over
  the 15-line cap: **none**. The over-cap headers that exist in the touched files
  (`largeTrades.ts:1` 19 lines, `pins.ts:1` 16, `levelsOverlay.ts:258` 15) are
  pre-existing and were not added or extended here.
- **No emoji and no en dash: clean.** Zero emoji-range characters in any added line across
  the sprint. The only non-ASCII added characters are 18 em dashes (allowed in code
  comments since the 2026-08-18 ruling; the two gates still closed are commit messages and
  manual chapters, neither involved here), two middots and one right arrow. No `U+2013`.
- **The spec's fourth pusher, `tradeMarks.ts`, is NOT a missing step.** The MH1 spec at
  `docs/work-inventory.md:2419` names `largeTrades.ts`, `pins.ts`, `levelsOverlay.ts` and
  `tradeMarks.ts` as the four files that push one entry per drawn mark, and only the first
  three do. I went looking for a skipped step and there is none: `tradeMarks.ts` has no
  draw function at all - it is the D383 composition module (`partitionMarks`, `tapeMark`)
  whose output is fed to `makeLargeTradesOverlay` by `useOverlayData.ts:297,299`, so tape
  prints ARE indexed, through `largeTrades.ts:99`. The spec sentence is imprecise; the
  implementation is complete.
- **The hover test harness is sound, contrary to my first read of it.** I went looking for
  the "arm a null stub satisfies by construction" shape. `hoverEngine`
  (`ChartEngine.test.ts:2418-2455`) builds a real engine with a real injected `RafLike`,
  registers a real overlay that pushes through `dc.pushHit?.()`, sets real bars and a real
  view, and runs a real `draw()` to build the index the hover resolves against; `frame()`
  runs every booked callback including the scheduler's draw. Every suppression arm is
  paired with a control that lifts the suppression and asserts the mark comes back
  (`:2526-2568`). The stated design is what is actually there.
- **A NaN or negative radius reaching `pickHit` is not possible.** `hitRadius` would return
  `NaN` for a `NaN` input and every comparison would then be false, silently dropping the
  mark. It cannot happen: `format.ts:34-38` `relativeRadius` clamps to `[6,22]` and returns
  6 for non-positive or NaN input, and the other pushed radii are literals (`levelsOverlay.ts:228`
  `r: 5`) or already floored.
- **`hitIndex.test.ts` and `ChartToolbar.test.tsx` are clean.** The hit-index arms include
  the floor, the inclusive boundary, radial rather than per-axis distance, nearest-centre
  asserted in both orders, the exact tie in both orders, and the "skips a nearer mark that
  does not cover the point" arm that rules out a global nearest search. The toolbar arms
  cover the write, the read-back, per-product isolation and the DOM ordering the FILLED
  decision ruled. I could not construct a mutant either file misses.

## For the operator - a FILLED decision that may itself be wrong

Neither of these is an implementation defect. The implementation matches the decision in
both cases; the question is whether the decision is right.

**1. Nearest centre beats draw order, so a small mark hidden under a big one wins the
hover.** `docs/work-inventory.md:2422-2423` rules "nearest centre wins; on a tie, later
draw order wins ... because that is what is visually on top". Draw order and centre
distance disagree wherever a large mark overlaps a small one, and the large one is drawn
later. Measured through the real `pickHit`, with an lqm cluster (`r: 5`, hit radius 8) at
x=200 and a large-trade bubble (`r: 20`, hit radius 23) at x=212:

```
x=200  d(lqm)=0  covered   d(lt)=12 covered  ->  lqm
x=202  d(lqm)=2  covered   d(lt)=10 covered  ->  lqm
x=204  d(lqm)=4  covered   d(lt)=8  covered  ->  lqm
x=206  d(lqm)=6  covered   d(lt)=6  covered  ->  largeTrade   (exact tie, later wins)
x=208  d(lqm)=8  covered   d(lt)=4  covered  ->  largeTrade
```

At x=200 to 204 the pointer is inside a 20px bubble that is painted over the cluster, and
the card describes the cluster. The rule as written produces the opposite of the reason
given for it. An alternative that keeps the stated intent is: among covering marks, prefer
the latest-drawn; break ties on nearest centre. That is one line in `pickHit` and would
make the parenthetical true. **This is a design call, so it is yours.**

**2. The parenthetical "pins beat large trades beat lqm clusters" is false for the
follow-through layer, whichever rule you keep.** The actual push order in one frame is
`drawLevelLines` (lqm) at `ChartEngine.ts:1182`, then the registered overlays at `:1271`
in registration order, which `useOverlayData.ts:294-299` fixes as roll marker,
`largeTrades('base')`, pins, `largeTrades('ft')`. So an FT large trade is pushed **after**
the pins and wins an exact tie against one. Either the parenthetical or the registration
order should move; the rule itself is unaffected.

## Open questions

- **What rect will the hook pass to `placeCard` as `plot`?** The spec requires the card to
  "never overlap the price gutter or the time axis" and to "clamp to the plot rect", while
  `chart.css:366-368` positions `.mkcard` inside `#chartwrap`, which is the whole canvas
  box including the 274 or 379 px of chrome. If the hook passes wrap coordinates rather
  than plot coordinates the clamp is correct arithmetic against the wrong rectangle and
  the card will sit over the gutter, with nothing in `cardPlacement.test.ts` able to see
  it because that file supplies its own `plot`. Unresolved because the hook does not exist
  yet; worth pinning at the seam when it lands.
- **`aria-hidden="true"` stays on the host when the card is shown** (`MarkerInfoCard.tsx:42`
  sets it, `writeMarkerCard:88` only clears `hidden`). Given the FILLED decision "Hover
  only. Touch and keyboard access to marker detail are out of scope", that is probably
  deliberate, but I could not find it recorded as such. If it is deliberate it should say
  so next to the attribute.
- **StrictMode double-mount of the sink is untested because there is nothing to test yet.**
  `setMarkerInfoSink` is a plain setter and `destroy()` nulls it, so the engine side is
  fine; whether the hook nulls it in its effect cleanup is the question, and that is next
  phase's.
- **Escape and "a drawing tool is armed"** are two FILLED suppressions with no
  implementation, deliberately: `ChartEngine.ts:358-360` records that both need store
  knowledge and belong to the hook. Flagged only so the close of MH6b checks them off
  rather than inheriting them as done.

## Not mine - the other session's commits

I did not review `975c346a`, `a1984278` or `c885bbca`, and I read nothing under
`frontend/src/features/intel/`. I touched `975c346a` only to confirm the red-state claim
in the `1b1d2051` refutation above, and found nothing wrong with it: it touches neither
production file, which is exactly what `809841c8` says. **No defect to report in this
section.**

## What I verified

- `cd frontend && npx tsc -b` - **exit 0**.
- `cd frontend && npx vitest run` - **164 test files, 1817 tests, all passing**, 148.65 s.
  Matches the caller's stated baseline exactly. Nothing red, so the caller's "if anything
  is red that is the first finding" does not fire.
- `npx vite-node` against the real `cardPlacement.ts` and the real `hitIndex.ts` - the
  numbers under F3 and under the operator section.
- A node probe of the shipped `zustand/esm/middleware.mjs` `persist` path - output under F1.
- A node probe of optional-call argument evaluation - counts under the attack-4 refutation.
- `git show --name-only` over all 18 commits; `git show` on `1b1d2051`, `ca732765`,
  `c85d158a`, `809841c8`.
- Grep over all of `frontend/src` for `setChartType` / `setWheelMode` / `setMarketClosed`,
  for `bar` in the marker tests, and for `pushHit` call sites.
- Scripted comment-block, comment-ratio, emoji and non-ASCII scans over the sprint diff.

**What I could not check.** I did not benchmark the duplicate `getBoundingClientRect()`
in F6, so its cost is reasoned and not measured. I did not run any mutation myself,
because this review is read-only with respect to the codebase; every "this mutant
survives" claim above is settled by grep or by reading the arms, not by applying the
mutant. F2, F5, F6 and F7 are all latent until the MH6b hook installs a sink, so none of
them could be observed end to end at this revision.

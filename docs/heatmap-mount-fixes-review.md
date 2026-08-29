# Heatmap mount FIXES review

Adversarial review of the 16 fix commits (sets A-E) implementing the accepted findings of
`docs/heatmap-mount-review.md`. Pinned revision: `92195eb5f037a90ba881cb6467b336d5fbe7db1a`.

```
STATUS: adjudicated
LAST UPDATED: 2026-08-29, ADJUDICATION section appended at the bottom by the main session at
  xhigh. F1, F3, F4 and F5 accepted; F2's calibration error accepted and its severity REFUTED on a
  measurement the leg had no instrument for; all seven refutations accepted. A THIRD 4 Hz loop path
  (MAX_PAGES paging past a 171 hour span) was found during adjudication and is fixed by the same
  structural backstop. Read the ADJUDICATION section, not the finding bodies, for what is being
  implemented.
LAST UPDATED (leg): all five findings written up, the deferral and scope axes run, the cull stated
TOOLS: Bash is DEAD in this environment. `echo "PROBE_OK"` returned empty output, as did
  `git rev-parse HEAD`, and a third probe after a session boundary on 2026-08-29 returned empty
  again. `Edit` is also disabled in this session, so this file is rewritten whole by `Write` on
  every update. CONSEQUENCE: no test, no build, no mutation pass, no `git show`, no drift check
  could be run. EVERY claim below is ANALYTIC - traced by reading source with `Read` and searching
  with `Grep` - never executed. Read, Grep, Glob and Write all work.
CHECKED: docs/heatmap-mount-review.md (all 15 findings, the adjudication table, and all five
  "where I disagree" re-readings); the PART 1 FIX PLAN sets A-E and the "what this set does NOT do"
  section of tasks/chart-marker-and-column-diagnosis-2026-08-27.md; the DE-42 and DE-43 rows in
  docs/work-inventory.md; fetchPolicy.ts; fetchPolicy.test.ts; heatRegions.ts; heatRegions.test.ts;
  useChartHeatmap.ts; useChartHeatmap.test.tsx; ring.ts; timeWindow.ts; timeWindow.test.ts;
  joinColumns.ts; HeatmapEngine.ts; drawableRegions.ts; drawableRegions.test.ts; regions.test.ts;
  engineTier.test.ts; columnBudget.ts; fetchHeatmapHistory.ts; chart/aggregate.ts;
  chart/engine/view.ts; ChartEngine.getPlotFrame; reDerive.ts constants;
  headless-heatmap.mjs phases 5, 6 and 7; heatmap/repository.py select_tier;
  heatmap/sampler.py emit sites.
CONFIRMED: F1, F4 (blocker); F2 (major); F3, F5 (minor). Details below.
CULL: 12 raw candidates -> 5 verified -> 7 refuted. The seven are listed under "Refuted" and
  "What I checked and found clean" with the reason each died.
NOT CHECKED: ring.test.ts, uploadRange.test.ts, engineWindow.test.ts, mapColumn.test.ts,
  HeatmapDevPage.tsx, headless-heatmap.mjs phases 1-4. Named here so a resume knows they are
  genuinely unread rather than cleared.
```

Findings are ranked most severe first. Identifiers F1..F5 are allocation order, not rank.

---

## CONFIRMED findings

### F1 [BLOCKER] The live-edge history request is still structurally unsatisfiable, so the fetch loop runs at ~3-4 requests per second against production for most of every bar

**Anchor:** `frontend/src/features/heatmap/chart/heatRegions.ts:37` and `:67`, against
`frontend/src/features/heatmap/chart/fetchPolicy.ts:38`.
**Relates to:** original findings 1, 4 and 6, and specifically to the adjudication's own closing
paragraph ("What the leg did not find, added here"), which named this exact composition as *"the
single most important thing to carry into the implementation."* Set A closed the **pad** half and
left the **developing-bar** half open.

**The mechanism, traced:**

1. `ChartEngine.getPlotFrame()` (`frontend/src/features/chart/engine/ChartEngine.ts:518`) returns
   `opens: vb.map((x) => x.time)`. Bar `time` is a bucket **start**
   (`frontend/src/features/chart/aggregate.ts:94`, `bucket = Math.floor(b.time / tfSeconds) * tfSeconds`),
   and the newest visible bar is the **developing** one - explicitly so for 1D
   (`aggregate.ts:120-134`, `buildDailyBuffer`), and by construction for 5M/15M/1H/4H, whose last
   bucket is still accumulating.
2. `heatRegions.ts:37` ends the last run at `opens[b] + tfSec`, i.e. the developing bar's **close**.
   `heatRegions.ts:53-54` then adds `padMs` for the empty right-edge slots.
3. `unionWindow` (`heatRegions.ts:67`) subtracts **only** `last.padMs`. So the fetched
   `req.toMs = (developingBarStart + tfSec) * 1000`, which is in the **future** by
   `tfSec*1000 - elapsed`, up to a whole bar.
4. The server cannot answer for the future. `sampler.py:429-435` emits a stored tier row only when
   its bucket closes (`(now_ms % (period*1000)) + interval >= period*1000`), and `:404-413` emits a
   rolled-over bucket at its own close. So the newest stored column's `ts` is at most ~now.
5. `useChartHeatmap.ts:180` therefore sets `cov.toMs = newestTs` (the reply's newest column), and
   `syncCoverage` (`:132-137`) can only raise it to the newest **live** column's raw `ts`, which is
   `_live_stamp_ms` = now rounded up to 50 ms (`sampler.py:384-391`). So `cov.toMs ~= now`.
6. `fetchPolicy.ts:38` is `if (req.toMs > cov.toMs + cov.periodMs) return true;`. Substituting:
   the clause is TRUE whenever `(barClose - now) > tierMs`.

**Concrete numbers.** `select_tier` (`src/booksmart/heatmap/repository.py:65-75`) picks the smallest
of `TIER_SECONDS = (1, 4, 16, 64, 256)` (`sampler.py:43`) whose bucket count fits the budget, so the
tier is roughly `visibleSpan / maxColumns` and is capped at 256 s.

| chart tf | tfSec*1000 | typical tier | clause true for | duty cycle |
|---|---|---|---|---|
| 1M | 60,000 | 16 s | first 44 s of each minute | ~73% |
| 5M | 300,000 | 64 s | first 236 s of each bar | ~79% |
| 1H | 3,600,000 | 256 s (cap) | first 3,344 s of each bar | ~93% |
| 1D | 86,400,000 | 256 s (cap) | essentially always | ~100% |

**The loop, traced through `scheduleFetch`.** With `needsRefetch` permanently true and the view
unchanged, `useChartHeatmap.ts:222-230` returns early only while `debounce !== null`. `onDebounce`
sets `debounce = null` before calling `fetchOnce` (`:202`), so the very next animation frame falls
through the guard, rewrites `pending` with a fresh `req` object and arms a new 250 ms timer. When
the reply lands, `:195` sees `pending.req !== job.req` (a new object literal every frame from
`unionWindow`) and re-schedules. Net: one `get_heatmap_columns` every ~250 ms plus round-trip
latency, per mounted client, indefinitely. Each one also runs `engine.clear()` (`:169`) and
re-ingests the whole page, so the ring is rebuilt 3-4 times a second.

**Why it is invisible.** The clear and the re-ingest are in the same microtask, so no frame lands
between them and the pane does not flicker. The only symptom is server load and battery, which is
exactly the shape the adjudication warned would ship.

**Why the committed arms do not catch it.** Every fetch-loop fixture uses
`barsFrame(first, count)` (`useChartHeatmap.test.tsx:359-364`), which sets `slots: count`, i.e.
**pad = 0**, and `req.toMs = count * 60 * 1000`. With `count = 15` that is `900,000`, against
`NEWEST_TS = 896,000` and `PERIOD_MS = 64,000`: the overshoot is 4,000 ms, comfortably inside one
period. `fetchPolicy.test.ts:37-43` pins the right-edge clause at `+1,001` / `+1,000` ms against a
`periodMs` of 1,000 - the boundary itself, never a production live edge. So no arm anywhere places
`req.toMs` more than one period past `cov.toMs` and then asserts the loop stops. This is the
"assertion that only holds at a convenient point" trap: the arms prove the clause's *threshold*, and
say nothing about whether the *input* can ever fall under it.

**Also note the inversion this creates.** `:180` gives an **empty** reply `cov.toMs = job.req.toMs`
(the `676fc857` fix), so an empty reply satisfies the window - but a reply with one or more columns
takes `newestTs` and does not. The more data the store returns, the more likely the client loops.
The sixth defect was fixed for `columns.length === 0` and left open for every partial reply.

**Suggested fix.** Take the right edge of coverage from the window that was **asked for** in all
cases, not only the empty one - `toMs: job.req.toMs` unconditionally - and let the left-edge and
span clauses plus the frame-gap detector carry re-fetching, since `syncCoverage` already advances
`cov.toMs` from the ring for the live tail. Equivalently, clamp `unionWindow`'s `toMs` to `Date.now()`
before it is sent. The first is smaller and needs no clock. Either way the new arm has to be a
`req.toMs` several periods past the newest column with an assertion that the request count stops
growing, because that is the case the current fixtures exclude by construction.

---

### F4 [BLOCKER] Finding 5's fix converts a silently emptying pane into a blank pane PLUS the same 4 Hz refetch loop, on any pan far enough off live - and the line that does it is a deviation from the plan's own prescription

**Anchor:** `frontend/src/features/heatmap/chart/useChartHeatmap.ts:137` (the `cov.fromMs` line of
`syncCoverage`, the Set A3 fix for finding 5), composed with
`frontend/src/features/heatmap/engine/ring.ts:126-134` (`write`'s full-wipe branch) and
`frontend/src/features/heatmap/chart/fetchPolicy.ts:37`.
**Relates to:** original finding 5, as re-scoped by the adjudication's *"Finding 5's scenario is
wrong and the defect is real anyway ... the reachable case is a view panned OFF live"*.

This is axis 2 - a defect the fix itself introduced. Before the fix `cov.fromMs` never moved, so the
adjudication's reachable case was a **silent blank pane and nothing else**. After the fix the same
case is a blank pane and an unbounded request loop.

**The mechanism, traced:**

1. Panned off live, the requested window is frozen: `req.fromMs`/`req.toMs` are identical every
   frame, so the span, budget and right-edge clauses of `needsRefetch` are all false.
2. Live columns keep arriving regardless of the view. `useChartHeatmap.ts:251-258` drains the
   mailbox unconditionally and calls `engine.ingest(live)` then `syncCoverage()`.
3. `HeatmapEngine.ingest` (`HeatmapEngine.ts:298`) indexes each live column at
   `absIdxOfClose(ts, tierPeriodMs)`, i.e. at roughly `now / tier`, far ahead of the panned window.
   `lastAbsIdx` jumps to it, so `oldestDrawable()` (`:521-526`) becomes `lastAbsIdx - 2399` and
   walks right past the window's left edge.
4. `syncCoverage:137` then computes `cov.fromMs = max(cov.fromMs, newestTs - 2399 * periodMs)` with
   `newestTs ~= now`, so `cov.fromMs` jumps to about `now - ringSpan`, far above the frozen
   `req.fromMs`.
5. `fetchPolicy.ts:37` (`req.fromMs < cov.fromMs - cov.periodMs`) is therefore TRUE, permanently.
6. The refetch **cannot** satisfy it. `fetchOnce` clears, ingests the history page, and then at
   `:172-174` ingests the live tail joined behind it. `joinColumns` (`joinColumns.ts:37`) keeps
   every live column with `ts > tJoinMs`, and the reply's newest `ts` is in the past, so all of them
   are kept. The first one re-runs step 3 **inside the same `ingest` call**, and `syncCoverage` at
   `:185` re-raises `cov.fromMs` before `fetchOnce` returns. The predicate is true again the moment
   the reply is applied.
7. `finally` at `:195` sees `pending.req !== job.req` and re-schedules. Same 250 ms loop as F1.

**Two regimes, both broken.**

- **Distance to live >= RING_CAPACITY tier columns.** `ring.write:131` takes the
  `delta >= this.capacity` branch and does `slotIdx.fill(-1)`, wiping every generation - including
  the history page written microseconds earlier in the same loop. `resolveTimeWindow` then gets
  `lastAbsIdx = min(windowFirst + windowColumns - 1, newest)` below `firstAbsIdx`, so `count` is 0
  and the pane draws **nothing at all**, forever, while looping at 4 Hz.
- **Distance to live between about `RING_CAPACITY - windowColumns` and `RING_CAPACITY`.** No full
  wipe, but `oldestDrawable` still cuts the window's left portion, so the pane draws only its right
  part and the loop runs identically.

**Concrete numbers.** `columnBudget` (`columnBudget.ts:46`) asks for `plotW * dpr` columns, so a
window is typically 1,200-2,400 tier columns wide and the ring is 2,400. The trigger is
`distanceToLive + windowColumns > 2400`:

| chart tf | visible span | tier | window cols | blank/loop past a pan of |
|---|---|---|---|---|
| 1M, 1,200 bars | 20 h | 64 s | ~1,125 | ~22.6 h back |
| 5M, 1,200 bars | 100 h | 256 s | ~1,406 | ~70 h back |
| 1M, 360 bars | 6 h | 16 s | ~1,350 | ~4.7 h back |

The last row is the one that matters: a 6-hour 1M view scrolled back to yesterday's session is an
ordinary thing for a trader to do, and it lands in the loop.

**The deviation from the plan, which is the decision that was quietly re-made.** The fix plan's A3
(`tasks/chart-marker-and-column-diagnosis-2026-08-27.md:1555-1559`) prescribes:

> recompute `cov.fromMs` and `cov.toMs` from `engine.tsAt(0)` and `engine.tsAt(engine.columnCount - 1)`.
> `tsAt` returns `NaN` for an unwritten slot, so guard with `Number.isFinite` and leave the previous
> value when it is not.

The implementation took `engine.tsAt(engine.columnCount - 1)` for `toMs`, as prescribed, but
**substituted arithmetic for the ring read on `fromMs`**: `newestTs - (RING_CAPACITY - 1) * periodMs`
instead of `engine.tsAt(0)`. That substitution is the whole of this finding. Under the plan's
version the full-wipe regime answers `NaN` at `tsAt(0)` and the guard leaves `cov.fromMs` alone, so
no loop starts. Nothing in the file records the substitution or why it was made, and the plan's
`Number.isFinite` guard - which only earns its place against a ring read - survives at `:133`
guarding a different expression.

**Both versions are wrong, which is why this needs a fix rather than a revert.** The plan's
`tsAt(0)` is `ring.read(oldestDrawable())`, and after eviction that slot is a hole, so it returns
`NaN` and finding 5 goes back to being unfixed (a silently emptying pane). The shipped arithmetic
answers a number in every case, and that number is a lie about what the ring holds whenever the
live tail has jumped past the window. The correct left bound is the oldest index that is both
`>= oldestDrawable()` and actually written - which the engine can compute and neither expression
does.

**The systemic point behind both F1 and F4.** There is no "I just asked for this window and got an
answer" guard anywhere in the loop. `needsRefetch` is the only backstop, `onDebounce` nulls the
timer before firing (`:202`), and `finally` re-schedules on object identity (`:195`), so **any**
predicate clause that stays true after a successful reply is a 4 Hz request loop by construction.
F1 and F4 are two independent ways to make one true. A cheap structural backstop - refuse to
re-issue a request whose `(fromMs, toMs, maxColumns)` triple equals the one that just completed
unless coverage actually changed - would bound both without touching either predicate.

**Why no arm sees it.** `useChartHeatmap.test.tsx` has no arm that ingests a live column whose tier
index is more than a handful of buckets ahead of the history page; `HISTORY_TS` runs to
`NEWEST_TS = 896_000` at `PERIOD_MS = 64_000`, so every fixture sits inside one ring span by three
orders of magnitude. `ring.write`'s `delta >= capacity` branch is reachable in `ring.test.ts` in
isolation, but nothing composes it with `syncCoverage` and the policy. The composition is the
defect and the suite tests the three parts separately. The plan's own M54 mutant ("derive only
`toMs` and leave `fromMs` at the request") cannot see this either: it targets the *absence* of a
`fromMs` derivation, not a wrong one.

**Suggested fix.** `syncCoverage` should not treat the live tail as coverage for a window the live
tail is nowhere near. Two candidates: (a) hold live columns out of the engine while the view is off
live, which is also what makes the ring useful again; or (b) have the engine expose its oldest
*written* index and derive `cov.fromMs` from that, paired with the structural backstop above so an
unsatisfiable window is asked for once rather than forever. Either needs an arm that ingests a live
column `RING_CAPACITY + 1` tier buckets ahead of the page and asserts the request count stops
growing.

---

### F2 [MAJOR] The draw-region cap was calibrated against a worst case two to three orders of magnitude below the one the finding it implements described, and past it the pane goes entirely blank with one console line ever

**Anchor:** `frontend/src/features/heatmap/engine/drawableRegions.ts:19` and `:38`, reached from
`frontend/src/features/heatmap/engine/HeatmapEngine.ts:453-460`.
**Relates to:** original finding 9 (Set D item D1).

**The contradiction, in the two documents' own words.** Finding 9's accepted failure scenario is
`docs/heatmap-mount-review.md:75`: *"Ten thousand sparse 1M bars whose opens differ by 120 seconds
produce ten thousand regions."* The fix's own justification comment, `drawableRegions.ts:16-18`,
is: *"About seven is the worst case at a 168 hour lookback, so this is an order of magnitude of
headroom."* Seven is the count of **session breaks** in 168 hours. It is not the count of regions,
because `heatRegions.ts:31` splits on **any** step that is not exactly `tfSec` - which is what that
module exists to do, and what its own docstring at `heatRegions.ts:6` calls *"a feed hole"*. So the
constant 64 was chosen against a number that describes a different quantity from the one the code
counts.

**The path, traced end to end:**

1. `aggregateBars` (`frontend/src/features/chart/aggregate.ts:88-118`) emits a bar only for a
   bucket that has at least one 1-min row. A bucket with no trade produces **no bar**, so the
   visible-bar series carries a step of `2*tfSec` or more at every hole.
2. `heatRegions` therefore returns `gaps + 1` regions.
3. `drawableRegions` (`:35-37`) filters regions rounding to zero device width, then `:38` returns
   `[]` - not a truncated list - when more than 64 survive.
4. `HeatmapEngine.draw` has already issued `gl.clearColor(0,0,0,0); gl.clear(...)` at `:429-430`,
   **before** it reads `drawable`, so the frame ends fully transparent.
5. `warnedRegionCap` (`:454`) makes the diagnostic a single `console.warn` per engine instance, and
   there is no UI state at all. The pane is indistinguishable from "this product has no heatmap
   data".

**When the filter stops protecting.** The zero-width filter is what keeps the count down at extreme
zoom. It stops helping as soon as one bar is at least one device pixel wide, i.e. when
`slots <= plotW * dpr`. `columnBudget` (`frontend/src/features/heatmap/columnBudget.ts:46`) makes
`plotW * dpr` the column budget, so on a 1,200 CSS px plot at dpr 1 **every** region survives the
filter for any view of up to ~1,200 bars. In that regime the trigger is simply: **65 separate holes
in the visible bars blanks the heatmap.** A hole is any 1-min bucket with no print, and 65 of them
is 0.6% of a 7-day 1M buffer. `view.ts:21-26` opens the chart at 60% of the buffer and `zoomView`
(`:50-57`) clamps only at `n`, so the whole 10,080-bar 1M buffer is reachable by scrolling out.

**Reachability caveat, stated rather than hidden.** I could not run a query - Bash is dead here - so
the *frequency* of 65+ separate holes in a visible window is unmeasured by me. What is established
without a measurement is (a) the code path, which is fully traced above, and (b) that the accepted
finding this fix implements asserts ten thousand regions as its own scenario, which is 156x the cap.
Treat the trigger rate as the open question and the calibration as the finding.

**Why no arm sees it.** `drawableRegions.test.ts` is a good unit test of the function and a
complete blind spot for this: every fixture derives its length from `MAX_DRAW_REGIONS` itself
(`:23-24`, `:43`, `:47`, `:53`), so the arms prove the constant is *applied* and can never see
whether it is *right*. `:57-63` acknowledges this and substitutes `expect(MAX_DRAW_REGIONS)` to be
between 16 and 256, which is a range check on a hand-written number, not a check against the
producer. Nothing anywhere runs `heatRegions` over a realistic `PlotFrame` and asserts how many
regions come out. The headless gate does not cover it either: `frontend/scripts/headless-heatmap.mjs`
phase 5 (`:543-671`) drives exactly **two** regions.

**Suggested fix.** Two parts, and the first is the cheap one. (1) Replace the range assertion with
an arm that feeds `heatRegions` a `PlotFrame` built from a bar series with a realistic hole density
and asserts the region count against the cap - that arm is what turns 64 from an assertion into a
measurement, and it is the only thing that would have caught this. (2) Past the cap, **coalesce**
rather than fail closed: merging two adjacent regions costs at most the time error across the gap
between them, which at these widths is under a device pixel, and it is strictly better than
drawing nothing. If fail-closed is kept as a deliberate call, it needs a visible UI state, because
one `console.warn` per mount is not a signal any trader will see.

---

### F3 [MINOR] The texture-limit refusal leaks the WebGL2 context it just created, defeating the dispose fix landed in the same set

**Anchor:** `frontend/src/features/heatmap/engine/HeatmapEngine.ts:271-285` against `:503-519`.
**Relates to:** original finding 11 (Set D item D4) colliding with Set E item E3 (finding 15).

**The mechanism.** The constructor at `:271` calls `canvas.getContext('webgl2', ...)`, which on a
conforming device **succeeds** and allocates a real context. `:275` then discards it:

```ts
this.gl = gl !== null && textureLimitOk(limit) ? gl : null;
```

`textureLimitOk` (`:167-168`) requires `maxTextureSize >= Math.max(RING_CAPACITY, TEX_ROWS)` =
`max(2400, 2048)` = **2,400**, against WebGL2's guaranteed minimum of 2,048 -
`regions.test.ts:152-153` pins exactly that case. So on such a device the engine holds `this.gl =
null` while a live context exists on the canvas.

`dispose()` (`:503-511`) then reads the same field as its discriminator:

```ts
const gl = this.gl;
if (gl === null) {
  return;
}
...
gl.getExtension('WEBGL_lose_context')?.loseContext();
```

so `loseContext()` is never called and the context survives until GC. That is precisely the failure
the same set's own comment at `:516-518` names: *"Without this the context lives until the GC runs,
and a browser caps how many exist at once, so a remount cycle exhausts them."*

**Failure scenario.** A device reporting `MAX_TEXTURE_SIZE` of 2,048 (a conforming WebGL2
implementation; low-end integrated and mobile GPUs do report this). Mount the chart; the engine
warns once and draws nothing, as intended. Now change timeframe, product, or let `tickSize` resolve:
`useChartHeatmap`'s effect dep array (`useChartHeatmap.ts:296-306`) carries all three, so the effect
tears down and re-runs, `engine.dispose()` returns immediately, and a second live context is
created. After ~16 such cycles Chrome evicts the oldest contexts in the renderer, which reaches
**other** canvases in the page, not only the heatmap's.

**Why the fix's own reasoning missed it.** `:273-274` says the check is made *"the way jsdom already
is"*, and that analogy is the error: under jsdom `getContext` returns `null`, so there is nothing to
release, while here there is. `this.gl === null` was a sound proxy for "no context exists" until
this commit gave it a second meaning, "a context exists that we refuse to use".

**Why no instrument sees it.** `regions.test.ts:194-202` drives the refusal with a fake context and
asserts only the warn and `debugSample(0) === null`; it never calls `dispose`, and a jsdom fake has
no `WEBGL_lose_context` to observe anyway. `headless-heatmap.mjs` phase 6 (`:674-721`) is the arm
that *would* see a leak - it churns 32 mount cycles and checks the pane still draws - but it runs on
a real GPU whose `MAX_TEXTURE_SIZE` clears 2,400, so it never enters this branch.

**Suggested fix.** Keep the refused context in a separate field and release it in `dispose`, or
simply call `gl.getExtension('WEBGL_lose_context')?.loseContext()` on the local `gl` at the point of
refusal in the constructor (`:276-281`), immediately after the warn. The second is one line and
needs no new state. An arm is available: extend the `regions.test.ts` fake to record
`getExtension('WEBGL_lose_context')` and assert it is asked for on the refusal path.

---

### F5 [MINOR, scope drift rather than a bug] Finding 2's accepted second half - the sub-period phase - was silently replaced by a different second half in the fix plan, and nothing records the substitution

**Anchor:** `frontend/src/features/heatmap/engine/timeWindow.ts:91-117` (`resolveTimeWindow` returns
no phase) and `frontend/src/features/heatmap/engine/HeatmapEngine.ts:435-446` (no phase uniform),
against `tasks/chart-marker-and-column-diagnosis-2026-08-27.md:1618-1627`.
**Relates to:** original finding 2, which the adjudication promoted to **BLOCKER** and accepted at
`docs/heatmap-mount-review.md:152` explicitly as *"ACCEPT, both halves"*.

Finding 2's smallest fix (`:22`) is two clauses joined by "and":

> Give bucket closes their own index calculation, `ceil(ts / period)-1`, **and pass the small
> sub-period start phase and duration to the shader so partial first and last buckets retain their
> real widths.**

The first clause shipped. The second did not, and the substitution happened **in the fix plan, not
in the implementation**: plan section B1's paragraph headed *"Second half, same finding"* is about
`windowColumns` being computed from the duration alone, which is a different property (the bucket
*count* at the edges) from partial buckets retaining their real *widths*. The implementation
executed the plan faithfully; the decision was re-made one level up and nothing flags it. Attributing
it correctly matters, because a reader checking the tree against finding 2 will otherwise look for
the implementer's mistake and not find one.

**The residual error, bounded.** With `phi = fromMs - windowFirst*p` and
`psi = (windowLast+1)*p - toMs`, both in `[0, p)`, the time drawn at pixel fraction `w` across a
region is off by `Error(w) = -phi + w*(phi + psi)`, so `|Error| < p` and the pixel error is
`|Error| * W/S` with `S ~= N*p`, i.e. **bounded by one heatmap column**. `columnBudget` asks for one
column per device pixel and the tier ladder is 4x-spaced, so that is 1 to 4 device pixels.

**Why it is a finding at MINOR rather than nothing.** The residual is at the data's own resolution
and is not worth code. What is worth recording is that an accepted half of a BLOCKER was replaced
with no note, so the substitution is invisible to anyone auditing the fix against the finding.

**Suggested action.** Not a code change. Record the call - "finding 2's phase clause was replaced by
the `windowColumns` correction: the residual is bounded by one column, which is the data's own
resolution" - in the sets A-E notes, or in part 1's `Dnnn` row, which is written at the close anyway.

---

## Refuted / considered and dropped

Recorded with the reason, per the standing rule that a finding is never deleted.

### R1 - `fetchTail` is not emptied on the tick-size-mismatch return or in `catch` - REFUTED

`useChartHeatmap.ts:165` returns before `fetchTail = []` at `:173`, and the `catch` at `:186-192`
does the same, so a failed request leaves the accumulated live columns in the buffer. I expected
either unbounded growth or a duplicate ingest. Neither survives:

- **Growth is bounded by one request.** `tick()` only pushes when `inFlight` (`:253-254`), and after
  a failure `cooldownUntil` (`:156`, `:191`) makes `scheduleFetch` return at `:212` for 5 s, so no
  new request is in flight and nothing is appended.
- **The carry-over is correct, not a duplicate.** The next successful reply runs `engine.clear()`
  first (`:169`), so those columns have to be re-supplied, which is what `[...fetchTail, ...drain()]`
  at `:172` does. `joinColumns(reply.columns, live, newestTs)` then drops any at or below the reply's
  newest `ts`, so a stale tail cannot land behind the page.
- Ordering holds: `fetchTail` was appended in ascending `ts` and `drain()` returns strictly newer.

Retaining the tail across a failure is the better behaviour, not a defect.

### R2 - `syncCoverage` uses the oldest column's CLOSE as the coverage left edge, one period short - REFUTED

`useChartHeatmap.ts:137` sets `cov.fromMs = max(cov.fromMs, newestTs - (RING_CAPACITY-1) * periodMs)`.
Since `newestTs` is a bucket **close**, that expression is the oldest addressable column's *close*,
one period later than its bucket start, so coverage looks one period narrower than it is. I expected
the left-edge clause to fire a period early. It does not: `fetchPolicy.ts:37` grants exactly one
period of slack (`req.fromMs < cov.fromMs - cov.periodMs`) and the two cancel exactly - the clause
fires precisely when `req.fromMs` falls before the oldest bucket the ring can address. Correct as
written. (The *other* problem with this same line is real and is F4; it is not this one.)

### R3 - The sub-period phase residual is a rendering defect - REFUTED as a defect, PROMOTED as scope drift

Bounded by one heatmap column, which is the data's own resolution, so there is no alignment to
recover. Survives only as the record-keeping half, which is F5.

### R4 - Set A's 1D clamp at `heatRegions.ts:37` could produce an inverted or overlapping region - REFUTED

`Math.min(opens[b] + tfSec, nextOpen)` can only shorten a region, and `opens` is ascending by
construction (`aggregateBars` walks an ascending buffer and `normalizeBarRows` sorts), so `nextOpen
> opens[b]` always and `end > fromMs`. The 25-hour case is deliberately left long, which the comment
at `:33-35` states and `heatRegions.test.ts` pins. An inverted window would in any case resolve to
`count = 0` at `timeWindow.ts:99-106` rather than draw wrongly.

### R5 - The zero-device-width filter leaves comb-shaped holes in the pane - REFUTED

Region x-ranges are contiguous: `x1` of run k is `((b+1)/slots)*plotW` and `x0` of run k+1 is
`(a/slots)*plotW` with `a = b+1`, so they are equal. A region failing
`Math.round(x1*dpr) - Math.round(x0*dpr) > 0` covers no whole device pixel, so drawing it would
produce nothing. The filter is sound. (The **cap** in the same function is F2.)

### R6 - `tsAt(-1)` on an empty engine crashes or poisons coverage - REFUTED

`engine.tsAt(engine.columnCount - 1)` is `tsAt(-1)` when the engine is empty. `ring.read(-1)` gives
`slot = -1`, `slotIdx[-1]` is `undefined`, `undefined !== -1`, so it returns `null` and `tsAt`
returns `NaN`. `syncCoverage:133` guards on `Number.isFinite` and returns. No crash, no poison.

### R7 - `engineTier.test.ts`'s fake-context arms pass vacuously under jsdom - REFUTED

They discriminate. `withContext` mocks `getContext` to return a non-null fake, so without the limit
gate the refusal arm would reach `initGl` and throw `'WebGL2 refused to create a program'` rather
than pass. `:204-208` is the explicit control that proves the throw is what the limit stopped.
Mutating `>=` to `>` is killed by `:160-162`; dropping the `Math.max` is killed by `:152-153`.

---

## The other two axes

### Axis 4 - the refutations, and the two deferrals

The adjudication refuted nothing (15 raw, 15 accepted), and says so itself as a weak result, so
there are no refutations to check. In their place I checked the two recorded deferrals and the two
corrected scenarios.

- **DE-43 (finding 13, per-run fetching) is sound.** Its reasoning is that per-run requests replace
  `fetchHeatmapHistory`'s one-call-and-page shape and are larger than the whole fix set, which is
  the layered-growth rule applied correctly, and it explicitly **rejects** predicting the tier
  client-side, which is the right call: `select_tier` is the server's and the client's only lever is
  the budget. E1 raising the budget on a widened plot is the whole of what the client is allowed to
  do. The gate ("the live look") is real and produces its own evidence.
- **DE-42 (liquidity-zone lines) is sound as a deferral** and is an operator decision about a
  product surface, so it is not mine to argue. The register row itself records the process failure
  honestly (D462 cited a row that did not exist).
- ⚠️ **Both gates are "the live look", and F1 and F4 land on that gate.** A deployed mounted heatmap
  that is looked at is exactly the condition under which the two request loops run against
  production, at ~4 requests/second per open client, and under which F4 makes the panned-back look
  blank. The look that DE-42 and DE-43 are waiting on should not be taken until F1 and F4 are
  closed, or it will be a look at a broken surface and will produce a wrong verdict on both rows.
- **Finding 3's narrowing** (first fetch loses live columns by design; the defect is every fetch
  after) is correct against `useChartHeatmap.ts:169-174`, and Set C's `fetchTail` implements it.
- **Finding 5's correction** (the reachable case is a view panned off live) is correct, and it is
  the case F4 shows the fix mishandles.

### Axis 5 - scope and residue

Clean, with one exception already filed as F5.

- All 15 findings map to a plan item; the plan's own "what this set does NOT do"
  (`:1824-1834`) names E2/DE-43 as the single accepted finding not implemented, keeps the
  boot-lateness item as a stated finding with its fix located outside part 1's scope, and defers
  part 1's `Dnnn` row to the close. That is a complete and honest residue statement.
- No unasked-for behaviour shipped that I found. `drawableRegions.ts` as a new module is justified
  by the jsdom constraint (D1's logic had to leave `draw` to be testable at all), and
  `textureLimitOk` is exported for the same reason.
- The plan's own deviations are recorded in the STATUS block (three D-set mutants replaced, two E1
  mutants replaced, D1's red-arm prescription wrong, A3's prescription corrected). The A3 correction
  as recorded does **not** cover the `tsAt(0)` substitution in F4, which is the one deviation with no
  written trace.
- Two mutation-pass caveats carried in the STATUS block are worth repeating because they weaken the
  "no survivors" claim rather than supporting it: the headless gate flaked twice with
  `CONTEXT_LOST_WEBGL` and *"passes the clear arm VACUOUSLY, so a red proved on such a run is
  worthless"*, and Set E's mutant numbers collided with Set D's. Neither is a defect in the code.

---

## What I checked and found clean

- **`ring.ts` close/floor split (Set B).** `absIdxOfClose` is used on both write paths
  (`ring.ts:125`, `HeatmapEngine.ts:298`) and `absIdxOf` (floor) only for the window's LEFT edge in
  `resolveTimeWindow:97`, which is the correct pairing for a half-open `[fromMs, toMs)` window over
  buckets whose `ts` is a close. `windowLast = ceil(toMs/p) - 1` at `:98` is right on the boundary
  case: `toMs` exactly on a grid line selects the bucket that ends there, not the one after.
- **`heatRegions.ts:37` (Set A, finding 8).** Closes the 23-hour DST overlap, correctly leaves the
  25-hour case long. See R4.
- **`HeatmapEngine.draw:429-433` (Set D, finding 14).** The clear is genuinely ahead of the
  `lastAbsIdx === null` return and ahead of the region loop, so an empty replacement blanks the
  canvas deterministically. Headless phase 7 pins it with a real context.
- **`HeatmapEngine.draw:461-468`.** The held window is saved before the region loop and restored
  after, and the viewport is reset to full at `:468`. Headless phase 5 asserts the restore.
- **`useChartHeatmap.ts:155-166` (Set D, finding 10).** The tick-size compare is genuinely before
  `engine.clear()` and the ingest, sets a cooldown, and warns once. Fails closed as adjudicated.
- **`useChartHeatmap.ts:246` (Set C, finding 7).** `> engine.columnPeriodMs` is the correct
  one-period form, and reading the period off the engine rather than a constant means it tracks a
  re-base.
- **`fetchPolicy.ts:41` (Set E, finding 12).** The budget clause is one-sided by design and the
  reasoning holds: a narrower plot is already served a finer grid than it can draw. The plan's note
  that the two-sided compare is an equivalent mutant is correct - `Math.abs` against a 1.5 ratio
  cannot fire on a shrink.
- **`joinColumns.ts`.** The `<= tJoin` / `> tJoin` partition is exhaustive and matches the server's
  `(from, to]`. Ascending order is preserved without a sort.
- **`columnBudget.ts`.** `MAX_COLUMNS = min(4096, RING_CAPACITY)` derived rather than written out,
  `null` before layout rather than a fallback, `ceil` on the device width. Correct and well argued.
- **`engineTier.test.ts`** as a whole is a good file: the `clear` arms read the ring rather than the
  two indices, the backwards guard has both its control arms, and the jsdom gap in the `draw` arms
  is stated rather than dressed up.

---

## Verdict

**fix-first**, and then **escalate the close to `opus-reviewer` at max**. Two blockers (F1, F4) both
put an unbounded ~4 Hz request loop on production from every mounted client, and F4 also blanks the
pane on an ordinary pan. Separately, this change is a whole-plan close (16 commits, sets A-E,
closing the part 1 fix plan) on a surface that reaches the live TLS edge through `frontend/dist`, so
the final gate applies to the close on its own terms once F1 and F4 are fixed.

**Cull: 12 raw -> 5 verified -> 7 refuted.**

**What I could not verify.** Everything here is analytic. Bash was dead for all three probes, so no
test ran, no build ran, no mutation was applied, and no `git show` confirmed the working copy against
`92195eb5`. The specific claims that most want a mechanical check before being acted on: F2's trigger
frequency (needs a query for hole density in the visible bar series), and F4's two regimes (needs the
vitest arm described in its fix note, which would settle it in one run).

---

# ADJUDICATION

Written 2026-08-29 at `xhigh`, against the working copy, which is byte-identical to `92195eb5` for
every file named here. Each finding was re-derived from the source rather than taken on the leg's
word, because the leg itself reports that it executed nothing.

⚠️ **The one claim the leg could not check, I measured, and it moves a severity DOWN.** See F2.

| id | leg's rank | verdict | action |
|---|---|---|---|
| F1 | blocker | **ACCEPT** | one line at `useChartHeatmap.ts:180` |
| F4 | blocker | **ACCEPT, root cause re-scoped** | filter the live drain to the drawn window; neither of the leg's two candidates as written |
| F2 | major | **ACCEPT the calibration error, REFUTE the severity** | measured 10 to 16 gaps where the finding assumed thousands; raise the cap on the measurement and add the producer-side arm |
| F3 | minor | **ACCEPT** | one line at the refusal site |
| F5 | minor | **ACCEPT as a record** | part 1's `Dnnn` row, no code |
| R1 to R7 | refuted | **ACCEPT all seven refutations** | none |

## F1, accepted

Re-derived. `heatRegions.ts:49-55` adds `padMs` for the empty right-edge slots and `unionWindow:67`
subtracts exactly that, so `req.toMs` lands on the **developing bar's close**, which is in the future
by the bar's unelapsed remainder. `select_tier` (`src/booksmart/heatmap/repository.py:65-75`) is the
smallest tier that fits the budget else the largest, so `cov.periodMs` is far under one bar at every
timeframe, and `fetchPolicy.ts:38` stays true for most of every bar. The loop closes as the leg
traced: `onDebounce:202` nulls the timer before firing, so the next frame passes the dedup guard at
`:222-230` with a fresh object literal, and `finally:195` re-schedules on object identity.

**Fix taken:** `toMs: job.req.toMs` unconditionally at `:180`. It is the smallest correct change and
it makes the record consistent, since `cov.fromMs` and `cov.spanMs` are already the window that was
ASKED FOR rather than what came back. The empty-reply special case that `676fc857` added then
disappears into the general rule, which is the tell that the general rule is the right one.

## F4 - ACCEPT, with the root cause re-scoped

Re-derived, and `useChartHeatmap.ts:251-258` is worse than the finding says: the drain runs
**before** `getPlotFrame`, so at the moment it ingests, the tick does not yet know what window it is
about to draw. Every step holds. Live columns are ingested whatever the view, `syncCoverage:137`
raises `cov.fromMs` off a `newestTs` that the live tail has pushed to ~now, the left-edge clause goes
permanently true, and the refetch cannot answer it because `joinColumns` re-injects the same live
tail inside the same `ingest`.

⚠️ **Neither of the leg's two candidate fixes is taken as written, and its option (b) does not close
the loop at all.** Deriving `cov.fromMs` from the oldest *written* index makes coverage TRUTHFUL, and
a truthful coverage still says the ring no longer holds the window, so the clause still fires and the
refetch still cannot satisfy it. It needs the backstop below to terminate, which the leg says itself.

**Fix taken, which is its option (a) stated as an invariant:** the ring holds the window being drawn,
so a live column newer than that window's right edge is dropped rather than ingested. One-sided on
purpose, the same shape as E1: a column OLDER than the window is already handled by the backwards
guard and cannot evict anything. The filter applies at both entry points, the frame drain and the
`fetchTail` join in `fetchOnce`, or step 6 re-opens it.

🔑 **A THIRD loop path, found while adjudicating, which is why a structural backstop is taken as
well.** `select_tier` falls back to the LARGEST tier and lets the server truncate, and
`fetchHeatmapHistory:160` then pages up to `MAX_PAGES = 8`. At a 2,400 budget a window wider than
`2400 * 256 s`, which is **171 hours**, truncates, so up to 19,200 columns are ingested into a
2,400-column ring. The ring evicts, `cov.fromMs` legitimately rises above `job.req.fromMs`, and the
left-edge clause is permanently true through no defect in either F1's or F4's mechanism. A 1D or 4H
chart showing more than about seven days reaches this by simply turning the toggle on.

**So the common root cause is not any one clause.** `needsRefetch` is the only thing standing between
the frame clock and the wire, and **any** predicate that survives its own satisfying reply is a 4 Hz
loop by construction. The backstop is therefore taken as its own fix: refuse to re-issue a request
whose `(fromMs, toMs, maxColumns)` triple equals the one that just completed, while `cov !== null`.
It bounds all three paths to one wasted request, and it self-invalidates correctly, because the two
cases that legitimately re-ask the same window both clear `cov` or the cooldown first: the frame-gap
detector nulls `cov` (`:246-248`), and an error leaves the triple unrecorded.

## F2, a real calibration error under a severity that does not survive measurement

**The calibration error is real and is exactly as stated.** `drawableRegions.ts:16-17` justifies 64
with *"about seven is the worst case at a 168 hour lookback"*, and seven is the count of session
breaks. `heatRegions.ts:31` splits on **any** step that is not exactly `tfSec`, which its own
docstring calls a feed hole. The number describes a different quantity from the one the code counts,
and it is the reasoning a future reader would use to change the constant.

⚠️ **The severity does not survive measurement.** Measured 2026-08-29 against the production
Timescale, gaps being any consecutive pair of `public.minute_bars` rows not exactly 60 s apart:

| instrument | newest 1,200 bars | newest 10,080 bars (the whole 7-day 1M buffer) |
|---|---|---|
| GCZ6 | **0 gaps** | **10 gaps** |
| ESU6 | 1 gap | 16 gaps |
| NQU6 | 1 gap | 16 gaps |

So the realistic worst case on the intraday timeframes is **16 regions against a cap of 64**, a 4x
margin, and the finding's own "ten thousand regions" scenario is not reachable on this tape.
(`GCQ6` returns 430 bars and 191 gaps and is the RETIRED front month, residue of the roll rather than
anything a chart draws.) The leg named this as its open question and was right to; it simply had no
instrument.

🔑 **What the measurement does NOT clear is the 1D timeframe, and that is a latent cliff rather than
a live one.** On 1D every weekend is a step of three days, so `heatRegions` splits at each one and
the region count is about 4.3 per month of view. At 64 the pane blanks past roughly 15 months of
daily bars. The store holds about one month today, so it is unreachable now and becomes reachable
with nothing but the passage of time, which is the worst way for a cliff to arrive.

**Fix taken:** raise `MAX_DRAW_REGIONS` to **512**, replace the wrong justification with the measured
one, and add the arm the leg correctly identified as missing, which runs `heatRegions` over a
realistic hole density and asserts the count against the cap. 512 is not arbitrary: the zero-width
filter already bounds survivors at the plot's device width, since regions are contiguous and a
survivor is at least one device pixel, so the natural ceiling is 1,200 to 2,560 and the cap's only
job is to sit below it while clearing every reachable case. 512 clears the measured intraday worst
case by 32x and the 1D weekend structure for about ten years of tape.

**Fail-closed is KEPT**, against the leg's suggestion to coalesce. Merging is only safe across a
narrow gap: the leg's "under a device pixel" argument is true of a feed hole and false of a weekend,
which is the case that actually produces the count, so coalescing would trade a blank pane for a
silently misaligned one. Blanking a pane that has become unreachable at 32x margin is the right
trade, and a UI state for it is product surface, not mine.

## F3, accepted

Re-derived at `HeatmapEngine.ts:271-284` against `:503-519`. The constructor allocates a real context
at `:271` and `:275` then discards the REFERENCE, not the context; `dispose:509` uses the same field
as its discriminator and returns before `:518`. The diagnosis of why is right too, and is the
transferable part: `this.gl === null` meant "no context exists" until this commit gave it a second
meaning, "a context exists that we refuse to use".

**Fix taken:** release it at the point of refusal, one line beside the warn. Its arm extends the
existing `regions.test.ts` fake to record the `WEBGL_lose_context` request, which is the only
instrument that can see it, since the headless gate runs on a GPU that clears the limit and never
enters the branch.

## F5 - ACCEPT as a record, no code

Correct, including the attribution: the substitution happened in the fix PLAN, not in the
implementation, so there is no implementer error to find. The residual is bounded by one heatmap
column, which is the data's own resolution. It goes in part 1's `Dnnn` row as an eighth correction.

## R1 to R7, all seven refutations accepted

Spot-checked R2 and R6, which are the two that would have been expensive to get wrong, and both hold
as argued. R2's cancellation is exact: `fetchPolicy.ts:37` grants one period of slack and the close
is one period late, so the clause fires precisely at the oldest addressable bucket.

## Two process points, which are the operator's and not mine

1. **The leg recommends escalating the close to `opus-reviewer` at max.** That contradicts the
   standing 2026-08-28 ruling of ONE deep leg per section plus one fixes leg, which I recommended and
   the operator took specifically so the cycle terminates. Surfaced, not acted on.
2. **The live look must not be taken before F1 and F4 are closed.** Both DE-42 and DE-43 are gated on
   it, and a deployed mounted heatmap being looked at is exactly the condition under which the loops
   run. Recorded here and carried to both rows.

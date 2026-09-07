# Heatmap continuity and price-axis scaling: brief for the Codex planner

STATUS: **BRIEF WRITTEN, PLAN NOT STARTED.** This file is the input to a planning
        run by gpt-astra through Codex. It is evidence and constraints, not a
        plan, and it deliberately takes no design decision that belongs to the
        plan. Nothing is built and nothing is deployed off it.
LAST UPDATED: 2026-09-07, written by the Claude session after a read-only
        investigation of the render path.
DONE:
  - Located both mechanisms in the shipped code and cited them by identifier.
  - Established that the operator's two complaints touch one file each, and that
    the second one reverses part of a decision the operator's own request drove.
NEXT:
  - 🚀 **DISPATCHED 2026-09-07. Codex `gpt-6-astra` at `model_reasoning_effort=max`,
    read-only sandbox, running in the background.** Logged here before the answer
    comes back, because an agent that is running is the one kind of state an
    interruption destroys with no trace in git.
    - **command:** `codex exec -m gpt-6-astra -c model_reasoning_effort=max
      -s read-only -o tasks/heatmap-continuity-2026-09-07.md -` with the prompt
      on stdin from the session scratchpad as `codex_heatmap_plan_prompt.txt`.
      `max` is the routing rule for a planning leg; `ultra` sits above it and is
      not used here.
    - **report path:** `tasks/heatmap-continuity-2026-09-07.md`. The sandbox is
      read-only, so the file is written by the CLI's `-o` from the final message
      rather than by the model.
    - **the commit it reads:** `32a6b839` on `main`. Findings cite lines against
      that revision, so resolve a citation with `git show 32a6b839:<path>` and
      not by opening the working copy, which moves.
    - **scope given:** this brief, `AGENTS.md`, `tasks/heatmap-zoom-bins-2026-09-04.md`
      and the D500 row, plus free rein to read the rest of the tree. It is told
      the brief is evidence and not a specification, and that a rejected option
      carries the same evidence bar as an accepted one.
    - **the command that says whether it left anything behind:**
      `ls tasks/heatmap-continuity-2026-09-07.md`, and the background job's own
      transcript in the session scratchpad.
  - Read the plan when it lands, gate it, and take it to the operator. Do not
    start building off it before that.
DECIDED:
  - The planner decides the fix. This brief does not choose one, and where it
    names a candidate it says so as a candidate.
OPEN:
  - Which of the four `uUnseeded` sites paints the stripes the operator sees.
    Named as the plan's first measurement below.

---

## 1. What you are being asked to do

You are gpt-astra, planning through Codex. Write an **implementation plan** for
the two changes described in section 2. You are not writing code, and you are
not reviewing anything.

Write the plan to `tasks/heatmap-continuity-2026-09-07.md`.

This repository leaves the hard reasoning to the planner on purpose. The
investigation below is real and every citation in it was opened, but it stops at
evidence. The shape of the fix, the order of the work, the tests, and the
tradeoffs are yours to decide.

Read `AGENTS.md` first. It is the operating contract for this repository and the
plan is held to it.

## 2. The two requests, in the operator's words

> those vertical grey areas are making the heatmap hideous, I want it to be
> continuous.

> I noticed a different approach to our scaling and zooming issue for heatmap
> from observing how its done in bookmap

and then, of the two Bookmap screenshots:

> it looks like zooming out doesnt combine levels that are close to each other,
> levels just look closer together cause the price scale is changing, this makes
> it look smooth when its zoomed out and in. I want us to implement this in our
> own project.

Three screenshots came with them, and they are on disk:

| File | What it shows |
|---|---|
| `docs/Screenshots/Screenshot 2026-09-07 154752.png` | Our terminal, NQ 1m, roughly 11:56 to 13:55. The grey vertical bands are the first complaint. |
| `docs/Screenshots/Screenshot 2026-09-07 155344.png` | Bookmap, two panes at different zooms, side by side. |
| `docs/Screenshots/Screenshot 2026-09-05 120855.png` | Bookmap zoomed, showing thin levels that stay smooth. |

The second request is a **product observation about a competitor**, not a
prescription of a mechanism. Read it as the outcome the operator wants: the map
stays smooth at every zoom, and compressing the price axis makes levels sit
closer together rather than merging into blocks.

## 3. Evidence: the grey vertical bands

### 3.1 The colour is `uUnseeded` and its value is known

`frontend/src/features/heatmap/engine/palettes.ts:65-70` sets the dark ground
set:

```
ground:   [0.02, 0.02, 0.03]
unseeded: [0.13, 0.13, 0.16]
scar:     [0.34, 0.06, 0.12]
```

`unseeded` is RGB(33, 33, 41), a neutral dark grey, and the headless gate hard
codes the same triple at `frontend/scripts/heatFixture.mjs:57`. `ground` is near
black and `scar` is a dark maroon. **Mechanism.** A full height grey column is
`uUnseeded`; it is not `scar` and it is not `ground`.

### 3.2 Four code paths paint it, and only one of them fits the picture

All four are in the fragment shader in
`frontend/src/features/heatmap/engine/HeatmapEngine.ts`:

| Site | Condition | Shape it draws |
|---|---|---|
| `:100-102` | `k < 0 \|\| k >= uCount`: the chart's window asks for a column the ring cannot answer for | A contiguous run at the left or right edge of a draw region |
| `:113-115` | `row < 0 \|\| row >= uTexRows`: the price is outside the texture | A horizontal band at the top or bottom |
| `:119-121` | `meta.g == scar`: the slot is `null`, so the column never arrived | Full height, but maroon |
| `:123-125` | `meta.g == empty`: the column carries `FLAG_UNSEEDED` or `FLAG_NO_MID` | **Full height grey, interior to the plot** |

The bands in the screenshot run the full height of the pane and sit in the
middle of the plot with data on both sides, which fits the last row and no
other. **Observed, from the screenshot, and it is a hypothesis rather than a
measurement.** Confirming it is the plan's first step and section 6 says how.

### 3.3 What `empty` means, and why it is probably honest

`frontend/src/features/heatmap/engine/renderState.ts:55` and `:62-70`:

```ts
export const NO_BAND_FLAGS = FLAG_UNSEEDED | FLAG_NO_MID;

export function columnTreatment(slot: RingSlot | null): Treatment {
  if (slot === null) return 'scar';
  if (slot.flags & NO_BAND_FLAGS) return 'empty';
  return slot.flags & UNCONFIRMED_FLAGS ? 'unconfirmed' : 'normal';
}
```

`FLAG_UNSEEDED` means the order book had been reset and no snapshot image had
arrived since. `FLAG_NO_MID` means the book had no mid to centre a band on.
Neither is a rendering bug on its own. **Mechanism.**

The coarse rollup is deliberately conservative about the bit.
`tasks/book-persistence-plan.md:6711` rules it:

> UNSEEDED is set only when every source was unseeded; a mixed window sets
> UNCONFIRMED and not UNSEEDED.

So a grey bucket at a coarse tier means every source frame inside it was
unseeded. That points at real dark time in the book rather than at a flag
riding the rollup.

⚠️ **Do not treat that as settled, because this exact class has bitten here
before and the record is one line above the code.**
`frontend/src/features/heatmap/engine/renderState.ts:44-47` says DIVERGED
*does* ride the monotone rollup up the tier ladder, so "a scar here paints over
most of a zoomed-out pane", with the fix cycle in
`tasks/chart-marker-and-column-diagnosis-2026-08-27.md`. One flag was already
found doing what section 3.3 argues this one does not do.

### 3.4 The time axis, so the width of a band means something

`frontend/src/features/heatmap/engine/ring.ts:22-23`: `COLUMN_PERIOD_MS = 50`
and `RING_CAPACITY = 2400`, so the live ring holds 120 seconds.

`src/booksmart/heatmap/sampler.py:43`: `TIER_SECONDS = (1, 4, 16, 64, 256)`.

`src/booksmart/heatmap/repository.py:64-74`: `select_tier` picks the smallest
tier whose bucket count fits the client's column budget, and
`frontend/src/features/heatmap/columnBudget.ts:40-48` derives that budget from
device pixels, clamped to `[200, 2400]`.

**So the width of a grey band in pixels converts to a duration through the
tier**, and the plan should convert it rather than eyeball it. That conversion
is one of the measurements in section 6.

### 3.5 There is a second, independent source of blank width

`frontend/src/features/heatmap/engine/HeatmapEngine.ts:187-199` defines
`DrawRegion`, and the reason given is that the chart's x axis is bar indexed, so
"a closed session occupies no width and one linear window over the whole plot
drifts by the width of every gap". The canvas is drawn as several regions, each
with its own linear time window, through `drawableRegions` at `:789`.

Anything between regions is not drawn at all, and `:752` clears to
`(0, 0, 0, 0)`, which is transparent rather than grey. **Mechanism.** It is
named here so the plan does not attribute a transparent seam to `uUnseeded`, or
the reverse.

### 3.6 The tension the plan has to resolve, and it is a real one

"Continuous" has at least three readings and they are not equivalent:

1. **Paint the gap as ground.** Honest in the sense that it claims no
   liquidity, and it removes the grey. It also makes an unseeded column
   indistinguishable from a genuinely empty book.
2. **Carry the last known column forward across the gap.** Looks like Bookmap
   and reads smoothly. It draws liquidity the system never observed, at a price
   level a trader may act on.
3. **Fix the cause so the gaps stop happening.** The reseed lever exists and was
   proved to work six days ago: `docs/work-inventory.md` D524, and
   `tasks/heatmap-range-colour-2026-09-05.md`. A book that is unseeded can be
   made to re-image on demand.

They are not exclusive. The plan should say which it takes, for which of the
four sites, and what a trader loses under each. ⚠️ **Reading 2 fabricates data
on a liquidity map.** If the plan proposes it, it needs an explicit visual
distinction so a carried column cannot be mistaken for an observed one, and the
operator has to be the one who accepts it. Say so rather than assuming it.

## 4. Evidence: the price axis combines levels today

### 4.1 The mechanism, in three places

`frontend/src/features/chart/engine/priceBins.ts:9-21`:

```ts
export const MIN_ROW_PX = 4;
export const MAX_BIN_TICKS = 64;

export function binTicksFor(pxPerTick: number, minPx: number): number {
  if (!Number.isFinite(pxPerTick) || pxPerTick <= 0) return 1;
  return Math.min(MAX_BIN_TICKS, Math.max(1, Math.ceil(minPx / pxPerTick)));
}
```

`frontend/src/features/heatmap/engine/HeatmapEngine.ts:577-581`:

```ts
get binTicks(): number {
  return binTicksFor(this.canvas.clientHeight / this.priceView.rowSpan, MIN_ROW_PX);
}
```

And the shader consumes it at `:135-144`:

```glsl
int binStart = row - ((row + uBinPhase) % uBinTicks);
float size = 0.0;
for (int i = 0; i < uBinTicks; i++) {
  int r = binStart + i;
  if (r < 0 || r >= uTexRows) continue;
  uvec4 book = texelFetch(uBook, ivec2(r, col), 0);
  size = max(size, float(book.r) + float(book.g));
}
```

**Mechanism.** Every fragment inside one bin resolves to the same `binStart` and
therefore the same colour, so the pane draws blocks `MIN_ROW_PX` CSS pixels
tall. That is what "combining levels that are close to each other" looks like,
and it is the thing the operator is asking to remove.

### 4.2 The price axis is otherwise already the Bookmap model

This matters, because it bounds the work.
`frontend/src/features/heatmap/engine/priceWindow.ts:46-61` maps the pane's
price range onto texture rows:

```ts
rowAtBottom: loPrice / tickSize - viewportBaseTick,
rowSpan: (hiPrice - loPrice) / tickSize,
```

The texture holds one row per tick (`reDerive.ts:22`, `TEX_ROWS = 4096`, with
`BAND_ROWS = 2048` carrying real data per W5). Zoom changes `rowSpan`, which is
how many tick rows are spread over the canvas height. **Mechanism.** Nothing in
the transport, the storage, or the texture merges price levels. The merging is
`MIN_ROW_PX` and only `MIN_ROW_PX`.

### 4.3 The floor is measured in the wrong units

`:580` divides `clientHeight`, which is CSS pixels, while `uResolution` is
device pixels (`:743`, `clientHeight * dpr`). **Mechanism.** On a device pixel
ratio of 2 the drawn block is 8 device pixels tall, not 4, so the effect the
operator is complaining about is twice as strong on a high density display as
the constant suggests.

### 4.4 ⚠️ This reverses part of a decision the operator's own request drove

`docs/work-inventory.md` **D500**, dated 2026-09-04, three days before this
request. Its own header records the operator asking for the opposite outcome:

> the heat lines are too thin at zoom-out (*"thickness must be dynamic and
> dependent on the timeframe"*)

D500 chose `MIN_ROW_PX = 4` in response. **State this conflict in the plan and
do not quietly overwrite it.** The design rules in `AGENTS.md` say an
`_enabled` flag or a mechanism a decision deliberately put there is changed by
changing the decision first, and this is that case.

🔑 **There is a reading under which the two requests are consistent, and the
plan should test it rather than accept it from this brief.** D500's own
measurement says the defect it fixed was not thinness:

> the shader reads exactly one `texelFetch` per output pixel row, so a resting
> wall between two sampled ticks is not dimmed, it is **absent**

At the measured 0.3325 pixels per tick, twelve of every thirteen rows were
unreachable. That is aliasing, and aggregating over the bin genuinely fixes it.
The candidate reading is that **the aggregation is right and the four pixel
floor is the overshoot**: a bin that covers exactly the ticks under one device
pixel drops no level, which is what D500 required, while drawing no block
taller than a pixel, which is what Bookmap looks like. If that holds, the change
is to the floor rather than to the mechanism.

It is a candidate. It is not measured, and the number it turns on is a canvas
measurement that D500 got wrong once already: see section 6.

### 4.5 The blast radius of the constant

`MIN_ROW_PX` is shared. `frontend/src/features/chart/engine/profileBand.ts:80`
and `:374` read it for the volume profile, and the resting band uses a separate
`REST_MIN_ROW_PX = 10` at `priceBins.ts:12` because it prints a size glyph beside
each bar and is bound by the text height. Changing the shared constant moves the
profile too. Giving the heatmap its own floor is a candidate the plan should
weigh against the cost of a third constant.

Consumers that follow the bin and have to stay correct:

- `HeatmapEngine.sampleAt` at `:608-630`, which reports `binLo` and `binHi` to
  the hover readout and reads the bin so the pointer names the level whose
  colour is on screen.
- `binPhase` at `:585-588`, which anchors bins on absolute tick index so a pan
  or a texture re-derive does not re-cut them.
- `MAX_BIN_TICKS = 64`, which bounds the shader loop.

## 5. What the plan must contain

`AGENTS.md` binds all of this. The parts that catch planners out here:

- **A `## Premises` table.** Every load-bearing factual claim gets a row: the
  claim, its label (**measured**, **mechanism**, or **observed**), the command
  or `file:line` that established it, and the date. One row, one claim, one
  label. An inference drawn from a measurement is a separate claim and cannot
  inherit that measurement's label. A claim you cannot evidence moves to OPEN as
  a blocker rather than being softened into prose.
- **A reason for not doing something is a load-bearing claim too.** "We will not
  need that", "that case cannot happen", and "that costs about two of these" all
  carry a decision and all evade the table by construction. Same evidence bar.
- **Red before green, and the red test committed on its own.** The failing test
  goes in first, alone, so the red state is in git history.
- **A prefactor where code has to move.** Do the move first, alone, touching no
  test file. If it forces an edit to an **assert**, that is a change detector and
  the edit is the evidence. An edit to an arrange or to a moved import is not.
- **Every guard gets a mutation, and the mutation goes at the seam the user
  observes, not at the line the test names.**
- **Declare a size on every test.** Small is one process and memory, with no
  socket, subprocess, sleep, database, or wall clock.
- **Do not treat existing work as a work list.** The prose standard and the
  comment budget are forward-only.

## 6. Measurements to take before the plan commits to anything

These are the ones this brief could not take without a browser, and each one
decides something.

1. **Which `uUnseeded` site paints the bands.** The four are in the table in
   section 3.2 and they have different fixes. `frontend/scripts/headless-heatmap.mjs`
   already drives `/dev/heatmap` and already distinguishes the unseeded triple
   from lit pixels, so the instrument exists.
2. **Whether the grey columns carry `FLAG_UNSEEDED` or `FLAG_NO_MID`**, and at
   which tier. Two bits with two different causes, and section 3.3 argues the
   first is honest while the record in section 3.3's warning shows a sibling
   flag that was not.
3. **How much of a normal session is grey.** A band every few minutes is a
   render decision. Twenty percent of the session is an incident, and it belongs
   with the feed work rather than with the shader.
4. **The canvas height and the resulting pixels per tick, on the real chart
   pane.** ⚠️ D500 asserted 1440 here and the canvas was 1362 by 2504, because
   1440 was the viewport and the canvas is the viewport minus the page furniture.
   Its own row records the correction. Measure the canvas.
5. **The frame cost of the shader loop at the proposed bin.** The loop already
   runs per fragment and `MAX_BIN_TICKS` bounds it at 64. A smaller bin makes it
   cheaper, so the expected answer is favourable, and an expected answer is still
   a claim that needs the number.

## 7. Out of scope

- **NQ's band width.** `heatmap_band_rows` is provisional at 2048 and a capture
  on 2026-09-08 settles it. That is `W10` in
  `tasks/post-deploy-measurements-2026-09-01.md` and D524, and it is a different
  axis of the same texture. Do not fold it in.
- **The colour ramp, exposure, gamma, and the volume filter.** Closed as D521 on
  2026-09-05 after a two model council.
- **Server side tiering and the storage format.** Both are reachable from here
  and neither is what was asked for. If the plan finds the cause of the grey is
  server side, say so and stop at the boundary rather than planning across it.

## 8. Repository constraints that have teeth

- **Never run a bare `npm run build`.** `frontend/dist` is bind mounted into the
  running caddy container on the public TLS edge and is served per request, so a
  bare build is live before anyone reviews it, and it breaks the
  `dist.rollback` pairing. Use `npx tsc -b` and `npx vitest run`, which touch
  nothing. Only `scripts/deploy.ps1` may produce a `dist`.
- **Two sessions share this working tree with no branches.** Commits are path
  scoped. Never `git stash`.
- **`docs/` is gitignored.** A report written there needs a matching
  `!docs/<file>.md` line in `.gitignore` or git never sees it.
- **`Dnnn` numbers are allocated in `docs/work-inventory.md` and nowhere else.**
  Take the next one immediately before the edit, not at the start of the task.
- **A recommendation stays with whoever made it.** If the operator accepts one of
  the plan's options, the plan records that as the operator going with a
  recommendation, never as the operator's own decision.

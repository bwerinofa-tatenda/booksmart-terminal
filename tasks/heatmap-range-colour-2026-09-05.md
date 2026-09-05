# Heatmap: vertical range and colour scaling

STATUS: UNDER ADVERSARIAL REVIEW, five work items scoped, no code written yet
LAST UPDATED: 2026-09-05, section 8 written, the review still running
DONE:
  - Located both mechanisms and measured them against production. Nothing committed
    to `src/` or `frontend/` yet. `2c0de33e`.
  - Ledger entry 1.23 written to `docs/market-dynamics-ledger.md` (far book measured
    continuously; per-product resting size distributions). `08b0afd0`.
  - Measured `scale_ref` drift, which the operator asked about after reading the
    above. Section 4. It moves 2.2x to 2.7x across hourly medians over three days.
  - Measured the reference images the operator supplied against our own data.
    Section 7. Persistence is already there, the band is not the blocker, and
    the colour treatment is the whole of it.
NEXT:
  - RUNNING, dispatched 2026-09-05: an adversarial review of this document on
    Fable 5.1 at xhigh, before any code is written. Report path
    `docs/heatmap-plan-review.md`. It is reading this file at `87059f3a` and the
    tree at `09cd0bd7`, so its line citations resolve with
    `git show 87059f3a:tasks/heatmap-range-colour-2026-09-05.md`. Scope: the seven
    attack axes in `.claude/agents/fable-plan-reviewer.md`, aimed at where the plan
    makes the implementer infer rather than read. Did it leave anything behind:
    `ls docs/heatmap-plan-review.md`.
  - Then this document is rewritten as an implementation-grade spec against those
    findings, because the implementer is `opencode/muse-spark-1.3-contributor-free`
    at `--variant xhigh`, whose one graded failure was reading the codebase rather
    than the brief. Every fact it needs has to be in the brief.
  - Then W1, then W3, then W2 and W4 together, which section 7c shows must not be
    split.
DECIDED:
  - Operator took C4 plus C1 (real thermal ramp with orange and red, plus a per
    product gamma contrast control), and R1 (per product band width, ES 2,048,
    GC 4,096, NQ 4,096) with R2 held as the follow on.
  - The recommendation was mine under D298, so the correction in section 5 is mine
    to own: R1's cost is client MEMORY, not wire bytes, and it lands at R1 rather
    than after it.
OPEN:
  - Whether to pay ~79 MB of extra client memory for R1 as accepted, or take the
    band width through row binning instead. Section 5 puts the numbers on both.
  - Whether `viridis` and `inferno` should be extended past their canonical tops.
  - The seven-stop colour values themselves, and the replacement palette invariant
    in section 8. Both are what the operator looks at, so both are the operator's
    call; section 8 measures only that the shipped test cannot survive W1.

---

## The two questions

Operator, 2026-09-05:

> do you see how the range is hurting us? some levels disappear because the displayed
> ones move with the range that we set, especially for gold, I want us to render the
> full book, or expand the range to cover the maximum weekly or monthly range.

> also the colour intensity isnt bright enough for the largest resting orders (I dont
> see orange in thermal for example), for ES the whole book is lit up

> i think the color scale is calculated based on the resting orders in the visible
> range on the chart, or the resting orders in the entire book

---

## 1. What the colour scale is actually computed over

**Neither of the operator's two candidates.** *Mechanism*, `src/booksmart/heatmap/sampler.py`
`_recompute_scale_ref`:

- The pool is the sampler's **in-band** levels only. `sampler.py:360-366` filters to
  `base <= tick < base + row_count`, so every level outside the 1,024 tick band is
  excluded from the pool as well as from the frame.
- The window is **the last 60 seconds of wall clock**, one observation per second,
  recomputed every 10 seconds (`scale_window_seconds`, `_scale_recompute_seconds`).
- The statistic is **p99 of non-zero sizes** over that pool, clamped to `[1, 65535]`.
- It is computed **server side, once per product**, and stamped into every column
  header as `scale_ref`. Every column on screen carries whichever value was current
  when it was sampled.

So the scale does not follow the chart's visible price range, does not follow zoom, and
does not see the whole book. Zooming changes nothing about the colours. Two columns
side by side can carry different `scale_ref` values if a recompute fell between them.

The client then maps size to ramp position linearly:

- shader, `frontend/src/features/heatmap/engine/HeatmapEngine.ts:141`
  `float t = clamp(size / max(float(meta.r), 1.0), 0.0, 1.0);`
- CPU mirror for the hover readout, `:568`
  `const t = Math.min(1, best / Math.max(slot.scaleRef, 1));`

`t` then indexes a five stop piecewise linear ramp, `frontend/src/features/heatmap/engine/palettes.ts`.

## 2. Why gold looks empty and the S&P looks full

*Measured* 2026-09-05, decoding 150 recent one-second columns per product out of
`public.heatmap_columns`. Sizes are contracts at one price level.

| | median | p90 | p99 | p99.9 | max | `scale_ref` (median) |
|---|---:|---:|---:|---:|---:|---:|
| `GCZ6` | 2 | 5 | 13 | 197 | 198 | 11 |
| `ESU6` | 31 | 80 | 110 | 131 | 135 | 121 |
| `NQU6` | 1 | 5 | 12 | 319 | 463 | 19 |

Share of drawn cells by ramp position `t = size / scale_ref`:

| | t < .10 | .10-.25 | .25-.50 | .50-.75 | .75-1.0 | t = 1.0 |
|---|---:|---:|---:|---:|---:|---:|
| `ESU6` | 9.1% | 37.8% | 23.9% | 22.5% | 5.6% | 1.08% |
| `GCZ6` | 45.9% | 21.5% | 24.4% | 4.9% | 1.9% | 1.35% |
| `NQU6` | 56.8% | 33.1% | 8.4% | 0.9% | 0.2% | 0.57% |

**The complaint is not that the big levels are dark.** Gold's largest levels are 18x
`scale_ref`, so they clamp to `t = 1.0` and are drawn at the top of the ramp already.
The problem is that only 1.35% of gold's cells and 0.57% of the Nasdaq's ever get
there, while 46% and 57% respectively sit below `t = 0.10`, which is the first fifth of
the first ramp segment and is very close to the ground colour. The map is nearly all
floor with a scattering of single bright rows.

The S&P is the opposite and for the opposite reason: its book is flat, its median cell
already sits at `t = 0.26`, and 52% of cells are above `t = 0.25`. One linear transfer
against one anchor cannot serve both shapes.

### 2a. `thermal` has no orange in it

*Mechanism*, `palettes.ts:28-34`. The `thermal` stops are

`[0.05,0.11,0.36]` navy, `[0.075,0.415,0.57]` teal, `[0.1,0.72,0.78]` cyan,
`[0.55,0.83,0.665]` light green, `[1.0,0.94,0.55]` pale yellow.

That is a cool ramp ending in pale yellow. There is no orange stop and no red stop
anywhere in it, so no value of `t` can produce orange. `viridis` is the same shape and
also ends in yellow. **Only `inferno` carries orange**, at stop 4, `[0.97,0.55,0.04]`.

So the operator's expectation is correct and independent of the scaling question: a
palette called `thermal` conventionally runs dark to red to orange to yellow, and this
one does not. Fixing the transfer function alone will make gold's mid-range cells
*brighter* but they will still be cyan and green, never orange.

## 3. Why levels disappear from the top and bottom of the chart

*Mechanism*, `src/booksmart/heatmap/column.py:24` `ROW_COUNT = 1024` and `:118`
`base_tick = mid_tick - ROW_COUNT // 2`. Every column covers exactly 512 ticks either
side of that column's own mid. Anything outside is discarded at the sampler, before the
wire, and counted in the header's `dropped` field (`:124-126`, "out of band is dropped
and counted, never clamped").

So the band walks with price, and any part of the chart further than 512 ticks from the
mid at sampling time is blank because the data was never captured. That is exactly the
symptom described.

*Measured* over two days of production columns:

| | columns | with `dropped` > 0 | max `dropped` | mean in-band levels |
|---|---:|---:|---:|---:|
| `ESU6` | 149,620 | 90.1% | 405 | 809.5 |
| `GCZ6` | 149,839 | 91.6% | 771 | 578.4 |
| `NQU6` | 149,478 | 90.4% | 1,867 | 659.3 |

Nine columns in ten are throwing levels away. This independently confirms ledger §1.19,
which measured the same thing from two full-depth snapshots and put 48.6% of gold's book
and 71.0% of the Nasdaq's outside the band.

### What band width the operator's ask implies

*Measured*, `public.minute_bars`, 35 days to 2026-09-05:

| | tick | band now | max day | max week | 35 day |
|---|---:|---:|---:|---:|---:|
| `GCZ6` | 0.10 | 1,024 t = $102.40 | $214.80 = 2,148 t | $358.30 = 3,583 t | $681.00 = 6,810 t |
| `ESU6` | 0.25 | 1,024 t = 256 pt | 156.75 = 627 t | 277.50 = 1,110 t | 295.75 = 1,183 t |
| `NQU6` | 0.25 | 1,024 t = 256 pt | 1,124.75 = 4,499 t | 1,760.50 = 7,042 t | 2,029.50 = 8,118 t |

The S&P's band already covers more than its widest day. Gold's covers less than half of
one, which is why gold is where this hurts most. The Nasdaq's covers less than a quarter.

### What it would cost

- **The wire format is not the limit.** `column.py:38` `_ROW_MASK = 0x7FFF`, so a row
  offset can address up to 32,767 rows with no format change, and `row_count` is a `u16`
  in the header. `ROW_COUNT = 1024` is a policy constant.
- **Bytes.** A frame is `40 + 4 * level_count`. Current means are 2,360 to 3,278 bytes.
  Widening to 4,096 rows would roughly double gold and the S&P and nearly quadruple the
  Nasdaq, going by their `dropped` counts.
- **Storage is cheap here and this is the surprising part.** `heatmap_columns` carries a
  **7 day** retention policy and the whole hypertable is **1,681 MB** today. Doubling the
  band takes it to roughly 3.5 GB. It also means any band change fully flushes from
  history in seven days.
- **The client texture is the real constraint.** `reDerive.ts:19,22` set
  `TEX_ROWS = 4096` against `COLUMN_ROWS = 1024`, and `DRIFT_BUDGET = TEX_ROWS -
  COLUMN_ROWS` is the headroom price has to move before a re-derive. A 4,096 row band
  needs roughly an 8,192 row texture to keep that headroom, which `HeatmapEngine.ts:201`
  already gates on `MAX_TEXTURE_SIZE`. 8,192 is safe on desktop GPUs and is not
  guaranteed everywhere.
- **Mixed history would throw as the code stands.** `ring.ts:121` raises when a column's
  row count differs from the ring's. Either the ring learns to centre a narrower column,
  or the switch tolerates seven days of gaps until retention clears the old width.

---

## Options

### Range

- **R1. Raise `ROW_COUNT`, per product.** Smallest change that works end to end. ES 2,048,
  GC 4,096, NQ 4,096 covers a max week on ES and a max day on the other two. Needs the
  texture raise and the ring fix above.
- **R2. Coarser rows at wide zoom**, N ticks per row. Coverage for no extra bytes, loses
  fine structure far from price where the book is sparse anyway. Fits the zoom-derived
  granularity work already shipped.
- **R3. Two resolution band.** Tick resolution near mid, coarse out to a much wider edge.
  Best information per byte, most work, and the client's row to price mapping stops being
  linear.
- **R4. Leave the sampler alone and clamp the chart's zoom to the band.** Honest about
  what the data supports, and refuses the request.

### Colour

- **C1. A contrast control in the settings popover**, `t' = pow(t, gamma)`, one uniform,
  per product, persisted. Client only, no wire change, no migration. Gamma below 1 lifts
  gold and the Nasdaq, above 1 gives the S&P its contrast back. Ships fastest and lets the
  operator find the right defaults by eye rather than by argument.
- **C2. Two anchors instead of one.** Ship a floor as well as `scale_ref`, both from the
  pool the sampler already sorts, and map `t = (size - lo) / (hi - lo)`. Self calibrating
  across products. Costs one `u16` in the header, which `reserved0` can hold.
- **C3. Rank transfer.** Ship a handful of quantile breakpoints and interpolate, so every
  product uses the whole ramp by construction. Makes gold and the S&P look alike, which
  destroys absolute comparability between a quiet book and a busy one.
- **C4. Fix the palettes only.** Give `thermal` a real thermal ramp with orange and red in
  it. Independent of C1 to C3 and needed regardless, since no transfer function can
  produce a colour that is not in the ramp.

---

## 4. The scale is not stable over time, and it moves by more than a factor of two

Operator question, 2026-09-05: *"does this not make it difficult to track scales over
periods of time?"* Yes. *Measured*, and it is worse than the per-column wording suggested.

`scale_ref` is decoded straight out of the stored header, little endian at byte offset 26,
so this needs no frame decode: `get_byte(frame,26) + 256*get_byte(frame,27)`. Taken over
three days of one-second columns with more than 400 in-band levels, grouped to hourly
medians so a single spike cannot carry it:

| | hours | quietest hour | typical hour | busiest hour | span |
|---|---:|---:|---:|---:|---:|
| `ESU6` | 63 | 53 | 70 | 145 | **2.7x** |
| `GCZ6` | 62 | 16 | 25 | 35 | **2.2x** |
| `NQU6` | 63 | 11 | 17 | 29 | **2.6x** |

**So a resting level of a fixed size draws at about half the ramp position in a busy hour
that it draws in a quiet one.** On gold a 25 lot level is full brightness at `scale_ref`
16 and `t = 0.71` at 35; a 10 lot level is `t = 0.63` against `t = 0.29`, which is the
difference between clearly mid-ramp and almost floor. Colour is not a stable encoding of
size across a session, and two cells of the same colour an hour apart are not the same
size.

Two independent cross-checks that the drift is real rather than an artefact of the query:
the 150-column decode in section 2 put gold's median `scale_ref` at **11**, against **25**
for the three-day median, so it moved more than twofold inside the same week; and the
minimum over all columns is 1 on every product, which is the empty-pool floor from
`sampler.py:382`.

### The shader already knows about this and chose the other failure

`HeatmapEngine.ts:139-140`, in the code as it stands:

> *Per column, from that column's own scale_ref. A single current uniform would re-colour
> the whole visible history every time the p99 moves.*

That is a correct objection to the obvious alternative, and it means the current design is
a deliberate trade rather than an oversight. Both options are bad in opposite directions:

- **per column, today:** history is stable frame to frame, and a constant level changes
  colour as the hours pass.
- **one current uniform:** a level's colour is comparable across the screen, and the whole
  visible history re-colours every 10 seconds when the p99 recomputes.

### The option neither of those two is: normalise over the VISIBLE columns

The frame carries **raw sizes**; `scale_ref` is only the denominator, and the shader
already has both (`book.r + book.g` is the size, `meta.r` is the column's scale). So the
normalisation is entirely a client-side choice and needs no wire change at all.

Derive one denominator from the `scale_ref` values of the columns currently on screen (a
few hundred numbers, so it is free), cache it against the view key the render loop already
computes at `useChartHeatmap.ts:336`, and hold it until the view changes materially:

- one scale across the whole screen, so colours **are** comparable across the visible
  window, which is what the operator asked for
- it does **not** move when the live p99 moves, only when you pan or zoom, which is what
  the shader comment was protecting
- a hysteresis band so a new value is only adopted past a set change keeps a pan from
  strobing

Use a high percentile of the visible columns' `scale_ref` rather than the maximum, so one
spike column cannot set the exposure for the whole view.

**Note the side effect on the filter:** the percent filter unit is `t * 100`, so once `t`
is view-relative the percent filter becomes view-relative too. That is arguably the more
predictable behaviour, but it is a change in what the control means and should be stated
in the UI.

## 5. Correcting my own R1 cost estimate

**D298: the recommendation was mine and stays mine, so this correction is mine to make
rather than something for the operator to discover.** I priced R1 in wire bytes and
storage, both of which are small. The cost that actually binds is **client memory**, and I
did not measure it before recommending.

*Measured*, `ring.ts:21-22`: `RING_CAPACITY = 2400` and `COLUMN_PERIOD_MS = 50`. The book
texture is `TEX_ROWS` wide by `RING_CAPACITY` tall, two `u16` channels, and
`HeatmapEngine.ts:330` keeps a full CPU mirror of it:

| | rows | GPU texture | CPU mirror | total |
|---|---:|---:|---:|---:|
| today | 4,096 | 39.3 MB | 39.3 MB | **78.6 MB** |
| R1 as accepted | 8,192 | 78.6 MB | 78.6 MB | **157.3 MB** |

`TEX_ROWS` has to exceed the band by the drift budget (`reDerive.ts:25`,
`DRIFT_BUDGET = TEX_ROWS - COLUMN_ROWS`), which is how far price may move before the ring
is re-uploaded. A 4,096 row band against a 4,096 row texture gives a budget of zero and
re-derives on every tick, so 8,192 is the smallest workable texture and the doubling is
not avoidable within R1.

**What makes this worth raising rather than absorbing:** R2 buys the same coverage for
**zero** extra memory and zero extra bytes. The shader already bins rows by zoom
(`HeatmapEngine.ts:129-138`, `uBinTicks`), and the plot is at most about 900 pixels tall,
so at 4,096 ticks of coverage the screen is already showing 4.5 ticks per pixel and tick
resolution is not visible. The loss is only felt when zoomed in, and it is exactly where
zoom would ask for the fine band instead.

So the honest ordering is not the one I gave. Three ways forward, priced:

| | coverage | client memory | wire bytes | resolution near price |
|---|---|---:|---:|---|
| **R1** as accepted | per product band | **+79 MB** | ~2x | full |
| **R2** binned rows | same, per product | **+0** | ~1x or less | coarse everywhere |
| **R1+R2** two bands | both | +0 | ~2x | full when zoomed in |

The third is the layered answer and is what the design principles ask for: keep the
existing 1,024 tick fine band untouched and add a coarse wide band beside it, chosen by
zoom, with a ticks-per-row shift carried in the header's free `reserved1` byte at offset
37. It costs about one extra frame per interval and changes no texture, no ring and no
memory. It is more work than R1 and it does not put a 157 MB WebGL context on the operator's
machine.

## 6. The filter is a hard cut, and softening it is four lines

Operator question: *"the filtering also seems a little aggressive, is there a way to smooth
it out"*. *Mechanism*, `HeatmapEngine.ts:142-144`:

```glsl
bool filtered = (uFilterUnit == 1 && t * 100.0 < uFilterLevel)
             || (uFilterUnit == 2 && size < uFilterLevel);
vec3 colour = (size == 0.0 || filtered) ? uGround : ramp(t);
```

It is a step function, so a level oscillating around the threshold snaps between its full
colour and the ground colour with nothing in between, which is the flicker. Replacing the
boolean with a `smoothstep` weight and mixing toward ground gives a fade over a band around
the threshold instead. It is a shader-only change of about four lines with no wire, state or
API consequence, and it is the cheapest item in this whole document.

---

## 7. The reference images, and what they actually require

The operator supplied two screenshots of another tool on 2026-09-05 as the target look,
scoped to the heatmap only, with the note *"notice how the heat lines persist across a long
time horizon"* and *"i think this is the vol threshold somewhere close to max"*. Three
things were measured against them, and two of the three came back the opposite way round
from what the images suggest.

### 7a. The persistence is already in our data. It renders as black.

*Measured*, 1,800 consecutive one-second `GCZ6` columns spanning 31.4 minutes, decoded to
absolute ticks so a moving `base_tick` cannot break a run. A run is consecutive columns in
which a price level carries size.

| cut | levels | runs | median run | longest run | share of drawn cell-seconds in runs >= 5 min |
|---|---:|---:|---:|---:|---:|
| every level | 555 | 1,702 | 136 s | **1,800 s**, the whole window | **95.2%** |
| `t >= 0.25` | 201 | 2,269 | 7 s | 905 s | 33.2% |
| `t >= 0.75`, filter near max | 58 | 99 | 19 s | 732 s | **60.6%** |

**So the property the operator is pointing at is present.** Levels rest for minutes to the
whole window, the longest run covers all 31.4 minutes, and 95.2 per cent of everything
drawn belongs to a run of five minutes or more. Under a near-maximum filter the survivors
still hold their runs, at 60.6 per cent past five minutes. Nothing needs to be built to
make heat lines persist. They persist, and then they are painted at the bottom of the ramp
where the ground colour is.

### 7b. The band is not what blocks this look

The reference images span **26 dollars** of gold (4536.0 to 4562.0) and **21 dollars**
(4527 to 4548). At a 0.1 tick that is 260 and 210 ticks, against a band of 1,024. The band
is roughly four times what those views need.

The band bites at the **much wider** zoom the operator was using when the range complaint
was first raised, where the chart spanned about 230 dollars, or 2,300 ticks, and the band
covers 44 per cent of the pane. Both statements are true and they are about different
zooms. **W5 is not on the path to the reference look**, and the reference look is reachable
today at the reference zoom.

One consequence worth stating: part of what makes those images legible is the zoom itself.
At 21 dollars over about 460 pixels of pane, one tick is 2.2 pixels and individual levels
resolve. At 230 dollars a tick is a quarter of a pixel and the shader is binning whatever
the band width is, so a wider band there buys coverage and not texture.

### 7c. What does block it, simulated on the same 1,800 columns

Share of drawn cells by ramp position. The view-scoped reference is the p90 of the visible
columns' own `scale_ref`, which for this window is 34 against a per-column median of 20 and
a range of 11 to 109.

| | <.10 | .10-.25 | .25-.50 | .50-.75 | .75-1.0 | =1.0 |
|---|---:|---:|---:|---:|---:|---:|
| today, per column, linear | **54.8%** | 29.7% | 12.2% | 1.7% | 0.4% | 1.2% |
| W4 alone, view ref, linear | **70.5%** | 24.9% | 3.2% | 0.5% | 0.1% | 0.8% |
| W4 + W2, gamma 0.7 | 36.1% | 43.8% | 18.5% | 0.6% | 0.2% | 0.8% |
| W4 + W2, gamma 0.5 | **0.0%** | 57.5% | 37.9% | 3.5% | 0.3% | 0.8% |
| W4 + W2, gamma 0.35 | 0.0% | 0.0% | 79.9% | 18.7% | 0.6% | 0.8% |

**Two corrections to what I told the operator, both mine under D298.**

**W4 on its own makes the map darker, not brighter.** A view-scoped reference is the fix for
consistency, and taking a high percentile of the per-column p99s raises the denominator, so
55 per cent below `t = 0.10` becomes 70 per cent. W4 and W2 are one change, not two
independent ones, and W4 must not ship alone.

**A gamma control cannot fill the top of the ramp, because it is monotonic and cannot move
mass past `t = 1.0`.** At gamma 0.5 the top two bands still hold 1.1 per cent of cells. That
may well be right, since the reference images carry only four to six hot bands against
scores of blue ones, but it means **the exposure is a second knob and not the same knob**.
The pair to expose is the one an image editor exposes: **exposure**, a multiplier on the
reference, and **contrast**, the gamma. Neither can be picked from first principles here;
two sliders and a live view settle it in minutes, which was the whole argument for C1.

**And it tells the ramp what shape to be.** With 95 per cent of cells below `t = 0.5` after
gamma, the lower half of the ramp carries almost all of the information and the warm top is
correctly rare. Seven stops with roughly four cool and three warm matches both the measured
distribution and the reference images, which are mostly blue with a few orange and red
bands.

---

## Work items

| | item | where | depends on | cost |
|---|---|---|---|---|
| **W1** | seven-stop ramps with a warm top, plus a gradient preview on the Style control | `palettes.ts`, shader `ramp()`, the toolbar popover | nothing | small |
| **W2** | exposure and contrast controls, per product, persisted | shader, `heatmapSettings` store, popover | ships with W4 | small |
| **W3** | soften the volume filter with a `smoothstep` | shader only | nothing | very small |
| **W4** | view-scoped normalisation with hysteresis | `HeatmapEngine`, `useChartHeatmap` | must ship with W2 | medium |
| **W5** | wider band, shape to be settled by section 5 | sampler, `column.py`, ring, texture, deploy | operator's call on R1 vs R1+R2 | large |

**W1 to W4 are all client-only**: no wire change, no migration, no backend deploy, and they
ship through `scripts/deploy.ps1`'s SPA build alone. Section 7 measures that they are also
the whole of the reference look. W5 is the only item that touches the sampler, the only one
that needs a container rebuild, and it is **not** required for the images the operator
supplied; it serves zooming out past about 100 dollars of gold.

The shader change is small in every case. `ramp()` at `HeatmapEngine.ts:77-81` is
`t * 4.0` over `uniform vec3 uRamp[5]`; seven stops is `t * 6.0`, `min(floor(s), 5.0)` and
`uRamp[7]`, and `styleUniforms` already flattens the ramp so the `uniform3fv` call is
unchanged. The store at `heatmapSettings.ts` is already per product with a validating
`withHeatmapDefaults`, so each new control is one field, one default and one validator.

**Two things that must not be forgotten in W2 and W4**, because both are silent if missed:
the CPU mirror at `HeatmapEngine.ts:568` computes the same `t` for the hover readout and
has to use the identical reference and curve or the number disagrees with the picture; and
the percent filter unit is `t * 100`, so its meaning moves with the reference and the label
has to say so.

---

## 8. W1 blocks on a shipped test, and the conflict is real rather than incidental

*Measured* 2026-09-05, while preparing the implementation brief.

`palettes.test.ts:29-36` asserts that every ramp climbs strictly in Rec. 709 luma:

```ts
expect(luma(stops[i])).toBeGreaterThan(luma(stops[i - 1]));
```

**No ramp that ends in red can satisfy it**, because luma weights green at 0.7152 and red
carries almost none. Every candidate seven-stop ramp with a warm top was measured against
it and all of them fail at the same place, the step out of the bright cool stop into the
warm one:

| candidate | where it breaks | luma before | luma after |
|---|---|---:|---:|
| cyan then amber then orange then red | stop 4 to 5 | 0.788 | 0.590 |
| navy to green then red to orange to yellow | stop 3 to 4 | 0.699 | 0.339 |
| viridis extended past its yellow | stop 4 to 5 | 0.871 | 0.645 |

Only a ramp with **no green-dominant middle** climbs all the way, which is why `inferno`
and `grey` pass today and `thermal` cannot once it gains a warm top. So the operator's ask
and this test cannot both stand, and the test is the thing that has to move. That is not a
licence to delete it: it encodes a property worth keeping, which is that a hotter level
must never read as a cooler one.

**The replacement invariant, measured to hold for all four palettes at seven stops.** Three
clauses, and the second and third split the ramp at its own brightest stop:

1. every adjacent pair is at least **CIE76 dE 10** apart, so no two stops read as one
2. luma climbs strictly **up to the brightest stop**
3. after the brightest stop, Lab `a*` climbs strictly, so the tail gets **redder** as it
   darkens

| | brightest stop | min adjacent dE | luma climbs to peak | tail reddens |
|---|---:|---:|---|---|
| `thermal` | 4 | 29.0 | yes | yes |
| `inferno` | 6 | 24.8 | yes | vacuous |
| `viridis` | 4 | 37.6 | yes | yes |
| `grey` | 6 | 12.6 | yes | vacuous |

Clause 3 is vacuous exactly where it should be, on the two palettes whose brightest stop is
their last, so those two keep the behaviour they have today. Clause 1 is new and is the part
that catches a careless ramp: it is the assertion the old test never made.

**This is a UI decision and so it is the operator's**, per the rule that a call whose product
is what a human looks at comes back. What is measured here is only that the old test cannot
survive W1 and that this replacement admits the requested look without giving up the property.

### Baseline, so a red-first commit means something

*Measured* 2026-09-05 on `09cd0bd7`, both gates green before any work starts:

- `npx vitest run src/features/heatmap src/store/heatmapSettings.test.ts` gives
  **30 files, 358 tests, all passing**, 45 s.
- `npx tsc -b` exits **0**.

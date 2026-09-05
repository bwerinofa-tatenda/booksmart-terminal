# Heatmap: vertical range and colour scaling

STATUS: INVESTIGATION COMPLETE, no code written, options with the operator
LAST UPDATED: 2026-09-05
DONE:
  - Located both mechanisms and measured them against production. Nothing committed
    to `src/` or `frontend/` yet.
  - Ledger entry 1.23 written to `docs/market-dynamics-ledger.md` (far book measured
    continuously; per-product resting size distributions).
NEXT:
  - Operator picks a range option (R1 to R4) and a colour option (C1 to C4) below.
    Nothing else is blocked on anything.
DECIDED:
  - Nothing yet. Both questions produce something a human reads (palette identity,
    what the map means), so they come back to the operator rather than being taken here.
OPEN:
  - Range: which band width, per product, and whether to pay the client texture cost.
  - Colour: which transfer function, and whether `thermal` keeps its current ramp.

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

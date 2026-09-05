# Plan review: `tasks/heatmap-range-colour-2026-09-05.md`

Reviewer: `fable-plan-reviewer` (Fable 5.1, xhigh). Plan last written at `87059f3a`. The caller named
HEAD `09cd0bd7`; the tree was at `052bceab` when this ran, and `git diff --stat 09cd0bd7..052bceab`
touches `tasks/` only, so every code citation below holds against both. Read-only run; this file is the
only thing written.

```
STATUS: complete
LAST UPDATED: final findings saved after the 3-day dimmed-share query returned and sampler.py:446-472
  confirmed the stored tier-0 divisor
TOOLS: Bash executes (side-effect probe: file written and read back). PowerShell executes. psql via
  `docker compose --env-file .env.prod -p booksmart exec -T timescaledb` works from PowerShell; a 3-day
  scan of heatmap_columns takes over 120 s and needs run_in_background.
CHECKED: sections 1, 2, 2a, 3, 4, 5, 7, 7c; options R1-R4 and C1-C4; work items W1-W5; the scratchpad
  scripts simulate.py, decode_frames.py, runlen.py and their inputs runs.csv and frames.csv; column.py,
  sampler.py, HeatmapEngine.ts, palettes.ts and its test, reDerive.ts, ring.ts, renderState.ts,
  useChartHeatmap.ts, heatmapSettings.ts and its test, engineBins.test.ts, HeatmapPopover.tsx,
  fields.tsx, bkh2.ts, columnSource.contract.test.ts, HeatmapDevPage.tsx, headless-heatmap.mjs,
  heatFixture.mjs, migration 0035, repository.py and main.py band_ticks writers, order_book.py SeedState.
CONFIRMED: 19 findings (3 blocker, 10 major, 6 minor), listed below with fixes.
OUTSTANDING: nothing in scope. Two open questions at the end, neither blocks the rewrite.
```

## Verdict

**Rewrite.** The measurements are mostly sound and the direction (view-scoped denominator plus a
transfer control plus more ramp stops) survives every attack I ran. What does not survive is the
mechanism as specified: W4's cache trigger is wrong in three ways, W1 and W2 each carry a type or
validator consequence that ships silent garbage if the implementer takes the literal reading, W3 is not
"shader only", and the plan has no test strategy, verification command, or rollback line at all. For
the implementer named in the brief, each of those is a place it will guess.

## Cull

27 raw, 19 confirmed (3 blocker, 10 major, 6 minor), 8 refuted. Refuted findings are listed at the end
of the findings section with the reason.

## Findings

### Blockers

**[blocker] W4, "cache the denominator against `regionKey`".** `regionKey` (`useChartHeatmap.ts:336`)
is the time-axis key: `opens[0]`, `opens.length`, `slots`, `plotW`. Three defects follow. (a) On a live
chart it changes on every new bar, so the recompute is per bar, not per pan or zoom. (b) On a pan or
zoom it changes *before* the debounced fetch (250 ms) lands; `fetchOnce` (`:186-249`) then runs
`engine.clear()` at `:215` and ingests the new range with the key unchanged, so the denominator is
computed from the old ring and never refreshed for the range actually drawn. (c) At mount the key
changes while the ring is empty, so the first value is computed over nothing. Fix: the denominator is
ring-driven, not axis-driven. Give the engine a method that recomputes over the drawable slots'
`scaleRefs` (the ring already holds them per slot, `ring.ts`) and call it from `ingest`, `clear` and
`setColumnPeriod`; upload it as a new uniform (name it, for example `uViewRef`) and divide by
`max(uViewRef, 1.0)`. State the fallback when zero drawable columns exist (keep the last value; on a
fresh engine use the column's own `scale_ref`). Name the hysteresis rule with a number (see the W4
major below). Also note the engine import rule at `columnSource.contract.test.ts:125-136`: the engine
may not import anything matching `services/ws` or `fetchHeatmapHistory`, so the denominator must not
be computed in the hook and pushed in by name from a transport module.

**[blocker] W1, "seven-stop ramps".** `HeatRamp` is `readonly [Rgb, Rgb, Rgb, Rgb, Rgb]`
(`palettes.ts:16`) over `Record<HeatPalette, HeatRamp>`, and the shader has exactly one stop count
(`uRamp[5]`, `t*4.0`, `min(floor(s),3.0)` at `HeatmapEngine.ts:77-81`). So **all four palettes** must
become seven stops in the same change; the plan's OPEN item "extend viridis/inferno" reads as if it
were about colours only. If the implementer loosens the type to `readonly Rgb[]` and leaves any palette
at five stops, `styleUniforms()` (`palettes.ts:115-125`) uploads 15 floats into a 21-float uniform via
`gl.uniform3fv` (`HeatmapEngine.ts:690`), the top two stops keep whatever the previous palette left
there, and the switch ships silent garbage with no error. Four tests pin the current shape and must be
**deleted or rewritten, not satisfied**: `palettes.test.ts:18` (`toHaveLength(5)`), `:96` (flat
`toHaveLength(15)`), `:38-54` (exact reproduction of the old three-stop thermal at fixed `t`), and
`:29-36` (monotone luma per ramp). The last one forces a decision the plan does not make: a red top
stop after orange and yellow has luma 0.21 against yellow's 0.93, so "warm top" and "monotone luma"
cannot both hold. Whether the top of thermal is yellow-white (keep the luma test) or red (relax it) is
a look decision for the operator, not the implementer. Fix: state the seven stops per palette as
literals, keep `HeatRamp` a fixed 7-tuple, state which tests are deleted and which assertion replaces
them, and record the top-stop ruling in DECIDED.

**[blocker] Absent: test strategy, verification, rollback.** The plan names no failing test, no
red-first ordering, no mutation target, no command, and no rollback line. The project rules make the
first three binding (red committed alone, `pin-the-defect` at the seam). Two facts make this worse than
a formality here. jsdom has no WebGL2, so **every shader change in W1-W4 is unobservable under
vitest**; the only pixel instrument is the Playwright gate `frontend/scripts/headless-heatmap.mjs`
(`npm run headless:heatmap`, boots `/dev/heatmap?heat=1` under `VITE_USE_MOCK`, injects frames from
`heatFixture.mjs` at `SCALE_REF = 1000` with sizes `100 + ((row*7 + slot*13) % 900)`, `TOL = 2`), and
the plan never names it. And `window.__heatProbe` (`HeatmapDevPage.tsx:34-41, :99-109`) exposes
`inject`, `sample` and `sampleRegions` but no way to set palette, gamma or the view denominator, so the
gate cannot exercise W1, W2 or W4 without a probe extension. Fix, in the plan: (1) put the transfer
function in one TypeScript function (`t -> clamp(t*exposure) ^ gamma`, then the filter, then the
seven-stop lookup) that `sampleAt` uses and that the shader source mirrors line for line; vitest pins
the TS function against a value table and the CPU/GPU agreement is pinned by a gate arm that reads a
pixel at a fixture row of known size and compares it to the TS function's colour within `TOL`; (2)
list the red test per work item and the mutation per guard (`t*6.0` to `t*5.0`, `min(...,5.0)` to
`4.0`, `max(uViewRef,1.0)` to bare `uViewRef`, the hysteresis comparison inverted); (3) name the
commands: `npx tsc -b`, `npx vitest run`, `npm run headless:heatmap`, and for W5
`PYTHONPATH=src python -m pytest tests/heatmap tests/websocket -q`; (4) rollback: the persisted store is
`bs.heatmapSettings.v1` and a version bump plus `migrateHeatmapSettings` is the only way a bad default
gets undone in the field, so say what the migration does on the way back.

### Major

**[major] Unnamed mechanism: dimmed columns.** `renderState.ts` maps `UNCONFIRMED|SUSPECT|DIVERGED` to
the dimmed treatment and the shader draws those at `mix(uGround, colour, 0.45)`
(`HeatmapEngine.ts:129-147`). `_pack_tier` (`sampler.py:461-465`) sets `FLAG_UNCONFIRMED` on a stored
second if **any one** of its 20 samples saw the book `UNSEEDED` or `UNCONFIRMED`. Measured over the
last 3 days of tier-0 rows (`public.heatmap_columns`, flags byte 5 masked `0x38`), share of columns
drawn dimmed:

| instrument | window | columns | dimmed % | PARTIAL % | median scale_ref |
|---|---|---|---|---|---|
| ESU6 | 13:00-19:00 UTC | 66,473 | 2.9 | 0.0 | 120 |
| ESU6 | other | 155,274 | 13.9 | 0.0 | 64 |
| GCZ6 | 13:00-19:00 UTC | 66,527 | 18.6 | 0.0 | 24 |
| GCZ6 | other | 155,440 | 10.7 | 0.0 | 23 |
| NQU6 | 13:00-19:00 UTC | 66,305 | 69.9 | 26.3 | 20 |
| NQU6 | other | 155,301 | 21.9 | 10.9 | 14 |

In the plan's own GC sample (`runs.csv`) 1,074 of 1,800 columns (60%) carry one of those flags. So
one GC column in five during RTH, and seven NQ columns in ten, are painted at 45% of their colour
before any of the plan's mechanisms act. The plan's colour analysis never mentions it. Fix: state the
numbers in section 2 as a confound on "looks empty", and rule whether W2's exposure applies before or
after the 0.45 mix (it changes what the trader sees on NQ more than any ramp change does). Changing
the tier roll-up rule itself is outside this plan's scope and should be named as such.

**[major] §2 NQ row: `decode_frames.py` counts zero-size entries.** The script does not filter
`size == 0`, and 34.1% of NQ entries in `frames.csv` are zero (ES and GC 0%). A zero-size cell is
painted ground, not "near the floor", so the NQ row is wrong in every column. Recomputed over
non-zero sizes: bands 34.4 / 50.3 / 12.8 / 1.3 / 0.3 / 0.9 (plan: 56.8 / 33.1 / 8.4 / 0.9 / 0.2 /
0.57); percentiles p50 2, p90 6, p99 16, p99.9 364, max 463 (plan: 1 / 5 / 12 / 319 / 463). Every
NQ frame in the sample carries `FLAG_PARTIAL` (0x40). The conclusion's direction survives; the numbers
do not. Fix: replace the row, and note the zeros' origin (next finding).

**[major] §2 and §7c measure the stored per-second MEAN, not the live frame.** `_pack_tier`
(`sampler.py:452-453`) stores `total // expected` with `expected = 20` for tier 0, so a level present
for 9 of 20 samples at size 1 is stored as 0, and a `PARTIAL` second (fewer than 20 samples arrived)
keeps the divisor at 20 by design (A-D5), deflating every size. `scale_ref` stays the p99 of
*instantaneous* in-band sizes (`sampler.py:352-382`), so stored `t = mean / p99(instant)` is biased
low relative to what the live 50 ms wire frame shows. For GC's slow book the two are close; for NQ
they are not, which is where the 34% zeros and the 26% RTH PARTIAL come from. The plan reads the
history population and speaks about "the live view" without saying which the operator's complaint
is about. Fix: state the population in §2 and §7c, and if the complaint is about the live view for
NQ, sample live frames for one window before setting NQ defaults.

**[major] §7 and §7c population: the quietest half hour of the week.** `runs.csv` spans
2026-09-04 20:28:50Z to 21:00:14Z, which is Friday 16:28 to 17:00 ET, the last 31 minutes before the
CME daily halt on the weekly close. The persistence figure (95.2% of drawn cell-seconds in runs of 5
minutes or more) and the whole W2/W4 simulation table are measured there and the plan does not say
so. Resting depth is at its most static exactly then. Fix: state the window, and either re-run over a
mid-RTH window or label the persistence claim "measured on the Friday close, not measured in RTH".

**[major] W4 percentile choice is tied to view span and spike duration, and the plan treats it as
free.** In the sample, `scale_ref` spiked from 25 to 109 for 26 s at 20:42:15Z. In a 2-minute live
view (2,400 slots at 50 ms) those 26 s are 520 columns, 21.7% of the view, so a p90 adopts 109 and
the whole picture darkens 4.4x for as long as the spike is on screen; in the plan's 30-minute view
they are 1.4% and p90 ignores them. A hysteresis band cannot absorb a 4.4x step. Separately, in any
2-minute window the per-column refs are near constant (25, 25, 25, 25), so **W4 changes nothing at
the live zoom**; the plan's simulation table describes the history view only. Fix: decide the
percentile against the shortest view that matters, state it, state the hysteresis rule as a number
(for example "re-adopt only when the candidate differs from the current by more than 25%"), and say
plainly that W4's visible effect is on tiered history, not the live ring.

**[major] W4 and W2 leave decisions the implementer cannot make.** Unstated: the percentile; the
hysteresis band; what is drawn when every drawable column is UNSEEDED or the view is empty; the value
on the first frame after `clear()`; ship defaults for exposure and gamma per product (the DECIDED
block rules R1 and C4+C1 but not these); and whether the percent filter compares pre- or
post-transfer `t`. That last one has two readings that differ in what hover shows and what the filter
hides: `StyleUniforms.filterUnit` documents unit 1 as "percent of the column's own scale_ref"
(`palettes.ts`), and `sampleAt` (`HeatmapEngine.ts:530-580`) hard-cuts on that. With W4 "own
scale_ref" is no longer the denominator on screen, so the doc string, the popover label "Threshold %"
and the CPU mirror all need a ruling. Recommendation: filter on exposure-adjusted, pre-gamma `t`
against the view denominator; write it down.

**[major] W2 validator and plumbing.** `heatmapSettings.ts` validates with `int()`, which
truncates, so a gamma of 0.5 persists as 0 and `pow(t, 0.0) = 1.0` paints every drawable cell at the
top stop with no error. `NumberField` (`fields.tsx:51-74`) accepts floats but clamps only at
`min={0}`, so 0 is reachable from the UI too. The store's own comment on `HEATMAP_SETTINGS_VERSION`
says to bump whenever a field is added, and `migrateHeatmapSettings` needs the branch;
`heatmapSettings.test.ts:12-21` pins `HEATMAP_DEFAULTS` as a literal and `palettes.test.ts:85` pins
`DEFAULT_STYLE` as a literal, so both tests change. The plan names "shader, store, popover"; the
value also has to pass through `HeatmapStyle`, `styleOf()`, `StyleUniforms`, `styleUniforms()`,
`Uniforms`, `initGl` (per-name `getUniformLocation`, `HeatmapEngine.ts:797+`) and `draw`. Fix: a
float validator with a closed range and a floor above zero (say 0.2 to 3.0), a range slider with a
step rather than `NumberField`, the version bump, and the full plumbing list.

**[major] W3 is not "shader only".** `sampleAt` at `HeatmapEngine.ts:570` applies the hard cut and
returns null, so with a fade band the hover readout disagrees with the picture (a faded cell reads
as empty, or a hidden one reads as present). `engineBins.test.ts:242-324` pins the exact-threshold
semantics through `sampleAt` and will fail or, worse, keep passing while the picture changes. The
plan also leaves two readings of "fade": scaling `t` (a faded cell becomes indistinguishable from a
small one) or mixing toward ground (colour kept, presence reduced). Band width is unspecified for
each filter unit, and GLSL `smoothstep` is undefined when `edge0 >= edge1`, which a band of zero
produces. Fix: one-sided `smoothstep(level - band, level, x)` so level 0 stays the identity and
"100 hides all but the hottest tier" still holds; mix toward ground; band as a stated fraction of
the level per unit; mirror it in `sampleAt` with a stated rule for what hover returns in the band.

**[major] W1 preview has no acceptance criterion.** `Seg`'s `SegOption.label` is a `ReactNode`
(`HeatmapPopover.tsx`), so a CSS `linear-gradient` built from the seven stops is feasible inside the
label, but nothing says what it shows, what size, or how a test proves it. `HeatmapPopover.test.tsx`
queries the palette buttons by name, so the text must stay in the label. Fix: state the element, that
it is generated from `HEAT_RAMPS` (never a hand-typed gradient string), and the assertion.

**[major] §2 and §7c: gamma below 1 makes ES worse, and the plan's table is GC-shaped.** With the
plan's γ = 0.5, 96% of ES cells land at `t >= 0.25`, which is the saturated wash the plan is trying to
avoid on the other side; γ = 1.5 restores contrast on ES. "4 cool, 3 warm" is derived from GC's
distribution. Fix: per-product defaults in DECIDED (GC γ < 1, ES γ > 1, NQ after the live-frame
sample above), and a sentence that the control's sign differs by product.

### Minor

**[minor] §4 "about half".** The ratio uses the quietest and busiest hours (1/2.2 to 1/2.7, 0.37 to
0.45); typical-to-busy is 0.71. The `> 400 levels` filter biases hourly medians upward, and the 11
versus 25 cross-check compares a filtered to an unfiltered population. Fix: say which pair of hours,
or use the median ratio.

**[minor] §5 "8,192 is the smallest workable texture".** WebGL2 allows non-power-of-two sizes; 7,168
rows keeps the current 3,072-tick drift budget at 68.8 MB per side and sits in the same
`MAX_TEXTURE_SIZE >= 8192` gate class as 8,192. The memory arithmetic itself is right (39.3 MB per
side today, 78.6 MB total, 157.3 MB at 8,192).

**[minor] §7c simulation is per level; the screen is MAX-binned.** The shader takes the max over
`uBinTicks` rows. At bin 5 (a wide zoom) today's below-0.10 share is 43.7% rather than 54.8% and the
`= 1.0` share is 3.7% rather than 1.2%. The table describes bin 1 only; say so.

**[minor] W1 "seven-stop ramps with a warm top" is ambiguous for `grey`.** Say whether grey keeps
a neutral top or gains a tint.

**[minor] W5 consequences not enumerated.** `encode_column` (`column.py`) has no `row_count`
parameter; `ROW_COUNT` is read by `repository.py:176-177` and `main.py:1922-1932` for
`band_ticks`; the frontend reads `header.row_count` (`bkh2.ts`) so it is fine, but `COLUMN_ROWS`
appears in `reDerive.ts`, `mapColumn.ts`, `uploadRange.ts` and `sampleAt`; 86 occurrences of
`4096|TEX_ROWS|DRIFT_BUDGET|1024|COLUMN_ROWS` sit across 16 frontend test files, and
`tests/heatmap/test_column.py`, `test_sampler.py` and `tests/websocket/test_heatmap_history_action.py`
pin 1024 in Python. The NQ wire-bytes estimate is inflated by the 34% dead entries.

**[minor] C2: `reserved0` is u32, not u16.** It can hold a u16, so the option is not wrong, only
mis-described.

### Refuted (kept with the reason)

1. **`simulate.py` misreads the size field.** Refuted. It unpacks `<HH` at `40 + 4*i` and takes
   index 1, `scale_ref` at `h[8]`, `level_count` at `h[10]`, all matching `column.py`'s header. My
   re-run reproduces §7c's GC table to the decimal (54.8 / 29.7 / 12.2 / 1.7 / 0.4 / 1.2; W4 only
   70.5 / 24.9 / 3.2 / 0.5 / 0.1 / 0.8; W4 + γ 0.5 0.0 / 57.5 / 37.9 / 3.5 / 0.3 / 0.8) and §2's ES
   and GC rows.
2. **W1 stop arithmetic.** Refuted. `t*6.0`, `min(floor(s),5.0)`, `uRamp[7]` is correct; `t = 1`
   reaches `uRamp[6]`.
3. **`.flat()` and `uniform3fv` mis-size silently.** Refuted as stated: both carry length. The hazard
   exists only if the tuple type is loosened, which is now part of the W1 blocker.
4. **§5 memory figures.** Refuted. 4096 x 2400 x 2 channels x 2 bytes = 39.3 MB per side; 78.6 MB;
   157.3 MB at 8,192 rows.
5. **§1 mechanism claims.** Refuted. 60 s window, 10 s recompute, ceil-index p99 over non-zero
   in-band sizes, clamp [1, 65535], stamped per column: all at `sampler.py:352-382`.
6. **Offsets, constants, line numbers.** Refuted. `scale_ref` at byte 26, `reserved1` at 37,
   `ROW_COUNT = 1024` (`column.py:24`), `TEX_ROWS = 4096`, `RING_CAPACITY = 2400`,
   `COLUMN_PERIOD_MS = 50`, the `ring.ts:119-123` throw, `useChartHeatmap.ts:336` key, thermal's
   five stops, the shader lines at `HeatmapEngine.ts:65, :77-81, :129-147`: all as quoted.
7. **"W4 alone darkens" and "gamma cannot fill the top" are artefacts of the sample.** Refuted.
   Both are structural: a p90 of refs is at or above 90% of columns' own refs by construction, and
   `pow` on `[0, 1]` cannot move mass to `t = 1`.
8. **`scale_ref` can reach zero and divide by zero.** Refuted. Clamped to at least 1 server-side and
   `max(meta.r, 1)` client-side.

## What the plan gets right

Section 1's description of the server-side `scale_ref` is exact. Section 2a's palette description
and section 3's constants are exact. The §5 memory arithmetic is correct. The percent-filter side
effect and the CPU-mirror warning in the plan are both correct and should be kept. The observation
that W4 alone darkens and that gamma cannot fill the top band are both structural and hold beyond
the sample. R1 (ES 2,048, GC 4,096, NQ 4,096) and C4+C1 are consistent with the header layout
(`reserved1` is one free byte at 37; the frontend already reads `row_count`). The simulation
script itself is correct, and its GC result is reproducible.

## Open questions

1. **When was `frames.csv` captured?** It has no timestamp column, so the §2 rows (150 frames per
   product) cannot be placed in a session. If they are also from the Friday close, §2 shares the
   population finding above.
2. **Is the operator's "gold looks empty" about the live ring or the tiered history?** The
   populations differ (stored means versus live frames; W4 inert at the live zoom), and the plan's
   remedies land on different surfaces depending on the answer.

## What I verified

- `git log --oneline 09cd0bd7..HEAD` and `git diff --stat 09cd0bd7..HEAD`: two commits, `tasks/`
  only.
- Ran `simulate.py` in the scratchpad: reproduces §7c's GC table and §2's ES and GC rows exactly.
- Re-ran the `frames.csv` decode with `size > 0` filtered: NQ 34.1% zero entries, ES and GC 0%; the
  corrected NQ bands and percentiles above; `0x40` set on 150 of 150 NQ frames.
- Ran `runlen.py`: 1,800 GC tier-0 columns, span 31.4 min, `epoch` 2026-09-04 20:28:50Z to
  21:00:14Z; `scale_ref` 25 median, max 109 (26 s from 20:42:15Z); 1,074 of 1,800 columns with
  flags in `0x38`.
- psql over `public.heatmap_columns`, tier 0, last 3 days, grouped by instrument and
  13:00-19:00 UTC versus other: the dimmed and PARTIAL table above (445,320 columns).
- Read, with line numbers, every file named in CHECKED. Did not run `npx tsc -b`, `npx vitest run`
  or the Python suite: nothing in the plan is built yet, and no finding above depends on a run.
- Not re-verified: §3's DB row counts and `minute_bars` ranges, the ledger citations §1.19 and
  §1.23, and the hourly-median table behind §4 (I checked only the ratio arithmetic on the plan's
  own numbers).

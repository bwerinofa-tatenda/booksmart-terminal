# Heatmap fix-cycle council - OPUS LEG (blind)

```
STATUS: in progress
LAST UPDATED: blind Opus leg written in full (verdict, 10 findings, 7 refutations).
              Nothing from any other leg has been read.
LEGS: opus: blind review WRITTEN (this file, below)
      codex: NOT MY JOB. The caller runs it concurrently and appends it here.
             Nothing from it has been read by this leg.
TOOLING: Bash tool is DEAD in this session, probed twice several hours apart.
         `echo BASH_ALIVE_MARKER_9931; git rev-parse --short HEAD` returns NO
         output at all; a redirect-to-file probe created no file; identical with
         the sandbox disabled. So: NO git, NO vitest, NO tsc, NO headless gate,
         NO bench. This leg is a pure READ review against the WORKING TREE.
         Line citations are working-tree line numbers. I could not run
         `git diff 6410b8c6 08aae177`, so I cannot confirm the tree still matches
         08aae177 nor which lines the five commits actually touched.
CONFIRMED: B1, M1, M2, M3, N1, N2, N3, N4, N5, N6
REFUTED:   R1..R7 (listed with the reason each died)
OUTSTANDING: nothing for this leg. Consolidation, the Codex leg, and any
             mechanical verification (vitest / bench / headless gate) are the
             caller's, and every one of them is listed under "could not check".
```

Subject: `frontend/src/features/heatmap` fix cycle, `6410b8c6..08aae177`, five commits
(`7f35d18f`, `9b789b3d`, `12fba0d9`, `3620e26e`, `08aae177`).

Scope is the 15 files named in the dispatch and nothing else. Everything under
`frontend/src/features/chart/`, `frontend/src/services/`, `frontend/src/store/`,
`frontend/src/types/`, `frontend/contract/`, `tasks/` and `docs/` belongs to the other
session on this tree and is out of scope by instruction. Files outside the 15 were read
for context only and are cited as evidence, never reported on:
`engine/uploadRange.ts`, `engine/mapColumn.ts`, `engine/dirtyRange.ts`, `engine/ring.ts`,
`columnBudget.ts`, `heatmap/chart/useChartHeatmap.ts`, `src/booksmart/heatmap/column.py`,
`src/booksmart/heatmap/sampler.py`, `src/booksmart/heatmap/repository.py`.

---

## Verdict

**REJECT.** One blocker, three majors, six minors.

**This is ONE LEG of a two-leg council.** The Codex leg runs concurrently and blind to me;
I have read nothing from it. This section is not a council verdict, it is the Opus leg's.

**The single thing to fix first:** `viewportBaseFor` (`frontend/src/features/heatmap/engine/reDerive.ts:46-53`)
must floor the newest column's headroom instead of spending all of it on the union. Everything
else on this list can ship; that one turns a texture rebuild from a rare event into a
per-column one at the exact operating point the fix cycle measured.

## Cull

Opus leg only. **17 hypotheses raised -> 10 verified, 7 refuted.**

I refuted seven of my own, including two I had written most of the way up as findings
(the empty-union NaN, and a `carriesAnchor` false-negative on rollup columns). Both are in
the refuted section with the evidence that killed them, because the dispatch invited attack
on exactly those and a reader deserves to know they were attacked and survived.

---

## BLOCKER

### B1. `viewportBaseFor` spends the newest column's entire walking room on the union, so the re-derive rate is unbounded and worst exactly where the fix cycle measured

`frontend/src/features/heatmap/engine/reDerive.ts:46-53`

```ts
const centred = unionLo - Math.floor((TEX_ROWS - (unionHi - unionLo)) / 2);
return Math.min(newestBase, Math.max(centred, newestBase + COLUMN_ROWS - TEX_ROWS));
```

**The claim.** Let `W = unionHi - unionLo` and `m = maxBase - minBase` (so `W = m + 1024`).
Since `COLUMN_ROWS - TEX_ROWS = -DRIFT_BUDGET`, the result is always in
`[newestBase - 3072, newestBase]`, so the arriving column always fits: that part is right and
I could not break it. What it does **not** bound is where in that band the newest column lands.
Write `p = newestBase - unionLo` and `c = ceil((W - TEX_ROWS)/2)`.

- `W <= TEX_ROWS`: `result = centred`, and the newest column's headroom **in the direction of
  travel is `floor((TEX_ROWS - W)/2)`** when price sits at either end of the drawn range,
  which is the normal condition for a trending instrument.
- `W > TEX_ROWS` and `p <= c`: `result = newestBase`, offset **0**. Flush against the bottom.
  Zero room downwards.
- `W > TEX_ROWS` and `p >= 3072 + c`: `result = newestBase - 3072`, offset **3072**. Flush
  against the top. Zero room upwards.

`needsReDerive` (`reDerive.ts:28-31`) fires on `offset < 0 || offset > 3072`, so at zero
headroom **every subsequent column that sets a new extreme in the direction of travel
triggers a full-ring rebuild.**

**The part that needs no extrapolation, and it is the one to read.** The fix's own measurement
is a union of **2,568 ticks** over a GC day (`reDerive.ts:16-18`, `reDerive.test.ts:30-31`).
At `W = 2568` the clamp does not bind at all, and yet with price at the top of its drawn range
the newest column's upward headroom is `floor((4096 - 2568)/2) = 764` ticks. Fix 2(a) alone
(`TEX_ROWS 4096`, newest-centred, which is what the default arguments still compute and what
`reDerive.test.ts:65` pins as `1536`) gives an unconditional **1,536**. So **at the measured
operating point Fix 2(b) halves the headroom and doubles the re-derive rate**, before any
argument about wider spans is needed.

**The concrete failure scenario.** GC, chart zoomed to the ruled 3-day span. `repository.py:30-33`
records that span as the design target and `select_tier` puts it at tier 4 (259,200 s / 256 s
= 1,013 columns, inside the 2,400 budget `columnBudget.ts:28` allows). Price is trending and
sits at a 3-day high, so `p = m` and the upward clamp binds the moment `m > 3072` ticks
(307.2 GC points). Every tick of new high from then on is one full re-derive:

- `dirtyRange` with `rebuild: true` returns `[oldestDrawable, arriving]`, up to 2,400 slots
  (`dirtyRange.ts:40-42`).
- `uploadRange` walks all 2,400, and `mapColumnIntoScratch` does an unconditional
  `scratch.fill(0)` per slot (`mapColumn.ts:47`) over an 8,192-element row: **19,660,800
  Uint16 writes**, 39.3 MB of memset.
- `uploadBook` then takes the wrapping branch and pushes the whole **39.3 MB** texture in one
  `texSubImage2D` (`uploadRange.ts:127-131`).
- All of it synchronous on the main thread inside one `engine.ingest(...)`
  (`HeatmapEngine.ts:297-334`), which the caller invokes once per reply with the whole page
  (`heatmap/chart/useChartHeatmap.ts:172-179`, `clear()` then `setColumnPeriod` then one
  `ingest`), with no `requestAnimationFrame` or idle chunking anywhere on that path.

The bench's own control measured 19.7 MB as one call at 15.20 ms on Intel Iris Xe
(`uploadRange.ts:16-22`). 39.3 MB is about 30 ms of upload alone, against S4's 33 ms budget,
before the staging pass. Hundreds of those inside one page ingest is a multi-second frozen tab.

**Why this is a regression rather than a pre-existing cost.** Before the cycle, `TEX_ROWS` was
2048 and the base was newest-centred, so the offset was a constant 512 against a 1024 budget:
one rebuild per 512 ticks of travel, unconditionally, whatever the union. Fix 2(a) alone would
have made that one per 1,536. Fix 2(b) makes it **one per `floor((TEX_ROWS - W)/2)` ticks, and
one per tick once `W >= TEX_ROWS`.** I could not run `git show 6410b8c6:.../reDerive.ts` to
confirm the pre-cycle constant, so treat the "512" as inference from the preserved default
arguments; the post-fix behaviour is proved from the code in front of me and does not depend
on it.

**And the docstring states the opposite tradeoff to the one the code takes.** `reDerive.ts:36-40`:
"A union wider than the texture has to lose something, and the thing to lose is the far end of
the history rather than the live edge." The clamp does keep the newest column *whole*, but it
keeps it whole with **zero room**, so the live edge pays the entire cost in rebuild frequency
while the far end of history is preserved intact. The stated intent and the implementation
point in opposite directions in exactly the case the sentence is about.

**Suggested change (described, not applied).** Floor the headroom, so the union is followed only
as far as it is compatible with the live edge keeping room to walk:

```ts
const MIN_HEADROOM = 512;                                  // one rebuild per 512 ticks, floor
const roomHi = newestBase - MIN_HEADROOM;                  // keep room BELOW the newest
const roomLo = newestBase + COLUMN_ROWS - TEX_ROWS + MIN_HEADROOM;  // and ABOVE it
return Math.min(roomHi, Math.max(centred, roomLo));
```

That preserves arms 6 and 9 unchanged (neither clamp binds there), changes arms 7 and 8 to
`36928 + 512` and `10000 - 512`, and costs at most `MIN_HEADROOM` ticks off the far end of the
union in the degenerate case, which is the loss `reDerive.ts:36-40` already says it wants to
take. Pick the constant against a measurement rather than from this report: the right value is
whatever makes `(rebuild cost) x (travel / MIN_HEADROOM)` fit S4 over a session.

**What would confirm it mechanically** (I could run none of these):

1. `node scripts/bench-heatmap-rederive.mjs`. Its own construction now enters the degenerate
   regime by accident: `JUMP = 3200` against `WALK = 300` leaves `m ~ 3499 > 3072` after the
   first jump, so every refill from trial 1 on should re-derive on roughly every tick of the
   walk (~300 re-derives per refill instead of ~0). The tells are the wall time and the
   "ordinary arrivals over 50 ms" line at `bench-heatmap-rederive.mjs:451-456`.
2. A vitest arm driving the engine with a 4,000-tick walk and asserting the rebuild count,
   which nothing in the suite does today (see M2).
3. The reachability half, which is a SQL question and not a code one:
   `select max(mid_tick) - min(mid_tick) from <heatmap columns> where tier = 4` over rolling
   3-day windows for GCZ6. Threshold is 3072. The fix's own one-day figure is 1544.

---

## MAJOR

### M1. The per-rebuild cost doubled and the only instrument that measures it is report-only, with inputs that were not re-derived

`frontend/src/features/heatmap/engine/reDerive.ts:19`, `frontend/scripts/bench-heatmap-rederive.mjs:57-66`

`TEX_ROWS` 2048 -> 4096 doubles every one of: the book texture (2400 x 4096 x 4 B = **39.32 MB**
of VRAM), the CPU staging mirror (`HeatmapEngine.ts:268`, 2400 x 4096 x 2 Uint16 = **39.32 MB**
of JS heap), the per-rebuild memset, and the per-rebuild `texSubImage2D`. BENCH 4 exists to
certify S4's 33 ms budget against precisely this frame, and `bench-heatmap-rederive.mjs:15-19`
states plainly that it **reports and does not gate**, with `headless:heatmap` named as the gate
instead. So the one number the doubling most endangers is measured by nothing that can fail.

`TEX_ROWS` was updated in the bench (`:66`) but `WALK = 300` and `JUMP = 3200` were not
re-derived against the new geometry, and `JUMP` went from about 3x the old 1024 budget to
**4% over** the new 3072. It still trips the trigger, and the argument at `:60-62` is sound
(the returned base is at most the newest column's own, so the offset is never negative and
+3200 always exceeds 3072), but the margin is now thin and nothing says so.

Compose M1 with B1 and that is the shape this gate exists to catch: **a doubled per-event cost
multiplied by an event rate the same cycle made unbounded**, where each half passed its own
phase review.

*Fix:* re-run the bench on `08aae177` before shipping, and either make the re-derive arm a
gate with a ratio threshold (re-derive over steady, which is host-independent in a way a
wall-clock number is not) or record in the plan that S4 is now uncertified.

### M2. The union path is not exercised through the engine, and the two clamp arms pin the degenerate state as correct without saying so

`frontend/src/features/heatmap/engine/reDerive.test.ts:94-106`,
`frontend/src/features/heatmap/engine/enginePriceWindow.test.ts:62-81`

Arms 7 and 8 are the only tests of a union wider than the texture and both call
`viewportBaseFor` **directly**. Arm 7 asserts `viewportBaseFor(40000, 30000, 41024) === 36928`,
which is offset 3072 exactly - flush against the top, zero upward headroom. Arm 8 asserts
`viewportBaseFor(10000, 9900, 18000) === 10000`, offset 0 - flush against the bottom, zero
downward headroom. Both comments describe the clamp as keeping the newest band "whole" and
neither mentions that the next column in the direction of travel rebuilds the whole texture.
An assertion that pins the degenerate state as the expected value is the thing that makes B1
survive a review: the suite would go green on the fix and green on the bug.

The engine-level arm at `enginePriceWindow.test.ts:62-81` is a good test and I could not break
it - it genuinely discriminates union-centring from newest-centring (union-centred gives
`rowAtBottom 24`, newest-centred would give `-976`) - but its union is `[34000, 37024)`,
**W = 3024**, comfortably inside 4096. So no test anywhere drives the engine into the clamp.

**This also explains the mutation result the dispatch flagged.** A predicted 536 that returned
**1536** is exactly `floor((4096 - 1024)/2)`, the single-column default. That is the harness
sitting on a union of one anchoring column, where every mutant on the union arithmetic is
masked by the default-parameter path and dies for the wrong reason. "7 of 7 killed" is
therefore not evidence that the union path is pinned; it is evidence that the default path is.

*Fix:* one engine-level arm that ingests a walk of 4,000+ ticks and asserts the number of
rebuilds (countable through `priceView.rowAtBottom` changes, or a counter beside
`droppedBackwardsCount`). Written red first, it fails on today's code and passes on B1's fix.
Add the note to arms 7 and 8 that they are asserting a zero-headroom state.

### M3. Fix 1's dim treatment is rendered by no test at all, and the gate cannot be made to see it without a colour assertion

`frontend/scripts/heatFixture.mjs:59`, `frontend/src/features/heatmap/engine/HeatmapEngine.ts:125-127`

`frameBytes` writes `view.setUint8(5, 0)` - flags zero on every one of the 2,410 fixture
columns. So the headless gate and the bench both feed a stream in which no column is ever
`unconfirmed`, and the shader branch

```glsl
if (meta.g == 1u) { colour = mix(GROUND, colour, 0.45); }
```

is executed by nothing in the repository. jsdom has no WebGL2, so no vitest arm can reach it
either. Fix 1 takes that branch from carrying roughly nothing to carrying **38.1% of tier-4
columns** (`renderState.test.ts:82-83`), which is to say the dominant appearance of a
zoomed-out pane is now decided by a code path with zero pixel coverage.

Adding a flagged column to the fixture is necessary but not sufficient: the gate's book test is
`isBook(r) = r.distinct >= 8` (`headless-heatmap.mjs:473`), and a ramp mixed 45% toward ground
still yields many distinct values, so a dimmed column passes that test whether the mix factor
is 0.45, 1.0 or inverted. The gate would need an assertion on the **colour**, e.g. that a
flagged column's pixels sit measurably nearer GROUND than the same column's unflagged twin.

*Fix:* give `frameBytes` a flags parameter, feed one run of DIVERGED columns, and assert both
that they are not SCAR (which is Fix 1's whole claim) and that they are dimmer than their
unflagged neighbours. That is the arm that would fail if the treatment code, the uniform or
the mix ever inverted.

---

## MINOR

### N1. Three places state `base_tick -512` for a NO_MID column; the producer emits `0`, and the tree contradicts itself

`frontend/src/features/heatmap/engine/renderState.ts:73-75`,
`frontend/src/features/heatmap/engine/renderState.test.ts:128-130`,
`frontend/src/features/heatmap/engine/enginePriceWindow.test.ts:84-86` and `:29`/`:89`

All three say a no-mid column carries `mid_tick 0`, "hence `base_tick -512`", and two of them
present it as a 2026-08-30 measurement against production. `column.py:112-116` short-circuits
**before** `base_tick = mid_tick - ROW_COUNT // 2` is ever computed and packs `base_tick = 0`:

```python
if mid_tick is None:
    return _HEADER.pack(
        MAGIC, VERSION, flags | FLAG_NO_MID, 0, 0, epoch_ms,
        0, ROW_COUNT, 1, 0, 0, 0, tier, 0, source_count,
    )
```

`bkh2.test.ts:253-266`, in this same fix cycle's scope, builds its header-only frame with
`baseTick: 0` - so the repository holds both derivations and they disagree. The `mid_tick 0`
half is right; the `-512` half is not.

Behaviour is unaffected today, because `carriesAnchor` keys on the flag and both 0 and -512 are
equally disjoint from a real band. It matters because `enginePriceWindow.test.ts:89` builds its
NO_MID fixture at `-512`, so the suite exercises a column shape the wire cannot carry and the
real `base_tick 0` shape is tested nowhere; and because the next reader who reaches for a
value-based guard instead of the flag will write one that never fires.

*Fix:* correct the three comments to `base_tick 0`, and change `columnAt` so a NO_MID column
gets base 0. Under this repo's own "the record goes to the record" rule the measured claim
belongs in `docs/market-dynamics-ledger.md` or a `Dnnn` row with the comment citing it.

### N2. `HeatmapEngine`'s texture-limit docstring is now false, and the test written in the same cycle says so

`frontend/src/features/heatmap/engine/HeatmapEngine.ts:160-163`

> "The texture is `TEX_ROWS` wide by `RING_CAPACITY` tall, so 2,400 is the dimension that
> binds, against WebGL2's guaranteed minimum of 2,048"

With `TEX_ROWS = 4096` the binding dimension is 4,096, not 2,400. `regions.test.ts:148-152`
states the correction explicitly ("the binding dimension moved off the ring's 2,400 and onto
the texture"), so the test and the code it documents now contradict each other. The code itself
is right (`Math.max(RING_CAPACITY, TEX_ROWS)`), which is why nothing caught it.

*Fix:* one sentence.

### N3. `clear()` does not null `viewportBaseTick`, so the first column of a new page resolves against a base derived from a different dataset

`frontend/src/features/heatmap/engine/HeatmapEngine.ts:394-398`

`clear()` rebases the ring and nulls both indices but leaves `viewportBaseTick` set. The real
caller is `clear()` -> `setColumnPeriod()` -> `ingest()` on every reply
(`heatmap/chart/useChartHeatmap.ts:172-179`), so the first column of a freshly fetched page
takes the `viewportBaseTick !== null` branch at `HeatmapEngine.ts:320-321` and re-derives only
if it happens to fall outside the *previous* view's band. When it falls inside, the wide new
union is never consulted and the older bands in the page are silently clipped by
`mapColumnIntoScratch` until some later column walks out - on precisely the zoom-out-to-a-new-tier
transition Fix 2(b) exists to serve. `regions.test.ts:135-144` is the arm that walks this path
and it asserts only `columnCount` and `tsAt`, so it cannot see it.

Nulling it is cheap: at that moment `firstAbsIdx === lastAbsIdx === absIdx`, so
`oldestDrawable()` equals `absIdx` and the forced rebuild's `dirtyRange` is a single slot.

*Fix:* `this.viewportBaseTick = null;` in `clear()`, plus an arm asserting `priceView` is the
`{rowAtBottom: 0, rowSpan: TEX_ROWS}` default straight after a clear.

### N4. The bench's re-derive premise comment is now false in its second clause

`frontend/scripts/bench-heatmap-rederive.mjs:330-335`

> "every column already in the ring drops its band below the middle of the texture and reads
> GROUND there, while the arriving one is re-centred and still reads as book"

Traced with the new geometry: at the jump the ring holds bases ~20,005-20,299 plus the jumper
at 23,499, so `m ~ 3494 > 3072` and the low clamp binds, giving `viewportBaseTick = 20,427`.
The jumper then sits at offset 3072, its band covers texture rows 3072-4095 and its levels land
at rows 3520-3647. Mid height is row 2048, so **the arriving column reads GROUND too**. The
assertion `ground > width * 0.9` still passes and still discriminates (without a re-place, 2,399
of 2,400 columns would show their levels at rows 1984-2111, straddling 2048), so the check is
sound - but its stated reasoning is not, and "a base 600 ticks higher" is not the actual delta
either (1,963 post-fix; it was 3,499 pre-fix).

*Fix:* re-derive the comment. The assertion itself needs no change.

### N5. The 39.3 MB staging buffer is allocated before the device is asked whether it can be served

`frontend/src/features/heatmap/engine/HeatmapEngine.ts:266-269` precedes `:271-275`

The constructor allocates `new Uint16Array(RING_CAPACITY * TEX_ROWS * 2)` - now **39.32 MB** -
and only then calls `getContext('webgl2')` and `textureLimitOk`. A device that gets refused
(`regions.test.ts:207-221` is the arm for it) pays 39.32 MB of JS heap for an engine that is a
permanent no-op. The ordering pre-dates this cycle; the size doubled in it.

Second-order, and unmeasured because I cannot run vitest: `regions.test.ts` constructs about 18
engines and `enginePriceWindow.test.ts` seven, so those two files now churn roughly **1.0 GB**
of transient allocation between them, and the headless gate's `probe.churn(32)` phase
(`headless-heatmap.mjs:683-694`) about **1.26 GB**. GC should keep up; I have no measurement
either way and am flagging it rather than asserting it.

*Fix:* move the two staging allocations below the `this.gl` assignment and skip them when the
context was refused.

### N6. `carriesAnchor`'s docstring gives a reason that is narrower than the guard

`frontend/src/features/heatmap/engine/renderState.ts:70-81`

The docstring explains only the NO_MID half. `FLAG_UNSEEDED` is also excluded and for a
different reason (an unseeded column has no book to place, so its band is not a claim about
price), which nothing here records. Arm 8 of `renderState.test.ts` pins the behaviour, so this
is a record gap rather than a defect - but the two exclusions are not the same argument and
collapsing them is how one of them later gets removed as redundant.

*Fix:* one clause.

---

## Refuted (raised, attacked, died)

**R1. The unguarded `anchorUnion()` returning an empty union and poisoning `viewportBaseTick`
with NaN forever.** This was the dispatch's first invitation and I had it written up as a
blocker before killing it. The failure would be real if reachable: `lo = Infinity`,
`hi = -Infinity`, `centred = Infinity - Infinity = NaN`, then `Math.max(NaN, x)` is NaN,
`viewportBaseTick = NaN`, `needsReDerive` returns **false** forever (both comparisons are false
against NaN, so it never rebuilds again), `?? 0` at `HeatmapEngine.ts:608` does not catch NaN,
every column maps to nothing, and `viewForPrices` hands the shader a NaN uniform. It is not
reachable. I walked all six paths the dispatch named:

- *first column of a fresh engine* - `rebuild` requires `carriesAnchor(column.header.flags)`
  (`:320`), the column is written to the ring at `:310` before the decision, and after the write
  `firstAbsIdx === lastAbsIdx === absIdx` so `oldestDrawable()` equals `absIdx` and the walk's
  single iteration reads it back;
- *after `clear()`* - identical, `rebase` only fills `slotIdx` with -1;
- *a backwards column* - refused at `:306-309` before it can reach anything;
- *a same-bucket overwrite* - `absIdx < lastAbsIdx` is false for equality, `ring.write`
  overwrites the same slot and `read` returns the new column (`regions.test.ts:117-126` is that
  case);
- *a forward jump that wipes the ring* - `ring.write:131-133` fills `slotIdx` with -1 **before**
  writing at `:137-143`, so the arriving slot always survives its own wipe; `oldestDrawable()`
  then becomes `lastAbsIdx - 2399` and the walk finds 2,399 nulls and the one live slot;
- *a tier change* - `setColumnPeriod` clears through `clear()`, keeping ring and engine on one
  period.

I also chased the one way the two `carriesAnchor` calls could disagree - `ring.ts:87` stores
flags in a `Uint8Array`, so a bit above 0x80 would be truncated on the read-back and a column
could anchor on the header while failing on the slot. `bkh2.ts:75` reads flags as
`view.getUint8(5)` and every constant is 0x01..0x80, so both sides are byte-exact. The
docstring's argument at `HeatmapEngine.ts:336-341` holds. **The guard is genuinely unnecessary
today.** Note what it rests on, because it is not local: it needs the `rebuild` condition to
keep `carriesAnchor` as its first conjunct, and it needs `ring.write` to keep wiping before it
writes. Neither is stated at either site.

**R2. `carriesAnchor` rejecting priced rollup columns, because FLAG_NO_MID rides the monotone
OR up the tier ladder the way DIVERGED does.** If it did, most tier-4 columns would carry it
while holding a perfectly good `mid_tick`, and none of them would anchor.
`sampler.py:48` is `_MONOTONE_FLAGS = FLAG_RESYNC | FLAG_SATURATED | FLAG_SUSPECT | FLAG_DIVERGED`
- NO_MID is not in it, and `:419` ORs only that mask. A tier column carries NO_MID only when
`tier_state.mid_tick is None`, i.e. no source in the whole bucket produced a mid, and
`encode_column` then packs base 0. Dead.

**R3. Raising `TEX_ROWS` excluding a class of devices.** `textureLimitOk`'s requirement moved
from `max(2400, 2048) = 2400` to 4096, so parts reporting `MAX_TEXTURE_SIZE` in [2400, 4095]
are newly refused. In practice implementations report powers of two (2048 / 4096 / 8192 /
16384), so that band is empty: a device at 2048 already failed and one at 4096 still passes.
`regions.test.ts:161-166` states the tradeoff explicitly as accepted. Not a finding.

**R4. Every ordinary live arrival paying the full-texture upload once the ring seam is crossed.**
`uploadBook` takes the whole-texture branch on `firstSlot + span > capacity`
(`uploadRange.ts:127`). For a span-1 range `firstSlot` is at most 2399, so the sum is at most
2400 and the strict comparison never fires. Only a range spanning the seam **after a gap** can
wrap. Dead.

**R5. The two gate mirrors pinning a weaker property.** This was the dispatch's second explicit
invitation and I verified it end to end; both are exact re-derivations.
`heatFixture.mjs:30`: the gate feeds 2,410 columns at a fixed `BASE_TICK = 20000`, so the first
column takes `viewportBaseTick === null`, `anchorUnion` returns `{20000, 21024}`, `W = 1024`,
`centred = 20000 - 1536 = 18464`, neither clamp binds, and no later column re-derives -
`VIEWPORT_BASE_TICK = BASE_TICK - 1536` is what the engine actually adopts.
`BAND_FIRST_ROW = 1984`, `BAND_LAST_ROW = 2111`, straddling row 2048 as the comment claims.
`headless-heatmap.mjs:416-419`: `ROW_AT_BOTTOM = 1536` keeps `LO_PRICE = (18464 + 1536) * 0.5
= 10000 = BASE_TICK * TICK`, identical to the pre-fix `(19488 + 512) * 0.5`. The band therefore
occupies pane fractions `(1984-1536)/640 = 0.700` to `(2111-1536)/640 = 0.898`, which is
**exactly** its pre-fix position `(960-512)/640` to `(1087-512)/640`. The `FRACS` ladder splits
5 in-band {0.72, 0.75, 0.80, 0.85, 0.88} and 9 out, against a premise requiring 2 and 4. Every
downstream colour assertion means the same thing it did. The `rowBottom` constants 5000 and
-3000 for the off-texture arms still sit outside a 4,096-row texture, though 5000 is now only
904 rows clear of the top rather than 2,952, and would fail loudly rather than vacuously if
`TEX_ROWS` grew again.

**R6. Stale staging rows uploaded on a wrapping range.** `staging.book` persists across calls and
a wrapping range uploads all 39.3 MB including slots the walk did not touch
(`uploadRange.ts:63-66`, `:127-131`). Every slot the shader can sample is inside
`[oldestDrawable, arriving]`, which a rebuild covers in full; anything outside is bounded out
by `uCount` at `HeatmapEngine.ts:88-91` before any `texelFetch` runs. Deliberate and safe.

**R7. A corrupt or adversarial `base_tick` overflowing the clamp or the staging index.**
`decodeBkh2` does not range-check `base_tick`. A frame at `-2^31` that carried no NO_MID or
UNSEEDED bit would anchor and make `W ~ 2^31`; the arithmetic stays finite, `centred` goes
hugely negative, the low clamp binds and the result is `newestBase - 3072`. In
`mapColumnIntoScratch` the huge `srcStart` drives `count` negative and it returns 0 without
writing. Degrades gracefully.

---

## Open questions (neither confirmed nor refuted)

1. **Does the GC 3-day range actually exceed 3,072 ticks?** B1's *degree* turns on this;
   B1's *existence* does not, because the halved headroom at the measured `W = 2568` needs no
   threshold crossing. Settle it with `max(mid_tick) - min(mid_tick)` over rolling 3-day tier-4
   windows for GCZ6, against the threshold 3072 and the fix's own one-day 1544.
2. **Was BENCH 4 re-run on `08aae177`?** The `TEX_ROWS` constant was updated and `WALK`/`JUMP`
   were not, which reads like a constant sweep rather than a re-measurement, and the stale
   premise comment at `:330-335` points the same way. I cannot check: no git, no node.
3. **Is `mix(GROUND, colour, 0.45)` enough separation for a trader?** A dimmed high-liquidity
   level and a bright low-liquidity one can land near each other in the ramp, which would make
   size ambiguous exactly where the pane is most distrusted. That is a judgement about what a
   trader reads, which under this repo's rules is the operator's call and not mine; I flag it
   only because M3 means nobody has looked at the pixels.
4. **Whether the working tree still matches `08aae177`.** Two sessions share this tree with no
   branches. Every line number here is a working-tree number and I could not diff.

---

## What I verified, and what I could not

**Verified by reading and by hand arithmetic** (each re-derived independently, not read off a
comment):

| Claim | Result |
| --- | --- |
| `viewportBaseFor` always returns an offset in `[0, DRIFT_BUDGET]` | holds on every input, including infinities and 2^31 |
| The three clamp regimes and the boundary `p <= c` / `p >= 3072 + c` | derived; `c = ceil((W - TEX_ROWS)/2)` |
| `reDerive.test.ts` arms 6-9 arithmetic | all four correct: 33464, 36928, 10000, 3464 |
| `enginePriceWindow.test.ts` arms | correct, and the union arm genuinely discriminates union- from newest-centring (24 vs -976) |
| `3348.8 / 0.1 === 33488` in IEEE double | exact, so the price-window arms are not float-fragile |
| `heatFixture.mjs` / `headless-heatmap.mjs` mirrors | exact re-derivations; band at pane fractions 0.700-0.898 either side of the change (R5) |
| Shader colour constants vs the fixture's bytes | SCAR (87,15,31), GROUND (5,5,8), UNSEEDED (33,33,41) all match `HeatmapEngine.ts:64-66` at 8 bits |
| `anchorUnion` non-emptiness on all six ingest paths | holds (R1) |
| `_MONOTONE_FLAGS` membership | NO_MID absent (R2) |
| NO_MID frame's packed `base_tick` | 0, not -512 (`column.py:112-116`) (N1) |
| `uploadBook` span/wrap consistency with the texture's `4096 x 2400` shape | consistent |
| `anyBook` gating the book upload but not the metadata | safe; the shader returns before any `texelFetch` for scar and empty |
| Span-1 ranges never taking the wrapping branch | proved (R4) |

**Could not check - Bash is dead in this session, probed twice hours apart, sandbox on and off:**

- `npx vitest run src/features/heatmap` - **not run**. No test result in this report is
  observed; all of it is read.
- `npx tsc -b` - **not run**.
- `node scripts/headless-heatmap.mjs` and `node scripts/bench-heatmap-rederive.mjs` - **not
  run**. Both are named above as the instruments that would settle B1 and M1.
- Every git command, including `git diff 6410b8c6 08aae177`, `git show <sha>:<path>` and the
  per-commit split. I could not confirm which of the five commits touched which line, nor that
  the working tree still matches `08aae177`. I looked for a fallback: the untracked
  `rev8.diff.txt` in the repo root matches none of
  `features/heatmap|TEX_ROWS|viewportBaseFor|UNCONFIRMED_FLAGS|carriesAnchor`, and
  `Glob *.diff*` returns only that file. There is no on-disk substitute.
- Any production SQL, which is what open question 1 needs.

Per the dispatch I ran no `npm run build`, no `npm test`, no deploy script, and opened no `.env`
file. I read nothing from the Codex leg.

---

# ADJUDICATION (Opus 5 at max, 2026-08-31)

Written after both legs landed and both reports were committed unread (`d7f03a28` this one,
`436a22e6` the Codex leg). Each finding below is accepted with the change that closes it, or
refuted with the line that refutes it. Every arithmetic claim here I re-derived myself rather than
taking from the leg, because the leg had no Bash and so observed nothing.

## The headline: four findings across two blind legs are ONE defect

B1 here, and M1, M2 and N3 elsewhere, are the same root cause reached by four routes:

> **The rebuild trigger reads only the arriving column's base against the current viewport. It
> never asks whether the union it exists to hold still fits, is still centred, or has left the
> newest column any room to walk.**

- **B1** (this leg, analytic): the union clamp spends the spare rows on history, so at the
  measured W = 2568 the live edge keeps 764 ticks instead of 1,536.
- **Codex M2** (measured on the engine path): a growing union consumes half the remaining
  headroom on each rebuild, so a history batch rebuilds five times, not the "about two" my plan
  asserted when it rejected a batch pre-pass.
- **Codex M1**: a same-bucket overwrite can shrink the union back to a fitting size, and nothing
  re-centres, so the clip persists.
- **N3**: `clear()` leaves `viewportBaseTick` set, so the first column of a new page can fit a
  stale base and never trigger the walk that would centre the new dataset.

Two legs blind to each other converging on one mechanism by different methods is the strongest
result this council produced, and it is what makes B1 a blocker rather than a tuning note.

## Verdicts

| # | claim | verdict | what settled it |
|---|---|---|---|
| B1 | the union clamp starves the live edge | **ACCEPT** | reproduced: at W = 2568 with price at the top, `centred = unionLo - 764`, offset 2308, headroom `3072 - 2308 = 764` against fix 2(a)'s unconditional 1,536. At W >= 4096 the offset pins to 3072 or 0 and every new extreme rebuilds |
| M1 | the bench was not re-derived | **REFUTED** | it was. `bench-heatmap-rederive.mjs:3` reads "3072 rows of walking room", `:57-58` `WALK = 300` "well inside D17's 3072-row band", `:60-63` `JUMP = 3200` with a comment reasoning explicitly about the union-aware re-centring, `:66` `TEX_ROWS = 4096`, `:69` `BOOK_BYTES = 2400 * 4096 * 4`. And JUMP is correct for its purpose: the returned base is at most `newestBase`, so a +3200 jump gives an offset of at least 3200 and always trips. Residue accepted: `:15-19` says it reports and does not gate, which the file states about itself deliberately, and the doubled cost is already at `:69` |
| M2 | no test drives the engine into the clamp; arms 7 and 8 assert the zero-headroom state | **ACCEPT** | `reDerive.test.ts:98` asserts 36928 for a newest base of 40000, offset exactly 3072, zero room above. `:105` asserts 10000 for a newest base of 10000, offset 0, zero room below. Neither comment says so. The only engine-level union arm is `enginePriceWindow.test.ts:62-81` at W = 3024. The mutation anomaly is explained: arm 4 at `:63-65` calls `viewportBaseFor(departed)` with no union, so "7 of 7 killed" pins the DEFAULT path and 1536 is `floor((4096-1024)/2)` |
| M3 | every fixture column is `flags = 0`, so the dim branch is rendered by nothing | **ACCEPT** | `heatFixture.mjs:59` is `view.setUint8(5, 0); // flags`. Fix 1 took `mix(GROUND, colour, 0.45)` from ~nothing to 38.1% of tier-4 columns, and no pixel in the gate exercises it. The caveat holds too: `headless-heatmap.mjs:473` is `isBook = (r) => r.distinct >= 8`, and a dimmed ramp still has eight distinct colours, so a flagged column alone would not discriminate |
| N1 | `base_tick -512` is stated but `column.py` packs 0 | **ACCEPT, narrowed** | `column.py:114-115` packs `0` in the `base_tick` field on the NO_MID branch, before `:118` computes `mid_tick - ROW_COUNT // 2` on the path that never runs for it. So the general `mid - 512` formula is RIGHT (`reDerive.test.ts:8` is fine) and only the NO_MID special case is wrong: `renderState.ts:73-74` and `enginePriceWindow.test.ts:29`, `:84-86`. This corrects my own defect-3 measurement, which the plan and the task file both carry |
| N2 | the `textureLimitOk` docstring is now false | **ACCEPT** | `HeatmapEngine.ts:160-163` still says 2,400 is the dimension that binds against WebGL2's 2,048 floor. With `TEX_ROWS = 4096` it is 4096 that binds, and the sentence inverts the device consequence the fix-set row has to state |
| N3 | `clear()` leaves `viewportBaseTick` set | **ACCEPT** | and it is not minor. The plan's stated reason, that the first anchored column "either fits the stale base or triggers a rebuild whose walk covers the new reply", is wrong in the FITS branch: fitting a stale base does not centre the new union. A tier change keeps the same instrument, so the new page's bases usually do fit, which is precisely the zoom-out transition fix 2(b) exists for |
| N4, N5, N6 | bench premise comment, staging allocated before the capability check, `carriesAnchor` docstring half | **ACCEPT** as written, folded into the fix set below |
| R1 to R7 | seven refutations | **CONCUR** | spot-checked R1's load-bearing conjunct at `HeatmapEngine.ts:320`: the `carriesAnchor(column.header.flags) &&` guard does gate the `anchorUnion()` call, so the unguarded-NaN path is unreachable as the leg argued |

## The fix set

Root first. C1 closes B1, both Codex majors and N3 together, because they are one defect.

- **C1a, the headroom floor.** `reDerive.ts` gains `MIN_HEADROOM = DRIFT_BUDGET / 4` and clamps
  the OFFSET into `[MIN_HEADROOM, DRIFT_BUDGET - MIN_HEADROOM]` after centring, before the
  existing whole-band clamp. Derived and checked against every existing arm: arm 9's self-union
  stays 3464 and arm 4's 1536 is untouched, so the symmetric single-column property survives;
  arm 6 moves 33464 to 33696 and still holds the whole union with 768 of room instead of 536;
  arm 7 moves 36928 to 37696 and arm 8 moves 10000 to 9232, which are exactly the two zero-headroom
  assertions M2 found. Re-running Codex M2's 2,400-column fixture under this takes the cascade from
  **five rebuilds to two**. It also makes the code agree with `reDerive.ts:33-45`, which already
  says the live edge is the thing to protect and is the second half of B1.
- **C1b, the trigger sees the union.** `clear()` nulls `viewportBaseTick` (one line, closes N3).
  For Codex M1, cache the union on each rebuild and, on a same-bucket overwrite, recompute only
  when the outgoing base was one of the cached extremes. That is O(1) on the live path, where a
  per-column `anchorUnion()` walk over 2,400 slots would not be.
- **C1c, the batch pre-pass, now taken.** My plan rejected it on an estimate of "about two
  rebuilds" that the Codex leg measured at five. Under C1a the estimate becomes true, and two
  synchronous 39.3 MB uploads inside one `ingest` is still ~30 ms against S4's 33 ms. For a batch
  of more than one column, position the viewport once from the union of ring and batch before the
  loop stages anything. The loop is otherwise unchanged.
- **C2**, Codex M3: `columnTreatment` returns `'empty'` for `FLAG_NO_MID`. Confirmed against the
  shader: `HeatmapEngine.ts:111-113` paints `empty` as UNSEEDED while `:124` paints a zero-size
  `normal` as GROUND, so the two states are visibly different by design and a NO_MID column
  currently claims "book present, nothing resting" when it means "no mid".
- **C3**, M3: the gate fixture gains a flagged column, and an assertion that compares the SAME row
  across a flagged and an unflagged column by distance to GROUND. `distinct >= 8` cannot do it.
- **C4**, M2: an engine-level arm that drives a union wider than the texture, and headroom stated
  in the comments of the arms that turn on it.
- **C5**, N1: `renderState.ts:73-74` and the `enginePriceWindow.test.ts` fixture corrected to
  `base_tick 0`, with the plan and the task file. The arm's expected literal is unaffected, since
  the low clamp binds at 30928 from either base.
- **C6**, N2, **C7**, N4 to N6, and the two Codex minors, as written.

Red first for C1, C2 and the trigger change; C5 and C6 are corrections with no behaviour to pin.

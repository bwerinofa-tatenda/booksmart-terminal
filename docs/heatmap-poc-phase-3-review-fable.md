# Heatmap POC phase 3 - adversarial review (Fable)

```
STATUS: complete
LAST UPDATED: full review written: findings F1-F4, refuted list, bench/cost-model
  analysis, plan-drift table, verdict SHIP with record corrections
CHECKED: everything in scope. Engine sources (HeatmapEngine.ts, uploadRange.ts,
  renderState.ts, ring.ts, mapColumn.ts, reDerive.ts, dirtyRange.ts, column.ts), all
  their tests, columnSource.contract, heatmapLayout.contract, heatmapDevRoute test,
  HeatmapDevPage.tsx, heatMailbox.ts (context only), headless-heatmap.mjs,
  heatFixture.mjs, bench-heatmap-rederive.mjs, the step log incl. the D440 mutant
  table, plan :2857-3061, work-inventory rows D440/D441/D442.
CONFIRMED: F1 (D442 steady-spike claim unsupported, count bounded at 39 not 1),
  F2 (staging-mirror wrap property unpinned by any instrument), F3 (bench p95==worst
  at n=20, comment's rationale false), F4 (dev rAF loop dies permanently on an
  ingest throw).
OUTSTANDING: nothing. Three commands for the caller are listed under "What would
  settle the open items".
```

Subject: the 24 phase-3 commits `9a7f1903`..`b139b260` (step 3.0 RED through D440),
reviewed at revision `2489e25e3c6bf0370edfca7101b60cbe02dfb563`.

## Review environment limitation (it shapes everything below)

The Bash tool in this session executes nothing: every command returns empty at exit 0
with no side effect, measured independently by the previous leg (six probes) and by the
caller. This review is therefore **code reading only**: no vitest, no tsc, no headless
gate, no bench, no `git show` were run by the reviewer. Where a claim would normally be
settled mechanically, the command that would settle it is named.

**The revision question from leg 1 is CLOSED, by the caller's measurement:**
`git diff --name-only 2489e25e..ca24b9fe -- frontend/` empty,
`git status --porcelain -- frontend/` empty. The working copy of every `frontend/` path
is byte-identical to the reviewed revision, so `path:line` cites the working copy.

**Gate results are the CALLER's measurement, taken at `2489e25e`, not mine:**

| gate | result |
|---|---|
| Python suite | 7,040 passed, 1 failed (D348/D438 known intermittent, unrelated) |
| Python lint (ruff --no-cache) | clean |
| frontend suite (vitest) | 1,705 tests / 157 files, all pass |
| typecheck (tsc -b --noEmit) | rc=0 |
| legacy gate | clean |
| headless GPU gate | green on all 8 assertions, getError zero |
| bench forced re-derive | ~31-34 ms median (3 quieted runs), vs 60.90 ms before D440 |

## Held as already-decided (not findings, per dispatch)

1. S4 fails (~34 ms median vs 33 ms bar); operator accepted, D442. In scope: whether
   the measurement is sound. (Answered below: the re-derive half is sound; one steady-
   path claim in the D442 row is not, which is F1.)
2. D17 geometry (TEX_ROWS 2048 / COLUMN_ROWS 1024 / DRIFT_BUDGET 1024) is held.
3. D440's texture-orientation swap is held as shipped design; correctness checked below.

## Verdict

**SHIP.** No blocker, no major defect in shipped code. The index arithmetic, the ring
generation, the re-derive boundary, the D440 upload shape, and the shader mapping all
check out by hand. The four findings are: one reasoning defect in the D442 record (F1,
major, one-line fix to measure), two test-strength gaps (F2, F3, minor), and one
dev-route robustness edge (F4, minor). No escalation: nothing irreversible, nothing on
the live path, and this is a phase close, not a plan close. One process note: the plan
(`docs/heatmap-poc-plan.md:2861-2868`) specifies this phase gate at `max` effort; the
step log records that the per-dispatch knob does not exist, so this run is `xhigh`.
That deviation is recorded there, not silent, but the plan's own bar was not met.

## Cull

**16 raw -> 4 verified findings + 1 analysis answer, 11 refuted.** Raw candidates:
staging-mirror unpinned; D442 steady-spike claim; rAF loop death; totalOf flattery;
MAX_TEXTURE_SIZE; out-of-order ring wipe; bench p95==worst; engine meta wrap branch
untested (folded into F2); shader transposition; reDerive off-by-one; mapColumn
clipping; engine meta upload subarray; dirtyRange inversion; rewritten arms restating
the implementation; gate assertions vacuous; dispose leak. The last ten are in the
Refuted section with reasons.

## Findings, most severe first

### F1 [major] `docs/work-inventory.md:471` (D442 row): "the spike is one isolated event in 800" is not supported by the evidence cited, and the unmeasured alternative is materially worse

The row dismisses the 179-196 ms ordinary-arrival worst with: p95 of 800 is the 40th
worst sample, steady-sync p95 is 5.7-7.5 ms, therefore "the spike is one isolated
event in 800, reproduced at the same magnitude in all three runs".

That inference overreaches. p95 = `s[floor(0.95*800)]` = the 40th-worst sample
(`bench-heatmap-rederive.mjs:133-137`), so a p95 of 7.5 ms bounds the count of
~190 ms samples at **39, not 1**. Up to 39 spikes hide below that p95 by
construction. And the bench's own structure predicts a mid-size count of exactly this
shape: each trial's 2,400-frame refill is fed **untimed** through 12 `page.evaluate`
chunks (`:289-292`) and nothing fences the queued GPU work before the timed steady
batch starts, so **the first steady sample of trials 1..19 pays the residual drain of
the refill burst it follows** - in the `sync` column only, which matches the row's own
observation that the spike "is entirely in sync and not in ingest". Trial 0 is
protected because the `syncFloor` block (`:304-314`) runs 21 draining sample() calls
between its refill and its steady batch - which is also why the row's proposed
mechanism, "a first-draw warm-up, shader link plus pipeline plus first readback",
fits poorly: by the first timed steady sample the shader linked at page load and at
least 21 draw+readback cycles have completed. The consistent ~190 ms magnitude across
all three runs (193.2 / 195.8 / 179.2) also favours a structural per-trial event over
a random GC pause.

Why it matters: the caller's dismissal ("isolated event") needs the count to be ~1.
If the count were instead ~20-39 and the events were NOT at trial boundaries, the
steady path would be hiding up to one ~190 ms stall per 20-40 columns, which at 20 Hz
is a jank every 1-2 s and would overturn the "re-derive is the only hazard" framing.
The trial-boundary reading makes them a harness artifact with no production analogue
(production never queues a 2,400-column burst; the mailbox caps at 4,
`heatMailbox.ts:20`) - but that reading is my hypothesis, and the row's is a guess it
itself labels as unmeasured, while still asserting the count as fact one sentence
earlier.

**Fix:** run the discriminator D442 already names, extended to print position: log
the indices of `steadyRows` where `totalOf(r) > 50` (one line at
`bench-heatmap-rederive.mjs:445`). Prediction under the backlog reading: indices at
multiples of 40 (first sample of each trial), excluding 0. Prediction under the
warm-up reading: index 0 alone. Then correct the D442 sentence either way; the S4
verdict itself does not move (it rests on the re-derive worst, which is measured).

Status: CONFIRMED as a reasoning defect by reading; the count/position question needs
the one-line run, which I cannot execute in this session.

### F2 [minor] `uploadRange.ts:63-66` + `HeatmapEngine.ts:380-385`: the property D440's own doc comment declares load-bearing - the staging is a persistent faithful mirror across calls - is pinned by no test, no gate, and no bench premise

The wrap branch of `uploadBook` (`uploadRange.ts:127-131`) and of the engine's meta
upload (`HeatmapEngine.ts:380-385`) send the ENTIRE staging buffer, including slots
the current walk did not touch. Correctness therefore depends on staging content for
unwalked slots being current - the "outlives the call" property the `ColumnStaging`
comment states. The shipped code satisfies it (I traced every path: every drawable
slot is refreshed either by its own arrival's range or by the rebuild walk that
follows any viewport-base change). But nothing mechanical would notice if it broke:

- A mutant that clears `staging.book` at `uploadRange` entry (or allocates a fresh
  staging per call) survives **every** vitest arm: arms 6 and 8 exercise the wrap
  branch on a fresh, all-zero staging; arm 10 pins persistence across calls but both
  its asserted slots are walked by the second call, so a clear-at-entry rewrites them
  before the assertion reads them.
- The headless gate never drives a wrapping range: its only multi-slot range is the
  gap arrival at ring slots 400..405 (EPOCH0/50 % 2400 = 1600, so grid slot 1200 is
  ring slot 400), and its single-slot ordinary ranges cannot wrap. The comment at
  `headless-heatmap.mjs:45-46` confirms no re-derive either.
- The bench's re-derives DO take the wrap branch (span 2400), but a rebuild walks
  every drawable slot, so cleared-at-entry staging is refreshed before upload and the
  `midRow` premise still passes.

The real-world defect class this leaves open: any regression in staging lifetime
blanks the entire visible history except the walked slots whenever a multi-slot dirty
range (a >=2-column drop) happens to straddle the ring seam, roughly a 5-in-2400
chance per gap, and nothing in CI would go red. The D440 mutation table
(`tasks/heatmap-phase-3-2026-08-27.md:1095-1110`) has no mutant on this property;
its 14 mutants all attack the shape of the upload, not the lifetime of its source.

Related limb: the engine's meta wrap branch (`HeatmapEngine.ts:380-385`) is exercised
only by the bench (rebuild ranges), and the bench is deliberately not in the 3.8 gate
list, so a defect there is caught by nothing that runs at gate time. (A wrong-branch
mutant would raise GL_INVALID_VALUE, which the bench's per-arrival `getError` premise
would catch - if anyone runs the bench.)

**Fix:** one vitest arm: with one persistent staging, upload slot A (non-wrapping),
then drive a wrapping range that does NOT walk A, and assert A's rows appear intact
in the full-texture upload's snapshot. Kills clear-at-entry and fresh-staging mutants
in one arm. Status: CONFIRMED by reading all three instruments; the mutant run itself
needs a working shell.

### F3 [minor] `bench-heatmap-rederive.mjs:49-54` + `:133-137`: the stated reason for 20 trials is false - p95 of 20 still equals the worst

The comment says "20 rather than 5 because 5 makes p95 and worst the same number".
With `at(p) = s[min(n-1, floor(p*n))]`, n=20 gives `floor(0.95*20) = 19`, the last
element of a 20-length sort - identical to `worst`. Separating them needs n >= 21.
Every re-derive table this bench prints therefore shows a p95 column that is the
worst column restated, and the comment claims the opposite. No conclusion in D440 or
D442 leans on the re-derive p95 (both quote median and worst), so the damage is
confined to the instrument's self-description - but a future reader who trusts the
printed re-derive p95 as a tail-trimmed figure is being misled. Fix: TRIALS = 21+, or
correct the comment and drop the p95 column for the n=20 populations. Status:
CONFIRMED by arithmetic on the shipped `stats`.

### F4 [minor] `HeatmapDevPage.tsx:60-71`: one throwing ingest kills the frame loop permanently

`tick` re-arms `requestAnimationFrame(tick)` only after `ingest` returns; there is no
try around the body. `ring.write` throws on any column whose `row_count` differs from
1024 (`ring.ts:74-78`), and `decodeBkh2` accepts a well-formed frame of any declared
row_count (the mailbox decodes at `accept`, so a malformed frame throws at the socket
callback instead - `heatMailbox.ts:39-45` - but a *valid* frame with a different
row_count reaches the ring inside the rAF tick). One such frame, for example a server-side
config change, freezes the heatmap permanently with a single console error, readout
included. For a dev-only POC route this is acceptable, and the loud freeze is
arguably better diagnosis than a skipping loop; it is recorded so the F12 successor
does not inherit the shape unexamined. Status: CONFIRMED by reading; severity minor
because the surface is `/dev/heatmap` only.

## The two bench questions the caller asked

**Is `totalOf = ingest + sync - syncFloor` honest?** Honest within a few ms, with two
opposing biases that roughly cancel and neither large enough to move the S4 verdict:

- *Flattering:* the floor (draw + readback with empty queue, measured 2.6-3.3 ms)
  contains the real draw that every product frame also pays. Subtracting all of it
  removes not just the bench's readback artifact but the draw itself, understating a
  real frame by up to ~3 ms.
- *Conservative:* `sync` serializes the full GPU drain of the upload behind a
  blocking readback. A real frame submits and returns; the upload overlaps the next
  frame's CPU work, and the cost surfaces as compositor deadline pressure, not as a
  main-thread stall. Counting the whole drain overstates the per-frame hit.

The bench's own docstring (`:219-226`) states the second bias correctly ("an UPPER
bound on a real frame"). The sum-not-split rationale (`:373-379`) is sound and is
backed by the measured 27 ms flush-point swing. With S4 missing by 1-16 ms across
runs, the honest statement is D442's: marginal fail, decided on the worst not the
median, and the quiet-host control (the bench's own single-call arm) is a genuinely
good instrument. **The forced-re-derive measurement behind D442 is sound.** The one
unsound sentence in the record is F1's, and it is about the steady path, not the
re-derive.

**Is the 179-196 ms ordinary-arrival worst hiding a per-frame hazard?** The p95
argument as stated does not close the question (F1): it bounds the count at 39, and
the bench's trial structure predicts up to ~19 harness-made spikes of exactly the
observed shape. A strictly per-frame hazard IS excluded (795+ of 800 under 7.5 ms),
and both candidate mechanisms (trial-boundary backlog drain; warm-up) are bench
artifacts with no production analogue. What is NOT excluded by the data as printed is
a periodic ~190 ms stall up to once per ~20-40 columns; one printed index list
settles it.

## Plan-vs-built drift

All deviations found are **declared** in the step log or the plan itself; none is
silent. For the record:

| plan said | built | where declared |
|---|---|---|
| 3.3b arms on a stub GL asserting upload behaviour | pure `columnTreatment`, upload observables moved to `uploadRange.test` | D440 section; renderState.test docstring |
| 3.3c "one texSubImage2D per column" | one per range (D440) | D440 row, held by dispatch |
| 3.7 BENCH 4 has a live arm (10 min NQ, fps, decode-vs-upload split per D25, deflate cost) | only the forced arm built; live arm handed back to operator | step-log STATUS ("3.7's live arm stays handed back") |
| 3.8 gate includes `dotnet test services/rithmic-bridge` | not run | step log :1158-1160, reasoned (no C# change in phase 3) |
| phase gate at `max` effort | this review runs at `xhigh` | step log :210-215 ("max did NOT bind") |
| 3.8 "compare Python figures against the Step 0.0 baseline by count and SHA" | gate table shows counts; no baseline comparison shown in the step log | not declared - the one drift item with no note. Cosmetic: the counts are present, the diff against 0.0 is not shown |

Beyond-plan additions are all test arms declared as such (reDerive arm 5 downward,
renderState arms 5-6, ring arm 6, uploadRange arms 8-10) plus `heatFixture.mjs`
(shared fixture, justified in its header) and `dirtyRange.ts` (step 3.6's own fix).
Nothing built that nobody asked for.

**The rewritten arms question (dispatch §4.3):** arms 1-7 of `uploadRange.test.ts`
still pin requirements, not the implementation: slot-to-row placement with
self-identifying payloads (arm 2), hole preserved not shifted (arm 3), placement
follows the viewport base including the hard-against-the-top row (arm 4, which is
M8's fix and is present at `uploadRange.test.ts:220-227`), per-flag treatment with
cleared rows under scars (arm 5), wrap-goes-up-whole (arm 6), per-column scale_ref
(arm 7). The R3 survivor fix (`FLAG_UNSEEDED | FLAG_DIVERGED`) is present at
`renderState.test.ts:108-112`. Both survivor fixes restored the pin as the step log
claims. The one pin the rewrite did NOT restore is F2's.

## Refuted (checked and found fine)

- **Shader transposition / D440 swap:** `texelFetch(uBook, ivec2(row, col))` against
  a `TEX_ROWS x RING_CAPACITY` texture matches the staging layout (slot-major rows);
  `col = uNewestSlot - (visible-1-x)` with positive mod puts newest at the right
  edge, oldest drawable at the left; meta at `ivec2(col, 0)` matches the
  `RING_CAPACITY x 1` texture. Gate mutants G1/G2 pin both halves with real pixels.
- **`texSubImage2D` argument order:** non-wrap book upload is
  `(x=0, y=firstSlot, w=texRows, h=span)` with a subarray of exactly `span*texRows`
  texels; meta is `(x=firstSlot, y=0, w=span, h=1)`. Both correct.
- **Ring wrap at 2400:** generation in Float64 (absIdx ~3.4e10 exact), refill on
  `delta >= capacity || delta < 0` correct at the exact-capacity boundary (arm 3
  pins it, and its comment records the surviving `>` mutant that forced the pin).
- **`mapColumnIntoScratch`:** srcStart/dstStart/count algebra correct at full
  overlap, both clips, exact-touch disjoint; `scratch.set` cannot overflow.
- **Re-derive predicate:** offset 1024 renders the column exactly into rows
  1024..2047, so strict `>` is right; 1025 rebuilds and re-centres to offset 512
  with equal headroom; downward half pinned by arm 5. The re-centre leaves exactly
  the headroom claimed.
- **`dirtyRange`:** clamps correct at both ends; duplicate and out-of-order arrivals
  produce a self-repaint, never an inverted walk.
- **Out-of-order arrival wiping the whole ring** (`ring.ts:86-88`): conservative
  data loss on a backwards clock step, but it is the plan's own 3.2 arm 5 semantics
  ("another timeline"), deliberate, and pinned.
- **Dispose/rAF leak:** cleanup deletes the probe, cancels the pending rAF id
  (`frame` reassigned each tick, so the held id is the live one), removes the
  canvas, disposes GL objects, and loses the context. Route arms 4, 5, 7 pin each.
- **Gate assertions vacuous?** No: the wrapped-ring premise (shown === 2400), the
  gap-maps-to-a-pixel premise, and the >=8-colours check each guard a vacuous pass;
  `colAt` mirrors the shader's own pixel-centre mapping; a broken dirtyRange yields
  GROUND in the gap (slots 400..404 are first-cycle-empty), failing the scar arm;
  a transposed fetch yields out-of-range texels, which fails the colours arm and the
  ground arm together.
  Fixture levels (rows 448..575 at offset 512 -> texture rows 960..1087) straddle
  the mid-height sample row 1024, so the no-ground arm is load-bearing per column.
- **MAX_TEXTURE_SIZE 2400 > the WebGL2 guaranteed 2048:** the plan already measured
  headless maxTex 8192 (`docs/heatmap-poc-plan.md:3018-3020`); geometry held by D17.
- **`viewportBaseTick ?? 0` fallback** (`HeatmapEngine.ts:373`): unreachable as a
  wrong value - `ingest` always sets the base before `upload` runs.

## What would settle the open items (commands for the caller)

1. F1: add `const spikes = steadyRows.map((r,i)=>[i,totalOf(r)]).filter(([,t])=>t>50)`
   print at `bench-heatmap-rederive.mjs:445`, run once. Multiples of 40 => trial-
   boundary artifact; index 0 alone => warm-up; anything else => reopen the steady
   path. Then correct the D442 sentence.
2. F2: add the persistent-staging wrap arm, then apply the clear-at-entry mutant and
   confirm it dies there and only there.
3. F3: bump TRIALS to 21 or fix the comment.

## What I verified, and what I could not

Verified by hand-derivation against the working copy (byte-identical to `2489e25e`
per the caller): all index arithmetic named in the dispatch, the ring generation
lifecycle, the re-derive boundary at 1023/1024/1025 and -1, the D440 upload shapes on
both branches of both paths, the shader mapping both axes, the gate's fixture
arithmetic (ring slot 1600 for grid slot 0, gap at ring slots 400..404, level band
960..1087 straddling sample row 1024), the bench's walk/jump offsets (512..811, jump
to 1411, re-centre to 512), and the D440 mutant-fix presence in both test files.
Could not run: any test, gate, bench, typecheck, or git command (Bash dead). The
caller's gate table is the only mechanical evidence, and every mechanical claim above
that is not the caller's is derivation, labelled as such.

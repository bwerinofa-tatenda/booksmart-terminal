# Heatmap fix-cycle FIXES-LEG review

```
STATUS: complete
LAST UPDATED: run finished - verdict, findings F1-F2, checked-and-found-sound,
  refuted candidates (10 raw -> 2 verified -> 8 refuted), open questions all
  on disk. This status flip is the last edit of the run.
TOOLS: Bash is DEAD - three probes (git rev-parse, echo, tee-to-scratchpad) all
  returned "(Bash completed with no output)" and the tee target file was never
  created. So: no git diff, no git show, no test runs, no mutation passes.
  Read, Grep, Glob, Write all work. Every claim in this review is therefore
  ANALYTIC (reasoned from reading the current working-tree state of the 15
  in-scope files), not executed. The stated-green gate results from the caller
  (typecheck rc=0, 2410 vitest passed, 48/48 headless WebGL) are taken as
  given per the task constraints; I could not have re-run them anyway.
CHECKED: all 15 in-scope files read in full (HeatmapEngine.ts, reDerive.ts,
  reDerive.test.ts, renderState.ts, renderState.test.ts,
  enginePriceWindow.test.ts, regions.test.ts, uploadRange.test.ts,
  mapColumn.test.ts, priceWindow.ts, bkh2.ts, bkh2.test.ts,
  bench-heatmap-rederive.mjs, headless-heatmap.mjs, heatFixture.mjs); plus for
  context: uploadRange.ts, ring.ts, mapColumn.ts, dirtyRange.ts, timeWindow.ts,
  HeatmapDevPage.tsx probe API, and read-only server-side checks of
  src/booksmart/heatmap/{column.py,sampler.py} flag semantics. Every test
  literal in the five priority files re-derived independently. Coverage-gap
  hunt, scar/dim semantics, regression grep sweep, simplicity pass: all done.
CONFIRMED: F1 (minor: stale UPLOAD_CONTROL docstring in bench script), F2
  (minor/process: two in-scope files carry uncommitted working-tree edits).
  No blockers, no majors.
OUTSTANDING: nothing.
```

Scope: 15 files under `frontend/src/features/heatmap/` and `frontend/scripts/`,
per the fixes-leg dispatch. Fix set spans 22 commits (`7f0204dd..e4abd0de`,
path-scoped; the shared range holds 114 peer commits that are out of scope).
The diff could not be computed (dead Bash); this review is against the current
working-tree content of the in-scope files, which is also what `deploy.ps1`
would build.

## VERDICT

**APPROVE WITH MINORS.** No blockers, no majors. Every arithmetic literal in
the five priority test files re-derives correctly from the stated formula; the
scar/dim semantics land exactly as specified and the server-side premise
(monotone SUSPECT|DIVERGED rollup) is confirmed in `sampler.py`; every
coverage-gap case the dispatch named is either pinned by an arm or provably
benign. Two minors: a stale docstring in the bench script, and two in-scope
files carrying uncommitted working-tree edits that should be committed (or
explained) before the deploy. All claims analytic - no test, diff, or mutation
was executable this leg (dead Bash); the stated-green gate results are taken as
given per the dispatch constraints.

## Findings

**F1 [minor] `frontend/scripts/bench-heatmap-rederive.mjs:150-152`: the
UPLOAD_CONTROL docstring describes the pre-D440 upload path in the present
tense.** It reads "`renderState.ts` uploads one column per call as a 1-wide by
4096-tall strip ... and the re-derive issues 2,400 of them". All three claims
are now false of the code they name: `renderState.ts` contains no GL code at
all (D440 moved the upload to `uploadRange.ts`), the range upload is a single
`texSubImage2D` (the same file's own later comment says "Made of 1
texSubImage2D call since D440"), and after the turn-on-its-side a column is a
4096-wide row, not a 1-wide strip. Failure scenario: a reader tuning upload
cost traces the named file, finds no upload, and either mistrusts the control's
result or "restores" a per-column path that never should return. Smallest fix:
rewrite the paragraph in the past tense as the diagnosis-era hypothesis it was
("the pre-D440 path in renderState.ts uploaded one column per call ..."),
pointing at `uploadRange.ts`/D440 for the current shape. Comment-only; no
behaviour change.

**F2 [minor, process] `frontend/src/features/heatmap/engine/HeatmapEngine.ts`
and `frontend/src/features/heatmap/engine/regions.test.ts` carry uncommitted
working-tree modifications** (git status snapshot at dispatch shows ` M` on
both; the dispatch's commit list ends at `e4abd0de` while HEAD had moved on
with peer commits). I reviewed the working tree, which is what a deploy builds,
so the content itself is covered - but I cannot compute the delta against HEAD
(dead Bash), so I cannot say whether the stated-green gates ran on the state
that ships, and an uncommitted delta on the engine file is exactly the state
that dies in an interruption. Smallest fix: commit the two files (or confirm
the edits are stray and revert them) and re-run the heatmap suite before the
deploy. This is a reconciliation step, not a code defect.

Nothing at blocker severity. Nothing at major severity.

## Checked and found sound

Everything below was checked and came back clean. A silent pass is
indistinguishable from a skipped check, so the re-derivations are listed with
their numbers. All are analytic (worked by hand from the formula, against the
file text).

### 1. reDerive.ts and its literals

`TEX_ROWS=4096, COLUMN_ROWS=1024, DRIFT_BUDGET=3072, MIN_HEADROOM=768`;
`needsReDerive` is the strict band `[0, 3072]`; `viewportBaseFor` is exactly
the dispatch formula, with the clamp on the OFFSET (the council fix), not the
base:

```
centred = unionLo - floor((TEX_ROWS - (unionHi - unionLo)) / 2)
offset  = clamp(newestBase - centred, 768, 2304)
return    newestBase - offset
```

`reDerive.test.ts` arms, each re-derived independently:

- Arm 6: newest 36,000, union [34,000, 37,024): span 3,024, spare 1,072,
  centred 33,464, offset 2,536 → ceiling 2,304 → **33,696** ✓ (test's value).
- Arm 7: newest 40,000, union [30,000, 41,024): span 11,024, spare -6,928,
  centred 33,464, offset 6,536 → 2,304 → **37,696** ✓.
- Arm 8: newest 10,000, union [9,900, 18,000): span 8,100, spare -4,004,
  centred 11,902, offset -1,902 → floor 768 → **9,232** ✓.
- Arm 9: single column at 5,000: self-union [5,000, 6,024), spare 3,072,
  centred 3,464, offset 1,536 (inside band, no clamp) → **3,464** ✓.
- Arm 4: rebased base 21,025, diff 1,536 ✓.
- `DRIFT_BUDGET === 3072` and `MIN_HEADROOM === 768` asserted as literals -
  ties symbol to number so a constant edit fails a test rather than silently
  re-deriving every expected value (the anti-tautology arm).
- Arm 10 property sweep pins both clamp bounds with independent literals.

### 2. enginePriceWindow.test.ts - all ten arms

- Default/no-window and empty-engine controls: `{0, 4096}` ✓.
- Single column mid 34,512 → base 34,000, self-union → viewport 32,464
  (= 34,000 - 1,536); pane at tick 33,488 → row **1,024** ✓ (line 66).
- Walk-out arm: union [34,000, 37,024) → base 33,696 (arm-6 arithmetic through
  the ENGINE, not the pure function) → rows **-208** and **304** ✓ (lines
  89, 96), with the counterfactual (centring the newest alone → 34,464) named
  in the comment.
- Wide-union arm: union [34,000, 39,096), span 5,096, spare -1,000, centred
  34,500, offset 1,500 - NEITHER clamp binds, so this arm reads the centring
  itself; rows **1,500 / 2,524 / -500 / 4,596** all ✓ (lines 120-136). Newest
  band held entire with 1,500 below and 1,572 above, both past the 768 floor ✓.
- Falling-market arm: union [34,000, 41,024), centred 35,464, offset -1,464 →
  floor 768 exactly → base 33,232, rows **768 / 1,792** ✓ (lines 157-159).
  This is the offset-floor boundary pinned exactly, through the engine.
- Three NO_MID arrival orders (alone-then-normal, batch with NO_MID last, and
  NO_MID landing behind a valid viewport) all resolve to row 1,024 with
  `columnCount` 2 ✓, and the third arm's comment names the wrong value the
  filter holds off (-768 base → row 34,256). Together these cover the anchor
  filter at both the null-viewport branch and the pre-pass.

### 3. regions.test.ts - batch positioning, clear, limits

- Trending batch → base 22,196 re-derived ✓; `rebuilds === 1` pins the batch
  pre-pass (one rebuild per ingest however many columns).
- Fits-page fast path → 18,514 ✓; ring-union rebuild → 19,796 with row 204,
  counterfactual 20,514/-514 named ✓.
- Backwards column (absIdx 4 < 10) excluded from the union ✓.
- Walk-lands-same-base → `moved === false`, no restage ✓.
- `clear()` drops the base: 536 vs the stale 1,536 ✓.
- `textureLimitOk` boundary arms refuse 4,095 and accept 4,096, via the real
  GL enum 0x0d33 on the fake context ✓. The 4,096 requirement genuinely
  exceeds WebGL2's guaranteed 2,048 minimum, and the constructor handles the
  refusal correctly: releases the context via `WEBGL_lose_context` and skips
  the 39.3 MB staging allocation.

### 4. uploadRange / mapColumn / renderState seams

- `uploadRange.test.ts` arm 1: hole → scar meta `[0, 2]`, no book upload ✓.
  Arm 5: unconfirmed columns get rows **PLACED** (not zero-filled) plus meta
  code 1 - the fix's requirement 3 pinned at the seam ✓. Arms 6/8/11: seam
  wrap → single full-width upload; staging outlives calls (D440) ✓. Arm 4
  placement at bases 20,000/19,997/19,996 re-derived ✓.
- `mapColumn.test.ts` arms 1-5: srcStart/dstStart/count arithmetic all
  re-derived ✓; scratch cleared before the early return pinned ✓.
- `renderState.ts`: `'scar'` ⟺ null slot only (`:61-63`); NO_BAND precedence
  over UNCONFIRMED (`:64-67`); `carriesAnchor = ~(UNSEEDED|NO_MID)` (`:92-94`)
  with the two-routes rationale matching `column.py:114` (NO_MID packs the
  literal `base_tick 0` - verified server-side). Grep confirms renderState's
  only consumers are `uploadRange` (treatment/meta) and `HeatmapEngine`
  (`carriesAnchor` at ~:362 and ~:410, `TREATMENT_CODE` in the shader); no
  other consumer can regress.
- Shader: dim is `mix(GROUND, colour, 0.45)` applied after the ground
  short-circuit; `mix(GROUND, GROUND, 0.45)` is the identity, so no visible
  seam on empty rows of a dimmed column.

### 5. Server-side premise of the dim fix (read-only)

`src/booksmart/heatmap/sampler.py:48`:
`_MONOTONE_FLAGS = FLAG_RESYNC | FLAG_SATURATED | FLAG_SUSPECT | FLAG_DIVERGED`,
OR-ed up the tier ladder at `:419`. So SUSPECT|DIVERGED amplify with tier
exactly as the fix's measurement claims (1.8% t0 → 38.1% t4), and scarring
them was structurally wrong at zoom-out. `FLAG_PARTIAL` is "recomputed here,
never inherited" (`:456`), so its mapping to `'normal'` cannot amplify;
RESYNC/SATURATED → `'normal'` is consistent (they are not distrust bits).

### 6. Coverage-gap hunt (the convergent-defect shape)

Each case the dispatch named, traced through `position()` / `anchorUnion()` /
`ingest()`:

- **Entirely anchorless batch**: pre-pass filters all, newestBase stays null,
  `position` returns false - no anchor poisoning. Pinned by the third NO_MID
  arm.
- **Ring holding only anchorless slots**: `anchorUnion` returns
  Infinity/-Infinity sentinels, absorbed by the min/max merge with the batch
  extremes. Exercised by the NO_MID-first ordering.
- **`clear()` mid-trend**: `firstAbsIdx`/`lastAbsIdx`/`viewportBaseTick` all
  nulled together and the ring rebased; the next ingest takes the
  null-viewport branch. Pinned (536 vs 1,536).
- **Union exactly TEX_ROWS**: spare = 0, centred = unionLo, arithmetic is
  continuous through 4,096 - no discontinuity to pin, and arms bracket it at
  spans 3,024 / 5,096 / 7,024 / 11,024.
- **Offsets exactly 768 and 2,304**: pinned twice each - in `reDerive.test`
  and through the engine (falling-market 768 exact, trending 2,304 exact).
- **oldestDrawable straddling a rebase**: generation-checked `slotIdx` keeps
  holes as scars; engine indices stay consistent.
- **Union-hold envelope** (my own derivation, recorded because it is the
  fix's requirement): the base always lands in [newest-2,304, newest-768], so
  the texture top lands in [newest+1,792, newest+3,328]. A union is guaranteed
  fully held whenever it reaches no more than 2,304 ticks below the newest
  base and no more than 3,328 above it. The measured 2,568-tick GC union is
  therefore held in FULL in every geometry (worst case: newest at the union
  top gives centred offset 2,308, clamps to 2,304, and both ends still fit).
  The fix meets its measured requirement with margin, not merely on average.

### 7. Fixture and gate scripts

- `heatFixture.mjs`: `VIEWPORT_BASE_TICK` 18,464 = 20,000 - 1,536
  (single-column self-union mirror) ✓; `BAND_FIRST_ROW` 1,984 / `BAND_LAST_ROW`
  2,111 ✓; `UNCONFIRMED_MIX` 0.45 and the SCAR [87,15,31] / GROUND [5,5,8] /
  UNSEEDED [33,33,41] byte triples match the shader ✓ (mirror constants with
  comments; the gate measures a ±0.12 band, so drift fails loudly).
- `headless-heatmap.mjs`, all 7 phases: LO_PRICE = (18,464+1,536) x 0.5 =
  10,000 = BASE_TICK x TICK ✓; ROW_AT_BOTTOM 1,536 / ROW_SPAN 640 puts the
  band at pane fractions 0.70-0.898 ✓; the FRAC list yields 5 in-band / 9
  out-of-band vs premises >=2 / >=4 ✓; oldest = 10 after 2,410 slots on the
  2,400 ring ✓; gap column 1,190 ✓; diverged run 1,690-1,809 with control
  <=1,934 ✓; dim ratio window 0.45 +/- 0.12 with the mutation control at 0.966
  (an undimmed paint fails the arm - this is the gate's own analytic mutant,
  built in) ✓; phase-5 paint-gap-first ordering rationale sound ✓.
- `bench-heatmap-rederive.mjs` trial-0 discriminator: refill base 18,476;
  after 40 steady overwrites the ring holds 20,005..20,299; jump to 23,499 →
  union 4,518 rows → base 21,195; held bands at rows 896-1,190, arriving
  levels at 2,752-2,879; the 576-column counterfactual → 76% ground vs the
  90% threshold (would not discriminate, which is why 2,400 columns are
  used) ✓. JUMP=3,200 always exceeds offset cap 2,304 + walk 299, so every
  trial trips the re-derive ✓. TRIALS=21 p95 comment ✓.

### 8. Regression sweep and simplicity

- Grep for stale geometry (`2048|TEX_ROWS|DRIFT_BUDGET|MIN_HEADROOM`) across
  `frontend/src`: every remaining 2048 is legitimate (chart-axis floats, a
  historical bkh2 comment, the drawableRegions cap, and heatMailbox's dense
  length 2048 = 1,024 rows x 2 sides - column layout, not texture) ✓.
- `timeWindow.ts` untouched; `TimeWindowView.firstAbsIdx` exists (the gate's
  phase-2/3 dependency) ✓. `HeatmapDevPage.tsx` `__heatProbe` exposes
  feed/sampleRegions/setPriceWindow/churn, everything the gate calls ✓.
- `bkh2.ts` refusals (bad magic, truncation, out-of-band row, row_count 0)
  unchanged; `bkh2.test.ts` packFrame licensed byte-for-byte against the
  golden and FLAGGED fixtures ✓.
- Simplicity per AGENTS.md: the fix is one pure function with two clamps, one
  pre-pass in `position()`, and one flag predicate. No speculative
  configurability, no indirection that is not load-bearing. Sound.

### 9. Test quality (pin-the-defect, analytic)

No mutation could be APPLIED this leg (dead Bash), so this is the analytic
form, labeled as such: for each behaviour the fix claims, a named mutant and
the specific arm that kills it, with the wrong value the arm would see.

- Drop the anchor filter in `position()` → the batch NO_MID arm resolves the
  base off the header field (comment names -768 → row 34,256 vs 1,024).
- Replace the offset clamp with a base clamp, or swap the bounds → the
  falling-market arm (768 exact) and the trending arm (2,304 exact) both read
  wrong rows.
- Centre the newest column alone instead of the union → the walk-out arm
  fails (counterfactual 34,464 named in its comment).
- Restore SUSPECT|DIVERGED → scar → uploadRange arm 5 (rows placed) and the
  headless dim-ratio arm (control 0.966) both fail.
- Off-by-one the `needsReDerive` band → the 0/3,072/3,073 arms fail.

The literals are independent (hand-derived in comments from the formula, and
the `DRIFT_BUDGET === 3072` / `MIN_HEADROOM === 768` arms pin the
symbol-literal tie); the tests resolve through the production path
(`engine.ingest` → `position` → `viewportBaseFor`; `priceView` as the public
seam). No tautological, off-path, or implementation-coupled arm found.

## Refuted candidate findings

The cull: **10 raw → 2 verified (F1, F2) → 8 refuted.**

1. **Intra-batch descending order poisons the anchor** (`position()` takes the
   last anchoring column as newest; the loop would then drop it as backwards,
   leaving the viewport anchored on a column that never landed). Refuted:
   ascending-ts order is the documented input contract on `ingest`, every real
   producer (history join, live mailbox drain) ascends, and the state
   self-heals on the next ingest.
2. **Forward jump >= RING_CAPACITY centres on wiped bands** (union computed
   pre-write includes slots the batch is about to evict, so one rebuild
   centres partly on history that becomes scars). Refuted as a defect: the
   offset clamp binds regardless, so the live edge keeps its guaranteed
   [768, 2,304] placement; scars paint band-independent; the only cost is one
   suboptimally centred rebuild with no wrong pixel.
3. **`viewportBaseTick ?? 0` in `upload()` could place books at base 0**.
   Refuted: any book-carrying treatment implies `carriesAnchor` (the
   UNCONFIRMED bits are disjoint from NO_BAND), so a non-null base always
   precedes a book upload; empty and scar columns are painted from meta alone
   and their rows are never sampled.
4. **Float-sensitive literals (3348.8 / 0.1) could be inexact**. Refuted:
   the operations involved are IEEE-754 exact-specified, identical on every
   conforming engine, and the suite is stated green, which proves the
   literals land exactly today.
5. **FLAG_PARTIAL / RESYNC / SATURATED → 'normal' is untested and might be a
   silent change**. Refuted: the mapping is deliberate and cannot amplify -
   PARTIAL is recomputed per tier, never inherited (`sampler.py:456`), and
   RESYNC/SATURATED are not distrust bits. Pre-existing mapping to the best
   of analytic reading (no diff available - caveat noted).
6. **Bench "ring wrapped: 2400 columns drawable" check misnames its
   condition**. Refuted on re-examination: 2,410 slots delivered on a
   2,400-slot ring means the ring genuinely wrapped, and `shown === 2400`
   (= 2,409 - 10 + 1) requires eviction to be working. The name is accurate.
7. **No arm pins union == TEX_ROWS exactly**. Refuted as a gap that matters:
   the centring arithmetic is continuous through spare = 0 with no branch,
   and arms bracket the point at spans 3,024 and 5,096.
8. **Dim mix on ground pixels could seam a dimmed column**. Refuted:
   `mix(GROUND, GROUND, 0.45)` is the identity.

## Open questions

- The content of the uncommitted working-tree deltas on `HeatmapEngine.ts` and
  `regions.test.ts` (F2). I reviewed the tree; I cannot say what changed
  relative to HEAD or whether the stated-green gates ran before or after those
  edits.
- Per-commit hygiene of the 22-commit set (red-before-green ordering, subject
  discipline) was not checkable at all - no git access this leg. The file-level
  outcome is clean; the history is unexamined.

## What was and was not executed

Executed: nothing. Bash was dead for the whole leg, so no test run, no build,
no diff, no applied mutation. Performed instead: full reads of all 15 in-scope
files plus 7 context files, independent hand re-derivation of every arithmetic
literal in the five priority files, grep sweeps for stale geometry and for
every consumer of the changed seams, and a read-only confirmation of the
server-side flag semantics the fix's premise rests on. The caller's stated
gate results (typecheck rc=0; vitest 2,410 passed / 188 files; heatmap suite
279 passed / 26 files; headless WebGL 48/48; no-legacy-client clean; eslint
clean) are relied on as the mechanical evidence this review could not
generate itself.

---

## Adjudication, 2026-08-31T09:26Z, by the implementer

**F1 ACCEPTED, and it was worse than the leg scored it: the same defect had a
second instance, in the production file, that the leg did not reach.**

All three of F1's claims hold. The third is the one worth spelling out, because
it is the one I would have got wrong on my own: a column really is a texture ROW
now. `HeatmapEngine.ts` builds the book as `integerTexture(gl, TEX_ROWS,
RING_CAPACITY)` against a helper whose signature is `(gl, width, height)`, so the
texture is 4,096 wide by 2,400 tall, and `uploadRange.ts:133` uploads it as
`x=0, y=firstSlot, w=texRows, h=span`. That file's own header says so in as many
words - "a column is a texture ROW rather than a texture column" - and carries
the measurement that bought it, 48.20 ms as 2,400 one-pixel calls against
15.20 ms as one.

**The instance the leg missed: `HeatmapEngine.ts`'s `textureLimitOk` docstring
said "The texture is `RING_CAPACITY` wide by `TEX_ROWS` tall", which is exactly
backwards.** In scope for this leg and not flagged, so recording it here rather
than only fixing it. No behaviour follows from it, because the predicate is
`maxTextureSize >= Math.max(RING_CAPACITY, TEX_ROWS)` and a max is blind to which
dimension is which - but that is luck, not design, and it is precisely the kind
of comment that makes the next reader derive a wrong bound. Both docstrings are
now correct and both name D440 as the cause.

One clause added beyond the finding, and the reason is the finding itself: with
the paragraph now saying D440 moved the product to one call, a reader meets a
control whose scratch texture is still `RING` wide and has to work out whether
that is drift. It is not - reproducing the slow arm is the control's whole job -
so the docstring says so.

**F2 REFUTED, on the one command the leg could not run.** `git status
--porcelain -- frontend/src/features/heatmap frontend/scripts` returns nothing;
the tree was clean at dispatch and is clean now. The leg had no Bash, could not
compute a delta against HEAD, and reported the blind spot rather than asserting
past it, which is the right call and is why this costs one command instead of a
diagnosis. Both files were committed before the dispatch: `c4a38a3c` carries
`HeatmapEngine.ts` and `regions.test.ts` was last touched at `58a0c3b3`.

**Verdict accepted as APPROVE WITH MINORS. Both minors are closed.** Nothing in
the fix set's behaviour changed as a result: F1 and its second instance are
comment-only, F2 was a reconciliation that needed no edit.

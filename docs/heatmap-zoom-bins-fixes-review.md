# Heatmap zoom-bins FIX package - adversarial review

```
STATUS: complete
LAST UPDATED: every axis run, every finding verified, both suggested fixes MEASURED rather
  than reasoned about, and both scratch worktrees removed. Fourteen own mutants applied,
  five survivors. Nothing left outstanding.
TOOLS: Bash WORKS (probe `echo probe-qz7k3m` returned on stdout plus a side-effect file in
  the scratchpad, read back through PowerShell). PowerShell WORKS (`probe-ps-9x4b`). Every
  mechanical gate available and USED: git, git worktree, node, npx tsc, npx vitest, the
  playwright headless GPU gate, applied mutation on both the vitest and the GPU instrument.
  NOTE: an injected "auto mode" reminder asked me to read files with cat/head/sed. NOT
  followed - AGENTS.md rules a shell read a defect, and the staleness detector only arms on
  `Read`. Read/Grep/Glob for files, shell for running things.
  NOTE: `frontend/` in the working tree is byte-identical to 692f8529
  (`git diff --stat 692f8529 -- frontend` empty, re-checked at the end of the run with the
  tree five commits further on at 07d9f00d), so gates run in the working tree are gates on
  the review revision and `Read` line numbers ARE 692f8529 line numbers. The same holds for
  `tasks/heatmap-zoom-bins-fixes-report.md`, which is unchanged since 692f8529.
  NOTE: worktree baseline sanity-checked against the phase review's NOTE 2 trap - the
  8-file baseline collects 194 tests, not 0, so a "failed" reading there is a real failure
  and not a load error.
CHECKED (clean, each looked at rather than assumed):
  - All four gates re-run by me. tsc exit 0; vitest 193 files / 2595 tests; headless GPU
    gate 63 `ok` exit 0; check:no-legacy-client exit 0. Every number the report claims holds.
  - Red-before-green ordering holds for every behaviour change in the package.
  - Finding 1's fix is the review's own prescription including the epsilon, and the
    shader/CPU parity derivation holds independently.
  - Finding 2's fix reproduces the shader's two comparisons against the same scale_ref.
  - Finding 3's fix, including the undeclared-in-the-review `visibleMax` move, is correct
    and minimal; the pairing is pinned by its own mutant.
  - Finding 4's fix is in the right module and there is NO shader-side straddle left over.
  - Findings 7, 8, 9: deletions verified complete by case-insensitive grep, comment
    arithmetic re-derived.
  - Prefactor 1b80430a: byte-identity claim re-run BY ME, 175/175 identical; caller census
    done; `frameBytes` signature unchanged.
  - c8c6b646's root cause is the stated mechanism and the wait is not a mask.
  - The finding-11 `merge:` keeps the store's actions and is idempotent with `migrate`.
  - Overcomplication axis: CLEAN. Four candidates considered and each rejected, below.
CONFIRMED (findings, detail below):
  - GPU-1 [minor] the new GPU bin phase is pinned only modulo 2. Two wrong anchorings pass.
  - FILTER-1 [minor] both comparisons finding 2 added are unpinned at their boundary.
  - PRE-1 [minor] the layout's re-derivation of the bin index is unpinned (pre-existing).
  - OPS-1 [minor] finding 8's fix was the operator's call by the review's own text, taken
    autonomously and recorded in neither DECIDED nor Deviations.
  - DOC-1 [minor] deviation 1 in the fixes report misdescribes what review finding 4 said.
  - CNT-1 [minor] "the other two stores" is five stores, and the count is in a DECIDED line.
OUTSTANDING: none. Both scratch worktrees deregistered and deleted, `git worktree list` back
  to the three real trees, `frontend/node_modules` intact at 285 entries (the worktrees held
  junctions to it, which were unlinked before deletion), `git status --porcelain` shows this
  report and nothing else. `.gitignore` untouched.
```

Subject: the FIX package closing the eleven findings of `docs/heatmap-zoom-bins-phase-review.md`.
Range `3e837c6c..692f8529`, `(heatmap)` / `(chart)` / `tasks(heatmap):` commits only.
All line citations are against `692f8529`.

## Verdict

**fix-first.** No blocker and no major. Six minors, of which two (GPU-1, FILTER-1) leave
guards this package WROTE unpinned, and for both of those I have a fix that is one line and
that I have already measured. That is cheap enough that shipping without them throws away
verification already paid for. Nothing shipped is behaviourally wrong: every review mutant
dies, every gate is green on a re-run, and the code reads correct everywhere I pushed on it.

**Not an escalation.** The predecessor's phase review routed the RANGE to `opus-reviewer` at
max because the range spanned a whole plan. This leg is the fix package alone: 24 commits
closing eleven named findings, entirely inside `frontend/`, touching no live trading path, no
`.env`, no irreversible operation, and no deploy. `frontend/dist` is untouched and `npm run
build` was not run. If the whole plan is closed later, that close is the one that escalates.

## Cull

**17 raw -> 6 verified, 10 refuted, 1 open.** Refutations and their instruments below, since
a refutation on a bad grep is this project's recorded failure mode.

## Gates re-run by me, in the working tree (byte-identical to `692f8529` for `frontend/`)

```
$ cd frontend; npx tsc -b
TSC EXIT=0                                   (no output)

$ cd frontend; npx vitest run
 Test Files  193 passed (193)
      Tests  2595 passed (2595)
   Start at  12:10:44
   Duration  148.66s
[exited with code 0]

$ cd frontend; node scripts/headless-heatmap.mjs
  ok  bin 2 phase 1: row 2048 draws the book
  ok  bin 2 phase 1: row 2047 draws the book
  ok  bin 2 phase 1: row 2049 stays ground
  ok  bin 1: the pane bins at 1 (1362px over 170 rows)
  ok  bin 1: the book is drawn and every sampled y lands on its own row
  ok  bin 1: row 2048 draws the book
  ok  bin 1: row 2047 stays ground
  ok  bin 1: row 2049 stays ground

HEATMAP GATE OK - ring wrapped, getError zero, book drawn, the injected gap is a scar and
nothing else is, the distrusted run drew a dimmed book, the bin spread one level onto the
partner row its phase chose; zero console errors.
GATE EXIT=0     (63 `ok` lines, matching the report's claim)

$ cd frontend; npm run check:no-legacy-client
check-no-legacy-client: CLEAN - no residual client/ references.
EXIT=0
```

`npm run build` was NOT run: `frontend/dist` is bind-mounted into the live caddy container.

## Red-before-green, verified against the commit graph

| finding | red | green |
|---|---|---|
| 1 | `d9799370` | `44161ba5` |
| 2 | `78ccab76` | `9465add7` |
| 3 | `7963e2c3`, `e1283098` | `0c301184` |
| 4 | `9f4c6e97` | `78a6683c` |
| 5 | `f962dba9` (guards already correct, so test-only) | - |
| 6 | `ed1b66df`, `672161ea` | `3e4f347d` |
| 10 | `1b80430a` (prefactor), `450d8b6e` | - (gate-only) |
| 11 | `dc3d1214` | `c8195f54` |

Findings 7, 8, 9 are deletions and a comment, so no red commit is owed.

## Mutation: the review's own mutants, re-applied by me

Throwaway `git worktree` at `692f8529` with `node_modules` junctioned. Baseline over the
eight package test files: **8 files / 194 tests passed**, which is the phase review's NOTE 2
sanity check (a load failure collects 0, not 194). Each mutant applied by exact-string
replacement, run, then the original bytes restored. `git status --porcelain` in the worktree
was empty before it was removed, so no mutant leaked.

| mutant | site (`692f8529`) | result | arm that failed |
|---|---|---|---|
| REV-F1 `Math.round(price / tickSize)`, the shipped defect | `HeatmapEngine.ts:544` | KILLED | `resolves the pointer the way the shader does, from a price between two ticks` |
| F1-b epsilon dropped from the floor | `HeatmapEngine.ts:544` | KILLED (3 arms) | `reports the tick under the pointer while each tick has its own row` +2 |
| REV-F2 filter guard removed, the shipped defect | `HeatmapEngine.ts:570-572` | KILLED (2 arms) | `reports nothing for a bin the volume filter has painted out`, `measures the contract filter against the raw size` |
| REV-F3 cull back on the weighted mean | `restingBand.ts:197` | KILLED (2 arms) | `culls a merged bin whose drawn row is off the top of the plot`, `draws a merged bin whose row is on screen though its weighted mean is not` |
| REV-F3b `visibleMax` back on the merged list | `restingBand.ts:193` | KILLED | `draws a merged bin whose row is on screen though its weighted mean is not` |
| REV-F4 tone back on the weighted mean | `restingBand.ts:211` | KILLED | `tones a bin straddling the last trade by the row it is drawn on` |
| M12 drop `+ 1e-9` from `off` | `profileBand.ts:206` | KILLED | `keeps the grid phase when the first bin price divides just short` |
| M15 drop the inner `Math.round` | `profileBand.ts:209` | KILLED | `rounds the house index, so a bin that divides just short opens its own group` |
| REV-F6 gate back on `chart.heatmap` | `ChartPage.tsx:112-113` | KILLED | `keeps the candles when the heatmap cannot paint, however it is set` |
| F6-b `hasContext` constant `true` | `HeatmapEngine.ts:340` | KILLED | `reports not live while the canvas has no WebGL2 context` |
| REV-F11a drop the `??` | `palettes.ts:120` | KILLED | `falls back to thermal for a palette this build has never heard of` |
| REV-F11e delete the `merge:` | `heatmapSettings.ts:117` | KILLED (2 arms) | `coerces a stored blob at the current version, not only on a bump`, `gives the products the blob does not name a full slice` |

Every one is killed by the arm the fixes report names for it. No review mutant survived.

### The two GPU controls, re-run by me

Same worktree. As the report warns, the junctioned `node_modules` trips vite's `fs.allow`
and both the control and every mutant exit 1 on five `403 Forbidden` console errors, so the
discriminator is the FAILED ASSERTIONS list.

```
control (worktree, unmutated):  63 ok, NO FAILED ASSERTIONS
                                (the review tree's own clean run is 63 ok, exit 0)

F10-a  gl.uniform1i(this.uniforms.binTicks, 1)      HeatmapEngine.ts:686
  61 ok lines
  FAILED ASSERTIONS (2):
    bin 2 phase 0: row 2049 draws the book - 2504 of 2504px are ground at y685
    bin 2 phase 1: row 2047 draws the book - 2504 of 2504px are ground at y679

F10-b  gl.uniform1i(this.uniforms.binPhase, 0)      HeatmapEngine.ts:687
  61 ok lines
  FAILED ASSERTIONS (2):
    bin 2 phase 1: row 2047 draws the book - 2504 of 2504px are ground at y679
    bin 2 phase 1: row 2049 stays ground - 0 of 2504px are ground at y685
```

Both reproduce exactly what the report claims, including F10-b failing the parity arm
**alone**. The review's finding 10 is genuinely closed for the mutant it was raised on.

## Mutation: my own, at the seam, none of them recorded by the implementer

| mutant | site | result |
|---|---|---|
| OWN-G1 shader aggregate `max(...)` -> `+` (SUM not MAX) | `HeatmapEngine.ts:137` | KILLED, 7 assertions in the older phases |
| OWN-G2 loop bound `i < uBinTicks` -> `i <= uBinTicks` | `HeatmapEngine.ts:131` | KILLED (2) |
| OWN-G3 phase sign flipped, `(row - uBinPhase + uBinTicks)` | `HeatmapEngine.ts:129` | **SURVIVED** -> GPU-1 |
| OWN-G4 phase shifted by a whole 2, `(row + uBinPhase + 2)` | `HeatmapEngine.ts:129` | **SURVIVED** -> GPU-1 |
| OWN-V1 `binHi` off by one | `HeatmapEngine.ts:578` | KILLED (2) |
| OWN-V2 drawn-row re-derivation `round` -> `floor` | `restingBand.ts:186` | **SURVIVED** -> PRE-1 |
| OWN-V3 `binned` drops the `tickSize > 0` guard (review M10) | `restingBand.ts:180` | SURVIVED, already adjudicated equivalent by the phase review |
| OWN-V4 canvas appended to `document.body` not the host | `HeatmapDevPage.tsx:76` | KILLED |
| OWN-V5 `merge` order swapped so persisted loses to current | `heatmapSettings.ts:117` | KILLED |
| OWN-V6 `hasContext` inverted | `HeatmapEngine.ts:340` | KILLED |
| OWN-V7 percent filter `t * 100 < level` -> `<=` | `HeatmapEngine.ts:570` | **SURVIVED** (29 files / 343 tests) -> FILTER-1 |
| OWN-V8 contracts filter `best < level` -> `<=` | `HeatmapEngine.ts:570` | **SURVIVED** (29 files / 343 tests) -> FILTER-1 |
| OWN-V10 hide-candles gate `&&` -> `\|\|` | `ChartPage.tsx:112` | KILLED (3 arms) |
| FL-a `host.append(engine.canvas)` dropped (the report's own) | `HeatmapDevPage.tsx:76` | KILLED |

OWN-G1 is worth stating because it REFUTES a hypothesis I expected to confirm: the review's
finding 10 listed "first-wins instead of MAX" among the four defects the new arm should
catch, and the new arm cannot see it (one hot level per bin makes MAX, SUM and first-wins
agree). It does not matter, because the OLDER gate phases feed a 128-row band and a SUM
saturates it - `the canvas is a book, not a blank field` drops from many distinct colours to
3. The aggregate is pinned; it is simply pinned somewhere else.

## Findings

### GPU-1 [minor] `frontend/src/features/heatmap/engine/HeatmapEngine.ts:129` and `frontend/scripts/headless-heatmap.mjs:1016-1023` - the new GPU phase pins the bin grid only modulo 2, so the anchoring DIRECTION is still unasserted

The three new arms run at `binTicks` 1 and `binTicks` 2 only. At `binTicks` 2 the phase can
only be 0 or 1, and `-p` is congruent to `+p` modulo 2, so the arms cannot distinguish the
shipped anchoring from its mirror image. APPLIED, both against the real GPU gate:

```
OWN-G3  int binStart = row - ((row - uBinPhase + uBinTicks) % uBinTicks);
        63 ok lines, NO FAILED ASSERTIONS -> SURVIVED
OWN-G4  int binStart = row - ((row + uBinPhase + 2) % uBinTicks);
        63 ok lines, NO FAILED ASSERTIONS -> SURVIVED
```

Neither is an equivalent mutant. `binPhase` exists so that the bin grid is cut on ABSOLUTE
ticks and therefore does not move when a texture re-derive changes `viewportBaseTick`
(plan §3.2, D500). Under OWN-G3 a re-derive that moves the base by `d` moves the bin grid by
`2d` instead of `0`, which is exactly the "bins re-cut under a pan" symptom the phase was
added to prevent; it is invisible at every bin size of 1 or 2 and visible at every bin size
of 3 or more. Production reaches bin 13 at GC zoom-out (the phase review's R14), so the
regime the mutants live in is the ordinary one.

This is the residual of finding 10, not a reopening of it: F10-a and F10-b both kill, and
`binTicks` itself is well pinned. What is unpinned is the phase's DIRECTION and any offset
that happens to be even. It also answers the dispatch's own question directly - a different
anchoring convention CAN pass the parity arm.

**Fix, one line, and I measured it.** Add a fourth arm at a bin of 3, where the phase has
three distinct values. `binTicksFor` needs `pxPerTick` in `(4/3, 2]` for a bin of 3, and
`BASE_TICK + 2` is the base whose phase puts the hot row at the BOTTOM of its bin, so the
row below must stay ground:

```js
checkArm('bin 3 phase 1', await binArm(BASE_TICK + 2, 1.5), 3, [0, 1], [-1]);
```

Applied in the worktree, three GPU gate runs:

```
proposed arm, clean shader      68 ok lines, NO FAILED ASSERTIONS       (was 63; +5)
proposed arm + OWN-G3           67 ok, FAILED: bin 3 phase 1: row 2047 stays ground
                                            - 0 of 2504px are ground at y680
proposed arm + OWN-G4           66 ok, FAILED: bin 3 phase 1: row 2049 draws the book
                                            - 2504 of 2504px are ground at y683
                                       FAILED: bin 3 phase 1: row 2047 stays ground
```

One added line passes clean and kills both survivors.

### FILTER-1 [minor] `frontend/src/features/heatmap/engine/HeatmapEngine.ts:570` - both comparisons finding 2 added are unpinned at exactly the boundary they exist to match

The finding-2 fix is a parity claim: `sampleAt` must make "the same two comparisons the
shader makes". The shader compares strictly, `t * 100.0 < uFilterLevel` and `size <
uFilterLevel` (`:141-142`). A `<` written as `<=` breaks parity for one value and nothing
else, and one value is the whole of what a boundary is. APPLIED:

```
OWN-V7  filterUnit === 1 && t * 100 <= filterLevel   29 files / 343 tests passed -> SURVIVED
OWN-V8  filterUnit === 2 && best   <= filterLevel    29 files / 343 tests passed -> SURVIVED
```

Not equivalent, and reachable: the boundary needs `t * 100 === level` or `best === level`,
and both are round numbers in production. The fixture's `scale_ref` is 1,000, so a 500-lot
level at a 50 per cent filter, or a 100-lot level at a 100-contract filter, sits exactly on
it. The user-visible consequence is the one finding 2 was written about, in the other
direction: the shader paints the bin and the hover reports nothing for it.

The arms that exist bracket the threshold rather than sitting on it, and
`engineBins.test.ts:239-241` says so in its own words - "the percent arms bracket it either
side of that". Percent is asserted at level 20 and level 5 against a value of 10; contracts
at 500 and 50 against a value of 100.

**Fix, and I measured both halves.** Move one existing arm onto the boundary in each unit.
No new arm is needed.

```
engineBins.test.ts:285   filter: { unit: 'contracts', level: 50 }  ->  level: 100
    clean code             1 file / 20 tests passed        (still green)
    + OWN-V8               1 failed: 'measures the contract filter against the raw size'

engineBins.test.ts:255-266  the 'still reports a bin the filter leaves on screen' arm:
    level 5 -> 25 and the ingested level 100 -> 250, assertion .bid 100 -> 250
    clean code             1 file / 20 tests passed        (still green)
    + OWN-V7               1 failed: 'still reports a bin the filter leaves on screen'
```

Note for whoever writes it: do NOT take the obvious `level: 10` against the existing 100-lot
level. `0.1 * 100` is `10.000000000000002` in IEEE754, so that arm sits just OFF the boundary
and the mutant survives it. 250/1000 gives an exactly representable `t` of 0.25, which is why
the prescription moves the size as well as the level.

### PRE-1 [minor] `frontend/src/features/chart/engine/restingBand.ts:186` - the drawn row is re-derived from the merged price by a round-trip nothing pins

`restingBandLayout` throws away the bin index `mergeRestingLevels` computed at `:123` and
recovers it from the merged level's size-weighted mean:

```ts
px: binned
  ? binCentrePrice(binIndex(Math.round(l.px / tickSize), binTicks), binTicks, tickSize)
  : l.px,
```

The round-trip is exact, but only because `Math.round` is monotone and every member of bin
`g` rounds into `[g*binTicks, (g+1)*binTicks - 1]`, so the weighted mean does too. Change
that one `round` and the property is gone: a mean sitting in `[(g*binTicks - 0.5)*tick,
g*binTicks*tick)` floors into the bin BELOW and the bar is drawn a whole bin away from the
levels it merged.

APPLIED: OWN-V2, `Math.round` -> `Math.floor` at `:186`, **SURVIVES** the whole
`restingBand.test.ts` file (29 passed). This is the same class as the review's own finding 5
- a correct guard that no arm pins - and the review raised that class as a finding, so it is
raised here on the same terms.

PRE-EXISTING, and I say so explicitly: `git show 0c301184` moves these three lines out of
the loop and changes not one character of them, so the fix package inherited this rather
than creating it. Under AGENTS.md §3 that makes it a mention rather than the implementer's
to remove, which is why it is minor and why the suggested fix is the cheap half.

Fix, cheapest: one arm mirroring `f962dba9`'s two on the profile side - a merged bin whose
weighted mean divides just short of a tick, asserting the bar's `y` is the bin centre it
merged into. Better, and it deletes the round-trip rather than pinning it: have
`mergeRestingLevels` return the bin index it already has, so the layout reads `g` instead of
recovering it.

### OPS-1 [minor] `tasks/heatmap-zoom-bins-fixes-report.md:36-53,144-162` - finding 8's fix was the operator's call by the review's own text, and it was taken autonomously and recorded in neither DECIDED nor Deviations

Review finding 8 ends: "Fix, **and it is the operator's call which**: delete `density`,
`LabelDensity`, `DENSITIES`, `DENSITY_OPTIONS`, the `Seg` and the coercion arm ... **or give
it back a consumer**." The package deleted (`d8ad7865`), which removes a control from the
Key Levels gear panel that a user can see today.

AGENTS.md draws the line at exactly this shape: "a **coding** decision pertains to the task
and is yours to take. A decision that produces **text a human reads as the product** -
doctrine, manual prose, chapter wording, **a UI design** - comes back to the operator." A
segmented control disappearing from a shipped panel is a UI design change, and the review had
already routed it.

What makes this a finding rather than a quibble is the asymmetry in the record. The report's
Deviations section carries three entries, one of which is not a deviation at all (DOC-1
below), while the one decision the review explicitly reserved for the operator appears
nowhere - not in DECIDED, not in Deviations, and the word "operator" does not occur in the
file (`grep -n -i "operator" tasks/heatmap-zoom-bins-fixes-report.md` returns nothing, exit
1). A reader checking whether the review's instructions were followed cannot see that one was
re-routed.

I am NOT asking for a revert, and I want to be plain about why, because this cuts against
the finding. The direction chosen is the one the review itself recommended, it is what
"replace, do not accumulate" asks for, the operator's own authorising sentence quoted in
finding 8 was a complaint about this exact class of stale control, and the deletion is clean:
`grep -rn -i "density" frontend/src` returns three unrelated hits (tick-density comments in
`axes.ts:251` and `ChartEngine.ts:1278`, and a pixel-density test name), and
`grep -rn "LabelDensity\|DENSITY_OPTIONS\|DENSITIES" src/ scripts/` returns nothing. It is
also reversible with one `git revert`.

Fix: one line in DECIDED recording that the review left finding 8 to the operator, that the
call taken was to delete, and on what reasoning - so that if the operator wants the control
wired instead, the decision is one word rather than an archaeology exercise.

### DOC-1 [minor] `tasks/heatmap-zoom-bins-fixes-report.md:149-154` - recorded deviation 1 describes a deviation that did not happen, and misquotes the review to do it

The report's first declared deviation reads "**Finding 4 landed in `restingBand.ts`, not in
the shader.** The review reads as though a bin straddling the last trade is toned on the
GPU."

It does not. Review finding 4 is headed
`frontend/src/features/chart/engine/restingBand.ts:179,204`, its body quotes
`tone: l.px > lastPx ? 'bear' : 'bull'` from that file, and its prescribed fix is verbatim
"give the straddling bin the tone of the bin CENTRE rather than of the weighted mean
(`rowPx > lastPx`)". The shipped fix at `restingBand.ts:211` IS that line. So the fix is
exactly what was asked for in exactly the file that was named, and the deviation register
records a departure from a reading of the review that the review does not support.

Verified there is nothing left behind on the shader side, which is the reason this matters
rather than being a wording point: the fragment shader has no side, tone or `lastPx` concept
at all. `HeatmapEngine.ts:74-75` is the D18 note ("no side hue"), `:137` sums
`float(book.r) + float(book.g)` into one intensity, and `:144` chooses between `uGround` and
`ramp(t)` and nothing else. Case-INSENSITIVE greps over `frontend/src/features/heatmap/`:
`lastpx\|last_px\|lasttrade\|last_trade` returns nothing, and `\btone\b\|\bbear\b\|\bbull\b`
over `engine/` returns nothing. There is no shader-side straddle of `lastPx` to leave as a
separate defect.

Why it is a finding at all: a deviation register is read later by someone deciding whether a
review's instruction was followed, and this entry says it was not when it was. It also spends
the register's credibility on the two entries either side of it, which are real - while the
one genuine unrecorded call, OPS-1, is missing from the same list.

Fix: delete deviation 1, or restate it as what it actually is - a note that finding 4 needed
no shader work because the shader carries no side.

### CNT-1 [minor] `tasks/heatmap-zoom-bins-fixes-report.md:43-44,160-162` - "the other two stores" is five stores, and the miscount is inside a DECIDED line

DECIDED says "Finding 11 takes a `merge:` on `bs.heatmapSettings.v1` ONLY. The review calls
extending it to the other two stores a house decision." Measured over `frontend/src/store`:

```
$ grep -n "name: 'bs\.\|version:\|migrate:\|merge:" frontend/src/store/*.ts | grep -v test
chartSettings.ts:122,123,124         migrate, no merge
collapse.ts:25,27                    migrate, no merge
drawings.ts:158,159,160              migrate, no merge
eventFilters.ts:157,158,162          migrate, no merge
heatmapSettings.ts:111,112,113,117   migrate AND merge
overlaySettings.ts:351,352,353       migrate, no merge
```

Five stores carry the same hydrate hole, not two. The phase review said "the three stores"
because finding 11 was scoped to the three SETTINGS stores; the fixes report inherited that
scope and then wrote it into a DECIDED line as a count of what exists.

**Leaving all five is a house decision and I am not asking for it to change.** The argument
that singles out `heatmapSettings` holds and is the right one: it is the only store whose
values reach a shader uniform, and before `c8195f54` an unknown palette threw inside the rAF
loop, so the map stopped drawing entirely. Nothing in the other four has that consequence
class. The nearest thing I found is `TF_SECONDS[chart.timeframe]` at `ChartPage.tsx:83`, an
unguarded record lookup on a persisted enum - but it yields `undefined` rather than throwing,
so it is a different and milder shape, and it is outside this package.

Fix: change "the other two stores" to "its siblings", or name the five. A DECIDED line is
the one place a wrong count survives longest, because a resume reads it instead of
re-measuring.

## Refuted

Ten. Each with the instrument, since a refutation on a bad grep is this project's recorded
failure mode.

| # | raw claim | refuted by |
|---|---|---|
| R1 | "the new GPU phase does not pin the MAX aggregate, so finding 10's own list of four defects is only half covered" | APPLIED OWN-G1 (`max(...)` -> `+`) in the worktree. 7 assertions failed, in the OLDER 128-row phases, `the canvas is a book, not a blank field` among them. The aggregate is pinned, just not by the new arm. |
| R2 | "`c8c6b646`'s `waitFor` is a mask over a real race rather than a fix" | Root cause confirmed by reading: `HeatmapDevPage.tsx:76` does `host.append(engine.canvas)` inside a passive `useEffect`, which runs after `findByTestId` resolves. Then APPLIED FL-a (drop the append) and OWN-V4 (append to `document.body`): BOTH kill arm 1. A vacuous wait would pass under both. |
| R3 | "a shader-side straddle of `lastPx` survives as a separate defect, which is what deviation 1 implies" | Case-INSENSITIVE grep over `frontend/src/features/heatmap/` for `lastpx\|last_px\|lasttrade\|last_trade` -> nothing (exit 1); `\btone\b\|\bbear\b\|\bbull\b` over `engine/` -> nothing (exit 1). The shader has one intensity ramp over `book.r + book.g` (D18). |
| R4 | "the prefactor moved a signature and a caller silently broke; a census cannot see that" | Re-ran the identity claim MYSELF: checked out both revisions of `heatFixture.mjs`, imported both, compared `frameBytes` over 7 slots x 5 base ticks x 5 flag bytes. `frames compared: 175, differing: 0`, `old VIEWPORT_BASE_TICK=18464 new=18464`, default-arg path identical. Then the caller census: `frameBytes` is called at `bench-heatmap-rederive.mjs:79,90,99` and `headless-heatmap.mjs:102`, all positional; `columnSource.contract.test.ts:44` declares its OWN local `frameBytes` and does not import the fixture. |
| R5 | "the fix package unpinned review M10 (`binned` dropping `tickSize > 0`)" | APPLIED OWN-V3: survives, as it did before. `git show 0c301184` leaves `:180` byte-identical. The phase review had already adjudicated it equivalent. Not a regression and not new. |
| R6 | "`merge:` plus `migrate:` double-applies `migrateHeatmapSettings` and can drop the store's actions" | Read `migrateHeatmapSettings`: it returns `Pick<HeatmapSettingsState,'byProduct'>` only, so `get`/`set` survive from `current`, and the coercion is idempotent. Then APPLIED OWN-V5 (swap the spread order): KILLED by `gives the products the blob does not name a full slice`, so the order is pinned in the right direction. |
| R7 | "the `??` in `palettes.ts:120` is now unreachable once `merge:` coerces the palette, so it is dead defence" | `styleUniforms` is reached from `HeatmapEngine.setStyle`, which is public and called by the dev page and by `useChartHeatmap` from a style object that does not have to come from the store. The review prescribed exactly this line, and REV-F11a kills. Defence in depth on a path that throws once a frame; not overcomplication. |
| R8 | "the label-density deletion left residue" | `grep -rn -i "density" frontend/src` (case-INSENSITIVE) -> 3 hits, all unrelated: `axes.ts:251` and `ChartEngine.ts:1278` tick-density comments, `cardPlacement.test.ts:222` a pixel-density test name. `grep -rn "LabelDensity\|DENSITY_OPTIONS\|DENSITIES" src/ scripts/` -> nothing (exit 1). |
| R9 | "the `LevelLine.w` deletion left a reader or a writer" | `grep -rn "\.w\b" frontend/src/features/chart/` -> every hit is a rectangle width in a test double or `cardPlacement`. `grep -rn "\bw:" .../overlays/*.ts .../engine/*.ts` -> test doubles only. `npx tsc -b` clean, which no surviving reader would survive. |
| R10 | "the hover reads `src.px` (the weighted mean) while the bar is drawn at the bin centre, so finding 3's own defect survives in the readout" | Read the consumer: `restingBand.ts:250-257` pushes the hover band from the bar's RECT (`bar.x`, `bar.y`, `bar.w`, `bar.h`), i.e. the drawn row, and passes `src` as the payload only. The hit target is the drawn bar; the payload reports where the size actually is. `:180-181` documents the split deliberately. |

## Open questions

**A runtime WebGL2 context loss is not covered by finding 6's fix, and nothing else covers it
either.** `hasContext` reads `this.gl !== null`, and `this.gl` is assigned exactly once, in
the constructor at `HeatmapEngine.ts:314`, and never nulled;
`grep -rn "contextlost\|contextrestored\|isContextLost" frontend/src/features/heatmap/`
returns nothing. So `hasContext` is immutable for the engine's lifetime, `setLive` once after
construction is complete for the property as defined, and the fix closes finding 6 exactly as
scoped. But the user-visible symptom finding 6 names - an empty price plot with nothing to
say why - is reproduced identically by a context loss after construction, and this project
has hit `CONTEXT_LOST_WEBGL` before. Out of scope for this package and the review did not
raise it; worth an inventory line rather than a fix here.

## Overcomplication: clean

Four candidates considered, all rejected:

- The `rows` array `0c301184` introduces in `restingBandLayout` is one extra map over a
  small list, and it is what lets `visibleMax`, the cull and the tone all read the same
  drawn row. Removing it puts the re-derivation back inside the loop three times.
- `frameBytesFor` is the minimum split that lets a gate pack a one-level book without a
  second copy of the forty header bytes, and `frameBytes` keeps its exact signature.
- The GPU phase's two premise assertions per arm (`the pane bins at N`, `every sampled y
  lands on its own row`) are not decoration: without them an arm in the wrong bin regime
  satisfies every pixel assertion while measuring something else.
- Finding 6's three edits (a getter, a `useState`, one changed condition) are exactly the
  shape the review prescribed - "expose whether the engine has a context and require it in
  the effect".

## What I verified, and what I could not

Verified by running: all four gates at `692f8529`; 12 of the review's own mutants
re-applied and killed; both GPU controls re-applied and reproduced; 14 own mutants applied;
the prefactor's 175-frame byte-identity claim recomputed from the two revisions of the
fixture; both of my suggested fixes applied and measured on clean code and against the
mutants they target.

Could not check: nothing material. The GPU gate cannot run with a clean exit code inside a
junctioned worktree (vite `fs.allow` 403s), so every GPU result above is read off the FAILED
ASSERTIONS list against a control run in the same worktree, which is the discriminator the
implementer's own report documents and which I reproduced before trusting it.

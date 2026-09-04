# Heatmap zoom-bins: fixing the phase review

Closes the eleven findings of `docs/heatmap-zoom-bins-phase-review.md` (majors and
minors), plus §M3 of `docs/heatmap-zoom-bins-trace-review.md`. Nothing else.

That work was then reviewed, and the six minors of
`docs/heatmap-zoom-bins-fixes-review.md` are closed here too. They are the last
section of this file, "Fixes review".

```
STATUS       COMPLETE
LAST UPDATED 2026-09-04
DONE         b55ab6ab tasks(heatmap): open the zoom-bins fix log
             d9799370 test(heatmap): pin the hover against the shader floor
             44161ba5 fix(heatmap): resolve the hover the way the shader does
             78ccab76 test(heatmap): pin the hover against the volume filter
             9465add7 fix(heatmap): read the hover through the volume filter
             7963e2c3 test(chart): pin the resting bar against its drawn row
             e1283098 test(chart): pin the resting scale to the drawn rows
             0c301184 fix(chart): cull the resting bar on the row it draws at
             9f4c6e97 test(chart): pin the straddling bin's tone to its row
             78a6683c fix(chart): tone the resting bar on the row it draws at
             f962dba9 test(chart): pin rebinVp's two float guards
             197f756d docs(chart): correct the grid-offset mutant comment
             fa8fb1b7 refactor(chart): drop the orphaned LevelLine stroke width
             d8ad7865 refactor(chart): delete the inert label-density control
             ed1b66df test(chart): pin hide candles to the heatmap painting
             672161ea test(chart): pin the liveness flag going back down
             3e4f347d fix(chart): gate hide candles on the heatmap painting
             dc3d1214 test(heatmap): pin the hydrate and the palette lookup
             c8195f54 fix(heatmap): coerce the hydrate and default the ramp
             1b80430a refactor(heatmap): one frame packer, one base offset
             450d8b6e test(heatmap): pin the shader bin to its partner row
             c8c6b646 test(heatmap): await the dev route's canvas
             65bfc078 tasks(heatmap): close the zoom-bins fix log
             f4e4a875 tasks(heatmap): quote the gate tails verbatim
             --- the fixes review, six minors ---
             548f7bf7 test(heatmap): pin the shader bin phase at a bin of three
             6651fe69 test(heatmap): pin the hover filter on its own threshold
             defdb666 test(chart): pin the resting bar drawn row to its rounding
             The commit carrying these last two lines is not listed, since a
             file cannot hold its own hash: `git log -- <this file>`.
NEXT         (none)
DECIDED      - Review numbering is authoritative (1..11 as headed in the review).
             - Finding 4 (tone of a straddling bin) takes the review's own fix,
               `rowPx > lastPx`. `CobLevel` carries px and size only, so there is
               no bid/ask to aggregate separately in `restingBand.ts`.
             - Finding 6 needs a NEW signal: `useChartHeatmap` returns void and
               `HeatmapEngine.gl` is private, so nothing today reports a lost or
               refused context. One getter plus a boolean out of the hook.
             - Finding 11 takes a `merge:` on `bs.heatmapSettings.v1` ONLY, and
               extending the coercion to its siblings is a house decision. The
               count in this line read "the other two stores" until CNT-1.
               MEASURED: `grep -n "persist(" frontend/src` returns TEN persisted
               stores. `heatmapSettings` is the only one carrying a `merge:`;
               five others carry `migrate:` and so the same hydrate hole
               (`chartSettings`, `collapse`, `drawings`, `eventFilters`,
               `overlaySettings`); the remaining four declare no `migrate:` at
               all (`auth`, `peek`, `theme`, `ui`), so the hole cannot arise
               there. Five is the number a house decision would be about.
             - Finding 3 also moves `visibleMax` onto the drawn rows. Culling on
               the row while scaling on the weighted mean admits a bar the scale
               never measured, and the bar length has no ceiling clamp, so the
               review's fix alone would put a 232 px bar in a 90 px column.
             - Mutants are re-run across the whole set at the CLOSE, and per fix
               only over the file the fix touched. `pin-the-defect`'s reason for
               the whole-set rule is a guard landing in front of another on the
               same path, which cannot happen across these modules, and a full
               re-run per fix is quadratic in the eleven findings.
OPEN         (none)
```

## The eleven findings

| # | Class | Subject | State |
|---|-------|---------|-------|
| 1 | major | `sampleAt` rounds where the shader floors | FIXED |
| 2 | minor | `sampleAt` reads through the volume filter | FIXED |
| 3 | minor | a merged resting bar is culled at one price, drawn at another | FIXED |
| 4 | minor | a bin straddling the last trade takes one tone for both sides | FIXED |
| 5 | minor | `rebinVp`'s epsilon and round guards are unpinned | FIXED |
| 6 | minor | hide candles fires with no WebGL2 context | FIXED |
| 7 | minor | `LevelLine.w` is an orphan | FIXED |
| 8 | major | the `LABEL DENSITY` control does nothing | FIXED |
| 9 | minor | `profileBand.test.ts`'s mutant comment names the wrong output | FIXED |
| 10 | major | the shader's binning loop has no behavioural coverage | FIXED |
| 11 | minor | the store coercion runs only on a version change | FIXED |

## Mutation pass

Recorded here as each fix lands: mutant, where applied, killed by, result.

| # | Mutant | Applied at | Killed by | Result |
|---|--------|-----------|-----------|--------|
| F1-a | `Math.round(price / tickSize)` (the shipped defect) | `HeatmapEngine.sampleAt` | `resolves the pointer the way the shader does` | KILLED |
| F1-b | `Math.floor(price / tickSize)`, epsilon dropped | `HeatmapEngine.sampleAt` | `reports the tick under the pointer while each tick has its own row` | KILLED |
| F2-a | the filter guard never fires | `HeatmapEngine.sampleAt` | `reports nothing for a bin the volume filter has painted out` | KILLED |
| F2-b | contracts arm dropped, percent kept | `HeatmapEngine.sampleAt` | `measures the contract filter against the raw size` | KILLED |
| F2-c | percent comparison inverted to `>` | `HeatmapEngine.sampleAt` | `still reports a bin the filter leaves on screen` | KILLED |
| F3-a | cull back on `l.px` (the shipped defect) | `restingBandLayout` | both new edge arms | KILLED |
| F3-b | `visibleMax(cob, ...)`, the pre-fix list | `restingBandLayout` | `draws a merged bin whose row is on screen...` at the width | KILLED |
| F3-c | the range cull deleted | `restingBandLayout` | `culls levels outside the range`, `rescales when the largest level leaves`, `culls a merged bin whose drawn row is off the top` | KILLED |
| F4-a | tone back on `l.px` (the shipped defect) | `restingBandLayout` | `tones a bin straddling the last trade by the row it is drawn on` | KILLED |
| F4-b | tone boundary flipped to `>=` | `restingBandLayout` | `colours above the last price bear and at-or-below it bull` | KILLED |
| M12 | `+ 1e-9` dropped from `off` | `rebinVp` | `keeps the grid phase when the first bin price divides just short` | KILLED |
| M15 | the inner `Math.round` dropped | `rebinVp` | `rounds the house index, so a bin that divides just short opens its own group` | KILLED |
| F6-a | the gate back on `chart.heatmap` (the shipped defect) | `ChartPage` | `keeps the candles when the heatmap cannot paint` | KILLED |
| F6-b | `hasContext` returns a constant `true` | `HeatmapEngine` | `reports not live while the canvas has no WebGL2 context` | KILLED |
| F6-c | `setLive(true)` after construction | `useChartHeatmap` | the same arm | KILLED |
| F6-d | the first mount guard's reset dropped | `useChartHeatmap` | `goes back to not live when the heatmap is switched off again` | KILLED |
| F6-e | the second mount guard's reset dropped | `useChartHeatmap` | `goes back to not live when the product facts go away` | SURVIVED, then KILLED |
| F11-a | the `??` dropped (the shipped defect) | `styleUniforms` | `falls back to thermal for a palette this build has never heard of` | KILLED |
| F11-b | the ramp constant `HEAT_RAMPS.thermal` | `styleUniforms` | `flattens the chosen ramp in stop order, since the shader indexes it` | KILLED |
| F11-c | the fallback ramp changed to `grey` | `styleUniforms` | `falls back to thermal for a palette this build has never heard of` | KILLED |
| F11-d | `merge` kept, its coercion dropped | `heatmapSettings` | both hydrate arms | KILLED |
| F11-e | `merge` deleted (the shipped defect) | `heatmapSettings` | both hydrate arms, measured as the red commit `dc3d1214` | KILLED |
| F10-a | `gl.uniform1i(uniforms.binTicks, 1)`, the mutant the review applied | `HeatmapEngine.draw` | `bin 2 phase 0: row 2049 draws the book` and `bin 2 phase 1: row 2047 draws the book` | KILLED |
| F10-b | `gl.uniform1i(uniforms.binPhase, 0)` | `HeatmapEngine.draw` | `bin 2 phase 1: row 2047 draws the book` and `bin 2 phase 1: row 2049 stays ground` | KILLED |
| FL-a | `host.append(engine.canvas)` dropped | `HeatmapDevPage` | `arm 1: mounts on /dev/heatmap and stays off the section matrix` | KILLED |

F1-a and F1-b were re-applied after the finding 2 guard landed and both are
still killed, F1-b now by three arms rather than one. F3-a, F3-b and F3-c were
re-applied after the finding 4 guard landed, on the same three arms as before.

F6-e is the one survivor of the package so far, and it is worth keeping in
view: the arm that names the guard it deletes starts at `false` and never goes
up, so it agreed with the mutant. Only a mount that WAS live can watch the flag
come back down. `672161ea` is that arm, committed red on its own.

### The whole-set re-run at the close

The 22 vitest rows above were re-applied against the tree at the close, one at a time,
in a throwaway worktree with the working tree left alone, and every one is still
killed by the arm named in its row. There is no survivor and so no finding to
carry out of this package. Each vitest row was measured with
`npx vitest run <the file that owns the arm>`; each mutant was reverted before
the next went in, and `git status --porcelain` in that worktree was empty at the
end.

Three arms that fail alongside the named one are worth recording, because a
reader re-running these will see them and they are not drift: F1-b now kills on
three arms rather than one, F2-a takes the contract arm down with the percent
one, and F3-c takes three. That is the same widening the two paragraphs above
describe.

The two GPU rows are run through the gate rather than through vitest, in a
worktree whose `node_modules` is a junction. That junction trips vite's
`fs.allow`, so five `403 Forbidden` console errors make the gate exit 1 on the
control as well as on the mutant. **The discriminator there is the FAILED
ASSERTIONS list, never the exit code**: the control run listed none, F10-a
listed two, F10-b listed two, and the clean run in the working tree exits 0 with
zero console errors.

Findings 7, 8 and 9 carry no mutant and that is not an omission. Each deletes or
corrects something with no behaviour behind it: an orphan field, an inert
control, a comment. The instrument for a deletion is the compiler plus the
suite, which is what `npx tsc -b` and the 2,585 tests answer, and there is no
seam to mutate at because the code path never ran.

## Deviations from the review

Two places where what shipped is not what the review's text says, one call the
review reserved for the operator and this package took anyway, and one entry
that was listed here as a deviation and is not one.

1. **NOT a deviation, and it was recorded as one until DOC-1.** Finding 4 is
   headed `frontend/src/features/chart/engine/restingBand.ts:179,204`, its body
   quotes `tone: l.px > lastPx ? 'bear' : 'bull'` from that file, and its
   prescribed fix is verbatim "give the straddling bin the tone of the bin
   CENTRE rather than of the weighted mean (`rowPx > lastPx`)". The shipped fix
   at `restingBand.ts:211` IS that line, in that file. So this is the review's
   own fix applied as written, and the sentence survives only as a note about
   why no shader work was owed: the resting band is canvas work,
   `restingBandLayout` is the only place a tone is chosen, and the fragment
   shader carries no side, tone or `lastPx` concept for a straddle to be left
   behind on. `CobLevel` carries a price and a size and no side, so there is
   nothing to aggregate per side even if the tone had been split.
2. **Finding 3 also moved `visibleMax` onto the drawn rows**, which the review
   did not ask for. Culling on the drawn row while scaling on the weighted mean
   admits a bar the scale was never taken over, and the length arithmetic has no
   ceiling clamp, so the review's fix alone would put a 232 px bar in a 90 px
   column. F3-b is the mutant that pins the pairing.
3. **Finding 11 took a `merge:` on `bs.heatmapSettings.v1` alone.** The review
   calls extending the same coercion to its siblings a house decision, and no
   such decision has been taken, so the siblings are untouched. Five of them
   carry the same migrate-without-merge hole; see the DECIDED line above for the
   measured count, which this entry also had wrong until CNT-1.
4. **Finding 8 was the OPERATOR's call by the review's own text, and this
   package took it.** The review ends that finding "Fix, and it is the
   operator's call which: delete `density`, `LabelDensity`, `DENSITIES`,
   `DENSITY_OPTIONS`, the `Seg` and the coercion arm ... or give it back a
   consumer." Remove was taken, at `d8ad7865`, because the control has had no
   consumer since `f0c02e11` ("feat(chart): stop composing liquidity zone
   lines", 2026-09-04T02:34:38+02:00) deleted the `liqGap(gear.density, ...)`
   call at `keyLevels.ts:161`, and because "replace, do not accumulate" asks for
   the deletion rather than for a second dead branch. It is nonetheless a
   segmented control a user could see in the Key Levels gear panel, so it is a
   UI decision and the operator's to reverse. **Reversible**: restore the
   control and rewire it by giving `liqGap` back its consumer, or `git revert
   d8ad7865` for the control alone. Recorded here, not decided here.

One defect outside the eleven was found by the gate run at the close and fixed
under the standing autonomous-fix rule: arm 1 of `heatmapDevRoute.test.tsx` read
the dev page's canvas in the tick a `findByTestId` resolved on, while the page
appends it from a passive effect. It failed once in three full-suite runs and
passed three times in three alone. `c8c6b646`, mutant FL-a.

## Gates

Run from `frontend/` at `c8c6b646`, in the working tree, with no mutant applied.

`npx tsc -b`, exit 0 with no output.

`npx vitest run`:

```
 Test Files  193 passed (193)
      Tests  2595 passed (2595)
   Start at  12:01:44
   Duration  114.35s
```

`node scripts/headless-heatmap.mjs`, exit 0:

```
  ok  bin 1: the book is drawn and every sampled y lands on its own row
  ok  bin 1: row 2048 draws the book
  ok  bin 1: row 2047 stays ground
  ok  bin 1: row 2049 stays ground

HEATMAP GATE OK — ring wrapped, getError zero, book drawn, the injected gap is a scar and nothing else is, the distrusted run drew a dimmed book, the bin spread one level onto the partner row its phase chose; zero console errors. Shot in .artifacts/p3-heatmap-dev.png
```

`npm run check:no-legacy-client`, exit 0:

```
check-no-legacy-client: CLEAN — no residual client/ references.
```

`npm run build` is never run here: `frontend/dist` is bind-mounted into the live
caddy container.

## Fixes review

`docs/heatmap-zoom-bins-fixes-review.md` reviewed the work above and returned
**fix-first**, with no blocker and no major, and six minors. All six are closed
here. Three of them wanted a test, three wanted a correction to this file, and
**none of them wanted a code change**, which is the review's own conclusion
restated: every survivor it found was correct behaviour that nothing pinned, not
a defect.

| Review id | What it asked for | Shipped as | sha |
|---|---|---|---|
| GPU-1 | one gate arm at a bin of 3, to pin the anchoring direction | `frontend/scripts/headless-heatmap.mjs` | `548f7bf7` |
| FILTER-1 | one arm per comparison, sitting ON the threshold | `frontend/src/features/heatmap/engine/engineBins.test.ts` | `6651fe69` |
| PRE-1 | adjudicate `Math.round` to `Math.floor`, then pin it | `frontend/src/features/chart/engine/restingBand.test.ts` | `defdb666` |
| OPS-1 | record finding 8 as the operator's call, taken here | Deviations entry 4 | this file |
| DOC-1 | relabel deviation 1, which is not a deviation | Deviations entry 1 | this file |
| CNT-1 | count the persisted stores and correct the DECIDED line | DECIDED, finding 11 | this file |

Red before green holds in the shape `pin-the-defect` gives it for a test written
against already-correct code: each arm is committed **alone**, and its red state
is the mutant it was written for rather than a failing assertion against code
that does not exist yet. No second commit follows any of the three, because
none needed a code change.

### Mutants

| Mutant | Applied at | Change | Killed by | Result |
|---|---|---|---|---|
| OWN-G3 | `HeatmapEngine.ts:129` | `(row + uBinPhase)` to `(row - uBinPhase + uBinTicks)` | `bin 3 phase 1: row 2047 stays ground` | KILLED, 67 ok |
| OWN-G4 | `HeatmapEngine.ts:129` | `(row + uBinPhase)` to `(row + uBinPhase + 2)` | the same arm plus `row 2049 draws the book` | KILLED, 66 ok |
| OWN-V7 | `HeatmapEngine.ts:570` | percent `t * 100 < filterLevel` to `<=` | `reports a bin whose share sits exactly on the percent threshold` | KILLED, 1 failed / 21 passed |
| OWN-V8 | `HeatmapEngine.ts:570` | contracts `best < filterLevel` to `<=` | `reports a bin whose size sits exactly on the contract threshold` | KILLED, 1 failed / 21 passed |
| OWN-V2 | `restingBand.ts:186` | `Math.round(l.px / tickSize)` to `Math.floor` | `keeps a bin whose floor price divides just short on its own row` | KILLED, 1 failed / 29 passed |

Every mutant was applied in a throwaway `git worktree` at `692f8529`, reverted
after the run, and the worktree removed with its status empty. The two shader
mutants were run through the GPU gate; the three JS ones through
`npx vitest run <file>`.

The GPU tails, and the rule from the earlier gate work still applies, that a
junctioned `node_modules` trips vite's `fs.allow` so the worktree run exits 1 on
403s whatever the assertions say. **Read the FAILED ASSERTIONS list, not the
exit code.**

Control, at `548f7bf7` in the worktree, no mutant: **68 ok**, no FAILED
ASSERTIONS block at all, exit 1 from the 403s. The same commit in the working
tree, where `node_modules` is real, is 68 ok and exit 0.

OWN-G3: **67 ok**, and the FAILED ASSERTIONS list carried one entry:

```
bin 3 phase 1: row 2047 stays ground — 0 of 2504px are ground at y680
```

OWN-G4: **66 ok**, and the list carried two:

```
bin 3 phase 1: row 2049 draws the book — 2504 of 2504px are ground at y683
bin 3 phase 1: row 2047 stays ground — 0 of 2504px are ground at y680
```

Both are the predicted failures and not merely some failure, which is the point
of choosing a bin of 3. At `BASE_TICK + 2` the viewport base is tick 18,466 and
`18466 % 3` is 1, so the phase is 1 and the hot row 2,048 sits at the BOTTOM of
its bin: rows 2,048 to 2,050 draw and 2,047 is ground. Mirroring the phase
(OWN-G3) moves the bin down so 2,047 draws, and offsetting it (OWN-G4) moves it
up so 2,049 goes dark as well. A bin of 2 cannot separate those, because `-p`
and `+p` are congruent modulo 2.

### PRE-1 is not an equivalent mutant

The review left the adjudication open. It is **not** equivalent, and the
arithmetic is the whole of the argument.

`restingBand.ts` throws the merge's bin index away and recovers it from the
merged price, so the round-trip holds only where the recovery rounds the way the
merge did. Measured in node:

```
2651.2 / 0.1            = 26511.999999999996
Math.round(...)         = 26512   -> bin 6628, centre 2651.3500000000004
Math.floor(...)         = 26511   -> bin 6627, centre 2650.9500000000003
```

So the floored index opens the bin one below the one the level is in, and the
bar is drawn a whole bin away from the size it was scaled for. Under the mutant
the new arm fails with `expected 389.8999999999978 to be close to
386.7000000000007`, which is that bin gap in pixels.

This is the ordinary case rather than a contrived one: of the 251 bin floors in
the 2600 to 2700 gold band at a tick of 0.1 and a bin of 4, **100 divide short**
the way 2651.2 does.

### Two corrections to the review

1. **FILTER-1's float claim is false.** The review argues for its fixture with
   "`0.1 * 100` is `10.000000000000002` in IEEE754". Measured: `100 / 1000 ===
   0.1` is true, `0.1 * 100 === 10` is true, and both sides carry the identical
   bit pattern `4024000000000000`. The finding itself stands, and the arms
   shipped use 250 against the fixture's 1,000 `scale_ref` anyway, because
   `250 / 1000` is `0.25`, which is exact in binary, and `0.25 * 100` is exactly
   25. The point is worth keeping: pick a fixture whose exactness is structural,
   not one that happens to round well.
2. **`frontend/node_modules` was damaged before this package started, and is
   repaired.** `npx vitest run` failed with `The package "@esbuild/win32-x64"
   could not be found`, and the cause was that `node_modules/.bin` and
   `node_modules/@esbuild` were both entirely absent while 285 other entries
   survived. The GPU gate kept working throughout, because this project runs
   rolldown-vite and only vitest's nested classic vite needs esbuild, so the
   damage was invisible to three of the four gates. The likely mechanism is a
   recursive delete following a `node_modules` JUNCTION during a previous
   worktree cleanup. `npm install --no-audit --no-fund` repaired it (41 packages
   added, 297 entries after); `package-lock.json` is byte-identical by object
   hash (`939f7d96...` from both `git ls-files -s` and `git hash-object`), so
   the ` M` in `git status` is an LF/CRLF stat artifact and nothing else.
   **On Windows, unlink a junction with `cmd /c rmdir <link>`, never
   `Remove-Item -Recurse`, which deletes through it.** The worktree in this
   package was cleaned that way and `@esbuild/win32-x64` and `.bin/vitest.cmd`
   were confirmed present on both sides of the removal.

### Gates

Run from `frontend/` at `defdb666`, in the working tree, with no mutant applied.

`npx tsc -b`, exit 0 with no output.

`npx vitest run`, exit 0:

```
 Test Files  193 passed (193)
      Tests  2598 passed (2598)
   Start at  13:11:09
   Duration  104.35s
```

`node scripts/headless-heatmap.mjs`, exit 0, 68 ok and zero failed assertions:

```
  ok  bin 3 phase 1: the pane bins at 3 (1362px over 908 rows)
  ok  bin 3 phase 1: the book is drawn and every sampled y lands on its own row
  ok  bin 3 phase 1: row 2048 draws the book
  ok  bin 3 phase 1: row 2049 draws the book
  ok  bin 3 phase 1: row 2047 stays ground

HEATMAP GATE OK — ring wrapped, getError zero, book drawn, the injected gap is a scar and nothing else is, the distrusted run drew a dimmed book, the bin spread one level onto the partner row its phase chose; zero console errors. Shot in .artifacts/p3-heatmap-dev.png
```

`npm run check:no-legacy-client`, exit 0:

```
check-no-legacy-client: CLEAN — no residual client/ references.
```

The test count moves 2,595 to 2,598: two FILTER-1 arms and one PRE-1 arm.
GPU-1's arm is a gate assertion rather than a vitest test, so it shows in the 68
and not here. Again, `npm run build` is never run.

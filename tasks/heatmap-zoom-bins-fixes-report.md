# Heatmap zoom-bins: fixing the phase review

Closes the eleven findings of `docs/heatmap-zoom-bins-phase-review.md` (majors and
minors), plus §M3 of `docs/heatmap-zoom-bins-trace-review.md`. Nothing else.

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
             - Finding 11 takes a `merge:` on `bs.heatmapSettings.v1` ONLY. The
               review calls extending it to the other two stores a house decision.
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

Three places where what shipped is not what the review's text says, each a call
already recorded in DECIDED rather than a departure taken quietly.

1. **Finding 4 landed in `restingBand.ts`, not in the shader.** The review reads
   as though a bin straddling the last trade is toned on the GPU. It is not: the
   resting band is canvas work, and `restingBandLayout` is the only place a tone
   is chosen. The fix is the review's own `rowPx > lastPx`, applied there.
   `CobLevel` carries a price and a size and no side, so there is nothing to
   aggregate per side even if the tone had been split.
2. **Finding 3 also moved `visibleMax` onto the drawn rows**, which the review
   did not ask for. Culling on the drawn row while scaling on the weighted mean
   admits a bar the scale was never taken over, and the length arithmetic has no
   ceiling clamp, so the review's fix alone would put a 232 px bar in a 90 px
   column. F3-b is the mutant that pins the pairing.
3. **Finding 11 took a `merge:` on `bs.heatmapSettings.v1` alone.** The review
   calls extending the same coercion to the other two stores a house decision,
   and no such decision has been taken, so the other two are untouched.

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

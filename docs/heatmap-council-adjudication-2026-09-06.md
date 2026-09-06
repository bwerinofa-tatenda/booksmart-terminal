# Heatmap range-and-colour council: adjudication

Range `6551a607..9bb08d3c`, restricted to `frontend/`. Two blind legs, Fable 5.1 xhigh and
Codex `gpt-6-astra` xhigh, launched in one message and neither able to read the other.
Reports: `docs/heatmap-council-fable-2026-09-06.md`, `docs/heatmap-council-codex-2026-09-06.md`.

Adjudication is mine under D298. A leg's finding is a hypothesis until a command confirms it,
so every row below says who confirmed it and with what.

## Verdicts

Fable: **merge after fixes**. Codex: **REVISE**. Neither found a defect in the shipped
arithmetic. Both found the guard set weaker than the STATUS block claimed. They agree on four
findings, and the four each found alone are all real.

## The finding neither leg was asked for, and it outranks all of them

Codex refuted a claim in **my own brief**: I wrote that "W1 widened the heatmap's price band
per product". It does not. `tasks/heatmap-range-colour-2026-09-05.md:1000` is
"B1. W1: seven-stop ramps with a warm top, and a gradient preview", and the band width is
**B6, W5, deferred, waiting on O7** (`:488`, `:2326`).

The same error is in the status table I gave the operator, which listed W1 as
"band width, per-product, ES 2048 / GC 4096 / NQ 4096".

**So the colour half of the operator's request is delivered and the range half is not.** W4
fixes the part of the range complaint that is a normalisation problem, which is levels changing
colour because the column they sit in was quiet. It does not widen the band, and
*"I want us to render the full book, or expand the range"* is the part that has not shipped.
That is a correction the operator has to see, not a council finding.

## Confirmed and fixed

| # | Finding | Legs | How I confirmed it |
|---|---|---|---|
| A1 | W3 unpinned W4's hysteresis guard | **both** | Arithmetic, mine, before reading either report. 20 columns at `scale_ref` 20 then 40 at 22 gives shares 50% and 45.45%; the pre-W3 cut 48 separates them, the post-W3 cut `48 - 48*0.15 = 40.8` does not. Both legs also executed it. |
| A2 | Both slider arms pass with their `onChange` removed | **both** | Codex executed the replay with each handler independently replaced by a no-op: `passed:2 failed:0` in all three modes. The arranged values already satisfy the type-and-range assertions. |
| A3 | `styleOf` passing `exposure`/`gamma` is guarded by nothing | Fable | `grep -rln "styleOf" ` over every test file returns **nothing**, so there is not one `styleOf` arm in the suite. Worse than the leg stated, which was that no arm uses non-identity values. |
| A4 | The exact lower edge reports a level the shader paints as ground | Codex | Confirmed, and it **refutes the rationale I recorded**. I accepted this boundary on the ground that float32 and float64 disagree about where the edge is. Codex's counterexample is in contracts mode, where the edge is an exact integer: threshold 100, band 15, edge 85, identical in both precisions. The precision argument covered percent mode and I generalised it without testing the other unit. |
| A5 | The contracts branch of the fade is never drawn by the pixel gate | Codex | `grep -c contracts scripts/headless-heatmap.mjs` returns **0**. A shader-only hard cut on the contracts branch survives every instrument. |
| A6 | Level 0 with the filter on reaches `smoothstep(0.0, 0.0, x)` | **both** | `styleOf` nulls the filter on `!volumeFilter` alone, never on `level === 0`, and level 0 is storable with the slider at `min={0}`. B4.2's claim that level 0 is the identity "because `styleOf` returns `filter: null`" is false. |
| A7 | The B1.6 gradient preview is a zero-size element | **both** | `grep -rn "palette-swatch" --include=*.css` returns 0 rules; the spans are empty flex items in `.seg button`. The test pins the inline style string of something that paints nothing. |
| A8 | Phase 11 step 1 has no off-ground premise | Fable | A run painting ground everywhere satisfies `mismatched === 0` vacuously. Same shape as the vacuity defect this package already found once. |

## Confirmed, recorded, deliberately not changed

- **`heatT` has no production caller** (Fable). Confirmed: one caller, `palettes.test.ts`. B2.4
  puts the transfer in one place and B2.9 then forbids `sampleAt` from using it, which is
  defensible twice over and leaves the CPU copy as a reference implementation. The behaviour is
  right; only the docstring overstates, claiming the gate "pins the two together" when the gate
  pins the shader against expected pixels. **Docstring corrected, code untouched.**
- **`clear()` recomputes the ring median on every history page** (Fable). Confirmed by reading
  `useChartHeatmap.ts:215-222` and `HeatmapEngine.ts:684`. B3.2 rejects a denominator that moves
  on every pan, and B3.3 says `clear()` drops the held value, so **the plan disagrees with
  itself** and the code follows B3.3 literally. Changing it is a behaviour decision about what a
  trader sees while panning, so it goes to the operator as **O8** rather than being taken here.
  Live mode is unaffected.

## Refuted, or accepted as already correct

Both legs ran a refutation pass, which is what lets a clean area be told from an unexamined one.
The union of what they cleared: CPU/GPU transfer identity including the D509 clamp order, the
`toFixed(2)` float literal, smoothstep edge ordering for level > 0, every phase 9/10/12 expected
colour recomputed by hand, the spike and median-versus-mean discriminators after W3 (executed:
`mean=null max=null`), the 50%-move, rollback and clear-fallback arms after W3, zero-reference
divergence as unreachable in production, `Uint16Array.prototype.sort()` as numeric, persist
coercion, the `.ov-range` markup against existing CSS, palette adjacent-distance minima against
Part A, no new private-state assertions, and no unasked production scope.

One refutation I record because it corrects a suspicion of theirs rather than of mine: Codex
checked whether W3 also broke the median-versus-mean arm and it does not, because threshold 35
cuts at 29.75% while the median share is 50% and the mean share 26.5%. Only the 48% hysteresis
arm lost its separation.

## What neither leg could do

Neither ran the Playwright gate. Fable declined it on the memory constraint I gave in the brief;
Codex was blocked by its read-only sandbox (`EPERM ... mkdtemp playwright-artifacts`), which is a
refusal and not a failing gate. So **no leg measured a pixel**, and every pixel-level claim in
both reports is arithmetic over the shader source. I ran the gate myself as part of the fixes
below; that is the only pixel evidence in this package after the fixes.

## What was applied

Three commits on `heatmap-w1`, red before green for the two that change behaviour.

| commit | what |
|---|---|
| `66c3b61e` | red: A4, A6, A7, each failing for its own reason |
| `224e49d1` | green: the three production fixes |
| `7ebc7416` | the guard repairs, A1, A2, A3, A5, A8 and the `heatT` docstring. No production change |

A7's dimensions, 14 by 6 with a 5px gutter, are my call and not a plan requirement. The
defect is that the element painted nothing; what it should look like now that it paints is
the operator's, and it is the one line in these three commits they may want different.

## Mutation, seventeen mutants, seventeen killed

The W4 set was re-run **in full**, which is the point of A1: W3 widened what `sampleAt`
reports, so every earlier guard reading through it had to be re-measured, not just the one
that failed. Each mutant was applied, the applied state proved by hashing the file before
and after, the named instrument run, and the file reverted. Tree clean after every one.

| # | mutant | site | killed by |
|---|---|---|---|
| M1 | `Math.max(ref, 1)` to bare `ref` | `heatT` | `heatT` ref-0 arm |
| M2 | median index to `n - 1` | `refreshRingRef` | spike arm |
| M3 | median to arithmetic mean | `refreshRingRef` | spike arm, and the 50%-move arm |
| M4 | hysteresis to always adopt | `refreshRingRef` | **the 10%-move arm, repaired to 56** |
| M5 | drop the `slotIdx` generation check | `collectScaleRefs` | hole arm |
| M6 | shader `max(ref, 1.0)` to bare `ref` | GLSL | gate phase 11 step 2 |
| M7 | shader drops the ring ref | GLSL | gate phase 11 step 1 |
| M8 | upload bypasses the rollback switch | `draw` | gate phase 11 step 3 |
| M9 | `styleOf` drops `level > 0` | `styleOf` | the A6 arm |
| M10 | `sampleAt` back to `<` | `sampleAt` | the A4 arm |
| M11 | `styleOf` hardcodes `gamma: 1` | `styleOf` | the A3 arm |
| M12 | `styleUniforms` swaps exposure and gamma | `styleUniforms` | the A3 arm |
| M13 | drop the swatch size | `HeatmapPopover` | the A7 arm |
| M14 | contrast `onChange` to a no-op | `HeatmapPopover` | the A2 contrast arm |
| M15 | exposure `onChange` to a no-op | `HeatmapPopover` | the A2 exposure arm |
| M16 | contracts branch to a hard cut | GLSL | **the new contract fade block only** |
| M17 | the ring arm paints no book | the gate | **the new off-ground premise only** |

M16 and M17 are the two that prove A5 and A8 were real holes rather than tidiness: before
this commit each had no killer anywhere. M16's failure reads `D 0.0, C 0.0, A 164.5`, the
in-band draw collapsed onto ground, which is exactly what a hard cut does.

M12 first reported NOT-APPLIED because the pattern spanned a line ending and the file is
CRLF. That is why the harness hashes the file: a mutant that silently fails to apply
reports as a survivor under a naive harness, or worse, as a pass.

## Full B0.7 on the fixed branch

| command | result |
|---|---|
| `npx tsc -b` | exit 0 |
| `npx vitest run src/features/heatmap src/store/heatmapSettings.test.ts` | 31 files, 395 tests, all pass (baseline 30 / 358) |
| `npm run headless:heatmap` | exit 0, 129 assertions ok |
| `npm run check:no-legacy-client` | CLEAN |
| `npx vitest run` (whole frontend) | 194 files, 2,627 tests, all pass |

One eslint error stands on the branch, `set-state-in-effect` at
`useChartHeatmap.ts:121`. It predates the package: that file has no commit in
`6551a607..HEAD` and the error dates to `3e4f347d`, 2026-09-04. Left alone.

## The blocker the council was not looking at, and it is the operator's own request

O7 is the last open question and it decides the band width, which is the range half of what
the operator asked for. **The spec proposes R1, ES 2,048 and GC and NQ 4,096, and never
cites D426, which already ruled on exactly this and ruled the other way.** `grep -n "D426"`
over the spec returns nothing.

D426's findings, re-verified against the tree today rather than quoted:

| claim | verified |
|---|---|
| `ROW_COUNT = 1024` stands | `src/booksmart/heatmap/column.py:24` |
| the client mirrors it at double for drift | `reDerive.ts:22` `COLUMN_ROWS = 1024`, `:19` `TEX_ROWS = 4096` |
| the texture is gated on the device limit | `HeatmapEngine.ts:212` `textureLimitOk`, read from `MAX_TEXTURE_SIZE` |
| storage `(136 + 4N) x 0.00225088` GiB crosses 8 GiB at N = 855 | recomputed: N=854 is 7.995, N=855 is 8.004, NQ's measured N=642 is 6.086 |

Two things follow, and neither is a coding decision:

1. **"Render the full book" is not achievable at any width.** NQ's seeded image spans
   1,179,480 ticks. The WebGL2 guaranteed maximum texture dimension is 2,048 and the
   operator's own device gives 8,192, so covering it is off by 576x at the device maximum.
   D426's conclusion is that the band is necessarily a window on the book, and that levels
   falling outside it is not a defect a width repairs.
2. **R1 is a 4x widening on GC and NQ, which is larger than the doubling D426 priced.** It
   implies `TEX_ROWS = 8192`, exactly the operator's device maximum and 4x above the
   guaranteed floor, so the POC becomes device-dependent. And widening raises N, because
   more levels fall inside: NQ sits at 642 against a breach at 855, and its out-of-band
   mass is 1,574 levels, so only 213 of them need to move inside to cross the ceiling.

**So O7 is not a preference between two widths. It is a collision between a recommendation
in this plan and a measured ruling in the register, and R1 as written is the losing side.**
W5 stays deferred, and it now has a reason stronger than sequencing.

This is the `diagnose` Phase 0 failure in a plan rather than a diagnosis: one grep for the
subject's own identifier, run before recommending, would have found D426. I did not run it.

## Method note worth keeping

The one finding both legs ranked highest is the one my own mutation pass could not see, and the
reason is directional. I mutated W3 and checked that earlier phases still caught it. The question
that mattered was the reverse: after W3 widened what `sampleAt` reports, does each **W4** mutant
still die? **A mutation pass is directional, and running it one way is not running it.** Any
change that widens an observable silently unpins every earlier guard that used the narrow
observable as its readout, and the hysteresis arm never mentions the filter at all: it uses the
threshold as a readout of which denominator is in force.

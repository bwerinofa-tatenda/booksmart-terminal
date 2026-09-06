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

## Method note worth keeping

The one finding both legs ranked highest is the one my own mutation pass could not see, and the
reason is directional. I mutated W3 and checked that earlier phases still caught it. The question
that mattered was the reverse: after W3 widened what `sampleAt` reports, does each **W4** mutant
still die? **A mutation pass is directional, and running it one way is not running it.** Any
change that widens an observable silently unpins every earlier guard that used the narrow
observable as its readout, and the hysteresis arm never mentions the filter at all: it uses the
threshold as a readout of which denominator is in force.

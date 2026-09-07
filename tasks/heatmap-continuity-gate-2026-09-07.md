STATUS: GATE COMPLETE, AND THE BLIND SECOND LEG IS ADJUDICATED. The plan is sound in structure and is BLOCKED. HC1 is held on a MEASURED attribution, not a suspected one. HC2 is accepted with fixes.
LAST UPDATED: 2026-09-07, after adjudicating `docs/heatmap-continuity-plan-fable.md` and reproducing its central measurement. Its B1 supersedes G1 and its M1 corrects G1's evidence and D529's.
SUBJECT: `tasks/heatmap-continuity-2026-09-07.md`, landed at `94de5b51`, written by Codex `gpt-6-astra` against `32a6b839`.
GATED BY: this session, reading the plan at `94de5b51`.
VERDICT: ACCEPT HC2. HOLD HC1 pending G1 below.

# Gate on the heatmap continuity plan

## What the plan gets right

I checked it against the parts of `AGENTS.md` a plan is held to, and it passes all of them.

| Requirement | Result |
|---|---|
| `## Premises` table, one row one claim one label | 44 rows. `measured`, `mechanism` and `observed` are all used and are discriminated correctly. P04 is `observed` because it is visual inspection, not a command. |
| Evidence is a command or `file:line`, never a citation to another document | Holds. M1 to M4 are reproducible commands with their outputs pasted. |
| A reason for NOT doing work is a load-bearing claim | Holds. Every rejection in both option tables cites a premise: P22/P27, P32, P33/P34, P38, P24, P39. |
| A claim that cannot be evidenced goes to OPEN as a blocker | Holds, and unusually well. P40 and P41 record that docker and a browser were unavailable, which is what makes O3 and O4 blocking rather than waved off. |
| Red before green, red committed alone | Two separate pairs: C4 red then C5 green, C6 red then C7 green. |
| Prefactor named where code must move first | C3, the drawing-buffer height calculation. It moves alone, it touches no test assertion, and the gates run either side of it. |
| Mutation at the seam the user observes | The matrix mutates behaviour, not the named line: restore fixed-bin sampling, use SUM, reintroduce the 64-row cap, reduce to the centre tick. |
| Declared test size | Every row of the 14-row matrix carries one, with the 30/300/900 second budgets restated. |
| Completion criterion and verification command before each step | C0 to C9 all carry both. |
| Blast radius honest | Ten paths plus records, and it states plainly that the shader, hover range, phase mechanism and loop bound are one coordinated change rather than a constant edit. |
| Scope not widened | NQ band width, colour ramp and server tiering all excluded with reasons. |
| No bare `npm run build` | C9 routes through `scripts/deploy.ps1` and forbids building into the mounted directory. |
| No `Dnnn` allocated | C2 allocates immediately before the edit, in `docs/work-inventory.md`, and says not to reserve one earlier. |

Three things it does better than the brief it was given.

It refuted my central hypothesis with a measurement instead of accepting it. It found counterexamples to my candidate one-device-pixel floor, P33 and P34, and chose a better mechanism than the one I suggested. And it applied the 2026-09-02 prefactor correction unprompted: "Do not classify an assertion change as test brittleness merely because the commit was called a prefactor."

It also handles attribution correctly. C2 records the operator's acceptance as acceptance of this recommendation, which is D298.

## Findings

### G1, a blocker: the likely cause of the bands is a branch the plan does not consider, and HC1 does not touch it

The plan's C1 ranks four hypotheses. The evidence points at a fifth, which is absent from that table and from the brief that produced it.

**What I measured.** Reproducing M1 gives the plan's numbers exactly: the chart interior holds zero pixels of RGB(33,33,41) and zero of RGB(39,38,46). So the operator's "grey areas" are not `uUnseeded`, and my brief's diagnosis is dead, as the plan said.

Going one step further than the plan did, they are not any flat fill:

| Measurement | Interior result | Control |
|---|---|---|
| Low-saturation vertical runs across the full image | None inside the chart. Only x 0-10, 34-51, 1643-1649, 1697-1725, which is the UI chrome. | n/a |
| Columns at least 80% near-black | Zero of 1508. Mean near-black share 9.7%. | n/a |
| Blue-channel standard deviation, dimmest columns | 22.8 to 24.3, against an interior mean of 30.3. | A genuinely flat column, the chrome edge at x 1561-1562, reads 4.1 to 4.5. |

The dim bands retain internal structure. A column painted a single colour by any of the four `uUnseeded` sites or by `uScar` would read like the control, near zero. These do not.

**The mechanism that produces exactly this.** `frontend/src/features/heatmap/engine/HeatmapEngine.ts:158-160` dims an `unconfirmed` column rather than replacing it:

```glsl
if (meta.g == 1u) {          // TREATMENT_CODE.unconfirmed
  colour = mix(uGround, colour, 0.45);
}
```

`frontend/src/features/heatmap/engine/renderState.ts:48` routes three bits into that treatment:

```ts
const UNCONFIRMED_FLAGS = FLAG_UNCONFIRMED | FLAG_SUSPECT | FLAG_DIVERGED;
```

**And the record already measured the amplification.** `tasks/chart-marker-and-column-diagnosis-2026-08-27.md:2808-2811` holds it: `sampler.py:48` keeps `FLAG_DIVERGED` in `_MONOTONE_FLAGS`, so the bit ORs across every source column of a coarse bucket, and it measured **1.8% of columns diverged at tier 0 against 38.1% at tier 4**. That work changed how the flag is painted, moving it from an opaque dark red `scar` to the 0.45 dim. It did not change the amplification, and `src/booksmart/heatmap/sampler.py:48` and `:420` still carry it today.

The comment two lines above it is the sharpest evidence that this is a defect rather than a design: the seed bits are deliberately exempted from the blanket OR "because a blanket OR would let one unseeded source condemn a 256 s window". DIVERGED gets no such exemption and suffers precisely the failure that sentence describes.

**Why this blocks HC1.** HC1 changes the `k < 0 || k >= uCount` return and the `meta.g == empty` return to ground. Neither is the `unconfirmed` branch. If the bands are dimmed DIVERGED columns, HC1 ships and the operator sees no change.

**It also explains the half of the complaint nobody connected.** The amplification is a function of tier coarseness, so the bands get worse the further out the chart is zoomed. That is the same zoom axis as the second request, arriving through a completely different mechanism.

**Claim strength, stated honestly.** This is not proof. The screenshot is a composited PNG with candles, level lines and markers drawn over the heatmap, so those overlays contribute variance too, and a merely quiet `normal` column would also look dim. What the measurements establish is that the bands are structured rather than flat, which excludes every branch HC1 changes. The attribution itself still needs O1's captured chart state.

**What the plan should do.** Add this as a hypothesis in C1's ranked table, ranked first, with its discriminator: the affected columns decode with `FLAG_DIVERGED` or `FLAG_SUSPECT` set and `columnTreatment` returns `unconfirmed`. Add its blocking outcome, which the plan currently lacks for this shape: if the cause is rollup amplification it is server-side, in `sampler.py`, and C1's existing rule then applies, which is to record the boundary evidence and stop. That is a different package from either HC1 or HC2.

### G2, major: C1's hypothesis 3 has a discriminator but no blocking outcome

C1 lists four hypotheses and gives blocking outcomes for valid-book colour variation, for a server-side cause, and for an unrecoverable scenario. Hypothesis 3, the region boundary or clipping seam, has a discriminator in the table and no stated outcome. It is also the branch HC1 does not touch, since P13 records that between-region areas are cleared transparently and the HC1 table preserves that. If hypothesis 3 wins, the plan does not say what happens. Same shape as G1 and it should be closed the same way.

### G3, minor: the performance budget names no acceptance device

C5 requires a p95 completed-draw budget of 16.7 ms "on the acceptance device" and no more than 5% regression against a matched baseline. O4 measures on "the target browser/GPU". Neither names a machine. On a single-operator deployment that makes a binary check non-binary, since it is satisfied by whichever host the implementer happens to use. Name the host in C1's capture and carry it into C5.

### G4, minor: P39 carries two claims in one row

The claim column reads "Reseeding cycles a market-data subscription." The evidence column adds "it does not reconstruct historical columns", which is the half that actually carries the rejection of reading 3. Both are `mechanism` off the same method, so the label does not change, but one row one claim exists precisely so an inference cannot ride in on a measurement's label. Split it.

### G5: the prose gate is red, and clearing it is not mine to decide

Linting the plan's landing commit as a change, with `--base 04ff8c89`, returns 29 alerts: 4 `BookSmart.EnDash`, 15 `Google.EmDash` for spaced dashes in headings, 5 `Google.OxfordComma`, 6 `Google.Headings`.

I have fixed none of them, and it turns out none of them need fixing. Running the gate the way it is meant to be run, against `HEAD`, returns `0 on changed lines, 29 suppressed as pre-existing`. The plan is committed, so its body is pre-existing text and the forward-only wrapper suppresses it exactly as designed. The two lines I added to its STATUS block linted clean. So the plan is not blocking any gate, and my 29 alerts were an artifact of diffing against the commit before it landed rather than a real finding. Nothing here needs the operator.

That also lands on the right side of `.vale.ini:113-124`, which says a report an agent returned is not governed, that the boundary "is AUTHORSHIP, not the filename", and that "restyling it would corrupt the artifact, since the whole value of the file is that it is what the tool actually returned". The exemption's glob is rooted at `docs/` and keys on `-codex`, `-phase` or `-fable`, so it does not reach a `tasks/` file with no marker, but forward-only adoption gets to the same place without touching the config.

One real item survives, and it is general rather than about this plan. `Google.Headings` reads the identifier in `HC1:`, `C7`, `M1`, `M3` and `D500` as improper capitalisation, and this repository names every plan step, every decision, and every measurement that way. It fires on new headings in any task document, including this gate report, where I reworded four headings to dodge it. A single vocabulary pattern in `.vale/styles/config/vocabularies/BookSmart/accept.txt` covers the whole family, `Dnnn`, `Cn`, `Mn`, `HCn`, `Pnn`, `On`, `Wnn` and `Snn`:

```
[A-Z]{1,3}\d+
```

That file already carries `CVD`, `STATUS`, `GC`, `ES` and `NQ` for the same reason, and entries are regexes, which is why `[Ss]tructlog` and `[Pp]ytest` are written as they are. It is a one-line change, but `AGENTS.md` requires `.vale.ini` and `docs/style-guide.md` to move together and a writing-standard change is the operator's, so it is offered rather than applied.

## Measurements this gate ran

All four are reproducible from the repository root and are computations over an image rather than file reads.

**Reproduction of the plan's M1.** Same numbers as the plan: `image (1726, 947)`, interior crop `right_grey 0 unseeded 0`, right-edge control `right_grey 58887`. Adding a `most_common(5)` to the interior crop returns `(23,28,57) 175057`, `(30,40,69) 170307`, `(55,73,138) 119686`, `(12,12,15) 116577`, `(38,55,79) 104184`, which is the blue ramp plus a near-black, and no grey.

**Saturation profile, full image width, columns where mean channel spread is under 6.0.** Four runs, all outside the chart: x 0-10, x 34-51, x 1643-1649, x 1697-1725.

**Near-black share per interior column, threshold `max(rgb) <= 20`.** Zero columns of 1508 reach 80%. Overall mean share 0.097.

**Blue-channel mean and population standard deviation per interior column, x 53-1563, y 95-918.** Interior mean blue 89.2, mean per-column stdev 30.3. The dimmest columns are x 452-454 at mean blue 43.7 stdev 22.8, x 714-719 at 47.5-48.9 stdev 23.0-24.3, x 233-240 at 53.8-54.2 stdev 22.6-22.9. The flattest columns in the interior are x 1561-1562 at stdev 4.1-4.5, which is the chrome boundary and is the control for what a flat column reads.

## Adjudication of the blind second leg, 2026-09-07

The `fable-plan-reviewer` leg is at `docs/heatmap-continuity-plan-fable.md`. It read the plan at `3df755fc` and did not open this file. ⚠️ **It died on a session rate limit after writing every finding and before flipping its own STATUS line, which is why that line still reads `in progress`. The file is left byte-exact as it was returned**, per the rule that restyling a returned artifact corrupts it; read the STATUS as an artifact of the death, not as an unfinished review.

⚠️ **Its contamination statement is honest and the discount is real.** It read the plan's own O6 and the D529 row, both of which summarise G1 to G5, so its B1 *hypothesis* is not independent of mine. **Its B1 measurement is**, it says the measurement ran before the D529 read, and I have now reproduced it myself, so the measurement is what I am ruling on.

| Its finding | Ruling | Relation to this gate |
|---|---|---|
| **B1** blocker: C1's table omits three more branches, and the screenshot attributes the bands once the chart overlay is modelled | **ACCEPTED, and it SUPERSEDES G1** | Strictly stronger. G1 got as far as "structured, therefore not any flat fill, therefore not a branch HC1 touches" and stopped at "not proof". B1 closes the attribution at branch level. |
| **M1** major: P05's zero is vacuous, so the refutation rests on P06/P07 alone | **ACCEPTED, and it corrects this gate and D529** | I did not have it. See the correction below. |
| **M2** major: hover and shader parity at exact interval boundaries is required with no mechanism that can deliver it | **ACCEPTED** | Not in this gate. The best of the findings I did not have. |
| **M3** major: no acceptance device, and 5% has no noise floor | **ACCEPTED, merges with G3 and is stronger** | G3 named the gap. M3 adds the SwiftShader risk and the baseline-versus-baseline spread that turns the threshold binary. |
| **M4** major: C2 couples HC2 to HC1's attribution and would re-record D529 | **ACCEPTED** | A consequence of the D529 row I wrote after this gate. Splitting C2 is the fix. |
| **M5** major: HC1 flips three GPU-gate arms the plan does not name; `engineRingRef.test.ts` is an unlisted `sampleAt` consumer | **ACCEPTED** | Not in this gate. |
| **m1** to **m6** minor | **ACCEPTED** | None in this gate. |
| Its "hypothesis 3 has a discriminator and no blocking outcome" | **CONFIRMED** | Identical to G2, reached independently. Two legs agreeing raises it. |
| **G4**, P39 carries two claims in one row | **STANDS** | Not raised by the leg. It checked P39's citation and found it resolves, which is a different question: G4 is about one row carrying an observation and an inference, not about a bad citation. |
| **G5**, the Vale vocabulary line | **STANDS, offered not applied** | Not raised by the leg. |

### The correction M1 forces on this gate and on D529

This gate reported, and D529 repeats, that the interior holds **zero pixels of RGB(33,33,41)** and that `uUnseeded` is therefore refuted. **The zero is real and the inference from it is vacuous**, for a reason neither the plan nor I checked: the chart paints a session shade over the whole plot (`ChartEngine.ts:1224-1235`, `fillStyle` mixing `C.mid` at 0.045; `C.mid` is `--ink-mid` `#9BA3AD` at `tokens.css:20`), so **no raw shader triple can appear anywhere inside the plot**. Measured here, and this is the control that settles it:

| Query on the interior crop x 53-1563, y 95-918 | Count |
|---|---|
| Raw ground RGB(5,5,8), a colour that is certainly being painted | **0** |
| Raw unseeded RGB(33,33,41) | 4 |
| Shaded ground, predicted `0.955*(5,5,8) + 0.045*(155,163,173)` = (12,12,15) | **116,148** |
| Shaded unseeded, the right-edge control colour RGB(39,38,46) | 1,578 |

The healthy case returns zero for the same query. That is the repository's own rule about an absence, applied to an instrument rather than to a table, and the way to have caught it was free.

🔑 **The conclusion survives, on the other half.** The right-edge control at RGB(39,38,46) is shaded `uUnseeded`, predicted (38.5,38.8,46.9), and it is what unseeded actually looks like inside a shaded plot. ⚠️ **One refinement to the leg as well: its interior count for that colour is not zero on this crop, it is 1,578.** That still refutes the brief, because a single 3 px full-height band would need about 2,469 pixels, so 1,578 scattered pixels cannot form one; but the honest statement is "far too few to form any band", not "zero", and it is crop-dependent.

### The B1 measurement, reproduced here

Undo the shade with `src = (observed - 0.045*mid) / 0.955`, predict the dim partner as `0.955*(0.55*ground + 0.45*src) + 0.045*mid`, and look for it:

- **11 exact bright-to-dim pairs among the 60 commonest interior colours**, every one within **1.8 units per channel** of prediction, the largest errors 1.58 and 1.76. The two commonest interior colours are both dim members.
- **874 of 1,510 columns are more than 80% dim, in 57 runs**, and the run widths quantise at 3 px: 26 runs of exactly 3, then 4, 6, 7, 9, 12, 15, 18, 21, 22, 27, 33, 49, 61, 64, 67, and one of 231. The leg reports 874 of 1,508 in 57 runs with 26 threes; the two-column difference is crop width.
- **The seven principal bright members span 167 degrees of hue**: 66.1, 98.5, 153.8, 208.4, 216.6, 227.0 and 232.8. Each keeps its hue and loses the same 0.45 fraction toward ground.

🔑 **That last line is what makes it an attribution rather than a correlation.** A constant mix fraction across seven hues is what `mix(uGround, colour, 0.45)` at `HeatmapEngine.ts:158-160` does. It is not what a lower `t` does, because `t` moves *along* the thermal ramp (`palettes.ts:27-35`, blue to cyan to yellow to red) and so shifts hue; and it is not the A-D5 partial bucket either, which lowers `t` for the same reason. So the bands are the `unconfirmed` treatment, measured, at branch level.

⚠️ **What is still open is the flag-level cause and it is unchanged**: which of `FLAG_SUSPECT`, `FLAG_DIVERGED` or `FLAG_UNCONFIRMED` is set, and whether it arrived through the rollup at `sampler.py:420` or in the source samples. `ring.ts:50-61` keeps `flags` and `scaleRef` and drops `tier` and `source_count`, so that half needs O1's decoded headers and cannot come from a PNG.

### What the adjudication changes

**HC2 is unaffected and stays accepted.** Every finding touching it (M2, M3, M5, m1, m2, m4, m5) is a fix to a step, and none reverses the mechanism. The O5(a) recommendation survives a second reader.

**HC1's hold is upgraded from suspected to measured.** It was held because a fifth branch was likely. It is now held because the bands are measured to be that branch, so HC1 as specified would ship and change nothing the operator can see.

## What goes to the operator

1. **G1**, because it may mean HC1 is the wrong package entirely and the real defect is a server-side rollup that a previous session measured and left in place. ✅ **ANSWERED 2026-09-07, verbatim *"yes to G1"*, D529.** ⚠️ **And superseded the same day by the second leg's B1, which no longer says "may mean": the bands are measured to be the `unconfirmed` dim, so HC1 as specified would ship and change nothing the operator can see.**
2. **O5** from the plan itself: acceptance of the concrete UI tradeoffs and the partial supersession of D500. Specifically HC1's stated cost, which is the loss of the at-a-glance distinction between an unseeded or no-mid interval and a valid interval containing no visible size. ✅ **ANSWERED 2026-09-07, D529, and it split**: (a) HC2's partial supersession of D500 accepted now, (b) HC1's information-loss half left open and blocking on O2. Per D298 that split is this session's recommendation and stays so if it proves wrong.

Nothing is built before those two are answered. G5's vocabulary line is offered separately and blocks nothing.

**Both are now answered, so what blocks implementation is no longer an operator decision. It is the fold and the measurements**, in this order: fold B1's three extra hypothesis rows and their blocking outcomes into C1 along with an outcome for hypothesis 3, split C2 per M4, then run C1. O3, O4 and O1 need a browser; **O2 needs a normal session and therefore Tuesday 2026-09-08.**

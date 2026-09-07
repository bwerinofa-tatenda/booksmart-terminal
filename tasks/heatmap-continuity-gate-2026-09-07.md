STATUS: GATE COMPLETE. The plan is sound in structure and is BLOCKED on one finding.
LAST UPDATED: 2026-09-07, after reading the plan whole and running four measurements of my own.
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

## What goes to the operator

1. **G1**, because it may mean HC1 is the wrong package entirely and the real defect is a server-side rollup that a previous session measured and left in place.
2. **O5** from the plan itself: acceptance of the concrete UI tradeoffs and the partial supersession of D500. Specifically HC1's stated cost, which is the loss of the at-a-glance distinction between an unseeded or no-mid interval and a valid interval containing no visible size.

Nothing is built before those two are answered. G5's vocabulary line is offered separately and blocks nothing.

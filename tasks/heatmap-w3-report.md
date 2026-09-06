# W3 red: pin the filter fade band

STATUS: red complete
LAST UPDATED: 2026-09-06

## Who wrote what, because the dispatched run did not finish

The opencode run was **killed by the host part way through**, low on memory, after it had
written both files and before it had run a single gate, committed anything, or finished this
report. What it left behind was two uncommitted edits and a report whose every result section
read `pending`.

So the code below is the dispatched run's, unmodified. **Everything from "Starting state"
down is mine**: I ran the four gates myself against its edits, confirmed the red state matches
what I had predicted before dispatching, and made the commit. The starting-state block it had
already written is kept, because I had measured the same four figures on `fc7725fd` immediately
before the dispatch and they agree.

The alternative was to discard 250 correct lines and re-run a memory-hungry process on a host
with 4.5 GB free. Verifying the red half line by line was work I was going to do either way.

## Starting state (branch `heatmap-w1`, commit `fc7725fd`)

Measured by me before the dispatch, and again by the run before it edited anything. They agree.

- `npx tsc -b` -> exit 0, no output
- `npx vitest run src/features/heatmap src/store/heatmapSettings.test.ts`
  -> `Test Files 31 passed (31)`, `Tests 386 passed (386)`
- `npm run headless:heatmap` -> `HEATMAP GATE OK`, exit 0, zero console errors
- `npm run check:no-legacy-client` -> `CLEAN`

Anchor check against B4.2, read-only, no production file touched:

- `HeatmapEngine.ts:149` `float ref = uRingRef > 0.0 ? ...`
- `HeatmapEngine.ts:150` `float raw = size / max(ref, 1.0);`
- `HeatmapEngine.ts:152-153` `bool filtered = ...`, the shipped hard cut
- `HeatmapEngine.ts:641` `sampleAt`'s hard cut, no `- band`
- no `FILTER_BAND` in any production file

## Scope

Two files, both pure insertions, `214 0` and `36 0` by `git diff --numstat`:

- `frontend/src/features/heatmap/engine/engineBins.test.ts`, two arms added after the six
  shipped filter arms. Those six are untouched, which the zero on the deletion side proves.
- `frontend/scripts/headless-heatmap.mjs`, gate phase 12 added.

No production file was touched.

## The red state, and it is mixed on purpose

Five new assertions. **Two fail and three pass**, which is what B4.4 asks for: an implementer
who expected all five to fail would invent a sixth.

| # | Instrument | Assertion | Red | Why |
| - | - | - | - | - |
| 1 | vitest | in band, level 22, reports the level | **FAIL** | the shipped cut is the bare threshold |
| 2 | vitest | below the band, level 25, reports nothing | pass | guards the green half against widening too far |
| 3 | gate | B == A, exactly on the threshold | pass | the hard cut already draws the threshold |
| 4 | gate | D < C < A, the fade exists | **FAIL** | C is painted to ground |
| 5 | gate | C collinear with ground and A | **FAIL** | C is ground, so every ratio is 0 |

### The failures, quoted

```
 FAIL  src/features/heatmap/engine/engineBins.test.ts > HeatmapEngine.sampleAt >
       reports a bin inside the filter fade band
AssertionError: expected undefined to be 200 // Object.is equality
 - Expected: 200
 + Received: undefined
 -> src/features/heatmap/engine/engineBins.test.ts:353:67
 Test Files  1 failed (1)
      Tests  1 failed | 23 passed (24)
```

```
FAILED ASSERTIONS (2):
  fade: the in-band draw sits strictly between ground and full (D < C < A)
    distances from ground [5.0,5.0,8.0]: D 0.0, C 0.0, A 164.5
  fade: the in-band draw is collinear with ground and full at a ratio strictly
  inside (0, 1)
    C [5.0,5.0,8.0] against ground [5.0,5.0,8.0] and A [16.0,89.0,149.0],
    ratios [0.000,0.000,0.000]
gate exit=1
```

`C` reads `[5,5,8]`, which **is** ground, so both failures are the hard cut painting the
in-band level out. That is the defect W3 green removes.

### What passes, and why each one is correct rather than a miss

- **Arm 2.** 20% sits below the lower edge 21.25 at level 25, so the level stays hidden today
  and must stay hidden after the fade lands. It is the only thing stopping the green half
  widening the band until nothing is ever filtered.
- **Assertion 3.** `20 < 20` is false, so today's cut already draws the threshold, and
  `smoothstep(17, 20, 20)` is 1, so the fade must keep drawing it. B4.4 added this draw
  because the mutant it kills lives in the shader and the vitest arm that used to be named as
  its killer runs under jsdom.
- The four premise checks above them all pass: the book is drawn, every sampled `y` resolves
  to the row it was asked for, A sits 164.5 off ground, and D sits on it. Without those the
  two failures could be a blank pane rather than a fade that is missing.

## Gates on the red commit

- `npx tsc -b` -> exit 0
- `npx vitest run src/features/heatmap/engine/engineBins.test.ts` -> 1 failed, 23 passed
- `npm run headless:heatmap` -> 2 failed assertions, exit 1
- `npm run check:no-legacy-client` -> CLEAN

A red commit is supposed to fail two of those. The point of running all four is that it must
fail them **for the stated reason and no other**, and `tsc` and the legacy-client gate confirm
nothing else moved.

## Deviations from the brief

None in the code. One in the process, above: the run was killed and I finished the job.

## Not done here

The green half. It is a separate dispatch and a separate commit.

## W3 green

STATUS: green complete

### Who wrote what, again

**The green run was killed by the host too**, at the same point in the same way: both files
edited, nothing committed, no report section written. So again the code below is the run's,
unmodified, and the four gates and the commit are mine.

Two kills in a row on one host is a fact about the host, not about the work. `vmmemWSL` holds
2.4 GB of the 16 GB and free memory sat at 4.6 GB both times.

### Starting state (branch `heatmap-w1`, commit `52947b20`), and it is RED

- `npx tsc -b` -> exit 0
- `npx vitest run src/features/heatmap/engine/engineBins.test.ts`
  -> `Tests 1 failed | 23 passed (24)`, the failure being
  "reports a bin inside the filter fade band"
- `npm run headless:heatmap` -> exit 1, `FAILED ASSERTIONS (2)`, both beginning `fade:`
- `npm run check:no-legacy-client` -> `CLEAN`

### Scope

Two files, `11 5` and `3 0` by `git diff --numstat`. No test file and not the gate script,
which `git status` showed as the only two modified paths.

- `palettes.ts`, `FILTER_BAND = 0.15` exported beside `heatT`, one line of comment.
- `HeatmapEngine.ts`, three sites: `FILTER_BAND` added to the existing `from './palettes'`
  import, the shader's `bool filtered` and `vec3 colour` lines replaced by the `band`, `pass`
  and `mix` block, and `sampleAt`'s cut moved to the smoothstep's lower edge.

Checked by hand against B4.2 and B4.3, because both details are ones no test can see:
`min(raw, 1.0)` is present rather than bare `raw`, and the band interpolates as
`${FILTER_BAND.toFixed(2)}` rather than bare, which is what keeps GLSL from reading it as an
int. The `if (meta.g == unconfirmed)` dim mix below is untouched and still composes on the
colour the new line produces.

### Gates on the green commit

- `npx tsc -b` -> exit 0
- `npx vitest run src/features/heatmap src/store/heatmapSettings.test.ts`
  -> `Test Files 31 passed (31)`, `Tests 388 passed (388)`, up from 386
- `npm run headless:heatmap` -> `HEATMAP GATE OK`, exit 0, zero console errors. All five new
  assertions pass, including the two that were red:

  ```
  ok  fade: the threshold draw matches the above-band draw (B == A)
  ok  fade: the in-band draw sits strictly between ground and full (D < C < A)
  ok  fade: the in-band draw is collinear with ground and full at a ratio
      strictly inside (0, 1)
  ```

- `npm run check:no-legacy-client` -> `CLEAN`

The six shipped filter arms at `engineBins.test.ts:242-324` pass untouched, which is what
B4.3's table predicts at `FILTER_BAND = 0.15`.

### One boundary the mirror does not reproduce, and why it is left alone

At a share sitting **exactly** on the lower edge, the shader returns `pass` of 0 and paints
ground, while `sampleAt`'s `<` reports the level. Read against B4.3's stated intent, "the
hover names anything that is visible at all", the strictly correct mirror is `<=`.

It stays as the plan quotes it, and the reason is not that the case is rare. **The shader
computes in float32 and `sampleAt` in float64, so the two sides do not agree on where the
lower edge IS**, to somewhere around one part in 10^7. A one-ULP difference in the comparison
operator is therefore below the noise floor of the thing it would be correcting, and a test
written to pin it would be pinning the host's rounding rather than the behaviour. Recorded
rather than fixed, deliberately, and it is in the council's scope.

### Deviations from the brief

None in the code. The same one in the process: the run was killed and I finished the job.

### Mutation pass, all four of B4.4's mutants, applied and reverted one at a time

**All four died, each on the instrument B4.4 names.** The tree is clean after every revert,
which `git status --porcelain` returning nothing confirms.

| mutant | site | killed by | evidence |
| - | - | - | - |
| edges moved to `[level, level + band]` | shader | phase 12 assertion 1 | `A [16,89,149], B [5,5,8]` |
| `mix(uGround, ramp(t), pass)` to `ramp(t * pass)` | shader | phase 12 assertion 3 | `ratios [0.636,0.476,0.674]` |
| `FILTER_BAND` 0.15 to 0 | `palettes.ts` | the in-band arm | `expected undefined to be 200` |
| `- band` dropped from `sampleAt` | `HeatmapEngine.ts` | the in-band arm | `expected undefined to be 200` |

Three things the pass turned up that the table did not predict.

- **The second mutant is killed three times over, and one of the three killers is W2's**, not
  W3's: `a cell below the raw threshold stays ground under gamma 0.5` fails with
  `0 of 2504px are ground`, because `ramp(t * 0)` is `ramp(0)`, which is the bottom of the
  ramp rather than ground. So a level below the band would still paint colour under that
  mutant, and the phase W2 wrote already objected to it. That is the answer to whether W3
  unpinned anything W2 or W4 had pinned: it did not, and the evidence is a W2 assertion
  firing on a W3 mutant.
- **The first mutant is killed three times too**, by assertions 1, 2 and 3 together. B4.4
  predicted assertion 1 alone. Assertion 1 is still the one that has to exist: it is the only
  one that fails on a mutant which moves the edges while keeping a fade, and the other two
  fire here only because moving both edges above the threshold happens to hide C as well.
- **Every other gate phase passed under both shader mutants.** Only the named assertions
  failed, so nothing outside the filter path moved.

### Full B0.7 set on the accepted branch

- `npx tsc -b` -> exit 0
- `npx vitest run`, the whole frontend suite rather than the heatmap subset
  -> `Test Files 194 passed (194)`, `Tests 2620 passed (2620)`
- `npm run headless:heatmap` -> `HEATMAP GATE OK`, exit 0, zero console errors
- `npm run check:no-legacy-client` -> `CLEAN`

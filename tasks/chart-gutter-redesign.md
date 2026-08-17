# Chart gutter redesign - progress log

Design authority: `docs/chart-gutter-redesign-plan.md`. That document is the spec; this file is
only the resume state. Where the two disagree about what was ruled, the plan wins; where they
disagree about what has been done, this file wins.

Scheduled as tier 3 item 2 of `docs/implementation-order-2026-08-15.md:566-569`, between VP/DP
Phase A (closed) and VP/DP Phase B (blocked on this work widening `GUT`).

---

## STATUS

**STATUS:** DONE. Every work item is closed, G14 included, and so is the ruling batch the
G14 trace pass produced (G15 and G16, ruled by the operator on 2026-08-17). G11 went with
G4, G9 and G10 step 3 went with G5b, G12 is a tombstone, the G1-G4 phase review is closed
with all seven of its findings fixed, and OPEN is now empty.

**LAST UPDATED:** 2026-08-17.

**DONE:**

- `b63ec5c` G1 red. `bands.test.ts` fails to resolve `./bands`, which is the stated reason.
  Also corrects the plan's third wide-arm boundary from 1200 to 1184 (see DECIDED).
- `e83286b` G1 green. `bands.ts` with `PROFILE_MIN_W`, the `Bands` interface and
  `bands(W, hasProfile)`. 6 tests green, whole frontend suite 1415/1415 across 133 files,
  `npx tsc --noEmit` silent (VOID, see DECIDED), eslint clean on both files. Mutation 12/12
  killed, including the plan's two named ones (`>=` to `>`, and 105 to 100).
- `ae986a3` G2 red. 10 of 18 cases in `axes.test.ts` fail on the three exports not existing.
  Also corrects the plan's delete instruction and its false caller list (see DECIDED).
- `a2f998b` G2 green. `LADDER`, `rowStep` and `priceRows` in `axes.ts`. 19 tests green,
  whole frontend suite 1426/1426 across 133 files, `npx tsc --noEmit` silent (VOID, see
  DECIDED), eslint clean. Mutation 14 of 15 killed; the survivor is equivalent and is recorded
  in DECIDED.
- `c074bc5` G3 red. The three tick cases fail on `setTickSize` not existing, which is the
  stated reason.
- `8c4797e` G3 green. The tick reaches the engine from the hello payload, and `debugState()`
  gains `rowStep` and `tickSize`. 85 tests green across the two spec files, whole frontend
  suite 1435/1435 across 133 files, `npx tsc --noEmit` silent (VOID, see DECIDED). Mutation 9 of
  9 killed, which took three tests the work item did not list (see DECIDED).
- `31e2924` G4 red. Twelve cases in `ChartEngine.test.ts` and both cases in
  `chartLayout.contract.test.ts` fail on `debugState().bands` and `--chart-chrome` not
  existing, which is the stated reason.
- `4a1f9b4` G4 green. The engine computes every horizontal position from `bands()`, publishes
  the chrome as `--chart-chrome`, and `yLabels` is deleted from `axes.ts`. Whole frontend suite
  1440/1440 across 133 files, `npm run typecheck` clean, eslint clean on every touched file
  except four pre-existing non-null assertions confirmed present at HEAD. Mutation 12/12 killed.
  Carries G11 and the golden gate; see DECIDED for both, and for the typecheck correction.
- `50bc2da` G5a red. Seven failures: four on `isMajorRow` not existing, three on the draw
  loop painting the seven sixths while `debugState()` reports the 43 ladder rows.
- `0678a93` G5a green. One label per ladder row in the ruled axis band, majors emphasised
  (GD13), grid on the majors only (GD14), `GRID_STEPS` deleted, and the row step reduced to
  a single `yStep` method shared by the draw and the debug channel. Whole frontend suite
  1448/1448 across 133 files, `npm run typecheck` clean, eslint clean except the four
  pre-existing non-null assertions. Mutation 12/12 killed, which took two extra tests (see
  DECIDED).
- `2a441bd` G5b red. Five failures: the DOM `#lastpx` chip is still created, and the four
  new canvas-chip expectations have nothing to match.
- `f2b2df1` G5b green. The last price is one accent chip filled across the axis band on the
  canvas, at `b.axisX0` to `b.axisX1`. `#lastpx` is gone from the engine, from `chart.css`,
  from the UI-scale exemption list, from the golden generator and from the headless harness,
  which is G9 and G10 step 3 arriving with it. Whole frontend suite green, typecheck clean,
  eslint clean except the four pre-existing non-null assertions. Mutation 9/9 killed, and the
  12 earlier G5 mutants re-run and still killed.
- `4bbb980`, `5113673` the G1-G4 phase review, draft then final. Verdict NEEDS-FIXES: one
  blocker, one major, five minors, and 6 of 19 mutants surviving.
- `6449214` review-fix red. Five failures, one per finding that has a test: F1a, F1b, F2, F6,
  F7.
- `11208b0` review-fix green. All seven findings closed; see DECIDED for the F1 call. Suite
  1459/1459 across 133 files, typecheck clean, eslint clean on the touched files, golden
  fixture regenerates with no content diff. Mutation 13/13 killed, which is all six survivors
  the review named plus four separate mutants on the F2 predicate.

- `a2e6d53` G6 red. `restingBand.test.ts` does not resolve at all, and four cases in
  `ChartEngine.test.ts` fail on the blocks still being drawn at the plot edge with no
  printed size.
- `321b615` G6 green. `restingBand.ts`: the blocks move into the ruled 90px column on a
  relative scale, with the absolute number printed beside each bar. `lastPx` joins
  `DrawContext`. Whole frontend suite 1476/1476 across 134 files, typecheck clean, eslint
  clean except the four pre-existing non-null assertions, golden fixture regenerates with
  no content diff. Mutation 17/17 killed, including both the plan named; one further
  mutant was equivalent and the code it proved dead is deleted rather than carried (see
  DECIDED).

- `67033f5` G7 red. One failure in `overlays/draw.test.ts`, on the stated reason: the
  gutter receives `[sup, cob, cob]` where the case expects `[sup]`.
- `a854912` G7 green. The resting-size chip leaves the label gutter, and with it
  `CobLevel.d`, the `cob` member of `LevelClass` and `.lvl.cob`. The golden generator
  drops COB from its gutter walk, so the regenerated fixture goes from five expected
  chips to three. Whole frontend suite 1477/1477 across 134 files, typecheck clean,
  eslint clean on every touched file, knip down from 19 unused exports to 17 with no new
  one. Mutation 2/2 killed against `draw.test.ts` alone, so the new case is what killed
  them.

- `d5ac24b` G8. The label band is 110px, the chip is a 9px dash plus a two-line text
  column, and the class colours the text rather than a border plate (GD7, GD8). Three
  spec files 81/81, whole frontend suite 1478/1478 across 134 files, typecheck clean,
  eslint clean except the four pre-existing non-null assertions, knip unchanged, golden
  fixture regenerates with no content diff and `npm run headless:golden` green in
  Chromium. New harness `npm run headless:g8`, green at both text steps, which is what
  measures the two things jsdom cannot see (see DECIDED). No red commit: the CSS half is
  the layout-and-colour exemption, and the one behaviour change, the chip's markup, is
  pinned by a test written against GD8 rather than against the built string.

- `2b7e7cd` G10 step 4, which closes G10. The golden comparison gains `rowStep` and
  `bands`, in the unit gate and in the headless one. The fixture diff is exactly those
  two keys, `rowStep: 1` and the narrow arm's ten boundaries. Engine spec 74/74, whole
  frontend suite 1478/1478 across 134 files, typecheck clean, eslint clean except the
  four pre-existing non-null assertions, `npm run headless:golden` green in Chromium on
  all ten checks. Mutation 5/5 killed with the run scoped by `-t` to the golden case
  alone, so the kills are the new assertions and not `bands.test.ts`.

- `333022e` G13 red. Four failures across `keyLevels.test.ts` and `draw.test.ts`, on the
  stated reason: `va` is undefined on every line because the POC/VAH/VAL identity lives
  only in the label string, and key levels stroke with an empty dash.
- `d128db5` G13 green. `LevelLine.va` carries the identity, `composeKeyLevels` sets it by
  the same post-assignment `heat` uses, and `levelsOverlay` reads it for the `[4, 4]` dash
  and for POC's 0.95 stroke. Whole frontend suite 1483/1483 across 134 files, typecheck
  clean, eslint clean on all five touched files, knip unchanged at 1 file / 17 exports /
  6 types, golden fixture regenerates with no content diff, `npm run headless:golden`
  green. Mutation 9/9 killed, including the one the work item names.

- `8f372d9` G14, which closes the plan. Every gate command run and its output pasted
  below. `npm run typecheck` silent; `npm run build` 1.37s, `index-DiUNQR5y.js` 696.42 kB
  with only the >500 kB chunk advisory; `npm run lint` 4 errors, all four the pre-existing
  `no-non-null-assertion` at `ChartEngine.test.ts:1699-1701`, against `AGENTS.md`'s
  recorded baseline of 16; `npm run check:no-legacy-client` CLEAN; `npm run knip` exit 1 on
  1 unused file, 17 unused exports and 6 unused types, unchanged from where this work
  started and none of it in a file this plan created; `npx vitest run` 1483/1483 across 134
  files against the recorded 1409/132; `npm run golden:gen` no content diff;
  `npm run headless:golden` all 10 checks ok including the two G10 additions;
  `npm run headless:g8` green at both text steps with the two truncation NOTEs;
  `python -m pytest tests -q` 5786 passed / 27 skipped in 437.89s against the recorded
  5185/27, so no STOP condition; `python -m ruff check src scripts tests` all checks
  passed. Then `trace-to-request` against plan section 1: every hunk traced, three
  sentences corrected, no code finding. See DECIDED.

- `6ec1194` G15 red, the misread fix. One failure in `restingBand.test.ts`, on the stated
  reason: `RestingBar` carries no `textX`.
- `7e257ce` G15 green. Each printed resting size anchors 4 px left of its own bar rather
  than in the fixed 24 px column, per the operator's ruling on section 1's reading;
  `RestingBandLayout.textRight` goes with the reading it implemented. 86/86 green on the
  two specs, typecheck silent, and eslint carrying ONE NEW error, corrected 2026-08-17 from
  the phase review: this line first claimed "eslint clean on the touched files" and the file
  it touched was the file that regressed, from 4 to 5 `no-non-null-assertion`. `de3488b`
  cleaned it. Mutation 3/3 killed, and
  the third of those was a SURVIVOR first: the draw pass painting at `bar.x` instead of
  `bar.textX` passed a string-only assertion, so the engine print case gained position
  assertions before the round was re-run.
- `de3488b` the descriptor shortening, which closes the first of the two operator items.
  `VAH · VALUE EDGE` becomes `VAH` and ` +RESTING · BLK` becomes ` +RESTING` in
  `overlays/keyLevels.ts`; the honest markers all stay. 150/150 green across the four
  affected specs, typecheck silent, eslint back to the four pre-existing after the new
  non-null assertion in the engine spec was rewritten as `?? Number.NaN`, golden fixture
  regenerates with no diff. Copy change, so red-first is exempt by the plan's own rule.

- The `opus-phase-reviewer` pass over the ruling-batch commits, REPORTED and landed at
  `33bc3e3` (`docs/chart-gutter-g15-g16-review.md`). NEEDS-FIXES: 2 majors, 4 minors, 5
  attacks refuted, 4 open questions, from 15 mutants against the implementer's 3. Its line
  citations are against `6ec1194`, `7e257ce` and `de3488b`, so resolve them with
  `git show <sha>:<path>`.
- `cd08b7b` the review fixes. Both majors and the actionable minors closed: the `+RESTING`
  dedup guard and `textAlign` are each pinned by a case that dies without them, the
  `visibleMax === 0` fallback gains the all-zero book the older spec could not reach, and
  `restingBand.ts`'s docstring records the one cost the per-bar anchor carries that the
  fixed column could not. The G8 probe's production list gains the true worst cases and
  found one the shorter list missed; see the operator item below. Also removes the seven em
  dashes in the three files this chain created, which the standing ruling forbids; the
  older specs keep theirs, because the separator is a file-wide convention older than the
  ruling and a partial correction inside one file is worse than none. Mutation 5/5 killed,
  including K1 and K2 (the dedup guard, which the review demonstrated surviving) and R1
  (the `textAlign` flip). Frontend suite 1485/1485 across 134 files, three touched specs
  116/116 after the em-dash pass, typecheck silent, eslint clean on the three files this
  chain created and back to the four pre-existing overall, `npm run headless:g8` green at
  both text steps.
- `102ee55` the structural-name rename, which closes the descriptor overflow `cd08b7b`
  surfaced. `SESSION HIGH`/`SESSION LOW`/`WEEKLY HIGH`/`WEEKLY LOW` become
  `HOD`/`LOD`/`WKH`/`WKL` in `overlays/keyLevels.ts`, on the operator's ruling of
  2026-08-17. `historyLevels.ts` keeps `S-HIGH`/`S-LOW`, deliberately; see DECIDED. The G8
  probe now asserts SEVENTEEN production strings at both text steps rather than eleven, and
  every name-plus-one-annotation form is in that set. Overlay specs 155/155, whole frontend
  suite 1485/1485 across 134 files, typecheck silent, eslint clean on all three touched
  files, golden fixture regenerates with no content diff. Copy change, so red-first is
  exempt by the plan's own rule, the same exemption `de3488b` took.

**NEXT:**

**VP/DP Phase B (V7 to V9)**, which this plan unblocks and which the ruled order puts
directly after it. `docs/vp-dp-sprint-plan.md` is the spec, and its Phase B now opens with
an inbound-debt note written by this session listing exactly what Phase B is owed; read
that note before V7, because part of V7 has already arrived. V7's remaining half is
`PROFILE_W` in `engine/bands.ts` and `BAND_W` in `engine/profileBand.ts` becoming one
constant, plus parameterising `INLINE_ALPHA` so the wide arm draws at full alpha. V8
changes the `x1` argument on the same three `hline` calls G13 just touched in
`engine/levelsOverlay.ts`, and the ruled order puts G13 before V8, so they are sequential
and do not collide. V9 draws the three name tags, which `profileBandLayout` already
computes and `drawProfileBand` currently discards.

Every operator item this plan raised is now closed, including the descriptor overflow the
widened G8 probe found; the operator ruled the names down on 2026-08-17 and the rename is
in. Nothing is handed back.

**DECIDED:**

- **The four wide-arm boundaries are 1005, 1110, 1184, 1274 at W=1384, not the 1005, 1110, 1200,
  1274 the G1 work item lists.** The work item's third number is an arithmetic slip. The
  specification is the band table at plan §3.1, which is transcribed from the layout study's own
  grid template `cols: "1fr 105px 74px 90px 110px"` (`gutter-contention.html:1310`, `:1333`) and
  gives plot to 1005, profile 105 to 1110, axis 74 to 1184, resting 90 to 1274, labels 110 to
  1384. 1200 would put the resting band before the axis and make the axis 74 px wide starting at
  1200, which contradicts both the table and the study. `1200` appears exactly once in the whole
  plan, at `:558`; every other statement of the layout agrees with 1184. Coded to §3.1 and
  corrected in the plan at the same time.
- No G-number is a `Dnnn`. This plan's decisions are local (`GD1`-`GD14`) by the plan's own
  convention, so nothing here allocates in `docs/work-inventory.md`.
- **The narrow arm's collapsed `profileX0 === profileX1` sits at the PLOT'S RIGHT EDGE.** GD1
  states only that the two are equal when the band is inline and does not say where. The plot's
  right edge is the edge section 4.3 right-anchors the in-plot overlay against, and it makes
  `profileX1` mean the same thing on both arms: the edge the bars grow leftward from. Any other
  value would be a number with no consumer.
- **`PROFILE_W = 105` is a second copy of `profileBand.ts`'s `BAND_W`, deliberately.** G1's
  "no other file changes" forbids touching `profileBand.ts`, and the reconciliation gives that
  file to the VP/DP sprint outright. `bands.test.ts` asserts the two are equal, so a change to
  either without the other fails there rather than drifting. They stop being two copies at VP/DP
  V7, which is where `drawProfileBand` starts reading its rect from `bands()`.

- **G2 does NOT delete `yLabels` and `GRID_STEPS`; G4 and G5 do, each in the item that removes
  the last caller.** The work item says to delete both in G2 and to verify with
  `npx tsc --noEmit`, and those two instructions contradict each other: `ChartEngine.ts:21`
  imports both, `:400` calls `yLabels` inside `debugState()` and `:874` reads `GRID_STEPS` in
  the axis draw loop, so deleting them in G2 leaves the tree unable to compile until G5. That
  is the half-migrated state the "grow in layers" rule forbids, and "replace, do not accumulate"
  is satisfied either way, because nothing supersedes `yLabels` until G4 rewires `debugState` to
  `priceRows`. Trigger for the delete: G4 for `yLabels`, G5 for `GRID_STEPS`, in the same commit
  as the rewire. The plan is corrected in place.
- **The plan's unverified claim that `yLabels` and `GRID_STEPS` have no callers beyond
  `ChartEngine.ts:399` and `:871` is now MEASURED and it is FALSE.** `debugState().yLabels` is
  consumed by `ChartEngine.test.ts:142`, `GoldenChartPage.tsx:20`,
  `scripts/headless-golden.mjs:99-100` and `src/test/fixtures/mockup-golden.json:1679`, and
  `scripts/gen-golden-fixture.mjs:152-153` carries its own hand-written copy of the same
  seven-label formula. That last one is the one that will bite: G10 regenerates the fixture with
  that script, so unless the script moves to `priceRows` too, G10 regenerates a fixture that
  still describes the six-interval axis and the gate passes on the wrong answer.

- **G2's floor comparison needed a test the work item did not list.** The item expects the
  `>=` to `>` mutation to be caught by the row-floor sweep, and it is not: a coarser step still
  clears the floor, so the sweep passes either way. It takes a case whose threshold lands
  exactly on a candidate, which the sweep's integer ranges never produce. Two were added,
  `rowStep(12.5, 800, 0.25, 16)` and `rowStep(97, 776, 0.25, 16)`, both exact in floating point.
- **One G2 mutant survives and it is equivalent, not a hole.** Accumulating `p += step` instead
  of indexing `k * step` cannot be told apart at the row counts `rowStep` produces: measured
  across the whole ladder over 60 rows, the two forms differ by at most 8.7e-11, which is under
  a displayed decimal. The docstring claimed accumulation "drifts" and has been corrected to say
  why the indexed form is used, which is that it is the direct expression of absolute anchoring.
  No test is invented for a difference nothing can observe.

- **The golden fixture had no `tickSize`, so the plan's own call sites would have passed
  `undefined`.** Plan `:605-613` lists `controller.setTickSize(golden.tickSize)` in both
  `GoldenChartPage.tsx` and the engine's golden-parity test, and no such field existed.
  `scripts/gen-golden-fixture.mjs` now emits it from the GC constant it already holds, and the
  regenerated fixture differs by exactly that one line, which also proves the generator and the
  checked-in fixture had not drifted.
- **`debugState()` carries `tickSize` as well as `rowStep`.** Without it the engine's stored
  tick is unobservable, and two mutations of the plumbing survive on that alone: forwarding
  `undefined` into a setter typed `number`, and defaulting the field to 0.25 instead of 0. Both
  are invisible through `rowStep`, because `rowStep` treats an unknown tick and a quarter tick
  identically by construction (the ladder filtered by 0.25 is the ladder). It is one field on
  the method that already exists to make engine state assertable, and G4 extends the same method
  further.
- **The row floor needed three tests the work item did not list**, and they are what took G3
  from 4 of 9 mutants to 9 of 9. Nothing in the suite set `document.documentElement.dataset
  .chtext`, so neither half of GD12's `Math.max(16, FS + 6)` was pinned, and nothing separated
  `plotH` from the pane height. The three cases: a 5-point range at `xl` takes the half step
  where the default text takes the quarter (pins the scaling clause); a 5.6-point range at `xs`
  still takes the half step (pins the 16 px minimum against the 13.5 px the glyph alone would
  allow); and a 5.5-point range takes the half step where the same range measured against the
  undivided 400 px pane takes the quarter (pins the pads out of the plot height).

- **`npx tsc --noEmit` CHECKS ZERO FILES IN THIS REPO, so the three DONE lines above that cite
  it as a verification are void and are marked so.** The root `tsconfig.json` is
  `{"files": [], "references": [...]}`, and a solution file with no files of its own compiles
  nothing unless `-b` follows the references. Measured: `npx tsc --noEmit --listFiles | wc -l`
  returns 0. It was hiding three real TS2741 errors that G4 introduced by adding a required
  `bands` field to `DrawContext`, in `overlays/draw.test.ts`, `overlays/drawings.test.ts` and
  `useDrawings.test.tsx`; the typecheck reported clean while the tree did not compile. The
  working forms are `tsc -b --noEmit` and `tsc -p tsconfig.app.json --noEmit`, and
  `package.json`'s `build` script was already on `tsc -b`, so only the hand-typed verify command
  was ever wrong. Closed rather than merely noted: a `typecheck` script now exists
  (`npm run typecheck` = `tsc -b --noEmit`), all 8 verify steps in the plan point at it, and the
  finding is in `tasks/lessons.md`. **Do not conclude a check passed from silent output alone;
  a check whose pass state is "no output" fails silently by construction.**
- **G11 is folded into G4 rather than left to its own commit, and the ledger row says so.** G11
  re-centres the control row on the real chrome and rewrites `chartLayout.contract.test.ts` to
  read the custom-property name from both sides. G4 is the commit that makes the chrome
  variable, so leaving G11 behind would ship a bar centred on a constant that no longer exists
  for six commits, and would orphan the contract test the whole time. The two are one change to
  one fact. `--chart-chrome` is published from `draw()` through a `publishedChrome` guard so the
  write happens once per change rather than once per frame, and `chart.css` keeps `136px` as the
  var's fallback because it is what applies before the first draw.
- **The golden gate is closed HERE, at G4, not at G10.** The plan schedules the fixture
  regeneration last and accepts a red gate across G4 to G9. That was written when `debugState()`
  was expected to keep changing; it is not, because `yLabels` reached its final form the moment
  G4 pointed it at `priceRows`, and `rowStep`/`tickSize`/`bands` are all already on the method.
  A six-commit red window would mean six commits during which a NEW failure in the golden gate
  is indistinguishable from the expected one, which is the thing a gate exists to prevent. So
  G10's generator step moved forward: `gen-golden-fixture.mjs` now derives its own ladder and
  the fixture is regenerated (7 labels to 37). **The generator's ladder is hand-written and
  deliberately NOT imported from `axes.ts`**, with a comment saying why: an independent
  implementation is what makes the fixture evidence rather than a restatement of the code it
  checks. G10 keeps its other three steps.

- **G5 is red-first after all, against the work item's "red before green: NO".** The item
  calls G5 layout and colour, which `AGENTS.md` exempts, and that was true of the loop as the
  plan imagined it. It is not true of what GD13 turned out to require: "every fourth row in
  absolute price space" is a PREDICATE with a return value, not a look, and it has a real
  float trap in it. So `isMajorRow` is a pure function in `axes.ts`, tested red first, and the
  drawing that consumes it stays exempt. The rest of the loop got draw-level tests anyway,
  because the label set is observable and it was WRONG: G4 moved `debugState().yLabels` to the
  ladder and left the pixels on the sixths, so the debug channel and the canvas disagreed 7
  against 43 for one commit and nothing would have said so.
- **The row step is now one method, `yStep`, and that closes a mutation the tests could not
  reach.** `draw()` and `debugState()` each computed it, and a mutant that measured the whole
  pane instead of the plot survived in the draw copy: at the test's range both heights give
  0.5, and no assertion compares the two computations. The honest fix is not another test but
  removing the second copy, after which the same mutation is a single site already pinned by
  G3's `stepFor(0.25, 5.5)` case. The failure it prevents is the invisible kind: the golden
  gate reads the debug channel and the trader reads the pixels.
- **Two G5 mutants needed tests the work item did not list**, and both were places where the
  narrow arm cannot see the defect. Inverting the major and minor colours survived, because
  the emphasis test asserted only that the two fills DIFFER, on the reasoning that naming a
  token pins a look; the fix is to assert the DIRECTION instead, that the major's grey is the
  lighter, which is what GD13 actually decides. Leaving the crosshair price chip at the plot's
  right edge survived because `axisX0 === plotW` whenever the profile is collapsed, so the old
  and new placements are the same pixel on the narrow arm; it takes a composed profile at 1384
  to separate them by the profile's 105, and there the old chip lands on top of the profile.
- **The axis colours are `C.mid` for majors and `C.low` for minors.** Plan section 8 leaves
  which token each band uses open, as a look to check on screen. `C.low` is what the axis has
  always used and stays the recessive one. The emphasised one is `C.mid` rather than `C.ink`
  because full ink at 9.5px reads as foreground, and the axis is a reference the eye should
  pass over. Reversible in one line, and the test pins the direction rather than the token.
- **G5b is delivered as one move rather than the plan's two, and it carries G9 and G10 step
  3 with it.** The plan puts the canvas chip at `:650` and retires the DOM one at `:718-728`,
  four commits apart, which would have the product printing the last price twice in two
  different places for the whole of G6 to G8. Nothing depends on the order, and the second
  half is deletion, so there is no reason to ship the doubled state at all.
- **F1 is fixed by drawing into the reserved column, NOT by closing the wide arm.** The
  review offered both. Closing the arm would revert G1's whole point, break every wide-arm
  test including G5b's chip case, and ship the layout the plan's section 3.1 rules against;
  the column was reserved on purpose and the defect is that nothing drew into it. This is a
  coding decision, so it is taken here. What it does mean is that VP/DP V7's rect handover
  has arrived early: `drawProfileBand` now reads its right edge off `bands()`, which is the
  point at which `PROFILE_W` and `BAND_W` were scheduled to stop being two copies. They are
  still two copies, and `bands.test.ts` still pins them equal.
- **The wide arm also requires the key-levels master, not just a composed profile.** The
  review found `layout()` reserving 105px whenever `levels.vpBand` was non-null, including
  with `ov.kl` false, which is the switch that stops the profile being drawn at all. A
  reserved column for something the user has turned off is a 105px hole. The arm now needs
  both, which is the same pair `drawProfileBand` itself tests.

- **The plan's size formatter is three tiers, not the two it specified, and the plan is
  corrected at `:676`.** Its rule was "the integer below 1000 and one decimal with a `k`
  suffix at or above it", and its constraint was "at most four characters", which is the
  24 px field derived from the ruled 90. Those two disagree from 10,000 up: `10.0k` is
  five characters and `99.5k`, which the same paragraph lists as a test input, is five as
  well. The constraint is what the geometry gives, so the rule is what gives way: the
  decimal drops once the thousands reach double figures. The cut is at 9,950 and not
  10,000 because 9.999 rounds up to 10.0, which would emit the five-character form for
  the last fifty lots below the boundary.
- **There is no ceiling clamp on the bar length, and the `Math.min` that was there is
  deleted.** The maximum is drawn from the same list the bar is measured against, so the
  quotient cannot exceed one and the clamp is unreachable. The mutation round proved it:
  removing it changed no test, which is the definition of an equivalent mutant, and §2
  forbids error handling for impossible scenarios. `MAX_BAR` still bounds every bar; it
  does so as arithmetic rather than as a guard, and the spec still asserts the bound.
- **`lastPx` is a new `DrawContext` field rather than `vb[vb.length - 1].close`.** The
  colour split is against the newest close in the buffer, and once the view is scrolled
  back the last VISIBLE bar is a different price. No test could tell the two apart until
  one was written to, because every other case sits at the live edge where they are the
  same number; the mutation round is what surfaced it.

- **G7 touches four sites, not the three the plan lists, and the extra three follow from
  the first by necessity.** Deleting the `pushGutter` call leaves `CobLevel.d` with no
  reader; the field is required, so the producer in `cob.ts` cannot drop it on its own and
  the interface field goes too. That in turn leaves `cob` as a `LevelClass` with no
  producer anywhere, and since `.lvl.cob` is deleted in the same change, a member left
  behind would be a chip class that renders with no border colour. The fourth is
  `scripts/gen-golden-fixture.mjs`, which carries its own copy of the gutter walk: without
  it the regenerated fixture would still expect two `cob` chips and the golden gate would
  fail on the correct code.
- **The three `restingBand.ts` orphans G6 left are unexported here rather than carried.**
  `RIGHT_INSET`, `TEXT_GAP` and `RestingBar` are exported with no importer, which is what
  `npm run knip` reports and what the G7 work item asks to check. They are orphans of my
  own change, so §3 makes them mine to remove. Unexported rather than consumed by the
  spec: the spec asserts the 4 px inset as a literal, and importing the constant instead
  would make a change to its value move the assertion with it.

- **G8's two central claims are unobservable in jsdom, so a Playwright harness was
  written rather than skipping them.** GD7 moves the class colour from a border onto the
  text and has the dash inherit it through `currentColor`, and section 5.3 argues the
  110px width by admission "arithmetic from the stylesheet, not a browser measurement".
  jsdom applies no stylesheet, so both are invisible to the suite: all a unit assertion
  can prove is that the class lands on the chip and the markup has the right shape.
  `scripts/headless-g8.mjs` boots the same `/dev/golden` route the golden gate uses and
  measures the computed colours, the dash width, the band width and each chip's bounds,
  at the default text step and at `xl`.
- **The price line STAYS on the chip, against the layout study's own chips, and the plan
  is corrected at §5.3.** The study drops the price because its labels sit on row centres
  by construction, so the row itself names the price. A production level almost never
  lands on a row. With the band 274px from the plot and a 9px dash that reaches nothing,
  a chip carrying only a descriptor would give the reader nothing to tie it to a price at
  all. This is a coding decision on a chip whose content the plan already rules, so it is
  taken here and recorded in the plan rather than asked.
- **Section 5.3's width premise is FALSE, measured, and the design call it opens is the
  operator's.** The plan sizes the 110px band against "SESSION LOW at 11 characters".
  Production concatenates merge annotations onto the descriptor at `keyLevels.ts:184` and
  `:192`, so `POC · CONFLUENCE +RESTING · BLK` is 31 characters and shows about 57% at
  the default text step and 42% at `xl`; `VAH · VALUE EDGE` shows 82% at `xl`. G8 ships
  as ruled, because the ellipsis is the plan's own instruction and how much of a
  descriptor a trader should see is text a human reads rather than a coding decision. The
  harness REPORTS the shortfall rather than asserting on it, so the number stays visible
  without failing a gate on ruled behaviour. Three ways out are named in the plan; see
  OPEN.

- **The fixture's band table is written as CONSTANTS, which is the opposite call to the
  ladder sitting above it in the same file.** F5 found that ladder to be a verbatim
  re-typing of `rowStep`, so it cross-checks the wiring and not the formula. The
  boundaries do not have that problem and should not inherit it: the golden route's width
  is fixed, so the ruled positions are fixed numbers, and writing them out is a statement
  of plan section 3.1's table rather than a restatement of how `bands.ts` reaches it. The
  premise that makes the literal table right, no composed profile so the narrow arm, is
  held by a guard in the generator that throws rather than by a comment.
- **The headless leg gets the same two assertions and is the stronger of the two.** The
  unit gate hands `makeEngine` its canvas width, so all it can prove is that `bands()` was
  called with 1384; only the browser can say the golden route's own layout produces that
  frame. The plan's risk 3 is the same point from the other side, that a green unit test
  with a red probe means the engine and the browser have diverged.

- **G13's field is a PER-LINE marker, `LevelLine.va`, not the triple of prices the work
  item also reads as.** Both readings were open and they do not behave the same. A triple
  makes the renderer compare `l.px` against three numbers, which is float equality
  standing in for identity; the prior-day trio is pushed from the same `vp` source, so a
  session whose POC equals its prior day's would dash a level section 7.3 does not cover.
  The marker is also the pattern the item's own sentence names, since `heat` is a
  per-draft post-assignment. Coding decision, taken here and recorded in the plan at G13
  step 1. The guard on the post-assignment is not decoration: `pushValid` drops a
  non-finite price, so an unguarded write to the last draft marks the line before it, and
  that case is one of the three tests.
- **POC's 0.95 stroke ships with G13 even though the work item lists only two changes.**
  It is ruled in section 7.3, the same section the dash comes from, and it is one token on
  a line the item already changes. Leaving it would have shipped a plan whose text says
  0.95 against code that says 0.55. The per-line `alpha` still wins, so a liquidity zone
  keeps its resting-size brightness; the mutant that drops the `??` dies.
- **The plan's unverified point about `setLineDash` is measured and the answer is no.**
  All four occurrences in `overlays/draw.test.ts` are `setLineDash() {}` stubs, so no
  existing assertion had to move. Two real recorders do exist in `ChartEngine.test.ts`, at
  `:1254` and `:1566`, and neither draws a level carrying `va`. Struck through in the
  plan's unverified list rather than deleted.
- **G14's `trace-to-request` pass found nothing to build and three sentences to correct,
  all three falsified by this work rather than wrong when written** (`8f372d9`). Every hunk
  from `2d588eb` to HEAD traces to a line of plan section 1 or to a finding of the G1-G4
  review; every distinct thing section 1 asks for is in the diff or is ruled out of it by
  the G12 deletion. The corrections: `chart.css`'s header still said the 128px gutter div
  and `gut=136` must not be reconciled, and they are reconciled now at 110 on both sides;
  `ChartEngine.ts:1115` still pointed the current-price line at the `#lastpx` gutter chip
  G5b deleted; and section 1 closed with "no change to any overlay's data", which its own
  substance changes contradict, since removing the RESTING chip requires deleting
  `CobLevel.d` and dashing the value area requires `LevelLine.va`.
- **Two findings are reported and deliberately not acted on, both judgement calls.** The
  resting band right-aligns its printed size in a FIXED 24px field rather than tracking
  each bar's own left edge, which is one honest reading of section 1's "printed
  immediately to the left of the bar" and not the other; G6's derived table
  (`| size 24 | gap 4 | bar 58 | inset 4 |`) rules the fixed column, it is the more
  specific text, and a tracking number would jitter every frame because the scale is
  relative to what is in view. And `priceRows` guards `!(step > 0)`, which no caller can
  reach, since `rowStep` returns a finite positive candidate on every path; it is three
  lines standing between an exported pure function and an infinite loop, so it stays.
- **OVERRULED on the first of those two, 2026-08-17: the per-bar anchor is section 1's
  reading and it ships** (`6ec1194` red, `7e257ce` green). The argument above is not wrong
  about G6's table being more specific; it is wrong about which document decides, because
  section 1 is the request and G6's table is this plan's derivation from it. The jitter
  objection also overstates: the scale changes only when the visible maximum changes, which
  is the same event that already moves every bar's length. The 24 px field survives as what
  the geometry RESERVES, and the spec asserts the full-length bar's anchor still lands at
  `restX0 + TEXT_W`, so the 24 + 4 + 58 + 4 = 90 derivation stays pinned. **The lesson is
  the trace pass's own: a compact spatial phrase admits more than one honest reading, and
  the one that reviews clean is not automatically the one that was asked for.** The second
  finding, the `priceRows` guard, is confirmed by the operator and stays.
- **The label descriptors are shortened at the source, the first of §5.3's three ways out**
  (`de3488b`, operator-delegated). The other two both move ruled geometry for a worst case
  that still would not fit: widening the band moves GD1 and every boundary downstream, and
  giving the descriptor both rows costs the price line this plan already argued is
  load-bearing. `VAH · VALUE EDGE` becomes `VAH`, which drops the mockup's teaching text
  and makes the value-area trio symmetric with POC and VAL; ` +RESTING · BLK` becomes
  ` +RESTING`, which said "a resting block" twice. Every honest marker stays, because
  ` · APPROX`, ` · PARTIAL` and ` · NAKED` each report a fact the shorter label cannot.
  The golden fixture and its generator keep the old strings deliberately: those chips are
  the mockup's verbatim and are injected pre-composed, so the golden gate pins the renderer
  against the mockup rather than against this copy, and regenerating confirms no diff.
- **The shortening's effect is MEASURED, and the measurement corrected the first thing
  written about it.** `headless-g8.mjs` gained a pass that writes each production-composable
  string into a real chip's descriptor and reads `scrollWidth` against `clientWidth` at both
  text steps, because the route's own chips are the mockup's and measuring them measures the
  mockup. Eleven strings now fit uncut at both steps and are asserted, including
  `POC +RESTING`, `PDH · NAKED` and `86% · 234`. Two still truncate and are reported:
  `POC · APPROX +RESTING` at 109px against the 90px field at `m` and 148px at `xl`, and
  `POC · APPROX +RESTING · NAKED` at 148px and 200px. The plan note first claimed only the
  three-annotation stack still ran over, which is one annotation optimistic; both the note
  and this entry are written from the probe's output. That is the §5.3 failure repeating in
  miniature, arithmetic from the stylesheet standing in for a browser, and it is why the
  probe now carries the case rather than the prose.
- **The wide arm is deliberately live before VP/DP V7** (operator-delegated). Opening it is
  G1's whole point, plan §3.1 rules the wide-arm layout, and F1 made `drawProfileBand`
  correct wherever it is reached. What is left is a look rather than a breakpoint: the band
  draws at `INLINE_ALPHA = 0.6` on both arms, and its own comment says the gutter form
  wants full alpha. That is V7's, and it is written into the VP/DP plan's Phase B note.
- **The structural descriptor names are abbreviations because the field is 90px, and the
  abbreviations chosen are the ones the desk already says out loud.** Operator ruling
  2026-08-17, taken on the recommendation. `HOD`/`LOD` for the live session's extremes and
  `WKH`/`WKL` for the last-5 window, matching the register `PDH`/`PDL` had already set in
  the same list. The half measure `WK HIGH` was measured and rejected: `WK HIGH · NAKED`
  fits at `m` and wants 106px at `xl`, so it leaves the overflow exactly where it was worst.
  Widening the band was rejected because it moves GD1 for a maximal stack that still would
  not fit. One case survives and is accepted rather than fixed: `PD POC · NAKED` wants 98px
  at `xl`, 92% shown, and the only remedy left is compressing the prior-day prefix for 8px
  on one level at one text step.
- **`historyLevels.ts` keeps `S-HIGH` and `S-LOW`; the two registers differing is correct.**
  Those segments are one PRIOR session's extremes drawn across it, so "of day" would be
  false of them, and they carry no gutter chip at all: the engine draws them as in-plot
  mini-labels when a segment is wide enough, which is a different surface with a different
  width budget. The two layers already differed before the rename, `SESSION HIGH` against
  `S-HIGH`, so this changes the shape of a divergence rather than creating one.
- **No em-dash sweep. Forward-only.** Operator ruling 2026-08-17, taken on the
  recommendation, on the precedent the operator set for the STE retirement on 2026-08-09:
  the retirement is forward-only and nothing already written is a work list. `cd08b7b`
  removed the seven in the three files this chain created; the roughly 50 legacy `describe`
  titles in `ChartEngine.test.ts` and `keyLevels.test.ts` that use one as a separator stay. The
  reason is not effort. A partial retroactive sweep is worse than none, because a file where
  six of fifty separators were corrected reads as though the convention were deliberate in
  both directions, and nothing afterwards can tell a corrected line from an original one.
  Forward-only is also the only version that is verifiable on a diff.

**OPEN:**

- Nothing. Both operator items are closed above, and the Phase B inbound debt is
  enumerated in `docs/vp-dp-sprint-plan.md`'s Phase B opening rather than carried here,
  because that plan owns the profile band and the label column's contents.

---

## Item ledger

| Item | State | Commit | Note |
|---|---|---|---|
| G1 Band geometry module | DONE | `b63ec5c` red, green below | 12/12 mutants killed |
| G2 Tick-legal price ladder | DONE | `ae986a3` red, green below | 14/15; the survivor is equivalent |
| G3 Plumb the tick size | DONE | `c074bc5` red, green below | 9/9 mutants killed |
| G4 Band-driven pane geometry | DONE | `31e2924` red, green below | 12/12; carries G11 |
| G5a Price-axis band | DONE | `50bc2da` red, `0678a93` green | 12/12 mutants killed |
| G5b Last-price chip | DONE | `2a441bd` red, `f2b2df1` green | 9/9; carries G9 and G10 step 3 |
| G1-G4 phase review | DONE | `5113673` report, `6449214` red, `11208b0` green | NEEDS-FIXES; all 7 fixed, 13/13 |
| G6 Resting-size band | DONE | `a2e6d53` red, `321b615` green | 17/17; corrects plan `:676` |
| G7 Remove the RESTING chips | DONE | `67033f5` red, `a854912` green | 2/2; four sites, not three |
| G8 Label band restyle | DONE | `d5ac24b` | new `headless:g8`; opens one operator item |
| G9 Retire the DOM last-price chip | folded | into G5b | `#lastpx` exists nowhere |
| G10 Regenerate the golden fixture | DONE | with G4 and G5b, step 4 `2b7e7cd` | 5/5 mutants killed |
| G11 Re-centre the control row | DONE | with G4 | folded in; see DECIDED |
| G12 | DELETED | - | tombstone; `profileBand.ts` is the VP/DP sprint's |
| G13 Dash VAH, POC and VAL | DONE | `333022e` red, `d128db5` green | 9/9; a per-line marker, not a price triple |
| G14 Full-gate close | DONE | `8f372d9` | every gate run; `trace-to-request` clean, 3 sentences corrected |
| G15 The trace pass's misread | DONE | `6ec1194` red, `7e257ce` green | 3/3, one of them a survivor first |
| G16 Shorten the descriptors | DONE | `de3488b` | operator item 1; copy change, red-first exempt |

## Baseline

The frontend suite was green at 1409 passing across 132 files immediately before this work started,
measured at the close of VP/DP Phase A (`2d588eb`). That is the number a red suite is compared
against, per the plan's risk 1 and the STOP condition in `AGENTS.md`. The plan's own recorded
baseline of "5,185 passing and 27 skipped" is the PYTHON suite's number and does not apply to
`npm run test`.

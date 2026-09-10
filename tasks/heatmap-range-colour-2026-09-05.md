# Heatmap: vertical range and colour scaling

STATUS: **THE COLOUR HALF IS COMPLETE, COUNCILLED, FIXED AND MERGED. O9 IS
        RULED, SO THE RANGE HALF IS UNBLOCKED AND MEASURED, AND STILL NOT
        BUILT.** W1, W2, W4 and W3 are in, red before green throughout,
        councilled by two models, and every confirmed finding is fixed on
        `heatmap-w1`. Seventeen mutants applied, seventeen killed, each proved
        to have applied. The package is closed per B5 as **D511** and the
        council close as **D512**. **W5, the band width, is the range half the
        operator actually asked for. The collision with D426 is settled: the
        operator ruled O9 as I recommended and amended it, so NQ widens
        alongside GC, ES stays at 1024 rows and is not exempt in principle.
        D514.** The week's frames are measured, the widths follow from that
        measurement, and the reopen snapshot is the confirming instrument.
        **W5 IS COMPLETE: five commits, red before green throughout, and the
        B6.5 mutation pass run, on `main`.** The producer emits 2,048 rows on GC
        and NQ, the client re-bases every arriving column into one 2,048-row
        band, and ES is unchanged. Six mutants applied, five killed on the spot
        and the sixth killed by an arm written for it. **THE COUNCIL HAS
        REPORTED, ADJUDICATION IS COMPLETE, AND THE PACKAGE IS CLOSED AS D521:
        seven raw findings, six confirmed and all six fixed, one resolved as
        not a defect.** Both legs independently found two of them, which is the
        strongest signal the council produced. Twelve mutants across the six
        fixes, twelve killed, and every gate re-run on the final tree at
        `99f9d2e2`, the headless GPU pixel gate among them, which closes the
        second of Codex's two caveats. **AND IT IS DEPLOYED**, as
        `a9698f44-dirty` at 2026-09-07 06:28:59Z, on an operator instruction
        that overruled a recommendation of mine to hold until Tuesday. D527.
        **THE RESEED CAPTURE WORKS: three snapshot images on demand, 61 seconds,
        D524.** Both of D523's open premises are closed favourably and the
        measurement no longer waits on a weekly open. **NQ's width is still not
        chosen, and the reason is now a finding rather than a shortfall.** A band
        is a count of ticks, so at 4,096 rows ES reaches +/-6.64% of mid, GC
        +/-4.60% and NQ **+/-1.73%**: NQ sees 3.8x less of the price axis than ES
        at the same width, which accounts for its coverage gap without any claim
        about its liquidity. That is arithmetic, so the holiday sample does not
        weaken it, and it is direct support for the per-product width at B6.2.
        ✅ **W10 IS RUN and NQ's width is CHOSEN: it stays at 2048, D546.** The
        RTH capture went on Wednesday 2026-09-09 rather than the Tuesday, and it
        confirmed the holiday reading rather than overturning it. The answer is
        negative because the CLIENT binds, not because the book does: `BAND_ROWS`
        is one client-wide stride, so NQ at 4096 zeroes `DRIFT_BUDGET` and
        `ring.write` refuses the column outright. GC and ES are unchanged too.
        🔀 **D546's ONE OPEN QUESTION IS NOW ANSWERED AND IT REOPENS THE WIDTH:
        the operator's device answers `MAX_TEXTURE_SIZE` 16384, not the 8192
        this file and D426/D514 had all been quoting. D549.** The quoted figure
        was a decision row rather than a reading, and it was the whole of the
        device risk. Measured on the integrated Iris Xe that Chrome actually
        selects, not the discrete GPU also present, so it is the conservative
        number. **Two further measurements invert the cost argument.** A bigger
        texture re-derives LESS often, because `DRIFT_BUDGET = TEX_ROWS -
        BAND_ROWS` doubles with it: NQ falls from 1.14 rebuilds a day to 0.38 to
        0.00, and the MB/day falls with it even though each rebuild doubles in
        size. And zoom-out smoothness is not the texture's job at all: display
        binning in `priceBins.ts` already ships, already merges up to 64 ticks a
        drawn row, and is aligned on absolute tick index so a pan or a re-derive
        never re-cuts the bins. **So range and smoothness do not trade against
        each other, and the recommendation is `TEX_ROWS` 8192 with `BAND_ROWS`
        4096, with 16384 rejected on headroom rather than on capability.**
        ⛔ **D549'S RUNG IS WITHDRAWN ON MY OWN MEASUREMENT, D553.** The residue
        run it was gated on came back and refuted the recommendation rather than
        confirming it: nothing in any product's book sits past 4,096 ticks, so
        the 8192/4096 rung buys reach nobody uses, at +98.3 MB and the last
        headroom the 16,384 ceiling has. **The lever that pays is the price per
        row, which is free in memory.** GC's mod-2 skew decomposes to a single
        level and its other eight residues split 21.1/21.2, so gold does not
        combine; NQ's mod-4 concentration is uniform at 58.8 against 12.8/15.0/
        13.3, so NQ does. Relative row height agrees from unrelated reasoning:
        ES 0.00324% of mid per tick, GC 0.00225%, NQ 0.00084%. **The operator
        went with the four-step recommendation, D553.** ✅ **STEP 1 IS BUILT:
        ES emits 2,048 rows.** Producer-only, no client change, no memory:
        `widenColumn` returns a column already at `BAND_ROWS` unchanged, so an
        ES frame takes the pass-through branch GC and NQ already take. Coverage
        97.9% to 100%. ✅ **STEP 2 IS SPECIFIED AND UNBUILT:
        `tasks/heatmap-price-per-row-2026-09-10.md`, D557.** A per-product
        `price_per_row` distinct from `tick_size`, riding in the BKH2 header's
        free `reserved0` bytes at no wire cost and no migration, measured 40
        bytes both ways. The client ships ahead of the producer, and the reason
        is stricter than step 1's: a quantum change at unchanged width is
        refused by nothing, so an old client draws 2,048 ticks of price where
        8,192 are meant and renders a believable wrong picture. ⛔ **Step 3,
        GC's quantum, returns to the operator after 1 and 2 are live.
        `TEX_ROWS` stays 4,096. NOTHING IS DEPLOYED.**
LAST UPDATED: 2026-09-10, D549's rung withdrawn by **D553**, W6 step 1 built,
red before green, with the global-widening mutant killed by the arm written for
it, and W6 step 2 specified as **D557** in its own file. The deploy is COMPLETE and verified, D527; the reseed capture ran on a
holiday control, D524, and again on a live RTH book. The W10 row in
`tasks/post-deploy-measurements-2026-09-01.md` carries the coverage tables, the
production `dropped` corroboration and the three rejected recovery paths; D549
carries the device probe, the allocation test at all three rungs and the
re-derive replay with its pre-09-07 control; **§B6.8 carries the residue
measurement that withdrew it, with its control and its reproducer.** Probe
scripts and the mid series are archived under
`docs/heatmap-snapshot-2026-09-09-rth/`.
DONE:
  - Located both mechanisms and measured them against production. `2c0de33e`.
  - Ledger entry 1.23 written to `docs/market-dynamics-ledger.md`. `08b0afd0`.
  - Measured `scale_ref` drift. Part A section 4. 2.2x to 2.7x across hourly medians.
  - Measured the operator's reference images against our own data. Part A section 7.
  - Adversarial review on Fable 5.1 at xhigh, complete. `docs/heatmap-plan-review.md`.
    Verdict Rewrite. 27 raw findings, 19 confirmed (3 blocker, 10 major, 6 minor),
    8 refuted. Dispatched at `87059f3a`, read the tree at `09cd0bd7`. `9f70bfff`.
  - Palette measurement, and the seven-stop values verified against the replacement
    invariant. Part A section 8. `eae53b02`.
  - This document rewritten as an implementation spec. Part B is the deliverable.
    `c96011b9`.
  - The review report tracked, so the gate survives a compaction. `9f31f883`.
  - The prose gate cleared over every line this work added. `6551a607`.
  - Premise check before dispatch: `git log 09cd0bd7..HEAD` over
    `frontend/src/features/heatmap`, `frontend/scripts` and
    `frontend/src/store/heatmapSettings.ts` returns **0 commits**, so every line
    number and quoted file body in Part B still holds at the dispatch commit.
  - Worktree `bs-heatmap-w1` created on branch `heatmap-w1` at `6551a607`,
    `npm ci` clean, and the B0.7 baseline reproduced there: `npx tsc -b` exit 0,
    and vitest **30 files, 358 tests, all passing**, which is the figure B0.7
    predicted. A different figure would have been a B0.5 STOP.
  - **W1 COMPLETE AND ACCEPTED.** Red `b5c5454b`, green `8e0926cf`, report
    `31926ad8`, on branch `heatmap-w1`. Subjects exactly as B1.8 specifies, and
    the tree is clean. Verified by me rather than taken from the report:
    - the red commit touches **no production file**, only
      `headless-heatmap.mjs`, `HeatmapPopover.test.tsx`, `palettes.test.ts` and
      the report, so the red state is real and is in git history
    - all four palettes match B1.3 digit for digit, and the shader is
      `uRamp[7]`, `s = t * 6.0`, `min(floor(s), 5.0)`
    - **I re-ran all four gates on the final tree**, which the report itself
      flags as not re-run after the mutation reverts: `tsc` exit 0, vitest
      **30 files / 360 tests**, `check:no-legacy-client` clean, and
      `headless:heatmap` **GATE OK, exit 0, zero console errors**, phase 9
      drawing stop 3 `[51,191,158]` and stop 6 `[235,41,26]` across all 2,504 px
    - four mutants, all killed. The one whose failure text can be checked
      independently is corroborated: `scratchpad/ramps7.py` puts thermal's a\*
      tail at 31.0 then 70.1, and the killed swap reported
      "expected 30.98 to be greater than 70.05"
    - the distinctness clause's substance is independent of the agent: my own
      CIE76 run gives thermal 25.0, inferno 21.6, viridis 21.7, grey 13.4,
      all clear of the `>= 10` assertion
    - **one declared deviation, accepted**: a real bug in the test helper
      `deltaE76` (`a1 - b1` for `a1 - a2`, which `tsc` caught on the unused
      binding) was fixed inside the green commit rather than in its own. It
      does not touch the three red failures, which were the two length pins and
      the missing swatch. W2's brief now tells the implementer to give such a
      fix its own commit.
  - Worktree branch merged up to the amended plan at `dcd07d6e`, so W2 and W4
    read the corrected B3 rather than the version W1 was dispatched against.
  - **Max-effort re-examination of the W2/W4/W3 design, complete.** Six findings,
    all in W4, all applied to Part B in this commit. Two of my own suspicions were
    refuted by reading the code: `clear()` was already covered at B3.6, and
    `ColumnRing` really does hold `scaleRefs`, `slotIdx` and `capacity`, so B3.5's
    accessor is buildable exactly as written.
  - **W2 RED LANDED AND ACCEPTED**, background task `bcmqr1abe`, exit 0. Red
    `16c0b5e0`, with `f83461c3`, `7628d8a4` and `38e03cca` carrying the report.
    It touches **no production file**, so the red state is real and in history.
    Verified by me: `tsc -b` fails with exactly one TS2305 on the missing `heatT`
    export, 14 vitest arms fail across the three touched files, and the gate fails
    one assertion with phases 1 to 9 still green.
  - **It then STOPPED before green, correctly, on a defect in this brief.** B2.2's
    "exhaustive" file list omitted the two test files that observe the style
    object, and B2.4 claimed the five shipped filter arms "keep passing unchanged",
    which is true of the arithmetic and false of the type. Both claims verified
    from outside the agent: the six `setStyle` literals are at `engineBins.test.ts`
    `:246`, `:259`, `:275`, `:282`, `:304`, `:317`, and the three whole-object
    assertions at `chart/useChartHeatmap.test.tsx` `:1061`, `:1085`, `:1136`. The
    agent's report dropped the `chart/` segment from that second path; its line
    numbers were exact. Fixed in this commit: B2.2 gains both files, B2.4 carries
    the correction, and new section **B2.4a** is the whole of the change.
  - **W2 GREEN LANDED AND ACCEPTED**, background task `b3fa5nnbb`, green
    `289335ea`, with `753d6dfe`, `fd32bd19` and `c07ad452` carrying the report.
    Verified by me rather than taken from the report: all four gates re-run on the
    final tree (`tsc -b` exit 0, vitest **30 files / 374 tests**,
    `headless:heatmap` **GATE OK exit 0** with every phase 10 arm green,
    `check:no-legacy-client` clean), then the whole green diff read for every
    production file, and all six uniform-plumbing links plus the version-2
    migration confirmed by reading the code rather than by the report's word.
  - **That reading found a defect in B2.5 that no gate could see, and it is fixed.**
    B2.4 defines `heatT` clamping AFTER the exposure gain; B2.5's target shader
    clamped the raw share BEFORE it, and the implementer built exactly what was
    written, so the error is mine. The two halves agree at every input at or below
    the reference and part by 0.05 to 0.5 in `t` above it: at size 2000 against a
    `scale_ref` of 1000 at exposure 0.5, `heatT` gives 1.0 and the shader gave 0.5,
    which is the top stop against stop 3. Not a corner case, because `scale_ref` is
    a p99 and the levels above it are the largest resting orders. Red `4d64c46f`
    (gate arm, failed `0 of 2504px`), green `59a34cd9`, acceptance `1e6a40e2`.
    Three mutants. Two killed; the third is equivalent by construction and kept.
    Recorded
    as **D509**; **B2.5 and B3.7 both corrected in the plan**.
  - **A third defect in this brief, found by reading B3 before dispatching it rather
    than by the run.** B3.4 calls its file list exhaustive and omitted
    `frontend/scripts/heatFixture.mjs`, which B3.9 provably needs: `frameBytesFor`
    writes the module constant `SCALE_REF` into header offset 26, so every frame the
    gate packs carries the same reference and phase 11 step 1 cannot be written at
    all without varying it. Same class as the omission that stopped W2. B3.4 gains
    the file and B3.9 now carries the exact signature, the parameter position, and
    the instruction not to touch `SCALE_REF` itself, which phases 9 and 10 are
    calibrated against.
  - **A fourth, found the same way and worse than the third: W4's gate arm for the
    fallback had no way in, and the fallback is the rollback B5 promises.** B3.3
    recomputes on the first `ingest()` when no value is held, so after any column
    has arrived there is no ordinary sequence that draws with `uRingRef` at 0, and
    step 3 said only "force `uRingRef` to 0". B3.6 now specifies a `ringRefEnabled`
    field with a `setRingRefEnabled` setter, `draw` uploads through it, B3.9 step 3
    calls it on the probe and then restores it, B3.4 gains `HeatmapDevPage.tsx`,
    and B3.10 gains the mutant that deletes the guard. The rollback stops being a
    sentence in the plan and becomes a switch with an arm on it.
  - **W4 RED LANDED AND ACCEPTED**, background task `b1vcz05la`, exit 0. Red
    `319403af`, with `439b207f` carrying the report. It touches **exactly** the four
    files B3.4 scopes to the red half and **no production file**, so the red state
    is real and is in git history. Verified by me rather than taken from the report,
    on all three instruments:
    - `npx tsc -b` fails with exactly three TS2339 on the missing
      `collectScaleRefs`, at `ring.test.ts` `:226`, `:238` and `:251`
    - scoped vitest is **2 files failed / 29 passed, 6 tests failed / 378 passed**,
      and the two failed files are the two the red commit touches
    - `headless:heatmap` runs to completion with **phases 1 to 10 green and zero
      console errors**, and fails exactly the two phase 11 arms it should: `1252 of
      2504px differ from the first`, and `no ring switch in this build`
    - the run declared one deviation from B3.9 and was right to. The converse arm
      B3.9 asks for is unreachable on the fixture B3.9 specifies, and it said so
      rather than writing a vacuous arm.
  - **A fifth defect in this brief, found by reading the arms the run wrote against
    the design they are supposed to pin.** B3.9's fixture is 32 columns at 20 with 8
    at 109, whose median equals its **minimum**, so the arithmetic **mean** of the
    same columns, 37.8, still shows the level at the filter level B3.9 implied. A
    mean denominator therefore passed every arm, while abandoning the whole of
    B3.2's reason for choosing a median: that a minority of columns must not move
    the denominator. Fixed in `671b8bbb`, a second red commit touching only the test
    file: the spike arm's level moves from 20 to **35**, between the median share of
    50% and the mean share of 26.5%, with the column's own share still 9.2% so the
    arm fails red for its original reason. B3.10 gains the mutant. The gate cannot
    substitute, because phase 11 asserts one colour across two runs and any single
    denominator satisfies that.
  - **B3.6, B3.7 and B3.8 corrected before the green dispatch**, all found by
    reading the code rather than the brief: four line anchors had drifted by W2's
    own additions (`oldestDrawable` `:770-775` to `:780-785`, the `ingest` loop
    `:389` to `:397`, the `disposed` return `:350-352` to `:358-360`, `clear`
    `:599-607` to `:607-615`), B3.7 showed only the GLSL half of a uniform that has
    **three** sites, and B3.8 named neither the line `sampleAt` changes at `:576`
    nor that `rawShare` is already imported at `:31`.
  - **W4 GREEN COMPLETE AND ACCEPTED.** Green `95f654b9`, reports `b0255994` and
    `a6ce6894`. Verified by me rather than taken from the report:
    - the commit touches exactly the four allowed production files, 84 insertions
      and 5 deletions, and `git show --name-only` matched against
      `test|gate|headless|fixture` returns nothing, so no test moved
    - I re-ran all four gates on the final tree: `tsc` exit 0, vitest **31 files
      / 384 tests**, `HEATMAP GATE OK` with zero console errors and all five new
      phase 11 arms green, `check:no-legacy-client` CLEAN
    - the transfer is untouched, which was the D509 trap: the shader still reads
      `float t = pow(clamp(raw * uExposure, 0.0, 1.0), uGamma);` with the clamp
      after the gain, and W4 changed only the denominator above it
    - the run declared one deviation, that the tip was `2cdf0f0b` rather than
      `671b8bbb`, and it is correct: that merge is docs and tasks only and
      `git log 671b8bbb..HEAD` over `frontend/` is empty
  - **A production defect found while accepting it, fixed red-first.** B3.8 states
    the invariant that `sampleAt` must divide by the same reference the picture
    does, then quotes a line that ignores the rollback switch, and the
    implementation transcribed the quote faithfully. So with the switch off,
    `draw` uploads zero and the shader falls back to the column's own reference
    while `sampleAt` keeps the ring median, and the hover readout names a level
    the rolled-back picture does not draw. **The plan defect is mine.** Red
    `7f3972e2`, a sixth arm asserting through `sampleAt` on the first arm's
    fixture; green `5c429e53`, one private `activeRingRef()` that both `draw` and
    `sampleAt` read, because holding the switch in two places is what let the two
    disagree.
  - **B3.10's mutation pass run in full, eight mutants. Six killed as predicted,
    two survived, and NEITHER survivor was a code defect.** Both were guards that
    could not see what they were named to catch, which is the same class B3.10
    and B4.4 were already corrected for.
    - **`heatT`'s clamp, `Math.max(ref, 1)` to bare `ref`: survived the whole
      suite.** B3.10 names the table's ref-0 row as the killer and that row is
      `[100, 0, 1, 1, 1]`, whose size saturates to 1 through either path, so the
      two implementations agree exactly there. `[0, 0, 1, 1, 0]` separates them:
      the clamp answers 0, a bare divide answers NaN. Fixed in `2401edf2`, and the
      mutant then fails on that row.
    - **The shader's clamp, `max(ref, 1.0)` to bare `ref`: survived, and its gate
      arm was vacuous.** The zero-reference arm never set a price window, so the
      engine painted nothing in the band it sampled and the row it read was
      ground; its assertion was that the row is not the top stop, which unpainted
      ground satisfies. It had therefore been passing while testing nothing. Fixed
      in `80257462`: it now sets the same band the ring arm sets, and asserts the
      colour rather than an inequality, since a fed size of 1 at exposure 0.5 over
      a zero reference is ramp(0.5), `[51,191,158]`. With the mutant applied the
      row reads `[235,41,26]` and the arm fails.
    - The six killed: the median index to a max, and the median to the arithmetic
      mean, both by the spike arm, which confirms the level-35 fix above does what
      it was written for; the hysteresis to `>= 0` by the 10%-move arm; the
      `slotIdx` generation check by the hole arm; the shader ternary by phase 11
      step 1; and the rollback switch by phase 11 step 3 **and** the new sixth
      vitest arm, which is stronger than B3.10 predicted because the fix put the
      switch behind one accessor.
    - Tree clean after every revert, and the full set re-run green at the end:
      `tsc` exit 0, vitest **31 files / 386 tests**, `HEATMAP GATE OK`,
      `check:no-legacy-client` CLEAN.
  - **W3 red accepted and committed. `52947b20`.** Five new assertions across the two
    instruments, two failing and three passing, which is the mixed red B4.4 asks for.
    Both files are pure insertions, `214 0` and `36 0` by `git diff --numstat`, so the
    zero on the deletion side is the proof that the six shipped filter arms were not
    touched. The in-band vitest arm fails with `expected undefined to be 200`; gate phase
    12's distance and collinearity assertions fail with C reading `[5,5,8]`, which is
    exactly ground, so the hard cut is painting the in-band level out. The three that pass
    are guards rather than misses: the below-band arm, the exact-threshold draw, and the
    four premise checks that stop the two failures being a blank pane.
    - ⚠️ **The dispatched run was KILLED by the host, low on memory, after writing both
      files and before running one gate, committing, or finishing its report.** So the
      code is the run's, unmodified, and the verification and the commit are mine. I ran
      all four gates against its edits and confirmed the red matches what I had predicted
      before dispatching, assertion for assertion. The report says which half is whose in
      its first section, because a report that quietly claims the whole job is worse than
      one that reports a kill.
    - **Why not re-dispatch fresh, which is the standing rule for a dead agent.** That
      rule exists because a resume replays a context that already failed. This was not a
      resume: the work was finished and in the tree, the host killed the process rather
      than the model losing the thread, and the alternative was to discard 250 correct
      lines and re-run a memory-hungry process on a host with 4.5 GB free. Verifying the
      red line by line was work I owed the task either way.
  - **W3 green accepted and committed. `06bbf47d`.** Two files, `11 5` and `3 0`, no
    test file and not the gate script, which `git status` confirmed were the only two
    modified paths. `FILTER_BAND = 0.15` sits beside `heatT` in `palettes.ts`; the
    shader's hard cut becomes a one-sided `smoothstep` whose UPPER edge is the
    threshold, mixing toward `uGround` rather than scaling `t`; `sampleAt`'s cut moves
    down to the smoothstep's lower edge. Gates: `tsc` exit 0, **388 tests** up from
    386, `HEATMAP GATE OK` with all five phase 12 assertions green, `check:no-legacy-client`
    CLEAN. The six shipped filter arms pass untouched, which is what B4.3's table
    predicts at 0.15.
    - Two details no test can see were checked by hand against B4.2 and B4.3, and both
      are right: `min(raw, 1.0)` is present rather than bare `raw`, and the band
      interpolates as `${FILTER_BAND.toFixed(2)}`, which is what stops GLSL ES 3.00
      reading a TS number as an int and failing to compile at runtime.
    - ⚠️ **The green run was killed by the host too, at the same point in the same
      way.** Two kills in a row is a fact about the host and not about the work: 4.6 GB
      free of 16, `vmmemWSL` holding 2.4. Handled as the red was, and `tasks/heatmap-w3-report.md`
      says which half is whose in both sections.
    - **One boundary the mirror does not reproduce, recorded rather than fixed.** At a
      share exactly on the lower edge the shader paints ground while `sampleAt` reports
      the level. The shader is float32 and `sampleAt` float64, so the two do not agree
      on where that edge is to better than about one part in 10^7, which puts a one-ULP
      operator change below the noise floor of what it would correct. It is in the
      council's scope rather than closed by me.
  - **B4.4's mutation pass run in full, four mutants, four kills, tree clean after every
    revert. `47472c90`.** Two findings the table did not predict.
    - **The `ramp(t * pass)` mutant is killed three times, and one killer is a phase W2
      wrote:** `a cell below the raw threshold stays ground under gamma 0.5` fails with
      `0 of 2504px are ground`, because `ramp(0)` is the bottom of the ramp and not
      ground, so a level below the band would still paint colour.
    - ⚠️ **I wrote that this was "the evidence that W3 unpinned nothing W2 and W4 had
      pinned", and that sentence is FALSE. It is corrected here rather than quietly,
      because the error is in the DIRECTION the pass was run, not in the result.** What
      the pass shows is that a **W3 mutant** is caught by a **W2 phase**. The question it
      does not ask is the reverse and it is the one that matters: after W3, does each
      **W4 mutant** still die on the arm that killed it before? The Fable council leg
      asked it and the answer is no for one of them. Confirmed by my own arithmetic, not
      taken from the report: `engineRingRef.test.ts:152-173` ingests 20 columns at
      `scale_ref` 20 then 40 at 22, so the shipped ring ref holds 20 while the
      always-adopt hysteresis mutant takes the median 22, and a size of 10 gives shares
      of **50%** and **45.45%**. At `percentStyle(48)` the pre-W3 cut was the bare
      threshold, which separates them; W3 moved the CPU cut to `48 - 48*0.15 = 40.8`,
      which both clear, so the arm now returns `bid 10` under the mutant as well and
      kills nothing. **A mutation pass is directional, and running it one way is not
      running it.**
    - **The edge-shift mutant is killed three times too**, where B4.4 predicted assertion
      1 alone. Assertion 1 is still the one that has to exist: it is the only one that
      fails on a mutant which moves the edges while KEEPING a fade, and the other two
      fire here only because moving both edges above the threshold hides C as well.
  - **Package closed per B5 and recorded as D511.** `b8333a02`, path-scoped, the number
    allocated immediately before the edit. It cites D507 for the five design calls and
    D509 for the transfer clamp rather than allocating a second number for a shipped
    decision, which is the D431 failure; what it adds is the B2.4a required-field call,
    the rollback defect and its shared accessor, the float-precision boundary, and the
    call to accept two host-killed runs.
  - **Full B0.7 set on the accepted branch:** `npx tsc -b` exit 0; `npx vitest run` over
    the WHOLE frontend rather than the heatmap subset, **194 files / 2,620 tests passed**;
    `npm run headless:heatmap` `HEATMAP GATE OK`, exit 0, zero console errors;
    `npm run check:no-legacy-client` CLEAN.
  - **BOTH COUNCIL LEGS LANDED AND ARE ADJUDICATED.** Reports at
    `docs/heatmap-council-fable-2026-09-06.md` and
    `docs/heatmap-council-codex-2026-09-06.md`, adjudication at
    `docs/heatmap-council-adjudication-2026-09-06.md`, all three tracked. Fable said
    *merge after fixes*, Codex said *REVISE*. Written before any fix was applied, per
    the gate-report rule. Eight findings survived as A1 to A8; the refuted ones and the
    two confirmed-but-not-changed are in the adjudication with the command that settled
    each. **Neither leg measured a pixel**, which is a property of the harness rather
    than of either model: the Codex leg ran `-s read-only` and the Fable leg reviewed by
    reading, so every claim about drawn output was mine to check.
  - **All eight fixes applied, red before green.** Red `66c3b61e` (A4, A6, A7, each
    failing for its own reason, no production file touched), green `224e49d1` (the three
    production fixes), guard repairs `7ebc7416` (A1, A2, A3, A5, A8 and the `heatT`
    docstring, no production change). A7's swatch dimensions are my call rather than a
    plan requirement, and they are the one line in the three the operator may want
    different.
  - **Seventeen mutants, seventeen killed, every one proved to have applied** by hashing
    the file before and after. The full W4 set was re-run rather than only the arm that
    failed, which is the whole point of A1: W3 widened what `sampleAt` reports, so every
    guard reading through it had to be re-measured. M16 and M17 are the two that prove
    A5 and A8 were real holes, each failing only its own new assertion. **M12 first
    reported NOT-APPLIED because the pattern spanned a CRLF line ending**; under a
    harness that did not hash, it would have read as a survivor. Table in the
    adjudication.
  - **Full B0.7 on the fixed branch:** `npx tsc -b` exit 0; heatmap vitest **31 files /
    395 tests** against a 30/358 baseline; `npm run headless:heatmap` exit 0 with **129
    ok assertions**; `check:no-legacy-client` CLEAN; whole-frontend vitest **194 files /
    2,627 tests**. One eslint error stands, `set-state-in-effect` at
    `useChartHeatmap.ts:121`, and it predates the package: that file has no commit in
    `6551a607..HEAD` and the error dates to `3e4f347d`, 2026-09-04. Left alone under §3.
  - **MERGED to main at `00445d98`**, `--no-ff`, 20 files and +2,650/-79. Recorded as
    **D512**, allocated immediately before the edit.
    - ⚠️ **The merge had to be made in a THROWAWAY WORKTREE and then fast-forwarded,
      because the other session holds nine STAGED files and the `ort` strategy verifies
      the whole index against HEAD rather than only the paths it touches.** It refused
      naming files the merge does not touch. `git stash` and `git reset` are both
      forbidden here for the obvious reason, so: `git worktree add --detach`, merge
      there, then `git merge --ff-only <sha>` in the primary tree, which uses checkout
      semantics and so only inspects the paths that actually differ. The nine staged
      files are still staged and untouched; `git status --porcelain` confirms it.
    - **Verified on the MERGED tree rather than assumed from the branch**, since a
      merge produces a tree neither parent had: `git diff --stat heatmap-w1 main --
      frontend/` is **EMPTY**, so main's frontend is byte-identical to the reviewed
      tip, and then `npx tsc -b` exit 0, whole-frontend vitest **194 files / 2,627
      tests**, `HEATMAP GATE OK` exit 0, `check:no-legacy-client` CLEAN.
  - **O9 ruled, recorded, and measured.** Register section and **D514**, the week of
    tier-4 frames analysed by `scripts/heatmap_band_distance.py`, and the reopen listener
    started and its restart policy dropped so it cannot overwrite its own output.
    `73f57d59`.
  - **W5 costed from the code, section 9.** No migration and no format version bump; a
    2048-row band is +9.8 MB and a 4096-row band is +108.1 MB, which corrects section 5's
    +79 MB in the direction that matters. A latent producer coupling found and a mixed-width
    page named as the transition risk.
  - **The last unmeasured W5 premise is measured, and it is benign.** Widening the band
    spends the texture's walking room, so `scripts/heatmap_rederive_rate.py` replays five
    days of stored mids through the client's own `needsReDerive` and `viewportBaseFor` at
    each candidate width. At 2048 rows the worst cell is **NQ at 1.2 texture rebuilds per
    day**, against 0.6 to 0.8 today, and ES stays at 0.0. A 39.3 MB rebuild once a day more
    is not a cost worth designing around, so the last risk on the widening is closed.
  - **W5 BRIEFED at B6**, with a 23-row premise table, the design decided under D298, an
    exhaustive file list, four commits in red-first order, and seven mutants. Two stale rows
    in the old B6 corrected in place rather than quietly: the client test count is 89 across
    18 files, not 86 across 16, and `uploadRange.ts` does not reference the constant at all.
  - **W5 STEP 1 COMPLETE, the coupling defect.** Red `2e024a71`, green `07c0f4cd`. The red
    dump carries the whole defect in one line: at `row_count=512` the sampler reported
    `scale_ref=5`, having excluded the level at 1400 from its pool as out of band, then
    emitted a frame carrying that same level at size 7 with `base_tick=488` and
    `row_count=1024`. A denominator of 5 under a level of 7 renders above full scale.
    Four mutants applied, four killed, and **the third survived its first pass**: restoring
    the module constant in the no-mid branch alone left all 134 heatmap tests green, because
    the A-D10 header-only frame has its own pack call and nothing drove it at a non-default
    width. That prompt is why the green commit carries a second test rather than one.
  - **W5 STEP 2 COMPLETE, the prefactor.** `bf116587`. `ProductSpec.heatmap_band_rows`,
    the sampler constructed from it, `band_ticks` off the frame header rather than a
    constant, and the envelope reporting the product's width. All four are identities at
    1024, so nothing on the wire or in the table moves. **It edited three test sites and
    every one is an arrange**, a fake spec attribute and two `ColumnSampler` double
    signatures; no assert moved, which is D497's resilience half measured rather than
    asserted. Suite 7,701 passed, ruff clean uncached.
  - **W5 STEP 3 COMPLETE, the padding rule.** Red `f241984f`, green `edbe16b3`. The red is
    a MIXED batch, a 1024-row and a 2048-row column in one `ingest`, because a narrow
    column alone still fits a 1024-wide ring and would not have been red; it failed at
    `ring.ts:120` with "column has 2048 rows, ring holds 1024", which is the predicted
    reason. `widenColumn` pads centred, `COLUMN_ROWS` becomes `BAND_ROWS = 2048`, and
    `TEX_ROWS` stays at 4096. **Five of the eight touched test files took arrange-only
    edits** and three moved assertions, each because the geometry it names really did
    move. `reDerive.test.ts` arm 6's `unionLo` and `regions.test.ts`'s second page were
    moved so those arms still exercise the situation their names describe rather than
    degenerating into duplicates. Frontend suite 196 files / 2,633 tests green, `tsc -b`
    exit 0, and `COLUMN_ROWS` now appears nowhere outside `docs/` and `tasks/`.
  - **W5 STEP 4 COMPLETE, the widths.** Red `c60fb553`, green `46520b6e`. The red arm is
    a bid 900 ticks off the mid, packed at each product's own width and read back off the
    decoded frame, so a spec that widened without reaching `encode_column` still fails.
    **The ES arm was green before the change and stayed green**, which is the control that
    says the widening is per product rather than global. Two spec lines were the whole
    change; everything downstream already read the spec after step 2. Three claims the
    change falsified went with it: `ROW_COUNT`'s comment, `DecodedHeader`'s docstring and
    the read budget's byte bound, that last one rewritten relative to the band so it
    cannot go stale again. The two envelope arms in
    `tests/websocket/test_heatmap_history_action.py` now assert `GC.heatmap_band_rows`
    rather than the codec default, since the two no longer coincide. Suite 7,731 passed,
    ruff clean uncached.
  - **W5 MUTATION PASS COMPLETE, B6.5's M3 to M7.** Six mutants, each applied, proved to
    have applied by its failure text, then reverted; the tree was checked clean against
    `HEAD` afterwards. The arm written for M6 is `b24ebb45`.
    - **M3**, `offset` forced to zero in `widenColumn`: killed by `widenColumn.test.ts`,
      two arms. **B6.5 named the wrong killer and the reason is worth keeping.** It
      predicted the step 3 price assertion, and that assertion PASSED: with the offset
      zeroed, `base_tick - offset` and `dense.set(..., offset * 2)` are both no-ops, so
      the two moves still cancel and every level keeps its price. What the mutant
      actually breaks is where the band sits inside the widened frame, which puts the
      mid a quarter of the way up rather than at the centre and so skews the union
      `viewportBaseFor` centres on. Only the `base_tick` assertion sees it. Price
      preservation is a weaker property than centring, and the plan had conflated them.
    - **M4**, `base_tick` left alone while the payload moves: killed by three arms,
      including `engineBandWidth.test.ts` reading the level 512 ticks off its price.
      That is the pair B6.5 was right about: M3 and M4 are each individually invisible
      to the ring, which accepts any column of the right length.
    - **M5**, `widenColumn` returning its input at any width: killed by **23 tests
      across 5 files**, at `ring.ts:119` refusing the stride by name.
    - **M7**, split in two because the envelope carries two fields. `row_count` pinned
      to 1,024 kills both envelope arms; `band_ticks` pinned to 1,024 kills one. Neither
      half is unpinned.
    - **M6 SURVIVED, exactly as predicted, and the prediction was recorded before the
      run.** `_heatmap_emit` writing 1,024 back left all 473 heatmap and websocket tests
      green. The cause is this test's own documented defect one column further along: an
      assertion cannot kill a hardcode when the fixture's value IS the hardcode, and
      both frames in `test_emit_row_carries_the_frame_and_its_header_counters` are at
      the codec default. The new arm emits a 1,024-row and a 2,048-row frame and reads
      each row against its own frame's header. Red under the mutant at
      `[1024, 1024] == [1024, 2048]`, green reverted. The old assertion moves off the
      literal and says in place that it is vacuous. Suite 7,732 passed, ruff clean
      uncached.
  - **THE COUNCIL HAS REPORTED, both legs, and adjudication is under way.** Both read
    `dc5dab7e`, so resolve any citation with `git show dc5dab7e:<path>` rather than by
    opening the working copy. Reports tracked at `docs/heatmap-council-codex.md` and
    `docs/heatmap-council-fable-2.md`, each with its own `!docs/...` line.
    - **The Fable leg died twice on the API session limit**, at the quota that resets
      19:10 local. It wrote its report before dying the second time, so nothing was
      lost, but it covers S1 and F1 to F2 rather than the whole brief. It was not
      re-dispatched a third time. The Codex leg completed and returned five findings
      plus its "checked and clean" list.
    - **Two findings were reached independently by both legs**, which is the strongest
      signal the council produced: the `sampleAt` row bound (Fable F2 major, Codex 3
      minor) and the producer-width pin (Fable F1, Codex 4).
    - **S1 is resolved, not a defect.** The headless pixel gate's 129 assertions all
      pass; its exit 1 is five font 403s from vite's fs allow list, which the junctioned
      `node_modules` puts outside the served root.
  - **COUNCIL FIX 1, Codex finding 1 (MAJOR), the headroom clamp dropping the union.**
    Red `6acff58c`, green `71f877cb`. `viewportBaseFor` centred the union and then
    pulled the base back to buy headroom, which could push the base above `unionLo` and
    clip the oldest bands off the texture. It now clamps the headroom target into
    `[unionHi - TEX_ROWS, unionLo]`, so the union wins and headroom is taken from what
    is left. Two properties proved before the edit and pinned by arms 10 to 12: the
    newest column is always whole, and headroom holds whenever the union span is within
    `TEX_ROWS - 2 * MIN_HEADROOM`. The engine seam arm moved with it, from
    `rowAtBottom === -464` to `0`, and that arm had been asserting the clipping: row
    -464 is the operator's disappearing levels. Three mutants, all killed, and the
    lower clamp is guarded by arm 12 alone.
  - **COUNCIL FIX 2, Fable F2 and Codex 3, the unread half of the band.** `274dc38a`.
    Cutting `sampleAt`'s row bound from `BAND_ROWS` back to 1,024 left the whole suite
    green, because every sampling arm in it put its level below the mid. That is the
    entire ask side of a GC column going unnamed on hover while it draws correctly. The
    arm was written with the mutant applied so it went red first. The end-of-band arm in
    `engineBins.test.ts` moved with it: it named 35,024, a 1,024-row figure, so after W5
    its bin sat wholly inside the band and the guard it names never fired.
  - **COUNCIL FIX 3, Codex finding 2 (MAJOR), the placeholder reference.** Red
    `40860eae`, green `228d43cb`. `collectScaleRefs` filtered on slot identity alone, so
    a column with no band lent its `scale_ref` to the ring median. That value is a
    literal 1 the encoder packs when there is no book to take a p99 of, so once such
    columns are the majority the median is 1 and every real level divides by 1,
    saturates, and passes the percent filter. `NO_BAND_FLAGS` is exported from
    `renderState` rather than restated, keeping one definition across its three
    consumers. Three mutants, all killed; the ring arm is what kills the half-filter
    that leaves only `FLAG_NO_MID` guarded.
  - **COUNCIL FIX 4, Fable F1 and Codex 4, the producer width at both pack calls.**
    `1ea339de`. The two sites are on different pack paths, which is why no existing arm
    could see either mutant: every width arm in the suite reads `sample()`, the live
    pack, and `_pack_tier` has its own `encode_column`. `_product_spec()` now carries
    1536, which is neither the codec default nor the double's, so a fixture equal to
    either is no longer vacuous, and the store-wiring arm asserts the constructed
    double's `row_count` against the spec. A second arm walks tiers 0 and 1 of the
    rollup and asserts each frame's declared band, with the tier named in the failure
    message and an emptiness guard so a tier that never closed cannot pass silently.
    Two mutants, both killed. **The false claim went with it**: `test_band_width.py`'s
    docstring said the file catches a spec that widened without reaching the wire, and
    it does not, because `_column` passes the width to `encode_column` itself.
  - **COUNCIL FIX 5, Codex finding 5, the reference refresh cadence.** `02e6ba44`.
    `REF_EVERY_COLUMNS` 20 to 1 left all six reference arms green, because each ingests
    its columns in a single batch and a batch refreshes once whatever the constant says.
    Live columns arrive singly, so the cadence is only observable that way. Two arms,
    one either side of the boundary, because the constant can go wrong in both
    directions: a cadence of 1 fails the twentieth-arrival arm, a cadence of 40 fails
    the twenty-first. Both mutants killed, and the counts are literals rather than the
    constant itself.
  - **COUNCIL FIX 6, Codex finding 1's second half, the rebuild oscillation.**
    `99f9d2e2`. The clamp of fix 1 closes this as well as the clipping, and nothing was
    reading it at the seam that costs money. Mids alternating between 34,512 and 36,049
    are an ordinary two-sided session; the union of the two bands is 3,585 rows against
    a 4,096-row texture, so one base draws both and each arrival leaves at the
    early return in `position()`. Seven arrivals, two rebuilds. Two mutants, both killed:
    dropping the clamp rebuilds on all seven at 39.3 MB each, and keeping only its
    lower half costs three, which is the sharper result because it says the **upper**
    clamp is what makes it settle.
  - **§B6.8 written: the residue measurement that withdrew D549's rung.** `80b2447b`,
    with the reproducer SQL and wrapper carried in at `c5432aa4` before the scratchpad
    probes were deleted. The control is in it: ES at 50.6/49.4 has no structure, which
    is what says the GC and NQ readings are the instrument seeing something rather than
    the instrument's own artefact.
  - **D553 recorded, with the supersede marker on D549 and the ruling registered.**
    `1e7d5235`. The row carries four rejected options, both self-corrections, and the
    fact that **my own pre-registered criterion failed**: I had written that if GC did
    not collapse onto a coarse residue, ship 8192/4096 for gold's sake. GC did not
    collapse, so the criterion directed me to ship, and I recommended against shipping.
    Per **D298** the reversal is mine on both sides, not the operator's.
  - **W6 STEP 1 COMPLETE: ES emits 2,048 rows.** Red `08edf594`, green `f9c5f7e3`, on
    `main`. One line in `src/booksmart/products/es.py`, and the stale "ES keeps the
    1,024 default" comments in `gc.py` and `nq.py` corrected in the green commit.
    - **the red state is real and is in git history**: the red commit touches only
      `tests/`, and the run failed on `assert 1024 == 2048` in the arm written for it.
    - **the control the ES arm used to be was rebuilt rather than lost.** With all
      three products at 2,048 the three arms agree, so an implementation widening
      every product at once satisfies all of them. A fourth arm takes one override
      away with `dataclasses.replace` and asserts `ProductSpec`'s own default still
      drops a level 900 ticks out. **Mutant: base default 1024 to 2048. Killed, and
      killed by that arm alone with the three product arms passing**, which is the
      sharper result, because it says the arm pins per-product and not width.
    - gates on the final tree: `python -m pytest tests -q` **7,820 passed, 1 skipped,
      26 deselected**, and `python -m ruff check --no-cache src scripts tests` clean.
    - **no client change and no ordering hazard**, from `widenColumn.ts:34`: a column
      already at `BAND_ROWS` returns unchanged, so ES joins the pass-through branch
      GC and NQ have been taking since W5. The ring allocated 2,048 rows for ES
      regardless, which is the first half of what refutes D514's cost reasoning.
NEXT:
  - ✅ **W6 STEP 2, the NQ 4-tick quantum, IS NOW SPECIFIED AND STILL UNBUILT:
    `tasks/heatmap-price-per-row-2026-09-10.md`, D557.** Premises P1 to P34, decisions
    DQ1 to DQ7, build order A to D, success criteria stated before starting. The
    quantum is a per-product `price_per_row` distinct from `tick_size`, and it ships
    in the BKH2 header's free `reserved0` bytes, measured at 40 bytes both before and
    after, so the frame does not grow and no stored frame needs a migration. What it
    threads is what this bullet already listed: the column header, the row-to-price
    map, `binIndex`/`baseTick`, the shader row math, and the history cross-check at
    `frontend/src/features/heatmap/chart/useChartHeatmap.ts:201`, which refuses a
    history reply whose `tick_size` disagrees with the product facts.
    - ⚠️ **Client still ships first, but the REASON this bullet gave is step 1's and
      does not hold for step 2.** It said a producer moving ahead renders NQ as
      nothing, because `widenColumn` returns an over-wide column unchanged and
      `ring.write` refuses it by name. That is true of a WIDTH change. A QUANTUM
      change at unchanged width is refused by **nothing**: the frame is the same size
      carrying the same `row_count`, so an old client accepts it, reads `base_tick` as
      a per-tick origin, and draws 2,048 ticks of price where 8,192 are meant. **Step
      2 fails silently where step 1 failed loudly**, which makes the ordering stricter
      rather than the same, and an agent carrying step 1's reasoning forward would
      under-rate it by the difference between a blank chart and a believable one.
  - ✅ **DEPLOY COMPLETE. `a9698f44-dirty` is live, built 2026-09-07 06:28:59Z, on operator
    instruction. D527, and the ruling is in `tasks/operator-rulings.md` under 2026-09-07.**
    It shipped 32 commits over the Dockerfile-derived paths and 28 `frontend/` commits,
    of which roughly a quarter is this package and the rest the peer session's
    signal-review, research, journal, and de59 work. `.\scripts\deploy.ps1 -Force`, where
    `-Force` does exactly one thing (`deploy.ps1:467`): it bypasses the dirty-tracked-tree
    gate and tags the image `:<sha>-dirty`. The dirty files were two `docs/` and `tasks/`
    files, **neither under a Dockerfile `COPY` path nor under `frontend/`**, and
    `git status --untracked-files=all` over `src/booksmart`, `frontend` and
    `services/rithmic-bridge` was empty before the build, so **nothing uncommitted reached
    the image**.
    - **verified after the run, not read off the script's success line:** image
      `2026-09-07T06:28:59Z` against the previous `2026-09-04T17:47:43Z`; alembic **0044
      to 0045**, with `atr_reason` present on `signal_attempts` and
      `staging_signal_attempts`; `frontend/dist` swapped to 06:28Z with `dist.rollback`
      retained at the 09-04 build; health gate passed on all five app containers.
    - **the band widths this package built are live**, read by importing the product specs
      inside the running container rather than off the tree: **GC 2048, ES 1024, NQ 2048**.
      NQ's 2048 is **provisional** and W10 below is what settles it.
    - 🔑 **the deploy turned out to be a FIX rather than a risk.** Migration 0045 was
      unapplied and the peer session's `scripts/signal_review_dossiers.py` already selects
      the column it adds, so their weekly review was failing until this ran. Neither
      session knew that when the deploy started.
    - ⚠️ **a defect found mid-run and it is the dangerous kind: the `Bash` tool silently
      no-opped on this host again**, accepting an infra hash-check, returning nothing, and
      writing no file when probed with a side effect. The check it swallowed was a
      preflight whose **pass is also empty output**, so reading the empty return as "both
      services OK" would have been a false clean on a gate guarding a Postgres recreate.
      AGENTS.md records this class as cleared on 2026-09-02; it has recurred, and that
      entry is corrected in the same commit as this line.
    - **rollback**, if it is ever needed: `.\scripts\deploy.ps1 -Rollback`, which restores
      the `:rollback` images and `frontend/dist.rollback`. **Do not reverse 0045 to
      complete it.** Its three columns are nullable and additive, so the previous image
      ignores them, and the peer's tooling now selects one.
  - ✅ **THE RESEED CAPTURE RAN AND WORKED. BOTH OF D523'S OPEN PREMISES ARE CLOSED
    FAVOURABLY, AND O9 NO LONGER WAITS ON ANY SCHEDULED INSTANT.** D524, measured
    2026-09-07 05:30Z, three `update_type` 3 images about 40 seconds after the
    command, probe exit 0, whole capture 61 seconds.
    - the deployed bridge image is `2026-09-04T17:46:20Z`, newer than the last bridge
      commit `6b94c499` of 2026-09-02, so the running image carries `case "reseed"`
    - a reseed does put `update_type` 3 on the wire, 3 of 3, which was a docstring
      claim until this run
    - `delay_ms` was **500**, not the `?? 0` default at `CommandListener.cs:168`.
      D279 measured zero-delay failing 2 of 2 and 100 ms and 500 ms passing 3 of 3,
      and the zero-delay failure is silent: the resubscribe takes effect and no image
      arrives while the stream looks healthy from anything a caller can see.
    - **the re-run form**, which is now cheap and repeatable: launch the probe with a
      bounded `WAIT_SECONDS` and its output on a scratchpad, publish the reseed
      separately, remove the container. No 30 h gamble.
    - `docker rm booksmart-probe-snapshot` is paid, so the name is free.
  - 🔴 **AND THE ROOT CAUSE OF THE LOST CAPTURE WAS NOT WHAT D523 SAID IT WAS.** That
    row blamed the `--restart=no` policy I had chosen, which made the loss my own
    doing and read as settled. The probe's log, readable only once the daemon
    returned, shows it **never connected to NATS at all**: `getaddrinfo` and
    `TimeoutError` from 05:48Z onward, and it never printed `waiting for snapshots`.
    The capture was already lost **4 h 40 min before Docker went down**, so the
    restart policy could not have saved it. ⚠️ **The shape of that error is the part
    worth keeping: I attributed a loss to the one cause I had personally created,
    without reading the instrument that names the cause.** The restart policy is
    still a real defect; it is simply a different one. Corrected in place in D523.
    🧪 **The control that settles it:** the identical launch form on the same network
    with the same `NATS_URL` printed `waiting for snapshots` within two seconds
    today, and `docker inspect booksmart-nats-1` gives `finished=2026-09-06T10:27:29Z`,
    so NATS was up throughout yesterday's retry window. The fault was host-side name
    resolution inside Docker Desktop.
  - 📊 **THE HOLIDAY NUMBERS, AND THEY ARE A CONTROL RATHER THAN THE ANSWER.**
    Coverage as level% / size%, beside the stored-week figures they were run against:

    | | 1024 rows | 2048 rows | 4096 rows |
    | --- | --- | --- | --- |
    | **ES** measured | 75.9 / 89.5 | 85.8 / 92.6 | 94.6 / 96.1 |
    | ES stored week | 95.1 / 93.5 | 100 / 100 | 100 / 100 |
    | **GC** measured | 53.2 / 32.1 | 67.7 / 40.3 | 80.1 / 64.7 |
    | GC stored week | 67.4 / 47.9 | 88.4 / 77.1 | 99.9 / 99.9 |
    | **NQ** measured | 32.1 / 33.5 | 40.8 / 41.8 | 51.6 / 51.0 |
    | NQ stored week | 56.8 / 42.0 | 77.2 / 64.9 | 97.6 / 95.3 |

    - 🔑 **All eighteen cells come in lower, with no exception**, which is the
      direction `heatmap_band_distance.py:6-8` predicts from its own method: a stored
      frame holds the band only, so out-of-band mass was never written and cannot be
      counted. **The stored week is an upper bound on coverage, not the coverage.**
    - **The tail shapes differ qualitatively, and a single percentage hides it.** ES
      falls off a cliff past 4,096 ticks (1.2%, then 0.1%, then 0.5% of levels). GC
      decays (5.9%, 1.8%, 0.1%). **NQ does not decay until 32,768 ticks**: 11.7% at
      4,096-8,192, 13.1% at 8,192-16,384, 8.1% at 16,384-32,768.
    - ⚠️ **A junk tail exists in all three and must be excluded from any percentile
      target, or the target has no finite answer.** Farthest level: ES 28,862 ticks (a
      level near 499.9 against a 7,715.38 mid), GC 24,694, **NQ 116,442 ticks, a level
      near 500.0 against a 29,610.50 mid**. Parked orders at 500 are real book
      entries and no band reaches them.
    - **Why these are not the width.** A Labor Day book at 01:30 ET is the thinnest of
      the year, the near-mid is empty, and every far-tail percentage is inflated by a
      small denominator. Two repo tables agree the day is closed:
      `src/booksmart/products/cme_holidays.py:19` and `:31`, and
      `src/booksmart/news/calendar.py:159`.
  - 🔑 **THE FINDING THAT REFRAMES W5, AND THE HOLIDAY CAVEAT DOES NOT REACH IT
    BECAUSE IT IS ARITHMETIC.** A band is a count of **ticks**, and the three products
    sit at very different prices on near-identical ticks, so a shared row count buys
    each of them a different fraction of the price axis. At 4,096 rows (+/-2,048
    ticks) the reach is **ES +/-6.64%, GC +/-4.60%, NQ +/-1.73%** of mid. **NQ sees
    3.8x less of the price axis than ES at the same width**, which accounts for the
    whole of its coverage gap with no claim about how its liquidity is distributed.
    Buying NQ the reach ES gets at 4,096 rows would take about **15,700 rows**.
    - ⚠️ **This is not an argument for one very wide shared band; it is the opposite.**
      It is direct support for the per-product width at B6.2, and it says NQ's number
      must be set in **percent of mid** and converted to ticks, not picked from the
      same menu as ES's.
  - ~~**What is owed, in order:** capture on a normal session by reseed, **Tuesday
    2026-09-08 during US RTH**, with `docs/heatmap-snapshot-2026-09-07-holiday/` kept
    as its same-instrument control; then choose NQ's width in percent of mid against
    that book. **W5's width stays unchosen** per D514, and nothing deploys until the
    operator says so.~~
  - ✅ **BOTH HALVES ARE DONE, 2026-09-09, D546. The capture ran on the Wednesday
    rather than the Tuesday, and NQ's width is chosen: it STAYS at 2048.** Archived at
    `docs/heatmap-snapshot-2026-09-09-rth/` with its publisher and its analysis
    script. The holiday control held up: NQ's book grew 19% and its coverage at 1024
    rows moved only 32.4% to 33.3%. **W5's width is settled by the same row and also
    does not move.** Nothing deployed, and there is nothing to deploy.
    - 🔑 **The answer is negative because the CLIENT binds, not the book.** NQ really
      does drop 54.89% of its levels, corroborated by `public.heatmap_columns`'s own
      counter to inside 0.6 points of the wire snapshot. But `BAND_ROWS` in
      `reDerive.ts` is a **single client-wide stride**, so NQ at 4096 zeroes
      `DRIFT_BUDGET` and rebuilds 39.3 MB on every tick of mid, and `widenColumn`'s
      docstring says `ring.write` refuses an over-wide column by name, so a
      server-side bump alone renders NQ's heatmap as nothing at all.
    - ⚠️ **And the 54.89% overstates the harm.** Those levels carry about 45% of
      resting size, so NQ's size coverage at 2048 is 55.0% against GC's 59.5%.
    - 📌 **One question goes back to the operator rather than being taken here:**
      whether the heatmap may require an **8192-row texture**, which is the operator's
      own device maximum and 4x the WebGL2 guaranteed floor. That is device support,
      so it is product direction rather than a coding call.
  - 🔑 **THE CAPTURE, WRITTEN OUT SO TUESDAY IS A COPY-PASTE AND NOT A RE-DERIVATION.**
    Both scripts ran today; the publisher lived in a scratchpad, which is the shape
    this repo treats as a loss, so it is recorded here instead. Run from the repo root
    in PowerShell, replacing `<out>` and `<scratch>` with real directories:

    ```powershell
    docker run -d --name booksmart-probe-snapshot --network booksmart_default `
      -v "${PWD}\scripts:/probe:ro" -v "<out>:/out" `
      -e NATS_URL=nats://nats:4222 -e WAIT_SECONDS=300 `
      booksmart-booksmart python /probe/probe_book_snapshot.py `
      GCZ6.COMEX ESU6.CME NQU6.CME
    docker run --rm --network booksmart_default -v "<scratch>:/s:ro" `
      -e NATS_URL=nats://nats:4222 `
      booksmart-booksmart python /s/send_reseed.py GCZ6.COMEX ESU6.CME NQU6.CME
    docker logs --tail 200 booksmart-probe-snapshot
    docker rm booksmart-probe-snapshot
    ```

    `send_reseed.py` publishes, per instrument, on `rithmic.command`:
    `{"action": "reseed", "symbol": s, "exchange": e, "delay_ms": 500}`, and then
    **sleeps `delay_ms/1000 + 1.0` before the next one**. ⚠️ **That spacing is not
    politeness.** The bridge awaits the delay **inline**, so it head-of-line blocks
    every other command on that subject; a roll queued behind it waits. And
    `delay_ms` must be set: the `?? 0` default at `CommandListener.cs:168` is the
    case D279 measured failing 2 of 2, silently, with the stream still looking
    healthy. ⚖️ **REJECTED: folding a `--reseed` flag into
    `scripts/probe_book_snapshot.py`.** It would make the capture one command, but it
    is a feature nobody asked for, it needs red-before-green on the emission path,
    and the only thing it really buys over this block is saving one paste.
  - **ADJUDICATION IS COMPLETE. Every confirmed finding from both legs is fixed, six
    in all, and every gate has been re-run on the final tree.** Run on `main` at
    `99f9d2e2`, which is the step the W1 report was caught skipping:
    - `npx tsc -b` exit 0
    - `npx vitest run` **196 files, 2,641 tests, all passing**
    - `npm run check:no-legacy-client` CLEAN
    - `npm run headless:heatmap` **GATE OK, exit 0, zero console errors**. This is the
      instrument Codex declared it could not run, and it is the one that reads the
      shader rather than the placement code.
    - `PYTHONPATH=src python -m pytest tests -q` **7,746 passed, 1 skipped,
      26 deselected in 187.76s**
    - `python -m ruff check --no-cache src scripts tests` All checks passed
    - `python scripts/vale_changed.py` clean, no changed Markdown lines
    - ⚠️ **One transient to recognise rather than chase, because it looked exactly like
      a break of mine.** A first full run returned `ERROR
      tests/signals/test_minute_bar_atr_sources.py` and `Interrupted: 1 error during
      collection`, and running that file alone then returned 8 failures on a missing
      `atr_reading`. Neither was mine and neither survived: the peer session was mid
      red-before-green on `588ccaf7`, so the first run caught a torn read of a file
      being written and the second caught the committed red state between its red and
      green commits. The next collection was clean at 7,747 and the suite is green.
      **This is the two-sessions-one-tree hazard in its most confusing shape**, because
      a concurrent red commit is indistinguishable from a regression until you read
      `git log` on the failing path.
    - **the commit both legs read:** `dc5dab7e`. Their findings cite line numbers
      against that revision, so resolve a citation with `git show dc5dab7e:<path>` and
      not by opening the working copy, which two sessions are still moving.
    - **scope:** the whole package, `2c0de33e~1..dc5dab7e`, 27 commits and 33 files
      across `frontend/src/features/heatmap`, `src/booksmart/heatmap`,
      `src/booksmart/products`, `src/booksmart/main.py`, `tests/heatmap`,
      `tests/websocket/test_heatmap_history_action.py` and `frontend/scripts`. The
      brief names six attack surfaces, tells both legs to judge the code against the
      operator's own words rather than only against Part B, and asks each for a
      "checked and clean" list so coverage is legible and not only hits.
    - **the command that says whether anything was left behind:**
      `ls docs/heatmap-package-council-*.md`
    - **Fable 5.1 xhigh** is the `fable-code-reviewer` agent. **Codex is
      `gpt-6-astra` at xhigh**, run as
      `codex exec --model gpt-6-astra -c model_reasoning_effort=xhigh --sandbox
      read-only -` with the prompt on stdin, backgrounded. The companion CLI is NOT
      used: it wedged on 2026-09-05 and `codex exec` is the working shape. Confirmed
      started rather than wedged, which look identical for the first minute: a live
      `codex` process at PID 23848, started 10:59:01, burning CPU. A second `codex`
      process at PID 18884 belongs to the other session, so do not kill by name.
    - **when both land:** track both reports, which needs a `!docs/...` line each
      because `docs/` is gitignored, then adjudicate the disagreements. Confirmed
      findings are fixed by Opus at xhigh, per the operator.
  - The design is decided and recorded at B6.2: **the producer's width is per product and
    the client's is one fixed maximum, with every arriving column re-based into it on
    ingest.** That is what removes the mixed-width transition, the product switch, and the
    ring rebuild in one function. Measured while wiring it: the envelope's `row_count` and
    `band_ticks` are validated on parse and then **consumed by nothing** on the client, and
    `bkh2.ts` sizes each row plane from that frame's own header, so a page mixing widths is
    already safe at the decoder and the envelope pair is metadata.
  - **O9 IS RULED AND W5 IS UNBLOCKED. THE NEXT ACTION IS THE REOPEN SNAPSHOT, AND
    IT IS ALREADY WAITING.** The ruling is `tasks/operator-rulings.md`, section
    "2026-09-06 - O9 is ruled as recommended, and NQ joins GC on the range half", and
    **D514**. It takes my recommendation, so under D298 it stays mine, and the
    operator amended it: NQ widens alongside GC, ES stays at 1024 rows and is not
    exempt in principle. No width is chosen until the reopen confirms what the stored
    week can only bound from below.
  - ⚠️ **NOT RUNNING ANY MORE. THE PROBE DIED WITH DOCKER AT 10:28Z AND WILL NOT COME
    BACK BY ITSELF. IT NEEDS AN EXPLICIT RE-RUN BEFORE 22:00Z TONIGHT.** Measured
    2026-09-06 18:10Z: `docker version` fails on
    `npipe:////./pipe/dockerDesktopLinuxEngine`, `Get-Process 'Docker Desktop'`
    returns nothing and no backend process is up, so no container on this host is
    running. `docs/heatmap-snapshot-2026-09-06/` exists and is **empty**, which is the
    healthy state and not a fault, because the image it waits for only arrives at the
    reopen. Docker Desktop was quit cleanly at 12:28 local by an actor none of the
    three sessions on this tree claims; my own transcript carries exactly one docker
    write all session, `docker update --restart=no booksmart-probe-snapshot`, and
    every other docker call I made is a read.
    - **the loss is recoverable and the deadline is 22:00Z**, the CME reopen. Any
      re-run before roughly 21:00Z captures the same image. Starting Docker brings
      production back up with it, so it is the operator's call and not mine; the
      whole stack has been dark since 10:28Z and that costs nothing until 22:00Z,
      when a dark stack stops storing tape.
    - **the restart policy is mine and it is what turned an outage into a loss.** I
      set `--restart=no` so the container could not overwrite its own output at the
      next resync. That is right for a running daemon and wrong for one that stops:
      `restart=no` means the container stays down when Docker returns. Re-run it with
      the launch form at `scripts/probe_book_snapshot.py:11-14` rather than expecting
      `docker start` to be enough, and drop the policy again once it is up.
    - ⚠️ **the 30 h wait was NOT the problem, and I said it was for a few minutes
      before checking.** I had the weekday wrong. It started Sunday 05:48Z,
      `WAIT_SECONDS` defaults to `30 * 3600` at `probe_book_snapshot.py:31`, and the
      wait is `time.monotonic() - started` at `:118`, so the deadline is Monday
      11:48Z and the 22:00Z reopen sits inside it with 14 h to spare. A re-run tonight
      re-arms the full 30 h from its own start.
  - **What it was doing, and what a re-run must reproduce:** container
    `booksmart-probe-snapshot`, started 2026-09-06 05:48Z, detached on
    `booksmart_default` from image `booksmart-booksmart`, running
    `scripts/probe_book_snapshot.py GCZ6.COMEX ESU6.CME NQU6.CME`. Passive: it
    subscribes to `rithmic.mbp`, writes nothing to production, and waits up to 30 h
    for the `update_type` 3 image each instrument gets at the CME reopen, 22:00Z on
    Sunday 2026-09-06, which is about 00:00 local on Monday 2026-09-07.
    - **report path:** `docs/heatmap-snapshot-2026-09-06/snapshot_<symbol>.json`,
      with the distance histogram in the container's own log
    - **the commit it reads:** none, it reads the wire; the analysis script it pairs
      with is `scripts/heatmap_band_distance.py` at this commit
    - **scope:** capture the whole resting book once, so the out-of-band mass that the
      stored frames can only bound from below is measured directly
    - **whether it left anything behind:** `docker logs booksmart-probe-snapshot` and
      `ls docs/heatmap-snapshot-2026-09-06`. Its restart policy was dropped to `no`
      after it started, so it exits once and cannot overwrite its own output at the
      next resync; `docker rm` it after the files are read.
  - **O9 IS THE ONE THAT MATTERS, AND IT IS A COLLISION RATHER THAN A PREFERENCE.**
    The operator's first sentence asked to *"render the full book, or expand the
    range"*. That is W5, and W5 was deferred on sequencing. It is now blocked on
    something stronger: **`docs/work-inventory.md` already carries D426, which ruled
    that `ROW_COUNT = 1024` STANDS, on measurement, and this spec cites it nowhere.**
    `grep -n "D426" tasks/heatmap-range-colour-2026-09-05.md` returns nothing.
    D426's four load-bearing facts, re-verified against the tree on 2026-09-06 rather
    than quoted from the row:
    - `ROW_COUNT = 1024` at `src/booksmart/heatmap/column.py:24`
    - `COLUMN_ROWS = 1024` at `reDerive.ts:22`, `TEX_ROWS = 4096` at `:19`
    - the texture is gated on the device at `HeatmapEngine.ts:212` (`textureLimitOk`),
      reading `MAX_TEXTURE_SIZE`
    - storage `(136 + 4N) x 0.00225088` GiB crosses the 8 GiB per-table ceiling at
      **N = 855**; recomputed, N=854 is 7.995 and N=855 is 8.004, and NQ's measured
      N is **642**
    Two consequences, and neither is a coding decision:
    1. **"Render the full book" is not achievable at any band width.** NQ's seeded
       image spans 1,179,480 ticks against a WebGL2 guaranteed maximum texture
       dimension of 2,048 and 8,192 on the operator's own device, so it is off by
       **576x at the device maximum**. D426's conclusion is that the band is
       necessarily a window on the book.
    2. **R1 is a 4x widening on GC and NQ, larger than the doubling D426 priced.** It
       implies `TEX_ROWS = 8192`, exactly the operator's device maximum and 4x above
       the guaranteed floor, so the POC becomes device-dependent. And widening raises
       N, because more levels fall inside the band: NQ sits at 642 against a breach at
       855, and its out-of-band mass is 1,574 levels, so only **213** of them need to
       move inside to cross the storage ceiling.
    **So R1 as written is the losing side of a measured ruling, and I recommended it.**
    Under D298 that recommendation stays mine. The `diagnose` Phase 0 grep for the
    subject's own identifier, run before recommending rather than after, would have
    found D426; I did not run it.
  - ⚠️ **MEASURED 2026-09-06 after the merge, and it moves O9: D426's STORAGE premise
    is RETIRED.** `public.heatmap_columns` is compressed (`policy_compression` after 12 h,
    27 of 30 chunks), **5,637 MB before against 1,174 MB after, 1,203 MB on disk against
    the 8 GiB A-D21 alarm**, and A-D21 reads `hypertable_size`, so it reads the compressed
    figure (`monitoring/service.py:396-400`). ES already carries a p50 `level_count` of
    **902**, past D426's breach point of 855, without incident. The worst case at ANY
    width is every `dropped` level moving inside: per column ES 902+324, GC 562+652,
    NQ 661+1,434 (p50, last 3 days), about 2.1x today's bytes, so roughly 2.4 GB
    compressed at today's ratio. **Storage no longer decides the width.** What survives
    of D426 is the texture arithmetic: the full book is impossible and 4x is the device
    maximum. Section 5's +79 MB is for `TEX_ROWS` 8192; a 2048 band fits the existing
    4096 texture at zero memory, with the drift budget halved from 3,072 to 2,048 and,
    derived from the 08-30 union measurement of 2,568 ticks over a GC day at 1024, the
    two coarsest tiers' ring unions likely exceeding 4,096 and clipping.
    **The line that stood here, that row binning "does not touch the ceiling", was an
    overclaim and is withdrawn**: N is populated entries, and binning caps it at the row
    count rather than freeing it. None of W5 is started.
  - ⚠️ **MEASURED 2026-09-06, and it is the number the ruling's first step asked for:
    where the resting mass sits by distance from mid, per product.**
    `scripts/heatmap_band_distance.py` over a week of tier-4 frames, 256 s buckets,
    1,605 to 1,615 frames per instrument carrying a mid, pulled with `psql -A -t -F '|'`.
    A stored frame holds the band only, so the out-of-band half is inferred from
    persistence: a level seen at the last in-band frame and again when the band returns
    is taken to have rested through the gap. **Strict** counts only those bracketed
    gaps; **carry** adds up to a day of trailing out-of-band frames for a level the band
    never comes back to. A level that was never once inside a band is invisible to the
    method, so **every out-of-band figure here is a lower bound**. No frame carries
    `FLAG_SATURATED`, so no size weight is clipped.

    Share of persistent resting SIZE captured, where persistent is at least an hour,
    strict / carry:

    | band rows | half-width | ES | GC | NQ |
    | --- | --- | --- | --- | --- |
    | 1024, today | +/-512 ticks | 95.1% / 93.5% | 67.4% / 47.9% | 56.8% / 42.0% |
    | 2048 | +/-1024 ticks | 100% / 100% | 88.4% / 77.1% | 77.2% / 64.9% |
    | 4096 | +/-2048 ticks | 100% / 100% | 99.9% / 99.9% | 97.6% / 95.3% |

    Nothing at all sits past 4,096 ticks in any product. Mid travel, which the texture
    union has to hold on top of the band: ES 578 ticks over the week and 408 in its
    worst day, GC 2,249 and 1,644, NQ 3,025 and 2,346.

    **What it says, and it reproduces the operator's ordering exactly.** ES is already
    served, since today's band holds 95% of its persistent resting size, which is why
    the pane in his ES screenshot is covered. GC at 2048 rows goes from 67% to 88%
    strict and from 48% to 77% carry, and carry is the half he is looking at when a
    level disappears as the band walks away from it. NQ is worst on both measures and is
    the one case this probe does not settle: 2048 takes it to 77% / 65% and only 4096
    reaches 98% / 95%, which is the 4x the ruling declines. **So NQ's width is the
    residue.** It is also where the texture bites: GC's 2048 plus 1,644 ticks of daily
    mid travel still fits the existing `TEX_ROWS` 4096, while NQ's 4096 plus 2,346 needs
    8192, the device maximum.
  - **A cheaper route for NQ exists and the same run measured it.** Persistent resting
    size by tick residue, which is what a row bin would merge: NQ puts **59.8%** of it on
    `tick % 4 == 0`, the whole-point levels, against 12.8, 15.9 and 11.6 on the other
    three; GC puts **45.1%** on `tick % 10 == 0`, the whole-dollar levels, against 4 to
    13 on the other nine. So a 2-tick bin merges a dominant level with a much smaller
    neighbour rather than two comparable ones, and NQ could carry a 4,096-tick span in
    2,048 rows against the texture it already has. A W5 design option with a measurement
    behind it, not a decision taken here.
  - **W5 is now costed from the code rather than from section 5's one number, and section 9
    holds the reading.** The short form, because it changes what W5 is: the wire format is
    already variable and `band_ticks` is already a row column, so **no migration and no
    format version bump**; a 2048-row band costs **+9.8 MB** of client memory and no device
    capability beyond what already renders, while a 4096-row band costs **+108.1 MB** and
    the operator's own device maximum. Three things W5 has to carry that were not visible
    before: the sampler and the encoder each hold their own band width and nothing makes
    them agree, so that seam is pinned red-first before any width moves; two widths coexist
    across the deploy and `fetchHeatmapHistory.ts:178` reads `band_ticks` off the first
    frame of a page, so a mixed page needs a rule; and the width belongs in a `config/`
    template, which is a live bind mount, so the code that tolerates the key ships before
    the key.
  - **O8 is new and also wants a ruling**, though it blocks nothing: `clear()` recomputes
    the ring median on every history page, which B3.2 and B3.3 describe differently from
    each other. Confirmed by both council legs, deliberately not changed by me, because
    which behaviour is right is a question about what the trader sees.
  - O1 to O6 still want a ruling and none of them blocks anything.
DECIDED:
  - All four of the calls below are recorded as **D507** in `docs/work-inventory.md`,
    with the ruled-out alternatives, so a resume does not re-argue them.
  - Operator took C4 plus C1 (a real thermal ramp with orange and red, plus a
    per-product contrast control), and R1 (per-product band width) with R2 held.
  - The recommendation was mine under D298, so section 5's correction is mine to own:
    R1's cost is client MEMORY, not wire bytes.
  - **The denominator is the MEDIAN of the drawable columns' `scale_ref`, not a
    p90.** Mine, B3.2. A median cannot be moved by the 26-second spike the review
    found, and it makes W4 close to neutral at live zoom rather than darkening.
  - **It spans the drawable RING, not the window on screen, and the identifiers say
    ring.** Mine, B3.2, from the re-examination. A denominator tracking the painted
    window would move on every pan and zoom, repainting the whole book as the user
    scrolled, which is worse than the flicker W4 removes. `viewRef` and `uViewRef`
    were renamed `ringRef` and `uRingRef` because the old names invited the wrong
    implementation and the plan's own commit subjects carried them.
  - **W4 redefines the shipped "Threshold %" control from percent of the column's
    reference to percent of the ring's, and the docstring at `heatmapSettings.ts:18`
    changes with it.** Mine, B3.8, from the re-examination. Intended rather than
    incidental: a per-column denominator hides a level in one column and draws it in
    the next purely because the 60-second p99 moved, so the filter flickers along
    the axis a resting order is supposed to persist on.
  - **The volume filter compares the RAW share, before exposure, and before gamma.**
    Mine, B2.4. It keeps the control's label honest and leaves all five shipped filter
    arms asserting exactly what they assert today.
  - **`exposure` and `gamma` are REQUIRED fields on `HeatmapStyle`, and the two test
    files that observe that shape are in W2's scope.** Mine, B2.4a, taken on the W2
    run's recommendation and therefore still mine under D298. The alternative was
    optional fields with a `?? 1` default, and it does not work: `styleOf` has to
    emit the keys for the engine to receive them, and the three whole-object
    assertions in `chart/useChartHeatmap.test.tsx` fail on an extra key whatever the
    declaration says. So the optional form saves one file, bends B2.6, and leaves a
    field that can be absent at a call site the shader depends on.
  - **The softened filter's smoothstep upper edge IS the threshold.** Mine, B4.2.
    Exact-threshold behaviour is preserved, so `engineBins.test.ts` needs no edit.
  - Exposure and gamma act on `t`, and the dim mix acts on the resulting colour, so
    the transfer necessarily runs BEFORE the 0.45 mix. Not a choice, B2.5.
  - **The clamp lands AFTER the exposure gain, in both halves, and `heatT` is the
    half that is right.** Mine, recorded as **D509** with the ruled-out causes and
    the alternative. Clamping first makes exposure a pure attenuator that can never
    brighten a level already at the reference, which is the opposite of what was
    asked for. W4 changes the denominator and nothing else about the transfer.
  - **O9 IS RULED, 2026-09-06, and under D298 it stays MINE because the operator took
    my recommendation.** The ruling: take no uniform 4x anywhere, measure where the
    resting mass sits before choosing any width, then set the width per product from
    that measurement. **The operator amended it in the same message**: NQ is a widening
    candidate alongside GC, and ES stays at 1024 rows on today's range while not being
    exempt in principle, his words being that if the range widens *"we could be in
    trouble"*. That amendment corrects a narrowing I made without having looked at the
    panes. Verbatim, screenshots and destinations in `tasks/operator-rulings.md`; the
    row is **D514**. The collision with D426 that O9 was raised over stands as recorded
    in NEXT: the storage half is retired by measurement, the texture half survives, and
    "render the full book" remains off by 576x at the operator's own device maximum.
OPEN:
  - **O9 is ruled, and what is left open is NQ's width alone.** The ruling and the
    amendment are in DECIDED, and the measurement that discharges its first step is in
    NEXT. On those numbers ES stays at 1024 rows and GC goes to 2048. NQ is the residue:
    2048 leaves about a quarter of its persistent resting size outside the band, 4096 is
    the 4x the ruling declines and needs `TEX_ROWS` 8192 once its 2,346 ticks of daily
    mid travel join the union, and a 2-tick row bin would buy the same span inside the
    texture that already exists. The reopen snapshot is what decides between them,
    because the stored-frame figures are lower bounds, and it is waiting.
  - **O8. `clear()` recomputes the ring median on every history page**, and B3.2 and
    B3.3 describe that differently from each other. Both council legs found it and I
    confirmed it; deliberately not changed, because which behaviour is right is a
    question about what the trader sees rather than a coding decision. Blocks nothing.
  - Whether to pay about 79 MB of extra client memory for R1, or take the band width
    through row binning instead. Section 5 prices both. W5 only, and now the NQ half of
    the ruled O9 rather than a free-standing question: the 2026-09-06 residue
    measurement is the argument for binning and is in NEXT. ⚠️ The sentence that stood here, that row binning "does not touch D426's
    ceiling at all", was an overclaim and is withdrawn: N is populated entries and
    binning caps it rather than freeing it. Moot in any case, since the ceiling is
    retired by measurement; and the +79 MB applies only to `TEX_ROWS` 8192, which a
    2048 band does not need. ⚠️ **Section 9 re-prices both from the code: the texture
    doubling is +78.6 MB and the ring's own growth is another +29.5 MB on top, so the
    4096-row case is +108.1 MB rather than +79 MB, and the 2048-row case is +9.8 MB.**
  - **Operator decisions, listed with recommended values in "What comes back to the
    operator" below. None of them blocks except O9: every other brief is written
    against the recommended value and a different answer is a one-line edit.**

---

## What this document is, and who implements it

Part A is **background**. It records what was measured and why the work items are what
they are. It is not an instruction to anybody.

Part B is **the deliverable**. Each work item there is a self-contained brief: the files
it touches, the current code quoted, the target code, the tests that must change, the
failing test to commit first, the mutation that proves the guard, the commands that
verify it, and the conditions under which to stop and ask.

The implementer is `opencode/muse-spark-1.3-contributor-free` at `--variant xhigh`. Its
one graded failure is that **where it must read the codebase rather than the brief, it
misses**. So every fact a brief depends on is quoted in the brief. Where a brief says a
file contains something, it contains it as of `09cd0bd7`; if it does not, that is a STOP
condition and not something to work around.

---

## The operator's questions

> do you see how the range is hurting us? some levels disappear because the displayed
> ones move with the range that we set, especially for gold, I want us to render the
> full book, or expand the range to cover the maximum weekly or monthly range.

> also the colour intensity isnt bright enough for the largest resting orders (I dont
> see orange in thermal for example), for ES the whole book is lit up

> i think the color scale is calculated based on the resting orders in the visible
> range on the chart, or the resting orders in the entire book

> the filtering also seems a little agressive, is there a way to smooth it out

> if its an expensive edit we'll leave it out, its not vital only aesthetic

---

## What comes back to the operator

Every one of these is a decision whose product is what a human looks at, so it is the
operator's. Each carries a recommended value, and **each brief is written against the
recommendation**, so implementation proceeds and a different answer costs one edit.

| | decision | recommended | where it lands |
|---|---|---|---|
| **O1** | `thermal`'s top stop: warm (orange then red) or bright (yellow-white) | **warm**, which is the ask | B1.3 |
| **O2** | the seven stop values for all four palettes | the table in B1.3 | B1.3 |
| **O3** | replace the monotone-luma test with the three-clause invariant | **yes**, section 8 | B1.5 |
| **O4** | per-product gamma defaults, whose sign differs by product | GC 0.5, ES 1.5, NQ 0.7 | B2.6 |
| **O5** | per-product exposure defaults | 1.0 on all three | B2.6 |
| **O6** | whether `grey` keeps a neutral top or gains a tint | **neutral**, unchanged in kind | B1.3 |
| **O7** | R1 against R1+R2 for the band width | R1+R2, section 5 | W5, deferred |

**The review's second open question is answered here rather than asked back.** It asked
whether "gold looks empty" is about the live ring or the tiered history, because the two
have different populations and W4 is inert at the live zoom. The answer does not need to
be settled before work starts: **W2 fixes both and ships first**, and W4 only adds the
cross-view consistency that history needs. Whichever the operator meant, the first thing
they see after W1 and W2 is the fix.

---

# Part A: what was measured

## 1. What the colour scale is actually computed over

**Neither of the operator's two candidates.** *Mechanism*,
`src/booksmart/heatmap/sampler.py` `_recompute_scale_ref`:

- The pool is the sampler's **in-band** levels only. Every level outside the 1,024 tick
  band is excluded from the pool as well as from the frame.
- The window is **the last 60 seconds of wall clock**, one observation per second,
  recomputed every 10 seconds.
- The statistic is **p99 of non-zero sizes** over that pool, clamped to `[1, 65535]`.
- It is computed **server side, once per product**, and stamped into every column header
  as `scale_ref`. Every column on screen carries whichever value was current when it was
  sampled.

So the scale does not follow the chart's visible price range, does not follow zoom, and
does not see the whole book. Zooming changes nothing about the colours.

The client maps size to ramp position linearly, in two places that must agree:

- shader, `HeatmapEngine.ts:141`
  `float t = clamp(size / max(float(meta.r), 1.0), 0.0, 1.0);`
- CPU mirror for the hover readout, `HeatmapEngine.ts:568`
  `const t = Math.min(1, best / Math.max(slot.scaleRef, 1));`

## 2. Why gold looks empty and the S&P looks full

*Measured* 2026-09-05, decoding 150 recent one-second columns per product out of
`public.heatmap_columns`. Sizes are contracts at one price level.

**Two things about this population, both found by the review, both of which narrow what
the table licenses:**

- **The sizes are stored per-second MEANS, not live wire sizes.** `_pack_tier` stores
  `total // expected` with `expected = 20` for tier 0, and a `PARTIAL` second keeps the
  divisor at 20 by design, which deflates it further. `scale_ref` is still the p99 of
  *instantaneous* sizes. So stored `t` is biased low against what the live 50 ms frame
  draws. The bias is small for GC and large for NQ, every one of whose 150 frames carries
  `FLAG_PARTIAL`.
- **The capture time is not recorded**, because the extract carried no timestamp column.
  It may share the Friday-close window that section 7 is measured over. The conclusion
  survives it: the gap between GC and ES here is a factor of five in median-over-reference,
  far larger than any session effect could account for.

| | median | p90 | p99 | p99.9 | max | `scale_ref` (median) |
|---|---:|---:|---:|---:|---:|---:|
| `GCZ6` | 2 | 5 | 13 | 197 | 198 | 11 |
| `ESU6` | 31 | 80 | 110 | 131 | 135 | 121 |
| `NQU6` | 2 | 6 | 16 | 364 | 463 | 19 |

Share of drawn cells by ramp position `t = size / scale_ref`:

| | t < .10 | .10-.25 | .25-.50 | .50-.75 | .75-1.0 | t = 1.0 |
|---|---:|---:|---:|---:|---:|---:|
| `ESU6` | 9.1% | 37.8% | 23.9% | 22.5% | 5.6% | 1.08% |
| `GCZ6` | 45.9% | 21.5% | 24.4% | 4.9% | 1.9% | 1.35% |
| `NQU6` | 34.4% | 50.3% | 12.8% | 1.3% | 0.3% | 0.9% |

⚠️ **The `NQU6` rows are corrected from what this document said before the review, and the
correction is mine to own.** 34.1% of the Nasdaq's entries in that extract are **zero
size**, against 0% on the other two products, and the original row counted them as drawn
cells. They are not drawn: the shader paints `size == 0.0` as ground. The old row read
56.8 / 33.1 / 8.4 / 0.9 / 0.2 / 0.57 and the old percentiles read 1 / 5 / 12 / 319 / 463.

**The complaint is not that the big levels are dark.** Gold's largest levels are 18x
`scale_ref`, so they clamp to `t = 1.0` and are already drawn at the top of the ramp. The
problem is that only 1.35% of gold's cells ever get there while 46% sit below `t = 0.10`,
which is the first fifth of the first ramp segment and is very close to the ground colour.
The map is nearly all floor with a scattering of single bright rows.

The S&P is the opposite and for the opposite reason: its book is flat, its median cell
already sits at `t = 0.26`, and 52% of cells are above `t = 0.25`. One linear transfer
against one anchor cannot serve both shapes.

### 2a. `thermal` has no orange in it

*Mechanism*, `palettes.ts:28-34`. The stops are `[0.05,0.11,0.36]` navy,
`[0.075,0.415,0.57]` teal, `[0.1,0.72,0.78]` cyan, `[0.55,0.83,0.665]` light green,
`[1.0,0.94,0.55]` pale yellow.

That is a cool ramp ending in pale yellow. There is no orange stop and no red stop
anywhere in it, so **no value of `t` can produce orange**. `viridis` is the same shape.
Only `inferno` carries orange, at stop 4, `[0.97,0.55,0.04]`.

So the operator's expectation is correct and independent of the scaling question. Fixing
the transfer function alone makes gold's mid-range cells brighter but they stay cyan and
green.

### 2b. A large share of columns are drawn DIMMED, and nothing above accounts for it

*Measured* by the review over 3 days of tier-0 columns, 445,320 of them, masking the
header flags byte with `0x38` for SUSPECT, DIVERGED, and UNCONFIRMED. `renderState.ts` maps
all three to the dimmed treatment and the shader draws them `mix(uGround, colour, 0.45)`.

| | RTH dimmed | RTH partial | other dimmed | other partial |
|---|---:|---:|---:|---:|
| `ESU6` | 2.9% | | 13.9% | |
| `GCZ6` | **18.6%** | | 10.7% | |
| `NQU6` | **69.9%** | **26.3%** | 21.9% | 10.9% |

In the 1,800-column gold sample that section 7 is measured over, **1,074 columns, 60% of
them, carry one of those flags**.

**This is a confound on "gold looks empty" that no part of this plan had named.** A cell
drawn at 45% of the way up from ground is dark whatever the transfer function does to `t`,
and on the Nasdaq that is most of the RTH session. `_pack_tier` sets `FLAG_UNCONFIRMED` if
**any one** of the 20 samples in a second saw the book unseeded or unconfirmed, which is
what makes the share so high.

**Changing that roll-up rule is out of scope here** and is named as such rather than left
implied. W2 lifts a dimmed column exactly as much as a clean one, because the transfer
acts on `t` and the dim acts on the resulting colour, so the 45% ratio is preserved.

## 3. Why levels disappear from the top and bottom of the chart

*Mechanism*, `src/booksmart/heatmap/column.py:24` `ROW_COUNT = 1024` and `:118`
`base_tick = mid_tick - ROW_COUNT // 2`. Every column covers exactly 512 ticks either side
of that column's own mid. Anything outside is discarded at the sampler, before the wire,
and counted in the header's `dropped` field.

So the band walks with price, and any part of the chart further than 512 ticks from the
mid at sampling time is blank because the data was never captured.

*Measured* over two days of production columns:

| | columns | with `dropped` > 0 | max `dropped` | mean in-band levels |
|---|---:|---:|---:|---:|
| `ESU6` | 149,620 | 90.1% | 405 | 809.5 |
| `GCZ6` | 149,839 | 91.6% | 771 | 578.4 |
| `NQU6` | 149,478 | 90.4% | 1,867 | 659.3 |

Nine columns in ten are throwing levels away. This confirms ledger §1.19 independently.

### What band width the operator's ask implies

*Measured*, `public.minute_bars`, 35 days to 2026-09-05:

| | tick | band now | max day | max week | 35 day |
|---|---:|---:|---:|---:|---:|
| `GCZ6` | 0.10 | 1,024 t = $102.40 | $214.80 = 2,148 t | $358.30 = 3,583 t | $681.00 = 6,810 t |
| `ESU6` | 0.25 | 1,024 t = 256 pt | 156.75 = 627 t | 277.50 = 1,110 t | 295.75 = 1,183 t |
| `NQU6` | 0.25 | 1,024 t = 256 pt | 1,124.75 = 4,499 t | 1,760.50 = 7,042 t | 2,029.50 = 8,118 t |

The S&P's band already covers more than its widest day. Gold's covers less than half of
one. The Nasdaq's covers less than a quarter.

## 4. The scale is not stable over time, and it moves by more than a factor of two

*Measured* over three days of one-second columns with more than 400 in-band levels,
grouped to hourly medians so a single spike cannot carry it:

| | hours | quietest hour | typical hour | busiest hour | span |
|---|---:|---:|---:|---:|---:|
| `ESU6` | 63 | 53 | 70 | 145 | **2.7x** |
| `GCZ6` | 62 | 16 | 25 | 35 | **2.2x** |
| `NQU6` | 63 | 11 | 17 | 29 | **2.6x** |

⚠️ **This section said "about half the ramp position in a busy hour" and that overstated
it, corrected from the review.** Half is the *extreme-hour* pair, quietest against busiest,
which is a ratio of 0.37 to 0.45. The comparison a trader actually makes is typical against
busy, which is **0.71**. Both are real; the second is the one that describes an ordinary
session. The `> 400 levels` filter also biases the medians upward, since it selects for
columns with a full band.

The drift is real rather than a query artefact: the 150-column decode in section 2 put
gold's median `scale_ref` at **11** against **25** for the three-day median, so it moved
more than twofold inside one week.

### The shader already knows about this and chose the other failure

`HeatmapEngine.ts:139-140`, in the code as it stands:

> *Per column, from that column's own scale_ref. A single current uniform would re-colour
> the whole visible history every time the p99 moves.*

That is a correct objection to the obvious alternative. Both options are bad in opposite
directions:

- **per column, today:** history is stable frame to frame, and a constant level changes
  colour as the hours pass.
- **one current uniform:** a level's colour is comparable across the screen, and the whole
  visible history re-colours every 10 seconds.

### The option neither of those is: normalise over the drawable columns

The frame carries **raw sizes**; `scale_ref` is only the denominator, and the ring already
holds one per slot. So the normalisation is entirely a client-side choice and needs no wire
change. That is W4, and B3 specifies it.

⚠️ **Two findings from the review bound what W4 can claim, and both changed its design:**

- **A percentile tied to the view span is fragile.** A 26-second `scale_ref` spike from 25
  to 109 at 20:42:15Z is 21.7% of a two-minute live view, so a p90 adopts 109 and the
  picture darkens 4.4x; the same spike is 1.4% of a thirty-minute view. No hysteresis band
  can absorb a 4.4x step without also refusing legitimate moves. **The fix is to use the
  median, which a 21.7% minority cannot move at all.** B3.2.
- **Per-column references are near constant inside any two-minute window, so W4 changes
  almost nothing at the live zoom.** Its visible effect is on tiered history, where a view
  spans hours and the drift in section 4 is what it is correcting. W4 is not the answer to
  "gold looks empty"; W2 is.

## 5. Correcting my own R1 cost estimate

**D298: the recommendation was mine and stays mine, so this correction is mine to make.**
I priced R1 in wire bytes and storage, both of which are small. The cost that binds is
**client memory**, and I did not measure it before recommending.

*Measured*, `ring.ts:21-22`: `RING_CAPACITY = 2400`. The book texture is `TEX_ROWS` wide by
`RING_CAPACITY` tall, two `u16` channels, and `HeatmapEngine.ts:330` keeps a full CPU
mirror:

| | rows | GPU texture | CPU mirror | total |
|---|---:|---:|---:|---:|
| today | 4,096 | 39.3 MB | 39.3 MB | **78.6 MB** |
| R1 at 8,192 | 8,192 | 78.6 MB | 78.6 MB | **157.3 MB** |
| R1 at 7,168 | 7,168 | 68.8 MB | 68.8 MB | **137.6 MB** |

⚠️ **This section said "8,192 is the smallest workable texture" and that is wrong,
corrected from the review.** Nothing requires a power of two: a 4,096 row band needs
`TEX_ROWS` to exceed it by whatever drift budget is wanted, and **7,168 keeps a 3,072 row
budget in the same `MAX_TEXTURE_SIZE` gate class** while costing 20 MB less.

**What makes this worth raising rather than absorbing:** R2 buys the same coverage for zero
extra memory and zero extra bytes. The shader already bins rows by zoom, and the plot is at
most about 900 pixels tall, so at 4,096 ticks of coverage the screen is already showing 4.5
ticks per pixel and tick resolution is not visible.

| | coverage | client memory | wire bytes | resolution near price |
|---|---|---:|---:|---|
| **R1** as accepted | per-product band | **+79 MB** | ~2x | full |
| **R2** binned rows | same | **+0** | ~1x or less | coarse everywhere |
| **R1+R2** two bands | both | +0 | ~2x | full when zoomed in |

The third is the layered answer the design principles ask for: keep the 1,024 tick fine
band and add a coarse wide band beside it, chosen by zoom, with a ticks-per-row shift in
the header's free `reserved1` byte at offset 37. (C2's proposal to put a second anchor in
`reserved0` still stands, and `reserved0` is a **u32**, not the u16 this document said.)

## 6. The filter is a hard cut

*Mechanism*, `HeatmapEngine.ts:142-144`. It is a step function, so a level oscillating
around the threshold snaps between its full colour and the ground colour with nothing in
between, which is the flicker the operator saw. W3 replaces the boolean with a `smoothstep`
weight. B4 specifies it.

## 7. The reference images, and what they actually require

The operator supplied two screenshots of another tool on 2026-09-05 as the target look,
scoped to the heatmap only, with *"notice how the heat lines persist across a long time
horizon"* and *"i think this is the vol threshold somewhere close to max"*.

⚠️ **The population for all of section 7 is Friday 2026-09-04, 20:28:50Z to 21:00:14Z**,
which is 16:28 to 17:00 ET: the last 31 minutes before the CME weekly close halt, when
resting depth is at its most static. Found by the review. Every persistence figure and the
whole of the 7c simulation is measured there, so **the run lengths are an upper bound on an
ordinary session** rather than a typical value.

### 7a. The persistence is already in our data. It renders as black.

*Measured*, 1,800 consecutive one-second `GCZ6` columns spanning 31.4 minutes, decoded to
absolute ticks so a moving `base_tick` cannot break a run.

| cut | levels | runs | median run | longest run | share of drawn cell-seconds in runs >= 5 min |
|---|---:|---:|---:|---:|---:|
| every level | 555 | 1,702 | 136 s | **1,800 s**, the whole window | **95.2%** |
| `t >= 0.25` | 201 | 2,269 | 7 s | 905 s | 33.2% |
| `t >= 0.75`, filter near max | 58 | 99 | 19 s | 732 s | **60.6%** |

**So the property the operator is pointing at is present.** Nothing needs to be built to
make heat lines persist. They persist, and then they are painted at the bottom of the ramp
where the ground colour is.

### 7b. The band is not what blocks this look

The reference images span **26 dollars** of gold and **21 dollars**. At a 0.1 tick that is
260 and 210 ticks, against a band of 1,024. The band is roughly four times what those views
need.

The band bites at the **much wider** zoom where the range complaint was raised, about 230
dollars or 2,300 ticks, where the band covers 44% of the pane. **W5 is not on the path to
the reference look**, and the reference look is reachable today at the reference zoom.

### 7c. What does block it, simulated on the same 1,800 columns

Share of drawn cells by ramp position.

| | <.10 | .10-.25 | .25-.50 | .50-.75 | .75-1.0 | =1.0 |
|---|---:|---:|---:|---:|---:|---:|
| today, per column, linear | **54.8%** | 29.7% | 12.2% | 1.7% | 0.4% | 1.2% |
| W4 alone, view ref, linear | **70.5%** | 24.9% | 3.2% | 0.5% | 0.1% | 0.8% |
| W4 + W2, gamma 0.7 | 36.1% | 43.8% | 18.5% | 0.6% | 0.2% | 0.8% |
| W4 + W2, gamma 0.5 | **0.0%** | 57.5% | 37.9% | 3.5% | 0.3% | 0.8% |
| W4 + W2, gamma 0.35 | 0.0% | 0.0% | 79.9% | 18.7% | 0.6% | 0.8% |

⚠️ **This table is per LEVEL and the screen is MAX-binned over `uBinTicks` rows**, found by
the review. At a bin of 5 the below-0.10 share of what is actually drawn is **43.7%, not
54.8%**, and the saturated share is 3.7% rather than 1.2%. The shape of the argument is
unchanged and the direction of every row is unchanged; the absolute numbers are the
zoomed-all-the-way-in case.

⚠️ **The "W4 alone" row was measured with a p90 denominator and is the reason the design
moved to a median.** With a median denominator W4 is close to neutral rather than darkening
by 16 points. The row is kept because it is what motivated B3.2.

**Two corrections to what I told the operator, both mine under D298.**

**W4 on its own makes the map darker, not brighter**, under the p90 it was specified with.
That is what forced W2 to ship first rather than alongside.

**A gamma control cannot fill the top of the ramp**, because it is monotonic and cannot
move mass past `t = 1.0`. At gamma 0.5 the top two bands still hold 1.1% of cells. That is
probably right, since the reference images carry four to six hot bands against scores of
blue ones, but it means **exposure is a second knob and not the same knob**.

**And it tells the ramp what shape to be.** With 95% of cells below `t = 0.5` after gamma,
the lower half of the ramp carries almost all of the information and the warm top is
correctly rare. Seven stops with four cool and three warm matches both the measured
distribution and the reference images.

⚠️ **"Four cool and three warm" is derived from GOLD and does not describe the S&P**, found
by the review. 96% of ES cells land at `t >= 0.25`, so a gamma below 1 floods it further
and it needs a gamma **above** 1. That is why the control's ship default has a different
sign per product, O4.

## 8. W1 blocks on a shipped test, and the conflict is real rather than incidental

*Measured* 2026-09-05. `palettes.test.ts:29-36` asserts that every ramp climbs strictly in
Rec. 709 luma:

```ts
expect(luma(stops[i])).toBeGreaterThan(luma(stops[i - 1]));
```

**No ramp that ends in red can satisfy it**, because luma weights green at 0.7152 and red
carries almost none. Every candidate seven-stop ramp with a warm top fails at the same
place, the step out of the bright cool stop into the warm one:

| candidate | where it breaks | luma before | luma after |
|---|---|---:|---:|
| cyan then amber then orange then red | stop 4 to 5 | 0.788 | 0.590 |
| navy to green then red to orange to yellow | stop 3 to 4 | 0.699 | 0.339 |
| viridis extended past its yellow | stop 4 to 5 | 0.871 | 0.645 |

So the operator's ask and this test cannot both stand, and the test is the thing that has
to move. That is not a licence to delete it: it encodes a property worth keeping, which is
that a hotter level must never read as a cooler one.

**The replacement invariant.** Three clauses, and the second and third split the ramp at
its own brightest stop:

1. every adjacent pair is at least **CIE76 dE 10** apart, so no two stops read as one
2. luma climbs strictly **up to the brightest stop**
3. after the brightest stop, Lab `a*` climbs strictly, so the tail gets **redder** as it
   darkens

*Measured* against the seven-stop values proposed in B1.3, all four palettes pass:

| | brightest stop | min adjacent dE | luma climbs to peak | tail reddens |
|---|---:|---:|---|---|
| `thermal` | 4 | 25.0 | yes | yes |
| `inferno` | 6 | 21.6 | yes | vacuous |
| `viridis` | 6 | 21.7 | yes | vacuous |
| `grey` | 6 | 13.4 | yes | vacuous |

Clause 3 is vacuous exactly where it should be, on the three palettes whose brightest stop
is their last. Clause 1 is new and is what catches a careless ramp: it is the assertion the
old test never made. The tightest margin is `grey` at 13.4, which is a deliberate property
of a linear grey ramp cut into seven and is why the threshold is 10 rather than 15.

Under the shipped test, `inferno`, `viridis` and `grey` still pass at seven stops and only
`thermal` fails, at stops 5 and 6, which is exactly where the operator asked for the orange
and the red.

## 9. What a per-product band width costs, read from the code

Section 5 priced R1 against `TEX_ROWS` alone. This prices the whole change, in both
languages, read from the tree at `73f57d59`. It is background for W5, not a brief.

**The wire format is already variable, and the storage column was put there for exactly
this.** `row_count` is a `H` field in the 40-byte header (`column.py:42`), `decode_column`
reads it (`:148`), and the client sizes its dense plane from it and rejects only a zero or
a level addressed outside it (`bkh2.ts:94-112`); a 512-row frame decodes today
(`bkh2.test.ts:367-373`). `band_ticks` has been a NOT NULL row column since migration 0035,
and `bkh2.test.ts:353` records that A-D12 made it one "precisely so a later widening is"
possible. **So W5 needs no migration and no format version bump.**

**What is hardcoded is the producer and the client's ring, not the format.**

| site | what it holds | what W5 does to it |
| --- | --- | --- |
| `column.py:24` | `ROW_COUNT = 1024` | a parameter of `encode_column`, default unchanged |
| `column.py:118,123,138` | `base_tick`, the bounds check, the header field | read that parameter |
| `sampler.py:81,103` | `row_count`, already a constructor parameter | wire it through to the encoder |
| `repository.py:176-177`, `main.py:1932` | publish `row_count` and `band_ticks` as the constant | publish the instrument's value |
| `reDerive.ts:22,25,30` | `COLUMN_ROWS`, `DRIFT_BUDGET`, `MIN_HEADROOM` | derived per instrument, not module constants |
| `HeatmapEngine.ts:328,507,509,537,624` | the ring construction and every `tick - baseTick` bound | read the ring's own row count |
| `ring.ts:78,121` | a `rowCount = 1024` default and the throw on a mismatch | constructed from the envelope's `band_ticks` |

⚠️ **There is a latent coupling defect in the producer and W5 walks straight into it: the
sampler and the encoder each hold their own band width and nothing makes them agree.**
`sampler.py:361-365` filters the `scale_ref` pool to `mid +/- self._row_count // 2` while
`encode_column` computes `base_tick` from the module `ROW_COUNT`. Both are 1024 today, so
the disagreement is invisible. Set the sampler's parameter alone and the p99 denominator is
computed over a band the frame does not carry, which dims every level in it and raises
nothing. **Red before green on that seam before any width moves.**

**The memory, exactly, because section 5 gave one number for one case.** `RING_CAPACITY` is
2400 (`ring.ts:22`), the ring's dense plane is `capacity x rowCount x 2` u16 (`ring.ts:84`),
the CPU staging plane is `RING_CAPACITY x TEX_ROWS x 2` u16 (`HeatmapEngine.ts:350`), and
the GPU texture is `RG16UI`, so 4 bytes a texel, at `TEX_ROWS x RING_CAPACITY` (`:285`,
`:881`).

| configuration | ring, CPU | staging, CPU | texture, GPU | delta |
| --- | --- | --- | --- | --- |
| today: 1024 rows in a 4096 texture | 9.8 MB | 39.3 MB | 39.3 MB | 88.4 MB total |
| a 2048-row band, texture unchanged | 19.7 MB | 39.3 MB | 39.3 MB | **+9.8 MB** |
| a 4096-row band, `TEX_ROWS` 8192 | 39.3 MB | 78.6 MB | 78.6 MB | **+108.1 MB** |

Section 5's "about 79 MB" is the texture doubling alone, 39.3 MB on each side of it, and it
is right about that half; the ring's own growth sits on top. **A 2048-row band is nearly
free and needs no device capability beyond what already renders. A 4096-row band is neither.**

**Row binning, priced the same way.** Keeping 2048 rows and making each row two ticks buys a
4,096-tick span for the +9.8 MB rather than the +108.1 MB, and it stays inside the
guaranteed WebGL2 texture floor instead of the operator's device maximum. It costs a
`ticks_per_row` field, which fits the spare `reserved1` byte at no change in frame size, and
a division at every `tick - base_tick` site in the table above plus `mapColumn.ts` and
`sampleAt`. **What makes it cheap for NQ in particular is the residue measurement in NEXT**:
59.8% of NQ's persistent resting size sits on `tick % 4 == 0`, so a 2-tick bin merges a
dominant level with a much smaller neighbour rather than two comparable ones.

🔑 **The transition is the risk, not the steady state, and it is the one thing here that can
break a dashboard that is running.** Two widths coexist the moment one changes: the ring
holds columns encoded on both sides of the deploy, and a history page can span it.
`ring.ts:121` throws on a column whose row count is not the ring's, and
`fetchHeatmapHistory.ts:178` takes `band_ticks` from the FIRST frame of a page and applies
it to every frame in it. So W5 needs a rule for a mixed page, and that loud throw is
something to build on rather than to remove.

⚠️ **The config half is a live-mount ordering hazard.** A per-product width belongs in
`config/templates/<product>-*.yaml`, which is bind-mounted into the running containers, so a
key the deployed image cannot parse crash-loops all three products at their next process
start. Ship the code that tolerates the key, then the key.

---

# Part B: the implementation briefs

## B0. Ground rules, and they apply to every item

### B0.1 The environment

- Work in a **dedicated git worktree**, not the main tree. Two sessions share the main
  working tree and a third writer there loses work.
- **Never run `npm run build` in `frontend/`.** `vite build` writes straight into
  `frontend/dist`, which is bind-mounted into the live caddy container and served to the
  public TLS edge, with no image, no restart and no gate in front of it. The next page load
  gets whatever the build just wrote. Use `npx tsc -b` and `npx vitest run`. Only
  `scripts/deploy.ps1` is allowed to produce a `dist`.
- **Never open, copy or print `.env.prod` or `.env.staging`.** Nothing in this work needs
  them.
- Read files with the file-reading tool, not with `cat`, `head`, `tail` or `sed -n`. Do not
  edit with `sed -i`.

### B0.2 What "done" means for one item

Three commits per item, in this order, and the order is the evidence:

1. **prefactor**, only where code has to move before the new behaviour fits. Touches **no
   test file**. If it forces an edit to an `assert`, stop: that is a change-detector test
   and it is a finding, not a chore. Following a moved symbol, an import, or a constructor
   call is **not** evidence and is not a reason to stop.
2. **red**: the failing test, alone, with the code unchanged. Run it and paste the failure.
   A test committed together with the code that passes it leaves nothing behind to show it
   ever failed.
3. **green**: the smallest code change that turns it green.

Then the mutation pass: apply the mutant the brief names, confirm the named test is what
fails, revert it, and report the result. **Mutate at the seam the user observes, not at the
line the test names.**

### B0.3 Commit messages

`scripts/hooks/commit-msg` enforces this and rejects anything else:

- subject at most **72** characters, and the summary after the `type(scope):` prefix at
  most **50**
- lowercase after the prefix, no trailing period
- a blank line before the body, body wrapped at 72
- **no em dash and no prose double hyphen**
- **no AI attribution footer of any kind.** No `Co-Authored-By`, no "Generated with". The
  hook rejects them and so does the operator's standing instruction.

Prefixes in use here: `feat(heatmap)`, `fix(heatmap)`, `test(heatmap)`, `refactor(heatmap)`.

Commit **path-scoped**: `git commit --only -- <paths>`. Never `git add -A`, never
`git stash`, never `git reset`.

### B0.4 The order, and why

**W1, then W2, then W4, then W3.** All four touch the same fragment shader source and the
same `sampleAt` method, so they are sequential in one worktree rather than parallel.

- **W1 first** because it is pure data plus one arithmetic constant in `ramp()`, and it
  depends on nothing.
- **W2 second** because it introduces the shared transfer function that W4 and W3 then
  reuse, and because it is the item that answers the operator's actual complaint.
- **W4 third** because it only swaps the denominator inside the function W2 built. Shipped
  before W2 under the original p90 design it would have made the map darker; the median in
  B3.2 makes it near-neutral, and after W2 it is safe either way.
- **W3 last** because it changes only the filter branch and has the smallest blast radius.

### B0.5 STOP and ask, do not work around

- A test was already failing before the work started.
- A file does not contain what this brief quotes it as containing.
- The change would need a wire-format change, a sampler change, a migration, or a container
  rebuild. None of W1 to W4 does; if one appears to, the brief is wrong.
- The change would touch `BaseFeed` or `BaseOptionsFeed`.
- `npx tsc -b` fails for a reason the brief did not predict.

### B0.6 The one instrument that can see a shader change

**vitest runs under jsdom, which has no WebGL2.** Every engine constructed in a unit test
takes the null-context path and every draw is a no-op. So **no vitest test can observe a
change to `FRAGMENT_SRC`.** A green vitest run is not evidence that a shader edit is
correct.

The only pixel instrument is the Playwright gate:

```
cd frontend && npm run headless:heatmap
```

It boots `/dev/heatmap?heat=1` under `VITE_USE_MOCK`, injects BKH2 frames built by
`frontend/scripts/heatFixture.mjs`, and reads rows of the drawing buffer back off the GPU.
Fixture facts a new arm needs:

- `SCALE_REF = 1000`, `ROW_COUNT = 1024`, `BASE_TICK = 20000`, `COLUMN_MS = 50`
- `frameBytes(slot)` fills rows `LEVEL_FIRST = 448` to `LEVEL_LAST = 575` with
  `size = 100 + ((row * 7 + slot * 13) % 900)`
- `frameBytesFor(slot, baseTick, levels, flags)` takes an explicit `{ row, size }` list,
  which is how an arm builds a book of one known level
- `TOL = 2`, the per-channel tolerance at 8 bits
- `GROUND = [5,5,8]`, `UNSEEDED = [33,33,41]`, `SCAR = [87,15,31]`,
  `UNCONFIRMED_MIX = 0.45`
- the probe is `window.__heatProbe`, with `feed`, `sample(y)`, `sampleRegions`,
  `setWindow`, `setPriceWindow`, `view`, `clear`, `churn`. It is installed under
  `import.meta.env.DEV` only, in `HeatmapDevPage.tsx:98-120`.

**The probe has no way to set a palette, an exposure, or a gamma.** W1 and W2 both add one,
and each brief says exactly what to add.

### B0.7 Verification commands, for every item

```
cd frontend
npx tsc -b
npx vitest run src/features/heatmap src/store/heatmapSettings.test.ts
npm run headless:heatmap
npm run check:no-legacy-client
```

*Measured* baseline on `09cd0bd7`, before any work: `npx vitest run` over those paths gives
**30 files, 358 tests, all passing** in 45 s, and `npx tsc -b` exits 0. A failure in either
before the first edit is a STOP condition under B0.5.

No Python gate is needed. W1 to W4 touch no `src/` path and no wire format.

---

## B1. W1: seven-stop ramps with a warm top, and a gradient preview

### B1.1 Why this is a blocker rather than a data edit

`HeatRamp` is a **fixed-length tuple** and the shader has **one** stop count for all four
palettes:

```ts
// frontend/src/features/heatmap/engine/palettes.ts:16
export type HeatRamp = readonly [Rgb, Rgb, Rgb, Rgb, Rgb];
```

```ts
// palettes.ts:27
export const HEAT_RAMPS: Record<HeatPalette, HeatRamp> = { ... };
```

So **all four palettes go to seven stops in the same commit**. There is no intermediate
state.

⚠️ **If the type is loosened to `readonly Rgb[]` and any one palette is left at five, the
failure is silent.** `styleUniforms()` calls `.flat()`, `draw()` calls
`gl.uniform3fv(this.uniforms.ramp, style.ramp)` at `HeatmapEngine.ts:690`, and uploading 15
floats into a 21-float uniform array **writes only the first five stops and leaves the top
two holding whatever the previously selected palette left there**. No error, no warning, a
wrong picture. Keep the tuple length fixed at seven so the type system refuses this.

### B1.2 Files touched, exhaustive

| file | change |
|---|---|
| `frontend/src/features/heatmap/engine/palettes.ts` | `HeatRamp` to 7, all four `HEAT_RAMPS`, the docstrings at `:1-7` and `:102` |
| `frontend/src/features/heatmap/engine/HeatmapEngine.ts` | `uniform vec3 uRamp[5]` at `:65`, `ramp()` at `:77-81`, the comment at `:74-76` |
| `frontend/src/features/heatmap/engine/palettes.test.ts` | four assertions rewritten, see B1.5 |
| `frontend/src/features/heatmap/HeatmapPopover.tsx` | the gradient preview, B1.6 |
| `frontend/src/features/heatmap/HeatmapPopover.test.tsx` | one added assertion, B1.6 |
| `frontend/scripts/headless-heatmap.mjs` | one added phase, B1.7 |

Nothing else. `styleUniforms()` needs **no change**: `.flat()` and `uniform3fv` are both
length-agnostic and were verified as correct by the review.

### B1.3 The target values

These are the four palettes. Operator decisions O1, O2, and O6 all land here.

```ts
export type Rgb = readonly [number, number, number];
export type HeatRamp = readonly [Rgb, Rgb, Rgb, Rgb, Rgb, Rgb, Rgb];

export const HEAT_RAMPS: Record<HeatPalette, HeatRamp> = {
  thermal: [
    [0.04, 0.09, 0.30],
    [0.06, 0.30, 0.55],
    [0.08, 0.55, 0.72],
    [0.20, 0.75, 0.62],
    [0.85, 0.88, 0.35],
    [0.98, 0.58, 0.10],
    [0.92, 0.16, 0.10],
  ],
  inferno: [
    [0.001, 0.0, 0.014],
    [0.129, 0.047, 0.291],
    [0.341, 0.063, 0.430],
    [0.553, 0.148, 0.372],
    [0.759, 0.255, 0.246],
    [0.930, 0.472, 0.098],
    [0.988, 0.998, 0.645],
  ],
  viridis: [
    [0.267, 0.005, 0.329],
    [0.269, 0.219, 0.500],
    [0.190, 0.407, 0.556],
    [0.128, 0.567, 0.551],
    [0.209, 0.718, 0.472],
    [0.565, 0.842, 0.263],
    [0.993, 0.906, 0.144],
  ],
  grey: [
    [0.10, 0.10, 0.12],
    [0.22, 0.22, 0.24],
    [0.35, 0.35, 0.37],
    [0.48, 0.48, 0.50],
    [0.63, 0.63, 0.65],
    [0.79, 0.79, 0.81],
    [0.96, 0.96, 0.97],
  ],
};
```

`thermal` is the only one that changes character: navy to blue to cyan to teal-green to
yellow-green, then **orange, then red**. `inferno` and `viridis` are their canonical curves
resampled at seven points rather than five, so they gain resolution and no new hue.
`grey` stays neutral (O6).

### B1.4 The shader change

Current, `HeatmapEngine.ts:65` and `:74-81`:

```glsl
uniform vec3 uRamp[5];
```

```glsl
// D18: one intensity ramp on bid + ask, no side hue. Bid and ask never share a
// price in a book that is not crossed, so one plane carries the information.
// Five stops rather than three so every palette shares this function (D500).
vec3 ramp(float t) {
  float s = t * 4.0;
  int i = int(min(floor(s), 3.0));
  return mix(uRamp[i], uRamp[i + 1], s - float(i));
}
```

Target:

```glsl
uniform vec3 uRamp[7];
```

```glsl
// D18: one intensity ramp on bid + ask, no side hue. Bid and ask never share a
// price in a book that is not crossed, so one plane carries the information.
// Seven stops so thermal can carry a warm top without losing its cool half.
vec3 ramp(float t) {
  float s = t * 6.0;
  int i = int(min(floor(s), 5.0));
  return mix(uRamp[i], uRamp[i + 1], s - float(i));
}
```

Three numbers change: `5` to `7`, `4.0` to `6.0`, `3.0` to `5.0`. The `min` is what keeps
`t == 1.0` from indexing `uRamp[7]`, which is out of bounds and is undefined behaviour in
GLSL rather than an error.

`initGl` needs **no change**: `gl.getUniformLocation(this.program, 'uRamp[0]')` at
`HeatmapEngine.ts:816` already names the array's first element, which is how GLSL ES names
a uniform array whatever its length.

### B1.5 The four tests that must change, and how

These are **rewrites, not repairs**. Do not try to make the new ramps satisfy the old
assertions.

**(a) `palettes.test.ts:18`, the length.** `toHaveLength(5)` becomes `toHaveLength(7)`.

**(b) `palettes.test.ts:96`, the flat length.** `toHaveLength(15)` becomes
`toHaveLength(21)`. This one is load-bearing: it is what catches the silent short-upload
described in B1.1.

**(c) `palettes.test.ts:38-54`, the exact reproduction of the old three-stop thermal.**
Delete it. It asserts that thermal's five stops are the midpoints of D18's three, which
stops being true and stops being a property anybody wants.

**(d) `palettes.test.ts:29-36`, the monotone-luma assertion.** Replace it with the
three-clause invariant from section 8 (O3). Write it as three separate `it` blocks so a
failure names which clause broke:

```ts
it('keeps every adjacent pair visually distinct', () => {
  for (const [name, stops] of Object.entries(HEAT_RAMPS)) {
    for (let i = 1; i < stops.length; i += 1) {
      const d = deltaE76(stops[i - 1], stops[i]);
      expect(d, `${name} stops ${i - 1}->${i}`).toBeGreaterThanOrEqual(10);
    }
  }
});

it('climbs in luma up to its brightest stop', () => { /* ... */ });

it('reddens after its brightest stop', () => { /* ... */ });
```

The failure message must name the palette and the stop pair without the reader opening the
test file; that is why the `expect` carries a message argument.

`deltaE76` and `lab()` are new test helpers. Put them in `palettes.test.ts` itself, not in
`src/`: they are test instruments and nothing in the product needs them.

**Do not change** `palettes.test.ts:85`, which pins `DEFAULT_STYLE`, nor the `GROUND_SETS`
assertions, nor the filter-unit coding `[0,0] [1,20] [2,50]`, nor the unknown-palette
fallback to thermal. W1 touches none of those.

### B1.6 The gradient preview (closes one of the six open judgement calls)

The Style control renders palette names as bare text today. `PALETTE_OPTIONS` in
`HeatmapPopover.tsx` is `SegOption<HeatPalette>[]` and **`SegOption.label` is a
`ReactNode`**, so a preview needs no new component.

Target: each option's label is the palette name followed by a swatch, where the swatch is a
`<span>` whose `background` is a CSS `linear-gradient(to right, ...)` **generated from
`HEAT_RAMPS[palette]`**, never hand-typed.

```tsx
const swatch = (p: HeatPalette): string =>
  `linear-gradient(to right, ${HEAT_RAMPS[p]
    .map((c) => `rgb(${c.map((v) => Math.round(v * 255)).join(' ')})`)
    .join(', ')})`;
```

**The text must stay**, because `HeatmapPopover.test.tsx` queries the palette buttons by
name and those queries must not be rewritten.

Acceptance: an added assertion that the swatch element for `thermal` has a
`linear-gradient` background containing **seven** `rgb(` groups. That is the criterion the
review found missing, and it is what makes "generated, not hand-typed" checkable.

### B1.7 The pixel gate arm

`headless-heatmap.mjs` has no assertion on the ramp at all today. Add a **phase 9**, after
the existing phase 8, following the shape phase 8 already uses.

The arm exploits two exact points of the seven-stop function. With `SCALE_REF = 1000`:

| fed size | `t` | `s = t*6` | resolves to |
|---:|---:|---:|---|
| 500 | 0.5 | 3.0 | exactly `uRamp[3]`, no interpolation |
| 1000 | 1.0 | 6.0 | exactly `uRamp[6]`, through the `min` clamp |

So:

1. `probe.clear()`, then feed 40 columns of `frameBytesFor(slot, BASE_TICK, [{ row: 512,
   size: 500 }])`, set a price window that puts row `512 + VIEWPORT_BASE_OFFSET` mid-pane
   at a `pxPerTick` that bins at 1, and assert the sampled row is within `TOL` of
   `thermal` stop 3 at 8 bits, which is `[51, 191, 158]`.
2. Repeat with `size: 1000` and assert stop 6, `[235, 41, 26]`.

**Assertion 2 is the one that matters**: under the shipped five-stop shader, `t = 1.0`
resolves to the old top stop `[1.0, 0.94, 0.55]`, a pale yellow, which is nowhere near
`[235, 41, 26]`. It fails red before the change and passes after. Assertion 1 catches an
off-by-one in the new `min(floor(s), 5.0)`.

Follow phase 8's premise discipline: assert first that the arm's rows map onto pixels at
all, so a miss cannot pass vacuously.

### B1.8 Red-first ordering for W1

1. **red commit** `test(heatmap): pin the seven-stop warm ramp`, carrying the rewritten
   `palettes.test.ts` assertions from B1.5, the popover assertion from B1.6, and the gate
   phase from B1.7, with **no** change to `palettes.ts` or the shader. Run all three and
   paste the failures.
2. **green commit** `feat(heatmap): give thermal a warm top at seven stops` — `palettes.ts`,
   the shader, the popover.

There is no prefactor. Nothing has to move first.

### B1.9 Mutations, applied after green

| mutant | expected to fail |
|---|---|
| `float s = t * 6.0;` back to `t * 5.0` | gate phase 9 assertion 1 |
| `min(floor(s), 5.0)` to `min(floor(s), 4.0)` | gate phase 9 assertion 2 |
| drop one stop from `thermal`, leaving six | `tsc -b`, then the flat-length test |
| swap `thermal` stops 5 and 6 | the "reddens after its brightest stop" test |

Each applied, the named failure confirmed, then reverted. Report all four.

---

## B2. W2: exposure and contrast, per product, persisted

### B2.1 What it is

Two new per-product settings that reshape the size-to-ramp mapping:

- **exposure**, a linear gain on the raw share, which is what lets a product whose top
  never reaches the ramp's top get there
- **gamma**, a power curve on the clamped result, which is contrast

`t = pow(clamp(rawShare * exposure, 0, 1), gamma)`

Gamma below 1 lifts the mid-tones and brightens; above 1 it pushes them down and restores
contrast to a flooded book. **The useful default has a different sign on different
products** (O4), which is why the control is per product.

### B2.2 Files touched, exhaustive

| file | change |
|---|---|
| `frontend/src/store/heatmapSettings.ts` | 2 fields, 2 defaults, a **new float validator**, version bump, migrate branch |
| `frontend/src/store/heatmapSettings.test.ts` | `HEATMAP_DEFAULTS` literal at `:12-21`, plus new validator arms |
| `frontend/src/features/heatmap/engine/palettes.ts` | `HeatmapStyle`, `DEFAULT_STYLE`, `styleOf`, `StyleUniforms`, `styleUniforms`, and the **new transfer function** |
| `frontend/src/features/heatmap/engine/palettes.test.ts` | `DEFAULT_STYLE` literal at `:85`, plus the transfer-function value table |
| `frontend/src/features/heatmap/engine/HeatmapEngine.ts` | 2 uniforms, `ramp` neighbourhood in `FRAGMENT_SRC`, `Uniforms`, `initGl`, `draw`, `sampleAt` |
| `frontend/src/features/heatmap/HeatmapPopover.tsx` | two sliders |
| `frontend/src/features/heatmap/HeatmapPopover.test.tsx` | two control assertions |
| `frontend/src/features/heatmap/HeatmapDevPage.tsx` | one probe method, B2.8 |
| `frontend/scripts/headless-heatmap.mjs` | one added phase, B2.8 |
| `frontend/src/features/heatmap/engine/engineBins.test.ts` | `exposure: 1, gamma: 1` into six `setStyle` literals, B2.4a |
| `frontend/src/features/heatmap/chart/useChartHeatmap.test.tsx` | the same two keys into three expected style objects, B2.4a |

⚠️ **The last two rows are the correction of a defect in this brief, found by the W2 run
and verified from outside it. They were missing, and the word "exhaustive" above was
wrong.** Making `HeatmapStyle` carry two required fields is a change to a shape that two
test files observe, so both break the moment `styleOf` emits the keys. B2.4a is the whole
of it; read it before you start, because the edits do not belong in the same commit as the
rest of the tests.

### B2.3 The store, and the trap in it

**The shipped validator truncates**, `heatmapSettings.ts:50-53`:

```ts
function int(v: unknown, fallback: number, lo: number, hi: number): number {
  if (typeof v !== 'number' || !Number.isFinite(v)) return fallback;
  return Math.min(hi, Math.max(lo, Math.trunc(v)));
}
```

⚠️ **Validating gamma with `int()` stores 0.5 as 0, and `pow(t, 0.0)` is 1.0 for every
non-zero `t`, which paints every drawable cell at the top stop with no error anywhere.**
Found by the review. This is the single most dangerous line in W2.

Add a **separate** float validator. Do not modify `int()`; the two existing fields want
truncation.

```ts
/** Both curve controls reach a shader uniform, and a zero gamma paints the whole
 *  map at the top stop, so the floor is above zero rather than at it. */
function num(v: unknown, fallback: number, lo: number, hi: number): number {
  if (typeof v !== 'number' || !Number.isFinite(v)) return fallback;
  return Math.min(hi, Math.max(lo, v));
}
```

Fields, defaults and ranges:

```ts
  /** Linear gain on the raw share, applied before the clamp. */
  exposure: number;   // num(v, 1.0, 0.25, 4.0)
  /** Contrast. Below 1 lifts the mid-tones, above 1 restores a flooded book. */
  gamma: number;      // num(v, 1.0, 0.2, 3.0)
```

`HEATMAP_DEFAULTS` gains `exposure: 1.0, gamma: 1.0`. **The defaults are 1.0 and not the
per-product recommendations in B2.6**: 1.0 is the identity, so a fresh install draws
exactly what it draws today and the change is opt-in until the operator sets it.

**Version bump is mandatory.** `HEATMAP_SETTINGS_VERSION` goes 1 to 2, and the docstring at
`:82-84` already says why: zustand's merge is shallow, so a stored `byProduct` replaces the
default one whole and a missing field rehydrates as `undefined`. `migrateHeatmapSettings`
needs no new branch beyond routing through `withHeatmapDefaults`, which it already does,
but the version must move or existing installs get `undefined` into a uniform.

`heatmapSettings.test.ts:12-21` pins `HEATMAP_DEFAULTS` as a literal and must gain the two
fields. Add arms for the new validator that pin the two failures it exists to prevent: a
gamma of `0` clamps to `0.2` and not to `0`, and a gamma of `0.5` survives as `0.5` rather
than truncating.

### B2.4 The transfer function, in ONE place

The review's blocker: the shader and the CPU mirror must agree, and there is no test
environment that can run both. So the arithmetic lives in **one TypeScript function**, the
CPU path calls it, and the shader mirrors it line for line.

Add to `palettes.ts`:

```ts
/**
 * Size to ramp position, and the only definition of it.
 *
 * `FRAGMENT_SRC` mirrors this line for line. jsdom has no WebGL2, so no unit test
 * can execute the shader copy; the headless gate is what pins the two together.
 *
 * The filter is deliberately NOT applied here: it compares the RAW share, so that
 * the threshold means what its label says whatever the curve controls are set to.
 */
export function heatT(size: number, ref: number, exposure: number, gamma: number): number {
  const raw = size / Math.max(ref, 1);
  return Math.pow(Math.min(1, Math.max(0, raw * exposure)), gamma);
}

/** The share the volume filter compares, before either curve control. */
export function rawShare(size: number, ref: number): number {
  return Math.min(1, size / Math.max(ref, 1));
}
```

**The filter compares `rawShare`, not `heatT`.** This is a decision, it is mine, and the
reason it is worth stating: the control is labelled "Threshold %" and its docstring at
`heatmapSettings.ts:18` says "percent of the column's `scale_ref`". If the filter moved
with exposure and gamma, turning up the brightness would change what is hidden, which no
user expects. Keeping it on the raw share also means **the five shipped filter tests in
`engineBins.test.ts:242-324` keep asserting exactly what they assert today**, because at
exposure 1 and gamma 1 the raw share is exactly today's `t`.

⚠️ **That last sentence said those tests "keep passing unchanged" until 2026-09-06, and it
was wrong in a way worth keeping visible, because it is the same error twice in one plan.**
It is true of the filter's ARITHMETIC and false of the STYLE OBJECT's TYPE. Not one of
those five arms changes what it expects, and every one of them stops compiling, because
each constructs a `HeatmapStyle` literal and B2.6 gives that type two required fields.
I checked the filter semantics and never checked the constructor shape, which is the same
class of miss as B2.2 calling its list exhaustive. **The rule it teaches: adding a required
field to a type is a change to every literal of that type, and the test files that build
one are in scope by construction.**

### B2.4a The two observers of the style object

**Two test files construct or compare a `HeatmapStyle` and neither was in B2.2.** They are
the complete set: only four files in `frontend/src` mention `setStyle` at all, and the
other two are production (`useChartHeatmap.ts` and `HeatmapEngine.ts` itself), both of
which B2.6 already covers.

**`engine/engineBins.test.ts`, six literals**, at `:246`, `:259`, `:275`, `:282`, `:304`
and `:317`, each of this shape:

```ts
    engine.setStyle({
      palette: 'thermal',
      lightMode: false,
      filter: { unit: 'percent', level: 20 },
    });
```

Each gains `exposure: 1, gamma: 1`. Without it `npx tsc -b` fails on all six with TS2345,
"missing the following properties from type 'HeatmapStyle': exposure, gamma".

**`chart/useChartHeatmap.test.tsx`, three whole-object assertions**, at `:1061-1065`,
`:1085-1089` and `:1136-1140`. The first two are `expect(spies.style).toHaveBeenCalledWith({
... })` and the third is `expect(spies.style.mock.calls.at(-1)?.[0]).toEqual({ ... })`.
Each expected object gains the same two keys. These fail at RUNTIME rather than at compile
time, so a type-level dodge cannot save them: `styleOf` has to emit the fields for the
engine to receive them, and a deep-equality assertion fails on an extra key whatever the
declaration says. That is why **optional fields with a `?? 1` default are not an escape**,
and W2 must not reach for one.

🔑 **Both edits ride in the GREEN commit, never in the red one, and the ordering is forced
rather than chosen.** Writing `exposure: 1` into a literal before the field exists is
itself a compile error, so a red commit carrying them would not be red for the stated
reason. Red therefore lands with these two files untouched and `tsc -b` failing on the
missing `heatT` export, exactly as B2.11 says.

**Neither edit is change-detector evidence, and D497 is what decides that.** The six
`setStyle` calls are ARRANGE, and an arrange edit is explicitly not evidence. The three
assertions are an ASSERT edit, which normally would be, except that the doctrine's own
qualifier applies first: an assert edit counts as evidence about the TEST only once the
change is shown to be behaviour-preserving, and this one is not. The style object really
does gain two fields that really do reach the shader. So those three arms are a test
correctly objecting to a real shape change, which is the other cause of the same signal.

### B2.5 The shader

Current, `HeatmapEngine.ts:141-147`:

```glsl
  float t = clamp(size / max(float(meta.r), 1.0), 0.0, 1.0);
  bool filtered = (uFilterUnit == 1 && t * 100.0 < uFilterLevel)
               || (uFilterUnit == 2 && size < uFilterLevel);
  vec3 colour = (size == 0.0 || filtered) ? uGround : ramp(t);
  if (meta.g == ${TREATMENT_CODE.unconfirmed}u) {
    colour = mix(uGround, colour, 0.45);
  }
```

Target:

```glsl
  // `heatT` in palettes.ts is the definition; this mirrors it. The clamp lands
  // after the gain, so a level above the reference keeps the head room that
  // exposure spends. The filter reads `rawShare`, capped at 1 as it is.
  float raw = size / max(float(meta.r), 1.0);
  float t = pow(clamp(raw * uExposure, 0.0, 1.0), uGamma);
  bool filtered = (uFilterUnit == 1 && min(raw, 1.0) * 100.0 < uFilterLevel)
               || (uFilterUnit == 2 && size < uFilterLevel);
  vec3 colour = (size == 0.0 || filtered) ? uGround : ramp(t);
  if (meta.g == ${TREATMENT_CODE.unconfirmed}u) {
    colour = mix(uGround, colour, 0.45);
  }
```

⚠️ **`raw` is NOT clamped, and that is the correction of a defect this section shipped
with. Do not put the clamp back.** Until 2026-09-06 the target above read
`float raw = clamp(size / max(float(meta.r), 1.0), 0.0, 1.0);`, carried forward from the
pre-W2 line, which computed `t` in one step and so clamped in the only place available.
B2.4's `heatT` clamps **after** the gain. The two therefore disagreed, in a plan whose
stated blocker was that the shader and the CPU mirror must agree.

**Measured over nine inputs**: they agree everywhere except a size **above** the column's
reference with exposure **below** 1, where the gap runs from 0.05 to 0.5 in `t`. At size
2000 against ref 1000 at exposure 0.5, `heatT` answers 1.0 and the clamped-first shader
answered 0.5, which is the top stop against stop 3. **Not a rare corner**: `scale_ref` is a
p99, so about 1% of levels sit above it by construction.

It is also the wrong picture. Clamping first flattens every level at or above the reference
onto one value, so turning exposure down drains the rare hot bands along with the flood
they are meant to stand out from. Clamping after leaves the tail its head room, which is
the long blue bands and rare red ones in the operator's reference images.

Landed red first on `heatmap-w1`: `4d64c46f` adds a gate arm at size 2000 and exposure 0.5
wanting the top stop, which failed with `0 of 2504px`, and `59a34cd9` is the one-line fix.
Recorded as **D509**.

Two new uniforms beside the others at `:65-70`:

```glsl
uniform float uExposure;
uniform float uGamma;
```

**The transfer runs before the 0.45 dim mix, and that is not a choice.** Exposure and gamma
act on `t`; the mix acts on the colour the ramp returned. There is no ordering in which
they could swap without deliberately restructuring the shader, and nothing wants that.
The consequence is worth knowing: a dimmed column brightens exactly as much as a clean one,
the mix stays a 45% ratio of whatever the transfer produced, and **the gate's existing
`UNCONFIRMED_MIX` ratio assertion is therefore unaffected by W2**.

### B2.6 Plumbing, all six links

Miss any one and the uniform silently keeps its default of 0.0, which for gamma paints the
whole map at the top stop.

1. `HeatmapStyle` in `palettes.ts:72-76` gains `exposure: number; gamma: number;`
2. `DEFAULT_STYLE` at `:79-83` gains `exposure: 1, gamma: 1`
3. `styleOf(settings)` at `:91-99` passes both through from the stored slice
4. `StyleUniforms` at `:101-110` gains both
5. `styleUniforms(style)` at `:115-125` copies both
6. `Uniforms` at `HeatmapEngine.ts:204-223` gains `exposure` and `gamma`; `initGl` at
   `:814-821` adds `gl.getUniformLocation(this.program, 'uExposure')` and `'uGamma'`;
   `draw` at `:689-695` adds `gl.uniform1f(this.uniforms.exposure, style.exposure)` and the
   same for gamma

`palettes.test.ts:85` pins `DEFAULT_STYLE` as a literal and must gain both fields.

**Per-product recommended ship values (O4, O5), which the operator sets in the UI rather
than the code shipping them as defaults:**

| | exposure | gamma | why |
|---|---:|---:|---|
| `GC` | 1.0 | **0.5** | median cell sits at raw 0.18; gamma 0.5 lifts it to 0.42 |
| `ES` | 1.0 | **1.5** | 96% of cells at raw >= 0.25, so it needs the opposite sign |
| `NQ` | 1.0 | **0.7** | corrected p50 raw 0.11, p90 0.32; a milder lift than gold |

Exposure stays 1.0 on all three because every product's p99 raw share is already near or
past 1.0, so there is no unreachable ramp top to pull down. Exposure is the knob for when
that stops being true.

### B2.7 The controls

Follow the popover's existing `ov-range` pattern rather than `NumberField`. `NumberField`
accepts floats but clamps only at `min={0}`, which would let a user type a gamma of 0 and
hit the failure B2.3 exists to prevent.

```tsx
<label className="ov-field">
  <span>Contrast</span>
  <input
    className="ov-range"
    type="range"
    min={0.2}
    max={3}
    step={0.05}
    value={settings.gamma}
    onChange={(e) => set(product, { gamma: Number(e.target.value) })}
  />
  <b className="mono">{settings.gamma.toFixed(2)}</b>
</label>
```

The same shape for Exposure at `min={0.25} max={4} step={0.05}`. A range input cannot
produce a value outside its bounds, which is the point.

Acceptance: `HeatmapPopover.test.tsx` gains an assertion per control that it renders with
the stored value and that moving it calls `set` with a number in range.

### B2.8 The pixel gate arm, and the probe change it needs

**`window.__heatProbe` cannot set a style today.** Add one method to
`HeatmapDevPage.tsx`'s probe object, beside the existing ones at `:99-119`:

```ts
        setStyle: (style) => engine.setStyle(style),
```

and its declaration in the `Window` interface at `:34-55`. It is DEV-only like the rest.

Then a **phase 10** in `headless-heatmap.mjs`:

1. feed 40 one-level columns at `size: 250`, `SCALE_REF = 1000`, so raw is 0.25
2. `probe.setStyle({ palette: 'thermal', lightMode: false, filter: null, exposure: 1,
   gamma: 1 })` and assert the pixel is `ramp(0.25)`, which at `s = 1.5` is the midpoint of
   stops 1 and 2, `[18, 108, 162]` at 8 bits
3. `probe.setStyle({ ..., gamma: 0.5 })` and assert the pixel is `ramp(0.5)`, which is
   exactly stop 3, `[51, 191, 158]`
4. `probe.setStyle({ ..., gamma: 1, exposure: 2 })` and assert the pixel is also
   `ramp(0.5)`, the same `[51, 191, 158]`

**Steps 3 and 4 together are what pin the two knobs as distinct operations** on the same
input, which a single-knob arm cannot do. Step 2 is the identity control: it must draw
exactly what the shipped shader draws, and if it does not, the plumbing is wrong rather
than the curve.

Add a fifth step for the filter decision in B2.4: with `gamma: 0.5` and
`filter: { unit: 'percent', level: 30 }`, the cell must be **ground**, because the filter
reads the raw 0.25 and not the transferred 0.5. Under a shader that filtered on the
post-transfer `t`, it would be drawn.

### B2.9 The mirror on the CPU

`HeatmapEngine.ts:565-572`, currently:

```ts
    const t = Math.min(1, best / Math.max(slot.scaleRef, 1));
    const { filterUnit, filterLevel } = this.style;
    if ((filterUnit === 1 && t * 100 < filterLevel) || (filterUnit === 2 && best < filterLevel)) {
      return null;
    }
```

Target:

```ts
    const share = rawShare(best, slot.scaleRef);
    const { filterUnit, filterLevel } = this.style;
    if ((filterUnit === 1 && share * 100 < filterLevel) || (filterUnit === 2 && best < filterLevel)) {
      return null;
    }
```

`sampleAt` returns sizes and prices, not colours, so it needs `rawShare` and **not**
`heatT`. That is why the two are separate exports. The `heatT` call site is the shader
mirror and the vitest value table; do not add a `heatT` call here looking for symmetry.

### B2.10 The vitest value table

`heatT` is pure TypeScript and jsdom runs it fine. Pin it in `palettes.test.ts` against a
table, which is the half of the CPU/GPU agreement that a unit test *can* see:

| size | ref | exposure | gamma | expected `t` |
|---:|---:|---:|---:|---:|
| 250 | 1000 | 1 | 1 | 0.25 |
| 250 | 1000 | 1 | 0.5 | 0.5 |
| 250 | 1000 | 2 | 1 | 0.5 |
| 1000 | 1000 | 1 | 1 | 1 |
| 2000 | 1000 | 1 | 1 | 1 |
| 250 | 1000 | 8 | 1 | 1 |
| 100 | 0 | 1 | 1 | 1 |
| 0 | 1000 | 1 | 0.5 | 0 |

The last two are the guards: a zero reference must divide by the clamped 1 rather than
producing `Infinity`, and a zero size must stay 0 under a fractional gamma rather than
becoming 1.

### B2.11 Red-first ordering for W2

1. **red commit** `test(heatmap): pin the exposure and contrast curve`, carrying the `heatT` table
   from B2.10, the store validator arms from B2.3, the popover assertions from B2.7, the
   gate phase from B2.8. No production change.
2. **green commit** `feat(heatmap): add per-product exposure and contrast`, carrying everything in
   B2.3 to B2.9, **plus the two observer files from B2.4a**. They belong here and cannot go
   in the red commit, because the field they name does not exist yet at red.

⚠️ **The red commit was already landed on `heatmap-w1` as `16c0b5e0` on 2026-09-06, with
`f83461c3`, `7628d8a4` and `38e03cca` carrying the report around it.** Its state is the one
B2.11 asks for and it does not need redoing: `tsc -b` fails with exactly one error, TS2305
on the missing `heatT` export; 14 vitest arms fail across the three touched files; the gate
fails one assertion, `the probe exposes setStyle -- no style probe in this build`, with
phases 1 to 9 still green. Step 2 is what remains.

### B2.12 Mutations

| mutant | expected to fail |
|---|---|
| `pow(clamp(raw * uExposure, 0.0, 1.0), uGamma)` to `pow(raw, uGamma)` | gate phase 10 step 4 |
| the same to `clamp(raw * uExposure, 0.0, 1.0)` | gate phase 10 step 3 |
| validate `gamma` with `int()` instead of `num()` | the store arm that pins 0.5 surviving |
| filter on `t * 100.0` instead of `raw * 100.0` | gate phase 10 step 5 |
| drop `gl.uniform1f(this.uniforms.gamma, ...)` from `draw` | gate phase 10 step 3 |

---

## B3. W4: one denominator across the drawable columns

### B3.1 The blocker this fixes

The plan's original design cached the view denominator against `regionKey`, computed at
`useChartHeatmap.ts:336` as `${plot.opens[0]}|${plot.opens.length}|${plot.slots}|${plot.plotW}`.
The review found that wrong in three separate ways:

- it changes **per bar** on a live chart, so the denominator would be recomputed constantly
  for a view that did not move
- on a pan or a zoom it changes **before** the 250 ms debounced fetch lands, and `fetchOnce`
  calls `engine.clear()` at `:215` and then ingests with the key unchanged, so the
  denominator would be computed from the **old ring** and never refreshed
- at mount it changes while the ring is still empty

**So the trigger must be ring state, not view state.** It also must live inside the engine:
`columnSource.contract.test.ts:125-136` forbids the engine importing anything matching
`services/ws` or `fetchHeatmapHistory`, and a denominator computed in the fetch hook and
pushed down would invert that dependency.

### B3.2 The statistic (decided, mine)

**The median of the `scale_ref` values of the drawable columns.**

Not a p90, which is what this plan said before the review. The review measured a 26-second
`scale_ref` spike from 25 to 109 at 20:42:15Z. That is 21.7% of a two-minute live view, so
a p90 adopts 109 and the whole picture darkens 4.4x; it is 1.4% of a thirty-minute view, so
the same spike does nothing there. A statistic whose answer depends that strongly on how
far the user happens to be zoomed out is not usable, and no hysteresis band can absorb a
4.4x step without also refusing legitimate moves.

**A median cannot be moved by a 21.7% minority at all.** It also makes W4 close to neutral
at the live zoom rather than darkening by 16 points, which is what the section 7c row
measured under the p90 and what forced W2 to ship first.

The cost of a median is that a view split half quiet and half busy adopts the quiet scale
and the busy half saturates. Saturation is the top of the ramp, which is where the biggest
levels belong, so that failure is in the acceptable direction.

⚠️ **"View" here means the DRAWABLE RING, not the window on screen, and the identifiers are
named for the ring so that nobody has to infer it.** `oldestDrawable()` at
`HeatmapEngine.ts:770-775` returns `Math.max(firstAbsIdx, lastAbsIdx - RING_CAPACITY + 1)`,
so the span is up to 2,400 columns, which is two minutes at the live cadence; the window
actually painted is a subset of that, clamped by `resolveTimeWindow` in `timeWindow.ts`.
Computing over the painted subset instead is the obvious reading of the word "view" and it
is the wrong one, because the denominator would then move on every pan and every zoom, so
the whole book would repaint as the user scrolled. That is a worse artefact than the
column-to-column flicker this exists to remove. **So the names are `ringRef`, `uRingRef` and
`refreshRingRef`**, and an implementation that computes over the painted window is wrong
however green it tests.

### B3.3 The trigger and the fallback (decided, mine)

- Recompute **at most once per `ingest()` call**, and only when at least
  `REF_EVERY_COLUMNS = 20` columns have arrived since the last recompute, or when there is
  no held value. At the live 50 ms cadence that is once per second, which matches the
  server's own 10-second recompute being coarser still. **Counter-based, not clock-based**,
  so it is deterministic and needs no fake timers in a test.
- `clear()` resets the counter and drops the held value. `setColumnPeriod` already calls
  `clear()` at `HeatmapEngine.ts:626`, so it is covered and needs no separate hook.
- **Zero drawable columns**: keep the last held value. A momentary empty ring must not
  restyle the map.
- **A fresh engine with no held value**: `ringRef` stays `null` and the uniform uploads as
  `0.0`, and the shader falls back to the column's own `scale_ref`, which is exactly
  today's behaviour.

**That fallback is also the rollback.** Forcing `uRingRef` to 0 reproduces the shipped
picture exactly, with no other edit, and B3.6's `ringRefEnabled` is the field that does it.

- **Hysteresis**: adopt a newly computed median only when it differs from the held one by
  more than **15%**. One stored number, one comparison. With a median the value is already
  stable, so this is against slot-roll jitter rather than against spikes.

### B3.4 Files touched, exhaustive

| file | change |
|---|---|
| `frontend/src/features/heatmap/engine/ring.ts` | one read-only accessor, B3.5 |
| `frontend/src/features/heatmap/engine/ring.test.ts` | arms for it |
| `frontend/src/features/heatmap/engine/HeatmapEngine.ts` | `uRingRef` uniform, the recompute, `Uniforms`, `initGl`, `draw`, `clear`, `sampleAt` |
| `frontend/src/features/heatmap/engine/engineRingRef.test.ts` | new file, B3.9 |
| `frontend/src/store/heatmapSettings.ts` | one docstring line, B3.8 |
| `frontend/src/features/heatmap/engine/palettes.ts` | nothing. `heatT` already takes `ref` as a parameter |
| `frontend/src/features/heatmap/HeatmapDevPage.tsx` | one added probe method, B3.6 |
| `frontend/scripts/heatFixture.mjs` | one added parameter on `frameBytesFor`, B3.9 |
| `frontend/scripts/headless-heatmap.mjs` | one added phase |

**`useChartHeatmap.ts` is not touched.** That is the point of B3.1.

⚠️ **`heatFixture.mjs` was missing from this table until 2026-09-06 and B3.9 needs it**, which
is the same defect that stopped W2 at its scope gate: a file the work provably has to touch,
absent from a list the brief calls exhaustive. Found by me before dispatch this time rather
than by the run. Nothing else moved; the table is otherwise as it was.

### B3.5 The ring accessor

`ColumnRing` holds `scaleRefs` as a private `Uint16Array(capacity)` at `ring.ts:72` and
`:91`, written at `:142`. `read(absIdx)` returns a `RingSlot` carrying `scaleRef`, but it
also allocates an object and a `subarray` view per call, and W4 would call it up to 2,400
times. Add a purpose-built accessor instead:

```ts
  /**
   * The `scale_ref` of every live slot in `[from, to]`, appended to `out`.
   *
   * A dedicated reader rather than a loop over `read()`: that allocates a slot
   * object and a subarray view per column, and the caller wants 2,400 numbers.
   *
   * @returns how many it wrote.
   */
  collectScaleRefs(from: number, to: number, out: Uint16Array): number {
    let n = 0;
    for (let absIdx = from; absIdx <= to && n < out.length; absIdx += 1) {
      const slot = absIdx % this.capacity;
      if (this.slotIdx[slot] === absIdx) {
        out[n] = this.scaleRefs[slot];
        n += 1;
      }
    }
    return n;
  }
```

The `slotIdx` generation check is the same one `read()` makes and is what skips holes. Do
not drop it: a hole would otherwise contribute a stale reference from two minutes ago.

### B3.6 The engine

New private state in the private field block, beside `private uniforms` and
`private lastAbsIdx`, around `HeatmapEngine.ts:297-306`. `RING_CAPACITY` is already imported
at `:34`, so the scratch array needs no new import:

```ts
  private ringRef: number | null = null;
  private ringRefEnabled = true;
  private columnsSinceRef = 0;
  private readonly refScratch = new Uint16Array(RING_CAPACITY);
```

`ringRefEnabled` is the rollback switch B3.3 promises, made real rather than described. Its
setter is the whole of the public surface W4 adds:

```ts
  /**
   * Turn the ring denominator off, which restores the shipped per-column one.
   *
   * The documented rollback for this item. Flipping the field's initialiser to
   * `false` backs W4 out with no other edit, and gate phase 11 step 3 is what
   * proves that path still draws the shipped picture.
   */
  setRingRefEnabled(on: boolean): void {
    this.ringRefEnabled = on;
  }
```

⚠️ **This setter and its probe are not optional extras, and W4 cannot be verified without
them.** B3.3 makes the fallback unreachable once any column has arrived, because the
recompute fires on the first `ingest()` when there is no held value, so there is no ordinary
sequence that draws a column while `uRingRef` is 0. A gate arm for the fallback therefore
needs a way in, and the fallback is also the rollback, which B5 promises and nothing
currently tests. It was missing from this brief until 2026-09-06.

`clear()` does **not** touch `ringRefEnabled`. It drops the computed value; the switch is a
deliberate setting and a `clear()` that reset it would make the gate's step 3 depend on
whether a fetch happened to run between the call and the draw.

The recompute, called **once at the end of `ingest()`**, after the per-column loop:

```ts
  /**
   * One denominator for every drawable column, so a level's colour is comparable
   * across the ring instead of against whichever 60-second p99 was current when
   * its own column was sampled.
   *
   * The median, not a high percentile: a 26-second spike is a fifth of a
   * two-minute ring and a fortieth of a thirty-minute one, so a p90 makes the
   * picture depend on how far the user is zoomed out. A median cannot be moved
   * by a minority at all.
   */
  private refreshRingRef(): void {
    if (this.lastAbsIdx === null) {
      return; // keep what is held; an empty ring must not restyle the map
    }
    const first = this.oldestDrawable();
    const n = this.ring.collectScaleRefs(first, this.lastAbsIdx, this.refScratch);
    if (n === 0) {
      return;
    }
    const sorted = this.refScratch.slice(0, n).sort();
    const next = sorted[Math.floor((n - 1) / 2)];
    if (this.ringRef === null || Math.abs(next - this.ringRef) > this.ringRef * 0.15) {
      this.ringRef = next;
    }
  }
```

⚠️ **Do not write that guard as `if (first === null || this.lastAbsIdx === null)`.**
`oldestDrawable()` is declared `: number` and returns `0` rather than `null` on an unseeded
engine (`HeatmapEngine.ts:780-785`), so comparing it to `null` is TS2367, "no overlap", and
`npx tsc -b` fails. `lastAbsIdx` alone is the unseeded signal, and it has to be tested
before `oldestDrawable()` is used rather than beside it.

⚠️ **`sort()` on a `Uint16Array` is numeric.** `TypedArray.prototype.sort` sorts numerically
by default, unlike `Array.prototype.sort`, which sorts as strings. That difference is why
this uses the typed array's own `slice` rather than converting to a plain array.

The trigger, at the end of `ingest()`:

```ts
    this.columnsSinceRef += columns.length;
    if (this.ringRef === null || this.columnsSinceRef >= REF_EVERY_COLUMNS) {
      this.columnsSinceRef = 0;
      this.refreshRingRef();
    }
```

It goes **after the `for` loop closes at `HeatmapEngine.ts:397`**, on the last line of
`ingest()` before its closing brace. The early `return` for `disposed` at `:358-360` sits
above it and is correct to skip it.

`clear()` at `:607-615` gains `this.ringRef = null; this.columnsSinceRef = 0;`.

`REF_EVERY_COLUMNS = 20` as a module constant beside `TEX_ROWS`.

### B3.7 The shader

One new uniform beside the others:

```glsl
uniform float uRingRef;
```

⚠️ **A uniform is three sites here, not one, and the GLSL line above is only the first.**
The `Uniforms` type around `HeatmapEngine.ts:229` gains
`ringRef: WebGLUniformLocation | null;`, and the object literal built at `:812` gains
`ringRef: gl.getUniformLocation(this.program, 'uRingRef'),`. Miss either and `tsc` fails on
the upload line below, which is the cheap failure; what it is worth naming for is that the
upload reads as the whole change and is not.

and the reference line changes:

```glsl
  // One denominator across the ring when there is one, the column's own when
  // there is not. Zero is the fresh-engine case and is also the rollback.
  float ref = uRingRef > 0.0 ? uRingRef : float(meta.r);
  float raw = size / max(ref, 1.0);
```

⚠️ **`raw` carries no clamp, and this line was corrected on 2026-09-06 for the same reason
B2.5 was.** It read `clamp(size / max(ref, 1.0), 0.0, 1.0)` while it stood, which would have
re-introduced the defect W2 has just had fixed. The clamp belongs on `raw * uExposure`, one
line below, where `heatT` puts it. **W4 changes the denominator and nothing else about the
transfer**, so if your edit touches the clamp, the pow, or the filter line, it has gone too
far. D509.

Everything below it is unchanged from W2.

`draw` uploads

```ts
    gl.uniform1f(this.uniforms.ringRef, this.ringRefEnabled ? (this.ringRef ?? 0) : 0);
```

so the switch and the fresh-engine case reach the shader by the same single path, which is
why the shader needs no second branch.

### B3.8 The mirror on the CPU, and the control it redefines

`sampleAt` must use the same reference or the hover readout disagrees with the picture. The
line is `HeatmapEngine.ts:576`, it currently reads `const share = rawShare(best,
slot.scaleRef);`, and `rawShare` is already imported at `:31`:

```ts
    const share = rawShare(best, this.ringRef ?? slot.scaleRef);
```

That is the whole code change there, but it is **not** the whole change, because the filter
line below it compares `share * 100` and therefore moves with it.

⚠️ **W4 redefines what the shipped "Threshold %" control is a percentage OF, and the
docstring at `heatmapSettings.ts:18` becomes false the moment it lands.** It reads *"Percent
of the column's `scale_ref`, so 100 hides all but the hottest tier."* Under W4 it is percent
of the ring median. **Change that line in W4's green commit** to read *"Percent of the
drawable ring's median `scale_ref`, so 100 hides all but the hottest tier."* The second
clause survives unchanged, because the denominator moved but the top of the scale did not.

**The redefinition is an improvement and is intended, not a side effect to be avoided.**
Under the shipped per-column denominator the same absolute size is hidden in one column and
drawn in the next purely because the 60-second p99 moved between them, so the filter
flickers along exactly the axis a resting order is supposed to persist on. One denominator
across the ring cuts uniformly. It is still a relative threshold either way; W4 only changes
which relative.

✅ **The five shipped filter arms at `engineBins.test.ts:242-324` survive W4 untouched, and
for a mechanical reason rather than a hopeful one:** `columnAt` at `:29-55` hardcodes
`scale_ref: 1000` in every header it builds and exposes no parameter to vary it, so the
median over any set of those columns is 1000, which is the per-column value. **Do not edit
that file for W4.** The same fact is the reason the new arms need their own fixture, B3.9.

### B3.9 Tests

**vitest**, which can see all of this because none of it is in the shader:

- `ring.test.ts`: `collectScaleRefs` writes only live slots, skips a hole, and stops at the
  output length.
- a new `engineRingRef.test.ts`: ingest 40 columns whose `scale_ref` values are 20 except
  for 8 columns at 109. **Assert through the seam the user observes**, which for a
  CPU-side denominator is `sampleAt`'s filter behaviour: a level that the percent filter
  hides under the per-column reference and shows under the ring median, and the converse.
  Do not assert on `engine.ringRef`, which is private state and would be a change
  detector.
  ⚠️ **This file needs its own column fixture and cannot borrow the one in
  `engineBins.test.ts`**, whose `columnAt` hardcodes `scale_ref: 1000` with no parameter
  (`:29-55`). A fixture that cannot vary the reference makes every arm here vacuous, because
  the median and the per-column value coincide and each mutant below is then equivalent. Give
  the new file's builder a `scaleRef` argument; do not add one to `engineBins.test.ts`, whose
  arms depend on that constant for the reason in B3.8.
- the same file: after `clear()`, a single re-ingested column falls back to its own
  reference.
- the same file: the hysteresis. Ingest a run at reference 20, then a run at 22, which is a
  10% move, and assert the filter boundary did not shift. Then a run at 30, a 50% move, and
  assert it did.

**gate**, a phase 11, in three steps because the third is what pins the documented rollback:

1. two runs of columns in one ring with different `scale_ref` values in their headers, and an
   assertion that the same fed size draws the same pixel in both. Under the shipped
   per-column shader it draws two different colours.
2. a column whose header `scale_ref` is **0**, with `uRingRef` also 0, asserting the row is
   not saturated. That is the only arm that reaches the shader's `max(ref, 1.0)`: without the
   clamp the division is `size / 0.0`, which is `Inf` in GLSL, and `clamp(Inf, 0, 1)` is 1, so
   every drawable row paints at the top stop.
3. call `window.__heatProbe.setRingRefEnabled(false)` and repeat step 1, asserting the two
   runs now draw **different** pixels, then set it back to `true` and assert they match
   again. This is the fallback path, and it is also the rollback B5 promises, so it is worth
   an arm of its own rather than being taken on trust.
   ⚠️ **The probe method is the only way in and B3.6 is where it is specified**, along with
   the reason there is no ordinary sequence that reaches `uRingRef == 0` after a column has
   arrived. Add it to the `__heatProbe` object at `HeatmapDevPage.tsx:102-123` in the same
   shape as `setStyle` at `:117`, and to the `declare global` type at `:35-58`.

**The gate fixture needs one added parameter, and it is in a file of its own.**
`frontend/scripts/heatFixture.mjs:82` writes the constant `SCALE_REF`, declared at `:20` as
`1000`, into header offset 26, so every frame the gate has ever packed carries the same
reference and step 1 above cannot be written without this change. The signature at `:72` is

```js
export function frameBytesFor(slot, baseTick, levels, flags = 0) {
```

Add the new parameter **last**, so `flags` keeps its position and no existing call site moves:

```js
export function frameBytesFor(slot, baseTick, levels, flags = 0, scaleRef = SCALE_REF) {
```

then write `scaleRef` at offset 26 in place of the constant. `frameBytes` at `:109` forwards
to it at `:117` and needs no change, and neither does any caller in `headless-heatmap.mjs`.
Do not change the value of `SCALE_REF` itself: phases 9 and 10 are calibrated against 1000,
and `:1034` and `:1163` say so in the gate's own comments.

### B3.10 Red-first ordering, and mutations

1. **red commit** `test(heatmap): pin one denominator across the ring`
2. **green commit** `feat(heatmap): normalise heat across the drawable ring`

| mutant | site | expected to fail |
|---|---|---|
| `Math.max(ref, 1)` to bare `ref` | `heatT`, `palettes.ts` | the `heatT` table arm at ref 0 |
| `max(ref, 1.0)` to bare `ref` | the shader | gate phase 11 step 2 |
| median index `Math.floor((n - 1) / 2)` to `n - 1`, a max | `refreshRingRef` | the spike arm in `engineRingRef.test.ts` |
| the median to the arithmetic mean | `refreshRingRef` | the spike arm in `engineRingRef.test.ts` |
| hysteresis `> this.ringRef * 0.15` to `>= 0` | `refreshRingRef` | the 10%-move arm |
| drop the `slotIdx` generation check in `collectScaleRefs` | `ring.ts` | the hole arm in `ring.test.ts` |
| `float ref = uRingRef > 0.0 ? uRingRef : float(meta.r);` to `float ref = float(meta.r);` | the shader | gate phase 11 step 1 |
| drop `this.ringRefEnabled ?` from the upload, keeping `this.ringRef ?? 0` | `draw` | gate phase 11 step 3 |

⚠️ **Two rows there replace mutants this plan carried before, and both replacements matter.**

The first row and the second used to be one row reading *"`max(ref, 1.0)` to bare `ref`"*
killed by *"a `heatT` table arm at ref 0"*. That names an instrument which cannot see it:
`max(ref, 1.0)` is GLSL, `heatT` is TypeScript, and vitest runs under jsdom with no WebGL2,
so the table arm passes whatever the shader says. They are two separate clamps at two
separate sites and each needs its own killer.

The last row used to read *"`uViewRef > 0.0` to `uViewRef >= 0.0`"*. **That mutant is
equivalent and cannot be killed by anything.** The two forms differ only at exactly
`uRingRef == 0.0`, and after any ingest the median of references the server clamps to
`[1, 65535]` is at least 1; with no ingest at all `draw` returns early at
`HeatmapEngine.ts:670` and paints nothing. Per the standing rule, an equivalent mutant is a
prompt rather than a pass: the question it raises is whether the `> 0.0` guard earns its
place, and it does, because it is the rollback switch. So the guard stays, phase 11 step 3
tests it directly, and the mutant that actually bites is deleting the ternary outright.

⚠️ **The mean row is added on 2026-09-06, after the red half landed, and it is here because
the fixture B3.9 specifies cannot see the statistic at all.** 32 columns at 20 and 8 at 109
have a median of 20, which is also the **minimum**, so every column's own reference is at or
above it. Two things follow and the second is the one that bites. The *converse* arm B3.9
asks for, a level the ring hides and the column shows, is unreachable on that fixture, which
the red run found and said so plainly instead of writing a vacuous arm; that half is
harmless, because the 50%-move arm already pins the same direction with a ring reference of
30 against a column's own 20. The half that is not harmless is that the arithmetic mean of
the same fixture is **37.8**, and at the filter level B3.9 implied, 20, a mean implementation
still shows the level, so it survives every arm. **The median over a percentile is the whole
of B3.2's reasoning**, that a minority of columns must not move the denominator, and a mean
is moved by a minority exactly as a percentile is. So the test set was green on an
implementation that abandons the design.

The fix is one number, and it costs nothing: the spike arm's filter level moves from 20 to
**35**, which sits between the median share of 50% and the mean share of 26.5%, while the
column's own share stays 9.2% so the arm still fails red for its original reason. **The gate
cannot substitute for it.** Phase 11 asserts that one fed size draws one colour across two
runs, and any single denominator satisfies that, mean included.

---

## B4. W3: soften the volume filter

### B4.1 What the operator asked for

*"the filtering also seems a little agressive, is there a way to smooth it out"*, and
*"if its an expensive edit we'll leave it out, its not vital only aesthetic"*. It is not
expensive.

### B4.2 The design (decided, mine)

**A one-sided `smoothstep` whose UPPER edge is the threshold**, and the choice of side is
what makes this a small change rather than a breaking one:

```glsl
  float band = uFilterLevel * ${FILTER_BAND.toFixed(2)};
  float pass = (uFilterUnit == 1)
    ? smoothstep(uFilterLevel - band, uFilterLevel, min(raw, 1.0) * 100.0)
    : ((uFilterUnit == 2) ? smoothstep(uFilterLevel - band, uFilterLevel, size) : 1.0);
  vec3 colour = (size == 0.0) ? uGround : mix(uGround, ramp(t), pass);
```

It replaces the `bool filtered` declaration together with the `vec3 colour` line that reads
it, and nothing else in the shader moves. The `if (meta.g == unconfirmed)` dim mix stays
below it and composes correctly, because it mixes the colour this line produced rather than
reading `t`.

⚠️ **Anchor on those two statements, not on a line number, because W4 lands between this
being written and W3 being dispatched and it inserts a line above them.** The pre-W4 numbers
were `:148-150` for the block and `:151-153` for the dim mix; W4 adds `float ref = uRingRef >
0.0 ? uRingRef : float(meta.r);` above `float raw`, so both move down by one. **Re-measure
before dispatching W3** rather than transcribing either set of numbers, and note that the
line above the block is `float raw = size / max(ref, 1.0);` after W4 where it was
`float raw = size / max(float(meta.r), 1.0);` before it. `raw` itself is unchanged, which is
all this block reads.

✅ **Re-measured on `heatmap-w1` at the W3 dispatch, and it is exactly the predicted shift of
one.** `float ref` `:149`, `float raw` `:150`, `float t = pow(...)` `:151`, the `bool
filtered` declaration `:152-153`, `vec3 colour` `:154`, and the `if (meta.g == unconfirmed)`
dim mix `:155-157`. So the block to replace is `:152-154` and the two statements are adjacent,
with `float t` immediately above and the dim mix immediately below.

⚠️ **Two details in that block are load-bearing and both were corrected on 2026-09-06.**

`min(raw, 1.0)` rather than bare `raw`, because W2's shipped comparison is
`min(raw, 1.0) * 100.0` and `rawShare` in `palettes.ts` caps at 1. Above the reference the
two forms give the same `pass` of 1.0, so no arm can tell them apart, which is exactly why
the wrong one would survive: it is the same drift that produced **D509**, one line apart.

`${FILTER_BAND.toFixed(2)}` rather than `FILTER_BAND`, because `FRAGMENT_SRC` is a
TypeScript template literal and GLSL ES 3.00 forbids the implicit int-to-float conversion.
A value that stringifies without a decimal point compiles to `uFilterLevel * 0`, which is an
error, and a shader compile error surfaces at runtime rather than at `tsc`.

Three properties follow, and each answers one of the review's findings:

- **Exact-threshold behaviour is preserved.** At `raw * 100 == uFilterLevel` the smoothstep
  returns exactly 1.0, so a level sitting on the threshold is drawn at full colour, which is
  what `engineBins.test.ts:300-324` pins. **Those tests need no edit.**
- **Level 0 stays the identity.** `smoothstep(0, 0, x)` would be undefined, but `uFilterUnit
  == 0` short-circuits to `pass = 1.0` before it is reached, and the filter is off at level
  0 by construction because `styleOf` returns `filter: null`.
- **"100 hides all but the hottest tier" still holds**, because the fade sits entirely below
  the threshold rather than straddling it.

⚠️ **GLSL `smoothstep(edge0, edge1, x)` is undefined when `edge0 >= edge1`.** With a band of
15% of a strictly positive level, `edge0 = 0.85 * level < level = edge1` always. Do not make
the band an absolute constant, which would invert the edges at a small level.

The fade **mixes toward ground**, not by scaling `t`. Scaling `t` would walk the level down
the ramp and change its hue, so a level near the threshold would read as a smaller level
rather than as a fading one.

### B4.3 The mirror on the CPU

`sampleAt` keeps a hard cut, but at the smoothstep's **lower** edge rather than at the
threshold, so the hover names anything that is visible at all:

```ts
    const band = filterLevel * FILTER_BAND;
    if (
      (filterUnit === 1 && share * 100 < filterLevel - band) ||
      (filterUnit === 2 && best < filterLevel - band)
    ) {
      return null;
    }
```

*Measured against the five shipped arms in `engineBins.test.ts:242-324`*, all five still
pass with `FILTER_BAND = 0.15`:

| arm | unit | level | size | lower edge | shipped expectation | holds |
|---|---|---:|---:|---:|---|---|
| `:242` | percent | 20 | 100 of 1000 | 17% | null | 10% < 17%, yes |
| `:255` | percent | 5 | 100 of 1000 | 4.25% | 100 | 10% > 5%, yes |
| `:268` | contracts | 500 | 100 | 425 | null | 100 < 425, yes |
| `:268` | contracts | 50 | 100 | 42.5 | 100 | yes |
| `:300` | percent | 25 | 250 of 1000 | 21.25% | 250 | 25% == edge1, yes |
| `:313` | contracts | 100 | 100 | 85 | 100 | 100 == edge1, yes |

So W3 is additive. **Do not edit any of the six arms in that table.** If one of them fails,
the implementation is wrong and the test is right.

✅ **The table survives W4 as well, and for the reason B3.8 already gives:** `columnAt` in
that file hardcodes `scale_ref: 1000` in every header, so the ring median over any set of
those columns is 1000, which is the per-column value. `share` is the same number before and
after W4, and every percentage in the table holds unchanged.

⚠️ **Read that as the six arms, not as the file, and this sentence is a correction of
2026-09-06.** It said *"do not edit `engineBins.test.ts`"* while B4.4 below tells you to add
new arms to that same file, which is a flat contradiction and the kind an implementer
resolves by picking one at random. **Adding arms is required; editing the shipped six is
forbidden.**

### B4.3a Files touched, exhaustive

| file | change |
|---|---|
| `frontend/src/features/heatmap/engine/palettes.ts` | `FILTER_BAND`, exported, beside `heatT` |
| `frontend/src/features/heatmap/engine/HeatmapEngine.ts` | the `bool filtered` and `vec3 colour` shader lines, and `sampleAt`'s cut |
| `frontend/src/features/heatmap/engine/engineBins.test.ts` | new arms only, B4.4 |
| `frontend/scripts/headless-heatmap.mjs` | one added phase |

Nothing else. No store change, so no settings version bump; no fixture change, because
phase 12 varies the threshold rather than the packed sizes; no probe method, because
`setStyle` already carries the filter and W2 added it.

⚠️ **W3 had no file list at all until 2026-09-06.** W2's list omitted two files and W4's
omitted two more, each caught late; this one was simply absent, which is the same defect
with nothing to catch it against.

### B4.4 Tests, ordering, and mutations

`FILTER_BAND` lives in `palettes.ts` beside `heatT`, exported, so the shader mirror and
`sampleAt` cannot drift.

New vitest arms in `engineBins.test.ts` for the fade band itself: a level inside the band
is reported by `sampleAt` (it is partly drawn) and a level just below the band is not.

A gate phase 12: **one book at one size, fed once, drawn FOUR times at four filter levels**.
The size is fixed so `t` is identical in every draw and only `pass` moves; the threshold
moves through the `setStyle` probe W2 added. Pack the level at `size = 200` against the
fixture's `SCALE_REF = 1000`, so the raw share is 20%, and draw at these levels:

| draw | level | where 20% sits | `pass` | what the pixel must be |
|---|---:|---|---|---|
| A | 10 | above the band entirely | 1 | the full ramp colour |
| B | 20 | exactly on the threshold | 1 | the same pixel as A |
| C | 22 | inside the band, edges `[18.7, 22]` | strictly between 0 and 1 | a partial mix |
| D | 25 | below the band, lower edge 21.25 | 0 | ground |

Three assertions, and each one is the only killer of a different mutant:

1. **B draws the same pixel as A.** That is the exact-threshold property, in the shader,
   where `engineBins.test.ts:300` pins it only on the CPU.
2. **C's distance from ground sits strictly between D's and A's.** The fade exists at all.
   Same shape as phase 1's `UNCONFIRMED_MIX` ratio check.
3. **C is COLLINEAR with ground and A.** For each channel where `A != ground`, the ratio
   `(C - ground) / (A - ground)` is the same number, and that number is strictly inside
   `(0, 1)`. This is the direct statement of B4.2's "mixes toward ground, not by scaling
   `t`", and assertion 2 alone does not make it: `ramp(t * pass)` also lands some distance
   from ground, it just lands off the line, at a different hue.

⚠️ **The three-draw form this replaced varied the SIZE, and that arm could not measure what
it claimed to.** Size drives `pass` and `t` at once, so three sizes give three ramp colours
as well as three fades, and the distance from ground then mixes the two effects; the
assertion would have passed on a build whose smoothstep did nothing, purely because a bigger
level sits further up the ramp. Holding the size fixed isolates `pass`. It also needs no
fixture change, which the old form did. Corrected 2026-09-06, and the fourth draw and the
collinearity assertion were added the same day with the mutant table below.

1. **red commit** `test(heatmap): pin the filter fade band`
2. **green commit** `feat(heatmap): fade the volume filter across a band`

| mutant | site | expected to fail |
|---|---|---|
| `smoothstep(level - band, level, x)` to `smoothstep(level, level + band, x)` | the shader | gate phase 12, assertion 1 |
| `mix(uGround, ramp(t), pass)` to `ramp(t * pass)` | the shader | gate phase 12, assertion 3 |
| `FILTER_BAND` 0.15 to 0 | `palettes.ts` | the in-band arm in `engineBins.test.ts` |
| drop the `- band` from `sampleAt`'s cut, leaving the hard threshold | `HeatmapEngine.ts` | the in-band arm |

⚠️ **The first row named `engineBins.test.ts:300` until 2026-09-06 and that was the same
instrument error B3.10 corrects one section up.** The mutant is GLSL; the arm at `:300` runs
under jsdom, which has no WebGL2, and it exercises `sampleAt`, whose cut that mutant does
not touch. It would have passed on the mutated shader, so the exact-threshold property had
no killer in the shader at all. Assertion 1 is what closes it. **Whenever a mutant's site is
the shader, its killer is a gate phase, never a vitest arm.**

⚠️ **The third mutant is killed on the CPU, not in the shader, and that is not a defect in
it.** A band of 0 makes the shader's `smoothstep(level, level, x)` undefined by the GLSL
rule B4.2 states, so the pixel it draws is not a claim about anything. `sampleAt` has no
such problem: the lower edge collapses onto the threshold and the in-band level stops being
reported, which is a definite failure. The fourth row is the same guard from the other
side, so neither half of the mirror is left unpinned.

---

## B5. Closing the package

After W3 is green, run the full set from B0.7 and paste all four outputs. Then:

- **Rollback**, if the look is wrong on the live chart: the persisted store is
  `bs.heatmapSettings.v1`, and a **version bump plus a `migrateHeatmapSettings` branch is
  the only way to undo a stored field**; clearing the key by hand does not reach a user's
  browser. Setting exposure and gamma to 1.0 is the zero-risk revert and needs no deploy,
  because 1.0 is the identity. W4 reverts by flipping `ringRefEnabled`'s initialiser to
  `false`, which is one line and uploads `uRingRef` as 0, and gate phase 11 step 3 is the
  arm that proves that path still draws the shipped picture. W1 and W3 have no runtime switch and
  revert by `git revert` of their green commits.
- **Deploy** is `scripts/deploy.ps1` and nothing else. It builds into `frontend/dist.next`,
  aborts there on failure without touching a container, swaps atomically before `up -d`, and
  keeps the previous build as `frontend/dist.rollback`. Do not take the `dist.next`
  indirection apart; it is the whole safety property.
- **Record** a `Dnnn` row in `docs/work-inventory.md` for the decisions taken here on the
  operator's behalf: the median denominator, the raw-share filter comparison, the
  redefinition of "Threshold %" from the column's reference to the ring's (B3.8), the
  smoothstep's upper edge, and the required-field decision in B2.4a. Allocate the number
  immediately before the edit by grepping that one file for the highest `**Dnnn**`, and
  commit the append path-scoped straight away. **The transfer-clamp fix found during W2's
  acceptance is already written, as D509**, so it is not on this list; do not allocate a
  second number for it.
- **Review at the close is a two-model COUNCIL, and the operator composed it on 2026-09-06:
  Fable 5.1 at xhigh, and Codex `gpt-6-astra` at xhigh, which is the current Codex model.**
  Launch both legs in ONE message so neither can read the other, and write each report to a
  tracked file **before** either is read for anything, per the gate-report rule. Their scope
  is the whole branch, `6551a607..heatmap-w1`, which is W1, W2, W4, and W3 together with the
  clamp fix. **Adjudicating a disagreement between the legs is mine under D298**; the
  operator authorized the council, not a verdict. **Final fixes are applied by Opus at
  xhigh**, also the operator's, so a finding that survives goes to an Opus subagent rather
  than being fixed by whichever leg found it.
  ⚠️ **Give the two legs unlike instruments on purpose.** D508's council recorded that its
  two legs barely overlapped in evidence and that this was a property of the harness rather
  than of the models, so state plainly in each brief which instruments that leg has: whether
  it can run `npx vitest`, whether it can run the Playwright gate, and whether it can reach a
  browser at all. A leg that can only read will file deployment and contract findings; a leg
  that can run the gate will file pixel findings. Neither is the whole review.
- **Six earlier judgement calls** from the toolbar work remain open. W1's gradient preview
  closes one of them, the Style control being bare text with no ramp preview. The other five
  stay open.

---

## B6. W5: the band width, per product

O9 is ruled (D514), so this item is live. It is the only one in the package that touches the
sampler and needs a container rebuild, and it is the only one that cannot be reverted by a
settings change. Section 9 priced it; this section is the brief.

### B6.1 Premises

Every load-bearing claim, one claim per row, with the command that established it. A row
labelled **measured** was run; **mechanism** was read out of the code; **observed** was seen
once and not repeated.

| # | claim | label | evidence | date |
|---|---|---|---|---|
| P1 | The BKH2 wire format already carries a variable width: `row_count` is a `u16` header field and `decode_column` reads it | mechanism | `column.py:138`, `:148`, `bkh2.ts` sizes the plane as `row_count * 2` | 2026-09-06 |
| P2 | A 512-row frame decodes on the client today | measured | `frontend/src/features/heatmap/bkh2.test.ts:367-373` | 2026-09-06 |
| P3 | `band_ticks` is a NOT NULL row column in `heatmap_columns`, added so a later widening needs no migration | mechanism | migration 0035; `bkh2.test.ts:353` records A-D12 | 2026-09-06 |
| P4 | `_ROW_MASK = 0x7FFF` addresses 32,767 rows, so 2,048 and 4,096 both fit the entry encoding | mechanism | `column.py:32` | 2026-09-06 |
| P5 | The sampler and the encoder each hold their own band width, and nothing makes them agree | mechanism | `sampler.py:103`, `:361-365` use `self._row_count`; `encode_column` uses the module `ROW_COUNT` at `column.py:115`, `:118`, `:123`, `:138` | 2026-09-06 |
| P6 | `encode_column` has no `row_count` parameter | mechanism | `column.py:96-105` | 2026-09-06 |
| P7 | Both `band_ticks` publishers read the module constant rather than the frame | mechanism | `repository.py:176-177`, `main.py:1932` | 2026-09-06 |
| P8 | `main.py`'s publisher already decodes the header, so the true width is free there | mechanism | `main.py:1925` `header = decode_header(frame)` | 2026-09-06 |
| P9 | `ring.write` throws when a column's row count differs from the ring's | mechanism | `ring.ts:118-123` | 2026-09-06 |
| P10 | `ColumnRing` already takes `rowCount` as a constructor option | mechanism | `ring.ts:78` | 2026-09-06 |
| P11 | `ring.write` is called from exactly one place | measured | grep `ring\.write` over `frontend/src`, one non-test hit at `HeatmapEngine.ts:387` | 2026-09-06 |
| P12 | `ingest()` is the single entry for live and history alike, and it positions the viewport before writing | mechanism | `HeatmapEngine.ts:369-387` | 2026-09-06 |
| P13 | `mapColumn` already derives the row count from the payload | mechanism | `mapColumn.ts:41` `const rowCount = column.dense.length / 2` | 2026-09-06 |
| P14 | The rendered price range comes from the chart's own low and high, not from the band | mechanism | `priceWindow.ts:46-61`, `viewForPrices` | 2026-09-06 |
| P15 | The shader already merges tick rows to pixels when the pane is zoomed out | mechanism | `HeatmapEngine.ts:572-575` `binTicksFor(clientHeight / rowSpan, MIN_ROW_PX)`, uniform at `:765` | 2026-09-06 |
| P16 | A 2,048-row band costs +9.8 MB of client memory and nothing else: only the ring is keyed on the band, the staging buffer and the texture are keyed on `TEX_ROWS` | mechanism | ring `capacity * rowCount * 2` u16 (`ring.ts:84`); staging `RING_CAPACITY * TEX_ROWS * 2` (`HeatmapEngine.ts:350`); texture `RG16UI` at `TEX_ROWS x RING_CAPACITY` (`:285`, `:881`) | 2026-09-06 |
| P17 | `TEX_ROWS` is unchanged by this work, so no new device capability is required | mechanism | `textureLimitOk` gates `TEX_ROWS` against `MAX_TEXTURE_SIZE` (`HeatmapEngine.ts:200-211`); 4,096 already ships | 2026-09-06 |
| P18 | At 2,048 rows the texture rebuild rate is 1.2 per day at worst, against 0.6 to 0.8 today | measured | `python scripts/heatmap_rederive_rate.py mids.psv` over 5 days of stored mids at tiers 2, 3, and 4; NQ is the worst cell | 2026-09-06 |
| P19 | Share of persistent resting size inside the band, strict/carry: ES 95.1/93.5, GC 67.4/47.9, NQ 56.8/42.0 at 1,024 rows; 100/100, 88.4/77.1, 77.2/64.9 at 2,048 | measured | `python scripts/heatmap_band_distance.py tier4_frames.psv 256`, one week of tier-4 frames. Every figure is a lower bound | 2026-09-05 |
| P20 | Nothing rests past 4,096 ticks from the mid on any of the three | measured | same run, the `4096+` bin is empty for all three | 2026-09-05 |
| P21 | A 4,096-row band drives `DRIFT_BUDGET` to zero, so the re-derive rule degenerates and every column rebuilds | mechanism | `DRIFT_BUDGET = TEX_ROWS - COLUMN_ROWS` (`reDerive.ts:25`) is `4096 - 4096` | 2026-09-06 |
| P22 | `ProductSpec` is a frozen dataclass that already carries a per-product numeric with a safe default | mechanism | `products/base.py:637-669`, `emission_entry_distance_pts: float = 9999.0` | 2026-09-06 |
| P23 | The sampler is constructed with the product spec in hand, and leaves `row_count` at its default | mechanism | `main.py:1990-1995` passes `product_spec.tick_size` and no width | 2026-09-06 |

Two rows in the old B6 were **stale and are corrected here**, which is why they are called out
rather than quietly rewritten:

| old claim | corrected | how |
|---|---|---|
| client tests: 86 occurrences across 16 files | **89 across 18** | grep `COLUMN_ROWS\|ROW_COUNT\|row_count\|rowCount\|1024` over `frontend/**/*.test.*`. The count includes bare `1024` literals, so it is an upper bound on the assertions that move, not a work estimate |
| client readers include `uploadRange.ts` | **it does not reference the constant** | grep `COLUMN_ROWS` over `frontend/src` excluding tests returns `reDerive.ts`, `HeatmapEngine.ts`, and nothing else. Only `uploadRange.test.ts` names it |

### B6.2 The design, decided, mine under D298

**Two widths, and they are independent.**

1. **The producer's width** is how much of the book a frame captures. It is per product, it
   lives in `ProductSpec`, and it ships with the image.
2. **The client's width** is how many rows the CPU ring holds. It is one number for every
   product, it is the widest band the client supports, and every arriving column is re-based
   into it on ingest.

The second is the whole of the design. It is what makes the first free.

**Why the client stops having a per-product width.** The client cannot hold two widths at once:
`ring.write` throws on a mismatch (P9), and seven days of stored 1,024-row history would throw
on ingest until retention cleared it. Any solution therefore has to normalise the width
somewhere. Once you are normalising anyway, normalising to a fixed maximum costs one function
and removes the problem entirely: the deploy transition, the product switch, and the mixed
history page all stop existing, because there is only ever one width in the ring.

**The widening is centre-preserving and does not need the mid.** A column's band is centred on
its own `base_tick`, so re-basing to a wider band is

```
offset  = (rows - column.row_count) / 2
newBase = column.header.base_tick - offset
```

with the old rows placed at `offset`. Both widths are powers of two, so the offset is exact.
This holds for a `FLAG_NO_MID` frame too, which has no usable mid but does have a base.

**Why ES is not visibly charged for it.** The rendered price range comes from the chart's low
and high (P14), not from the band, so a wider ring does not widen what is drawn. ES's extra
rows are zeros, which read as no liquidity, and they are only reachable at all if the chart's
price axis is scrolled past 512 ticks of the mid; ES's whole week of travel is 578 ticks. The
shader also already merges rows to pixels when zoomed out (P15), so a wider band is more data
at the same zoom rather than more pixels.

**The widths this lands.**

| product | producer rows | why |
|---|---|---|
| ES | 1,024, unchanged | 95.1% captured today, 100% at 2,048. D514 ruled it acceptable and explicitly not exempt in principle; under this design widening it later is a one-line spec change with no client cost |
| GC | 2,048 | 67.4% to 88.4% captured, and the operator's own screenshot is the gold case |
| NQ | 2,048 | 56.8% to 77.2%. D514's amendment says NQ widens alongside GC. 4,096 is refused here on P21 |
| client ring | 2,048 | the maximum any producer emits, plus the padding rule |

**Rejected, with the reason:**

- **A client ring keyed on the envelope's `band_ticks`.** It splits the chart at the deploy,
  needs a ring rebuild on every product switch, and still needs the padding function for the
  history page. Strictly more machinery for strictly less.
- **Dropping pre-change history.** Costs a week of chart to save fifteen lines.
- **NQ at 4,096 rows.** P21: the drift budget goes to zero and the re-derive rule degenerates.
  Recovering it means `TEX_ROWS` at 8,192, which is +78.6 MB and puts the texture at four times
  WebGL2's guaranteed floor. Out of scope, and the reopen snapshot informs it.
- **A producer-side row bin for NQ**, which buys a 4,096-tick span in 2,048 rows. NQ puts 59.8%
  of persistent size on `tick % 4 == 0`, so the merge loses little. It is a real option and it
  is a separate package: it changes the row-to-tick mapping in the codec, the client, and
  `priceWindow.ts`, none of which this item touches.
- **The width in a `config/` template.** `config/` is a live bind mount, so a width there is
  live on the next process start with no gate, and a template naming a width the deployed image
  cannot read crash-loops all three products. `ProductSpec` ships with the image instead.

### B6.3 Files touched, exhaustive

**Python, producer:**

| file | change |
|---|---|
| `src/booksmart/heatmap/column.py` | `encode_column` gains `row_count: int = ROW_COUNT`, replacing the module constant at `:115`, `:118`, `:123`, and `:138` |
| `src/booksmart/heatmap/sampler.py` | pass `self._row_count` to both `encode_column` calls, `:183` and `:467` |
| `src/booksmart/products/base.py` | `ProductSpec` gains `heatmap_band_ticks: int = 1024` |
| `src/booksmart/products/gc.py`, `nq.py` | set it to 2,048. `es.py` is untouched and keeps the default |
| `src/booksmart/main.py` | `_start_column_sampler` passes `product_spec.heatmap_band_ticks`; `_heatmap_emit` writes `header.row_count` instead of the constant |
| `src/booksmart/heatmap/repository.py` | the envelope's `row_count` and `band_ticks` come from `spec.heatmap_band_ticks` |

**TypeScript, client:**

| file | change |
|---|---|
| `frontend/src/features/heatmap/engine/widenColumn.ts` | new. One pure function, returns the input unchanged when the width already matches |
| `frontend/src/features/heatmap/engine/reDerive.ts` | `COLUMN_ROWS` becomes 2,048 and is renamed `BAND_ROWS`, since it is now the ring's width rather than a column's |
| `frontend/src/features/heatmap/engine/HeatmapEngine.ts` | widen at the top of `ingest` before `position`; the four `COLUMN_ROWS` uses at `:507`, `:509`, `:537`, and `:624` follow the rename |
| `frontend/tests/.../heatFixture.mjs` | `ROW_COUNT` stays 1,024. The fixture emits a producer frame, and a 1,024-row frame arriving at a 2,048-row ring is exactly the case the padding exists for, so leaving it alone makes the pixel gate carry that case |

### B6.4 Red-first ordering

Four commits, in this order. The first two are behaviour-preserving at 1,024 rows and can land
before any width moves.

1. **The coupling defect, red first.** A test that constructs `ColumnSampler(row_count=512)`,
   drives one sample, and decodes the frame. Today it fails: the sampler filters to a 512-row
   band while `encode_column` writes a 1,024-row header and re-bases against it, so the frame's
   `row_count` disagrees with the band the sampler selected and `scale_ref` is computed over a
   different set of levels than the frame carries. Commit the failing test alone. Then P6's
   parameter, which turns it green.
2. **The prefactor.** Wire the width through `ProductSpec`, `_start_column_sampler`,
   `_heatmap_emit`, and `repository.py`, with every value still 1,024. Behaviour-preserving, so
   it touches **no test assert**; per D497 an edit to an assert here is evidence of a change
   detector and the edit is the finding, while following a renamed symbol is not.
3. **The padding rule, red first.** A vitest that ingests a 1,024-row column into a 2,048-row
   engine and asserts the levels land at the same prices. Today it throws at `ring.ts:120`.
   Then `widenColumn` and the `BAND_ROWS` rename.
4. **The widths.** GC and NQ to 2,048 in their specs. One line each, and the only commit in the
   four that changes what production emits.

### B6.5 Mutations, applied after green

| # | mutant | must fail |
|---|---|---|
| M1 | `encode_column`'s `row_count` parameter ignored, module constant restored at `:118` | the step 1 test |
| M2 | the same at `:123`, the band filter only | the step 1 test, because levels outside 512 rows would be kept |
| M3 | `offset` in `widenColumn` set to zero, so the old rows land at the bottom | ~~the step 3 price assertion~~ WRONG, see below: `widenColumn.test.ts`'s `base_tick` assertion |
| M4 | `newBase` left as the column's own `base_tick` while the rows move | the step 3 price assertion |
| M5 | `widenColumn` returns the input unchanged whatever the width | `ring.write`'s throw, through the step 3 test |
| M6 | `_heatmap_emit` writes the module constant again | a test asserting a stored row's `band_ticks` against a non-default sampler width |
| M7 | `repository.py` publishes 1,024 for a 2,048 product | the envelope test |

M3 and M4 are the pair that matters: either one alone still produces a column of the right
length, which the ring accepts, so only an assertion on where a level lands can tell them apart.
That is the seam the user observes, which is where D497 says to aim.

⚠️ **Measured 2026-09-06, and the paragraph above is right about M4 and wrong about M3.** Zeroing
`offset` does not move any level: `base_tick - offset` and `dense.set(..., offset * 2)` both become
no-ops, so the two moves still cancel and the price assertion passes. What it breaks is the
placement of the band inside the widened frame, which leaves the mid a quarter of the way up
instead of centred and skews the union `viewportBaseFor` centres the texture on. Only the
`base_tick` assertion in `widenColumn.test.ts` sees it. **Price preservation and centring are two
properties and this plan had them as one**; M4 breaks both, M3 breaks only the second.

### B6.6 Stop and ask

- The sampler is on the emission path for all three products. If step 1's red test turns out to
  fail for a reason other than the stated one, stop: `diagnose` Phase 1 binds and the theory
  here is mine, not measured.
- Do not touch `TEX_ROWS`. Raising it is the +78.6 MB decision and it is the operator's.
- Do not put the width in a `config/` template.
- The deploy is deferred by operator instruction of 2026-09-06: everything in this package ships
  together once the work is done.

### B6.7 What this leaves open

NQ still leaves about a quarter of its persistent resting size outside a 2,048-row band (P19).
The two candidates are a producer-side row bin and `TEX_ROWS` at 8,192, and the reopen snapshot
is what tells them apart, because it sees the levels the stored frames cannot. That is the next
decision, not part of this one.

### B6.8 The reopen measurement, run 2026-09-09, and what it decides

B6.7 named those two candidates and said a measurement would tell them apart. It has been run.
The instrument is the shipped one, `scripts/heatmap_band_distance.py`, with only `MODULI`
varied, over a fresh pull of every tier-4 frame from `public.heatmap_columns` (6,228 rows,
2,076 per instrument, 2026-09-02 to 2026-09-09).

The pull, and the wrapper, so this is re-runnable without the scratchpad:

```sql
select instrument || '|' || (extract(epoch from ts)*1000)::bigint || '|' || encode(frame,'hex')
from public.heatmap_columns where tier=4 order by instrument, ts;
```

```python
# residue_moduli.py - imports the shipped instrument, varies MODULI and nothing else.
import sys; sys.path.insert(0, "scripts")
import heatmap_band_distance as hbd
hbd.MODULI = (2, 4, 5, 10)          # 2 and 4 are the candidate row spans; 5 and 10
sys.exit(hbd.main(sys.argv[1], 256))  # give GC's whole-dollar structure a denominator
```

**The control holds**, which is what makes the new moduli readable. Re-running a statistic
measured on 2026-09-06 over a window shifted three days reproduces it: GC `tick % 10 == 0`
reads **44.5%** against 45.1%, NQ `tick % 4 == 0` reads **58.8%** against 59.8%, and NQ's
worst-day mid travel is **2,346 ticks** in both runs. Saturated frames: zero for all three
products, so no size weight was clipped at the encoder.

#### Persistent resting size by tick residue - measured

Weighted by size times episode duration, persistent episodes only. This is what a row spanning
N ticks merges.

| product | mod 2 | mod 4 | mod 10 residue 0 |
| --- | --- | --- | --- |
| ES | 50.6 / 49.4 | 32.7 / 25.2 / 17.8 / 24.2 | - |
| GC | **65.5** / 34.5 | 39.7 / 12.0 / 25.8 / 22.4 | **44.5** |
| NQ | **73.8** / 26.2 | **58.8** / 12.8 / 15.0 / 13.3 | 35.6 |

#### Reading it: GC's concentration is ONE level, NQ's is the whole book

The headline 65.5 / 34.5 makes GC look like a candidate for a 2-tick row. It is not, and the
decomposition is what shows why. Because 2 divides 10, GC's mod-2 residue 0 is exactly the sum
of its even mod-10 residues: `44.5 + 5.3 + 4.7 + 5.8 + 5.3 = 65.6`, matching 65.5 to rounding.
So the entire mod-2 skew is the whole-dollar level sitting on an even tick.

Strip that pair out. Residues 0 and 1 carry 57.8% of GC's weight and merge cleanly, a 44.5%
level absorbing a 13.3% neighbour. The remaining eight residues carry 42.2%, and they split
**21.1 even / 21.2 odd** - dead even. So a 2-tick GC row is clean for the level a trader reads
and destructive for two fifths of the book.

NQ has no such split. At mod 4 the whole-point level takes 58.8% and the other three residues
take 12.8, 15.0 and 13.3, each about a quarter of the dominant one, uniformly. The merge is
clean everywhere rather than clean in one place.

ES at 50.6 / 49.4 has no coarse structure at all and must keep one row per tick.

#### The second line of evidence, and it agrees independently - mechanism

A tick is not the same size in the three products. Scaling the file's own anchor at
`:650-656` (4,096 rows = +/-2,048 ticks = ES +/-6.64%, GC +/-4.60%, NQ +/-1.73%):

| product | 1 tick as % of mid | 2 ticks | 4 ticks |
| --- | --- | --- | --- |
| ES | 0.00324% | 0.00648% | 0.01296% |
| GC | 0.00225% | 0.00449% | 0.00898% |
| NQ | **0.00084%** | 0.00169% | **0.00338%** |

NQ's tick is 3.8x finer than ES's in relative terms, which is both why NQ has the worst reach
and why NQ traders round to whole points where ES traders do not. Take ES's current tick as the
target row height - the coarsest shipped row, and nobody has complained about it - and the
nearest quantum for each product is **ES 1 tick, GC 1 tick, NQ 4 ticks**.

That is the same answer the residue table gives, from an unrelated argument. Two independent
lines converging is the reason to act on it.

#### What each product needs, and what it costs

Reach scales linearly in `rows x ticks_per_row`, so every figure below is exact arithmetic on
the anchor above. Coverage is strict / carry, from this run.

| product | today | reach | coverage | proposal | reach | coverage | memory |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ES | 1024 rows, 1 tick | +/-1.66% | 97.9 / 96.0 | **2048 rows, 1 tick** | +/-3.32% | 100 / 100 | **0** |
| NQ | 2048 rows, 1 tick | +/-0.87% | 83.7 / 67.7 | **2048 rows, 4 ticks** | +/-3.46% | ~100 / ~100 | **0** |
| GC | 2048 rows, 1 tick | +/-2.30% | 85.4 / 77.5 | 4096 rows, 1 tick | +/-4.60% | 98.9 / 99.1 | **+98.3 MB** |

ES is free because `BAND_ROWS` is already 2,048 client-side and ES emits 1,024, so widening it
is a producer-only change with the ring allocation already paid. NQ is free because 4 ticks per
row is a quantum change, not an allocation change. **GC is the only product the texture rung
has to pay for.**

NQ's ~100% is from `:889-891`: nothing at all sits past 4,096 ticks in any product, and
2048 rows at 4 ticks reaches exactly +/-4,096 ticks.

#### The quantum also attacks the artefact that started this thread - mechanism

`binTicksFor(pxPerTick, MIN_ROW_PX = 4)` at `frontend/src/features/chart/engine/priceBins.ts`
merges ticks into drawn rows whenever pixels are short. That display merge is the thing the
operator's Bookmap comparison objects to. On an 800 px pane it fires for NQ once the visible
range passes 200 ticks, which is **50 NQ points**. At 4 ticks per row it fires at 200 points.
So the quantum widens the zoom range over which nothing is combined by 4x, which is the
original ask rather than a side effect of it.

#### The recommendation, mine under D298

This **reverses** the `TEX_ROWS` 8192 / `BAND_ROWS` 4096 recommendation of D549 that the
operator ratified on 2026-09-09. Recorded as mine, taken back by me, per D298: a ratified
recommendation stays the recommender's.

My own stated criterion before the run was "if GC also collapses onto a coarse residue nobody
needs 8,192 rows; if it does not, ship 8192/4096 for GC's sake". GC did not collapse, so that
criterion says ship it. The criterion was too crude and I am not following it, for one reason:
it assumed GC's choice had to be made now. Once the quantum exists, GC's alternative is a
one-line per-product value rather than a build, so the decision can be made against pixels
instead of against a residue table.

1. **ES 1,024 to 2,048 rows.** Producer-only, no client change, no memory. Ship first.
2. **NQ to 4 ticks per row at 2,048 rows.** This is the build: a per-product `price_per_row`
   distinct from `tick_size`, carried in the column header and threaded through the row-to-price
   map, `binIndex` / `baseTick`, the shader row math, and the history cross-check at
   `frontend/src/features/heatmap/chart/useChartHeatmap.ts:201`. Client ships first, producer
   follows, per B6.5's ordering.
3. **GC decided after 1 and 2 are live**, by looking at a 2-tick gold heatmap. The residue table
   says a $0.20 gold row is clean for the whole-dollar structure and destructive for 42.2% of
   the book; whether that matters is a judgement about pixels, and it comes back to the operator.
4. **`TEX_ROWS` stays at 4,096 until step 3 says otherwise.** 8192/4096 is the last rung with
   margin: 16384/8192 lands exactly on the measured device ceiling of 16,384 for a further
   ~295 MB, and nothing exists past it, because `BAND_ROWS` 16,384 needs `TEX_ROWS` 32,768.
   Spending the last rung with margin on GC alone - the least reach-constrained of the three in
   relative terms - before the free levers are pulled is the wrong order.

Not part of this package. Steps 1 and 2 are W6.

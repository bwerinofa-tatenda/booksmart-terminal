# W1 report: seven-stop ramps with a warm top

STATUS: complete
LAST UPDATED: 2026-09-05, after the mutation pass, tree clean

COMMITS (in order, the order is the evidence):
  - red: b5c5454b test(heatmap): pin the seven-stop warm ramp
    (palettes.test.ts, HeatmapPopover.test.tsx, headless-heatmap.mjs)
  - green: 8e0926cf feat(heatmap): give thermal a warm top at seven stops
    (palettes.ts, HeatmapEngine.ts, HeatmapPopover.tsx, plus a one line
    test helper correction and this report)

DONE:
  - Read B0 (B0.1-B0.7) and B1 (B1.1-B1.9) of tasks/heatmap-range-colour-2026-09-05.md.
    Did not read B2-B6 beyond what the first full-file read already showed; not
    implementing them.
  - Verified every quoted fact against the tree before editing:
    palettes.ts HeatRamp 5-tuple and five-stop values, HeatmapEngine.ts uRamp[5]
    and ramp() constants, palettes.test.ts length/flat-length/luma/midpoint
    assertions, HeatmapPopover.tsx bare-text PALETTE_OPTIONS, SegOption.label is
    ReactNode (Seg.tsx:6), uRamp[0] lookup at HeatmapEngine.ts:816,
    uniform3fv at :690, heatFixture SCALE_REF=1000 / frameBytesFor /
    VIEWPORT_BASE_OFFSET=1536.

RED (test changes only, no production change):
  - npx vitest run palettes.test.ts HeatmapPopover.test.tsx:
    3 failed, 23 passed. The three-clause invariant passes on the old
    ramps; the length pins fail as predicted.

    FAIL palettes.test.ts > HEAT_RAMPS > gives each ramp seven stops of
    three channels inside 0..1
    AssertionError: expected [ [ 0.05, 0.11, 0.36 ], ...(4) ] to have a
    length of 7 but got 5

    FAIL palettes.test.ts > styleUniforms > flattens the chosen ramp in
    stop order, since the shader indexes it
    AssertionError: expected [ 0.05, 0.11, 0.36, 0.075, ...(11) ] to have
    a length of 21 but got 15

    FAIL HeatmapPopover.test.tsx > shows a seven-stop gradient swatch for
    the thermal palette
    TestingLibraryElementError: Unable to find an element by:
    [data-testid="palette-swatch-thermal"]

  - npm run headless:heatmap: phases 1 to 8 all green. Phase 9 premises
    green on both arms (pane bins at 1, 1362px over 170 rows; book drawn,
    sampled y lands on its own row 2048). Both colour assertions fail:

    FAILED ASSERTIONS (4):
      ramp stop 3: the arm's rows map onto pixels at all -- 0 of 2504px
        within 2 of [51,191,158]
      ramp stop 3: every pixel of the row draws stop [51,191,158]
        (2504px) -- 0 of 2504px within 2 of [51,191,158]
      ramp stop 6: the arm's rows map onto pixels at all -- 0 of 2504px
        within 2 of [235,41,26]
      ramp stop 6: every pixel of the row draws stop [235,41,26]
        (2504px) -- 0 of 2504px within 2 of [235,41,26]

    The arms map onto real pixels and match nothing, which is the old
    five stop ramp. Gate exits non-zero.

NEXT:
  - GREEN: palettes.ts seven stops (B1.3), shader uRamp[7] and ramp()
    (B1.4), popover swatches (B1.6).

GREEN (2026-09-05):
  - palettes.ts: HeatRamp 7-tuple, all four ramps at the B1.3 values,
    docstrings updated. HeatmapEngine.ts: uRamp[7], s = t * 6.0,
    min(floor(s), 5.0). HeatmapPopover.tsx: name plus generated swatch
    per option, text kept so the by-name queries stand.
  - Test helper fix inside green: deltaE76 read hypot(l1-l2, a1-b1,
    b1-b2), which tsc refused (unused a2). Corrected to a1-a2. The red
    evidence stands: the old ramps still pass the corrected distinct
    clause, and the red failures were the two length pins plus the
    missing swatch. palettes.test.ts therefore rides in the green
    commit as a one line correction, noted here.
  - npx tsc -b: clean, exit 0, no output.
  - npx vitest run src/features/heatmap
    src/store/heatmapSettings.test.ts: 30 files, 360 tests, all passing.
    (358 baseline, minus 1 deleted midpoint test, plus 2 net from the
    split luma test, plus 1 swatch.)
  - npm run headless:heatmap: GATE OK, zero console errors. Phase 9:
    ramp stop 3 every pixel [51,191,158] (2504px), ramp stop 6 every
    pixel [235,41,26] (2504px). This is the only instrument that
    executes the shader, and it confirms the edit.
  - npm run check:no-legacy-client: CLEAN, no residual client refs.
  - Never ran npm run build.

NEXT:
  - Green commit (8e0926cf done), then the B1.9 mutation pass (4 mutants).

MUTATIONS (B1.9), applied one at a time and reverted after each:

  | mutant | predicted | actually failed |
  |---|---|---|
  | `t * 6.0` to `t * 5.0` | phase 9 assertion 1 | BOTH phase 9 colour arms (stop 3 and stop 6, 0 of 2504px each). The wrong gain moves both exact points, so the arm the brief names fails plus its sibling. Killed, reverted. |
  | `min(floor(s), 5.0)` to `min(floor(s), 4.0)` | phase 9 assertion 2 | exactly assertion 2 (stop 6, 0 of 2504px); stop 3 still green. Killed, reverted. |
  | drop one stop from `thermal`, leaving six | `tsc -b`, then the flat-length test | both, in order: TS2322 (6 elements against a 7-tuple), then flat length 18 against 21. Killed, reverted. |
  | swap `thermal` stops 5 and 6 | the "reddens after its brightest stop" test | exactly that test and nothing else: "thermal stops 5->6: expected 30.98 to be greater than 70.05". Killed, reverted. |

  All four mutants killed. No mutant survived. Tree verified clean below.

POST-MUTATION CHECK (2026-09-05, every mutant reverted):
  - git diff 8e0926cf -- frontend/: empty. git status: only this report.
  - npx tsc -b: clean, exit 0, no output.
  - npx vitest run palettes.test.ts HeatmapPopover.test.tsx: 26 passed.

NOT DONE / DEVIATIONS:
  - The green commit carries a one line test-helper fix (deltaE76
    a1-b1 to a1-a2, which tsc caught) alongside the production files.
    B1.8 says green carries palettes.ts, the shader and the popover;
    the helper ships with it rather than in a third code commit, and
    the red evidence is unaffected (the corrected clause still passes
    on the old ramps; red failed on the length pins and the swatch).
  - Mutant 1 (`t * 5.0`) fails both phase 9 colour arms, not only the
    named assertion 1. Reported as measured; the named arm does fail.
  - Full headless gate was run red (phase 9 fails, exit non-zero) and
    green (GATE OK). It was not re-run after the mutation reverts;
    the post-mutation proof is the empty frontend diff plus tsc plus
    the unit files, which is the same tree the green gate ran on.
  - No seventh file needed changing. No wire, sampler, migration or
    rebuild question arose. tsc never failed unpredicted.

BASELINE (before any edit, 2026-09-05):
  - npx tsc -b: clean, exit 0, no output.
  - npx vitest run src/features/heatmap src/store/heatmapSettings.test.ts:
    30 files, 358 tests, all passing. Matches B0.7. No STOP condition.
  - Dev page engine draws with styleUniforms(DEFAULT_STYLE), thermal
    (HeatmapEngine.ts:297), so gate phase 9 needs no probe method.

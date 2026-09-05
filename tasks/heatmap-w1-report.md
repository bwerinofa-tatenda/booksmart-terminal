# W1 report: seven-stop ramps with a warm top

STATUS: in progress
LAST UPDATED: 2026-09-05, before any edit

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

BASELINE (before any edit, 2026-09-05):
  - npx tsc -b: clean, exit 0, no output.
  - npx vitest run src/features/heatmap src/store/heatmapSettings.test.ts:
    30 files, 358 tests, all passing. Matches B0.7. No STOP condition.
  - Dev page engine draws with styleUniforms(DEFAULT_STYLE), thermal
    (HeatmapEngine.ts:297), so gate phase 9 needs no probe method.

# Heatmap package council: Fable leg (PARTIAL)

Fable 5.1 at xhigh, dispatched 2026-09-06 10:59 local against revision
\dc5dab7e\, scope c0de33e~1..dc5dab7e\.

TERMINATED EARLY at 11:13 by an API session limit, not by finishing. Its own
STATUS below reads IN PROGRESS and its NEXT names work it never reached. What
is here is one confirmed finding and one suspicion, and the absence of the
rest is a quota event rather than a clean bill of health.

NOT YET ADJUDICATED. A finding here is a hypothesis until confirmed against
the code by the adjudicator.

---

# Heatmap package council, Fable leg

STATUS: IN PROGRESS
TOOLS: Bash is DEAD on this host at this session (the harness wrapper fails to parse before the command runs: `/usr/bin/bash: -c: line 93: unexpected EOF while looking for matching`''`, on a bare `echo`). PowerShell works, side-effect probe confirmed (`psprobe.txt` written and read back). Every command below ran through PowerShell. Any claim I could not execute is labelled ANALYTIC at the claim.
RANGE: 2c0de33e~1..dc5dab7e, cited against dc5dab7e. Files exported with `git show dc5dab7e:<path>` into the scratchpad and read from there, so line numbers are the revision's. Working tree confirmed byte-identical to dc5dab7e on every package path (`git diff --stat dc5dab7e -- <paths>` empty; HEAD is e617a438).
MUTATION HARNESS: a detached throwaway worktree at dc5dab7e under the scratchpad (`git worktree add --detach`), with `frontend/node_modules` junctioned to the primary tree's, so no mutant touches the shared working tree. Baseline in the worktree: `widenColumn.test.ts` + `engineBandWidth.test.ts` 6/6 green.
DONE: toolset probe; report file created; read widenColumn, ring, reDerive, HeatmapEngine, mapColumn, uploadRange, renderState, priceWindow, dirtyRange, column.py, sampler.py, repository.py, bkh2.ts, the Python diff, the four moved TS test diffs, test_band_width.py, engineBandWidth.test.ts, widenColumn.test.ts, the spec's B6 and STATUS, the rederive-rate script, fetchHeatmapHistory.ts, useChartHeatmap.ts, palettes.ts, HeatmapPopover.tsx. Mutant 1 applied and run (survived, F1 below).
NEXT: `npm run headless:heatmap` in the worktree on HEADLESS_PORT 5219 (running in background); then the `sampleAt` bounds mutant.

## Findings

### F1. MAJOR, confirmed by an applied mutant. The one line that makes GC and NQ emit 2048-row frames is pinned by nothing.

`src/booksmart/main.py:1996` (`row_count=product_spec.heatmap_band_rows,` inside `ColumnSampler(...)` in `_start_column_sampler`) is the only place the product width reaches the producer. Deleting that line in the worktree and running every heatmap and websocket test the package touches:

```
> git diff --stat            (worktree at dc5dab7e)
 src/booksmart/main.py | 1 -
> python -m pytest tests/heatmap tests/websocket/test_heatmap_history_action.py -q
159 passed, 2 warnings in 10.09s
```

Why nothing sees it:
- `tests/heatmap/test_band_width.py:28` calls `encode_column(..., row_count=spec.heatmap_band_rows)` itself, so it proves the codec honours a width, not that production passes one. Its docstring's claim that "a spec that widened without reaching the wire fails here" is false: the spec can widen and the sampler can ignore it and this test is green.
- `tests/heatmap/test_store_wiring.py:70` builds `_product_spec()` at `heatmap_band_rows=1024`, which is the `ColumnSampler` default, so the wiring test cannot tell "passed" from "defaulted". `_SamplerDouble.__init__` records `self.row_count` (`:225-229`) and no assertion reads it (grep over `tests/` for `.row_count` on the double: none).
- B6.5 has no mutant for this site. M6 covers `_heatmap_emit`, M7 the repository envelope; the sampler construction between them is uncovered, and it is the line step 4 depends on.

Failure scenario: a rebase, a merge conflict resolution, or a future refactor of `_start_column_sampler` drops the kwarg. GC and NQ go back to 1024-row frames in production. The full suite, ruff, the envelope test and the gate are all green; the envelope says 2048 while every frame says 1024; the client pads each 1024 frame to 2048 and draws it, so the chart looks right and simply never shows the far book, which is the operator's original complaint returning silently.

Fix: in `test_store_wiring.py`, give `_product_spec()` a non-default width (any value but 1024) and add one assertion that the constructed double's `row_count` equals it. That is a public constructor argument, not private state.

## Suspected, not yet confirmed

### S1. The only pixel instrument was not run after the constant that positions every band changed.

`tasks/heatmap-range-colour-2026-09-05.md` B0.6 names `headless:heatmap` as the only pixel gate, and B6.3 (`:2774`) says leaving `heatFixture.mjs` at 1024 rows "makes the pixel gate carry" the widening case. The STATUS block records the gate at `:298`, `:325` and `:344`, all before W5; the W5 entries for steps 1 to 4 and the mutation pass (`:363-432`) record vitest, pytest and ruff and never the gate. `git log` on `frontend/scripts/headless-heatmap.mjs` ends at `7ebc7416`, the pre-W5 guard-repair commit. So "the gate carries the case" is a claim nobody measured. Measurement in progress in the worktree.

## Checked and clean

(appended as checked)

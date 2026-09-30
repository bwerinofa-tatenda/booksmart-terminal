# Heatmap: drop the diverged dim, and why NQ reads diverged in the cash session

```
STATUS: RUNNING. Option A is implemented and green on main (D620), not yet deployed. The NQ investigation is still running; the frontend deploy waits for its report.
LAST UPDATED: 2026-09-30T06:35Z, at the green commit. Before that, 06:19:28Z at the dispatch.
DONE: `7aa7898d` recorded the live grey rates in `tasks/heatmap-continuity-2026-09-07.md`'s STATUS. `5a0d7878` moves the pixel gate's distrusted run to `FLAG_UNCONFIRMED` (gate OK before the fix). `f2c26fa2` red (`expected 'unconfirmed' to be 'normal'`). `e6103758` green with the D620 row: three mutants killed, `tsc -b --force` rc 0, vitest 201 files and 2,733 tests, headless gate OK (dim ratio 0.441), `check:no-legacy-client` CLEAN (`<scratchpad>\run_dropdim_gate.ps1`).
NEXT: when the report lands, read it, commit it with its `!docs/` line, then deploy the frontend with `<scratchpad>\run_d0928_deploy.ps1` (`deploy.ps1 -Force`). The dispatch, still RUNNING: the NQ investigation, a general-purpose agent on Sonnet 5 (the operator named "Sonnet 5.5 at high"; no Sonnet 5.5 exists and the Agent tool sets no effort). Read-only. It reads main at the commit that adds this file. Scope: why NQZ6 tier-0 columns carry `FLAG_DIVERGED` on 99% of the 2026-09-29 cash session, with the NQ feed-queue overflow (`feed.queue_overflow_drops`) as the first hypothesis. Report `docs/nq-rth-divergence-2026-09-30.md`. Check: `ls docs/nq-rth-divergence-2026-09-30.md`. In parallel, the session implements A (below), red then green; the frontend deploy waits for the report.
DECIDED: Option A, operator go in words 2026-09-30 (`tasks/operator-rulings.md`), my recommendation (D298): the renderer stops dimming `FLAG_DIVERGED` columns; the sampler still records the flag and byte 37. `FLAG_UNCONFIRMED` and `FLAG_SUSPECT` keep the dim. HC1b stage 3's threshold is not built. No review step, by the operator's ruling; the gates are the red test, a mutation check at the treatment seam, `npx tsc -b`, `npx vitest run`, the headless pixel gate, and the frontend deploy.
OPEN: what the investigation finds.
```

## What the change does

`frontend/src/features/heatmap/engine/renderState.ts` takes `FLAG_DIVERGED` out of the set that maps
a column to the `unconfirmed` treatment, so a diverged column draws as `normal`. Measured on the
2026-09-29 cash session (`tasks/heatmap-continuity-2026-09-07.md` STATUS): DIVERGED is the whole
dim on ES and GC, and 99% of NQ's tier-0 columns.

Takes effect on: a frontend deploy (`scripts/deploy.ps1`). No image content changes.

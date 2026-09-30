# Heatmap: drop the diverged dim, and why NQ reads diverged in the cash session

```
STATUS: HELD. Option A is green on main (D620), not deployed. The operator ruled the book repair first (2026-09-30, `tasks/operator-rulings.md`); A deploys with it, and the state of that work lives in `tasks/book-repair-2026-09-30.md`.
LAST UPDATED: 2026-09-30T06:53:52Z, at the book-repair dispatch. Before that, 06:36:54Z at the report commit.
DONE: `7aa7898d` recorded the live grey rates in `tasks/heatmap-continuity-2026-09-07.md`'s STATUS. `5a0d7878` moves the pixel gate's distrusted run to `FLAG_UNCONFIRMED` (gate OK before the fix). `f2c26fa2` red (`expected 'unconfirmed' to be 'normal'`). `e6103758` green with the D620 row: three mutants killed, `tsc -b --force` rc 0, vitest 201 files and 2,733 tests, headless gate OK (dim ratio 0.441), `check:no-legacy-client` CLEAN (`<scratchpad>\run_dropdim_gate.ps1`).
NEXT: the operator decides the order: (a) the book repair first (report "Proposed fix", Part 1: `mark_unseeded` when `_enqueue_event` evicts an MBP event, plus a re-armable mid-session reseed), then A; or (b) deploy A now with `<scratchpad>\run_d0928_deploy.ps1` (`deploy.ps1 -Force`) and take the repair as its own item. Either way the repair needs a plan and an implementer brief, and a rebuild deploy.
DONE (report): `docs/nq-rth-divergence-2026-09-30.md`, the NQ investigation (a general-purpose agent on Sonnet 5; the operator named "Sonnet 5.5 at high", which doesn't exist, and the Agent tool sets no effort). Its eviction path confirmed by reading `nats_feed.py` `_enqueue_event` (evicts the queue head, whatever its type; only an incoming BBO is shed instead).
DECIDED: Option A, operator go in words 2026-09-30 (`tasks/operator-rulings.md`), my recommendation (D298): the renderer stops dimming `FLAG_DIVERGED` columns; the sampler still records the flag and byte 37. `FLAG_UNCONFIRMED` and `FLAG_SUSPECT` keep the dim. HC1b stage 3's threshold is not built. No review step, by the operator's ruling; the gates are the red test, a mutation check at the treatment seam, `npx tsc -b`, `npx vitest run`, the headless pixel gate, and the frontend deploy.
OPEN: the finding. NQ's 50,000-event queue overflows from the 13:30Z open (2026-09-29, 13:30:09Z), evicting MBP deltas (6.06M in 45 h; ES 300k, GC 42k). A lost size-0 delete leaves a ghost level that nothing repairs until the 20:15Z clear, so the NQ book stays crossed all session (ghost bid 30724 against asks of 30522 to 30695). DIVERGED equals the crossed book in 98% of NQ samples, and ES and GC show the same the moment they overflow at 19:50Z. The shared `order_book` also feeds the liquidity, absorption, refill and level-reaction indicators. A would draw NQ's ghost walls undimmed.
```

## What the change does

`frontend/src/features/heatmap/engine/renderState.ts` takes `FLAG_DIVERGED` out of the set that maps
a column to the `unconfirmed` treatment, so a diverged column draws as `normal`. Measured on the
2026-09-29 cash session (`tasks/heatmap-continuity-2026-09-07.md` STATUS): DIVERGED is the whole
dim on ES and GC, and 99% of NQ's tier-0 columns.

Takes effect on: a frontend deploy (`scripts/deploy.ps1`). No image content changes.

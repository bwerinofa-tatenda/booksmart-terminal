# Feature inventory, fork A: planned and in-progress computed features

Fork A of the `feature-inventory.md` leg. Scope: planned and in-progress computed features only.
Uncommitted by instruction. The parent writes `tasks/tower-autodesk-2026-09-23/feature-inventory.md`.

## STATUS

- **STATUS:** in progress.
- **LAST UPDATED:** 2026-09-23T10:36:54.4888176Z
- **DONE:**
  - Read the STATUS, CONTRACT and design sections of `tasks/candlestick-specialist-plan.md` (rev 2),
    `tasks/panel-unblind-2026-09-22.md`, `tasks/divergence-gate-2026-09-22.md`,
    `tasks/ba-vote-off-2026-09-22.md`, `tasks/plan-geometry-2026-09-22.md`,
    `tasks/vp-upgrade-implementation-2026-09-22.md`, `docs/vp-gap-analysis-2026-09.md:198-211`,
    `docs/vp-upgrade-design-2026-09.md` sections 1 and 4.6 to 9,
    `tasks/vp-handoff-from-signal-diagnosis-2026-09-23.md`, `tasks/edge-screen-round-two-2026-09-23.md`,
    `tasks/edge-confirmation-2026-09-23.md`, `tasks/plan-bbo-sampling-2026-09-22.md`,
    `tasks/narrative-guidance-2026-09-23.md`, and the older September plans (all shipped).
  - Grepped `src` for each planned identifier; listed worktrees; the three unexplained branches
    (`regime-vol-ladder`, `tracker-intra-second`, `hc1b-stage1`) are all ancestors of `main`
    (measured, `git merge-base --is-ancestor`), so none is in-progress work.
  - Probed D581 inside the three product containers (below, status changes).
  - Word-usage grep over the plans (below).
  - `docs/work-inventory.md`: the `## ▶ EXECUTION ORDER` section (`:955`) carries no 2026-09 date
    anywhere in `:950-1529` (measured, grep), so it is the historic phase map and adds nothing here.
    Rows D583 to D598 and DE-76 read.
- **NEXT:** get the line anchors in `tasks/panel-unblind-2026-09-22.md` (grep `STALE_CLOCK`,
  `degraded_by_failure_class`, `_FLOW_DOCTRINE`) and the context of
  `tasks/candlestick-specialist-plan.md:1631` and `:1636`; then return this file's content to the
  parent through SubagentHandback, naming this path.
- **OPEN:** which image first shipped D581. At latest the 08:24:13Z image of 2026-09-23 (mechanism:
  the 09:46Z deploy gate counted 4 image-path commits since that image, all the narrative task's,
  `tasks/narrative-guidance-2026-09-23.md:87-92`). Not proven earlier or later than that.

## 1. Status change to lead with: D581 is live, and its plan says the deploy is held

| What | Evidence | Label |
|---|---|---|
| `BiasLedger` returns no weight for every BREAK_ACCEPT verdict unless `file_break_accept` is true | `src/booksmart/episodes/ledger.py:551`, default `False` at `:99`; `products/templates.py:257` is `None`; no template under `config/` sets the key | mechanism |
| The running config in `booksmart`, `booksmart-es` and `booksmart-nq` reads `weight_break_accept 0.1`, `fade_promoted_break_accept True`, `file_break_accept False` | `docker exec` probe, containers created 2026-09-23T09:48:25Z | measured |
| The merge `d138f098` (2026-09-22T14:00:45+02:00) is inside the deployed commit `7d3fe6ae` | `git merge-base --is-ancestor d138f098 7d3fe6ae` true; image `2026-09-23T09:48:11Z` | measured |
| The plan says the deploy is held on the operator's C1 and Q1, and recommends option (a), not to ship | `tasks/ba-vote-off-2026-09-22.md` STATUS; D589 at `docs/work-inventory.md:606` | observed |
| The VP design still says D581 "is on `main` and not deployed" | `docs/vp-upgrade-design-2026-09.md:233` | observed |
| The plan warned the next deploy from main "ships (b) with nobody deciding it" | `tasks/ba-vote-off-2026-09-22.md:252-260` | observed |
| No task file, inventory row or ruling records D581 going live | grep of `tasks/*.md`, `docs/work-inventory.md`, `tasks/operator-rulings.md` for `D581` and `file_break_accept` | observed (a zero; searched under both names) |

The plan's own options table (`tasks/ba-vote-off-2026-09-22.md:232-237`): (a) today 595 gate emits,
GC 49 / ES 459 / NQ 87, T3 -0.01 (z -0.1, n=530); **(b) as merged, now live: 324 emits, GC 3 / ES 311
/ NQ 10, T3 -0.30 (z -3.0, n=288)**. The 301 emits (b) removes scored +0.30 (z +3.2, n=270), 132 of
them BREAK_ACCEPT at +0.41 (z +3.4) (`:239-251`). So GC and NQ gate emits fall by about 94% and 89%
on the plan's own replay. This is the operator's call (C1, Q1) that the deploy made without them.

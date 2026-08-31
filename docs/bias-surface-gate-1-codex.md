## VERDICT

fix-first — CODEX leg, one of two independent council legs.

## CULL

Raw candidates: 12.

- Wrong same-second lead
- Adjacent-bar capsule collisions
- Same-bar news/bias collision
- D474 ordinary-signal fail-open
- Dropped-L5 residue
- L3 entry-price mutant not equivalent
- L4 N13 mutant not equivalent
- Incomplete redraw key
- Hover lifecycle leak
- Off-screen/null tether failure
- Remaining time-chip collision
- Vacuous clip/width spy tests

Verified: 5 — four major, one minor.

Refuted: 7.

- The L3 entry-price mutant is equivalent. Emissions branch on `episodeEmission` before `entryPrice`, and the routing test supplies a finite price: `frontend/src/features/chart/useOverlayData.ts:231-245`, `frontend/src/features/chart/useOverlayData.test.ts:205-215`.
- L4 N13 is equivalent. `markerShown` is set before publishing the hit; the armed-tool clear therefore publishes `null`, which re-enters `show` and clears hover: `frontend/src/features/chart/engine/ChartEngine.ts:772-782,812-820`, `frontend/src/features/chart/useMarkerInfo.ts:59-62`.
- The redraw key covers every current `BiasPinLive` field: `frontend/src/features/chart/useOverlayData.ts:497-512`.
- Unmount/remount, product switch, and moving-hover lifecycle are cleared or invalidated correctly on the current single-chart route: `frontend/src/features/chart/useMarkerInfo.ts:42-50,96-104`, `frontend/src/features/chart/ChartController.ts:572-590`.
- Null and off-screen levels correctly retain only the stub; culling removes both mark and tether: `frontend/src/features/chart/overlays/pins.ts:289-313`.
- The time-chip and capsule interiors are now disjoint, `[1,14)` versus `[14,29)`, and the renderer reads the exported chip row: `frontend/src/features/chart/overlays/pins.ts:56`, `frontend/src/features/chart/engine/ChartEngine.ts:69,1470-1474`. The half-stroke boundary is the already-declared `pins.ts:332` gap and is not recounted.
- The repaired canvas spy now models clip lifetime, stroke width, and save/restore sufficiently for F3/F4: `frontend/src/features/chart/overlays/draw.test.ts:50-126,703-711,846-858`.

## FINDINGS

- [major] `frontend/src/features/chart/overlays/pins.ts:367`: The same-second tie-break selects the older real emission, and its test pins that wrong result → real emission IDs append `issued + 1` (`src/booksmart/signals/episode_emission.py:174-177`, `src/booksmart/signals/signal_code.py:58-60`), so ascending code order leads with `…1` instead of later `…2`. That lead controls side, colour, conviction, tether level, and card. The arm uses synthetic `A`/`B` and explicitly expects `A` (`frontend/src/features/chart/overlays/draw.test.ts:2048-2059`), proving only determinism, not newest-first semantics → sort equal timestamps by descending numeric emission sequence, or carry an explicit sequence field. Rewrite the arm with real `EP…1`/`EP…2` codes and require `…2` to lead.

- [major] `frontend/src/features/chart/overlays/pins.ts:350`: Grouping only identical bar indices does not prevent screen-space capsule collisions → capsules are fixed at 18px (`pins.ts:46-50`), while bar centres are `plotW / slots` apart (`frontend/src/features/chart/engine/axes.ts:69`) and can be far closer than 18px. The existing control deliberately places different-bar centres at 10px and 20px, producing an 8px overlap while merely asserting two capsules exist (`frontend/src/features/chart/overlays/draw.test.ts:749-753`). At dense zoom, one emission can almost completely cover another, contrary to the live-path requirement that a mark not disappear → cluster in projected screen space, allocate lanes, or displace colliding capsules. Add arms at 10px and dense sub-18px spacing that assert visible and independently reachable marks.

- [major] `frontend/src/features/chart/overlays/pins.ts:122`: A same-bar news tablet and bias capsule occupy effectively the same glyph region, while draw order and hit order disagree → news spans band rows `-1..14`, bias spans `1..14`, and both share the same x (`pins.ts:69-75,279-284,424-429`). Bias paints after news, hiding the tablet glyph and leaving principally its 2px cap. Yet their hit centres differ by 1px, and nearest-centre selection—not z-order—wins except on an exact tie (`frontend/src/features/chart/overlays/hitIndex.ts:74-94`); consequently, the upper portion of a visibly bias-painted capsule can open the hidden news card. The existing arm only checks which shape drew last (`frontend/src/features/chart/overlays/draw.test.ts:1101-1125`) → give the marks non-overlapping geometry or a combined collision group, and test both rendered bounds and hit results at several points on an exact-bar pair.

- [major] `frontend/src/features/chart/useOverlayData.ts:252`: D474’s ordinary-signal fail-open still fabricates a LONG pin for every unknown direction → the tolerant parser admits missing or arbitrary strings (`frontend/src/features/intel/signalCard.ts:44-52`), while the signal board renders an unknown side neutrally (`frontend/src/features/intel/SignalBoard.tsx:60-63`). The rationale compares a false LONG only with removing the pin; it misses the safer third option of retaining the priced call with an explicit unknown/neutral glyph. A fabricated direction on the more actionable surface is worse than honest uncertainty → use one three-way resolver for both surfaces. Render an ordinary unknown as a neutral/error mark, or fail closed with a visible data-quality indication. Add an ordinary-signal unknown-side arm.

- [minor] `frontend/src/features/intel/signalCard.ts:75`: The L5 cleanup stopped one layer early → `episodeType` and `confirmingAt` are parsed and retained on every `SignalCard` (`frontend/src/store/signals.ts:58-59`) but have no production readers. `confirmingAt` is still documented as the now-dropped deep-link join key. The order-flow tablet independently parses raw `episode_type`, so retaining these normalized card fields does not support that feature → remove both from `SignalCard`, its parser, and fixtures. If exhaustive wire validation is desired, validate them at the boundary without storing unused normalized fields.

## OPEN QUESTIONS

- I could not measure live incidence of same-second emissions or exact-bar news/bias co-occurrence. Their deterministic behavior is established, but frequency was not.
- I could not execute mutation kills, including the already-declared capsule-outline mutation, because Vitest requires writable temporary storage. Mutation conclusions above are therefore analytic where stated.

## WHAT I VERIFIED

- Resolved the plan, all 29 scoped commits, code, tests, and citations with `git show 147573f6:<path>`, plus target-qualified `git grep`, `git blame`, and commit diffs. The concurrent working tree was not used for citations.
- Used the existing Graphify graph to locate cross-layer dependencies, then verified every relevant edge against the immutable Git blobs.
- `cd frontend; npx tsc -b` was attempted but could not complete because the read-only sandbox rejected both `.tsbuildinfo` writes with `TS5033 ... EPERM`.
- As a target-only substitute, I loaded `git archive --format=tar 147573f6 frontend` into an in-memory TypeScript compiler host. Result: app config, 445 root files, 0 diagnostics; Node config, 1 root file, 0 diagnostics.
- Targeted Vitest first failed loading the config with an access-denied traversal. With `--configLoader runner`, config loading succeeded, but all six workers failed before collection on `EPERM: operation not permitted, mkdir ...\Temp\...\web`; 0 tests ran. Therefore I cannot claim the 2,373-test suite or any mutation passed in this leg.
- Mechanical arithmetic reproduced:

  - Actual same-second codes sort with `EP…1` as the current lead.
  - Two 18px capsules at the test’s 10px centre spacing overlap by 8px.
  - Same-bar bias/news bounding regions overlap by 11×13px.

- Final inspection found concurrent news-session edits and a later HEAD. They were excluded; all conclusions remain against `147573f6`.
- I did not run `npm run build`, `npm run dev`, Docker commands, or access either environment file. I made no repository changes.

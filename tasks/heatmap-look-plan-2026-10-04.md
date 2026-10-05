# Heatmap look: session shading without the veil, and a marker strip for unconfirmed columns

```
STATUS: PHASE A IS ON `main` AND PUSHED (red `3afa8a32`, green `921971d4`), ON THE OPERATOR'S GO ("continue with 1"). EVERY GATE OF STEP A3 PASSED (DONE). IT IS NOT DEPLOYED: THE DEPLOY AND THE LOOK ARE WHAT IS LEFT OF PHASE A (NEXT). The contract is dated 2026-10-05. The brief is `tasks/heatmap-look-phase-a-brief-2026-10-05.md` and the implementer's report is `tasks/heatmap-look-phase-a-report-2026-10-05.md`. Phase B waits for Monday's D622 measurement, the legend wording, and a go of its own.
LAST UPDATED: 2026-10-05T07:46:00Z (pasted), by the dispatching session, after D630 reached `main`. Before that 07:29:42Z (pasted), after the operator's yes to the deploy's hour, 06:34:35Z (pasted), after the merge and the push, 06:13:10Z (pasted), at the dispatch, 06:02:07Z, before it, and 2026-10-04T15:50:32Z (pasted), after `python scripts/vale_changed.py` returned 0 alerts. HEAD was 7a6ba78e by then; the two commits since e64694ff changed no file under `frontend/`, `scripts/deploy.ps1` or `scripts/hooks` (`git diff --name-only e64694ff HEAD -- ...` returned 0 paths), so every `file:line` in Premises still resolves. On disk: CONTRACT, Premises, Decisions, For the operator's eye, Steps (phases A, B, C), Risks and escalation, Working notes.
DONE:
- The plan, filed 2026-10-04 (`6733c62d`). The dispatching session re-read P1, P5, P10, P11, P18, P30 and `frontend/DESIGN.md:252` against `7a6ba78e` at 2026-10-04T15:51:39Z (pasted), and all seven hold.
- The go for phase A, given at 2026-10-05T05:34:35Z: "continue with 1". It is in `tasks/operator-rulings.md` with my readings (`06fa3ca0`).
- D628, the decision row of phase A (`8034e6d9`).
- The find texts of steps A1 and A2, read against `be1398a6` at 2026-10-05T05:42Z: each is present once, and no `heatmapShown` exists. The three baselines, measured again in one run at 05:42:17Z (P35). The counts in steps A1 and A2 are re-based on them, and `D-A` reads `D628` in phase A's text.
- The contract's date and the brief (`d9df19b5`), pushed with the two status commits after it; `origin/main` was `447bfb92` at 06:12Z.
- The peer's deploy ended: the guard printed 0 and `booksmart-caddy-1` reads created `2026-10-05T06:07:18Z` (both read at 06:11:40Z). The peer reports all five containers recreated, `:rollback` now `e0a415aa-dirty` on all five images, and the served bundle `index-6Dm1kSDC.js`; I have not read those three myself.
- The worktree `D:\bs-worktrees\bs-heatmap-look` on the new branch `heatmap-look-a`, cut from `447bfb920dbbcfc30d1c4809b281bf68f7df4217` at 06:13Z, status clean, with the `node_modules` junction in place (`vitest\package.json` resolves through it).
- The implementer leg, `sonnet-implementer-high`, 06:13Z to 06:21Z, on the brief, reading `447bfb92`: red `2948dca5` (`2 failed | 150 passed (152)`, `1 failed | 38 passed (39)`, `4 failed | 9 passed (13)`, each arm for the reason the plan states) and green `a4322778` (152, 39, and 13 passed) on `heatmap-look-a`. Six files, 169 insertions and 1 deletion, and no difference from the brief. Read by this session: the green diff equals the text of step A2. The peer session was told "implementer done" at 06:21Z.
- Step A3, by this session in the worktree at `a4322778`. `npm run -s check:no-legacy-client`: clean, exit 0. The one mutant (DX1, the fill's `&& !this.heatmapShown` taken out): killed, `2 failed | 150 passed (152)` on `ChartEngine.test.ts`, both arms with `expected [ { y: +0, h: 371 } ] to have a length of +0 but got 1`; reverted at 06:22:39Z, status clean. `npx tsc -p tsconfig.app.json --noEmit` and the same for `tsconfig.node.json`: both exit 0 with no output (06:23:40Z). The whole `npx vitest run --maxWorkers=2 --minWorkers=1`, 06:27:09Z to 06:32:22Z: `Test Files 185 passed (185)`, `Tests 2525 passed (2525)`, exit 0. The three touched files print 152, 39, and 13 against P35's 149, 38, and 9, which is the 8 new tests, and `git diff --stat 447bfb92..heatmap-look-a` names the six files and no other.
- The merge: the two commits cherry-picked onto `main` in order, red `3afa8a32` and green `921971d4`, and pushed (`origin/main...HEAD` was `0 0` at `921971d4`, 06:33:47Z). `git diff --stat heatmap-look-a HEAD -- frontend/src` printed nothing after it. In the main tree at `921971d4`: `npx tsc -b --force` exit 0 with no output and `npm run -s check:no-legacy-client` clean, which with the whole run above is G1. The peer session was told "D628 merged" at 06:34Z, which lifts its hold on `npm ci` in `frontend/`.
NEXT: NO AGENT AND NO JOB OF THIS SESSION IS RUNNING. Two things are left of phase A, in order:
  1. Deploy with `scripts/deploy.ps1` (steps C1 and C2). Never between 13:25Z and 20:00Z on 2026-10-05, because track C measures the cash session then (`tasks/queue-overflow-fix-2026-10-04.md`, OPEN 11 and 12). THE OPERATOR SAID YES TO THE TIME at 2026-10-05T07:03:11Z ("sure we'll deploy it in the daily break", `tasks/operator-rulings.md`): the deploy runs in the CME daily break, 21:00Z to 22:00Z on 2026-10-05, with this session attended. The daily break was my recommendation and the operator went with it (D298); the reason was that the recreate of the three products costs no tape there and doesn't land on a loaded host with the market open. It is a deploy from `main`, so it also ships what is merged by then. On `main` at 07:46Z: the delta tip at 12x (D630, red `15c79f30`, green `ab8520fa`, `tasks/delta-profile-scale-2026-10-05.md`), which the operator folded into this deploy; the Events label of the signal removal session (`51a49d5a`); and the news card rows (D631, `3a4bd483`), which that session says stay unless the operator holds them. Held off `main` by their own sessions until the operator's word or this deploy's end: the chart shift (D629, branch `chart-shift`) and the volume profile upgrade (branch `vp-upgrade`). The sessions of the volume profile, the intel plan, the news card and the chart shift were told the hour between 07:32Z and 07:36Z, and the signal removal session knew it already. Each is told again before the deploy starts and after it ends, and they start no deploy, no `npm ci` in `frontend/` and no heavy job from 20:55Z until then. Because `main` has moved since each change's own whole run, this session runs the whole frontend suite on `main` between 20:00Z and 20:55Z (two workers, the guard first), and the deploy doesn't start on a failure. Before it: the guard prints 0; free memory and NQ's `feed`/`event_queue_depth` are read; `graphify-out/.update.lock` is absent, and this session makes that directory for the length of the deploy and removes it after, so the turn-end hook of any session skips its graph rebuild meanwhile (`scripts/graphify_autoupdate.sh` exits when the directory exists); what else ships is derived from the Dockerfile's paths since the running image, the peer's `dfc8d79a-dirty`; and `.env.prod` is compared by names against the five containers. The deploy moves `:rollback` and `frontend/dist.rollback` to that build, so a `-Rollback` of it keeps the signal removal. NO WAKE IS SET FOR THIS ITEM: this session starts the deploy itself, attended, inside that hour. This session set one for 21:02Z at 06:38Z and removed it a few minutes later: the harness's safety check refused the commit that recorded it (one attempt, reason given "Production Deploy", not retried), and a deploy that fires from a wake with nobody watching is what that refusal is about.
  2. The look (C1) on ES, GC, and NQ in the logged-in tab: a LONDON session with the heatmap on has no grey veil and still has its `LONDON` label, and with the heatmap off the veil is back. In the same look, the delta tips of D630 on the three products (S7 of `tasks/delta-profile-scale-2026-10-05.md`), and the check the signal removal session handed over when it closed: the chart's overlays popover has a row that reads `Events`, where it reads `Event pins` today, and the gear panel of that row is headed `EVENTS` (`51a49d5a`; the record is D627's row). That session reports the operator's ruling of 07:47:06Z that the label ships with this deploy, and that it is closed, so it gets no message before or after. Then the deploy's stamps and shas here and in D628's row.
  After that, housekeeping: `cmd /c rmdir D:\bs-worktrees\bs-heatmap-look\frontend\node_modules` first, then the worktree and the branches `heatmap-look-a` and `delta-scale-12` can go.
TOOLS: Bash returned empty for `git rev-parse HEAD` at 15:30Z; PowerShell answered e64694ff9fa14ab23c8a1f5dc5addd12f6266673 at 2026-10-04T15:30:41Z and 39217950f5f21039f41a53ea95fa4b3b30338b3b at 15:46:44Z (the caller committed in between). PowerShell is the shell for this run.
DECIDED:
- (given by the dispatching session, not re-argued) Phase A, the session shading, is unconditional. Phase B, the marker strip, is written in full and its implementation waits for Monday 2026-10-05's measurement of D622 and for the operator's go. Each phase ships on its own.
- The design decisions DA1 to DA5, DB1 to DB9 and DX1 to DX4 in `## Decisions`.
- Review need check (DX2): none for phase A; one `opus-code-reviewer` pass on phase B's range before its deploy, because B changes the shader and its only pixel gate in one change.
- 2026-10-05, at the go (mine). The contract is dated on the go for phase A. The look of both phases was my recommendation and the operator went with it (DX3). Phase B has no go: the contract's last anti-goal keeps it unimplemented until it has one, and a change to its look after today goes in by `**AMENDED:**`.
- The go is read as covering phase A through its deploy, which is the contract's deliverable 3. My reply to the operator names the deploy and its time, so the operator can hold it. Narrowed on 2026-10-05 after the refusal in NEXT (mine): the deploy runs on the operator's yes to a time and with this session attended, and no wake carries it out.
- D628 was allocated before the dispatch, and not immediately before the green commit as DX3 says, because the brief's comment text cites the number. The implementer doesn't touch `docs/work-inventory.md`.
- The implementer is `sonnet-implementer-high` (the routing of 2026-10-05), in the worktree `D:\bs-worktrees\bs-heatmap-look` on the branch `heatmap-look-a`. The worktree's `frontend\node_modules` is a junction to the main tree's. Remove the junction with `cmd /c rmdir` before the worktree is ever removed or cleaned.
- No implementer run while a deploy is armed or running. A vitest run through the junction holds files open in the main tree's `frontend/node_modules`, and the deploy's `npm ci` rewrites that directory (mechanism; the collision was not run). The peer session that deploys the signal removal agreed the order on 2026-10-05: its deploy first, then the implementer, and no deploy and no `npm ci` in `frontend/` between my "implementer started" and "implementer done".
- The type checks before the merge are `npx tsc -p tsconfig.app.json --noEmit` and the same for `tsconfig.node.json`, run in the worktree. `npx tsc -b --force` (G1) runs in the main tree after the merge, because `tsc -b` writes build info that both trees share through the junction.
- No whole-suite baseline was taken before the dispatch: the host had 567 MB of free memory at 06:12Z. Step A3's "8 more tests" is read this way instead: the whole suite on the green branch shows no failure, the three touched files print 152, 39, and 13 against the baselines of P35 (3 + 1 + 4 = 8), and `git diff --stat 447bfb92..heatmap-look-a` names the six files of the brief and no other. A second whole run on the base would show nothing those three facts don't.
- 2026-10-05, after the merge (mine). The whole frontend run was not repeated in the main tree: `git diff --stat heatmap-look-a HEAD -- frontend/src` is empty, so the worktree's run was a run of `main`'s sources.
- `graphify update .` after the merge is left to the turn-end hook. `graph.json` was written at 06:25:16Z by a peer's hook run, the hook's floor is 30 minutes, and a rebuild by hand would load the host for a result the hook produces at the next turn end after 06:55Z. Until then the graph's `built_at_commit` is `ed1d8c21` and it doesn't know `setHeatmapShown`.
- On a loaded host the whole frontend run is `npx vitest run --maxWorkers=2 --minWorkers=1` (vitest 3.2.7). It took 306 s and the feed queues stayed under 320 through it (`tasks/queue-overflow-fix-2026-10-04.md`, OPEN 12).
OPEN:
- For the operator: the legend wording. Three wordings were put to the operator on 2026-10-05, after "4 what are the options"; the pick is theirs and phase B waits for it.
- For the operator, reported and not decided: once the dim is gone, the roughly 30 s `empty` stripe at the start of each distrusted stretch and the scheduled-break `empty` stripes are the only flat grey left on the map, so they are likely to stand out more than they do today. Phase B leaves them alone (anti-goal).
- Not re-measured: Friday 2026-10-02's stretch list and the 2026-10-10 retention date come from `tasks/heatmap-grey-bands-2026-10-04.md`. Step C3 re-runs that file's query before the look.
```

## CONTRACT

**FROZEN:** 2026-10-05

Goal: the heatmap reads smooth and visually clean on all three products (the operator's priority 1).

Deliverables:

1. **Phase A, session shading.** While the heatmap is painting, the "Session shading" overlay draws its session labels and no fill. While the heatmap is off, or on and unable to paint, it draws exactly as it does today.
2. **Phase B, unconfirmed columns.** A column carrying `FLAG_UNCONFIRMED` (0x20) or `FLAG_SUSPECT` (0x08) draws its book at full colour, and a 3 px strip in the warning colour runs along the top edge of the heatmap pane over those columns and no others. The heatmap popover carries one line that names the strip.
3. **Phase C: deploy, then look.** Each phase is deployed by the caller with `scripts/deploy.ps1` and looked at in the operator's logged-in tab on ES, GC, and NQ.

Checks that decide done (each is yes or no):

- A1. With the heatmap shown, `ChartEngine.draw()` issues no `fillRect` from y 0 with height `H - PAD_B`, and still issues `fillText('LONDON', ...)`. Pinned by `ChartEngine.test.ts`, describe "session shading under the heatmap".
- A2. With the heatmap not shown, the same draw issues exactly one such `fillRect` for the LONDON band. Same describe, the control arm.
- A3. `ChartPage` calls `controller.setHeatmapShown(true)` only when the heatmap is on and painting, and `false` otherwise. Pinned by `ChartPage.settings.test.tsx`.
- B1. `node scripts/headless-heatmap.mjs` exits 0 with the four new phase-1 checks printed as `ok`: full colour (distance ratio within 0.12 of 1.0), the strip on the top row, the strip exactly 3 CSS px tall, and no strip on clean columns.
- B2. `GROUND_SETS.dark.marker` and `GROUND_SETS.light.marker` exist, differ from each ground of their set by a CIE76 distance of 40 or more, and reach `styleUniforms(...).marker`. Pinned by `palettes.test.ts`.
- B3. The popover renders an element with `data-testid="heat-marker-legend"`. Pinned by `HeatmapPopover.test.tsx`.
- B4. `columnTreatment` returns what it returns today for every flag combination: `renderState.test.ts` passes with no assert changed.
- G1 (caller, after each green). `npx tsc -b --force` exits 0, `npx vitest run` passes, `npm run check:no-legacy-client` is clean, and for phase B `node scripts/headless-heatmap.mjs` exits 0.
- C1. Phase A in the tab: on each product, a LONDON session with the heatmap on has no grey veil and still has its `LONDON` label; with the heatmap off the veil is back.
- C2. Phase B in the tab: on each product, Friday 2026-10-02's stretches draw at full colour under the strip. If the deploy lands after those columns have left the store, the fallback in step C3 applies.

Anti-goals:

- No backend change. No change to the flags written, the stored columns, or the wire format.
- `empty` and `scar` keep their treatments. `FLAG_DIVERGED` and `FLAG_PARTIAL` keep drawing as normal (D620).
- `columnTreatment`, `TREATMENT_CODE`, `uploadRange` and the metadata texture are not changed.
- No new user setting or toggle.
- No hover tooltip on the strip (`frontend/DESIGN.md:252`).
- No edit to `frontend/src/theme/tokens.css`.
- Never a bare `npm run build`. No edit under `config/` or `skills/`.
- The Track D oddities (blank after a pan, the darker rectangle on ES, long single-colour blocks overnight, small black shapes at the top edge) are out of scope; they belong to `tasks/heatmap-and-large-trades-2026-10-04.md`.
- Phase B is not implemented until Monday 2026-10-05's measurement of D622 is in and the operator has said go.

## Premises

Every row was established in this run, on 2026-10-04, at `39217950` unless the row says otherwise.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P1 | The session veil is one `fillRect(ax, 0, bx - ax, H - padB)`, drawn only for bands with an even `index`; the label is a separate `fillText(sessionBandLabel(band.name), ax + 6, 12)` drawn for every band. | mechanism | `frontend/src/features/chart/engine/ChartEngine.ts:1232-1238` | 2026-10-04 |
| P2 | In `draw()`, `H` is `wrap.clientHeight` and `padB` is the constant `PAD_B`. | mechanism | `ChartEngine.ts:1128`, `:1188` | 2026-10-04 |
| P3 | That veil is the only `fillRect` in the chart's non-test code whose y argument is the literal `0`. | measured | `Grep` for `fillRect\([^,]+,\s*0,` over `frontend/src/features/chart`, tests excluded: one hit, `ChartEngine.ts:1234`. A healthy second caller would show as a second hit. | 2026-10-04 |
| P4 | `ChartEngine` holds no heatmap state today. The only heatmap-related state it has is `priceHidden`. | measured | `Grep` for `setPriceHidden\|priceHidden` over `frontend/src`: `ChartEngine.ts:171`, `:399-400`, `:1358`, the controller passthrough at `ChartController.ts:359-360`, and `ChartPage.tsx:112`. | 2026-10-04 |
| P5 | `ChartPage` already knows whether the heatmap is painting: `heatLive` is `useChartHeatmap`'s return value, and it gates `setPriceHidden`. | mechanism | `frontend/src/features/chart/ChartPage.tsx:76-88`, `:108-113` | 2026-10-04 |
| P6 | `tsc -b` type-checks the test files and flags a private field that is written and never read. | mechanism | `frontend/tsconfig.app.json` (`noUnusedLocals: true`, `include: ["src"]`), read this run | 2026-10-04 |
| P7 | The pre-commit hook runs no frontend gate, so a red commit whose test file doesn't type-check still commits. | measured | `Grep` for `tsc\|vitest\|npm\|frontend` in `scripts/hooks/pre-commit`: no match. The healthy case for a hook that did run one is a match on `npx`. | 2026-10-04 |
| P8 | Golden session 2 is LONDON, 07:00 to 13:00 UTC, so a bar at 08:00 UTC falls in an even-index band and is shaded. | mechanism | `frontend/src/test/fixtures/mockup-golden.json:10-31`; `axes.ts:295-309`, `:341-359` | 2026-10-04 |
| P9 | `defaultOverlayFlags()` has `sess: true`, so a fresh engine shades sessions without a flag call. | mechanism | `frontend/src/features/chart/engine/types.ts:239`; `ChartEngine.ts:159` | 2026-10-04 |
| P10 | The dim is one shader statement, `colour = mix(uGround, colour, 0.45)`, on the `unconfirmed` treatment code. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:158-160` | 2026-10-04 |
| P11 | The shader returns `uUnseeded` for a row outside the texture before it fetches the column metadata. | mechanism | `HeatmapEngine.ts:112-118` | 2026-10-04 |
| P12 | No vitest file executes the shader; the headless gate is the only instrument that reads shader pixels. | mechanism | `HeatmapEngine.ts:860` ("`null` without a context, which is every jsdom caller"); `frontend/scripts/headless-heatmap.mjs:175-181` | 2026-10-04 |
| P13 | The headless gate passes today: exit 0, 129 `ok` lines, dim ratio 0.441, 53.7 s wall. | measured | `node scripts/headless-heatmap.mjs` from `frontend/`, output kept in the session scratchpad | 2026-10-04 |
| P14 | In the gate, `FLAG_UNCONFIRMED` is set on fixture slots 1700 to 1819 only, and `UNCONFIRMED_MIX` is read only by the phase-1 dim check. | measured | `Grep` over `frontend/scripts`: `UNCONFIRMED_MIX` at `headless-heatmap.mjs:60`, `:287`, `:289`, a comment at `:1806`, and its definition at `heatFixture.mjs:49`; `bench-heatmap-rederive.mjs:25` imports other names only. `DIV_FIRST`, `DIV_LEN` at `headless-heatmap.mjs:93-94`, `:101-102`. | 2026-10-04 |
| P15 | With the dim removed, the distrusted run and its clean control sweep the same size distribution, so their mean distance from ground has a ratio near 1.0. | mechanism | `heatFixture.mjs:110-118` (size is `100 + ((row * 7 + slot * 13) % 900)` for every column, flagged or not); the two runs are the same width and adjacent, `headless-heatmap.mjs:264-272`. The gate's own comment at `:254` records 0.966; that number was not re-measured in this run, which is why step B2 has a stop on it. | 2026-10-04 |
| P16 | Ground colours reach the shader as `GROUND_SETS[lightMode ? 'light' : 'dark']` spread into `styleUniforms`, so a new field on a ground set reaches `this.style` with no further plumbing. | mechanism | `frontend/src/features/heatmap/engine/palettes.ts:65-76`, `:132-140`; `HeatmapEngine.ts:812-816` | 2026-10-04 |
| P17 | The heatmap's light mode is its own setting, separate from the app theme. | mechanism | `HeatmapPopover.tsx:181-186` (writes `lightMode` on the heatmap slice); `palettes.ts:138` | 2026-10-04 |
| P18 | `--warn` is `#C9822E` in the dark theme and `#A66517` in the light theme. | mechanism | `frontend/src/theme/tokens.css:22`, `:35` | 2026-10-04 |
| P19 | The strip colours `[0.788, 0.51, 0.18]` and `[0.651, 0.396, 0.09]` are those two tokens at 8 bits (201, 130, 46 and 166, 101, 23), and sit a CIE76 distance of 62.6 or more from every ground of their own set (dark: ground 83.1, unseeded 78.0, scar 62.6; light: 73.9, 70.8, 62.8). | measured | a `node -e` computation with the same `lab` and `deltaE76` formulas as `palettes.test.ts:29-47` | 2026-10-04 |
| P20 | The dark strip colour is 22.9 from the thermal ramp's orange stop, 48.9 from its yellow stop and 50.5 from its red stop. | measured | the same computation | 2026-10-04 |
| P21 | The heatmap canvas is placed at `top = padT` with the plot's width and height, under the chart canvas, so its top edge is y 18 of the chart canvas. | mechanism | `frontend/src/features/heatmap/chart/useChartHeatmap.ts:131-136`, `:329-335`; `ChartEngine.ts:56` | 2026-10-04 |
| P22 | The top 3 px of the pane carry no standing chart mark: session labels are at y 12 in the pad above; the candle range is padded by 4% each side; volume bars rise from `H - padB`; bias and news marks sit under `H - padB`. | mechanism | `ChartEngine.ts:1238`; `axes.ts:18`, `:38`; `overlays/volumeBars.ts:44-45`; `overlays/pins.ts` | 2026-10-04 |
| P23 | The roll marker is the one mark that reaches the top edge: a vertical line from `padT`, with its label baseline at `padT + 10`. | mechanism | `frontend/src/features/chart/overlays/rollMarker.ts:24`, `:54-69` | 2026-10-04 |
| P24 | The hover readout is built from `sampleAt`, which answers by price and never reads the treatment's colour, so removing the dim doesn't change it. | mechanism | `useChartHeatmap.ts:74-80`; `tasks/heatmap-grey-bands-2026-10-04-look.md` shows the same readout inside and outside a dimmed section, which is the same fact seen from the tab. | 2026-10-04 |
| P25 | `.ov-note` is an existing popover class, coloured `var(--warn)`, with one user (`OverlayPopover.tsx:188`). | mechanism | `frontend/src/features/chart/chart.css:350-357` | 2026-10-04 |
| P26 | No test builds a `StyleUniforms` or `GroundSet` literal, so adding a field breaks one assert only: the whole-object `toEqual` at `palettes.test.ts:143-147`. | measured | `Grep` for `StyleUniforms\|scar:\|GroundSet\|GROUND_SETS` over `frontend/src` | 2026-10-04 |
| P27 | Vitest baselines, file-scoped, all passing: `ChartEngine.test.ts` 153, `ChartController.test.ts` 38, `ChartPage.settings.test.tsx` 9, `palettes.test.ts` 28, `renderState.test.ts` 12, `HeatmapPopover.test.tsx` 16. | measured | `npx vitest run <file>` from `frontend/`, one file per call | 2026-10-04 |
| P28 | Each of those runs took 4.2 to 6.8 s warm. The first vitest run of the session took 51.1 s, 22.45 s of it environment setup. | measured | the same runs, timed with a stopwatch around each | 2026-10-04 |
| P29 | `scripts/deploy.ps1` builds the frontend into `frontend/dist.next` and swaps; `npm run build` is `tsc -b && vite build`. | mechanism | `scripts/deploy.ps1:24`, `:334`; `frontend/package.json:8` | 2026-10-04 |
| P30 | D623 is the highest decision number allocated. | measured | `Grep` for `\*\*D6\d\d\*\*` in `docs/work-inventory.md`: first hit `**D623**` at line 597 | 2026-10-04 |
| P31 | (moved to OPEN) Friday 2026-10-02's stretches and the retention date are cited from `tasks/heatmap-grey-bands-2026-10-04.md` and were not re-measured in this run, so they are not a premise. Step C3 re-runs that file's query before the look. | none | see OPEN | 2026-10-04 |
| P32 | A reason for not doing work: the strip is not drawn on the chart's 2D canvas, because that canvas has no access to per-column flags. | mechanism | the flags live in the heatmap engine's ring and metadata texture (`uploadRange.ts`, `HeatmapEngine.ts:118`); `ChartEngine` holds none of it (P4). | 2026-10-04 |
| P33 | A reason for not doing work: the strip colour is not read live from the `--warn` token, because the token follows the app theme and the strip has to follow the heatmap's own ground (P17). | mechanism | P17, P18 | 2026-10-04 |
| P34 | A reason for not doing work: no setter-only prefactor for phase A. A setter whose field nothing reads fails `tsc -b` (P6), and the read that would satisfy it is the behaviour change itself. | mechanism | P6 | 2026-10-04 |
| P35 | Vitest baselines for phase A on `be1398a6`, all passing: `ChartEngine.test.ts` 149, `ChartController.test.ts` 38, `ChartPage.settings.test.tsx` 9. P27's 153 for the first file was measured a day earlier on `39217950`. | measured | `npx vitest run` on the three files in one call from `frontend/`: 196 passed, exit 0, 40 s | 2026-10-05 |

## Decisions

Phase A:

- **DA1. The seam is `ChartEngine.setHeatmapShown(shown)`, fed from `ChartPage` with `heatLive`.** It copies `setPriceHidden` (D500) one for one: a private field, a setter that invalidates, a `ChartController` passthrough, one `useEffect`. Rejected: passing the stored setting `chart.heatmap`, because a map that is on and can't paint (no WebGL2, or a texture limit too small) would then lose the veil with nothing behind it; `heatLive` is false in that case (P5). Rejected: a new overlay flag in `OverlayFlags`, because that set is the user's toggles and this is not one.
- **DA2. Only the fill is gated.** The change is `band.index % 2 === 0 && !this.heatmapShown`. The label line is untouched, so the per-session gear gate and the label keep working as they do.
- **DA3. No prefactor; red, then green** (P34). The engine arm and the controller arm fail at red because the method doesn't exist yet, which is a `TypeError` and not an assert. The `ChartPage` arms fail at the assert. To show the engine arm is sensitive to the veil itself, the caller runs one mutant after green (step A3). Rejected: a prefactor that exposes the field through `debugState()` to satisfy the compiler, because `debugState()` is the golden gate's channel and a key added there for the compiler's sake is debris.
- **DA4. The test identifies the veil by geometry** (y 0, height `H - PAD_B`), not by its colour string, and the label by its text. A new small recorder inside the new describe captures y and height, because `recordingEngine` drops both. The existing helpers are not edited.
- **DA5. The controller passthrough is pinned with a spy on the engine method.** The forward is the whole behaviour of that method. Rejected: a drawn assertion at the controller level like D500's, because the controller aggregates to 5-minute bars and would need a second session-shaped fixture to say nothing the engine arm doesn't.

Phase B:

- **DB1. The strip is drawn by the heatmap shader, on the top edge of the heatmap pane.** It is exact per column and needs no new data path (P32). Top, because the bottom edge has the volume bars drawn in front of it and the axis band under it has the bias and news marks (P22); the top edge has only the roll marker's line (P23). Rejected: the bottom edge, for those collisions. Rejected: a strip in the 18 px pad above the pane, because the heatmap canvas doesn't cover it and the session labels live there.
- **DB2. The strip is 3 CSS px tall, with no gap under it.** 3 px is visible at a glance and thinner than any label. The shader gets the height in device pixels, `max(1, round(3 * dpr))`. Rejected: a 1 px ground-coloured gap under the strip. It would help where a hot level touches the top edge (P20: the strip is 22.9 from thermal's orange stop), but the gate's fixture has no book at the top edge, so the gap would ship with no test able to see it. It is listed for the operator below as a refinement after the look.
- **DB3. The strip colour is a `marker` field on each `GROUND_SETS` entry, set to the `--warn` value of the matching theme** (P18, P19): dark `[0.788, 0.51, 0.18]`, light `[0.651, 0.396, 0.09]`. `frontend/DESIGN.md:77` gives `--warn` the meaning "warning", and DESIGN.md reserves colour for semantics. Rejected: reading the token at draw time (P33). Rejected: a neutral grey, because grey over the map is what the operator objected to.
- **DB4. The dim is deleted, not softened.** The operator's goal is a smooth map; any mix toward ground keeps a visible band edge. Rejected: a lighter mix such as 0.8.
- **DB5. `Treatment` and `columnTreatment` stay as they are.** The shader still needs to know which columns are distrusted, and the metadata texture already says so. Only stale words change: comments and two test titles that say "dimmed".
- **DB6. The metadata fetch moves above the row test**, so the strip draws where the pane's top is off the texture (P11). The order of the remaining returns is unchanged: off-texture, then scar, then empty.
- **DB7. No hover text; one legend line in the popover.** `frontend/DESIGN.md:252` forbids tooltips on canvas marks, and the heat readout is unchanged (P24). The legend reuses `.ov-note` (P25). Its wording is the operator's (see "For the operator's eye").
- **DB8. The pixel assertions go in `headless-heatmap.mjs`, in the red commit, and the caller runs the gate at red and at green** (P12, P13: 53.7 s is past Cline's 30 s kill). The vitest reds cover what jsdom can see: the colour constants, the style hop, and the legend.
- **DB9. `tsc -b` is a green-commit gate, not a red-commit gate** (P7). B's red reads `GROUND_SETS.dark.marker`, which doesn't type-check until green.

Both phases:

- **DX1. Mutation.** The heatmap render is not on the signal and emission path, risk and sizing, or data integrity, so the committed red-then-green pair is the bar. Phase A still gets one mutant, run by the caller, because its engine arms go red on a `TypeError` rather than on the assert. Phase B needs none: the caller's gate run at B1 shows each new pixel check failing against the unchanged shader.
- **DX2. Review need check.** Phase A: no review. It is five product lines behind a pinned gate, it reaches the running system only as a static bundle, and `scripts/deploy.ps1 -Rollback` undoes it. Phase B: one `opus-code-reviewer` pass over B's commit range before its deploy. The reason is that B changes a shader and the only instrument that reads it in the same change, so nothing outside the change says the gate still has teeth. Scope: `HeatmapEngine.ts`, `palettes.ts`, `HeatmapPopover.tsx`, `headless-heatmap.mjs`, `heatFixture.mjs`. This is my recommendation; D620 shipped with no review by the operator's ruling, and the operator may rule the same here.
- **DX3. Records.** Each phase changes what the trader sees, so each gets its own `Dnnn` row, allocated by the caller in `docs/work-inventory.md` immediately before the green commit of that phase (P30: the next number today is D624, and it will have moved). The plan uses `D-A` and `D-B` as local identifiers; the caller substitutes the real numbers in the brief. The look itself was recommended by the dispatching session and taken by the operator ("I'll go with your recommendations", `tasks/operator-rulings.md`, 2026-10-04); the rows record it that way.
- **DX4. Phase count is three** (A, B, deploy and look), inside this tier.

## For the operator's eye

**The look.** With the heatmap on, the grey wash over the SYDNEY and LONDON sessions is gone and the session names stay where they are along the top. The stretches that today look greyed out draw at full colour like the rest of the map, and a thin orange line, 3 px tall, runs along the very top edge of the map above them, so you can still see at a glance where the book was unconfirmed without the map itself being dulled.

**Proposed legend line in the heatmap popover** (the wording is yours to change): `ORANGE LINE ON THE TOP EDGE: BOOK NOT CONFIRMED`.

**Wordings put to the operator on 2026-10-05**, after "4 what are the options". The pick is the operator's, and step B2.4 takes whichever is picked. The test of step B1.2 pins the element and that it has text, not the words.

| # | wording | what it tells the trader |
|---|---|---|
| 1 | `ORANGE LINE ON THE TOP EDGE: BOOK NOT CONFIRMED` | Where the mark is. "Not confirmed" is the platform's own term and doesn't say what to do about it. |
| 2 | `Orange line on top: some book updates were missed here, so sizes may be off.` | The cause and what follows from it. A sentence, like the one other note the popovers carry ("Showing the session profile; this window could not be built."). Mine to recommend. |
| 3 | `ORANGE TOP LINE: SIZES MAY BE OFF` | The shortest. What follows, and no cause. |

**Rejected alternatives:**

| alternative | why not |
|---|---|
| Keep a softer dim | Any dim leaves a band edge, and the map stops reading as one surface. |
| Strip along the bottom edge | The volume bars are drawn over that edge and the news and bias marks sit right under it. |
| Strip in grey | Grey over the map is what looked wrong in the first place; orange is the app's warning colour. |
| A hover tooltip on the strip | The design rules allow the crosshair only on the chart; the hover readout stays as it is. |
| A thin dark gap between the strip and the map | It would keep the strip apart from an orange level touching the top edge. Left out because nothing can test it yet; easy to add if the look wants it. |
| A setting to turn the strip off | Nobody asked for one, and the strip is the only warning left once the dim goes. |
| Hide session shading entirely with the heatmap on | The labels cost nothing and still say which session you are in. |

## Steps

Every command below runs from `frontend/`. The implementer runs only the file-scoped `npx vitest run <file>` commands; each took 4.2 to 6.8 s warm (P28). `npx tsc -b --force`, the whole `npx vitest run`, `node scripts/headless-heatmap.mjs` and the deploy are the caller's. Phase A's decision number is D628, allocated on 2026-10-05; `D-B` stands for the number the caller allocates for phase B (DX3). Commit path-scoped (`git commit --only -- <paths>`), with no em dash in the message.

### Phase A: session shading without the veil

**A1 (red). Three test files, no product code.**

A1.1. `src/features/chart/engine/ChartEngine.test.ts`. Find the line ` * The DrawContext inverses (drawing-tools spec §5). The drawing layer cannot`. It is the second line of a `/** ... */` comment. Insert the block below immediately above that comment's opening `/**` line, leaving one blank line after it.

```ts
/**
 * Session shading under the heatmap. While the map paints, the veil would grey the
 * map itself, so only the label stays. With the map off the veil draws as before.
 */
describe('ChartEngine — session shading under the heatmap', () => {
  // 08:00 UTC on 2024-01-01 is LONDON, index 2 of the golden sessions: a shaded band.
  const LONDON_0800 = 1_704_096_000;
  const londonBars = [bar(LONDON_0800), bar(LONDON_0800 + 60), bar(LONDON_0800 + 120)];
  const H = 400;

  /** Records the y and height of every `fillRect`, and every `fillText` string. */
  function sessionEngine(raf: RafLike = noopRaf): {
    engine: ChartEngine;
    rects: Array<{ y: number; h: number }>;
    texts: string[];
  } {
    const canvas = document.createElement('canvas');
    const wrap = document.createElement('div');
    const gutter = document.createElement('div');
    Object.defineProperty(wrap, 'clientWidth', { value: 800, configurable: true });
    Object.defineProperty(wrap, 'clientHeight', { value: H, configurable: true });
    document.body.append(wrap, canvas, gutter);
    const rects: Array<{ y: number; h: number }> = [];
    const texts: string[] = [];
    const grad = { addColorStop: () => undefined };
    const ctx = {
      setTransform: () => undefined, clearRect: () => undefined, beginPath: () => undefined,
      closePath: () => undefined, moveTo: () => undefined, lineTo: () => undefined, arc: () => undefined,
      rect: () => undefined, roundRect: () => undefined, fill: () => undefined, stroke: () => undefined,
      fillRect: (_x: number, y: number, _w: number, h: number) => { rects.push({ y, h }); },
      strokeRect: () => undefined,
      fillText: (t: string) => { texts.push(t); },
      setLineDash: () => undefined,
      save: () => undefined, restore: () => undefined, translate: () => undefined, scale: () => undefined,
      measureText: () => ({ width: 10 }), createLinearGradient: () => grad,
    };
    canvas.getContext = (() => ctx) as unknown as typeof canvas.getContext;
    const engine = new ChartEngine({ canvas, wrap, gutter, raf });
    engine.setSeeded(true);
    live = engine;
    engine.setSessions(golden.sessions as readonly SessionSpec[]);
    engine.setBars(londonBars);
    engine.setView({ off: 0, cnt: 3 });
    return { engine, rects, texts };
  }

  /** The veil is the one fill that runs from the canvas top down to the time axis. */
  const veils = (rects: ReadonlyArray<{ y: number; h: number }>) =>
    rects.filter((r) => r.y === 0 && r.h === H - PAD_B);

  it('draws the veil and the label while the heatmap is not shown', () => {
    // The control: without it, the arm below passes on a fixture that shades nothing.
    const { engine, rects, texts } = sessionEngine();
    engine.draw();

    expect(veils(rects), 'session veil fills with the heatmap not shown').toHaveLength(1);
    expect(texts).toContain('LONDON');
  });

  it('drops the veil and keeps the label while the heatmap is shown', () => {
    const { engine, rects, texts } = sessionEngine();
    engine.setHeatmapShown(true);
    engine.draw();

    expect(veils(rects), 'session veil fills with the heatmap shown').toHaveLength(0);
    expect(texts).toContain('LONDON');
  });

  it('brings the veil back on its own when the heatmap stops painting', () => {
    // Through the booked frame, not a hand-called draw: a setter that schedules
    // nothing leaves the pane as it was until the tape moves.
    const frames: FrameRequestCallback[] = [];
    const raf: RafLike = { request: (cb) => frames.push(cb), cancel: () => undefined };
    const run = (): void => {
      const due = frames.splice(0);
      due.forEach((cb) => {
        cb(0);
      });
    };
    const { engine, rects } = sessionEngine(raf);
    engine.setHeatmapShown(true);
    run();
    expect(veils(rects), 'session veil fills with the heatmap shown').toHaveLength(0);

    rects.length = 0;
    engine.setHeatmapShown(false);
    run();

    expect(veils(rects), 'session veil fills after the heatmap stopped').toHaveLength(1);
  });
});
```

A1.2. `src/features/chart/ChartController.test.ts`. Append at the end of the file:

```ts

describe('ChartController — the heatmap-shown wire reaches the engine', () => {
  it('forwards the value it was given', () => {
    const { controller } = makeController();
    const forwarded = vi.spyOn(controller.getEngine(), 'setHeatmapShown');

    controller.setHeatmapShown(true);
    expect(forwarded).toHaveBeenLastCalledWith(true);

    controller.setHeatmapShown(false);
    expect(forwarded).toHaveBeenLastCalledWith(false);
  });
});
```

A1.3. `src/features/chart/ChartPage.settings.test.tsx`. Three edits.

Find `const setPriceHidden = vi.fn();` and add on the next line:

```ts
const setHeatmapShown = vi.fn();
```

Find the line `  setPriceHidden,` inside `const named` and add on the next line:

```ts
  setHeatmapShown,
```

Find the last two lines of the file, `  });` then `});`, which close the arm "pushes a later change to hide candles" and the describe. Insert between them:

```tsx

  /*
   * The session veil (D628) is the seventh wire. It is gated on the heatmap PAINTING,
   * the same way hide candles is: a map that is on and cannot draw must keep the veil.
   */
  it('tells the engine the heatmap is shown while it paints', () => {
    act(() => {
      useChartSettingsStore.getState().set('gc', { heatmap: true });
    });
    renderPage();
    expect(setHeatmapShown).toHaveBeenCalledWith(true);
  });

  it('tells the engine the heatmap is not shown while it is off', () => {
    act(() => {
      useChartSettingsStore.getState().set('gc', { heatmap: false });
    });
    renderPage();
    expect(setHeatmapShown).toHaveBeenCalledWith(false);
    expect(setHeatmapShown).not.toHaveBeenCalledWith(true);
  });

  it('tells the engine the heatmap is not shown when it is on and cannot paint', () => {
    heatmap.live = false;
    act(() => {
      useChartSettingsStore.getState().set('gc', { heatmap: true });
    });
    renderPage();
    expect(setHeatmapShown).toHaveBeenCalledWith(false);
    expect(setHeatmapShown).not.toHaveBeenCalledWith(true);
  });

  it('pushes a later change to the heatmap being shown', () => {
    act(() => {
      useChartSettingsStore.getState().set('gc', { heatmap: false });
    });
    renderPage();
    setHeatmapShown.mockClear();
    act(() => {
      useChartSettingsStore.getState().set('gc', { heatmap: true });
    });
    expect(setHeatmapShown).toHaveBeenCalledWith(true);
  });
```

-> verify (three commands, each must match exactly):

| command | must print |
|---|---|
| `npx vitest run src/features/chart/engine/ChartEngine.test.ts` | `2 failed \| 150 passed (152)` (re-based on P35). The two failures are "drops the veil and keeps the label while the heatmap is shown" and "brings the veil back on its own when the heatmap stops painting", both with `engine.setHeatmapShown is not a function`. The control arm "draws the veil and the label while the heatmap is not shown" must PASS. |
| `npx vitest run src/features/chart/ChartController.test.ts` | `1 failed \| 38 passed (39)`. The failure is "forwards the value it was given"; the spy can't attach to a method that doesn't exist. |
| `npx vitest run src/features/chart/ChartPage.settings.test.tsx` | `4 failed \| 9 passed (13)`. Each of the four new arms fails at its first `expect(setHeatmapShown).toHaveBeenCalledWith(...)` with `Number of calls: 0`. |

**STOP if the control arm fails.** That means the veil isn't the fill the test thinks it is (P1, P2, P3), and the plan is wrong, not the code. Report it; don't adjust the filter.

Commit the three test files alone: `test(chart): pin the session veil under the heatmap`.

**A2 (green). Three product files.**

A2.1. `src/features/chart/engine/ChartEngine.ts`, three edits.

Find:

```ts
  private priceHidden = false;
  private decimals = 2;
```

Replace with:

```ts
  private priceHidden = false;
  /** D628: the heatmap is painting behind this canvas, so the session veil comes off. */
  private heatmapShown = false;
  private decimals = 2;
```

Find:

```ts
  setHistoryState(s: HistoryState): void {
```

Insert above it:

```ts
  /** D628: session shading keeps its labels and drops its fill while the heatmap paints. */
  setHeatmapShown(shown: boolean): void {
    this.heatmapShown = shown;
    this.invalidate();
  }

```

Find (one occurrence, in the session shading block of `draw()`):

```ts
        if (band.index % 2 === 0) {
```

Replace with:

```ts
        if (band.index % 2 === 0 && !this.heatmapShown) {
```

A2.2. `src/features/chart/ChartController.ts`. Find:

```ts
  setPriceHidden(hidden: boolean): void {
    this.engine.setPriceHidden(hidden);
  }
```

Add after it, with one blank line between:

```ts
  /** D628: tells the engine the heatmap is painting behind it. */
  setHeatmapShown(shown: boolean): void {
    this.engine.setHeatmapShown(shown);
  }
```

A2.3. `src/features/chart/ChartPage.tsx`. Find:

```tsx
    controller?.setPriceHidden(heatLive && heat.hideCandles);
  }, [controller, heatLive, heat.hideCandles]);
```

Add after it:

```tsx
  useEffect(() => {
    // D628: gated on the heatmap PAINTING, as above. A map that is on and cannot
    // draw keeps the session veil, which is then the only shading there is.
    controller?.setHeatmapShown(heatLive);
  }, [controller, heatLive]);
```

-> verify: the same three commands print `152 passed (152)`, `39 passed (39)` and `13 passed (13)`.

Commit the three product files alone: `feat(chart): drop the session veil under the heatmap`. The D628 row is already filed (`8034e6d9`).

**A3 (caller's gates, after A2).**

- `npx tsc -b --force` exits 0; `npx vitest run` passes with 8 more tests than the caller's own baseline on the base commit; `npm run check:no-legacy-client` is clean.
- One mutant, because the engine arms went red on a missing method (DA3). In `ChartEngine.ts`, change `band.index % 2 === 0 && !this.heatmapShown` back to `band.index % 2 === 0`. `npx vitest run src/features/chart/engine/ChartEngine.test.ts` must print `2 failed`, both with `expected [ { y: 0, h: 371 } ] to have a length of 0` or the same shape. Revert with `git checkout -- src/features/chart/engine/ChartEngine.ts` (safe only because A2 is committed).

### Phase B: full colour and a marker strip (gated)

**Do not start until both hold:** Monday 2026-10-05's measurement of D622 is recorded, and the operator has said go in words. The caller also settles the legend wording first; the string below is the proposal.

**B1 (red). Test files and the gate, no product code.**

B1.1. `src/features/heatmap/engine/palettes.test.ts`, three edits.

Find:

```ts
    expect(GROUND_SETS.dark).toEqual({
      ground: [0.02, 0.02, 0.03],
      unseeded: [0.13, 0.13, 0.16],
      scar: [0.34, 0.06, 0.12],
    });
```

Replace with (the whole-object comparison would break on any new field; the three values are what the arm is about):

```ts
    expect(GROUND_SETS.dark.ground).toEqual([0.02, 0.02, 0.03]);
    expect(GROUND_SETS.dark.unseeded).toEqual([0.13, 0.13, 0.16]);
    expect(GROUND_SETS.dark.scar).toEqual([0.34, 0.06, 0.12]);
```

Inside `describe('GROUND_SETS', ...)`, after the arm "keeps the scar apart from the ground in both modes, since it means a hole", add:

```ts

  it('carries a marker colour that reads against every ground of its own set', () => {
    for (const mode of ['dark', 'light'] as const) {
      const marker = GROUND_SETS[mode].marker;
      expect(marker, `${mode} marker`).toHaveLength(3);
      for (const key of ['ground', 'unseeded', 'scar'] as const) {
        expect(
          deltaE76(marker, GROUND_SETS[mode][key]),
          `${mode} marker against ${key}`,
        ).toBeGreaterThanOrEqual(40);
      }
    }
  });
```

Inside `describe('styleUniforms', ...)`, after the arm "swaps all three grounds together in light mode", add:

```ts

  it('carries the marker of the ground set in force', () => {
    // The warning token at each ground: #C9822E on dark, #A66517 on light.
    const dark = styleUniforms({ palette: 'thermal', lightMode: false, filter: null, exposure: 1, gamma: 1 });
    const light = styleUniforms({ palette: 'thermal', lightMode: true, filter: null, exposure: 1, gamma: 1 });

    expect(dark.marker).toEqual([0.788, 0.51, 0.18]);
    expect(light.marker).toEqual([0.651, 0.396, 0.09]);
  });
```

B1.2. `src/features/heatmap/HeatmapPopover.test.tsx`. Append at the end of the file:

```tsx

describe('HeatmapPopover - the marker legend', () => {
  it('names the strip that marks unconfirmed columns', () => {
    // The strip has no tooltip (canvas marks carry none), so this line is the
    // only place the product says what it means.
    render(<HeatmapPopover product="gc" />);

    const legend = screen.queryByTestId('heat-marker-legend');
    expect(legend, 'the legend line for the unconfirmed-column strip').not.toBeNull();
    expect(legend?.textContent?.trim().length ?? 0).toBeGreaterThan(0);
  });
});
```

B1.3. `src/features/heatmap/engine/renderState.test.ts`. Titles and one comment only; no assert changes.

| find | replace with |
|---|---|
| `SUSPECT dims, it does not scar` | `SUSPECT is marked, it does not scar` |
| `neither dimmed nor scarred` | `neither marked nor scarred` |
| `// no book to dim, so the absent book still wins.` | `// no book to mark, so the absent book still wins.` |

In `src/features/heatmap/engine/uploadRange.test.ts`, line 252, change the comment words `the shader dims it` to `the shader marks it`.

B1.4. `scripts/heatFixture.mjs`. Find the block:

```js
/** How far a distrusted column is mixed back toward GROUND, mirroring
 *  `FRAGMENT_SRC`'s `mix(GROUND, colour, 0.45)`. A gate reads it as a ratio of
 *  distances rather than as a colour, because the fixture varies size by
 *  column and so no two columns share a pixel value to compare against. */
export const UNCONFIRMED_MIX = 0.45;
```

Replace with:

```js
/** The strip a distrusted column carries on the pane's top edge: the colour
 *  mirrors `GROUND_SETS.dark.marker` at 8 bits, the height mirrors
 *  `MARKER_STRIP_PX` in `HeatmapEngine.ts`, in CSS pixels. */
export const MARKER = [201, 130, 46];
export const MARKER_STRIP_PX = 3;
```

B1.5. `scripts/headless-heatmap.mjs`, six edits.

(a) In the import list from `./heatFixture.mjs`, replace the line `  UNCONFIRMED_MIX,` with these two lines, keeping the list alphabetical (they go between `GROUND,` and `SCAR,`):

```js
  MARKER,
  MARKER_STRIP_PX,
```

(b) Find `// live look failed on; they now have to draw their book, dimmed.` and replace with `// live look failed on; they now draw their book at full colour under a strip.`

(c) Replace the comment block that starts `    // Fix 1. The checks above already say a distrusted column is neither scar` and ends `    // a correct shader reads 0.435 rather than 0.45.` with:

```js
    // A distrusted column draws its book at full colour (D-B). The fixture varies
    // size by column, so distances from GROUND compare where colours cannot: the
    // flagged run and an equally wide clean run beside it sweep the same sizes,
    // and their mean distances agree. The dim this replaced read 0.441.
```

(d) In the lines that follow, rename the identifier `dimmed` to `flagged` in all three places it occurs (`const dimmed = meanDist(inDiv);`, `const ratio = dimmed / ...`, and inside the check's detail string).

(e) Find:

```js
    check(
      `a distrusted column draws a dimmed book, not a full one (${ratio.toFixed(3)})`,
      inDiv.length > 0 && control.length > 0 && Math.abs(ratio - UNCONFIRMED_MIX) < 0.12,
      `mean distance from ground ${flagged.toFixed(1)} distrusted against ${full.toFixed(1)} clean,`
        + ` ratio ${ratio.toFixed(3)} against the shader's ${UNCONFIRMED_MIX}`,
    );
```

(after edit (d) the first detail line reads `flagged`; before it, `dimmed`). Replace with:

```js
    check(
      `a distrusted column draws its book at full colour (${ratio.toFixed(3)})`,
      inDiv.length > 0 && control.length > 0 && Math.abs(ratio - 1) < 0.12,
      `mean distance from ground ${flagged.toFixed(1)} distrusted against ${full.toFixed(1)} clean,`
        + ` ratio ${ratio.toFixed(3)} against 1.0`,
    );

    // The strip. Rows count from the bottom, so the pane's top row is height - 1.
    const dpr = await page.evaluate(() => window.devicePixelRatio || 1);
    const stripPx = Math.max(1, Math.round(MARKER_STRIP_PX * dpr));
    const rowAt = (y) => page.evaluate((yy) => window.__heatProbe?.sample(yy) ?? null, y);
    const topRow = await rowAt(height - 1);
    const lastStripRow = await rowAt(height - stripPx);
    const underStrip = await rowAt(height - stripPx - 1);
    const isMarker = (row, i) =>
      Math.abs(row.pixels[i * 4] - MARKER[0]) <= TOL &&
      Math.abs(row.pixels[i * 4 + 1] - MARKER[1]) <= TOL &&
      Math.abs(row.pixels[i * 4 + 2] - MARKER[2]) <= TOL;
    const rgbAt = (row, i) =>
      `${row.pixels[i * 4]},${row.pixels[i * 4 + 1]},${row.pixels[i * 4 + 2]}`;
    check(
      'the three strip rows came back',
      topRow !== null && lastStripRow !== null && underStrip !== null,
    );
    if (topRow !== null && lastStripRow !== null && underStrip !== null) {
      check(
        `a distrusted column carries the marker strip on the pane's top row (${inDiv.length}px)`,
        inDiv.length > 0 && inDiv.every((i) => isMarker(topRow, i)),
        `first distrusted pixel ${rgbAt(topRow, inDiv[0])} against the marker ${MARKER.join(',')}`,
      );
      check(
        `the strip is ${stripPx}px tall: its last row is marker and the row under it is not`,
        inDiv.length > 0 &&
          inDiv.every((i) => isMarker(lastStripRow, i)) &&
          inDiv.every((i) => !isMarker(underStrip, i)),
        `row ${height - stripPx}: ${rgbAt(lastStripRow, inDiv[0])},`
          + ` row ${height - stripPx - 1}: ${rgbAt(underStrip, inDiv[0])}`,
      );
      check(
        'no clean column carries the strip',
        control.length > 0 && control.every((i) => !isMarker(topRow, i)),
        `${control.filter((i) => isMarker(topRow, i)).length} of ${control.length}px`,
      );
    }
```

(f) Two wording edits. Find `Same shape as phase 1's UNCONFIRMED_MIX` and replace `UNCONFIRMED_MIX` with `distance`. In the final `console.log`, replace `the distrusted run drew a dimmed book` with `the distrusted run drew a full book under its marker strip`.

-> verify (implementer):

| command | must print |
|---|---|
| `npx vitest run src/features/heatmap/engine/palettes.test.ts` | `2 failed \| 28 passed (30)`. "carries a marker colour that reads against every ground of its own set" fails on `dark marker` being `undefined`; "carries the marker of the ground set in force" fails with `expected undefined to deeply equal [ 0.788, 0.51, 0.18 ]`. "keeps the shipped shader constants as the dark set" must PASS. |
| `npx vitest run src/features/heatmap/HeatmapPopover.test.tsx` | `1 failed \| 16 passed (17)`: `the legend line for the unconfirmed-column strip: expected null not to be null`. |
| `npx vitest run src/features/heatmap/engine/renderState.test.ts` | `12 passed (12)`. |
| `node --check scripts/headless-heatmap.mjs` | no output, exit 0 (a syntax check only; the implementer does not run the gate). |

-> verify (caller, at red): `node scripts/headless-heatmap.mjs` exits 1 with exactly three FAILED ASSERTIONS: "a distrusted column draws its book at full colour (0.44x)", "a distrusted column carries the marker strip on the pane's top row", and "the strip is 3px tall". It prints 130 `ok` lines (129 today, less the dim check, plus "the three strip rows came back" and "no clean column carries the strip"). Any other failed check is a STOP.

Commit the six files alone: `test(heatmap): pin full colour and the marker strip`.

**B2 (green). Product code.**

B2.1. `src/features/heatmap/engine/palettes.ts`, four edits.

In `interface GroundSet`, after the `scar: Rgb;` line add:

```ts
  /** The strip over a column the sampler distrusts: `--warn` at this ground (D-B). */
  marker: Rgb;
```

In `GROUND_SETS.dark`, after `scar: [0.34, 0.06, 0.12],` add `    marker: [0.788, 0.51, 0.18],`.

In `GROUND_SETS.light`, after `scar: [0.95, 0.8, 0.84],` add `    marker: [0.651, 0.396, 0.09],`.

In `interface StyleUniforms`, after its `scar: Rgb;` line add `  marker: Rgb;`.

`styleUniforms` needs no edit: it spreads the ground set (P16).

B2.2. `src/features/heatmap/engine/HeatmapEngine.ts`, eight edits.

(a) Immediately above the line `const VERTEX_SRC = \`#version 300 es` add:

```ts
/** Height of the distrust strip on the pane's top edge, in CSS pixels (D-B). */
const MARKER_STRIP_PX = 3;

```

(b) In `FRAGMENT_SRC`, after `uniform vec3 uScar;` add:

```glsl
uniform vec3 uMarker;
uniform float uMarkerPx;
```

(c) In `FRAGMENT_SRC`, find `  int col = (uFirstSlot + k) % uCapacity;` and add after it:

```glsl

  // Read ahead of the row test: the strip sits on the pane's top edge, which
  // can be off the texture, and the row test returns before anything below it.
  uvec4 meta = texelFetch(uMeta, ivec2(col, 0), 0);
  if (meta.g == ${TREATMENT_CODE.unconfirmed}u && uResolution.y - gl_FragCoord.y < uMarkerPx) {
    fragColor = vec4(uMarker, 1.0);
    return;
  }
```

(d) In `FRAGMENT_SRC`, delete the old fetch, which is now a redeclaration. Find:

```glsl
  uvec4 meta = texelFetch(uMeta, ivec2(col, 0), 0);
  if (meta.g == ${TREATMENT_CODE.scar}u) {
```

Replace with:

```glsl
  if (meta.g == ${TREATMENT_CODE.scar}u) {
```

(e) In `FRAGMENT_SRC`, find:

```glsl
  vec3 colour = (size == 0.0) ? uGround : mix(uGround, ramp(t), pass);
  if (meta.g == ${TREATMENT_CODE.unconfirmed}u) {
    colour = mix(uGround, colour, 0.45);
  }
  fragColor = vec4(colour, 1.0);
```

Replace with:

```glsl
  vec3 colour = (size == 0.0) ? uGround : mix(uGround, ramp(t), pass);
  fragColor = vec4(colour, 1.0);
```

(f) In `interface Uniforms`, after `scar: WebGLUniformLocation | null;` add:

```ts
  marker: WebGLUniformLocation | null;
  markerPx: WebGLUniformLocation | null;
```

(g) In `initGl`, after `scar: gl.getUniformLocation(this.program, 'uScar'),` add:

```ts
      marker: gl.getUniformLocation(this.program, 'uMarker'),
      markerPx: gl.getUniformLocation(this.program, 'uMarkerPx'),
```

(h) In `draw`, after `gl.uniform3f(this.uniforms.scar, ...style.scar);` add:

```ts
    gl.uniform3f(this.uniforms.marker, ...style.marker);
    gl.uniform1f(this.uniforms.markerPx, Math.max(1, Math.round(MARKER_STRIP_PX * dpr)));
```

`dpr` is already a local of `draw` (`const dpr = window.devicePixelRatio || 1;`).

B2.3. `src/features/heatmap/engine/renderState.ts`. Comments only.

| find | replace with |
|---|---|
| `is dimmed rather than hidden.` | `is marked rather than hidden.` |
| `an UNCONFIRMED column is drawn, dimmed, and still anchors.` | `an UNCONFIRMED column is drawn, marked, and still anchors.` |

Leave the D620 comment ("so dimming it greyed bands across the pane") as it is; it is the reason for D620.

B2.4. `src/features/heatmap/HeatmapPopover.tsx`. Find:

```tsx
        onChange={(v) => set(product, { hideCandles: v })}
      />
    </div>
```

Replace with (the sentence is the operator-approved wording the caller puts in the brief; the proposal is shown):

```tsx
        onChange={(v) => set(product, { hideCandles: v })}
      />
      <div className="ov-note" data-testid="heat-marker-legend">
        ORANGE LINE ON THE TOP EDGE: BOOK NOT CONFIRMED
      </div>
    </div>
```

-> verify (implementer): `palettes.test.ts` prints `30 passed (30)`, `HeatmapPopover.test.tsx` prints `17 passed (17)`, `renderState.test.ts` prints `12 passed (12)`.

Commit the four product files with the `D-B` row: `feat(heatmap): mark unconfirmed columns with a strip`.

**B3 (caller's gates, after B2).**

- `npx tsc -b --force` exits 0; `npx vitest run` passes with 3 more tests than the caller's baseline after phase A; `npm run check:no-legacy-client` is clean.
- `node scripts/headless-heatmap.mjs` exits 0 and prints 133 `ok` lines, including the four new ones. **STOP if the full-colour ratio is outside 0.88 to 1.12** (P15 was not re-measured), or if any check that passed at B1 fails now.
- Read `frontend/.artifacts/p3-heatmap-dev.png` and confirm the strip is visible over the flagged run and nowhere else.
- No mutant is needed: B1's gate run already showed each new check failing against the unchanged shader.
- The review of DX2, then the fix brief if it returns findings.

### Phase C: deploy and look

**C1. Deploy (caller).** `scripts/deploy.ps1`, the same way D620's frontend change shipped (`tasks/book-repair-2026-09-30.md`). Before it, derive what else the deploy would ship with the image-path command in `AGENTS.md` ("What a deploy ships"), and compare `.env.prod` against the running containers by name; this plan adds nothing to either. Never a bare `npm run build`. Confirm `frontend/dist` swapped and caddy was recreated, as D620 recorded.

**C2. The look for phase A** (operator's tab, `https://localhost/<product>/chart`, each of es, gc, nq; hard-reload first so the new bundle loads):

1. Session shading ticked, heatmap on, a timeframe that shows a LONDON session (07:00 to 13:00 UTC, which is 09:00 to 15:00 on the tab's UTC+2 axis). Yes or no: the `LONDON` label is there and the pane under it has no grey wash. The same for `SYD`.
2. Heatmap off. Yes or no: the grey wash is back on LONDON and SYDNEY.

**C3. The look for phase B** (after B's deploy):

1. Re-run the stretch query from `tasks/heatmap-grey-bands-2026-10-04.md:61-68` to get the distrusted stretches now in the store, per product.
2. If Friday 2026-10-02 is still stored (expected until about 2026-10-10): on each product, 1M timeframe, pan to each stretch the query returned. Yes or no: the map under the stretch is at full colour with no darker band, and an orange line runs along the top edge of the pane across the stretch and stops where the stretch stops. Open the heatmap popover: the legend line is there.
3. If Friday has left the store: use the newest stretches the query returns instead. If the query returns none (D622 holds and nothing is flagged), the live check is that no dimmed band exists anywhere and the legend line is present; the strip itself is then confirmed only on the gate's screenshot from B3, and the report says so in those words.
4. Report what the roughly 30 s `empty` stripe at the start of each stretch, and the scheduled-break stripes, look like next to the full-colour map. This goes to the operator as an observation; nothing in this plan changes them.

**C4. Records (caller).** The `D-A` and `D-B` rows, the STATUS block of this file with each sha, and a one-line pointer in `tasks/heatmap-grey-bands-2026-10-04.md`.

## Risks and escalation

**High-risk surfaces: none.** Neither phase touches the live trading or emission path, a schema migration, concurrency, or an irreversible data operation. Both are frontend draw changes, and `scripts/deploy.ps1 -Rollback` puts back the previous bundle (a second deploy moves the rollback tag, so roll back before deploying anything else).

Hard stops for the implementer:

- The control arm in A1.1 fails, or any pre-existing test in the six files fails before a step's edits. Report; don't adapt the test.
- A find text in this plan matches zero times or more than once. Report the file and the text; don't pick one.
- Anything that would need an edit to `renderState.ts` logic, `uploadRange.ts`, `tokens.css`, or a file outside the lists above.

Risks for the caller:

- **A fresh worktree has no `frontend/node_modules`.** The implementer's vitest commands need it; set it up before the dispatch.
- **The first vitest run of a session is cold: 51.1 s measured, against Cline's 30 s kill** (P28). Run one vitest file in the worktree yourself before the dispatch so the implementer's runs are warm (4 to 7 s).
- **The headless gate needs the GPU context.** A run in which every pixel check fails at once has lost its context; re-run before reading it as a regression.
- **The gate and the shader change in one phase.** B1's caller run is what proves the new checks can fail; don't skip it, and don't let B1 and B2 be squashed.
- **Other gate phases sample the same ring.** Phases 2 to 6 read the flagged run at mid rows, where it becomes brighter. P14 says none of them models the dim, and none samples above 95% of the height; if one fails at B3, stop and report; don't loosen it. The gate runs in the dark ground only, so the light strip colour is pinned by `palettes.test.ts` and by nothing that draws it.
- **The deploy ships whatever else is pending on the image paths and the mounts**, not only this change. Derive the list (C1).
- **The strip is 22.9 CIE76 from thermal's orange stop** (P20). Where a hot level touches the top edge the strip can blend into it. This is the gap alternative under "For the operator's eye"; if the look shows it, it is a follow-up with its own fixture phase.
- **A phase-B deploy after about 2026-10-10 can't be checked on Friday's data** (C3.3).

## Working notes

- Read at `e64694ff`: `tasks/heatmap-grey-bands-2026-10-04.md` (whole file) and `tasks/heatmap-grey-bands-2026-10-04-look.md` (whole file).
- Session fill and label: `frontend/src/features/chart/engine/ChartEngine.ts:1223-1240`. The fill is `x.fillRect(ax, 0, bx - ax, H - padB)` on even `band.index`; the label is `x.fillText(sessionBandLabel(band.name), ax + 6, 12)` on every band. `PAD_T = 18`, `PAD_B = 29` (`ChartEngine.ts:56`, `:58`).
- The engine has no heatmap state today. `ChartPage.tsx:76-88` gets `heatLive` from `useChartHeatmap` (true only when the engine is mounted and `hasContext`), and `ChartPage.tsx:108-113` passes `heatLive && heat.hideCandles` to `controller.setPriceHidden` (D500). That effect is the pattern phase A copies.
- The heatmap canvas is a sibling under `#cv`, placed at `top = plot.padT`, `width = plot.plotW`, `height = plot.plotH` (`useChartHeatmap.ts:131-136`, `:329-335`). So its top edge is y = 18 of the chart canvas, 6 px under the session label baseline (y = 12), and its bottom edge is the time-axis line at `H - PAD_B`.
- The dim: `HeatmapEngine.ts:158-160`, `colour = mix(uGround, colour, 0.45)` on `TREATMENT_CODE.unconfirmed`. A row outside the texture returns `uUnseeded` at `:113-116`, BEFORE the metadata fetch at `:118`, so a marker test placed after that return would not draw where the pane top is off the texture.
- jsdom has no WebGL2 (`HeatmapEngine.ts:18-20`, `palettes.ts:149-153`), so no vitest arm executes the shader. The only instrument that reads shader pixels is `frontend/scripts/headless-heatmap.mjs`, whose current arm asserts the dim as a ratio against `UNCONFIRMED_MIX` (`:247-290`).
- `frontend/DESIGN.md`: `--warn` is the warning token (`:77`); canvas reads tokens on each draw (`:96-100`, `:274`); "Don't put hover tooltips on canvas marks" (`:252`); "Don't alter a palette value in `tokens.css`" (`:269`).
- `--warn` is `#C9822E` in the dark theme and `#A66517` in the light one (`frontend/src/theme/tokens.css:22`, `:35`).
- Ground colours live in `GROUND_SETS` (`palettes.ts`), keyed by the heatmap's own "Light mode" setting, which is independent of the app theme. `styleUniforms` spreads the chosen set, so a fourth field there reaches the engine's `this.style` with no new plumbing. `palettes.test.ts:142-148` asserts the dark set with `toEqual` on the whole object, so adding a field forces an edit to that assert; the plan rewrites it to three per-field asserts in the red commit.
- What uses the pane's edges on the chart canvas (which sits in front of the heatmap canvas): volume bars rise from `H - padB` (`volumeBars.ts:44-45`); bias and news marks are in the axis band under `H - padB` (`pins.ts`); the roll marker label is at `padT + LABEL_DY` and the candle range carries a `Y_PAD_FRAC` pad (`axes.ts:38`). The top 4 px of the heatmap pane carry no standing chart mark. `#histpill` is DOM at `top: 22px; left: 8px` and hidden unless history is loading (`chart.css:192-209`); `#chartctl` is at `bottom: 36px` (`chart.css:240-245`).
- TENTATIVE design for A: `ChartEngine.setHeatmapShown(on)` copying `setPriceHidden` (D500), a `ChartController` passthrough, and a `ChartPage` effect passing `heatLive`. The fill is skipped while shown; the label line is untouched. `frontend/tsconfig.app.json` has `noUnusedLocals: true`, so a setter whose field nothing reads fails `tsc -b`; that rules out a setter-only prefactor.
- TENTATIVE design for B: `columnTreatment` and the meta texture stay as they are. The shader loses the `mix(uGround, colour, 0.45)` line and gains a strip at the TOP of the heatmap canvas over unconfirmed columns. The strip test has to run before the off-texture return, so the metadata fetch moves above the row test.
- The wiring test pattern for A is `ChartPage.settings.test.tsx`: a named `vi.fn()` per setter (`:24-38`) and `useChartHeatmap` mocked as `heatmap.live && o.enabled` (`:78-80`).
- `HeatmapPopover.test.tsx` asserts through the store; no arm reads `.ov-note`. `.ov-note` exists in `chart.css:350-357` and is coloured `var(--warn)`.
- `scripts/deploy.ps1` builds the SPA with `npm run build -- --outDir dist.next --emptyOutDir` (`:334`); `npm run build` is `tsc -b && vite build` (`package.json:8`). The pre-commit hook runs no frontend gate (grep for `tsc|vitest|npm|frontend` in `scripts/hooks/pre-commit` returned nothing).

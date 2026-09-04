# Heatmap zoom bins, heatmap settings popover, overlay fixes (2026-09-04)

**STATUS:** ✅ COMPLETE at `e7c7ec3f` (code HEAD `defdb666`). Four packages, two review
axes, one fix package, one fixes review, six minors closed. Plan written on Fable (design
only); every code and test commit, both reviews and all fixes ran on Opus or Sonnet
subagents per the operator's routing ruling of today. Fable did not touch `src/` or tests.
**LAST UPDATED:** 2026-09-04 16:25 local (closed; pushed with this commit)
**MINORS CLOSED 16:20 at `e7c7ec3f`**: `548f7bf7` GPU-1 (a `bin 3 phase 1` arm; both
phase mutants now killed, 67 and 66 ok against a 68 control), `6651fe69` FILTER-1 (two
on-threshold arms, both `<` mutants killed), `defdb666` PRE-1 (not equivalent: `2651.2 /
0.1` floors a bin short, arm fails by one bin gap in pixels; mutant killed), OPS-1, DOC-1
and CNT-1 as report corrections (ten persisted stores, five with the same hydrate hole).
Gates at `defdb666`: tsc 0, vitest 2598/2598, GPU gate 68 ok, no-legacy-client clean.
The agent died on the 16:20 session limit AFTER its close commit, so nothing was lost.
Two corrections it made to the fixes review: `0.1 * 100 === 10` is true (the arms use
0.25 anyway), and `frontend/node_modules` was found damaged before this package started
(`.bin` and `@esbuild` absent, a recursive delete through a junction) and repaired with
`npm install`; `package-lock.json` is byte-identical by object hash, so its ` M` is a
line-ending stat artifact. No third review: the arms are the reviewer's own measured
fixes and the report carries their controls.
**NOT DEPLOYED, and held by operator ruling 2026-09-04 16:45**: "we'll hold the
deployment until the other sessions are done", taking a hold I recommended (D298: the
recommendation is mine). The COB session's pre-deploy council returned REJECT on this
exact deploy (`docs/cob-predeploy-council.md`, D505) on a frame-clock blocker whose fix
is not started; available memory was 1,424 MB and the clock was inside the COMEX cash
session. Full reasoning and the release condition: `tasks/operator-rulings.md`, this
date. The live bundle is dated 2026-09-01, so none of this work is on the site.
**Reviewing it needs no deploy**: `VITE_WS_URL=ws://localhost:5173/ws/gc npm run dev` in
`frontend/` serves the working tree and proxies `/ws` to the running stack, writing
nothing to `frontend/dist`.
🔚 **SESSION CLOSED 2026-09-04 ~20:05 local, deliberately, with the six calls OUTSTANDING.**
Operator: "okay we'll pick this up later, there are more issues that came up". **This is a
close, not an interruption**: nothing is running, no agent is dispatched, no timer is set,
the dev server on 5173 is stopped, and every commit is pushed. The only open item is the
six judgement calls listed at the foot of this block, which are the operator's to decide
and are now viewable on the LIVE site rather than needing a dev server. **Reopen trigger:**
the operator returning to those calls, or a defect in the shipped heatmap. Do not re-verify
the deploy; it is recorded below and was measured, not inferred.
✅ **DEPLOYED 2026-09-04T17:48Z, exit 0, and the work is LIVE.** Image Created
`17:47:43.466Z`; all three products started `17:48:38Z` (nq `.350`, es `.360`, gc `.366`,
a 16 ms spread), caddy `17:48:41Z`, so every process postdates the image. Migration `0044`
applied, `alembic_version` reads 0044. `frontend/dist` swapped at `17:46:07Z` with
`dist.rollback` kept and `dist.next` cleaned up. **The bundle is verifiably the new one**:
`bs.heatmapSettings.v1` is in `dist/assets/index-D5YPQnPg.js` and appears **zero** times in
`dist.rollback`. Edge serves it, 481 bytes on the host, 481 inside caddy and 481 through
caddy's own TLS; a host-side https fetch fails on a PowerShell 5.1 client quirk, not a
server fault, and http answers 308 as designed. 200 log lines per product, zero errors.
**The `lru_cache` question was measured, not assumed**: rendered inside the running gc
container, `load_specialist_prompt('liquidity')` is 37,515 chars, reproducing 1a's
`50ec4907` figure, with all four regime fields present and no `{{` unresolved. So the mount
is no longer ahead of the image. ⚠️ **`deploy.ps1` exits 1 unless `CADDY_DOMAIN` is
exported first**, deliberately absent from `.env.prod`; `$env:CADDY_DOMAIN='localhost'`,
read from the running edge. Two attempts by design, not classifier instability. **My own
gate before the build**: 7541 passed, 1 skipped, 26 deselected, exit 0, ruff `--no-cache`
clean, output to a file rather than a tail. That run straddled `4048910f` and `9220e130`,
both `docs/`+`tasks/` only and neither in the image, so it stands.
⛔ **DEPLOY WAS BLOCKED 17:27Z, and the block was NOT the operator's hold.** The timer fired at
17:31:18Z with 3,122 MB free and the cash session closed, so both timing grounds are
satisfied and the deploy did NOT run. The operator asked me to recheck the greenlight
rather than trust it, which is what surfaced this. Two independent blockers, both in
session 63's work and both opened AFTER it reported item 3 done: `scripts/score_directives.py`
carries 72 uncommitted insertions, last written 36 seconds before I looked, and
**`origin/main` is RED** - `aaa17dd9` is the red half of a red-first pair, 8 arms against
attributes the driver does not have yet, so `tests/scripts/test_score_directives.py` is 8
failed, 34 passed at HEAD. 🔑 **`scripts/deploy.ps1` builds the image from the WORKING
TREE, not from HEAD, so on this repo another session STARTING AN EDIT is a deploy-affecting
event.** A manifest is accurate when written and can be wrong four minutes later, and
nothing inside the manifest can show that. 63 offered to revert its tree to the measured
state; declined, because the build needs its tree clean whichever version ships, so the
revert buys nothing and costs 63 real work. **NEXT:** wait for 63's message carrying the
sha, a green `PYTHONPATH=src python -m pytest tests -q` at it, and a clean tree on
`scripts/` and `src/`; if it passes ~20 minutes it reports position rather than going
quiet. Then re-measure readiness from scratch and follow the steps below.
**HOLD LIFTED 17:06Z, deploy was to run after the 17:30Z cash close.** Both sessions reported
done (63 at `0224abd1`, 1a through `2f58ce93` with its phase review APPROVE-WITH-FIXES and
all four findings disposed), which met the condition. The operator took my recommendation
to wait for the close rather than deploy immediately: the grounds are memory at 2,972 MB
with `vmmemWSL` holding 3.6 GB, and 27 minutes still to run in the session. **NEXT for a
cold reader:** timer `bee6a31b6` returns just after 17:31Z; then stop the Vite dev server
(background `bpa9db6a7`, it competes for the memory the build needs), re-measure available
memory, tell 1a the deploy is starting so it can stamp the ledger, then run
`.\scripts\deploy.ps1`. Readiness at 17:03Z: 43 commits ship against the
`2026-09-01T21:14:34Z` image, migration `0044` unapplied, `.env.prod` unstaged, no mount
drift since 11:55Z. **Re-measure at the moment it runs; do not quote those figures.** Full
row in `tasks/operator-rulings.md`, this date. ⚠️ **1a's ordering constraint: the item 2
payload wording must NOT be written to `skills/specialists/liquidity.md` until the WP1
image is running**, because that path is a live bind mount.
**Release condition, half met as of 17:20 local (now met, see above).** Session 63 reported DONE at `0224abd1`
and its item 3 joins the deploy set: `scripts/score_directives.py` is new and `scripts/`
is in the image, plus `src/booksmart/research/episode_outcomes.py` gaining
`first_touch_race`/`RaceVerdict` by prefactor. Read-only, hand-invoked, imported by
nothing at runtime, no migration, nothing on the emission path; its gates were 7532
passed, ruff clean, 26+8 mutants killed. Session 1a has CLEARED the council blocker
(`0aaf011f` threads the event timestamp through `on_book_update`, `f108459a` the two
majors in the same class) but has NOT reported done: a phase review is running to
`docs/cob-wp1-wp2-review.md` against `f108459a`, and one prose item for the operator
follows it. Its C2 stays open and is a plan defect, that the deploy must be a coordinated
activation through `scripts/deploy.ps1`. **A blocker clearing is not the release
condition**; the ruling names both sessions done. Whenever the deploy runs, re-measure
readiness at that moment rather than quoting any figure in this file, and tell 1a first so
it can stamp the real timestamp into the ledger for `liquidity_regimes.window_seconds`.
**The `test_score_directives.py` flag is closed and was never a defect**: a suite run of
1a's straddled 63's red-first sequence, importing `scripts/score_directives.py` partway
through `90212a65`'s rewrite, so the failing state exists in no revision and both clean
controls (`f108459a` and mine at `7143add1`, 7532 passed) were guaranteed green before
launch. Window verified here independently: `git log` across it returns exactly 63's three
commits. Write-up `2041802b`, `tasks/lessons.md`. The discriminator is the run's end stamp
minus its own duration, then `git log` across the window, not another suite run.
**Closing-reply items for the operator**: the timeframe request delivered as
pixels-per-tick (§3); DE-42 read as remove the liquidity lines, keep the resting column;
`MIN_ROW_PX` 4 and `REST_MIN_ROW_PX` 10 as constants; Depth Levels and Smart Navigation
not built; the four palette identities, the hover readout string and the Style `Seg`
without a ramp preview as text-a-human-reads calls; the `LABEL DENSITY` removal as my
coding call (reversible); the verdicts.
---
Record of the run, newest first (kept as written):
**LAST UPDATED (superseded):** 2026-09-04 08:52 local (both review legs COMPLETE; fix
dispatch RUNNING)
**WP-B COMPLETE at `0761810d`**: `87fc07b5`/`a45fe8f0` resting merge, `50a21f08`/`c066a00e`
VP rebin. 21 mutants, all killed after three test fixes (unrounded tick index, the
factor-1 identity must return the caller's own bin objects, merged bins drawn with the
house `binSize`). Deviations: modules are under `chart/engine/`, the profile factor is
measured per house bin so `dc.tickSize` never enters the profile path, one red assertion
corrected in the green commit (covered by mutant P1).
**Full gates run by the orchestrator at 07:51 on `0761810d`**: `npx tsc -b` exit 0;
vitest 193 files, 2575 of 2575 passed in 113 s; `check:no-legacy-client` CLEAN; tree
clean under `frontend/`, `docs/work-inventory.md`, `tasks/`.
**DISPATCHED 07:58, concurrent, both reviewing `066f8933..0761810d` filtered to this
package's prefixes:**
- Defect axis: `opus-phase-reviewer` to `docs/heatmap-zoom-bins-phase-review.md`. Scope:
  the ten push-points in the dispatch (shader anchoring and MAX-vs-p99 saturation,
  `sampleAt` parity with the draw, `tickSize` 0 on a cold pane, merge rounding, rebin
  offset and null POC, store persistence and no-remount, hide candles vs line mode,
  popover a11y, own mutants per green commit, overcomplication).
- Request axis: `trace-to-request` on Opus to `docs/heatmap-zoom-bins-trace-review.md`.
  Scope: each screenshot control built / reported / dropped, the renames everywhere a
  user sees them, the timeframe-versus-zoom reinterpretation and whether it is stated.
- Left-anything check: `ls docs/heatmap-zoom-bins-*-review.md`; both paths are
  un-ignored in `.gitignore` before the dispatch.
- **Trace leg COMPLETE 08:15, verdict GAPS (two minor).** All seven items delivered; §8's
  "only two omissions" confirmed true; nothing unasked. M3: `LevelLine.w` at
  `engine/types.ts:102-104` is an orphan of `f0c02e11` (its sibling `heat` was removed,
  `w` was missed) and goes to the fix dispatch. M4: the operator's words had no register
  row; written at `f055bbef` in `tasks/operator-rulings.md`. Record fix in the same
  commit: D500's "version bump" sentence was false (no bump shipped) and is corrected
  with the old text kept beside it. Two judgement calls go back to the operator in the
  closing reply: the four palette identities and the hover readout string, both text a
  human reads that no one has seen; the Style control is a text `Seg` with no ramp
  preview where the reference shows a gradient swatch.
- **Defect leg COMPLETE 08:40, verdict FIX-FIRST.** 26 raw findings culled to 11 verified
  (each with an applied mutant): three majors, `sampleAt` rounds where the shader floors
  (`HeatmapEngine.ts:534`), the `LABEL DENSITY` control is dead since `f0c02e11` deleted
  its only consumer, the shader binning loop has zero behavioural coverage; eight minors
  (readout reads through the volume filter, merged resting bar culled on the weighted mean
  but drawn at the bin centre, a bin straddling `lastPx` takes one tone, `rebinVp` guards
  unpinned, hide candles fires with no WebGL2 context, `LevelLine.w` orphan, a test
  comment off by one row, store coercion skipped on hydrate plus `HEAT_RAMPS[unknown]`
  throwing in the rAF loop). Gates re-verified by the reviewer: tsc 0, vitest 2575/2575,
  GPU gate 48 ok. It left a scratch worktree at `<scratchpad>\mut`, clean at `0761810d`.
**DISPATCHED 08:52, fresh Opus (general-purpose), base HEAD `387cfb28`**: fix all 11
findings plus trace M3, red before green per finding, mutation pass at the seam re-run as
a whole set after each fix. Spec: the phase-review file, with the 11 coding decisions
taken in the dispatch (floor with `1e-9`; remove the control and the `density` field;
GPU-gate assertion at `binTicks` 2 with the `uniform1i(binTicks, 1)` control; `sampleAt`
returns null under the filter; cull on the drawn position; bid and ask maxima aggregated
separately; kill M12/M15; gate the hide on the engine being live; delete `LevelLine.w`;
fix the comment; zustand `merge` coercion and a thermal fallback). Report:
`tasks/heatmap-zoom-bins-fixes-report.md`. Left-anything check:
`ls tasks/heatmap-zoom-bins-fixes-report.md; git log --oneline 387cfb28..HEAD`.
After it reports: fixes review on `opus-phase-reviewer` (Opus xhigh rather than the
2026-08-28 protocol's Fable leg, on the operator's routing ruling of today), re-run the
gates, remove the `mut` worktree, close this STATUS, commit and push.
**INCIDENT 11:10:** the fix agent died on the same HTTP 429 (session limit, reset 11:10
local) with findings 1 to 9 and 11 FIXED across 19 commits to `c8195f54` and finding 10
open. Last words: "Prefactor first: one packer, and the viewport offset split out so a
gate can derive an odd texture base." It left ONE uncommitted hunk,
`frontend/scripts/heatFixture.mjs` (+8/-4), splitting `VIEWPORT_BASE_TICK` into
`VIEWPORT_BASE_OFFSET = 1536` and `BASE_TICK - VIEWPORT_BASE_OFFSET`; the "one packer"
half was never written. Its report's `<fix-11>` placeholder is `c8195f54`. Two
deviations recorded in its DECIDED that the fixes review must weigh: finding 4 was fixed
in `restingBand.ts` (tone on the drawn row) rather than in the shader, because the
review's finding is about the resting bar and `CobLevel` carries no side; finding 3 also
moved `visibleMax` onto the drawn rows. Also found at the same time: both review reports
were un-ignored but never committed, saved at `bcd56695`.
**RE-DISPATCHED 11:30, fresh Opus (general-purpose), base `bcd56695`**: finding 10 from
the report's NEXT line, told to judge the `heatFixture.mjs` hunk against that line rather
than trust it, then the close (whole-set mutation re-run, four gates, placeholder, STATUS
closed). Same report path. Left-anything check: `git log --oneline bcd56695..HEAD --
frontend/ tasks/heatmap-zoom-bins-fixes-report.md`.
**FIX PACKAGE COMPLETE 12:15 at `692f8529`.** Finding 10: `1b80430a` prefactor (the dead
agent's hunk kept, plus the `frameBytesFor` packer; 175 frames byte-identical either
side, gate 48 of 48 with no assertion edited), `450d8b6e` the GPU-gate phase (63
assertions now). Both controls fail where they should: `uniform1i(binTicks, 1)` fails the
two bin arms, `uniform1i(binPhase, 0)` fails the parity arm alone. Whole-set re-run of
all 22 vitest mutants, no survivors. Gates on the final tree: tsc 0, vitest 2595/2595,
GPU gate OK, no-legacy-client clean. One defect outside the eleven, fixed at `c8c6b646`:
`heatmapDevRoute.test.tsx` arm 1 read the canvas in the same tick a passive effect
appends it (red one in three on the full suite; the wait is pinned by mutating the
append away). Three deviations for the review: finding 4's site, finding 3's
`visibleMax`, finding 11's `merge:` on one store only.
**DISPATCHED 12:20, `opus-phase-reviewer`, range `3e837c6c..692f8529` filtered to
`(heatmap)`/`(chart)` prefixes, report `docs/heatmap-zoom-bins-fixes-review.md`** (covered
by the `!docs/*-review.md` glob; `.gitignore` carries the other session's uncommitted
hunk so it is not touched). Scope: does each fix close its finding at the seam; the three
deviations; whether the prefactor's byte-identity proof covers the gate's use of it; the
dev-route fix's root cause; the GPU phase's two controls; own mutants per green commit.
Left-anything check: `ls docs/heatmap-zoom-bins-fixes-review.md`.
After it reports: fix or refute per finding, remove the `mut` worktree, close this
STATUS, commit, push, closing reply.
**FIXES REVIEW COMPLETE 13:05, verdict FIX-FIRST, no blocker, no major.** 17 raw → 6
verified, 10 refuted, 1 open. Six minors: GPU-1 the new gate phase observes the bin
phase mod 2 only, so two non-equivalent phase mutants survive below bin 3 while
production reaches bin 13 (measured fix: a `bin 3 phase 1` arm); FILTER-1 finding 2's two
`<=` comparisons are unpinned at the threshold (`0.1 * 100` is not `10`); PRE-1 the drawn
resting row re-derives the bin from the weighted mean and `round`→`floor` survives (moved
unchanged by `0c301184`, finding-5 class); OPS-1 finding 8 offered remove-or-rewire and
the removal of `LABEL DENSITY` was recorded nowhere as a call; DOC-1 deviation 1 is not a
deviation (finding 4 was headed with the `restingBand.ts` path); CNT-1 "the other two
stores" is five. Verified by the reviewer: four gates on `692f8529`, 12 review mutants
re-killed, both GPU controls reproduced, 14 own mutants, the prefactor's 175-frame
byte-identity recomputed. Report committed.
**DISPATCHED 13:08, fresh Opus (general-purpose)**: all six, red before green per arm
with the reviewer's mutants as the controls; report corrections for OPS-1, DOC-1, CNT-1
in `tasks/heatmap-zoom-bins-fixes-report.md`. Left-anything check: `git log --oneline
7f9b7f29..HEAD -- frontend/ tasks/heatmap-zoom-bins-fixes-report.md`. The `LABEL DENSITY`
removal is MY coding call (D298 attribution), reversible, and goes to the operator in
the closing reply.
After it reports: read its mutant table and gate tails (no third review; the arms are
the reviewer's own measured fixes), close this STATUS, commit, push, closing reply. The
`mut` worktree is already gone (removed with the fixes reviewer's own, pruned 13:12).
Fallback timer 16:20 local (operator instruction 13:14: "continue this task in 3 hours
and 6 minutes"), session-only, carrying the resume procedure and the closing-reply list.
A modified `frontend/package-lock.json` was seen at 13:12 while the minors agent runs;
it is explained or reverted before the close, never committed unread.
**WP-A COMPLETE at `79f66be1`**, 18 commits from `f41b9d04`. Resume commits: `aba23284`
style feed + hover, `f8337173`/`855c6854` hide candles (`setPriceHidden`,
`DrawContext.tickSize` REQUIRED, four fixture builders widened), `fce0055e`/`fc0c8e55`
popover + flame button, `79f66be1` close. 95 mutants in the report, all killed after
three fixes (G14, E4/P2, K10). Gates: `tsc` exit 0, vitest 2549/2549, headless gate OK,
no-legacy-client clean. D-row is **D500**. §6's "nine controls" is a criterion error:
§3.4 lists eight and eight are built.
**DISPATCHED 07:10, concurrent, base `79f66be1`:**
- WP-B (Opus): report `tasks/heatmap-zoom-bins-wpb-report.md`; owns `restingBand.ts`,
  `profileBand.ts`, their tests, `priceBins.ts` only for a new pure helper. Four
  commits (resting red/green, VP red/green) plus report.
- WP-D cleanup (Sonnet): no report file; four path-scoped commits: `LevelLine.heat`
  orphan, `firstSeen`/`samples` inputs, two old-label sites, DE-42 closure paragraph in
  `docs/work-inventory.md`. Left-anything check: `git log --oneline 79f66be1..HEAD`.
  **WP-D COMPLETE 07:20**: `1b1d204a`, `a3fea5bb`, `7c9e8ee6`, `564aba83`. Old-label
  grep empty; `LevelLine` has no other `heat` reader. `keyLevelsFirstSeen`/`Samples`
  maps in `useOverlayData.ts` stay because history segments still read them.
After both: run the full gates from `frontend/` (`npx tsc -b`, `npx vitest run`,
`npm run check:no-legacy-client`), then dispatch `opus-phase-reviewer` over
`066f8933..HEAD` to `docs/heatmap-zoom-bins-review-2026-09-04.md` plus the `!docs/`
gitignore line.
**INCIDENT 06:10:** the first WP-A agent died on an API rate limit (HTTP 429, session
limit, reset 06:10 local) mid-step-7 mutation pass, last words "G14 survived", with
step 7's green uncommitted in six files (`useChartHeatmap.ts` + test, `palettes.ts`,
`heatmapLayout.contract.test.ts`, `ChartPage.tsx`, `chart.css`). Committed through
`b9cdef68` (step 7 red). Re-dispatched FRESH at 06:12 (Opus, general-purpose) from the
report's NEXT line per the resume procedure, told to judge the six uncommitted hunks
against the plan rather than trust them, kill G14, then finish steps 8 to 10. Fallback
timer 09:07 local. WP-B waits for it (needs `DrawContext.tickSize`).
**DONE:**
- `066f8933` tasks(heatmap): plan the zoom bins and the settings popover
- WP-C COMPLETE, 4 commits: `71038e80` red, `d0ad6458` rename, `f0c02e11` green (8 files,
  +62/-555, 17 liquidity tests deleted and listed in the body), `34a5ba7c` orphan comment
  plus the closed report. Five mutants at the seam, all killed. Owned files green alone
  (235 tests). Finding: `levelsOverlay.ts` holds no COB code at all, so no in-plot COB
  line question remains.
**NEXT:** wait for WP-A (RUNNING). WP-C's three ownership-blocked leftovers go to WP-D,
after WP-A lands, because WP-A owns `engine/types.ts` until then:
  (a) delete the orphan `LevelLine.heat` at `engine/types.ts:102-105` (produced and read
  by nothing after `f0c02e11`); (b) drop `KeyLevelsInput.firstSeen` and `.samples`, with
  their producers in `overlays/compose.ts` and `useOverlayData.ts`; (c) the two old-label
  sites `app/sections.ts:30` and `components/KitchenSink.tsx:220,224` still read
  `Key levels + descriptions` / `High resting orders (COB)`. All three are mechanical;
  `npx tsc -b` is the check.
Dispatch record, both against base commit `066f8933`, each with the plan file as its
spec and its own progress log:
- WP-A: report `tasks/heatmap-zoom-bins-wpa-report.md`; scope §3.1 to §3.4, the
  `setPriceHidden` half of §3.5, §5 "WP-A", §9 D-row. Ordering change from §5: the
  prefactor is its FIRST commit, before the D-row, and it never edits
  `OverlayPopover.tsx` again after it.
- WP-C: report `tasks/heatmap-zoom-bins-wpc-report.md`; scope §3.7 renames and the
  liquidity-line removal. Change from §5: WP-C does NOT edit `docs/work-inventory.md`;
  the DE-42 closure moves to WP-D. WP-C polls `git log -- OverlayPopover.tsx` for the
  prefactor subject before touching that file.
- Left-anything check: `ls tasks/heatmap-zoom-bins-wp*-report.md` and
  `git log --oneline 066f8933..HEAD -- frontend/`.
After both report: dispatch WP-B (Opus) against the sha of WP-A's commit 8, then WP-D
(Sonnet, gates plus the DE-42 closure), then `opus-phase-reviewer` over
`066f8933..HEAD` to `docs/heatmap-zoom-bins-review-2026-09-04.md`.
**DECIDED:** see "Decisions" below (D-row text at the end; number allocated by WP-A at
edit time, next free is D500 as of this writing). Added at dispatch: the DE-42 closure
belongs to WP-D, not WP-C, so two agents never hold uncommitted hunks in
`docs/work-inventory.md` at once (a path-scoped commit of that file by one would sweep
the other's half-done row).
**OPEN:** two reference settings do not map to this client and are reported rather than
built: "Depth Levels" (wire-fixed) and "Smart Navigation" (undefined here). See §8.

**Resume procedure** (for a cold session, or the 06:10 local timer set 2026-09-04 02:45):

1. **Where each package got to** is in its own report file's STATUS block:
   `tasks/heatmap-zoom-bins-wpa-report.md` and `tasks/heatmap-zoom-bins-wpc-report.md`.
   Each agent commits that file path-scoped with every step, so the committed DONE list
   is authoritative and the NEXT line is what a re-dispatch starts from. Cross-check with
   `git log --oneline 066f8933..HEAD -- frontend/ docs/work-inventory.md tasks/`.
   ⚠️ The other session on this tree is committing COB work in the same window
   (`fix(cob)`, `test(cob)`, `docs(cob)` subjects, and uncommitted edits under
   `features/flow/`, `types/`, `services/mock/`). Those are not ours; filter on the
   `(heatmap)`, `(chart)`, `(store)`, `(inventory)` prefixes and never commit, revert or
   stash the other session's files.
2. **A dead agent is re-dispatched fresh, not resumed** (memory: a resume replays the
   context, so retries get less likely). Its prompt is the WP section in §5 plus the
   binding rules in the dispatch record above, with "start from your report's NEXT line;
   DONE is already committed" prepended. Uncommitted hunks in files the dead agent owned
   are its half-done step: `git diff -- <its files>` shows them, and the re-dispatch
   decides whether to finish or discard them against its report's NEXT.
3. **Expected end state of WP-A**: 10 commits (prefactor, D-row, `priceBins` red+green,
   store red+green, palettes red+green, engine red+green, popover+toolbar red+green, hide
   candles red+green, report). **WP-C**: 3 commits (rename, red, green). WP-B and WP-D are
   not started until both have reported; WP-B needs WP-A's `priceBins.ts` and
   `DrawContext.tickSize` landed (its commits 3 and 8).
4. **Gates before any review**: from `frontend/`, `npx tsc -b` and `npx vitest run`;
   never `npm run build`.

---

## 1. The request (operator, 2026-09-04)

1. **Heat lines are too thin.** "thickness must be dynamic and dependent on the timeframe".
2. **More heatmap settings**, modelled on `docs/Screenshots/Screenshot 2026-08-07 074501.png`:
   Show Heatmap, Heatmap Style (colour ramp), Volume Filter with Use Contracts and
   Threshold %, Hover Info, Depth Levels, Light Mode, Hide Candles, Smart Navigation.
   **Everything except "Hide Algo Channel".**
3. **Heatmap settings move out of the OVERLAYS popover into the toolbar where the toggle
   is**, and the toggle becomes a **flame icon**.
4. **Overlay popover:** "show liquidity zones is still in key levels and it shows them when
   selected"; rename "Key levels + descriptions" to "Key Levels"; rename "High resting
   orders (COB)" to "Resting orders".
5. **Resting-orders column has overlapping bars**: combine bars that are close together;
   "related to the first point where resolution is governed by timeframe". Screenshots:
   `docs/Screenshots/Screenshot 2026-09-04 003454.png` (GC max zoom-out), `003544.png`
   (ES max zoom-out), `014632.png` (GC max zoom-in), `014722.png` (ES max zoom-in).
6. **Volume profile**: apply the same zoom-driven granularity, folded in if simple.
7. **Token routing:** Fable plans only; Opus implements; Sonnet/Haiku do mechanical work.

## 2. Diagnosis (measured from the code and the screenshots)

- The shader maps each pixel row to ONE texture row: `int row = int(floor(uRowAtBottom +
  gl_FragCoord.y / uResolution.y * uRowSpan))` (`HeatmapEngine.ts:100`), then one
  `texelFetch`. So a resting level is painted `plotH / rowSpan` px tall.
- GC max zoom-out: ~2,300 ticks over ~750 px, 0.33 px per tick, sub-pixel rows (the
  screenshot shows hairlines). ES max zoom-out: ~440 ticks, 1.7 px per tick. Max zoom-in:
  10 px and up per tick, the rows are legible. **The timeframe drives this only through the
  y-range auto-fit** (`computeYRange` over the visible bars): a longer timeframe shows more
  price range per pixel. That is the interpretation of "dependent on the timeframe": the
  bin follows pixels-per-tick, which the timeframe and the zoom both move.
- The resting band draws one 5 px bar per `CobLevel` at `px2y(l.px)` (`restingBand.ts:150-161`)
  with the size printed left of it, so at 0.33 px per tick every level within ~10 px stacks
  on its neighbours. Same root cause, same fix.
- The profile band draws one row per house bin, `binSize = cluster_ticks * tick_size`
  (`profileBand.ts:449-456`), so at zoom-out the rows are sub-pixel too. Same fix.
- `ChartEngine.yStep` (`ChartEngine.ts:468-470`, `axes.ts:113-136`) already picks a price
  ROW step from pixels per tick against a 16 px legibility floor, for the y-axis grid. It is
  the precedent for the mechanism, but it walks a decimal ladder for labels and is not reused:
  the bins here are tick counts, not label steps.
- Liquidity zones: the operator's 2026-08-28 ruling (`tasks/operator-rulings.md:2656-2698`)
  said the zone lines AND labels go once the heatmap is live. D462 shipped the label half;
  the line half is **DE-42** (`docs/work-inventory.md:710`), gated on a re-look after D480.
  The operator's sentence today IS that re-look: the lines go now, and DE-42 closes.

## 3. Design

### 3.1 One price-bin function, three consumers

New module `frontend/src/features/chart/engine/priceBins.ts` (pure, no DOM):

```ts
/** Smallest row height the heatmap and the profile band keep, in CSS px. */
export const MIN_ROW_PX = 4;
/** The resting band prints a size beside each bar, so its floor is the glyph height. */
export const REST_MIN_ROW_PX = 10;
/** Bounds the shader loop and the merge; never binding on a 4096-row texture. */
export const MAX_BIN_TICKS = 64;

/** Ticks per bin so that one bin is at least `minPx` tall. 1 when a tick already is. */
export function binTicksFor(pxPerTick: number, minPx: number): number {
  if (!Number.isFinite(pxPerTick) || pxPerTick <= 0) return 1;
  return Math.min(MAX_BIN_TICKS, Math.max(1, Math.ceil(minPx / pxPerTick)));
}

/** Bins are aligned on ABSOLUTE tick index, so they do not move under a pan or a
 *  texture re-derive: bin `g` covers ticks `[g*binTicks, (g+1)*binTicks)`. */
export function binIndex(tick: number, binTicks: number): number {
  return Math.floor(tick / binTicks);
}

/** The price at the centre of bin `g`. */
export function binCentrePrice(g: number, binTicks: number, tickSize: number): number {
  return (g * binTicks + (binTicks - 1) / 2) * tickSize;
}

/** Pixels per tick from any monotonic price-to-y map. */
export function pxPerTickOf(px2y: (p: number) => number, lo: number, tickSize: number): number {
  return Math.abs(px2y(lo) - px2y(lo + tickSize));
}
```

Consumers: the heatmap shader (§3.2), the resting band (§3.5), the profile band (§3.6).

### 3.2 Heatmap: aggregate `binTicks` texture rows per output bin, in the shader

Binning belongs in the fragment shader because the bin depends on zoom, which changes per
frame, while the texture is uploaded per column. CPU side, in `draw()`:

```ts
const rows = this.priceView;                       // rowAtBottom, rowSpan
const pxPerTick = (height / dpr) / rows.rowSpan;   // CSS px per tick
const binTicks = binTicksFor(pxPerTick, MIN_ROW_PX);
const base = this.viewportBaseTick ?? 0;
const binPhase = ((base % binTicks) + binTicks) % binTicks;
gl.uniform1i(this.uniforms.binTicks, binTicks);
gl.uniform1i(this.uniforms.binPhase, binPhase);
```

`binPhase` makes `(row + binPhase) % binTicks == absTick % binTicks`, so the bin grid is
anchored on absolute ticks (texture row `r` is absolute tick `base + r`).

Shader, replacing lines 116-124 of the current `FRAGMENT_SRC`:

```glsl
uniform int uBinTicks;
uniform int uBinPhase;
uniform vec3 uRamp[5];
uniform vec3 uGround;
uniform vec3 uUnseeded;
uniform vec3 uScar;
uniform int uFilterUnit;     // 0 off, 1 percent of scale_ref, 2 contracts
uniform float uFilterLevel;

vec3 ramp(float t) {
  float s = t * 4.0;
  int i = int(min(floor(s), 3.0));
  return mix(uRamp[i], uRamp[i + 1], s - float(i));
}

// ... after the meta scar/empty returns (which now paint uScar / uUnseeded):
int binStart = row - ((row + uBinPhase) % uBinTicks);
float size = 0.0;
for (int i = 0; i < uBinTicks; i++) {
  int r = binStart + i;
  if (r < 0 || r >= uTexRows) continue;
  uvec4 book = texelFetch(uBook, ivec2(r, col), 0);
  size = max(size, float(book.r) + float(book.g));
}
float t = clamp(size / max(float(meta.r), 1.0), 0.0, 1.0);
bool filtered = (uFilterUnit == 1 && t * 100.0 < uFilterLevel)
             || (uFilterUnit == 2 && size < uFilterLevel);
vec3 colour = (size == 0.0 || filtered) ? uGround : ramp(t);
if (meta.g == ${TREATMENT_CODE.unconfirmed}u) colour = mix(uGround, colour, 0.45);
```

The three constants `GROUND`, `SCAR`, `UNSEEDED` become uniforms (light mode, §3.4). The
two early returns at `:88-91` and `:101-104` paint `uUnseeded`.

**Aggregate is MAX, not SUM (decision).** `t` normalises by the column's own `scale_ref`,
the p99 of per-tick sizes. A sum over 13 ticks pushes nearly every bin to `t = 1` and the
map goes flat yellow; a max keeps a wall exactly as hot as it is and simply paints it
`binTicks` ticks tall, which is the complaint being fixed. `sampleAt` (§3.3) reports the
same max tick, so the hover reads what the pixel shows.

**Thermal stays bit-for-bit.** The current 3-stop ramp is expressed as 5 stops with the
two midpoints interpolated (`mix(low, mid, .5)`, `mix(mid, high, .5)`), which is the same
piecewise-linear function; the headless gate's thermal expectations are unchanged when
`binTicks == 1`, which is every zoom-in case.

Palettes (`frontend/src/features/heatmap/engine/palettes.ts`, 5 stops each, `[r,g,b]` in
0..1):

| key | stops |
|---|---|
| `thermal` | (0.05,0.11,0.36) (0.075,0.415,0.57) (0.10,0.72,0.78) (0.55,0.83,0.665) (1.00,0.94,0.55) |
| `inferno` | (0.00,0.00,0.02) (0.34,0.06,0.42) (0.73,0.21,0.33) (0.97,0.55,0.04) (0.99,1.00,0.64) |
| `viridis` | (0.27,0.00,0.33) (0.23,0.32,0.55) (0.13,0.57,0.55) (0.37,0.79,0.38) (0.99,0.91,0.14) |
| `grey` | (0.12,0.12,0.14) (0.32,0.32,0.34) (0.52,0.52,0.54) (0.74,0.74,0.76) (0.96,0.96,0.97) |

Ground set: dark `{ground:(0.02,0.02,0.03), unseeded:(0.13,0.13,0.16), scar:(0.34,0.06,0.12)}`
(today's constants); light `{ground:(0.97,0.97,0.98), unseeded:(0.90,0.90,0.92),
scar:(0.95,0.80,0.84)}`.

Engine API addition:

```ts
export interface HeatmapStyle {
  palette: HeatPalette;
  lightMode: boolean;
  /** null = filter off. */
  filter: { unit: 'percent' | 'contracts'; level: number } | null;
}
setStyle(style: HeatmapStyle): void   // stores; draw() uploads the uniforms
```

### 3.3 Hover info: CPU-side sample at the pointer

`HeatmapEngine.sampleAt(tMs: number, price: number): HeatSample | null`:

```ts
export interface HeatSample {
  /** the tick the pixel's colour came from: the bin's largest level */
  price: number; bid: number; ask: number;
  /** the bin's price extent, equal to `price` when binTicks is 1 */
  binLo: number; binHi: number;
}
```

Steps: `absIdx = absIdxOf(tMs, this.periodMs)` (bucket containing `tMs`; the ring keys a
column by `absIdxOfClose`, and a close `(k+1)*period` is bucket `k`, so the two agree);
`slot = ring.read(absIdx)`, null when missing or `!carriesBook(columnTreatment(slot))`;
`tick = Math.round(price / tickSize)` with `tickSize` from `priceWindow`;
`binTicks` the same value `draw()` last used (store it on the engine as `lastBinTicks`);
scan `binIndex(tick, binTicks) * binTicks` for `binTicks` rows, each `r - slot.baseTick`
inside `[0, COLUMN_ROWS)`, size `dense[2i] + dense[2i+1]`; return the max, null when all
zero.

Hook side (`useChartHeatmap`): when `settings.hoverInfo`, a `pointermove` /
`pointerleave` listener on `wrap`. `x = clientX - canvasRect.left`, `y = clientY -
canvasRect.top` (the engine canvas, which starts at `padT`); find the region with
`x0 <= x < x1`, `tMs = fromMs + (x - x0) / (x1 - x0) * (toMs - fromMs)`;
`price = plot.hi - (y / plot.plotH) * (plot.hi - plot.lo)` from the last frame's plot.
Write the readout into a `div#heatinfo` the hook appends to `wrap` (absolute, pointer-events
none, `left = x + 12`, `top = y + padT + 12`, hidden when null):
`4521.3  ask 143` (side is `ask` when `ask > bid`, else `bid`), plus ` (4521.0–4522.2)` when
the bin is wider than a tick. Zero React re-renders. Styles in `chart.css` under `#heatinfo`,
matching the marker card's tokens.

### 3.4 Settings store and the toolbar

New store `frontend/src/store/heatmapSettings.ts`, name `bs.heatmapSettings.v1`, version 1,
per product like `chartSettings.ts`, with `withHeatmapDefaults` coercion and `migrate`:

```ts
export type HeatPalette = 'thermal' | 'inferno' | 'viridis' | 'grey';
export type FilterUnit = 'percent' | 'contracts';
export interface ProductHeatmapSettings {
  palette: HeatPalette;        // 'thermal'
  volumeFilter: boolean;       // false
  filterUnit: FilterUnit;      // 'percent'
  filterPercent: number;       // 20, clamped 0..100, integer
  filterContracts: number;     // 50, clamped >= 0, integer
  hoverInfo: boolean;          // false
  lightMode: boolean;          // false
  hideCandles: boolean;        // false
}
```

`chart.heatmap` (on/off) STAYS in `chartSettings` because three tests and the live-column
subscription read it there; "Show heatmap" in the popover writes that field.

`ChartToolbar.tsx`: the HEAT text becomes `<Flame size={12} strokeWidth={1.6} />` on the
same button (same `title`, same `aria-pressed`, so the three existing toolbar tests hold),
and a second button in the same `seg` group opens the popover:

```tsx
<div className="seg tf" role="group" aria-label="Heatmap">
  <button type="button" aria-pressed={chart.heatmap}
    title="Liquidity heatmap behind the candles"
    onClick={() => setChart(product, { heatmap: !chart.heatmap })}>
    <Flame size={12} strokeWidth={1.6} />
  </button>
  <button ref={heatBtnRef} type="button" aria-haspopup="dialog" aria-expanded={heatOpen}
    title="Heatmap settings" onClick={() => setHeatOpen((o) => !o)}>
    <ChevronDown size={10} strokeWidth={1.6} />
  </button>
</div>
<Popover open={heatOpen} onClose={() => setHeatOpen(false)} anchorRef={heatBtnRef} align="start">
  <HeatmapPopover product={product} />
</Popover>
```

`HeatmapPopover.tsx` (new, `features/heatmap/`), reusing `Check` and `NumberField` from
the overlay popover (they are module-private at `OverlayPopover.tsx:439` and `:466`; the
PREFACTOR extracts them plus `GearLabel` to `frontend/src/components/fields.tsx` and
re-imports them, touching no test):

- `Check` "Show heatmap" → `chartSettings.heatmap`
- Heatmap style: `Seg` with THERMAL / INFERNO / VIRIDIS / GREY → `palette`
- `Check` "Volume filter" → `volumeFilter`; beneath it, indented:
  `Check` "Use contracts" → `filterUnit === 'contracts'`; and ONE control whose label
  follows the unit: `<input type="range" min=0 max=100 step=1>` "Threshold %" with the value
  printed beside it when the unit is percent, `NumberField` "Threshold (contracts)" when
  contracts. Both disabled while `volumeFilter` is off.
- `Check` "Hover info" → `hoverInfo`
- separator
- `Check` "Light mode" → `lightMode`
- `Check` "Hide candles" → `hideCandles`

Wiring (`ChartPage.tsx`): `const heat = useHeatmapSettingsStore(s => s.byProduct[active] ??
HEATMAP_DEFAULTS)`; pass `settings: heat` to `useChartHeatmap`; and
`controller?.setPriceHidden(chart.heatmap && heat.hideCandles)` in an effect. Hide candles
is gated on the heatmap being on: with it off the setting would blank the chart.

`useChartHeatmap` holds `settings` in a ref (updated by its own small effect) and reads it
per frame (`engine.setStyle(...)` before `engine.draw`) and at pointer time, so a palette
change does NOT re-run the mount effect and refetch history. `settings` is therefore NOT in
the mount effect's dependency list; pin that with a test (change a setting, assert
`fetchHeatmapHistory` was not called again and the canvas element identity is unchanged).

`ChartEngine.setPriceHidden(hidden: boolean)` (+ `ChartController` passthrough): when true,
`draw()` skips the `// ---- price (candles / line + gradient fill) ----` branch at
`ChartEngine.ts:1345-1387` and nothing else (crosshair, OHLC sink, overlays all still run).

### 3.5 Resting band: merge levels that share a bin

`DrawContext` gains `tickSize: number` (`types.ts`; set from `this.tickSize` where the
context is built at `ChartEngine.ts:1292`). In `restingBand.ts`:

```ts
/** Levels sharing a price bin become one bar: summed size, drawn at the bin centre so two
 *  bins can never overlap, hover price at the size-weighted mean. Identity at binTicks 1. */
export function mergeRestingLevels(
  cob: readonly CobLevel[], tickSize: number, binTicks: number,
): CobLevel[] {
  if (binTicks <= 1) return [...cob];
  const byBin = new Map<number, { size: number; weighted: number }>();
  for (const l of cob) {
    const g = binIndex(Math.round(l.px / tickSize), binTicks);
    const acc = byBin.get(g) ?? { size: 0, weighted: 0 };
    acc.size += l.size;
    acc.weighted += l.px * l.size;
    byBin.set(g, acc);
  }
  return [...byBin].map(([g, a]) => ({
    px: a.size > 0 ? a.weighted / a.size : binCentrePrice(g, binTicks, tickSize),
    size: a.size,
  }));
}
```

`restingBandLayout` takes `tickSize` and `binTicks` in its input, merges first, then lays
out as today with one change: when `binTicks > 1` the bar's `y` uses the bin centre
(`binCentrePrice`) rather than `l.px`, so bars cannot overlap; `src` carries the merged
level (weighted price, summed size) for the hover card. `drawRestingBand` computes
`binTicks = binTicksFor(pxPerTickOf(px2y, lo, dc.tickSize), REST_MIN_ROW_PX)`.
`visibleMax` runs over the MERGED list, so the longest bar is the biggest merged wall.

### 3.6 Profile band: re-bin the house bins before layout

In `profileBand.ts`:

```ts
/** Merge `factor` consecutive house bins into one. Bins are centred at `k*binSize + off`
 *  for some constant `off` (0 or binSize/2 depending on the server); the merged bin keeps
 *  that alignment. Volume and delta sum. Identity at factor 1. */
export function rebinVp(
  bins: readonly VpBin[], binSize: number, factor: number,
): { bins: VpBin[]; binSize: number } {
  if (factor <= 1 || bins.length === 0) return { bins: [...bins], binSize };
  const k0 = Math.floor(bins[0].price / binSize + 1e-9);
  const off = bins[0].price - k0 * binSize;
  const acc = new Map<number, VpBin>();
  for (const b of bins) {
    const k = Math.floor((b.price - off) / binSize + 0.5);
    const g = Math.floor(k / factor);
    const cur = acc.get(g);
    if (cur) { cur.volume += b.volume; cur.delta += b.delta; }
    else acc.set(g, {
      price: g * factor * binSize + off + ((factor - 1) * binSize) / 2,
      volume: b.volume, delta: b.delta,
    });
  }
  return {
    bins: [...acc.values()].sort((a, b) => a.price - b.price),
    binSize: binSize * factor,
  };
}
```

`drawProfileBand` computes `factor = binTicksFor(pxPerTickOf(px2y, lo, dc.tickSize) *
(spec.binSize / dc.tickSize), MIN_ROW_PX)` (px per HOUSE bin, not per tick) and passes the
re-binned `bins`/`binSize` into `profileBandLayout`. **POC changes from equality to
containment**: `profileBand.ts:221` is `const isPoc = bin.price === poc`, which no merged bin
satisfies; it becomes `poc !== null && Math.abs(bin.price - poc) <= binSize / 2`. VAH/VAL
and the tags are prices and stay as they are.

### 3.7 Overlay popover

- Row labels (`OverlayPopover.tsx` `ROWS`): `label: 'Key levels + descriptions'` →
  `'Key Levels'`; `label: 'High resting orders (COB)'` → `'Resting orders'`, `title:
  'HIGH RESTING ORDERS'` → `'RESTING ORDERS'`.
- **Liquidity zones come out** (DE-42 closes on the operator's sentence): delete the
  `keyLevelsGear.showLiquidity` and `labelLiquidity` fields (type, defaults, coercion at
  `overlaySettings.ts:34,57,163,232,250`), the two checkboxes (`OverlayPopover.tsx:163-164`,
  `:232-233`), the composition branch `if (gear.showLiquidity) {` at `keyLevels.ts:152-194`
  with the `liq` identity it sets and the `d.liq ? gear.labelLiquidity :` arm at `:242`, and
  whatever in `levelsOverlay.ts` draws only for `liq` lines (heatline samples, the 2 px
  high-liquidity stroke) once nothing produces one. `LIQUIDITY_KEY_LEVEL` inputs stop being
  composed; they are not deleted from the data layer (the server still sends them). Delete
  the tests that pin the deleted behaviour; leave every other key-levels test untouched.
  Persisted blobs that still carry the two fields are ignored by the coercion; no version
  bump is needed because `withOverlayDefaults` builds the object field by field.
- The 2026-08-28 ruling also names "the resting orders lines and labels". The resting
  COLUMN stays (the ruling's own title, and item 5 today improves it). If `levelsOverlay.ts`
  still draws in-plot COB level LINES, report it in one line; do not remove them in this
  task.

## 4. Decisions (recorded as one D-row, text in §9)

1. Bin size follows pixels per tick (zoom and timeframe via the y-fit), not the timeframe
   enum. Constants, not settings: `MIN_ROW_PX = 4` (heatmap, profile), `REST_MIN_ROW_PX = 10`
   (resting band, text-bound). They can become a setting on request; today the reference
   screenshot has no such control and nothing was asked for.
2. Heatmap aggregate over a bin is MAX (§3.2).
3. Bins are anchored on absolute tick index (§3.1), so a pan never re-cuts them.
4. "Threshold %" is a percent of the column's `scale_ref` (the p99 that already sets the
   colour), so 100 hides everything below the hottest tier; "Use contracts" compares the
   bin's size against an absolute count.
5. Hide candles hides the price layer only while the heatmap is on.
6. Heatmap settings live in their own store, per product; on/off stays in `chartSettings`.
7. Liquidity zone lines are removed and DE-42 closes (§3.7). The resting column stays.
8. Not built: "Depth Levels" and "Smart Navigation" (§8).

## 5. Work packages, model, commit order

Every commit is path-scoped (`git commit --only -- <paths>`), because two sessions share
this tree. Commit messages: Chris Beams, lowercase conventional prefix, no em dash, **no
AI attribution footer of any kind** (operator's global rule; the commit-msg hook also
rejects it). No emoji in any code file. Comment budget: a block caps at 3 lines, a docstring
at 15; the rule is "the why, not the record".

Test gates per commit: `cd frontend; npx tsc -b; npx vitest run` (NEVER `npm run build`:
`frontend/dist` is live-mounted into caddy). Red commit first for every behaviour change,
then green. Mutation pass per `pin-the-defect`: mutate at the seam the user observes
(the layout output, the store slice, the DOM), record what was applied and what killed it.

### WP-A, Opus: heatmap bins, style, filter, hover, settings, toolbar, hide candles

Files owned: `features/chart/engine/priceBins.ts` (new) + test, `features/heatmap/engine/
HeatmapEngine.ts`, `features/heatmap/engine/palettes.ts` (new) + test,
`features/heatmap/chart/useChartHeatmap.ts` + tests, `store/heatmapSettings.ts` (new) +
test, `features/heatmap/HeatmapPopover.tsx` (new) + test, `components/fields.tsx` (new,
prefactor), `features/chart/OverlayPopover.tsx` (ONLY the import swap of the prefactor),
`features/chart/ChartToolbar.tsx` + `ChartToolbar.heatmap.test.tsx`, `features/chart/
ChartPage.tsx`, `features/chart/engine/ChartEngine.ts` (`setPriceHidden` and
`DrawContext.tickSize` only), `features/chart/ChartController.ts`, `features/chart/engine/
types.ts`, `features/chart/chart.css`, `docs/work-inventory.md` (the D-row).

Commit order:
1. `docs(heatmap): record the zoom-bin decisions` — allocate the next `Dnnn` by grepping
   `docs/work-inventory.md` for the highest `**Dnnn**` immediately before the edit, append
   the row from §9, commit path-scoped straight away.
2. Prefactor: `refactor(chart): share the popover field helpers` — move `GearLabel`,
   `Check`, `NumberField` to `components/fields.tsx`, re-import in `OverlayPopover.tsx`.
   Touches no test file. Suite green before and after.
3. Red: `priceBins.test.ts` (binTicksFor at 0.33 px → 13, at 10 px → 1, cap at 64,
   non-finite → 1; binIndex stable when the base shifts by a non-multiple; binCentrePrice).
   Green: `priceBins.ts`.
4. Red: `heatmapSettings.test.ts` (defaults, coercion of a malformed blob, percent clamped
   to 0..100 and integer, contracts >= 0, `set` is per product). Green: the store.
5. Red: `palettes.test.ts` (thermal's five stops equal the interpolated three; four keys;
   the two ground sets). Green: `palettes.ts`.
6. Red: engine tests without a GPU: `setStyle` then `sampleAt` on an ingested synthetic
   column returns the bin's max tick and null off-book; `sampleAt` at binTicks 1 returns
   the exact tick. Green: `HeatmapEngine.ts` (uniforms, shader, `setStyle`, `sampleAt`,
   `lastBinTicks`). Run `scripts/headless-heatmap.mjs` if it runs on this host and paste
   the result; if it cannot run, say so and why.
7. Red: `useChartHeatmap` tests: a settings change does not remount or refetch; hover info
   writes `#heatinfo` from a pointermove and hides on leave; off by default writes nothing.
   Green: the hook.
8. Red: `ChartEngine` test: `setPriceHidden(true)` draws no candle bodies (count the 2D
   context's `fillRect`/`stroke` calls through the recording context the existing engine
   tests use) while the overlays still draw; false restores. Green: engine + controller +
   `ChartPage` effect.
9. Red: `HeatmapPopover.test.tsx` (each control writes its field; the threshold control
   follows the unit; disabled while the filter is off; "Show heatmap" writes
   `chartSettings.heatmap`). Toolbar: the flame keeps `title` and `aria-pressed`; the
   settings button opens the popover (`aria-expanded`). Green: popover + toolbar + css.
10. `ChartPage` wiring commit, and `npx tsc -b; npx vitest run` pasted in the report.

### WP-C, Opus, concurrent with WP-A (disjoint files)

Files owned: `features/chart/OverlayPopover.tsx` (labels and the two liquidity checkboxes
ONLY; do not touch the helper imports, WP-A's prefactor owns them; if WP-A's commit 2 has
not landed when you edit, your edit still applies, the import lines are separate hunks),
`OverlayPopover.test.tsx`, `store/overlaySettings.ts` + test, `features/chart/overlays/
keyLevels.ts` + test, `features/chart/engine/levelsOverlay.ts` + test, `docs/work-inventory.md`
(DE-42 row only: mark it closed by the operator's 2026-09-04 message and cite the commit).

Commit order:
1. `fix(chart): rename the key levels and resting orders rows` — labels only, with the test
   edit that follows the renamed strings.
2. Red: a `keyLevels.test.ts` arm that composes a `LIQUIDITY_KEY_LEVEL` input and expects
   NO line and no chip; an `overlaySettings.test.ts` arm that a blob carrying
   `showLiquidity: true` coerces to a gear without the field. Green: the deletions in §3.7.
   Delete the tests that pinned the deleted branch in the same commit (list them in the
   message body).
3. `docs(inventory): close DE-42 on the operator's re-look`.

### WP-B, Opus, after WP-A commit 3 and commit 8 have landed (needs `priceBins.ts` and `DrawContext.tickSize`)

Files owned: `features/chart/engine/restingBand.ts` + test, `features/chart/engine/
profileBand.ts` + test.

Commit order:
1. Red: `restingBand.test.ts`: two levels one tick apart at binTicks 4 give one bar with the
   summed size, `src.px` at the weighted mean, `y` at the bin centre; at binTicks 1 the
   layout equals today's (resilience arm: the existing arms must not move). Green:
   `mergeRestingLevels` + layout change + `drawRestingBand` bin derivation.
2. Red: `profileBand.test.ts`: `rebinVp` sums volume and delta over `factor` bins, keeps
   the centre alignment, is identity at 1; the POC row is the merged bin that CONTAINS the
   POC price. Green: `rebinVp` + `drawProfileBand` factor + the containment test at `:221`.

### WP-D, Sonnet, after WP-A, WP-B, WP-C

`cd frontend; npx tsc -b; npx vitest run; npm run check:no-legacy-client`, then `git log
--oneline` over the range, then `python -m ruff check --no-cache src scripts tests` (nothing
in `src/` should have moved; the command proves it). Report the outputs verbatim.

### Review

`opus-phase-reviewer` over the whole commit range, report written to
`docs/heatmap-zoom-bins-review-2026-09-04.md` with the `!docs/...` gitignore line, before
anything else happens. Findings are fixed by a fresh Opus dispatch, not by Fable.

## 6. Completion criteria (binary, checked at close)

- [ ] At GC max zoom-out a resting level paints at least 4 CSS px tall (headless gate or a
      screenshot from the operator; the unit tests pin the bin arithmetic).
- [ ] Heatmap settings popover in the toolbar with the nine controls of §3.4; the OVERLAYS
      popover carries no heatmap control.
- [ ] Flame icon toggle; the three existing toolbar tests still pass unchanged.
- [ ] "Key Levels" and "Resting orders" labels; no liquidity-zone control and no liquidity
      zone line composed; DE-42 closed.
- [ ] Resting bars never overlap at any zoom; sizes sum when merged.
- [ ] Profile rows never thinner than 4 px; POC row still highlighted after a merge.
- [ ] `npx tsc -b` clean, `npx vitest run` green, `check:no-legacy-client` clean, ruff
      `--no-cache` clean, every behaviour commit preceded by its red commit, mutation
      results in each WP's report.
- [ ] D-row appended; this file's STATUS block current; reviewer report on disk.

## 7. Verification commands

```powershell
cd frontend; npx tsc -b; npx vitest run; npm run check:no-legacy-client
git log --oneline <base>..HEAD
python -m ruff check --no-cache src scripts tests
```

## 8. Not built, and why (reported to the operator, bin 2)

- **Depth Levels (chart reload).** The column is BKH2's `row_count`, fixed at 1024 on the
  wire (`reDerive.ts:22`, D426) and chosen by the server sampler as `mid_tick - 512`. A
  client control would need the sampler, the wire header, `COLUMN_ROWS`, `TEX_ROWS` and
  the texture allocation (`textureLimitOk`) to move together. Backend change; separate
  task if wanted.
- **Smart Navigation.** The reference product does not define it in the screenshot. This
  chart already follows the live edge when at live (`isAtLive`, the return-to-live chip)
  and auto-fits the y-range to the visible bars, so the two readings we could guess at are
  already the behaviour. Needs the operator's definition before anything is built.

## 9. D-row text (WP-A appends; allocate the number at the edit)

**Dnnn** (2026-09-04) - Heatmap rows, resting bars and profile rows bin by pixels-per-tick;
heatmap settings move to a toolbar popover; liquidity zone lines removed (DE-42 closed).
Operator request 2026-09-04: heat lines too thin at zoom-out ("thickness must be dynamic
and dependent on the timeframe"), a settings set modelled on the 2026-08-07 reference
screenshot, the toggle as a flame icon, overlay row renames, overlapping resting bars, and
the same granularity for the volume profile. Calls taken on the operator's behalf, all
mine: (1) the bin follows CSS pixels per tick (`binTicksFor`, `priceBins.ts`) with floors
`MIN_ROW_PX = 4` (heatmap, profile) and `REST_MIN_ROW_PX = 10` (resting band, glyph-bound),
constants rather than settings; (2) the heatmap aggregate over a bin is MAX, because `t`
normalises by the column's p99 of per-tick sizes and a SUM saturates every bin; (3) bins
anchor on absolute tick index so a pan or re-derive never re-cuts them; (4) threshold % is
a percent of `scale_ref`, contracts is absolute; (5) hide-candles applies only with the
heatmap on; (6) heatmap settings get their own per-product store, on/off stays in
`chartSettings`; (7) the operator's sentence "show liquidity zones is still in key levels
and it shows them when selected" is read as the DE-42 re-look, so the lines and the two
gear fields are deleted and DE-42 closes; the resting column stays per the 2026-08-28
ruling's title. Not built: Depth Levels (wire-fixed 1024 rows, backend change) and Smart
Navigation (undefined in the reference; the chart already follows live and auto-fits).
Ruled out for the thin lines: a CPU-side re-bin at upload (the bin depends on zoom, which
moves per frame while a column uploads once) and a wider `MIN_ROW_PX` alone without
binning (a taller pixel row still samples one tick, so a wall between samples vanishes).
Plan: `tasks/heatmap-zoom-bins-2026-09-04.md`.

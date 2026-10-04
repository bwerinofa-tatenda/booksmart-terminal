# Chart keeps a whole session of large trades (track A)

```
STATUS: DEPLOYED 2026-10-04T11:36Z and on `main` (`023585cf`). C1 to C6 pass. C7 is half done: the server pages the whole window and the served bundle is the new one; the look at the ES chart ran through the operator's own browser login (`tasks/operator-rulings.md`, 2026-10-04) and passed. COMPLETE
LAST UPDATED: 2026-10-04T14:04:50Z, by the dispatching session
TOOLS: the planner's Bash returned empty on `git rev-parse HEAD` at 2026-10-04T10:44Z, and PowerShell answered. PowerShell is the shell for this task.
DONE:
- The plan (this file), written by `opus-planner` against `56b674d3` and read against the source by the dispatching session; its premises held.
- D623 allocated in `docs/work-inventory.md` (`e893c533`).
- Whole-suite frontend baseline at `3b0c2ca1`: `npx tsc -b` exit 0; `npx vitest run` 201 files and 2,733 tests passed in 130 s.
- Worktree `C:\Users\Tatenda Bwerinofa\Projects\bs-chart-large-trades`, branch `chart-large-trades`, base `e893c533`; `npm ci` done; the three-file baseline there is `Tests  69 passed (69)`, exit 0, and `RING_CAPS.ring` counts 9 and 5.
- Implemented by `sonnet-implementer-high` on branch `chart-large-trades`: red `1e307ef8`, green `1b14d323`. Its report, with the dispatching session's checks: `tasks/chart-large-trades-implementer-report-2026-10-04.md`. C1 to C4 pass (C1 amended: both hook tests fail at 700). C5 passes at `1b14d323`: `npx vitest run` 201 files and 2,739 tests passed, `npx tsc -b` exit 0.
- Pre-deploy facts, measured 2026-10-04T11:10Z and to be re-measured at the deploy: the product image was built at 09:46:57Z, no commit and no dirty file sits on an image path since, and `.env.prod` (last written 2026-09-23) is older than every container, so nothing is staged.
- The pager's rule run against the live history API in each product container (`tasks/chart-large-trades-pager-probe.py`, read-only, table in Working notes): it paged exactly the stored rows on six of six runs, ES 703 of 703 from the 2026-10-01 22:00Z open, where a 250 ring drops 453. This is C7's server half. No browser is connected to this session, so C7's look at the chart is the operator's.
- Code review by `opus-code-reviewer` over `e893c533..1b14d323`, filed as `docs/chart-large-trades-code-review.md` (`fa83ef6a`): no blocker and no major, so C6 passes. 15 mutants, 11 killed, 4 survived; five minor findings, each decided in "Review, round one" below.
- The review's fixes by `sonnet-implementer-high` on the same branch (dispatched 2026-10-04T11:29Z, about 2.6 minutes): three tests `dd435e49`, three comment corrections `ffdc77d8`, no code line changed. Each of the reviewer's four surviving mutants now fails one of the new tests. The dispatching session's checks at `ffdc77d8`: `npx vitest run` 201 files and 2,742 tests passed, `npx tsc -b` exit 0, the worktree holds only its untracked brief and message files. Report: the second half of `tasks/chart-large-trades-implementer-report-2026-10-04.md`.
- On `main`, cherry-picked from the branch in order and pushed (`origin/main...HEAD` was `0 0`): red `43179b59` (branch `1e307ef8`), green `ad03a5f2` (`1b14d323`), the review's tests `f2336926` (`dd435e49`), the comment corrections `023585cf` (`ffdc77d8`). `git diff HEAD ffdc77d8 -- frontend` is empty, so `main`'s frontend is the tree the 2,742-test run passed on. The branch stays, because the review cites its shas.
- Before the deploy, at 11:35:09Z: no commit and no dirty file on an image path since the 09:46:57Z image, nothing dirty under `frontend/`, `.env.prod` older than every container, restart count 0 on all eight containers.
- The deploy: `scripts/deploy.ps1 -Force`, started 11:35:42Z at `023585cf`, exit 0 at 11:38:51Z. Health gate passed on five containers, the caddy edge check passed, the database was already at head (0048). The five app containers were created at 11:36:25Z to 11:36:26Z and caddy at 11:36:44Z; restart count 0 on all at 11:42Z. The product images have the same filesystem layers as the ones they replaced, so the backend code is unchanged.
- The served bundle, read with PowerShell at 11:39Z: `frontend/dist/assets/index-UOWLGZti.js`, written 11:36:14Z, holds `maxRows` 3 times and the ring caps as `marker:xg,ring:Sg,largeTrade:Cg`; the bundle it replaced (`index-z6hgIfts.js`, now in `frontend/dist.rollback`) held `maxRows` 0 times and no `largeTrade:` key. Inside the caddy container, `/srv/booksmart-ui/index.html` names the new file.
- After the deploy: no error-level line and no traceback in the three product logs. The bridge logs `Login failed: 13, permission denied` on each attempt; `system_metrics` has `connected` at 0 in every hour since 06:00Z, through both of today's deploys, so that is Rithmic's Sunday maintenance and not this deploy.
NEXT: NOTHING IS RUNNING AND C7 PASSES (2026-10-04T14:04:50Z), so every check C1 to C7 passes. The leg returned at 14:04Z; its report is `tasks/chart-large-trades-c7-look-2026-10-04.md`. On the operator's browser, ES at 1m draws bubbles through all of Friday's session and the session before it, GC looks normal, and panning zoomed out read a median frame of 6.9 ms (95th percentile 7.2 ms, 4 of 1,487 frames over 33 ms; a light synthetic pan, not a stress test). The leg marked the reference bar a fail because the tooltip read 56; the table holds five prints in that second (44, 111, 26, 88, 56), my brief listed three, and the tooltip reads the last one drawn, so it is a pass. Left open for the operator: labels of prints stacked on one point overlap and can't be read, which was so before this change. The worktree is removed. What follows is the dispatch as it was logged. The operator logged in on the Chrome tab at `https://localhost/` (said so before 13:59:13Z); this session never types the passphrase. Dispatched at 13:59Z: a `general-purpose` leg with `model` set to Sonnet, on the visual half of C7. No defined agent carries the browser tools, so it is a built-in type and inherits this session's effort. Report path: `tasks/chart-large-trades-c7-look-2026-10-04.md`. What it reads: the running site, which serves bundle `index-UOWLGZti.js` built from `023585cf`; it cites no source lines. Scope: look only. ES at 1m back to the three BUY prints at 2026-10-01 22:55:12Z, one earlier session, GC as a control, and a frame-time reading while panning zoomed out. It types no passphrase, changes no setting, edits no file but its report, and commits nothing. Whether it left anything: `ls tasks/chart-large-trades-c7-look-2026-10-04.md`. When it returns, file the verdict in this STATUS and in the D623 row. The bubbles must run left of 2026-10-02 15:40Z, back to three BUY prints at 2026-10-01 22:55:12Z, 7729.75. After that passes, remove the worktree (`git worktree remove --force ..\bs-chart-large-trades`; it holds only untracked brief and message files). If the chart drags when zoomed out, the code remedy is the one constant `LARGE_TRADE_CAP`. `scripts/deploy.ps1 -Rollback` now puts back the SPA from before this change and leaves the backend's code as it is, because both image sets have the same layers; that makes it the wrong tool for a track C miss (`tasks/queue-overflow-fix-2026-10-04.md` has the right one).
DECIDED:
- From the review (coding decisions, the dispatching session's): m1, m2 and m3 are fixed as tests; m4 is corrected in the record and the cap stays 8,000; m5 is recorded as a cost with a trigger and not fixed; no second review round, because the fix changes no behaviour and its evidence is the four mutant runs.
- From the dispatch: scope is the large-trade overlay only; the shared cap stays 250 for the other rings; no visual change; implementer sonnet-implementer-high from a brief file in its own worktree; review need check = needed, one opus-code-reviewer pass before the deploy, because the SPA is served live; deploy by the caller through scripts/deploy.ps1 while the market is closed.
- By this plan (D-A to D-K below): a whole session means the whole loaded bar window; cap 8,000 as RING_CAPS.largeTrade; no server change, the client pages at 500 rows and stops at a short page; the pager reuses nextHistoryCursor and historyRowKey; a later-page failure keeps earlier pages; the history merge is keyed by tradeId; the live push keeps pushRingUnique at the new cap; no render change; two phases, red then green, no prefactor.
OPEN (none blocks the implementation):
1. Raster cost on the operator's GPU with the chart zoomed out over a busy ES window is not measured. Main-thread cost is (P18: 1.6 ms at 4,151 marks in view). The software-raster figures (P19: 20.5 ms at 1,371, 55.8 ms at 4,151) are an upper bound from a headless browser, not the operator's machine. The default 24 h view is the 1,371 case at worst. If the chart drags after the deploy, the code fallback is one constant (LARGE_TRADE_CAP); thinning or aggregating the bubbles would be a visual decision and is the operator's.
2. Sibling rings with the same defect, measured and out of scope (table in Working notes): liquidity markers pass their 400 cap on GC in 10 of 10 sessions and on NQ in 9 of 10; level reactions pass 250 on ES in 2 of 10. Absorption and sweeps never come near. The raw tape ring was not measured; its count depends on the trader's own floor.
```

Parent task: `tasks/heatmap-and-large-trades-2026-10-04.md` (track A, section M2).
All line citations are against commit `56b674d3` (`git show 56b674d3:<path>`).

## CONTRACT

**FROZEN:** 2026-10-04

**AMENDED:** D623 C1 named `expected 250 to be 701` for the reconnect test. That test fails one
assertion earlier, at its 700 line, as Step 1d says, so C1 now reads 700 for both.

**Deliverables**

1. The chart's large-trade ring holds every alert inside the chart's loaded bar window, from
   history and from the live stream, up to a cap of 8,000 (`RING_CAPS.largeTrade`). The shared
   `RING_CAPS.ring` stays 250 for raw trades, absorption, sweeps, and level reactions.
2. The `large_trades` overlay hydrate pages older through the window, 500 rows a request, until a
   short page; every other overlay domain still sends one request.
3. The history merge for large trades dedups by `tradeId` through a `Set`, not by the pairwise scan.
4. Six new vitest tests, committed red on their own before the code: two through the hook
   (`useOverlayData.hydrate.test.tsx`), four on the module (`overlays/hydrate.test.ts`).
5. The D623 row in `docs/work-inventory.md`, carrying the rejected options in Decisions below.

**Checks that decide done** (each is pass or fail)

- C1. The red commit touches exactly the two test files, and at that commit the two hook tests
  both fail with `expected 250 to be 700`.
- C2. At the green commit, `npx vitest run src/features/chart/useOverlayData.hydrate.test.tsx
  src/features/chart/overlays/hydrate.test.ts src/features/chart/overlays/data.test.ts` (run in
  `frontend/`) reports `Tests  75 passed (75)` and exit 0. Baseline at `56b674d3`: 69 passed.
- C3. The green commit touches exactly three files: `overlays/data.ts`, `overlays/hydrate.ts`,
  `useOverlayData.ts`, all under `frontend/src/features/chart/`.
- C4. After green, `RING_CAPS.ring` occurs 7 times in `overlays/hydrate.ts` (9 before) and 4 times
  in `useOverlayData.ts` (5 before), and `const RING_CAP = 250` is still in `overlays/data.ts`.
- C5. The caller's whole `npx vitest run` has no failure the caller's pre-dispatch baseline did not
  have, and `npx tsc -b` exits 0.
- C6. One `opus-code-reviewer` pass over the two commits has no open blocker.
- C7. After the deploy, the ES chart at 1m draws large-trade bubbles older than the 250th-newest
  stored alert (the query and the reference rows are in "The caller's work", step 7).

**Anti-goals**

- No change under `src/`, `config/`, `skills/`, `alembic/`, `services/` or the compose files. The
  server's `large_trades` cap stays 1,000.
- No visual change: `overlays/largeTrades.ts`, the marker's look, its size encoding and
  `frontend/DESIGN.md` are untouched. No decluttering, no aggregation.
- No change to `mergeRingNewest`, `pushRingUnique`, `RING_CAP`, `MARKER_CAP`, or any other ring.
- No edit to an existing test's assertion.
- No bare `npm run build`. No `.env` read. No `docker compose config`.

## Premises

Line citations are against `56b674d3`. `git diff --stat 56b674d3 HEAD -- frontend
src/booksmart/websocket` was empty at HEAD `3b0c2ca1` on 2026-10-04, so the cited files had not
moved when this was written.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P1 | The shared ring cap is 250 and large trades use it in three places: the hydrate request limit, the history merge, and the live push | mechanism | `overlays/data.ts:193`, `:376`; `overlays/hydrate.ts:66`, `:169`; `useOverlayData.ts:670` | 2026-10-04 |
| P2 | The chart opens with 1,440 one-minute bars and pages back 1,500 bars at a time; paging disarms once the raw span reaches 168 h, checked after the page that crossed it, so the span can reach about 193 h | mechanism | `useChartHistory.ts:24-29`, `:91`, `:172`, `:181`, `:207-210` | 2026-10-04 |
| P3 | The live-append path trims raw bars older than 168 h | mechanism | `ChartController.ts:50`, `:664-667` | 2026-10-04 |
| P4 | The overlay hydrate asks for `since = oldest loaded bar`, so the overlay window is the loaded bar window; a scroll-back page asks for the new older span only; a reconnect re-asks the whole window | mechanism | `useOverlayData.ts:763`, `:779-789`, `:881-883` | 2026-10-04 |
| P5 | Most ES alerts in any 26 h is 1,371 and in any 193 h is 4,151 (NQ 368 and 1,406; GC 109 and 401), over alerts since 2026-08-01 | measured | rolling-window self-join on `public.large_trade_alerts`, `ts >= '2026-08-01'`, grouped by `substr(instrument,1,2)`; output `ES 1371 4151 / GC 109 401 / NQ 368 1406` | 2026-10-04 |
| P6 | The server clamps a `large_trades` request to 1,000 rows whatever the client asks | mechanism | `history_api.py:81` (`DEFAULT_LIMIT = 1000`), `:819` (`cap: int = DEFAULT_LIMIT`), `:849-851` (no `cap=`), `:1133` (`min(..., spec.cap)`) | 2026-10-04 |
| P7 | A reply is trimmed, oldest rows first, to 240 KiB of row JSON | mechanism | `history_api.py:93`, `:1058-1080`, `:1174` | 2026-10-04 |
| P8 | A page returns the newest `limit` rows strictly before integer-second `before`, ascending, and never fewer than `limit` when more exist (a full page gets its boundary timestamp group completed) | mechanism | `history_api.py:1130`, `:1414`, `:1458-1470`, `:1474` | 2026-10-04 |
| P9 | A stored alert is at most 175 characters as JSON; `trade_id` is at most 23 characters and `instrument` 4 | measured | `max(length(row_to_json(t)::text)), max(length(trade_id)), max(length(instrument))` over `public.large_trade_alerts`: 175, 23, 4 on all six contracts | 2026-10-04 |
| P10 | A wire row is about 170 bytes, so 500 rows are about 85 KiB and the 240 KiB trim can't shorten a 500-row page | mechanism | the seven fields of `normalize_large_trade_history` (`history_api.py:295-305`) at P9's widths, counted by hand: 169 characters plus 1 | 2026-10-04 |
| P11 | `trade_id` is unique per product in the stored alerts | measured | `count(*)` against `count(distinct trade_id)`: ES 14,936 and 14,936; GC 2,341 and 2,341; NQ 7,640 and 7,640 | 2026-10-04 |
| P12 | The repo already has a paging convention for `get_history`: next `before` is `floor(oldest) + 1`, and repeats are dropped by the raw row's JSON | mechanism | `lib/historyRow.ts:66-77`, `:90-92`; used at `features/orderflow/useOrderflowHistory.ts:92-135` | 2026-10-04 |
| P13 | `mergeRingNewest` at a 4,151-row ring takes 195 ms merging a cold window and 158 ms re-merging the same window; at 8,000 it takes 927 ms and 657 ms | measured | node v25.4.0, a copy of `data.ts:314-333`, median of 15; scratch `bench-lt-7f3a.mjs` | 2026-10-04 |
| P14 | A `Set`-keyed merge takes 1.0 ms at 4,151 rows and 2.6 ms at 8,000 | measured | node v25.4.0, the code in Step 2c, median of 21; scratch `bench-partition-7f3a.mjs` | 2026-10-04 |
| P15 | The live `pushRingUnique` scan costs 0.06 ms an alert at an 8,000-row ring | measured | same script as P13: `N=8000 live-push=0.057ms` | 2026-10-04 |
| P16 | The draw runs over the whole ring every frame and culls by time: a mark outside the visible bars returns -1 before any canvas call | mechanism | `overlays/largeTrades.ts:40-45`; `overlays/format.ts:51-71` | 2026-10-04 |
| P17 | That cull loop costs 0.15 ms a frame at 4,151 marks, all in view | measured | same script as P13: `N=4151 cull-loop/frame=0.151ms` | 2026-10-04 |
| P18 | Issuing the canvas calls for marks in view costs 0.5 ms of main thread at 1,371 marks and 1.6 ms at 4,151 (0.1 ms at 250) | measured | headless Chromium 149 through the repo's Playwright, a copy of `largeTrades.ts:51-72` on an 1100 by 600 canvas, median of 31, no readback; scratch `bench-arcs-noflush-7f3a.cjs` | 2026-10-04 |
| P19 | With a forced readback on software raster the same draw costs 20.5 ms at 1,371 marks and 55.8 ms at 4,151 (3.7 ms at 250) | measured | same script with `getImageData(0,0,1,1)` after the loop; scratch `bench-arcs-7f3a.cjs` | 2026-10-04 |
| P20 | With the MIN PRINT SIZE gear on, `partitionMarks` re-sorts the alert ring every frame, and costs 0.12 ms at 8,000 alerts plus 250 tape rows | measured | `overlays/tradeMarks.ts:54-66`; scratch `bench-partition-7f3a.mjs`: `N=8000 partitionMarks/frame(gear on)=0.121ms` | 2026-10-04 |
| P21 | Nothing else reads `data.largeTrades` with a size assumption: the readers are the draw state, the floor observer (newest element only), the live push, the DEV probe (length), the history merge, and the reset | mechanism | grep `largeTrades` over `frontend/src`: `useOverlayData.ts:408`, `:482`, `:661`, `:888`; `hydrate.ts:169`; `data.ts:252`, `:276` | 2026-10-04 |
| P22 | No test names `RING_CAPS` or pins 250 for large trades | measured | grep `RING_CAPS\|RING_CAP\b` over `frontend/src`: matches only in `data.ts`, `hydrate.ts`, `useOverlayData.ts` | 2026-10-04 |
| P23 | The three test files pass 69 tests in 4 s at baseline (10, 8 and 51) | measured | `npx vitest run` on the three files: `Tests  69 passed (69)`, `exit=0 elapsed_s=4` | 2026-10-04 |
| P24 | An existing test asserts exactly two `large_trades` requests across a forward hydrate and one scroll-back page | mechanism | `useOverlayData.hydrate.test.tsx:544-547` | 2026-10-04 |
| P25 | `frontend/DESIGN.md` says nothing about large trades, bubbles, or a 250 cap | measured | grep `[Ll]arge.trade\|bubble\|250` over `frontend/DESIGN.md`: no matches. The healthy case for a governed mark would be a section naming it | 2026-10-04 |
| P26 | ES trade date 2026-10-02 has 703 alerts on `ESZ6`, the first at 2026-10-01 22:55:12Z at 7729.75 (BUY 44, 111 and 26), and the 250th-newest alert is at 2026-10-02 15:40:27Z | measured | three `select`s on `public.large_trade_alerts where instrument='ESZ6'` | 2026-10-04 |
| P27 | `scripts/comment_budget.py` and `scripts/test_hygiene.py` score `.py` files only | mechanism | `comment_budget.py:215` (`"*.py"`); `test_hygiene.py:307` | 2026-10-04 |
| P28 | Jumping to a time (`?t=`) prepends up to 5 more pages of 1,500 bars with no 168 h check, so the loaded span can pass P2's 193 h. Added after the code review (m4): P2 holds for scroll-back only, and D-A and D-B read it as the widest span | mechanism | `useChartLocate.ts:18-19`, `:51-64` at `1b14d323` | 2026-10-04 |

## Decisions

**D-A. "A whole session" means the chart's whole loaded bar window.** The hydrate already asks
for `since = oldest loaded bar` (P4), so the honest target is every alert in that window: one
session and an hour at open (P2), and up to about 193 h after a full scroll-back. Rejected: a cap
sized to one session only (about 3,000). It would fix the first screen and leave a second cliff two
or three sessions into a scroll-back, which is the same defect moved left.

**D-B. The cap is 8,000, as `RING_CAPS.largeTrade`.** 1.9 times the most ES stored in any 193 h
(P5: 4,151). Memory is bounded by the cap: 8,000 objects of six fields, on the order of 1 MB a
chart. A larger cap costs nothing until the data exists, because the in-view count is bounded by
what is stored, not by the cap. Rejected: raising the shared `RING_CAP` (the caller's ruling; it
would also widen four rings nobody measured as needing it).

**D-C. No server change. The client pages.** One request can't carry the window: the server
clamps at 1,000 (P6) and ES stored 1,118 in one session and 1,371 in 26 h (P5). Rejected: raising
the domain's cap to `MAX_LIMIT` and asking once. The 240 KiB trim (P7) would cut a reply at about
1,445 rows of 170 bytes (P10), 5% above the measured 26 h maximum, and it drops the oldest rows
silently; it also puts a Python change and a backend risk into a frontend fix.

**D-D. Page size 500, and a short page ends the window.** 500 rows are about 85 KiB (P10), under
half the trim, so a page shorter than 500 can only mean the window is exhausted (P8). Rejected:
the house rule in `useOrderflowHistory` (a short page is not terminal; stop at an empty page). It
is right for domains with wide rows. Here it would add one empty request to every hydrate on every
product, and it would break the request count asserted at P24 without any behaviour being wrong.
Rejected: 1,000 a page (about 170 KiB, a 1.4 times margin under the trim, too thin).

**D-E. The pager reuses `nextHistoryCursor` and `historyRowKey`** (P12), so the boundary second is
re-read and its repeats dropped. It stops at a short page, a page with nothing new, a null cursor,
or `maxRows`. At most 17 requests for a full window (the review corrected 16: each later page
re-reads a boundary row, so 16 requests hold 7,985 rows); 1 to 3 for the default window.

**D-F. A page that fails after the first keeps the pages already read; a first-page failure
rejects as today.** The newest part of the window is worth more than nothing. Rejected: an abort
check inside the loop for a product switch. The loop is bounded at 17 requests and the caller
already discards a stale result (`useOverlayData.ts:825`).

**D-G. The history merge is keyed by `tradeId` through a `Set`, inline in `applyLargeTrades`.**
`mergeRingNewest` is quadratic and stalls the main thread for 158 to 195 ms at the measured window
(P13); the keyed merge takes 1 ms (P14). `tradeId` is unique (P11) and is already this ring's
identity (`hydrate.ts:169`). Inline, because it has one caller. Rejected: a `keyOf` parameter on
`mergeRingNewest` (touches a function four other rings use, for one caller).

**D-H. The live path keeps `pushRingUnique`, at the new cap.** 0.06 ms an alert (P15).
`observeLargeTradeFloor` needs no change: it reads the newest element only (`useOverlayData.ts:482`).

**D-I. All domains still apply together, after the paged one finishes.** The other overlays wait
one to three extra round trips at open. Rejected: applying large trades page by page (more
redraws and a second code path through the stale-reply guards).

**D-J. No render change.** The draw already culls by time (P16) and the per-frame loop over 8,000
marks is 0.15 ms (P17). What grows is the number of marks in view when zoomed out; see OPEN 1.

**D-K. This supersedes one clause of the backfill plan's D-H5 for one domain.** "Bulk seed, never
replay" stands. "A request never asks past the ring cap" no longer holds for `large_trades`,
whose request limit is now a page size.

**D-L. Review need check: needed.** One `opus-code-reviewer` pass over the two commits before the
deploy, because the SPA is served live. (The caller's decision, recorded here.)

**D-M. Implementer: `sonnet-implementer-high`, in its own worktree, from a brief file.** (The
caller's decision.) The Steps below are the brief.

## Steps

Two phases: red (Step 1), green (Step 2). No prefactor: nothing has to move first.
All paths are under `frontend/src/features/chart/`. Run the test command from the worktree's
`frontend/` directory and every `git` command from the worktree root. The file-scoped test
command, used in every step:

```
npx vitest run src/features/chart/useOverlayData.hydrate.test.tsx src/features/chart/overlays/hydrate.test.ts src/features/chart/overlays/data.test.ts
```

Baseline before any edit: `Tests  69 passed (69)` in about 4 s. If the baseline differs, stop and
report; do not continue.

Do not run `npm run build` or the whole `npx vitest run`. Do not edit any existing test. Do not
add an AI attribution line to a commit message. The two commit messages are files in the worktree
root, `msg-red.txt` and `msg-green.txt`; use them as they are.

### Step 1 (red): the tests, committed alone

**1a.** In `useOverlayData.hydrate.test.tsx`, add this block after the last line of the file:

```tsx

// A busy ES session stores over 1,000 alerts (1,118 on 2026-09-30) and the chart kept the
// newest 250, so its large trades stopped a few hours back from the live edge.
describe('overlay hydrate — large trades cover the whole loaded window', () => {
  const alertRow = (i: number): Row => ({
    ts: ISO(T0 + i * 5),
    instrument: 'ESZ6',
    price: 7700 + (i % 40),
    volume: 30,
    side: 'BUY',
    threshold: 25,
    trade_id: `LT${i}`,
  });
  const alerts = (count: number) => Array.from({ length: count }, (_, i) => alertRow(i));

  it('holds every alert in the window across history and live', async () => {
    const { ds, setSeries, emit } = makeDataSource();
    setSeries('large_trades', alerts(700));
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() =>
      expect(probe()?.largeTrades, 'large trades held after hydrating a 700-alert window').toBe(700),
    );

    act(() => {
      for (let i = 0; i < 10; i++) {
        emit('gc', 'LARGE_TRADE', {
          eventType: 'LARGE_TRADE',
          ts: T0 + 3500 + i,
          price: 7700,
          volume: 30,
          side: 'SELL',
          threshold: 25,
          trade_id: `LIVE${i}`,
        });
      }
    });
    expect(probe()?.largeTrades, 'large trades held after 10 live alerts on top of 700').toBe(710);
  });

  it('a reconnect re-reads the window and adds only the alert it missed', async () => {
    const { ds, setSeries } = makeDataSource();
    setSeries('large_trades', alerts(700));
    const controller = makeController();
    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    await act(async () => {
      controller.replaceMinuteHistory(minuteBars(T0, 60));
    });
    await waitFor(() =>
      expect(probe()?.largeTrades, 'large trades held after hydrating a 700-alert window').toBe(700),
    );

    // One alert printed while the socket was down; the reconnect hydrate has to bring it.
    setSeries('large_trades', alerts(701));
    act(() => reconnect('gc'));
    await waitFor(() =>
      expect(probe()?.largeTrades, 'large trades held after a reconnect over a 701-alert window').toBe(701),
    );
  });
});
```

**1b.** In `overlays/hydrate.test.ts`, replace the two import lines

```ts
import { applyOverlayHistory } from './hydrate';
import { createOverlayData } from './data';
```

with

```ts
import { applyOverlayHistory, fetchOverlayPages, type OverlayDomainSpec } from './hydrate';
import { createOverlayData, RING_CAPS } from './data';
```

**1c.** In `overlays/hydrate.test.ts`, add this block after the last line of the file:

```ts

describe('applyOverlayHistory - the large-trade ring is bounded', () => {
  it('keeps the newest alerts when a window holds more than the ring', () => {
    const data = createOverlayData();
    const over = 5;
    const total = RING_CAPS.largeTrade + over;
    const rows = Array.from({ length: total }, (_, i) => ({
      ts: 1_756_100_000 + i,
      trade_id: `LT${i}`,
      price: 7700,
      volume: 30,
      side: 'BUY',
      threshold: 25,
    }));

    applyOverlayHistory(data, 'large_trades', reply(rows), 0.25, session);

    expect(data.largeTrades.length, 'alerts held after a window larger than the ring').toBe(RING_CAPS.largeTrade);
    expect(data.largeTrades[0]?.tradeId, 'oldest alert kept').toBe(`LT${over}`);
    expect(data.largeTrades.at(-1)?.tradeId, 'newest alert kept').toBe(`LT${total - 1}`);
  });
});

describe('fetchOverlayPages - paging one overlay domain older', () => {
  const spec: OverlayDomainSpec = { domain: 'large_trades', cursor: 'ts', limit: 2, maxRows: 100 };
  const row = (ts: number) => ({ ts, trade_id: `LT${ts}` });

  it('keeps the pages already read when a later page fails', async () => {
    let calls = 0;
    const fetchPage = () => {
      calls += 1;
      return calls === 1 ? Promise.resolve(reply([row(30), row(40)])) : Promise.reject(new Error('down'));
    };

    const out = await fetchOverlayPages(fetchPage, spec, 100);

    expect(out.rows.map((r) => r.trade_id), 'rows kept after page 2 failed').toEqual(['LT30', 'LT40']);
  });

  it('rejects when the first page fails', async () => {
    const fetchPage = () => Promise.reject(new Error('down'));

    await expect(fetchOverlayPages(fetchPage, spec, 100)).rejects.toThrow('down');
  });

  it('stops asking once it holds maxRows', async () => {
    const befores: number[] = [];
    // Every page is full and new, so only the row bound can end the loop; the tenth call
    // returns nothing, which ends a loop that ignored the bound.
    const fetchPage = (before: number) => {
      befores.push(before);
      return Promise.resolve(reply(befores.length > 9 ? [] : [row(before - 20), row(before - 10)]));
    };

    const out = await fetchOverlayPages(fetchPage, { ...spec, maxRows: 4 }, 1000);

    expect(befores.length, 'requests sent for a 4-row bound at 2 rows a page').toBe(2);
    expect(out.rows.map((r) => r.ts), 'rows returned, ascending').toEqual([961, 971, 980, 990]);
  });
});
```

**1d.** Run the file-scoped command. Expected red:

- `useOverlayData.hydrate.test.tsx`: 53 tests, 51 pass, 2 fail, with
  `large trades held after hydrating a 700-alert window: expected 250 to be 700` in both new tests
  (the second never reaches its 701 line).
- `overlays/hydrate.test.ts`: the four new tests fail because `fetchOverlayPages` and
  `RING_CAPS.largeTrade` don't exist yet. Either shape is the expected red: 8 pass and 4 fail, or
  the whole file fails to load. Report which one you saw.
- `overlays/data.test.ts`: 10 pass.

If either hook test fails with a number other than 250, stop and report.

**1e.** Commit the two test files only:

```
git add frontend/src/features/chart/useOverlayData.hydrate.test.tsx frontend/src/features/chart/overlays/hydrate.test.ts
git commit -F msg-red.txt
```

-> verify: `git show --stat HEAD` lists exactly those two files.

### Step 2 (green): the code

**2a. `overlays/data.ts`.** Replace

```ts
const RING_CAP = 250; // per-type pins + large trades (§5 P4b "ring buffer 250/type")
```

with

```ts
const RING_CAP = 250; // per-type pins and the raw tape (§5 P4b "ring buffer 250/type")
// 8,000: 1.9x the most alerts ES stored in any 193 h, the widest span the chart loads (D623).
const LARGE_TRADE_CAP = 8000;
```

and replace

```ts
export const RING_CAPS = { marker: MARKER_CAP, ring: RING_CAP } as const;
```

with

```ts
export const RING_CAPS = { marker: MARKER_CAP, ring: RING_CAP, largeTrade: LARGE_TRADE_CAP } as const;
```

**2b. `overlays/hydrate.ts`: imports and the spec.** Replace

```ts
import { normalizeHistoryRows } from '../../../lib/historyRow';
```

with

```ts
import { historyRowKey, nextHistoryCursor, normalizeHistoryRows } from '../../../lib/historyRow';
```

Replace

```ts
const KEY_LEVEL_LIMIT = 48;
```

with

```ts
const KEY_LEVEL_LIMIT = 48;
// 500 rows are about 85 KiB, under half the server's 240 KiB reply trim, so a page shorter
// than this can only mean the window is exhausted (D623).
const LARGE_TRADE_PAGE = 500;
```

Replace

```ts
  /** per-request row cap = the client ring/map cap (never over-fetch past it). */
  limit: number;
```

with

```ts
  /** per-request row cap: the client ring/map cap, or the page size where `maxRows` is set. */
  limit: number;
  /** Set where a window can exceed one request: the hydrate pages older, `limit` rows a
   *  request, until a short page or this many rows (`fetchOverlayPages`). */
  maxRows?: number;
```

Replace

```ts
  { domain: 'large_trades', cursor: 'ts', limit: RING_CAPS.ring },
```

with

```ts
  { domain: 'large_trades', cursor: 'ts', limit: LARGE_TRADE_PAGE, maxRows: RING_CAPS.largeTrade },
```

**2c. `overlays/hydrate.ts`, the merge.** Replace

```ts
  mergeRingNewest(data.largeTrades, incoming, RING_CAPS.ring, (a, b) => a.tradeId === b.tradeId, (m) => m.ts);
```

with

```ts
  // Keyed, not `mergeRingNewest`: its pairwise scan took 195 ms on a 4,151-alert window (D623).
  const ring = data.largeTrades;
  const held = new Set(ring.map((m) => m.tradeId));
  for (const m of incoming) {
    if (held.has(m.tradeId)) continue;
    held.add(m.tradeId);
    ring.push(m);
  }
  ring.sort((a, b) => a.ts - b.ts);
  if (ring.length > RING_CAPS.largeTrade) ring.splice(0, ring.length - RING_CAPS.largeTrade);
```

`mergeRingNewest` stays imported; four other functions in the file still call it.

**2d. `overlays/hydrate.ts`, the pager.** Directly after the closing brace of `rowsOf` (the function
that begins `function rowsOf(reply: unknown): Record<string, unknown>[] {`), add:

```ts

/**
 * Page one domain older across its window: `spec.limit` rows a request, until a page comes
 * back short, brings nothing new, or `spec.maxRows` rows are held. The cursor re-reads the
 * boundary second (`nextHistoryCursor`), so repeats are dropped by `historyRowKey`. A page
 * that fails after the first keeps the pages already read.
 */
export async function fetchOverlayPages(
  fetchPage: (before: number) => Promise<unknown>,
  spec: OverlayDomainSpec,
  before: number,
): Promise<{ rows: Record<string, unknown>[] }> {
  const maxRows = spec.maxRows ?? spec.limit;
  const seen = new Set<string>();
  let all: Record<string, unknown>[] = [];
  let cursor = before;
  while (all.length < maxRows) {
    let reply: unknown;
    try {
      reply = await fetchPage(cursor);
    } catch (err) {
      if (all.length === 0) throw err;
      break;
    }
    const page = rowsOf(reply);
    const fresh = page.filter((row) => {
      const key = historyRowKey(row);
      if (seen.has(key)) return false;
      seen.add(key);
      return true;
    });
    all = [...fresh, ...all];
    if (page.length < spec.limit || fresh.length === 0) break;
    const next = nextHistoryCursor(page[0], spec.cursor);
    if (next === null) break;
    cursor = next;
  }
  return { rows: all };
}
```

**2e. `useOverlayData.ts`, the import.** Replace

```ts
import { applyOverlayHistory, OVERLAY_DOMAINS, type HydrateSession } from './overlays/hydrate';
```

with

```ts
import {
  applyOverlayHistory,
  fetchOverlayPages,
  OVERLAY_DOMAINS,
  type HydrateSession,
} from './overlays/hydrate';
```

**2f. `useOverlayData.ts`, the live push.** `RING_CAPS.ring` occurs five times in this file; change
only the one inside the `LARGE_TRADE` subscribe. Replace

```ts
            threshold: finiteNumber(ev.threshold) ?? Infinity,
          },
          RING_CAPS.ring,
```

with

```ts
            threshold: finiteNumber(ev.threshold) ?? Infinity,
          },
          RING_CAPS.largeTrade,
```

**2g. `useOverlayData.ts`, the request.** Replace

```ts
          return ds
            .request(product, 'get_history', params)
            .then((reply) => ({ spec, reply: reply as unknown, ok: true }))
```

with

```ts
          const send = (p: Record<string, unknown>) => ds.request(product, 'get_history', p);
          const fetched: Promise<unknown> =
            spec.maxRows === undefined
              ? send(params)
              : fetchOverlayPages((olderThan) => send({ ...params, before: olderThan }), spec, before);
          return fetched
            .then((reply) => ({ spec, reply: reply as unknown, ok: true }))
```

The `.catch(...)` line that follows stays as it is.

**2h.** Run the file-scoped command -> verify: `Tests  75 passed (75)`, exit 0.

Then check the counts (C4), from the repo root:

```
git grep -c "RING_CAPS.ring" -- frontend/src/features/chart/overlays/hydrate.ts frontend/src/features/chart/useOverlayData.ts
```

-> verify: `hydrate.ts:7` and `useOverlayData.ts:4`.

**2i.** Run `npx tsc -b` in `frontend/` -> verify: exit 0. If it reports an error, do not commit;
paste the errors into the report and stop.

Then commit the three source files only:

```
git add frontend/src/features/chart/overlays/data.ts frontend/src/features/chart/overlays/hydrate.ts frontend/src/features/chart/useOverlayData.ts
git commit -F msg-green.txt
```

-> verify: `git show --stat HEAD` lists exactly those three files.

If any existing test fails after Step 2, stop and report the test name and its message. Do not
edit the test.

### The caller's work

1. Done: D623 is allocated in `docs/work-inventory.md` (`e893c533`) and is in the three Step 2
   comments.
2. Date `**FROZEN:**`. Measure the whole-suite baseline in `frontend/` (`npx vitest run`; this plan
   did not measure it) and record the count in STATUS.
3. Make the worktree. A new worktree has no `frontend/node_modules`; run `npm ci` in its
   `frontend/` before the dispatch. Copy the Steps section in as the brief file. Dispatch
   `sonnet-implementer-high` and log the dispatch in STATUS.
4. After the leg: `npx vitest run` and `npx tsc -b` in the worktree's `frontend/` (C5). The Python
   suite and ruff are unaffected by this diff; run them only as the merge gate requires.
5. One `opus-code-reviewer` pass over the two commits (C6). Its scope: the three source files and
   `lib/historyRow.ts`, `overlays/largeTrades.ts`, `overlays/tradeMarks.ts`.
6. Merge, then deploy with `scripts/deploy.ps1` while the market is closed. Before it, derive what
   the rebuild ships with the `AGENTS.md` image-path command, and run the `.env.prod` staleness
   discriminator; the script recreates the products, not only caddy.
7. Post-deploy check (C7). Run
   `select ts from public.large_trade_alerts where instrument = '<active ES contract>' order by ts desc offset 249 limit 1;`
   Open the ES chart at 1m and look left of that time: bubbles must be there. With no new ES
   alert since 2026-10-02 (a deploy before the Sunday open), that time is 2026-10-02 15:40Z, and
   the oldest reference rows are three BUY prints at 2026-10-01 22:55:12Z, 7729.75, of 44, 111
   and 26 lots; the 111 carries its size label (`volume >= 3 * threshold`, threshold 25). GC is
   the control: it looks the same as before.

Sensitivity checks the reviewer may run (the chart display path is outside the mandatory mutation
routine): `LARGE_TRADE_CAP = 250` fails the first hook test; deleting `maxRows` from the spec
fails it at 500; deleting `if (held.has(m.tradeId)) continue;` fails the reconnect test at 1401;
deleting the `splice` line in 2c fails the bounded-ring test.

## Risks and escalation

- **High-risk surface: none of the four** (no live trading or emission path, no migration, no
  concurrency primitive, no data write). The risk is that the SPA is served live from
  `frontend/dist`, which is why the review precedes the deploy.
- **`scripts/deploy.ps1` is wider than this change.** It rebuilds the images and recreates the
  products. Track C's fix (D622) is live and first takes events at 22:00Z on 2026-10-04; a deploy
  near that time restarts the path the parent task wants to read at 22:01Z to 22:05Z.
- **Hard stop for the implementer:** a baseline other than 69 passed; a hook test that fails at red
  with a number other than 250; any existing test failing after green.
- **The request count at open goes from 1 to at most 3 for large trades** (ES, a 1,371-alert
  window), and every overlay waits for them (D-I). On a slow link the overlays appear later by
  those round trips. Not measured against the live server.
- **A later page that fails leaves the older part of the window empty until the next reconnect**,
  because the span is marked covered (`useOverlayData.ts:837-839`). The same holds today for any
  single domain whose one request fails.
- **Alert counts will rise once the queue stops evicting trades.** The parent task's M3 (cited, not
  re-measured here) has ES tape prints 8% above alerts over five sessions. The cap's headroom is
  1.9 times.
- **Each page resolves its own front-month contract** over `[since, before)`
  (`history_api.py:1357-1366`). In a roll week the pages of one window can resolve to different
  contracts, where the single request resolved once. Not exercised by any test here.

## Review, round one (2026-10-04)

`opus-code-reviewer`, one leg, range `e893c533..1b14d323`. Report:
`docs/chart-large-trades-code-review.md` (`fa83ef6a`). No blocker and no major, so C6 passes. It
applied 15 mutants: 11 were killed and 4 survived. What was done with each finding:

| Finding | What it says | Decision |
|---|---|---|
| m1 | Nothing pins the sort in the keyed merge (mutant H survived) | Fixed: one module test that applies a newer page and then an older one |
| m2 | Nothing pins that later pages keep the window's `since` (mutant F survived) | Fixed: one hook test with 100 alerts staged before the window |
| m3 | Nothing pins the pager's dedup or its nothing-new stop (mutants E and K survived) | Fixed: one module test where every page repeats the first |
| m4 | 193 h is not the widest span the chart loads; jumping to a time goes past it | Fixed in the record: the `data.ts` comment, P28 above, and the D623 row. The cap stays 8,000. Past it the trim drops the oldest alerts, which before D623 the chart never held at all |
| m5 | A reconnect and a MIN PRINT SIZE change now re-page the whole window | Not fixed. It is a cost. Risks below and the D623 row both carry it with its trigger. Skipping the paged domain on a gear change is a new branch for a delay nobody has measured as a problem |
| Nit | "At most 16 requests" is 17 | Fixed in D-E and D-F |
| Nit | Three comments in `hydrate.ts` are stale or overclaim | Fixed at `:39-40` and `:42-43`, which this change made wrong. Left at `:13-15`: a window over the cap still keeps the newest, and the caps are still constants |

The three tests and the comment corrections go to `sonnet-implementer-high` as one brief
(`BRIEF-chart-large-trades-fix.md` in the worktree). The brief has the leg apply the reviewer's
four surviving mutants and show each new test fail under its own. No second review round: the fix
adds tests and corrects comments, and changes no behaviour.

Added to Risks by the review:

- **A reconnect and a MIN PRINT SIZE change re-read the whole window.** Before D623 each sent one
  250-row request for large trades. On ES after a full scroll-back it is now about 9 requests in
  sequence, and the other overlays wait for them. Not measured in the browser. The trigger for a
  fix: overlays that appear late after a reconnect or a gear change.

## Working notes

Established (all at `56b674d3`, 2026-10-04):

- The overlay window is the bar window: `runOverlayHydrate` at `useOverlayData.ts:754-855`.
  Forward: `since = oldest bar`, `before = now + 1`. Extension: `before = hydratedOldest`.
- `Promise.all` over the domains, one `.then` that applies them all, guarded by
  `dataRef.current !== data || generation` (`:803-845`). `hydrateInFlight` coalesces triggers.
- Server: `large_trades` has no `cap=`, so 1,000. `trades` and `daily_bars` have `MAX_LIMIT` 5,000.
  Rows come back ascending (`:1474`); the byte trim drops the oldest (`:1058`).
- `before` is cut to integer seconds server-side (`:1130`); stored `ts` carries microseconds. That
  is why `nextHistoryCursor` returns `floor + 1` (`lib/historyRow.ts:53-65`).
- The test harness's fake server honours `limit` by `slice` and filters `c < before`
  (`useOverlayData.hydrate.test.tsx:98-111`), so paging works against it unchanged. With 700 rows at
  5 s spacing and page 500: page 1 is rows 200 to 699, the next `before` is row 200's second plus
  1, page 2 is rows 0 to 200 (201 rows, one repeat), short, stop. 700 distinct.
- Vitest does not typecheck, so the red commit loads despite the missing export; whether a missing
  named export fails the four tests or the whole file was not checked (Step 1d accepts both).
- Stored `instrument` is the bare contract (`ESZ6`), 4 characters.
- A database error server-side returns an empty page, not an error (`history_api.py:1471-1473`),
  so the pager reads it as the end of the window. Same outcome as today's single request.
- **The pager's rule against the live server, measured 2026-10-04T11:22Z.**
  `tasks/chart-large-trades-pager-probe.py` runs inside a product container, builds the real
  `HistoryApi` the way `main.py` does, and pages `large_trades` by the rule in Step 2c: 500 rows a
  request, the next `before` is the oldest row's second plus 1, repeats dropped by the row's JSON,
  stop at a short page. It prints the result beside the table's own count for the window and
  writes nothing. Run it with `docker compose --env-file .env.prod -p booksmart cp` to `/tmp`, then
  `exec -T <service> python /tmp/chart-large-trades-pager-probe.py <ROOT> <since_epoch>`, from
  PowerShell. Predicted before the run: ES pages 703 rows in 2 requests for the window that opens
  at 2026-10-01 22:00Z. The server is unchanged by D623, so this holds before and after the deploy.

  | Product | Window | Requests | Paged | Stored | Rows a 250 ring drops |
  |---|---|---|---|---|---|
  | ES | since 2026-10-01 22:00Z | 2 | 703 | 703 | 453 |
  | ES | 193 h | 8 | 3,606 | 3,606 | 3,356 |
  | NQ | since 2026-10-01 22:00Z | 1 | 151 | 151 | 0 |
  | NQ | 193 h | 3 | 1,107 | 1,107 | 857 |
  | GC | since 2026-10-01 22:00Z | 1 | 39 | 39 | 0 |
  | GC | 193 h | 1 | 189 | 189 | 0 |

  Every run paged exactly the stored rows, with no repeated `trade_id` and in ascending order. On
  ES the newest 250 start at 2026-10-02 15:40:27Z, which is where the bubbles stopped before D623.
- **A page can be longer than its limit.** NQ's second request returned 502 rows against a limit
  of 500, because the server never splits a group of rows that share a timestamp (`_load_rows` in
  `history_api.py`). The pager stops on `page.length < limit`, so a longer page pages on.
- Re-checked after the plan was written (10:59Z): `RING_CAPS.ring` counts at `56b674d3` are 9 in
  `hydrate.ts` and 5 in `useOverlayData.ts`; the 2f and 2g anchors each occur once
  (`useOverlayData.ts:668`, `:819`); the fake server and the `emit` payload shape in Step 1a match
  the existing tests at `useOverlayData.hydrate.test.tsx:254`, `:328`.
- Bench scripts are in the session scratchpad, not the repo: `bench-lt-7f3a.mjs`,
  `bench-partition-7f3a.mjs`, `bench-arcs-7f3a.cjs`, `bench-arcs-noflush-7f3a.cjs`.

Ruled out:

- A prefactor. Nothing moves; the pager is new code and the merge is a replaced line.
- A new shared `mergeRingByKey` in `data.ts`: one caller, so inline (D-G).
- A server-side post-deploy check through the WebSocket: port 8765 isn't published and the change
  is client-only, so the check is on the chart (C7).

Sibling rings, measured per trade date over 2026-09-21 to 2026-10-02 (not in scope; see OPEN 2):

| Ring (cap) | ES min to max | GC min to max | NQ min to max | Sessions over the cap |
|---|---|---|---|---|
| absorption (250) | 6 to 19 | 4 to 24 | 4 to 27 | none |
| sweeps (250) | 1 to 4 | 1 to 5 | 1 to 3 | none |
| liquidity markers, `STACKING` and `PULLING` rows (400) | 82 to 420 | 1,383 to 3,295 | 360 to 656 | ES 1 of 10, GC 10 of 10, NQ 9 of 10 |
| level reactions, all states (250) | 30 to 513 | 28 to 94 | 3 to 132 | ES 2 of 10 |

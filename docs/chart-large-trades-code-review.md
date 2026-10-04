# Code review: chart keeps the loaded window's large trades (D623)

```
STATUS: complete
LAST UPDATED: 2026-10-04T11:23:29Z
TOOLS: PowerShell answered throughout (`git rev-parse HEAD` printed 1b14d3234542ecae031b1bbfbc39189b019ea50f before and after the mutants). Bash not used.
RANGE: e893c533..1b14d323 (red 1e307ef8, green 1b14d323), branch chart-large-trades, worktree C:\Users\Tatenda Bwerinofa\Projects\bs-chart-large-trades
DONE: plan read; three source files, two test files, lib/historyRow.ts, largeTrades.ts, tradeMarks.ts, data.ts merge helpers and history_api.py's page path read; 15 mutants applied and reverted; worktree left with only its three untracked files.
NEXT: nothing. The caller adjudicates; findings m1 and m2 are one small test each if the caller wants them before the merge.
```

Plan: `tasks/chart-large-trades-session-2026-10-04.md`. Every `file:NNN` is against `1b14d323`
(`git show 1b14d323:<path>`). One Opus 5.5 leg, no second model.

## Verdict

**No blocker and no major.** The pager terminates on every window shape I could construct against
the server's real page semantics, it loses no row short of 500 alerts inside one second, the keyed
merge and the trim are right, and the stale-reply guards are untouched and still hold. C6 passes.

What I found is five minor items: four behaviours of the new code that no test pins (four applied
mutants survived), and one plan premise that is wrong without changing the outcome.

## Mutants applied (15, each reverted with `git checkout --`)

Command for every row: `npx vitest run` on the three files of C2, in the worktree's `frontend/`.
Each mutant showed `1 file changed` in `git diff --stat` before its run, so each one ran.

| # | Mutant | Result | Killed by |
|---|---|---|---|
| A | `LARGE_TRADE_CAP = 250` | killed | both hook tests, `expected 250 to be 700` |
| B | `maxRows` removed from the spec | killed | both hook tests, `expected 500 to be 700` |
| C | `if (held.has(m.tradeId)) continue;` deleted | killed | reconnect test, `expected 1401 to be 701` |
| D | the `splice` trim deleted | killed | bounded-ring test, `expected 8005 to be 8000` |
| G | live push cap back to `RING_CAPS.ring` | killed | first hook test, `expected 250 to be 710` |
| I | cursor from `page[page.length - 1]` | killed | both hook tests (500) and the `maxRows` test |
| M | short-page stop removed | killed | the EXISTING scroll-back test, `expected 4 to be 2` |
| N | first-page failure swallowed | killed | `rejects when the first page fails`, and the existing F4 test |
| O | later-page failure rethrown | killed | `keeps the pages already read` |
| P | `while (true)` | killed | `stops asking once it holds maxRows`, `expected 10 to be 2` |
| Q | pages appended instead of prepended | killed | `stops asking once it holds maxRows`, order assertion |
| **E** | pager dedup deleted (`if (seen.has(key)) return false;`) | **survived**, 75 passed | nothing |
| **K** | `fresh.length === 0` stop deleted | **survived**, 75 passed | nothing |
| **F** | later pages sent without `since` | **survived**, 75 passed | nothing |
| **H** | `ring.sort(...)` deleted from `applyLargeTrades` | **survived**, 75 passed | nothing |

All six new tests can fail for the behaviour they name (A, B, C, D, G, N, O, P above). None is
decorative. The plan's four sensitivity checks behave as the plan says.

## Findings

### Minor

**m1. The sort in the keyed merge is unpinned (mutant H, applied, survived).**
`overlays/hydrate.ts:222`. The range moved large trades off `mergeRingNewest`, whose sort
`overlays/data.test.ts:40-57` pins, onto inline code whose sort nothing pins. Every new test feeds
rows already ascending, and the two hook tests assert a count only. The sort matters in exactly one
place the tests never go: a scroll-back extension pushes OLDER rows behind newer ones. Without the
sort, `observeLargeTradeFloor` (`useOverlayData.ts:487`) reads an old alert as the newest, and the
trim at `:223` cuts the wrong end. The code is correct today; this is a deleted-path-unpins-the-
survivor gap. Fix: one module test that applies a newer batch, then an older batch, and asserts
`data.largeTrades.map(m => m.tradeId)` is ascending by time.

**m2. Nothing pins that later pages keep the window's `since` (mutant F, applied, survived).**
`useOverlayData.ts:827`. With `since` dropped from page 2 onward, all 75 tests pass. In production
that mutant walks past the oldest loaded bar on every hydrate of a window with more than 500
alerts, up to 8,000 rows and 17 requests, and fills the ring with alerts the chart has no bars for.
The existing scroll-back test (`useOverlayData.hydrate.test.tsx:544-547`) checks `since` on a
one-page window only, and the fake server would need alerts older than the window to see it. Fix:
in the 700-alert hook test, stage 100 alerts before `T0` and keep the assertion at 700; or assert
every `large_trades` entry of `historyCalls` carries `since === T0`.

**m3. The pager's dedup and its nothing-new stop are unpinned (mutants E and K, applied, both
survived), and they are close to unreachable.** `overlays/hydrate.ts:142-149`. With E, the
boundary row is duplicated in the pager's output and `applyLargeTrades` drops it by `tradeId`, so
the ring is the same. With K, the loop still ends on a short page or `maxRows`. The pair only
changes an outcome when 500 or more alerts share one integer second, where it stops the pager
instead of burning requests to `maxRows`. D-E asked for both, so the code matches the plan; the
plan is asking for a guard its own tests can't see. Fix, if wanted: one module test where every
page returns the same two rows. It asserts two requests and two rows. Matter of taste whether to
add it; I would, because it is four lines.

**m4. Premise P2 is wrong: 193 h is not the widest span the chart loads.** The plan (P2, D-A, D-B)
and the comment at `overlays/data.ts:194` take the scroll-back ceiling as the bound.
`useChartLocate.ts:18-19, :51-64` prepends up to 5 pages of 1,500 bars with no 168 h check, on top
of whatever is loaded, and each page fires `onHistoryChange` and so an overlay extension. That is
7,500 more one-minute bars; **analytic, not measured**: about five more sessions, so a wall-clock
span near double 193 h is reachable while the market is closed (the live-append path trims back to
168 h at `ChartController.ts:661`). P5 measured ES at 4,151 alerts in 193 h, so the 1.9x headroom
is roughly used up on that path. The consequence is bounded and mild: past 8,000 the trim drops
the oldest alerts, which are the ones at the located time, and each further extension pages rows
it then discards. No fix needed for the deploy. Fix for the record: correct the `data.ts:194`
comment and P2's claim, and note the locate path in D623.

**m5. A reconnect and a MIN PRINT SIZE change now re-page the whole window.** Both call
`runOverlayHydrate(true)` (`useOverlayData.ts:870`, `:891`, `:989-995`), which before the range
sent one 250-row `large_trades` request and now sends the full paged read. **Analytic**: on ES
after a full scroll-back that is about 9 sequential requests and roughly 700 KiB, per reconnect
and per gear value change (the gear effect is not debounced; `hydrateInFlight` coalesces to one
running plus one pending). The plan's Risks section prices the request count at open only (1 to
3) and doesn't mention the gear path. Nothing is wrong on the wire, and the keyed merge makes the
re-merge cheap. Fix, later and only if it is felt: skip paged domains when the trigger is the gear
alone, since the gear changes only what `trades` asks for.

### Nits (taste; discount freely)

- The plan's "at most 16 requests" is 17. **Analytic**: each page after the first re-reads at
  least one boundary row, so 500 + 15 x 499 = 7,985 rows after 16 requests, under 8,000.
- Three comments are now stale or overclaim: `hydrate.ts:13-15` ("the caps never grow"),
  `hydrate.ts:39-40` ("the ring domains read their own ring cap"), and `hydrate.ts:42-43` ("a page
  shorter than this can only mean the window is exhausted"; a database error also returns an empty
  page, `history_api.py:1471-1473`, as the plan's own working notes say).
- The two hook tests assert a count through `window.__overlayProbe`. That is the file's existing
  convention and the tests are sensitive, but a count can't see which alerts or their order, which
  is why H survives at the hook level.

## Refuted suspicions

| Suspicion | What I checked | Why it's fine |
|---|---|---|
| The pager can loop | `hydrate.ts:133-153` against `history_api.py:1458-1474` | Every iteration either breaks or adds at least one fresh row, and `all.length < maxRows` bounds it. Mutant P shows the bound is live. |
| The boundary second loses or doubles rows | `lib/historyRow.ts:66-92`; `history_api.py:1130, :1414` | `floor(oldest) + 1` re-reads the whole second; repeats are byte-identical so `historyRowKey` drops them, and `tradeId` drops them again at the merge. A loss needs 500 alerts in one second. |
| A full page can come back short of `limit` and end the window early | `history_api.py:1058-1080, :1462-1470` | Boundary-group completion only adds rows, and 500 rows at about 170 bytes are about 85 KiB against a 240 KiB budget. |
| The short-page stop is unpinned | mutant M, applied | Killed by the existing scroll-back test's request count. |
| Page order corrupts the ring | mutants I and Q, applied | Rows come back ascending and the pager prepends; the merge sorts anyway. |
| A roll week makes pages disagree and drops or loops | `history_api.py:1346-1366`; `feeds/bars/repository.py:316-341` (**analytic**) | Each page resolves its contract over `[since, before)`. A switch between pages returns the other contract's newest rows before the cursor; no path loops, and a short page stops as before. The single request had the one-contract limit already. Not exercised by any test, as the plan says. |
| A hung page wedges `hydrateInFlight` | `services/ws/rpc.ts:9` | Requests time out at 15 s; a later-page timeout breaks the loop and keeps the pages read. |
| A product switch or a roll mid-paging applies stale rows | `useOverlayData.ts:834, :857, :936` | The guard discards on `dataRef.current !== data` or a generation change, and the new effect has its own `hydrateInFlight`. The old pager runs on for its remaining requests and its result is dropped, which D-F accepted. |
| A reconnect during an in-flight extension is lost | `useOverlayData.ts:760-766, :855-862` | `hydratePendingForward` carries it; unchanged by the range. |
| The server rate-limits the extra requests | grep over `src/booksmart/websocket` | The only limiter is the login limiter (`server.py:1410`). |
| `Set` identity differs from the old `===` | `hydrate.ts:216-221` | Same strictness for strings and numbers; duplicates inside one batch are dropped as before. |
| 4,151 marks in view make hover slow | `overlays/hitIndex.ts:83-86` | `pickHit` is one linear pass per pointer move. |
| The red commit edited an existing assertion | `git diff e893c533..1e307ef8` | Its only deleted lines are the two import lines Step 1b names. |
| Scope nobody asked for | the green diff | Three files, every hunk is a Step 2 edit. `maxRows` has one user, which D-G and Step 2b chose over a second code path. |

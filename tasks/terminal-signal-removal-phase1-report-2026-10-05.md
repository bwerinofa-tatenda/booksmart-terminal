STATUS: done
LAST UPDATED: 2026-10-05T01:21:48Z (pasted from `[DateTime]::UtcNow` after the last closing check; the commit followed within two minutes)
DONE: 1R `c1c138df9afaa7d91a07f3dc4119afd2691dd764` test(chart): pin the absence of signal and bias pins (2 files, 27 insertions). 1G `a245908b601f0dfb673927a667547a17b1de9453` feat(chart): remove signal and bias pins (23 files, 177 insertions, 2276 deletions). Items 1 to 15 all applied in 1G.
NEXT: the dispatching session runs `npx tsc -b`, the whole suite, eslint and knip on `a245908b`, and commits this report.
OPEN: no stop fired. Reworded comments and unrun checks are listed under "OPEN detail" below.

## First command

`git -C D:/bs-worktrees/bs-signal-removal rev-parse HEAD` printed `5f2533ac37e01143ec65156ecec54c1e06a73698` (matches the base).

## Red run (1R)

`npx vitest run src/features/chart/OverlayPopover.test.tsx src/store/overlaySettings.test.ts`:
Tests 3 failed | 65 passed (68). Failing assertions, exactly the three the plan names:

- OverlayPopover > the pins gear offers no signal toggle and no bias toggle: `queryByLabelText('Signals')` returned `<input id="ping-sig">`, expected null.
- OverlayPopover > no overlay row or gear button names signals: `queryAllByLabelText(/signal/i)` returned the `ov-gc-pins` input and the `EVENT + SIGNAL PINS settings` button, expected [].
- overlaySettings > drops a stored signals key from the pins gear and keeps the rest of it: `Object.keys(stored.pinsGear)` includes 'signals'.

Commit `c1c138df9afaa7d91a07f3dc4119afd2691dd764`, 2 files.

## Green items (1G)

All edits under `D:\bs-worktrees\bs-signal-removal\frontend\`. Each find text matched; each plan line number held.

| item | file | result |
|---|---|---|
| 1 | `src/store/overlaySettings.ts` | applied |
| 2 | `src/store/overlaySettings.test.ts` | applied |
| 3 | `src/features/chart/OverlayPopover.tsx` | applied |
| 4 | `src/features/chart/OverlayPopover.test.tsx` | applied |
| 5 | `src/features/chart/overlays/data.ts` | applied |
| 6 | `src/features/chart/engine/types.ts` | applied |
| 7 | `src/features/chart/overlays/pins.ts` | rewritten per plan; the plan's check grep printed nothing |
| 8 | `src/features/chart/overlays/hitIndex.ts` | applied |
| 9 | `src/features/chart/markerCardContent.ts` | applied |
| 10 | `MarkerInfoCard.tsx`, `chart.css` | applied; check grep clean |
| 11 | `useMarkerInfo.ts`, `hoveredMark.ts` | applied |
| 12 | `engine/ChartEngine.ts` | applied |
| 13 | `useOverlayData.ts` | applied; the item's check grep printed nothing |
| 14 | `overlays/draw.test.ts` | nine blocks deleted, five kept and edited, imports, helper, literals and comments per plan; `git grep -n -E "signals:\|bias:"` leaves exactly three `bias: false` lines (360, 1552, 1570); no `capsule`, `signal` or `emission` left in the file |
| 14 | `engine/ChartEngine.test.ts` | `describe('a release the capsule covers ...')` and its comment deleted; `BAND_ROW`; band describe retitled; both group tests moved onto a news hit; the check grep (`bias\|capsule\|emission\|BIAS_ROW`) prints nothing |
| 14 | `useOverlayData.test.ts` | contiguous run deleted (doc comment, `EMISSION_NARRATIVE`, the `deriveSignalPins` describe); import and `SignalCard` import removed; check grep prints nothing |
| 14 | `markerCardContent.test.ts` | imports, `signal()` helper, list entry, signal pins describe, bias marks describe and the `meter` expect removed; check grep prints nothing. Helpers `tones`, `harare`, `TS_LATER` and `CLOCK_LATER` still have readers, so none was deleted |
| 14 | `useMarkerInfo.test.tsx` | `biasHit` and the `BiasPinLive` import deleted; two tests deleted; six tests moved to `newsHit` with `NEWS-2`; two titles changed |
| 14 | `MarkerInfoCard.test.tsx` | the three-line comment, the meter test and the note test deleted |
| 15 | `components/KitchenSink.tsx:228`, `DESIGN.md:230` | `Event pins`; the signal-pin clause removed and the sentence closed |

## Closing checks

Run from `frontend/`, one at a time. Expected, then measured:

| command | expected | measured |
|---|---|---|
| `npx vitest run src/features/chart/OverlayPopover.test.tsx src/store/overlaySettings.test.ts` | 26 + 42 = 68 | 68 passed (26 + 42) |
| `npx vitest run src/features/chart/overlays/draw.test.ts` | 99 | 99 passed |
| `npx vitest run src/features/chart/engine/ChartEngine.test.ts` | 149 | 149 passed |
| `npx vitest run src/features/chart/useOverlayData.test.ts src/features/chart/markerCardContent.test.ts` | 16 + 66 = 82 | 82 passed (16 + 66) |
| `npx vitest run src/features/chart/useMarkerInfo.test.tsx src/features/chart/MarkerInfoCard.test.tsx src/features/chart/overlays/hitIndex.test.ts` | 21 + 12 + 14 = 47 | 47 passed (21 + 12 + 14) |
| `git grep -n -i -E "bias\|capsule" -- src/features/chart ':!src/features/chart/OverlayPopover.test.tsx'` | exactly 3 lines, `bias: false` in draw.test.ts | 3 lines: `draw.test.ts` 360, 1552, 1570 |
| `git grep -n -i signal -- ... \| wc -l` equivalent | 15 | 15 (ChartEngine.ts 2, data.ts 4, useOverlayData.ts 1, compose.test.ts 2, compose.ts 1, keyLevels.test.ts 3, keyLevels.ts 1, ChartPage.tsx 1) |

Extra, not in the brief: `npx vitest run src/features/chart src/store` gave 59 files, 1097 tests, all passed.

Not run (the caller's): `npx tsc -b`, the whole `npx vitest run`, eslint, knip, the 2R/2G phases. No mutation table: this phase has no new guard.

## Commits

- 1R `c1c138df9afaa7d91a07f3dc4119afd2691dd764` test(chart): pin the absence of signal and bias pins
- 1G `a245908b601f0dfb673927a667547a17b1de9453` feat(chart): remove signal and bias pins

The pre-commit hook passed both. The message files `e3-msg-1r.txt` and `e3-msg-1g.txt` and this report are untracked, as the brief says.

## OPEN detail

Comment lines I settled myself (rewording by removing the clause; the brief allows it). Plan-prescribed rewordings are not repeated here.

- `src/features/chart/engine/ChartEngine.test.ts`, first group test (near line 2727): the plan's three pairs did not cover "Both band marks push `mark: group`, and both group functions build". Now "The band mark pushes `mark: group`, and the group function builds", since one band mark is left.
- `src/features/chart/engine/ChartEngine.test.ts`, second group test (near line 2749): "a burst that stays one emission long while that emission's conviction is restated" became "a burst that stays one release long while that release's actual figure is restated", because the arrange now restates `actual`.
- `src/features/chart/useMarkerInfo.test.tsx:48`: the `newsHit` doc no longer compares with the bias helper; it now reads "A news tablet hit. The mark is a GROUP keyed on the release's own natural key, and the lead is the member the card prints, so an arm can tell the lead from a later member."

Nothing else is open. No check was skipped except those listed as the caller's.

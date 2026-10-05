STATUS: done
LAST UPDATED: 2026-10-05T01:36:29Z
DONE: 2R red e6c3851e942db4ce2c56a19c23284028a121bb19 (2 files, +36). 2G green fe325c190e46f3d43a8d6f18dcf420abe8ca07f4 (40 files: 11 edited, 29 deleted, 21 insertions, 4932 deletions).
NEXT: dispatching session runs npx tsc -b, the whole suite, eslint and knip on fe325c19.
OPEN:
- intel.css, item 4 (deviation, two spots where the plan's line ranges cut through something that must stay):
  1. Lines 1-4 are ONE comment. Deleting lines 3-8 as written would leave the comment opened on line 1 unterminated and swallow the file. I deleted the sentence about the badge phase class (it named only `.badge.neut.muted`) and closed the comment on line 2 after "(D11). */". Rules `.badge.neut.muted`, `.sig-ok`, `.sig-bad` are gone as the plan says.
  2. Lines 182-185 are `@media (max-width: 1100px) { .br-split {...} .sig-board {...} }`. Deleting 39-185 whole would drop the `.br-split` responsive rule that belongs to BriefsReader (kept lines 10-37 use `.br-split`). I kept the media block with the `.br-split` line only and removed the `.sig-board` line. The check grep (sig|dec|gated|pl) prints 0 lines either way. If the plan meant to drop the responsive rule, remove those three lines.
- intelHistory.test.tsx header comment: besides the quoted replacement, I changed "these cursors ... they read" to singular ("this cursor ... it reads") so the sentence agrees with one domain. Comment lines only.
- sections.ts: the old `chips` held four entries; the plan's replacement array holds two, as written.
- Comment lines still naming signal, bias mark, capsule, board or D482 in the edited files: none reworded beyond the above. `git grep -i` over the edited files shows only test titles and stored-blob literals that name the key as absent, plus the `specialists/` brief-bias code, which is the brief directive's bias and not this removal's.
- Imports removed because my deletes orphaned them: in `IntelPage.tsx` (whole-file replace) `useMemo`, `TimeContext`, `useProductFacts`, `derivedStatus`, `SignalCard`, `useSignalStore`, `GatedAttempts`, `SignalBoard`, `useSignalEvents`, `useSignalRange`; in `intelHistory.test.tsx` `useSignalEvents`; in `App.tsx` `useSignalFeed`. Every other import in those files still has a reader (checked by reading each file; no tsc run, not mine).
- Line endings: the worktree files are CRLF. `Write` of IntelPage.tsx and intel.css left them LF in the working copy; git warns "LF will be replaced by CRLF" and the diff counts only real changes (intel.css: 1 insertion, 151 deletions). Not an edit I could avoid with the tools given.
- Not run, by the brief: npx tsc -b, whole vitest, eslint, knip, headless scripts.
- No stop fired.

## First command

`git -C D:/bs-worktrees/bs-signal-removal rev-parse HEAD` printed `e41a9e7f5aeb1c726bbdac26752dcf4a6cdb33a0` (the Phase 2 base).

## Red run (2R), `npx vitest run src/features/intel/IntelPage.test.tsx src/store/overlaySettings.test.ts`

`Test Files  2 failed (2)`, `Tests  3 failed | 42 passed (45)`. Failures, exactly the three the plan names:

- overlaySettings.test.ts > overlaySettings re-base (defaultsRev) > drops a stored bias key from the pins gear: `AssertionError: expected [ 'absorption', 'sweeps', …(3) ] to not include 'bias'`
- IntelPage.test.tsx > renders the briefs reader and no signal module: `AssertionError: expected <section class="mod" …(2)>…(2)</section> to be null` (at `#m-signals`, line 16)
- IntelPage.test.tsx > keeps the brief chip on the strip and drops the two signal chips: `AssertionError: expected [ 'LATEST BRIEF', 'ACTIVE', …(2) ] to not include 'ACTIVE'`

Commit e6c3851e942db4ce2c56a19c23284028a121bb19: 2 files changed (IntelPage.test.tsx new, overlaySettings.test.ts +9).

## Green items (2G)

| Item | Result |
| --- | --- |
| 1 `IntelPage.tsx` replaced whole | done |
| 2 `BriefsReader.tsx` `span={12}` and the doc comment | done |
| 3 28 `git rm` under `features/intel/` plus `store/signals.ts` | 29 deletions in the commit; what is left in `features/intel/` is `BriefsReader.tsx`, `format.ts`, `intel.css`, `intelHistory.test.tsx`, `IntelPage.test.tsx`, `IntelPage.tsx`, `parseBrief.test.ts`, `parseBrief.ts`, `useBriefs.ts`, `specialists/` (the plan's list, no more, no less) |
| 4 `intel.css` | done with the two deviations under OPEN; `git grep -n -E "\.(sig\|dec\|gated\|pl)-" -- src/features/intel/intel.css` printed nothing |
| 5 `format.ts` lines 1-11 | done; file starts at the `ageLabel` doc comment |
| 6 `intelHistory.test.tsx` | import, three tests and header done; 3 tests left |
| 7 `App.tsx` | import, comment, `useSignalFeed(...)` line, blank line, `facts` destructure done |
| 8 `sections.ts` and `products/format.test.ts` comment | done |
| 9 `overlaySettings.ts` and its test | `git grep -n -i "bias" -- src/store/overlaySettings.ts` printed nothing; the `fills bias with false` test deleted, the `sizeMode` expectation swapped in |
| 10 `draw.test.ts` | three `bias: false` removed; `git grep -n -i "bias" -- src/features/chart ':!src/features/chart/OverlayPopover.test.tsx'` printed nothing |

## Closing checks

- `npx vitest run src/features/intel`: 9 files passed, 97 tests passed. `IntelPage.test.tsx` 2, `intelHistory.test.tsx` 3, `parseBrief.test.ts` 14, the rest under `specialists/` (FusionStrip 10, PanelNow 4, CycleTimeline 18, useSpecialistCycles 13, specialistCycle 28, SpecialistsPage 5). The stderr line in SpecialistsPage is a test's own expected error log.
- `npx vitest run src/store/overlaySettings.test.ts src/features/chart/OverlayPopover.test.tsx src/features/chart/overlays/draw.test.ts`: 42 + 26 + 99 = 167 passed.
- `git grep -n -E "store/signals|useSignal|SignalBoard|GatedAttempts" -- src ':!src/services' | wc -l`: 0.
- Extra grep over `src` for `signalCard|gatedAttempt|useGatedAttempts|DecisionPanel|PlacementSection|placementPath|dayLabel|derivedStatus|parseSignalCard`: only two comment lines under `src/services` (`mock/fixtures/events.ts:413`, `mock/history.ts:114`, Phase 3's) and an unrelated local `dayLabel` in `flow/modules/SessionCvdModule.tsx`. No importer of a deleted module is left.
- `git status --short` before the green commit listed only the 11 edited files, the 29 deletions, and as untracked this report and the message files.

## Commits

- Red: `e6c3851e942db4ce2c56a19c23284028a121bb19`, `test(intel): pin an intel page with no signals`, 2 files.
- Green: `fe325c190e46f3d43a8d6f18dcf420abe8ca07f4`, `feat(intel): remove the signal board and its feed`, 40 files.

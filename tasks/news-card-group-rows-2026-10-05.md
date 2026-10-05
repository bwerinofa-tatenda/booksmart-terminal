# News card: every release on the bar gets its own rows

```
STATUS: DONE ON MAIN, NOT DEPLOYED. The card change is three commits on `main`, every check of the contract passed, and the decision row is D631. This session runs no deploy. The request, the layout the operator chose, and my readings are in `tasks/operator-rulings.md` (2026-10-05, the news card entry).
LAST UPDATED: 2026-10-05T07:58:02Z, by the dispatching session (`booksmart-terminal-0d`), after the operator's reply to the report.
DONE:
- The read of the card's one source site and its tests on `d0b3a520`; the Premises below.
- The layout question, put to the operator with three previews built from Friday's stored rows, answered at 2026-10-05T07:18:18Z.
- `dab51fa6`: the ruling entry, this plan and the brief. That commit also carries the ruling entry of session `booksmart-terminal-e0` on the 12x delta profile, word for word. e0 appended it directly under mine, so the two were one hunk and the path-scoped commit took both. Nothing was rewritten; e0 was told, and it cites `dab51fa6` for that entry.
- The implementer leg, `sonnet-implementer-high` on the brief, read `dab51fa6` and returned three commits. Its report is `tasks/news-card-group-rows-report-2026-10-05.md`. The branch was rebased onto `main` twice before the merge, across commits under `tasks/` only, so the report's shas map to these: prefactor `c529c32f` is `5b427be8`, red `404a21bf` is `47267a32`, green `bf3085b4` is `3a4bd483`.
- `5b427be8` prefactor (no test edit, 66 passed), `47267a32` red (5 failed, 65 passed, each on the assert the brief names), `3a4bd483` green (70 passed). `main` was fast-forwarded to `3a4bd483`.
- The contract's checks, run by this session at `b931273b`, the branch after its first rebase, whose `frontend/` is the same tree as `3a4bd483`'s: the card's test file 70 passed; `npx tsc -p tsconfig.app.json --noEmit` exit 0; ESLint on the two files exit 0; the whole `npx vitest run` 185 files and 2,529 tests passed; `git diff --stat` over the branch names the two files. I read the whole diff against the brief.
- `1fb393ea`: D631 in `docs/work-inventory.md`.
- The worktree `D:\bs-worktrees\bs-news-card` is removed and the merged branch `news-card-rows` is deleted.
NEXT: nothing for this session. The card changes on the served page at the next `scripts/deploy.ps1`. Session `booksmart-terminal-e0` planned one from `main` for the CME daily break of 2026-10-05, 21:00Z to 22:00Z, and closed at about 11:14Z without running it (updated 2026-10-05T13:11:21Z, pasted). Whether a session runs that deploy is in NEXT item 4 of `tasks/heatmap-and-large-trades-2026-10-04.md`; the change ships with the next deploy from any session. To hold it, revert before that deploy, newest first: D634 (`2bc63abb 3a6c89d9`) and D632 (`03ba3e80 ace79991`) sit on top of it now, then `3a4bd483 47267a32 5b427be8`.
DECIDED:
- The change went onto `main` ahead of e0's deploy, and the operator was told in the same turn. The go covers the code and not a deploy, so this session runs none. Landing on `main` is the step this plan named when the go was given, and it leaves the operator the hours to the daily break to hold the change.
- The layout: under each release after the lead, its numbers row, its toned surprise row, and its state row. Operator went with a decision I recommended (D298); the other two options are in `## Decisions`.
- The design decisions N1 to N6 in `## Decisions` (mine).
- This plan was written by the dispatching session on Opus 5.5, not by a planner leg: the one function and its tests were already read in this session to build the previews.
- Review need check: no review leg. The change is one pure function that maps a mark to rows of text, with no I/O and no state; the red and green pair shows the whole behaviour; one revert undoes it. The dispatching session reads the diff against the brief and runs the gates.
- The mutation routine doesn't run: the card is not on the signal path, risk and sizing, or data integrity, so the committed red and green pair is the bar.
- The implementer is `sonnet-implementer-high`. The dispatching session keeps the type check, the whole vitest run, and ESLint on the two files.
- No deploy by this session. The card changes on the served page at the next `scripts/deploy.ps1`.
- No cap on the list (N6) is accepted: the operator, 2026-10-05T07:48:17Z, "no cap is fine" (`tasks/operator-rulings.md`). The trigger for a cap stays.
OPEN:
- Whether the change ships with e0's deploy is the operator's to stop. Without a word from the operator, it ships. The operator's reply of 2026-10-05T07:48:17Z asked for no hold.
- Ruled 2026-10-05T07:48:17Z, and no longer open here: a release where lower is better reads the other way. The work is D632, planned in `tasks/news-card-lower-is-better-2026-10-05.md`.
```

## CONTRACT

**FROZEN:** 2026-10-05

Deliverables.

1. On the hover card of a news mark that holds more than one release, each release after the lead
   prints, under its own time and name line, the rows the lead prints under its level line: the
   numbers row (`Actual · Fc · Prev`, present fields only), the surprise row with its tone, and the
   state row (`awaiting print` or `no print recorded`).
2. A card for a mark that holds one release reads as it does today. On a group's card, the label,
   the accent, the time, the lead's rows, and the `+N more this bar` line read as they do today.

The checks that decide done.

- The prefactor commit touches no test file, and the 66 tests of `markerCardContent.test.ts` pass
  on it.
- The red commit, alone, fails exactly the 5 tests the brief names, each on the assert it names.
- After the green commit, `npx vitest run src/features/chart/markerCardContent.test.ts` reports
  70 passed.
- `npx tsc -p tsconfig.app.json --noEmit` exits 0, and the whole `npx vitest run` shows no failure.
- `git diff --stat` over the branch names two files: `markerCardContent.ts` and its test.

Anti-goals.

- No change to which release leads (`newsGroups` in `overlays/pins.ts`), to the tablet, or to its
  count badge.
- No currency and level line under a release after the lead. The operator passed over that option.
- No change to `parseRelease`, to `newsStateAt`, or to the wording of any row the card has today.
- No cap on how many releases a card lists, no CSS change, and no change to the card's placement.
- No deploy by this session.

## Premises

Read on `d0b3a520` on 2026-10-05, unless a row says otherwise.

| # | Claim | Label | Evidence |
| --- | --- | --- | --- |
| P1 | One source site builds the news card: the `case 'news'` block of `markerCardContent`. | measured | `frontend/src/features/chart/markerCardContent.ts:145-182`; a grep for `more this bar` over the repo finds that one source line and its test |
| P2 | A release after the lead prints its time and its name, and nothing else. | measured | `markerCardContent.ts:175-178` |
| P3 | The lead's numbers row, surprise row and state row are built inline in that block, so the rows of a second release can't be built without moving that code. | measured | `markerCardContent.ts:159-171` |
| P4 | The group reaches the card already ordered: High release, then headline, then Medium, then earliest, then by name. | measured | `overlays/pins.ts:351-366` (`newsGroups`, `newsKindRank`) |
| P5 | Friday's 12:30 UTC bar holds three High releases with numbers: Average Hourly Earnings m/m (0.1%, 0.3%, 0.3%), Non-Farm Employment Change (29K, 89K, 133K) and Unemployment Rate (4.2%, 4.1%, 4.1%), as actual, forecast, previous. | measured | `select id, event_time, title, impact, actual, forecast, previous from booksmart_data.news_items where id between 3481 and 3483`, run 2026-10-05 |
| P6 | By P4 and P5, Average Hourly Earnings leads that card, and the other two print no numbers. | mechanism | The three share a kind and a minute, so the name decides; not read off the chart in this session |
| P7 | The largest count of releases stored at one minute is 4, on three days. | measured | `select event_time, count(*) from booksmart_data.news_items group by 1 order by 2 desc limit 8`, run 2026-10-05 |
| P8 | A mark can hold more releases than P7: marks within 11 px of each other merge, so zooming out merges neighbouring bars. | measured | `overlays/pins.ts:336-348` (`NEWS_CLUSTER_PX`) |
| P9 | A card taller than the plot is clipped at the bottom, and its top stays inside. | measured | `useMarkerInfo.ts:74-75` caps the host at the plot; `chart.css:413` is `overflow: hidden`; `cardPlacement.ts:43-47` clamps the low edge last |
| P10 | A Medium release never gets a state row, and a headline has no numbers. | measured | `overlays/pins.ts:83-89` (`newsStateAt`); `markerCardContent.ts:152-153` |
| P11 | `markerCardContent.test.ts` holds 66 tests and all pass. | measured | `npx vitest run src/features/chart/markerCardContent.test.ts` at `d0b3a520`, 2026-10-05T07:14:58Z, with both files clean in the tree |
| P12 | The surprise row compares the two numbers only, so Unemployment Rate at 4.2% against 4.1% reads `beat fc by 0.1pp` in green. | measured | `markerCardContent.ts:50-65` (`parseRelease`); the wording and the tone are operator rulings 15 and 16 of `tasks/news-mark-plan.md` |

## Decisions

The layout is the operator's choice among three options I put, and the first was my recommendation.
The rest are mine.

- **The layout.** Under each release after the lead: the numbers row, the surprise row, the state
  row. Friday's card then reads, top to bottom: the label; `USD · High`; the lead's numbers; the
  lead's surprise; `+2 more this bar`; then for each other release its time and name, its numbers,
  and its surprise; then the card's time. That is 12 lines, and 15 on a bar of four releases (P7).
  Passed over: the numbers row alone (the lead would stay the only release with a coloured verdict),
  and a full block with a currency and level line under every release (14 and 18 lines).
- **N1, one builder for both.** A module-private function, `releaseRows`, returns the rows that
  describe one release under its heading: numbers, surprise, state. The lead and every other release
  call it, so the two can't drift apart. Rejected: a second copy of the three rows inside the loop.
- **N2, the level line stays with the lead.** `releaseRows` doesn't build it. This is the anti-goal.
- **N3, a headline stays one line.** `releaseRows` returns nothing for a headline. A headline that
  leads keeps its `FF breaking news` row; a headline after the lead keeps its time and title.
- **N4, one clock read per card.** The card reads the clock once and judges every release against
  that instant. Rejected: one read per release, which can put two releases either side of the grace
  boundary on one card.
- **N5, the count line stays.** `+N more this bar` still separates the lead from the rest, and its
  wording doesn't change. Whether it is still needed once every release prints its rows is a wording
  question for the operator, and nobody asked it.
- **N6, no cap.** The card lists every release, as it does today. Before this change a card grew by
  one line per release; now it grows by up to four. A card taller than the plot is clipped at the
  bottom (P9). Trigger for a cap: a clipped news card seen on the chart.

## Steps

The brief, `tasks/news-card-group-rows-brief-2026-10-05.md`, carries the detail. Three commits on
the branch `news-card-rows`, in this order.

1. **Prefactor.** Extract `releaseRows` in `markerCardContent.ts` and have the lead call it. No
   behaviour change and no test file edit. Verify: the 66 tests pass.
2. **Red.** In `markerCardContent.test.ts`, rewrite the one test that pins the old tail and add four
   tests. Verify: 5 failed and 65 passed, each failure on the assert the brief names.
3. **Green.** Each release after the lead gets `releaseRows` under its time and name line, and the
   comment that says "One line each" is corrected. Verify: 70 passed.

Then, by the dispatching session, in the worktree: the type check, the whole vitest run, ESLint on
the two files, and the read of the diff. Then the branch goes onto `main` and is pushed.

## Risks

- A peer session has uncommitted edits under `frontend/src/features/chart/` in the main tree
  (`OverlayPopover.tsx` and its test, 2026-10-05T07:18Z). The work runs in its own worktree, and it
  touches neither file.
- `main` moves while the leg runs. The branch is brought up to `main` before the gates, so the gates
  read the tree that lands.

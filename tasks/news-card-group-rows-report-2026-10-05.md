# Report: news card rows for every release

STATUS: complete, three commits on `news-card-rows`
LAST UPDATED: 2026-10-05 (after step 3)
DONE: step 1 `c529c32f`, step 2 `404a21bf`, step 3 `bf3085b4`
NEXT: caller review and merge; tsc and the whole vitest run are the caller's
OPEN: none

First check: `git rev-parse HEAD` printed `dab51fa62313ed805ae4abb923d571eda3e45aad`, `status --porcelain` printed nothing, branch `news-card-rows`.

| Step | Command | Summary line | Commit |
| --- | --- | --- | --- |
| 1 prefactor | `npx vitest run src/features/chart/markerCardContent.test.ts` | `Tests  66 passed (66)` | `c529c32f` (1 file changed) |
| 2 red | same | `Tests  5 failed | 65 passed (70)` | `404a21bf` (1 file changed) |
| 3 green | same | `Tests  70 passed (70)` | `bf3085b4` (1 file changed) |

## Step 2: first assert line of each failure

| Test | Failing assert | Reason |
| --- | --- | --- |
| R1 `counts the rest of the bar, and gives each release its own rows` | `markerCardContent.test.ts:636` `expect(r.slice(r.indexOf('+2 more this bar') + 1)).toEqual([...` | tail held only `PPI m/m` and the headline line |
| R2 `tones each release's surprise by its own numbers` | `:649` `expect(t.filter(...)).toEqual([['bull'], ['bear']])` | received `[['bull']]` |
| R3 `prints every release's numbers and surprise whichever one leads` | `:675` `expect(text(card(a, b, c)), 'Average Hourly Earnings leads').toEqual(all)` | rows of the two non-lead releases missing; the first failure stops the test, so the `Unemployment Rate leads` order was not reached in the red run |
| R4 `says a release after the lead is awaited, then never seen` | `:683` `expect(early.slice(...)).toEqual([...` | tail held only `PPI m/m` |
| R5 `adds no state row under a Medium release after the lead` | `:704` `expect(early.slice(...)).toEqual([...` | tail held only `ISM Services PMI` |

## End state

```
bf3085b4 feat(chart): give each news release its own rows
404a21bf test(chart): pin each release's rows on a news card
c529c32f refactor(chart): extract the news release rows
dab51fa6 tasks: plan the news card's rows for every release
```

`git status --porcelain` printed nothing.

## Differences from the brief

- R3 uses `expect(...).toEqual(expect.arrayContaining([...]))` with a message as the second argument of `expect`, as the brief asked ("each of the two expect calls a message").
- R4 and R5 slice the tail inline in each assert, since the brief allows no new helper.
- `releaseRows` is typed with `import type { NewsPinLive } from './overlays/data'`, added to the imports.

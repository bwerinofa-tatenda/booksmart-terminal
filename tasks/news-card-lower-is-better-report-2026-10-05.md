STATUS: complete, both commits made
LAST UPDATED: 2026-10-05, after step 2
DONE: step 1 red tests 1d4a0eb0; step 2 change 6f6f7f44
NEXT: caller's gates (tsc -b, whole vitest run); nothing left for the implementer
OPEN: none that changes a result; one brief typo, see "Differed from the brief"

Base check: `git rev-parse HEAD` printed f38bef2c4101661aeaa995f7f66aa1f515e0847c, `status --porcelain` empty, branch news-lower-is-better.

| Step | Command | Summary line | Commit |
| --- | --- | --- | --- |
| 1 red | `npx vitest run src/features/chart/markerCardContent.test.ts` (from `frontend`) | `Tests  4 failed \| 69 passed (73)` | 1d4a0eb0 `test(chart): pin the lower-is-better news releases` (1 file changed) |
| 2 green | same command | `Tests  73 passed (73)` | 6f6f7f44 `fix(chart): read lower as better on jobless releases` (1 file changed) |

## Step 1: first assert line of each failure

| Test | First assert line |
| --- | --- |
| L1 `prints every release's numbers and surprise whichever one leads` | `AssertionError: Average Hourly Earnings leads: expected [ 'USD · High', ...(9) ] to deeply equal ArrayContaining{...}`; received `beat fc by 0.1pp` where `missed fc by 0.1pp` was expected (test file line 675) |
| L2 `reads a print above forecast as a miss where lower is better` | `AssertionError: Unemployment Rate: expected 'beat fc by 0.1pp' to be 'missed fc by 0.1pp'` (line 688) |
| L3 `reads a print below forecast as a beat where lower is better` | `AssertionError: Unemployment Rate: expected 'missed fc by 0.1pp' to be 'beat fc by 0.1pp'` (line 702) |
| L4 `takes the beat side from its caller when lower is better` | `AssertionError: expected { text: 'beat fc by 0.1pp', ...(1) } to deeply equal { text: 'missed fc by 0.1pp', ...(1) }` (line 786) |

All four match the brief's reasons.

## End state

`git log --oneline -3`:

```
6f6f7f44 fix(chart): read lower as better on jobless releases
1d4a0eb0 test(chart): pin the lower-is-better news releases
f38bef2c tasks: plan the lower-is-better news card reading
```

`git status --porcelain` in the worktree: empty.

## Differed from the brief

- The brief names the message files `lb-msg-1-red.txt` and `lb-msg-2-green.txt`; the scratchpad holds
  `nlb-msg-1-red.txt` and `nlb-msg-2-green.txt` (no `lb-` files exist). I used the `nlb-` files as
  they are, since they are the matching messages.
- L2 and L3 build their three cards in a loop over a case list inside one test, rather than three
  separate statements. Each `expect` carries the release's name as its message. No helper added.
- Not run: `npx tsc -b`, whole `npx vitest run`, ruff (all outside the brief).

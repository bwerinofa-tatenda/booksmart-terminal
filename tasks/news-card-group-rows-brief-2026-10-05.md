# Brief: every release on a news card gets its own rows

One change to the chart's hover card for a news mark, in three commits on the branch
`news-card-rows`. The plan is `tasks/news-card-group-rows-2026-10-05.md`; you don't need to read it.

## Where you work

- Worktree: `D:\bs-worktrees\bs-news-card`, branch `news-card-rows`. The dispatch line gives the
  base sha; `git -C "D:\bs-worktrees\bs-news-card" rev-parse HEAD` must print it, and
  `git -C "D:\bs-worktrees\bs-news-card" status --porcelain` must print nothing.
- Shell: PowerShell. Run vitest from `D:\bs-worktrees\bs-news-card\frontend`.
- You may edit two files and no others:
  `frontend/src/features/chart/markerCardContent.ts` and
  `frontend/src/features/chart/markerCardContent.test.ts`.
- The worktree is outside your working directory, so `Read` a file before you `Edit` it.
- `frontend\node_modules` is a link into another tree. Don't write under it and don't run
  `npm install`.
- The host is short of memory. Run only the commands this brief names.

## Why

A news mark stands for every release on its bar. Its card prints the numbers of the first release
only, and lists the others by time and name. On the payrolls bar of 2026-10-02 three High releases
share a minute, the tie goes to the first name in the alphabet, and so the card prints Average
Hourly Earnings in full and leaves the numbers of Non-Farm Employment Change off.

The operator chose the fix on 2026-10-05: below its time and name, every release after the lead
prints its own numbers, its own surprise, and its own state.

## The card after the change

For the payrolls bar, top to bottom. The label and the last line are not rows; they are the
card's `label` and `time`.

| Line | Text | Tone |
| --- | --- | --- |
| label | `Average Hourly Earnings m/m` | |
| row | `USD · High` | |
| row | `Actual 0.1% · Fc 0.3% · Prev 0.3%` | |
| row | `missed fc by 0.2pp` | bear |
| row | `+2 more this bar` | |
| row | `<time> Non-Farm Employment Change` | |
| row | `Actual 29K · Fc 89K · Prev 133K` | |
| row | `missed fc by 60K` | bear |
| row | `<time> Unemployment Rate` | |
| row | `Actual 4.2% · Fc 4.1% · Prev 4.1%` | |
| row | `beat fc by 0.1pp` | bull |
| time | `<time>` | |

## Decisions already taken

1. One module-private function, `releaseRows`, builds the rows under a release's heading. The lead
   and every other release call it. Don't write the three rows a second time inside the loop.
2. `releaseRows` takes the release and the clock in epoch seconds, and returns rows in this order:
   - the numbers row, built as the lead's is today: `Actual`, `Fc` and `Prev`, each only when the
     field is present, joined as today, and no row when all three are absent;
   - the surprise row, when `parseRelease` returns a span for the actual and the forecast;
   - one state row from `newsStateAt`: `awaiting print` for `scheduled`, `no print recorded` for
     `noprint`, and no row for the other states.
3. For a headline, `releaseRows` returns no rows. A headline that leads keeps its
   `FF breaking news` row, built where it is today. A headline after the lead stays one line.
4. The currency and level line (`USD · High`) stays with the lead. No release after the lead gets
   one.
5. The card reads the clock once, and passes that one value to every `releaseRows` call.
6. `+N more this bar` stays, with its wording, between the lead's rows and the others.
7. The card's `label`, `accent` and `time` don't change. `parseRelease` and `newsStateAt` don't
   change. No wording of an existing row changes.

The type of a release is `NewsPinLive`, exported from `overlays/data.ts`.

## Step 1: the prefactor, committed alone

File: `markerCardContent.ts` only. Don't touch the test file in this step.

Add `releaseRows` above `markerCardContent`, with a one-line docstring, and have the lead's block
in `case 'news'` call it in place of the code it replaces. The clock read moves to one local in
that block (decision 5). The loop over the other releases doesn't change in this step.

The card must read exactly as it did. Verify:

```powershell
Set-Location "D:\bs-worktrees\bs-news-card\frontend"
npx vitest run src/features/chart/markerCardContent.test.ts
```

Expected: `Tests  66 passed (66)`. If a test fails, the move changed behaviour: fix the move, not
the test.

Commit `markerCardContent.ts` alone, with the message file named under "Commits".

## Step 2: the red tests, committed alone

File: `markerCardContent.test.ts` only. All five tests are in the `describe` block named
`markerCardContent - news marks (news-mark plan A.0)`, and they use its helpers as they are:
`econ`, `headline`, `card`, `at`, `clockAt`, `GRACE_S`, and the file's `text`, `tones`, `TS` and
`CLOCK`. Add no helper.

"The tail" below means the rows of `text(card(...))` after the `+N more this bar` row, as the
test being rewritten already takes them.

**R1, a rewrite.** The test named `counts the rest of the bar and names them, one line each`
becomes `counts the rest of the bar, and gives each release its own rows`.

- Clock: `at(TS + 1)`.
- Members, in order: `econ()`; an `econ` with `ts: TS + 60`, `name: 'PPI m/m'`, `actual: '227K'`,
  `forecast: '230K'`, `previous: '215K'`; `headline()`.
- It still asserts that the rows contain `+2 more this bar`.
- The tail equals exactly these four rows, in order:
  1. `${clockAt(TS + 60)} PPI m/m`
  2. `Actual 227K · Fc 230K · Prev 215K`
  3. `missed fc by 3K`
  4. `${CLOCK} Fed speaker crosses the wires`
- Keep the point of the comment that is there today: the whole tail is compared, because the lead
  must not be named again in it.

**R2, new.** Name: `tones each release's surprise by its own numbers`.

- Clock: `at(TS + 1)`.
- Members: `econ()`; an `econ` with `name: 'PPI m/m'`, `actual: '227K'`, `forecast: '230K'`,
  `previous: '215K'`.
- Assert: the rows of `tones(card(...))` that hold any tone, in order, equal `[['bull'], ['bear']]`.

**R3, new.** Name: `prints every release's numbers and surprise whichever one leads`.

- Clock: `at(TS + 1)`.
- Three members, each an `econ` with these fields:

  | | `name` | `actual` | `forecast` | `previous` |
  | --- | --- | --- | --- | --- |
  | a | `Average Hourly Earnings m/m` | `0.1%` | `0.3%` | `0.3%` |
  | b | `Non-Farm Employment Change` | `29K` | `89K` | `133K` |
  | c | `Unemployment Rate` | `4.2%` | `4.1%` | `4.1%` |

- For the order a, b, c and again for the order c, b, a, assert that the card's rows contain all six
  of these (use `expect.arrayContaining`):
  `Actual 0.1% · Fc 0.3% · Prev 0.3%`, `missed fc by 0.2pp`, `Actual 29K · Fc 89K · Prev 133K`,
  `missed fc by 60K`, `Actual 4.2% · Fc 4.1% · Prev 4.1%`, `beat fc by 0.1pp`.
- Give each of the two `expect` calls a message that names the release that leads, so a failure
  says which order broke.

**R4, new.** Name: `says a release after the lead is awaited, then never seen`.

- Members: `econ()`; an `econ` with `name: 'PPI m/m'`, `actual: null`.
- At `at(TS + 1)` the tail equals, in order: `${CLOCK} PPI m/m`; `Fc 0.1% · Prev 0.1%`;
  `awaiting print`.
- At `at(TS + GRACE_S + 1)` the tail equals, in order: `${CLOCK} PPI m/m`; `Fc 0.1% · Prev 0.1%`;
  `no print recorded`.

**R5, new.** Name: `adds no state row under a Medium release after the lead`.

- Members: `econ()`; an `econ` with `name: 'ISM Services PMI'`, `medium: true`, `actual: null`,
  `forecast: '51.5'`, `previous: '52.0'`.
- At `at(TS + 1)` and again at `at(TS + GRACE_S + 1)` the tail equals, in order:
  `${CLOCK} ISM Services PMI`; `Fc 51.5 · Prev 52.0`.

Put R2 to R5 straight after R1. A test's name carries its intent, so add a comment only where the
reason is not in the name, and keep it to three lines.

Verify the red state:

```powershell
Set-Location "D:\bs-worktrees\bs-news-card\frontend"
npx vitest run src/features/chart/markerCardContent.test.ts
```

Expected: `Tests  5 failed | 65 passed (70)`. The five are R1 to R5, and each fails for this
reason:

| Test | Why it fails before the change |
| --- | --- |
| R1 | the tail holds the two time and name lines only |
| R2 | the toned rows are `[['bull']]` |
| R3 | in both orders, the rows of the two releases that don't lead are missing |
| R4 | the tail holds the time and name line only |
| R5 | the tail holds the time and name line only |

If the count or a reason differs, stop. Paste the summary line and each failure's first assert
line into the report.

Commit `markerCardContent.test.ts` alone.

## Step 3: the change

File: `markerCardContent.ts` only.

In the loop over the releases after the lead, each release's time and name row is followed by the
rows `releaseRows` returns for it. The comment above that loop ends "One line each.", which stops
being true: correct it, in at most three lines.

Verify:

```powershell
Set-Location "D:\bs-worktrees\bs-news-card\frontend"
npx vitest run src/features/chart/markerCardContent.test.ts
```

Expected: `Tests  70 passed (70)`.

Commit `markerCardContent.ts` alone.

## Commits

Three, in the order of the steps. The messages are written and pass the commit-message gate; use
each file as it is. `<pad>` is
`C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\3653297c-a0ac-4ec3-a758-d4537913fdbf\scratchpad`.

| Step | Message file | Path to commit |
| --- | --- | --- |
| 1 | `<pad>\ncr-msg-1-prefactor.txt` | `frontend/src/features/chart/markerCardContent.ts` |
| 2 | `<pad>\ncr-msg-2-red.txt` | `frontend/src/features/chart/markerCardContent.test.ts` |
| 3 | `<pad>\ncr-msg-3-green.txt` | `frontend/src/features/chart/markerCardContent.ts` |

The form, from the worktree's root:

```powershell
Set-Location "D:\bs-worktrees\bs-news-card"
git commit --only -F "<message file>" -- <path>
```

After each commit, read the stat line: it must say `1 file changed`.

## What you do not do

- No edit outside the two files. No change to `overlays/pins.ts`, `MarkerInfoCard.tsx`,
  `useMarkerInfo.ts`, `cardPlacement.ts` or `chart.css`.
- No whole `npx vitest run`, no `npx tsc`, no `npm run build`, no `npm install`, no Docker
  command, no deploy.
- No `git push`, `git stash`, `git clean`, `git reset`, `git rebase`, merge, or `--no-verify`.
- No attribution line of any kind in a commit message.
- No emoji in code, and no new helper in the test file.

## When to stop

Stop, change nothing more, and report what you saw if:

- the base sha or the clean status of the first check doesn't hold;
- a test count differs from the count this brief states, or a red test fails for another reason;
- a commit hook refuses a commit for a reason you can't fix inside the two files.

## The report

Write it to
`C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\tasks\news-card-group-rows-report-2026-10-05.md`,
and create it before you edit any code. Keep it short:

1. A `STATUS` block at the top: `STATUS`, `LAST UPDATED`, `DONE` (each commit's sha), `NEXT`,
   `OPEN`.
2. A table with one row per step: the command, the summary line it printed, and the commit sha.
3. For step 2, the first assert line of each of the five failures.
4. The output of `git log --oneline -4` and of `git status --porcelain` at the end.
5. Anything that differed from this brief.

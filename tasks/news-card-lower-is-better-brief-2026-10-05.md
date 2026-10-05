# Brief: a release where lower is better reads the other way

One change to the surprise row of the chart's news card, in two commits on the branch
`news-lower-is-better`. The plan is `tasks/news-card-lower-is-better-2026-10-05.md`; you don't need
to read it.

## Where you work

- Worktree: `D:\bs-worktrees\bs-news-lower`, branch `news-lower-is-better`. The dispatch line gives
  the base sha; `git -C "D:\bs-worktrees\bs-news-lower" rev-parse HEAD` must print it, and
  `git -C "D:\bs-worktrees\bs-news-lower" status --porcelain` must print nothing.
- Shell: PowerShell. Run vitest from `D:\bs-worktrees\bs-news-lower\frontend`.
- You may edit two files and no others:
  `frontend/src/features/chart/markerCardContent.ts` and
  `frontend/src/features/chart/markerCardContent.test.ts`.
- The worktree is outside your working directory, so `Read` a file before you `Edit` it.
- `frontend\node_modules` is a link into another tree. Don't write under it and don't run
  `npm install`.
- The host is short of memory. Run only the commands this brief names.

## Why

The card's surprise row compares a release's actual with its forecast, and calls the higher number
the beat, in green. For an unemployment release that is the wrong way round: on 2026-10-02 the
Unemployment Rate printed 4.2% against a forecast of 4.1%, and the card read `beat fc by 0.1pp` in
green.

The operator ruled on 2026-10-05 that a release where a lower number is the better one reads the
other way. The decision row is D632 in `docs/work-inventory.md`.

## The reading after the change

For a release whose name holds `unemployment` or `claimant count`:

| Actual against forecast | Surprise row | Tone |
| --- | --- | --- |
| above | `missed fc by` and the size | `bear` |
| below | `beat fc by` and the size | `bull` |
| equal | `in line with fc` | none |

For every other release, the row reads as it does today: above is the beat and below is the miss.

## Decisions already taken

1. `parseRelease` gets a third parameter, a boolean named `lowerIsBetter` that defaults to `false`.
   With `false` it behaves exactly as it does today, so every call and test with two arguments
   stays as it is.
2. With `true`, the sides swap: a negative difference reads `beat fc by` and the size with the tone
   `bull`, and a positive difference reads `missed fc by` and the size with the tone `bear`. A zero
   difference reads `in line with fc` with no tone, as today.
3. The size, its decimals and its unit are built as they are today. No wording changes.
4. A new module-private function, `isLowerBetter`, takes a release's name and returns whether the
   name holds `unemployment` or `claimant count`, whatever the letter case. Don't export it.
5. `releaseRows` is the only caller of `parseRelease` in the product. It passes
   `isLowerBetter` of the release's name as the third argument.
6. Comments: `isLowerBetter` gets a one-line docstring that cites D632. The last sentence of
   `parseRelease`'s docstring names the rulings behind the wording and the tone; add that the side
   that counts as the beat on a lower-is-better release is D632. Add no other comment.

## Step 1: the red tests, committed alone

File: `markerCardContent.test.ts` only. The tests use the file's helpers as they are: `econ`,
`card`, `at`, `text`, `tones` and `TS`. Add no helper.

L1 to L3 are in the `describe` block named `markerCardContent - news marks (news-mark plan A.0)`.
L4 is in the `describe` block named `parseRelease`.

**L1, one expected row changes.** In the test named
`prints every release's numbers and surprise whichever one leads`, the list of six expected rows
ends with `beat fc by 0.1pp`. That row becomes `missed fc by 0.1pp`. Nothing else in the test
changes.

**L2, new.** Name: `reads a print above forecast as a miss where lower is better`.

- Clock: `at(TS + 1)`.
- Three cards, each `card(econ({ name, actual, forecast }))` with one release:

  | `name` | `actual` | `forecast` | Row 2 text | Row 2 tones |
  | --- | --- | --- | --- | --- |
  | `Unemployment Rate` | `4.2%` | `4.1%` | `missed fc by 0.1pp` | `['bear']` |
  | `Unemployment Claims` | `205K` | `200K` | `missed fc by 5K` | `['bear']` |
  | `Claimant Count Change` | `27.8K` | `8.3K` | `missed fc by 19.5K` | `['bear']` |

- For each card, assert that `text(card)[2]` is the text and that `tones(card)[2]` equals the
  tones. Give each `expect` the release's name as its message, so a failure says which release
  broke. Put the Unemployment Rate card first.

**L3, new.** Name: `reads a print below forecast as a beat where lower is better`.

- Clock: `at(TS + 1)`.
- Three cards, built and asserted as in L2, in this order:

  | `name` | `actual` | `forecast` | Row 2 text | Row 2 tones |
  | --- | --- | --- | --- | --- |
  | `Unemployment Rate` | `4.1%` | `4.2%` | `beat fc by 0.1pp` | `['bull']` |
  | `Unemployment Claims` | `197K` | `200K` | `beat fc by 3K` | `['bull']` |
  | `Claimant Count Change` | `-11.0K` | `6.7K` | `beat fc by 17.7K` | `['bull']` |

Put L2 and L3 straight after the test L1 edits.

**L4, new.** Name: `takes the beat side from its caller when lower is better`. Three assertions, in
this order, each on the whole returned span:

| Call | Returns |
| --- | --- |
| `parseRelease('4.2%', '4.1%', true)` | `{ text: 'missed fc by 0.1pp', tone: 'bear' }` |
| `parseRelease('197K', '200K', true)` | `{ text: 'beat fc by 3K', tone: 'bull' }` |
| `parseRelease('4.1%', '4.1%', true)` | `{ text: 'in line with fc' }` |

Put L4 last in the `parseRelease` block. `parseRelease` doesn't declare a third argument yet. The
test still runs, because vitest doesn't check types; the type check fails on this commit, and that
is expected.

A test's name carries its intent, so add a comment only where the reason is not in the name, and
keep it to three lines.

Verify the red state:

```powershell
Set-Location "D:\bs-worktrees\bs-news-lower\frontend"
npx vitest run src/features/chart/markerCardContent.test.ts
```

Expected: `Tests  4 failed | 69 passed (73)`. The four are L1 to L4, and each fails for this reason:

| Test | Why it fails before the change |
| --- | --- |
| L1 | Unemployment Rate reads `beat fc by 0.1pp`, so `missed fc by 0.1pp` is not among the rows |
| L2 | the Unemployment Rate card reads `beat fc by 0.1pp` |
| L3 | the Unemployment Rate card reads `missed fc by 0.1pp` |
| L4 | the third argument is ignored, so the first call returns `beat fc by 0.1pp` with `bull` |

If the count or a reason differs, stop. Paste the summary line and each failure's first assert line
into the report.

Commit `markerCardContent.test.ts` alone.

## Step 2: the change

File: `markerCardContent.ts` only. Make decisions 1 to 6 true.

Verify:

```powershell
Set-Location "D:\bs-worktrees\bs-news-lower\frontend"
npx vitest run src/features/chart/markerCardContent.test.ts
```

Expected: `Tests  73 passed (73)`.

Commit `markerCardContent.ts` alone.

## Commits

Two, in the order of the steps. The messages are written and pass the commit-message gate; use each
file as it is. `<pad>` is
`C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\3653297c-a0ac-4ec3-a758-d4537913fdbf\scratchpad`.

| Step | Message file | Path to commit |
| --- | --- | --- |
| 1 | `<pad>\nlb-msg-1-red.txt` | `frontend/src/features/chart/markerCardContent.test.ts` |
| 2 | `<pad>\nlb-msg-2-green.txt` | `frontend/src/features/chart/markerCardContent.ts` |

The form, from the worktree's root:

```powershell
Set-Location "D:\bs-worktrees\bs-news-lower"
git commit --only -F "<message file>" -- <path>
```

After each commit, read the stat line: it must say `1 file changed`.

## What you do not do

- No edit outside the two files. No change to `overlays/pins.ts`, `overlays/data.ts`,
  `MarkerInfoCard.tsx` or `chart.css`, and nothing under `src/` at the repo's root.
- No change to an existing test other than the one row L1 names.
- No whole `npx vitest run`, no `npx tsc`, no `npm run build`, no `npm install`, no Docker command,
  no deploy.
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
`C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\tasks\news-card-lower-is-better-report-2026-10-05.md`,
and create it before you edit any code. Keep it short:

1. A `STATUS` block at the top: `STATUS`, `LAST UPDATED`, `DONE` (each commit's sha), `NEXT`,
   `OPEN`.
2. A table with one row per step: the command, the summary line it printed, and the commit sha.
3. For step 1, the first assert line of each of the four failures.
4. The output of `git log --oneline -3` and of `git status --porcelain` at the end.
5. Anything that differed from this brief.

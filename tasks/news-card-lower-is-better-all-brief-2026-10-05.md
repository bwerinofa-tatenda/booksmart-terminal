# Brief: the lower-is-better reading goes to inflation and policy rates

One change to which releases the chart's news card reads as lower-is-better, in three commits on
the branch `news-lower-is-better-all`. The plan is
`tasks/news-card-lower-is-better-all-2026-10-05.md`; you don't need to read it.

## Where you work

- Worktree: `D:\bs-worktrees\bs-news-lower-all`, branch `news-lower-is-better-all`. The dispatch
  line gives the base sha; `git -C "D:\bs-worktrees\bs-news-lower-all" rev-parse HEAD` must print
  it, and `git -C "D:\bs-worktrees\bs-news-lower-all" status --porcelain` must print nothing.
- Shell: PowerShell. Run vitest from `D:\bs-worktrees\bs-news-lower-all\frontend`.
- You may edit two files and no others:
  `frontend/src/features/chart/markerCardContent.ts` and
  `frontend/src/features/chart/markerCardContent.test.ts`.
- The worktree is outside your working directory, so `Read` a file before you `Edit` it.
- `frontend\node_modules` is a link into another tree. Don't write under it and don't run
  `npm install`.
- The host is short of memory. Run only the commands this brief names.

## Why

The card's surprise row compares a release's actual with its forecast. Since D632 it reads an
unemployment or claimant count release with the lower number as the better one. A CPI print above
its forecast still reads `beat fc by 0.1pp` in green, and so would a policy rate above its
forecast.

The operator ruled on 2026-10-05: "fix it everywhere the fix applies". The decision row is D634 in
`docs/work-inventory.md`.

## The reading after the change

A release is lower-is-better when its name holds, in any letter case, at least one of these ten:

| Family | The name holds |
| --- | --- |
| Labour, there today (D632) | `unemployment`, `claimant count` |
| Inflation, new | `inflation`, `CPI`, `PPI`, `PCE` |
| Policy rates, new | `funds rate`, `policy rate`, `bank rate`, `refinancing rate` |

For such a release:

| Actual against forecast | Surprise row | Tone |
| --- | --- | --- |
| above | `missed fc by` and the size | `bear` |
| below | `beat fc by` and the size | `bull` |
| equal | `in line with fc` | none |

Every other release reads as it does today: above is the beat and below is the miss. That includes
a name that holds `rate` with none of the four phrases, such as `Capacity Utilization Rate`, and it
includes `Average Hourly Earnings m/m`.

## Decisions already taken

1. In the product file only `isLowerBetter` changes. `parseRelease`, `releaseRows`, and everything
   else stay as they are.
2. `isLowerBetter` returns true when the name holds at least one of the ten, whatever the letter
   case. It is a plain "holds": no whole-word condition. A two-word phrase matches with one space
   between its words, as the feed writes it.
3. `isLowerBetter` stays private to the module. Export nothing new.
4. How the rule is written (one pattern, or a short list) is yours. It stays at `isLowerBetter`.
5. Comments: the one-line docstring of `isLowerBetter` cites D632 and D634. One more comment of at
   most two lines may name the three families, if the rule doesn't say it by itself. Add no other
   comment, and leave `parseRelease`'s docstring as it is.

## Step 1: rename the fixture, committed alone

File: `markerCardContent.test.ts` only. No assert on a reading changes in this step.

Why: the default release of the news tests is `Core CPI m/m`, and two tests borrow `PPI m/m`. After
step 3 both are lower-is-better, and tests about the default reading would become tests about
inflation.

All six edits are in the `describe` block named
`markerCardContent - news marks (news-mark plan A.0)`.

- **F1.** In the `econ` helper, the `key` ends with `Core CPI m/m`. It ends with
  `Core Retail Sales m/m` instead; the rest of the key stays.
- **F2.** In the `econ` helper, the `name` `'Core CPI m/m'` becomes `'Core Retail Sales m/m'`.
- **F3.** In the test `labels an economic release by its own name and never by a direction`, the
  expected label becomes `'Core Retail Sales m/m'`.
- **F4.** In the test `describes the group LEAD, the member the tablet and the tether key on`, the
  expected label becomes `'Core Retail Sales m/m'`, and in its comment the words `the CPI print`
  become `a print`.
- **F5.** In the test `counts the rest of the bar, and gives each release its own rows`, the second
  release's `name` `'PPI m/m'` becomes `'Non-Farm Employment Change'`, and the expected row that
  ends with `PPI m/m` ends with `Non-Farm Employment Change` instead.
- **F6.** In the test `tones each release's surprise by its own numbers`, the second release's
  `name` `'PPI m/m'` becomes `'Non-Farm Employment Change'`.

Leave the test `says a release after the lead is awaited, then never seen` as it is. Its `PPI m/m`
has no actual, so the card builds no surprise row for it.

Verify:

```powershell
Set-Location "D:\bs-worktrees\bs-news-lower-all\frontend"
npx vitest run src/features/chart/markerCardContent.test.ts
```

Expected: `Tests  73 passed (73)`. If the count differs, stop.

Commit `markerCardContent.test.ts` alone.

## Step 2: the red tests, committed alone

File: `markerCardContent.test.ts` only. Five new tests, A1 to A5, in the same `describe` block,
placed in this order straight after the test
`reads a print below forecast as a beat where lower is better`.

Build each one like that test and the one above it. Use the file's helpers as they are (`econ`,
`card`, `at`, `text`, `tones`, and `TS`) and add no helper.

- Clock: `at(TS + 1)`.
- A list of cases in the order given. For each case, one card: `card(econ({ name, actual, forecast }))`.
- For each card, assert that `text(card)[2]` is the row and that `tones(card)[2]` equals the tones.
  Give each `expect` the release's name as its message, so a failure says which release broke.

**A1.** Name: `reads an inflation print above forecast as a miss`. Tones: `['bear']` for every
case.

| `name` | `actual` | `forecast` | Row 2 text |
| --- | --- | --- | --- |
| `Core CPI m/m` | `0.3%` | `0.2%` | `missed fc by 0.1pp` |
| `CPI y/y` | `3.5%` | `3.4%` | `missed fc by 0.1pp` |
| `PPI m/m` | `0.3%` | `0.2%` | `missed fc by 0.1pp` |
| `Core PCE Price Index m/m` | `0.3%` | `0.2%` | `missed fc by 0.1pp` |
| `Prelim UoM Inflation Expectations` | `4.8%` | `4.6%` | `missed fc by 0.2pp` |

**A2.** Name: `reads an inflation print below forecast as a beat`. Tones: `['bull']` for every
case.

| `name` | `actual` | `forecast` | Row 2 text |
| --- | --- | --- | --- |
| `Core CPI y/y` | `2.5%` | `2.6%` | `beat fc by 0.1pp` |
| `Core PPI m/m` | `0.2%` | `0.3%` | `beat fc by 0.1pp` |
| `Core PCE Price Index m/m` | `0.2%` | `0.3%` | `beat fc by 0.1pp` |
| `Prelim UoM Inflation Expectations` | `4.5%` | `4.6%` | `beat fc by 0.1pp` |

**A3.** Name: `reads a policy rate above forecast as a miss`. Tones: `['bear']` for every case.

| `name` | `actual` | `forecast` | Row 2 text |
| --- | --- | --- | --- |
| `Federal Funds Rate` | `4.25%` | `4.00%` | `missed fc by 0.25pp` |
| `BOJ Policy Rate` | `1.00%` | `0.75%` | `missed fc by 0.25pp` |
| `Official Bank Rate` | `4.00%` | `3.75%` | `missed fc by 0.25pp` |
| `Main Refinancing Rate` | `2.90%` | `2.65%` | `missed fc by 0.25pp` |

**A4.** Name: `reads a policy rate below forecast as a beat`. Tones: `['bull']` for every case.

| `name` | `actual` | `forecast` | Row 2 text |
| --- | --- | --- | --- |
| `Federal Funds Rate` | `3.75%` | `4.00%` | `beat fc by 0.25pp` |
| `BOJ Policy Rate` | `0.50%` | `0.75%` | `beat fc by 0.25pp` |
| `Official Bank Rate` | `3.50%` | `3.75%` | `beat fc by 0.25pp` |
| `Main Refinancing Rate` | `2.40%` | `2.65%` | `beat fc by 0.25pp` |

**A5.** Name: `keeps a rate that is no policy rate on the default side`. One case, tones
`['bull']`.

| `name` | `actual` | `forecast` | Row 2 text |
| --- | --- | --- | --- |
| `Capacity Utilization Rate` | `77.5%` | `77.3%` | `beat fc by 0.2pp` |

A5 passes today and after the change. It guards against a rule that takes any name holding `rate`.
One comment of at most two lines may say so.

A test's name carries its intent, so add no other comment.

Verify the red state:

```powershell
Set-Location "D:\bs-worktrees\bs-news-lower-all\frontend"
npx vitest run src/features/chart/markerCardContent.test.ts
```

Expected: `Tests  4 failed | 74 passed (78)`. The four are A1 to A4, and each fails on its first
case for this reason:

| Test | Why it fails before the change |
| --- | --- |
| A1 | the `Core CPI m/m` card reads `beat fc by 0.1pp` |
| A2 | the `Core CPI y/y` card reads `missed fc by 0.1pp` |
| A3 | the `Federal Funds Rate` card reads `beat fc by 0.25pp` |
| A4 | the `Federal Funds Rate` card reads `missed fc by 0.25pp` |

If the count or a reason differs, stop. Paste the summary line and each failure's first assert line
into the report.

Commit `markerCardContent.test.ts` alone.

## Step 3: the change

File: `markerCardContent.ts` only. Make decisions 1 to 5 true.

Verify:

```powershell
Set-Location "D:\bs-worktrees\bs-news-lower-all\frontend"
npx vitest run src/features/chart/markerCardContent.test.ts
```

Expected: `Tests  78 passed (78)`.

Commit `markerCardContent.ts` alone.

## Step 4: show that A5 can fail, with no commit

A5 was never red, so a green run says nothing about it. Do this after the step 3 commit, with
`git status --porcelain` printing nothing.

1. In `markerCardContent.ts`, change the rule so that a name holding `rate` alone counts as
   lower-is-better. Change nothing else.
2. Run the same vitest command. Expected: `Tests  1 failed | 77 passed (78)`, and the failure is A5,
   where the `Capacity Utilization Rate` card reads `missed fc by 0.2pp`.
3. Put the file back:

   ```powershell
   git -C "D:\bs-worktrees\bs-news-lower-all" checkout -- frontend/src/features/chart/markerCardContent.ts
   git -C "D:\bs-worktrees\bs-news-lower-all" status --porcelain
   ```

   The second command must print nothing.
4. Run the vitest command once more. Expected: `Tests  78 passed (78)`.

Put the three summary lines and A5's first assert line in the report. Stop and report if the changed
rule fails another test or fails none.

## Commits

Three, in the order of steps 1 to 3. The messages are written and pass the commit-message gate; use
each file as it is. `<pad>` is
`C:/Users/TATEND~1/AppData/Local/Temp/claude/C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal/3653297c-a0ac-4ec3-a758-d4537913fdbf/scratchpad`.

| Step | Message file | Path to commit |
| --- | --- | --- |
| 1 | `<pad>/all-msg-1-fixture.txt` | `frontend/src/features/chart/markerCardContent.test.ts` |
| 2 | `<pad>/all-msg-2-red.txt` | `frontend/src/features/chart/markerCardContent.test.ts` |
| 3 | `<pad>/all-msg-3-green.txt` | `frontend/src/features/chart/markerCardContent.ts` |

The form, from the worktree's root:

```powershell
Set-Location "D:\bs-worktrees\bs-news-lower-all"
git commit --only -F "<message file>" -- <path>
```

After each commit, read the stat line: it must say `1 file changed`.

## What you do not do

- No edit outside the two files, and nothing under `src/` at the repo's root.
- No change to an existing test other than the six edits of step 1.
- No change to `parseRelease` or to `releaseRows`.
- No whole `npx vitest run`, no `npx tsc`, no `npm run build`, no `npm install`, no Docker command,
  no deploy.
- No `git push`, `git stash`, `git clean`, `git reset`, `git rebase`, merge, or `--no-verify`.
  `git checkout --` is for step 4 only, on the one file, after the step 3 commit.
- No attribution line of any kind in a commit message.
- No emoji in code, and no new helper in the test file.

## When to stop

Stop, change nothing more, and report what you saw if:

- the base sha or the clean status of the first check doesn't hold;
- a test count differs from the count this brief states, or a red test fails for another reason;
- a commit hook refuses a commit for a reason you can't fix inside the two files.

## The report

Write it to
`C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tasks/news-card-lower-is-better-all-report-2026-10-05.md`,
and create it before you edit any code. Keep it short:

1. A `STATUS` block at the top: `STATUS`, `LAST UPDATED`, `DONE` (each commit's sha), `NEXT`,
   `OPEN`.
2. A table with one row per step: the command, the summary line it printed, and the commit sha.
3. For step 2, the first assert line of each of the four failures. For step 4, the three summary
   lines and A5's first assert line.
4. The output of `git log --oneline -4` and of `git status --porcelain` at the end.
5. Anything that differed from this brief.

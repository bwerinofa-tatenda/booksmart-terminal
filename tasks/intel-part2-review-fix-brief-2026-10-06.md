# Intel redesign part 2: fix brief after the code review

You carry out the five fixes below, in order, and nothing else.

## Where you work

- Worktree: `D:\bs-worktrees\bs-intel-part2`, branch `intel-part2`. Start by running
  `git rev-parse --short HEAD` there. It must print `4705c47a`, and `git status --short`
  must print nothing. If either differs, stop and report.
- The review this brief comes from:
  `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\docs\intel-redesign-part2-code-review.md`.
  Read findings B1, m1, m3, and m5 there before you start. Its line numbers are against
  `4705c47a`.
- Your report: `D:\bs-worktrees\intel-part2-fix1-report.md`. Write its STATUS block first and
  update it after each commit, so a stopped run can be continued.

## Rules of this tree

- Use PowerShell. The Bash tool can return nothing on this host.
- Read files with `Read` and search with `Grep`.
- `frontend\node_modules` is a junction into another tree. Never run `npm install`, `npm ci`,
  `npm run build`, or `git clean`.
- Never push, never merge, never touch a file whose name starts with `.env`.
- Touch only the files each fix names. If a fix seems to need another file, stop and report.
- Before every `npx vitest run`, run this and continue only if it prints `0`:
  `@(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*deploy[.]ps1*' }).Count`
- Commits: a lowercase conventional prefix (`fix(intel):`, `test(intel):`, `refactor(intel):`,
  `fix(outlook):`, `test(outlook):`), the summary after the prefix at most 50 characters, the
  subject at most 72, no period at the end, a blank line, then a body wrapped at 72. No em dash,
  no double hyphen in prose, no emoji, no attribution line of any kind. Write the message to a
  file and commit with `git commit -F <file>`. Never pass `--no-verify`; if a hook refuses,
  fix what it names.
- A comment gives a reason that the code can't show, in at most three lines. Default to none.

## Baselines

| Check | At `4705c47a` |
|---|---|
| `npx tsc -p tsconfig.app.json --noEmit --incremental false` in `frontend\` | exit 0 |
| `npx vitest run` (whole) | 192 files, 2,798 tests passed |
| `npm run lint` | exit 1 with 4 errors, in `components/micro/LadderBars.tsx`, `features/chart/MarkerInfoCard.tsx`, `features/chart/MarkerInfoCard.test.tsx`, `features/heatmap/chart/useChartHeatmap.ts` |
| `npm run knip` | exit 1 with 46 entries, 12 of them under `src/features/intel` |

Record the count of `PYTHONPATH=src python -m pytest tests/outlook -q` yourself before fix 5.
In PowerShell that is `$env:PYTHONPATH = 'src'; python -m pytest tests/outlook -q`, from the
worktree's root.

## Fix 1 (review B1): the Cycles grid's day row has no label cell

File: `frontend/src/features/intel/specialists/CycleGrid.tsx`, with its test
`CycleGrid.test.tsx` beside it.

The grid has one label column and 24 close columns. Every row must start with a cell in the
label column. The day row doesn't: the day groups are the first children of the `.itl-tl`
element, so the close header and the six specialist rows are drawn one column to the left.

Two commits.

1. Red, the test alone. One new test in `CycleGrid.test.tsx`: the first child of the grid
   element (the element with class `itl-tl`) is a label cell (class `itl-lab`) with no text,
   and the day groups come after it. Name the test for the behaviour: the day row starts in
   the label column. Run it and confirm it fails because the first child is a day group. Put
   the failing output's assertion line in the report.
2. Green. One empty `<div className="itl-lab" />` before the day groups. Nothing else.

Verify: `npx vitest run src/features/intel/specialists/CycleGrid.test.tsx` passes.

## Fix 2 (review m3): one page assertion passes on either of two texts

File: `frontend/src/features/intel/IntelPage.test.tsx`, the assertion near line 187 that
reads `toHaveTextContent('DEFER')` on the options region.

A deferred finding shows `DEFER` twice: in the vote chip and in the state text. The assertion
is to see the chip.

- Give this test's own finding a state text other than `DEFER`. Do it in this test's
  arrangement. Don't change the shared value in `testFixtures.ts` unless no other way exists,
  and if you do, run the whole of `src/features/intel` and report every test that moved.
- Change the assertion back to `within(<the options region>).getByText('DEFER')`.
- Show the test is sensitive: change the chip's text in `SpecialistCard.tsx` (near line 21)
  in the working tree, run the test, confirm it fails, and restore the file with
  `git checkout -- frontend/src/features/intel/specialists/SpecialistCard.tsx`. Confirm with
  `git status --short` that only the test file is modified before you commit. Report the
  failing line.

One commit, the test file alone.

## Fix 3 (review m5): a comment names a file that doesn't exist

File: `frontend/src/features/flow/regimeTransition.ts`, the comment near line 146.

It points at `lib/units.ts:ageLabel`. That file doesn't exist. Remove the pointer (the
parenthesis that holds it) and leave the rest of the comment as it is. One commit.

## Fix 4: twelve exports that nothing imports

`npm run knip` reports these twelve, and the branch added them all:

| File | Names |
|---|---|
| `frontend/src/features/intel/intelView.ts` | `biasRunAt` (function), `GridDayGroup`, `GridRow` (interfaces) |
| `frontend/src/features/intel/testFixtures.ts` | `iso` (function) |
| `frontend/src/features/intel/outlook/outlookRun.ts` | `OutlookTrigger`, `OutlookStatus`, `OutlookPermission`, `OutlookConfidence`, `OutlookReason`, `OutlookWouldChange`, `OutlookAnswer`, `OutlookFacts` |

For each name: Grep `frontend/src` for it first.

- If the file itself uses it, remove only the word `export`.
- If nothing uses it at all, remove the declaration, and say so in the report.
- If another file does import it, knip is wrong about that name: leave it and report it.

Verify, from `frontend\`:

- the type check command of the baseline table exits 0;
- `npm run knip` lists no line under `src/features/intel`, and 34 entries in all;
- `npx vitest run src/features/intel` passes.

If the type check refuses a name that lost its `export`, put that `export` back, leave the
name, and report it. Don't edit `knip.json`.

One commit.

## Fix 5 (review m1): the bias run does its heavy work on the event loop

Files: `src/booksmart/outlook/loader.py`, `src/booksmart/outlook/service.py`, and tests under
`tests/outlook/`.

Today only the model call runs in a thread. Two other pieces run on the product's event
loop, which also carries the feed:

- in `load_inputs` (`loader.py`), the loop that turns each bar into a row and calls
  `session_fields` for it, over 6,500 to 11,000 bars;
- in `OutlookService._once` (`service.py`), `build(...)` and `sheet.render()`.

The behaviour wanted: both pieces run in a worker thread through `asyncio.to_thread`, and
everything a caller can see stays the same. That includes what `_once` stores when a later
step fails: a run whose model call raises is still stored with its fact sheet and its facts
text, as it is today. Keep the model call in its own `asyncio.to_thread` call, after the
sheet exists, so that property holds without new handling.

In `loader.py`, move the bar loop into one module-level synchronous function and call it
through `asyncio.to_thread`. The database reads stay where they are.

Two commits.

1. Red, tests alone. Two tests, each asserting that the work runs on a thread other than the
   event loop's thread (compare `threading.get_ident()` inside the work with the value read
   in the test's coroutine):
   - for the service: the fact sheet is built off the loop's thread;
   - for the loader: the bar rows are made off the loop's thread.
   Reach the work through the seams the existing tests in `tests/outlook/` already use. Where
   no seam exists, `monkeypatch` the name in the module under test with a wrapper that
   records the thread and calls the real function. Don't assert on any private attribute of
   the service. Each failure message says which piece ran on the loop's thread. Confirm both
   fail for that reason and put the two assertion lines in the report.
2. Green. The change described above, and only it.

Verify, from the worktree's root:

- `$env:PYTHONPATH = 'src'; python -m pytest tests/outlook -q` passes, with your count plus
  two;
- `python -m ruff check --no-cache src/booksmart/outlook tests/outlook` prints
  `All checks passed!`.

Don't run the whole `tests` directory; the dispatching session runs it.

## When you finish

- `git status --short` prints nothing.
- The report lists each commit's short sha with its fix, each verification command with its
  result, every name of fix 4 with what you did to it, and anything you stopped on.
- Stop there. Don't start anything this brief doesn't name.

# Brief: Intel redesign part 2, frontend leg 3 (plan steps 5.25 to 5.32)

You are the implementer for one slice of a planned task. The plan is written and every design
decision is taken. You write the tests and the code that the plan describes, one commit per step,
and you report what happened. You don't redesign anything, and you don't redo anything that is
already committed.

This leg is the six components of the new Intel page: `SpecialistCard` with `VoteChip`,
`FusionLine`, `DeltaCard`, `CandlesCard`, `CycleGrid`, and `BiasCard`. Each one draws what it is
given. None of them reads a store, a data source, or a clock.

## The state you start from

Measured at 2026-10-06T08:40:01Z. Your first two commands check it. Stop and report if either prints
something else.

```
git -C D:\bs-worktrees\bs-intel-part2 log --oneline -4
git -C D:\bs-worktrees\bs-intel-part2 status --porcelain
```

- Worktree `D:\bs-worktrees\bs-intel-part2`, branch `intel-part2`, HEAD `5a01a3bf`.
- `status --porcelain` prints nothing.
- **Steps 5.1 to 5.24 are committed and done.** Don't edit, amend, reorder, squash, or repeat them.
  The caller has read them and has run the type check on them. What they left that you build on:

  - `features/intel/intelView.ts`: the page's models, all pure. A component of this leg draws
    what one of them returns.
  - `features/intel/wording.ts`: every sentence of table W. Each one is a constant or a function.
  - `features/intel/intelTime.ts`: the clock rules. This leg uses `nyHm` and the types `Frame` and
    `Grain`, and nothing else of it.
  - `features/intel/specialists/specialistCycle.ts` and `features/intel/outlook/outlookRun.ts`:
    the types of a finding, a fusion row, the stored cells, and a bias run, with their
    normalizers.
  - `features/intel/testFixtures.ts`: the fixture rows and the fixed clock.
  - The hooks (`useCycleWindow`, `useOutlook`, `useOutlookRun`, `useCadence`), `CadenceSeg`, and
    `testSupport.tsx`. **This leg uses none of them.** Phase 6 joins the hooks to your components.

Your scope is **steps 5.25 to 5.32, in order.** Stop after step 5.32. Phase 6 belongs to another
leg: you don't mount a component in the page, and you don't write a stylesheet.

## Work in small writes

An earlier leg of this task ended inside a step with nothing written. One of its responses spent
its whole output budget on thinking about a test file, and no tool call came out. So:

- **Never plan a whole file in one thought.** Write a file in pieces, and make each piece its own
  tool call. A piece is one helper, or three or four tests, or one part of a component (its head,
  one fold, one row of cells).
- **Don't work the plan's expected values out again.** Every text in the steps' tables was worked
  out when the plan was written. Copy a text from the table into the test. If one is wrong, the
  green step shows it, and "One commit per step" says what to do then.
- **Let the test run do the checking.** For a green step, write one part, run the test file, and
  read which tests pass. Don't reason about every test before you write the first line.

The largest file of this leg is `BiasCard.test.tsx`, with 33 tests. Write `draw` first, then the
tests of the head, then the status line, then the verdict and the two folds, then the states with
no answer.

## Where things are

- The plan: `tasks/intel-redesign-part2-plan-2026-10-05.md` in the worktree. It is 9,076 lines, so
  read it by line range and never whole.
- The mockup: `docs/intel-redesign-mockup.html` in the worktree, 1,077 lines. Where a step of the
  plan cites `:465` or `:895-898`, that is a line range of this file.
- Paths in the plan's phase 5 are under `frontend/src` unless a step says otherwise.

The plan's line numbers for itself, measured on 2026-10-06:

| lines of the plan | what it is |
|---|---|
| 2674 to 2728 | Phase 5's rules and the fixtures table. Binding for every step |
| 3080 to 3131 | What steps 5.19 to 5.32 share. **Read this first, whole.** For this leg: the class names, the chip, the two frame switches, and how a component is found in a test |
| 3281 to 3312 | Step 5.25 |
| 3314 to 3328 | Step 5.26, with its decoration |
| 3330 to 3377 | Step 5.27 |
| 3379 to 3404 | Step 5.28, with its decoration |
| 3406 to 3431 | Step 5.29 |
| 3433 to 3462 | Step 5.30, its decoration, and its layout |
| 3464 to 3504 | Step 5.31 |
| 3506 to 3535 | Step 5.32, with its decoration |
| 510, 559, 652, 678, 687 | Decisions K17, K22, K30, K32, K33. Each is a bullet that starts `- **K17.` |
| 735, 1218, 1238, 1339 | Decisions K36, K47, K48, K55 |
| 904, 907, 908, 912 to 914, 917, 918 | Departures M3, M6, M7, M11 to M13, M16, M17 |
| 963 to 990 | Table W: every sentence a trader reads, W1 to W17 |
| 7985 to 8055 | Note N57: these eight steps checked against the mockup, and the seven corrections |

If a line doesn't hold what this table says, find the identifier with your Grep tool. **`rg` is
not installed on this host**, so don't call it from the shell.

**Where a step and a note disagree, the step is current.** The notes are a dated record and some
are superseded. The steps already hold N57's seven corrections, under "Decoration, with no test".

## How to use the mockup

Before you write a component, read the mockup's lines that its step cites. Take three things from
them: the order of the elements, which element each text sits in, and the class names.

- A class name of the mockup gets the prefix `itl-` (K36): the mockup's `hl` is `itl-hl`.
- **Write every class name whole, as one literal.** Never build one from parts, such as
  `` `itl-${vote}` ``. Phase 6 counts the `itl-` names in these files with a text search, and a
  name that is built at run time isn't found. Pick the literal from a small table or a
  conditional.
- **Carry a class only if the mockup's stylesheet styles it.** The mockup's markup holds two names
  that no rule of its stylesheet names: `bias` at `:341` and `for` at `:359`. Don't write
  `itl-bias` or `itl-for`. Before you write any `itl-` name, find the mockup's name in its
  `<style>` block; a name that isn't there isn't carried.
- Don't copy the mockup's script, its sample data, or its inline styles. The plan's step says
  what the component draws; the mockup shows where.
- The stylesheet is phase 6. A class you write has no rule yet, and that is expected.

## Existing code these steps stand on

Read each file before you write beside it, and match its imports, its naming, and its test style.

| symbol | file under `frontend/src` | what to know |
|---|---|---|
| `Chip` | `components/Chip.tsx` | `{k?, children, className?, onClick?, title?}`. With no `onClick` it is a `span` with the classes `chip num`; `k` is drawn in a child `span` before the value. A vote chip is this component with the side's class |
| `Seg`, `SegOption` | `components/Seg.tsx` | `{options, value, onChange, ariaLabel, className?}`. A `div` with `role="group"` and the label, and one button for each option with `aria-pressed`. An option's `label` is a `ReactNode`, so a glyph can sit in its own `span` inside the label. **`onChange` fires for the pressed option too**; these components pass it through and decide nothing |
| `fmtPrice`, `fmtDeltaFull`, `fmtSigned` | `products/format.ts` | The only number formatters you use. `fmtPrice(v, decimals)` is fixed decimals. `fmtDeltaFull(v)` is signed with thousands separators: `+1,250`, `+0`, and a minus that is U+2212 (`−40`), not a hyphen. `fmtSigned(v, 1)` is `+6.0`, `+0.0`, `−0.3`. Read their handling of null before you rely on it; the plan says where the card draws `—` |
| the test setup | `test/setup.ts` | It defines `Element.prototype.scrollIntoView` as a function that does nothing, because jsdom has none. So `vi.spyOn(Element.prototype, 'scrollIntoView')` works; restore the spy at the end of the test. After each test it runs `cleanup()` |
| `gridModel`, `GridModel` | `features/intel/intelView.ts` | `gridModel({cal, nowS, grain, cycles, runs, truncated})` returns `{columns, dayGroups, rows, spanLine, deferred, rule}`. A column is `{closeS, isNow, label, aria}`, a day group is `{label, span}`, a row is `{label, cells}`, and a cell is `{start, span, vote, aria}`. A cell's `vote` is `'L'`, `'S'`, `'·'`, `'D'`, or null for a blank stretch |
| `biasView`, `BiasInput` | the same | `biasView(input)` returns `{live, shown, glyphs, status, next, since, empty, canGenerate, buttonText}`. `shown` is the lean run drawn or null, and `glyphs` holds a glyph or null under `'30m'` and under `'4h'`. `BiasInput` is `{cal, nowS, frame, runs, selectedCloseS, generating, generatingSinceMs, busyFrame, requestFailed, phase}` |
| `fusionLine` | the same | `fusionLine(fusion)` returns five texts, `{long, short, dominant, dimensions, flow}`. `dominant` is `'L'`, `'S'`, or `'·'` |
| `deltaCount`, `h12Sentence`, `candleVote` | the same | Each takes the stored cells and returns the card's line. The last two return null when the cell they read isn't stored |
| `voteOf`, `Vote`, `FAMILY` | the same | `voteOf(finding)` is the side of one finding. `FAMILY` gives the fact family of a specialist key, and has no entry for `options` |
| the sentences | `features/intel/wording.ts` | `frameLabel`, `noAnswerYet`, `noValidAnswer`, `noValidAnswerOnDemand`, `runDidNotFinish`, `RUN_ON_DEMAND_DID_NOT_FINISH`, `noStoredAnswer`, `NO_READING`, `NO_FUSED_PANEL`, `NO_CELLS`, `DASH`, `LOADING_ANSWER`, `BIAS_QUERY_FAILED`, and more. Read the file's exports before you type a sentence |
| `nyHm` | `features/intel/intelTime.ts` | `nyHm(epochS)` is the New York HH:MM of an epoch second |
| `SpecialistFinding`, `FusionPanel` | `features/intel/specialists/specialistCycle.ts` | A finding holds `specialistKey`, `bias`, `state`, `oneLine`, `primaryLevel`, `primaryLevelRole`, `degraded`, `failureClass`, `deltaCells`, and `candleCells`, among others. Read the two interfaces |
| `DeltaCells`, `CandleCells` | the same | `DeltaCells` is `{timeframes, sessionDelta, sessionPoints}`, and one of its cells is `{tf, delta, points, verdict, belowFloor}`. `CandleCells` is `{timeframes}`, and one of its cells is `{tf, state, flow, lean}` |
| `OutlookRun`, `normalizeRun`, `normalizeLeanRun` | `features/intel/outlook/outlookRun.ts` | A full run is a lean run plus `contract`, `error`, `answer`, and `facts`. `answer` is `{summary, reasons, wouldChange}`; a reason is `{stance, text, facts}`; `facts` is `{head, facts}`, and one fact is `{id, lean, text}`. Each normalizer returns null for a row it can't read |
| the fixtures | `features/intel/testFixtures.ts` | `NY_CAL`, `NOW_S`, `iso(epochS)`, `leanRun(id, frame, closeS, over?)`, `onDemandRun(id, frame, asOfS, over?)`, `fullRun(id, frame, closeS, over?)`, `findingRow(cycleId, atS, key, over?)`, `fusionRow(cycleId, atS, over?)`, `cycleRows(cycleId, atS, over?)`, `cyclesOf(...sets)`, and the four cycles `C0900`, `C1000`, `C1030`, `C1100`. A row builder returns a wire row with snake-case fields; a normalizer makes the stored shape of it |
| the tests of the models | `features/intel/intelView.test.ts` | Its helpers show how a test builds a `gridModel` input and a `biasView` input from the fixtures. Build your `draw` helpers the same way |

More facts:

- **`@testing-library/user-event` isn't installed.** A click is `fireEvent.click`. React's
  `onPointerEnter`, `onPointerLeave`, `onFocus`, and `onBlur` are reached by
  `fireEvent.pointerEnter`, `fireEvent.pointerLeave`, `fireEvent.focus`, and `fireEvent.blur` of
  `@testing-library/react`.
- `@testing-library/jest-dom` is loaded: `toHaveTextContent`, `toHaveClass`, `toBeDisabled`,
  `toHaveAttribute`, and `toBeInTheDocument` work.
- These components need no provider. Render them with `render` of `@testing-library/react`.

## How a test finds things

The plan names what a test looks for by role and name. That decides the markup:

- "The region named by its key" is `getByRole('region', { name: 'svi' })`. A `section` has the
  role `region` only when it has an accessible name, so each card is a `section` with an
  `aria-label`.
- "A list item named by its timeframe" is `getByRole('listitem', { name: '5m' })`: an `li` with an
  `aria-label`, inside a `ul`. "The list named Facts" is a `ul` with `aria-label="Facts"`.
- "The group Cycle frame" and "the group Bias frame" are what `Seg` draws from its `ariaLabel`.
- "The element with the role `status`" is one element with `role="status"`. Each card has at most
  one.
- "The card's text contains X" is `toHaveTextContent('X')` on the region. It joins the text of
  every element inside and collapses white space, so two inline elements with nothing between them
  read as one word. Where the plan gives a phrase with a space in it, such as `4298.5 support` or
  `✓ REWARDED`, the space must be in the markup.
- "X is the whole text of one element" is `getByText('X')`, which matches an element's own text
  exactly. Give that text an element of its own.
- "The region's text ends at X" is a check of the region's `textContent`, trimmed.
- A `rows` number in a table of the plan is a number of tests. A row with 3 is three tests, or one
  `it.each` with three cases. The totals that the verify lines print depend on it.

## The lint refuses some natural React patterns

`frontend/eslint.config.js` loads `eslint-plugin-react-hooks` 7 with its `recommended-latest`
rules, and `eslint-plugin-react-refresh`. Besides the two classic hook rules, they refuse:

- a `setState` call that runs synchronously in an effect's body;
- a read or a write of `ref.current` while the component renders (inside an effect or an event
  handler it is fine);
- an impure call such as `Date.now()` while the component renders;
- a `.tsx` file that exports something that isn't a component.

Write for these from the start:

- **State that must follow a prop is not reset in an effect.** The folds of the BIAS card go back
  to their defaults when the id of the run drawn changes (M17). Give the part that holds the
  folds a `key` of that id, so that React starts its state again, or keep the folds' state
  together with the id it belongs to and compare while rendering. The default of the Facts fold
  depends on the run (open for a run with no answer), so it is computed from the run when the
  state starts.
- **The fact chip's scroll happens after the fold is drawn.** The click handler sets state: the
  Facts fold is open, and which fact is the target. An effect that depends on the target then
  finds the fact's item, calls `scrollIntoView({ block: 'nearest' })` on it, and starts the timer
  of 1,600 ms. The timer's callback may set state, because it doesn't run in the effect's body.
  The effect's cleanup clears the timer.
- **`CycleGrid` has one effect and no state.** The effect sets the wrapper's `scrollLeft` from a
  ref, and it depends on `grain` only.
- **A `.tsx` file exports components only.** A word table or a helper that one component needs
  stays in its file, unexported. `VoteChip` is a component, so `SpecialistCard.tsx` may export it.

Fix a lint finding by changing the code's shape. Never use `eslint-disable`. If you can't make a
file lint clean without changing a behaviour that a test pins, stop and report.

## Notes on the steps

These add to the plan's text. They don't replace it.

### 5.25 and 5.26: the four top cards and the FUSION line

- Step 5.25 adds `finding(key, over?)` to `testFixtures.ts`. Build it from what the file already
  has (`findingRow`, and the functions that the plan's line 3284 names). Don't write a second
  finding by hand.
- One `SpecialistCard` serves the four keys of the top row. The delta card and the candles card
  are their own components (step 5.28).
- With a null finding the card draws its key and `no reading`, and nothing else: no chip, no dash
  for the state.
- A deferred finding is never blank: it draws `DEFER`, its stored state, and its stored sentence.
- The card draws no confidence, no latency, and no `from cache` chip (M3), although the finding
  carries them.
- In the FUSION line the dominant side is a `VoteChip` for long and short. For no side it is the
  word `NONE` in a chip with no side's class.

### 5.27 and 5.28: the delta card and the candles card

- The session cell is the last list item of the delta card and its name is `session`. It shows the
  session's points (K55). The mockup's line 909 is right here; an older text of the plan said the
  cell shows no price change, and the operator overruled that on 2026-10-06.
- A cell is dim (`itl-low`) in exactly three cases: it is under its floor, its verdict is `FLAT`,
  or it has no verdict. These are the cells that `deltaCount` leaves out. `itl-low` and `itl-hl`
  are the only two classes that a test asserts.
- A `FLAT` cell draws the mark `·` and not the word.
- A null delta or a null price change draws `—`, and a null price change draws no ` pts`.
- In the candles card the stored timeframe `daily` is named and drawn as `1d`. The card draws no
  sentence.
- The fine line of each card is given whole in the plan's table (the test 'the fine line explains
  a cell'). Copy it by character.

### Steps 5.29 and 5.30: the grid of the cycles

- `CycleGrid` draws a model and computes nothing about time. Every label, every accessible name,
  and every span comes from `gridModel`. Read `gridModel` and its tests before you write the
  test's helper.
- Under the fixed clock at the grain `30m`, column 21 is the 10:00 close, 1790949600, and column
  23 is the 11:00 close, labelled `NOW`.
- A click on the `NOW` column, or on a cell whose span starts in it, calls `onSelect(null)`. Every
  other click calls `onSelect` with the `closeS` of the first column of the span.
- The region holds 48 buttons under the test's default model. A blank stretch is an empty `div`
  with its span and no class, and it isn't a button.
- The only inline style in this leg is `gridColumn` on a day header and on a cell. It is a count
  taken from the model.
- The scroller's effect has no test, because jsdom lays nothing out. Write it all the same.

### 5.31 and 5.32: the BIAS card

- `BiasCard` reads no clock. Every text that depends on the time is in `view`, which `biasView`
  builds. Read `biasView` and its tests before you write `draw`.
- The test's helper `draw(over?)` is described in the plan's lines 3465 to 3474. Write it once, at
  the top of the test file, and build every test on it.
- The contract chip shows the contract of the run drawn. It falls back to the `contract` prop when
  no run is drawn or the run stored none.
- The frame switch is the existing `Seg` with the `className` `itl-big` (the mockup's `:330`).
  Don't write a second switch.
- A frame button's glyph is part of the button's text: the first button reads `30m▲`. A frame
  with no answered run has no glyph, and its button reads exactly `4H`. The card draws
  `view.glyphs` as given. At a past close `biasView` already reads each frame's glyph from the
  run of that close, so the card decides nothing about it.
- A closed fold doesn't render its body. So `r1` is not in the document after the Reasoning fold
  closes, and `f1` is not in it before the Facts fold opens.
- The byline and the disclaimer are drawn for an answered run only.
- Every sentence comes from `wording.ts`, and every HH:MM that the card formats itself goes
  through `nyHm` of `intelTime.ts`. Don't type a sentence of table W again in the component.
- The three pips are decoration: hide them from the accessibility tree.

## One commit per step

Each step is one commit, in the plan's order. A step marked **R** adds failing tests and no
product code. A step marked **G** adds the product code that makes them pass and doesn't edit the
test's assertions.

For each step:

1. Read the step in the plan, the mockup's lines it cites, and the files it names.
2. Make the change.
3. Run the step's `-> verify:` command from `frontend/` and read its `Test Files` and `Tests`
   lines. For a G step, also run `npx eslint` over the files of the step **and the test files of
   its R step**, which must print nothing, and then the type check of "Commands", which must print
   `tsc_exit=0`. An R step isn't type checked, because its import doesn't resolve yet.
4. Commit only the files of that step, with repository paths, from any directory:
   `git -C D:\bs-worktrees\bs-intel-part2 add -- frontend/src/<path> ...` and then
   `git -C D:\bs-worktrees\bs-intel-part2 commit -m "<subject>" -m "<body line>" -m "<body line>"`.
5. Add the step's row to the report file ("The report" below).

Never `git add -A`, `git add .`, or `git commit -a`. Never `--no-verify`. Never amend. When a hook
refuses a commit, read its message, fix the cause, and commit again.

**If a verify prints something the plan doesn't predict, don't bend the code or the test until it
matches.** A different count, a different failing test, or a different error is a finding. Write
it in the report with the output you saw. Then carry on if the step's intent is met (red is red
for the stated reason; green is green with no failure), or stop if it isn't.

**If a G step shows that its R test has a slip of its own** (a fixture typo, a wrong import, a
lint finding, a type error), correct it in a commit of its own before the G commit, and say so in
the report. That commit never changes what a row of the plan's table asserts. If the value in the plan's own
table looks wrong, stop and report. Don't choose a new value.

**If a test that existed before your change fails, stop and report.** Don't fix it and don't
delete it.

**If three attempts at one step don't give the predicted result, stop and report.** A report of
where you stopped is worth more than a commit that doesn't do what the plan says.

## Commit messages

The `commit-msg` hook refuses a message that breaks these:

- Subject: `type(scope): summary`, no full stop at the end, 72 characters at most, and the summary
  after the prefix 50 at most. The commits before you used `test(intel):` and `feat(intel):`.
- Each `-m` after the subject is a body paragraph. Keep each one line, under 72 characters. The
  first says what the step does, and one of them carries `Plan step 5.N.`
- No em dash, no double hyphen, no emoji, no attribution footer of any kind.

## Commands

The shell is Windows PowerShell 5.1: chain with `;`, not `&&`. Run every test command from
`D:\bs-worktrees\bs-intel-part2\frontend`. A command is cut off at 120 seconds, so run only
file-scoped commands, one at a time.

**The type check.** One command, and only this one, from `frontend/`:

```
npx tsc -p tsconfig.app.json --noEmit --incremental false; "tsc_exit=$LASTEXITCODE"
```

It takes about 10 seconds and checks every file under `src`, the tests among them. A clean tree
prints `tsc_exit=0` alone. Each error is one line that starts with the file's path. Never run
`npx tsc -b`, and never leave out `--incremental false`: the build info is a file that another
tree shares.

Baselines, measured by the caller at `5a01a3bf`. Don't measure them again; start from them.

| command | at `5a01a3bf` |
|---|---|
| the type check above | `tsc_exit=0`, and nothing else |
| `npx vitest run src/features/intel/specialists src/features/intel/outlook` | `Test Files  10 passed (10)` and `Tests  155 passed (155)` |
| `npx vitest run src/features/intel src/services` | `Test Files  31 passed (31)` and `Tests  516 passed (516)` |

Your six test files add 85 tests to the first of the two runs, so after step 5.32 it prints
`Test Files  16 passed (16)` and `Tests  240 passed (240)`.

What each step's verify prints, from the plan:

| step | test files under `src/features/intel` | the verify prints |
|---|---|---|
| 5.25 R | `specialists/SpecialistCard.test.tsx` and `specialists/FusionLine.test.tsx` | `Test Files  2 failed (2)`, each on the unresolved import of its own module, no test run |
| 5.26 G | the same two | `Test Files  2 passed (2)` and `Tests  15 passed (15)` |
| 5.27 R | `specialists/DeltaCard.test.tsx` and `specialists/CandlesCard.test.tsx` | `Test Files  2 failed (2)`, each on the unresolved import of its own module, no test run |
| 5.28 G | the same two | `Test Files  2 passed (2)` and `Tests  23 passed (23)` |
| 5.29 R | `specialists/CycleGrid.test.tsx` | `Test Files  1 failed (1)`, unresolved import `./CycleGrid`, no test run |
| 5.30 G | the same | 14 passed |
| 5.31 R | `outlook/BiasCard.test.tsx` | `Test Files  1 failed (1)`, unresolved import `./BiasCard`, no test run |
| 5.32 G | the same | 33 passed |

After step 5.32, run `npx vitest run src/features/intel/specialists
src/features/intel/outlook` once and report its `Test Files` and `Tests` lines.

A command that returns no output at all has not passed: run it again and read the `Tests` line.

**Never run** `npm install`, `npm ci`, `npm run build`, `npx vite build`, `npx tsc -b` or any
`tsc` command but the one above, a whole `npx vitest run` with no path, `git clean`, `git stash`,
`git push`, a branch switch, or any docker command. `frontend/node_modules` is a link into another
tree, and `frontend/dist` is served to the public. The caller runs the whole suite after you
finish.

## Code rules

- The type check is strict. `tsconfig.app.json` sets `strict`, `noUnusedLocals`,
  `noUnusedParameters`, `verbatimModuleSyntax`, and `erasableSyntaxOnly`: a type-only import is
  `import type`, there is no unused local or parameter, and there is no `enum`. No `any`, no
  `@ts-ignore`, no `eslint-disable`. A value that a guard narrowed isn't narrowed inside a callback
  written after it: keep it in a `const` first. A table of cases for `it.each` keeps a literal
  type only with `as const` on the value.
- A prop whose type the plan gives as `ReturnType<typeof gridModel>` or `ReturnType<typeof
  biasView>` is written that way. No new type is exported for it.
- A component in this leg calls no hook that reads a store or a data source, and never `Date.now()`.
- Default to no comment. Where one is needed it is one or two lines that say why, never more than
  three comment lines together. No plan step, no history, no emoji.
- The strings a trader reads are given in the plan in quotes. Copy them by character, with their
  glyphs (`▲`, `▼`, `·`, `○`, `◆`, `◇`, `✓`, `✗`, `▾`, `▸`, `…`, `—`, `•`). A glyph that the
  trader reads is product output, not an emoji.
- Tests: nothing is mocked except the `vi.fn()` callbacks and the one spy on `scrollIntoView`. No
  fake timers, no `setTimeout` waits, no sleeps. No test asserts a class other than `itl-low` and
  `itl-hl`.
- Add no export, file, prop, or abstraction that the plan doesn't name.
- You may create or edit files only under `frontend/src`. Nothing else: not `tasks/`, `docs/`,
  `config/`, `skills/`, `src/`, `tests/`, `scripts/`, `frontend/contract/`, `package.json`, a lock
  file, or any dot file.
- End every file you write with one newline.

## The report

The report is `D:\bs-worktrees\intel-part2-leg3-report.md`, outside the worktree so that the
worktree stays clean. **Create it before step 5.25 and add to it after every commit**, so that a
stop at any point leaves a record. When you finish, or when you stop early, also print it as your
last message. It holds:

1. A table with one row for each step: the step, the commit (`git -C
   D:\bs-worktrees\bs-intel-part2 log --oneline -1` after the commit), the verify command's
   `Test Files` and `Tests` lines as printed, and for a G step the type check's `tsc_exit` line.
2. Every place where the output differed from the plan's prediction, with the output.
3. Every `itl-` class name you wrote, as one sorted list. Phase 6 writes a rule for each.
4. Anything you claim but didn't run a command for, marked as not run.
5. Anything in the plan that you found ambiguous, and the reading you took.
6. At the end: the output of `git -C D:\bs-worktrees\bs-intel-part2 status --porcelain` and of
   `git -C D:\bs-worktrees\bs-intel-part2 log --oneline 5a01a3bf..HEAD`.

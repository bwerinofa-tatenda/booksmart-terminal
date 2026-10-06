# Brief: Intel redesign part 2, frontend leg 4 (plan steps 6.1 to 6.5)

You are the implementer for one slice of a planned task. The plan is written and every design
decision is taken. You write the tests and the code that the plan describes, one commit per step,
and you report what happened. You don't redesign anything, and you don't redo anything that is
already committed.

This leg is the new Intel page: one more pure function (`engineName`), the page's tests, the page
itself, and its stylesheet. It deletes no file. The deletions are another leg's.

## The state you start from

Measured at 2026-10-06T09:51:42Z. Your first two commands check it. Stop and report if either prints
something else.

```
git -C D:\bs-worktrees\bs-intel-part2 log --oneline -4
git -C D:\bs-worktrees\bs-intel-part2 status --porcelain
```

- Worktree `D:\bs-worktrees\bs-intel-part2`, branch `intel-part2`, HEAD `da0425f6`.
- `status --porcelain` prints nothing.
- **Phase 5 (steps 5.1 to 5.32) is committed and done.** Don't edit, amend, reorder, squash, or
  repeat it, and don't edit a test that it committed, except to add the one `describe` of step
  6.1. The caller has read it and has run the type check, the whole test suite, and the lint on
  it. What it left that the page draws and calls:

  | file under `frontend/src/features/intel` | what it exports |
  |---|---|
  | `intelView.ts` | `Vote`, `voteOf`, `cycleInForce`, `biasRunAt`, `resolveSelection`, the grid types (`GridColumn`, `GridDayGroup`, `GridCell`, `GridRow`, `GridInput`, `GridModel`), `gridModel`, `stripModel({cycle, closeS, live})`, `fusionLine`, `deltaCount`, `h12Sentence`, `candleVote`, `FAMILY`, `BiasInput`, `BiasView`, `biasView` |
  | `intelTime.ts` | `OUTLOOK_SETTLE_S`, `SPECIALIST_VALID_S`, `STALE_AFTER_S`, `Grain`, `Frame`, `nyHm`, `utcHm`, `isScheduledClose`, `latestFrameClose`, `gridColumns`, `nextRunAt`, `windowStart`, `tradingDayParts`, `calendarDayParts` |
  | `wording.ts` | Table W's words: `frameLabel`, `noAnswerYet`, `staleSuffix`, `marketSuffix`, `NO_RUN_IN_FORCE`, `NO_READING`, `NO_FUSED_PANEL`, `DASH`, `LOADING_CYCLES`, `LOADING_CYCLES_NOTE`, `SPECIALIST_QUERY_FAILED`, `NO_CYCLES_YET`, `OLDER_NOT_LOADED_SUFFIX`, and the others. Read the file's exports before you type any word |
  | `specialists/useCycleWindow.ts` | `useCycleWindow(product, cal, nowMs?)` |
  | `outlook/useOutlook.ts`, `outlook/useOutlookRun.ts` | `useOutlook(product, cal, nowMs?)` and `useOutlookRun(product, id)` |
  | `specialists/useCadence.ts`, `specialists/CadenceSeg.tsx` | `useCadence(product)` and `CadenceSeg({product})` |
  | `specialists/SpecialistCard.tsx` | `SpecialistCard({specialistKey, finding, decimals, hl})` and `VoteChip({vote})` |
  | `specialists/FusionLine.tsx` | `FusionLine({fusion, model})`, a `section` named 'Fusion' |
  | `specialists/DeltaCard.tsx`, `specialists/CandlesCard.tsx` | `DeltaCard({finding, hl})` and `CandlesCard({finding, hl})` |
  | `specialists/CycleGrid.tsx` | `CycleGrid({model, grain, onGrain, selectedCloseS, onSelect})`. `model` is what `gridModel` returns, and `onSelect` takes a close in seconds or null |
  | `outlook/BiasCard.tsx` | `BiasCard({frame, view, run, runStatus, listStatus, symbol, contract, onFrame, onGenerate, onFamily})`, a `section` named 'Bias'. `view` is what `biasView` returns, the two statuses are `'idle'`, `'loading'`, `'done'` or `'error'`, and `onFamily` takes a family or null |
  | `testSupport.tsx`, `testFixtures.ts` | The hook tests' wrapper and connection helpers, and the fixtures: `NY_CAL`, `NOW_S`, `iso`, `leanRun`, `onDemandRun`, `fullRun`, `findingRow`, `finding`, `fusionRow`, `cycleRows`, `cyclesOf`, `serve`, `C0900`, `C1000`, `C1030`, `C1100` |

  The exact parameter and return types are in each file: read a file's exports before you call
  it. The six components write 83 `itl-` class names between them, and step 6.5's class-name
  check lists them. `BiasCard.tsx` also holds the text `itl-fact-` as the start of a DOM id, in
  `factDomId`. It isn't a class, and the check would count it as a name with no rule. So in
  step 6.5's commit, change that one template in `factDomId` to start with `intel-fact-`, write
  no rule for it, and run `outlook/BiasCard.test.tsx` again (33 passed). The rule for a fact's
  row is `itl-fact`.

Your scope is **steps 6.1 to 6.5, in order.** Stop after step 6.5. Steps 6.6a onwards belong to
another leg, so **delete no file**: the old components, `specialists.css`, and the briefs reader
stay on disk when you finish, with nothing importing them from the page.

## Work in small writes

An earlier leg of this task ended inside a step with nothing written. One of its responses spent
its whole output budget on thinking about a test file, and no tool call came out. So:

- **Never plan a whole file in one thought.** Write a file in pieces, and make each piece its own
  tool call.
- **Don't work the plan's expected values out again.** Every value in the steps' tables was worked
  out when the plan was written. Copy a value from the table into the test. If a value is wrong,
  the green step shows it, and "One commit per step" says what to do then.
- **Let the test run do the checking.** For a green step, write one part, run the test file, and
  read which tests pass.

The order of the pieces of step 6.3, the page's test file (28 tests):

1. The imports, the `beforeEach` and the `afterEach`, `FACTS`, and `Host`.
2. `RUNS`, `open`, and `reads`.
3. The tests, three or four with each edit, in the table's order.
4. The verify, and the commit.

The order of the pieces of step 6.4, the page:

1. `IntelPage` and the inner component with its state, the clock, the facts, the memoised
   calendar, and the four hooks. Draw the strip with `CadenceSeg`, the spacer, and the `KZ` chip
   only. Run the test file: the tests now get past the wait in `open` and fail later.
2. The values of each render (`closes`, `sel`, the column, `cycle`, the strip's texts, the grid's
   model, the bias view), then the stepper, the viewing chip, and `RETURN TO LIVE`. Run the tests.
3. The `Escape` listener.
4. The bias column.
5. The right column: the three `EmptyState` cases first, then the cards, the FUSION line, and the
   grid.
6. The family highlight (`hl`).
7. The case of a null calendar.

Run the test file after each piece and watch the count of passing tests go up.

The order of the pieces of step 6.5, the stylesheet: one row of the plan's second table at a
time (`:41-44`, then `:78-83`, and so on down the table), each row its own edit. Then the five
rules of the third table. Then the class-name check.

## Where things are

- The plan: `tasks/intel-redesign-part2-plan-2026-10-05.md` in the worktree. It is 9,076 lines, so
  read it by line range and never whole.
- The mockup: `docs/intel-redesign-mockup.html` in the worktree, 1,077 lines. A citation like
  `:310-314` in a step is a line range of the mockup.
- Paths in the plan's phase 6 are under `frontend/src` unless a step says otherwise.

The plan's line numbers for itself, measured on 2026-10-06:

| lines of the plan | what it is |
|---|---|
| 3541 to 3566 | Phase 6's rules. **Read this first, whole** |
| 3568 to 3583 | Step 6.1 |
| 3585 to 3591 | Step 6.2 |
| 3593 to 3668 | Step 6.3: what the tests share, what the fake answers, and the 28 tests |
| 3670 to 3701 | Step 6.4 |
| 3703 to 3779 | Step 6.5, with its three tables and the class-name check |
| 2674 to 2728 | Phase 5's rules and the fixtures table. Still binding |
| 3080 to 3131 | What the hook and component tests share. Still binding |
| 735 | Decision K36: the swap is one component |
| 1218, 1258, 1270, 1295, 1305, 1321, 1329 | Decisions K47, K49, K50, K51, K52, K53, K54. Each is a bullet that starts `- **K49.` |
| 902, 909, 911, 920, 921 | Departures M1, M8, M10, M19, M20 |
| 963 to 990 | Table W, the words. They are in `wording.ts` already: import them, don't type them again |
| 8057, 8229, 8323, 8397 | The starts of notes N58, N59, N60, N61: the existing code that these steps stand on |

If a line doesn't hold what this table says, find the identifier with your Grep tool. **`rg` is
not installed on this host**, so don't call it from the shell.

**Where a step and a note disagree, the step is current.** The notes are a dated record and some
are superseded.

## Existing code these steps stand on

Read each file before you write beside it, and match its imports, its naming, and its test style.
The caller read every file in this table at `11452135`.

| symbol | file under `frontend/src` | what to know |
|---|---|---|
| `IntelPage`, the page of today | `features/intel/IntelPage.tsx` | 58 lines. `IntelPage()` returns the inner component with `key` and `product` set to `useProduct().active`. The inner component keeps `nowMs` in state, starting from `useState(() => Date.now())`, and refreshes it with a 1 s interval inside an effect. It draws `<section className="page"><div className="dash">`, with the strip first. Keep that outer shape, the clock, and the wrapper; step 6.4 replaces what is inside |
| `SummaryStrip` | `components/SummaryStrip.tsx` | Props `title`, `children`, `live` (default true), `marketOpen`, `marketPhase`, `resumesAt`. It draws `div.strip`, then `span.title`, then the children, then the pill `span.live`. With `live={false}` it draws no pill at all. The pill's text is `LIVE`, `MARKET CLOSED`, `SCHEDULED BREAK` with the resume time, or nothing |
| `useMarketState()`, `marketStripProps(m)` | `shell/useMarketState.ts` | The hook returns `{open, phase, resumesAt, name, ts, stale}`. `phase` is `'open'`, `'break'`, `'closed'`, or null before a frame. It reads the product from `useProduct()` and the `KILLZONE_UPDATE` frame from the data source. `marketStripProps` gives the strip its three market props as one spread |
| `KillzoneChip` | `shell/KillzoneChip.tsx` | No props. The page draws it as `<KillzoneChip key={product} />`, as today |
| `EmptyState` | `components/EmptyState.tsx` | `{title, description?}` are the two props the page uses. It draws the title in an `h3` and the description in a `p` |
| `Chip` | `components/Chip.tsx` | The existing chip. The viewing chip is this component with the class `itl-warnline` |
| `useProduct()`, `ProductContext` | `products/productContext.ts` | `{active, section, facts, closes}`. `facts[product]` is a `ProductFacts`, null, or undefined |
| `ProductFacts`, `MarketCalendar` | `types/hello.ts` | The facts carry `price_decimals`, `root_symbol`, `contract`, and `market_hours`, which is a `MarketCalendar` or null. A calendar is `{tz, open, close, holidays}` |
| `renderShell(ui, {ds, product?})` | `test/shellHarness.tsx` | It wraps `ui` in a router, the toast, the data source, and a `ProductContext` whose value is `{active: 'gc', section: 'chart', facts: {}, closes: {}}`. `Host` puts its own `ProductContext.Provider` inside that one, and the inner provider is the one the page reads |
| `ds.prime(product, event, payload)` | `test/shellHarness.tsx` | A primed frame is replayed at once to each new subscriber. Prime before the render |
| `MOCK_PRODUCT_FACTS` | `services/mock/fixtures/events.ts` | Facts by product id; `FACTS` starts from its `gc` entry |
| the router's test | `app/router.test.tsx` | Six tests. The first opens `/gc/intel` through the real routes and the **mock** data source, and finds the text `INTEL` in `.strip .title`. You don't edit this file in this leg |

Three more facts:

- **`@testing-library/user-event` isn't installed.** A click is `fireEvent.click`, a key is
  `fireEvent.keyDown(document, {key: 'Escape'})`, and the pointer is `fireEvent.pointerEnter` and
  `fireEvent.pointerLeave`.
- `@testing-library/jest-dom` is loaded.
- `test/setup.ts` runs `cleanup()` and `resetAllViewCaches()` after each test, and `waitFor` and
  `findBy` time out at 4,000 ms.

## The lint refuses some natural React patterns

`frontend/eslint.config.js` loads `eslint-plugin-react-hooks` 7 with its `recommended-latest`
rules, and the react-refresh rule. Together they refuse:

- a `setState` call that runs synchronously in an effect's body (inside the interval's callback
  or a listener it is fine);
- a read or a write of `ref.current` while the component renders;
- an impure call such as `Date.now()` while the component renders (inside a `useState`
  initializer, an effect, or a handler it is fine);
- a `useMemo` whose callback reads a value that isn't in its dependency list;
- a `.tsx` file that exports anything but components.

Write for these from the start:

- **The memoised calendar** (K51). Read four plain values first: `tz`, `open`, `close`, and the
  holidays joined into one text, each null or empty when there are no facts or no `market_hours`.
  Then one `useMemo` that builds the calendar from those four values and lists exactly those four
  as its dependencies. It returns null when `tz` is null. The callback reads no object, so the
  lint has nothing to add to the list.
- **`IntelPage.tsx` exports `IntelPage` and nothing else.** The inner component and any helper
  stay unexported in the file. A helper that isn't a component and that a test needs doesn't
  belong in this file: the page formats no text of its own.
- **A selection that the grain no longer holds isn't reset in an effect.** The state keeps the
  close that the trader chose, and `resolveSelection` resolves it on each render (the step's row
  "each render, with a calendar").

Fix a lint finding by changing the code's shape. Never use `eslint-disable`. If you can't make a
file lint clean without changing a behaviour that a test pins, stop and report.

## Notes on the steps

These add to the plan's text. They don't replace it.

### Steps 6.1 and 6.2: the name of the engine

- The new `describe` goes at the end of `features/intel/intelView.test.ts`. No test above it is
  edited.
- The file holds 68 tests at your starting head, one more than the plan counts: a correction
  after step 5.18 added a test. So step 6.1's verify prints `5 failed` and `68 passed`, where the
  plan says 67, and step 6.2's prints 73 passed, where the plan says 72.
- `cyclesOf` takes what `cycleRows` returns. Read both in `testFixtures.ts` before you write
  `withModels`, and build its argument in the same shape.

### Step 6.3: the tests of the page

- The file is rewritten whole: its two tests of today go, with the helper `renderIntel`.
- Only `Date` is faked. `setInterval`, `setTimeout`, and promises stay real, which is why `waitFor`
  and `findBy` still work. Don't call `vi.advanceTimersByTime` and don't fake any other timer.
- `Host` is a component of the test file. It may hand its setter to the test through a callback
  prop that the test stores in a local variable. A test calls that setter inside `act`.
- A parked reply is a reply function that returns a promise the test never settles. A rejected
  reply is a function that returns `Promise.reject` of the error that the hook tests use; read
  `specialists/useCycleWindow.test.tsx` for both, and for the `console.error` spy.
- "After the promises settle" is `await act(async () => {})`.
- **The red verify runs for about two minutes**, because each of the 28 tests waits 4,000 ms for
  a group that the page of today doesn't draw. Your shell cuts a command off at 120 seconds by
  default, so give this one command a timeout of 300,000 ms in the tool call. If it is still cut
  off, run `npx vitest run src/features/intel/IntelPage.test.tsx --bail=1`, report the first
  failure's message, and say in the report that the whole red run wasn't seen. The caller runs it
  whole.

### Step 6.4: the page itself

- `app/SectionRoute.tsx` isn't edited. Nothing under `app/` is edited in this leg.
- The page formats no text. A word that it draws comes from `stripModel`, `biasView`,
  `gridModel`, `wording.ts`, or a component. The only literals in the file are the title `INTEL`,
  the two aria names 'Earlier close' and 'Later close', the two glyphs of the stepper, the button
  text `RETURN TO LIVE`, the aria name of the `aside`, and class names.
- All four hooks are called on every render, with a null calendar too. Don't return early above a
  hook.
- `IntelPage()` still returns the inner component with `key` set to the active product, as it
  does today. `useOutlook` holds its list in state that only a remount clears, so without the key
  one product's bias would stay on screen under another product.
- The imports of `BriefsReader`, `IntelTabs`, `useBriefs`, `ageLabel`, and
  `./specialists/specialists.css` go from the page. The files themselves stay.
- After the page's tests pass, run the router's test (`npx vitest run src/app/router.test.tsx`,
  6 passed). It is the check that the real route draws the new page.

### Step 6.5: the stylesheet of the page

- Every rule of today's `features/intel/intel.css` goes, and the file becomes the page's
  stylesheet. No red step comes first.
- Carry a rule by copying the mockup's declarations as they are and renaming the classes in the
  selector. Don't tidy, reorder, or merge declarations.
- A class name is always written whole, in the stylesheet and in a component: the class-name
  check reads the text of the files.
- The class-name check is a PowerShell block in the step. Copy it as it is and run it from the
  worktree's root. Its first line always prints, so no output at all means that it didn't run.
- If the check sends you to a component (a name with no rule, or a rule with no element), the
  step's last table says what to do. A change to a component from phase 5 is allowed for that
  reason only, and it goes in this step's commit. Then run that component's own test file again.

## One commit per step

Each step is one commit, in the plan's order. A step marked **R** adds failing tests and no
product code. A step marked **G** adds the product code that makes them pass and doesn't edit the
test's assertions.

For each step:

1. Read the step in the plan, and the files it names.
2. Make the change.
3. Run the step's `-> verify:` command from `frontend/` and read its `Test Files` and `Tests`
   lines. For a G step, also run `npx eslint` over the files of the step **and the test files of
   its R step**, which must print nothing, and then the type check of "Commands", which must print
   `tsc_exit=0`. An R step isn't type checked: step 6.1's import doesn't resolve yet, and step
   6.3's tests pass props that the page of today doesn't take.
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
the report.
That commit never changes what a row of the plan's table asserts. If the value in the plan's own
table looks wrong, stop and report. Don't choose a new value.

**If a test that existed before your change fails, stop and report.** Don't fix it and don't
delete it. The one exception is in the plan: the two tests of today's `IntelPage.test.tsx` go in
step 6.3.

**If three attempts at one step don't give the predicted result, stop and report.** A report of
where you stopped is worth more than a commit that doesn't do what the plan says.

## Commit messages

The `commit-msg` hook refuses a message that breaks these:

- Subject: `type(scope): summary`, no full stop at the end, 72 characters at most, and the summary
  after the prefix 50 at most. The commits before you used `test(intel):` and `feat(intel):`; the
  stylesheet's commit is `style(intel):`.
- Each `-m` after the subject is a body paragraph. Keep each one line, under 72 characters. The
  first says what the step does, and one of them carries `Plan step 6.N.`
- No em dash, no double hyphen, no emoji, no attribution footer of any kind.

## Commands

The shell is Windows PowerShell 5.1: chain with `;`, not `&&`. Run every test command from
`D:\bs-worktrees\bs-intel-part2\frontend`. A command is cut off at 120 seconds unless the tool
call gives a longer timeout, so run only file-scoped commands, one at a time.

**The type check.** One command, and only this one, from `frontend/`:

```
npx tsc -p tsconfig.app.json --noEmit --incremental false; "tsc_exit=$LASTEXITCODE"
```

It takes about 10 seconds and checks every file under `src`, the tests among them. A clean tree
prints `tsc_exit=0` alone. Each error is one line that starts with the file's path. Never run
`npx tsc -b`, and never leave out `--incremental false`: the build info is a file that another
tree shares.

Baselines, measured by the caller at `da0425f6`. Don't measure them again; start from them.

| command | at `da0425f6` |
|---|---|
| the type check | `tsc_exit=0`, and nothing else |
| `npx eslint src/features/intel` | nothing |
| `npx vitest run src/features/intel/intelView.test.ts` | `Test Files  1 passed (1)` and `Tests  68 passed (68)` |
| `npx vitest run src/features/intel/IntelPage.test.tsx` | 2 passed, the two tests that step 6.3 replaces |
| `npx vitest run src/app/router.test.tsx` | 6 passed |
| `npx vitest run src/theme/uiScale.cssContract.test.ts` | 6 passed |
| `npx vitest run src/features/intel src/app` | `Test Files  25 passed (25)` and `Tests  379 passed (379)` |

What each step's verify prints, from the plan:

| step | command, after `npx vitest run` | the verify prints |
|---|---|---|
| 6.1 R | `src/features/intel/intelView.test.ts` | `5 failed` and `68 passed`; each new test fails with a `TypeError` that names `engineName` |
| 6.2 G | the same | 73 passed |
| 6.3 R | `src/features/intel/IntelPage.test.tsx`, with a timeout of 300,000 ms | `Test Files  1 failed (1)` and `Tests  28 failed (28)`, each at the wait for the group "Specialist run cadence" |
| 6.4 G | the same, and then `src/app/router.test.tsx` | 28 passed, and then 6 passed |
| 6.5 G | `src/theme/uiScale.cssContract.test.ts`, and then the class-name check | 6 passed, and then `used N, rules N, missing 0, unused 0` with `N` at 36 or more |

A number in a table's `rows` column is that many tests: 'the engine chip is the model that the
run stored' has two rows and counts as two.

After step 6.5, run `npx vitest run src/features/intel src/app` once, with a timeout of 300,000
ms, and report its `Test Files` and `Tests` lines.

A command that returns no output at all has not passed: run it again and read the `Tests` line.

**Never run** `npm install`, `npm ci`, `npm run build`, `npx vite build`, `npm run dev`, `npx tsc
-b` or any `tsc` command but the one above, a whole `npx vitest run` with no path, `git clean`,
`git stash`, `git push`, `git rm`, a branch switch, or any docker command.
`frontend/node_modules` is a link into another tree, and `frontend/dist` is served to the public.
The caller runs the whole suite and the look at the page in a browser after you finish.

## Code rules

- The type check is strict. `tsconfig.app.json` sets `strict`, `noUnusedLocals`,
  `noUnusedParameters`, `verbatimModuleSyntax`, and `erasableSyntaxOnly`: a type-only import is
  `import type`, there is no unused local or parameter, and there is no `enum`. No `any`, no
  `@ts-ignore`, no `eslint-disable`. A value that a guard narrowed isn't narrowed inside a
  callback written after it: keep it in a `const` first.
- Default to no comment. Where one is needed it is one or two lines that say why, never more than
  three comment lines together. No plan step, no history, no emoji. The header comment of
  `IntelPage.tsx` is rewritten for the new page in three lines at most.
- The strings a trader reads are given in the plan in quotes. Copy them by character. The two
  glyphs of the stepper are U+2039 and U+203A.
- Tests: nothing is mocked except `Date` (step 6.3's clock) and `console.error` in a test of a
  failed read. No `setTimeout` waits and no sleeps.
- Add no export, file, option, or abstraction that the plan doesn't name.
- The stylesheet has no animation and no transition.
- You may create or edit files only under `frontend/src`. Nothing else: not `tasks/`, `docs/`,
  `config/`, `skills/`, `src/`, `tests/`, `scripts/`, `frontend/contract/`, `package.json`, a lock
  file, or any dot file.
- End every file you write with one newline.

## The report

The report is `D:\bs-worktrees\intel-part2-leg4-report.md`, outside the worktree so that the
worktree stays clean. **Create it before step 6.1 and add to it after every commit**, so that a
stop at any point leaves a record. When you finish, or when you stop early, also print it as your
last message. It holds:

1. A table with one row for each step: the step, the commit (`git -C
   D:\bs-worktrees\bs-intel-part2 log --oneline -1` after the commit), the verify command's
   `Test Files` and `Tests` lines as printed, and for a G step the type check's `tsc_exit` line.
2. The class-name check's three lines as printed, and every component that step 6.5 changed, with
   the class added or taken off and why.
3. Every rule of the mockup's stylesheet that you didn't carry and that the step's tables don't
   name, with its line.
4. Every place where the output differed from the plan's prediction, with the output.
5. Anything you claim but didn't run a command for, marked as not run.
6. Anything in the plan that you found ambiguous, and the reading you took.
7. At the end: the output of `git -C D:\bs-worktrees\bs-intel-part2 status --porcelain` and of
   `git -C D:\bs-worktrees\bs-intel-part2 log --oneline da0425f6..HEAD`.

# Brief: Intel redesign part 2, frontend leg 2 (three corrections, then plan steps 5.19 to 5.24)

You are the implementer for one slice of a planned task. The plan is written and every design
decision is taken. You write the tests and the code that the plan describes, one commit per step,
and you report what happened. You don't redesign anything, and you don't redo anything that is
already committed.

This leg starts with three small corrections to `intelView.ts` that the caller's type check and
the caller's read found. Then it is the three hooks of the new Intel page and the one small
component that reads the data source: `useCycleWindow`, `useOutlook` with `useOutlookRun`, and
`CadenceSeg` with `useCadence`.

## The state you start from

Measured at 2026-10-06T08:16:27Z. Your first two commands check it. Stop and report if either
prints something else.

```
git -C D:\bs-worktrees\bs-intel-part2 log --oneline -4
git -C D:\bs-worktrees\bs-intel-part2 status --porcelain
```

- Worktree `D:\bs-worktrees\bs-intel-part2`, branch `intel-part2`, HEAD `249dde69`.
- `status --porcelain` prints nothing.
- **Steps 5.1 to 5.18 are committed.** Don't amend, reorder, squash, or repeat them, and don't
  edit them except as "First: three corrections" below says. The caller has read them. What they
  left that you build on:

  | file under `frontend/src/features/intel` | what it holds |
  |---|---|
  | `specialists/pageRange.ts` | `pageRange` and `DomainRows` |
  | `specialists/specialistCache.ts` | `useSpecialistCache` and `SpecialistCyclesResult` |
  | `specialists/specialistCycle.ts` | `normalizeFinding`, `normalizeFusion`, `buildCycles`, and a finding's stored cells |
  | `intelTime.ts` | the page's clock rules, `windowStart` among them |
  | `outlook/outlookRun.ts` | `normalizeLeanRun`, `normalizeRun`, and the run types |
  | `wording.ts` | every sentence of table W |
  | `intelView.ts` | the pure models of the strip, the cards, the grid, and the BIAS card |
  | `testFixtures.ts` | `NY_CAL`, `NOW_S`, `iso`, `leanRun`, `onDemandRun`, `fullRun`, `findingRow`, `fusionRow`, `cycleRows`, `cyclesOf`, and the four cycles `C0900`, `C1000`, `C1030`, `C1100` |

Your scope is **the three corrections C1 to C3, and then steps 5.19 to 5.24, in order.** Stop
after step 5.24. Steps 5.25 onwards belong to another leg.

## First: three corrections

The caller ran the type check at `249dde69`, and it printed three errors. The tests pass, because
the test runner doesn't check types. The caller's read also found one behaviour that the plan
states and the code doesn't have. Each correction is one commit. They are not plan steps, so
their commit bodies say `Correction to plan step 5.18.`

### C1, the three type errors (one commit, no behaviour changes)

The type check's output, as printed:

```
src/features/intel/intelView.test.ts(445,51): error TS2322: Type 'string' is not assignable to type '"NONE" | "UP" | "DOWN" | null | undefined'.
src/features/intel/intelView.ts(523,150): error TS18047: 'shown.closeAt' is possibly 'null'.
src/features/intel/intelView.ts(543,53): error TS2345: Argument of type 'number | null' is not assignable to parameter of type 'number'.
```

What each one needs:

| where | the cause | the shape of the fix |
|---|---|---|
| `intelView.test.ts`, the table of 'the vote line reads the 30m lean' | `lean` in a table row is read as `string` | Give each `lean` its literal type, the way the table of 'GENERATE NOW is off while the market is not open' gives `phase` its type. No assertion changes |
| `intelView.ts`, `sinceLine`, the callback of `filter` | Inside a callback the type check forgets that the guard above ruled out a null `shown.closeAt` | Keep the close in a `const` after the guard, and read that `const` in the two places |
| `intelView.ts`, `biasView`, the call of `biasRunAt` | The flag `live` doesn't narrow `input.selectedCloseS`, which is `number` or null | Read `input.selectedCloseS` into a `const` once, and branch on that `const` being null |

-> verify, from `frontend/`: the type check of "Commands" prints `tsc_exit=0` and no error line;
`npx vitest run src/features/intel/intelView.test.ts` prints `Tests  67 passed (67)`; `npx eslint
src/features/intel/intelView.ts src/features/intel/intelView.test.ts` prints nothing.

Commit both files: `fix(intel): make the BIAS view type check`.

### C2 R, the frame buttons at a past close (one commit, a failing test)

The plan's row for `glyphs` (line 3068) says "for each of the two frames, by the same rule as
`shown`". The rule of `shown` is: live, the frame's newest run; at a past close, `biasRunAt` at
that close. The mockup does the same (`docs/intel-redesign-mockup.html:997-1001`). The code reads
the newest run always, so at a past close a frame button shows today's answer beside a card that
shows the past one. No test pins this yet.

Add one test to `describe('the BIAS card')` in `intelView.test.ts`, after 'each frame button
carries its own answer':

| test | the assertion |
|---|---|
| 'at a past close each frame button carries the answer of that close' | with the runs `r(1790951400)`, `r(1790953200, {permission: 'SHORT'})`, and `r4h(1790949600, {permission: 'NONE'})`: at `selectedCloseS: 1790951400`, `glyphs` equals `{'30m': '▲', '4h': '○'}`; and at `selectedCloseS: 1790947800`, `glyphs` equals `{'30m': null, '4h': null}` |

Copy the values. The first is the 10:30 New York close, whose 30m run is long and whose 4H close
in force is 10:00. The second is the 09:30 close, which has no 30m run, and whose 4H close in
force is 06:00, which has no run.

-> verify: `npx vitest run src/features/intel/intelView.test.ts` prints `Tests  1 failed | 67
passed (68)`. The new test fails at its first `expect`, which receives `'▼'` for `30m`.

Commit the test file alone: `test(intel): pin the frame glyphs at a past close`.

### C3 G, the fix (one commit)

In `intelView.ts`, `glyphs` follows the rule of `shown` for each of the two frames: live, the
frame's newest run; at a past close, the run that `biasRunAt` gives for that frame at
`selectedCloseS`. The glyph itself doesn't change: `▲`, `▼` or `○` by the permission of an
answered run, and null for anything else.

-> verify: the same command prints `Tests  68 passed (68)`; the type check prints `tsc_exit=0`;
`npx eslint` over the two files prints nothing.

Commit `intelView.ts` alone: `fix(intel): read a frame's glyph at the viewed close`.

## Work in small writes

An earlier leg of this task ended inside a step with nothing written. One of its responses spent
its whole output budget on thinking about a test file, and no tool call came out. So:

- **Never plan a whole file in one thought.** Write a file in pieces, and make each piece its own
  tool call. A piece is one helper, or three or four tests, or one part of a hook (its state, its
  effect, its handler).
- **Don't work the plan's expected values out again.** Every value in the steps' tables was worked
  out when the plan was written. Copy a value from the table into the test. If a value is wrong,
  the green step shows it, and "One commit per step" says what to do then.
- **Let the test run do the checking.** For a green step, write one part, run the test file, and
  read which tests pass. Don't reason about every test before you write the first line.

## Where things are

- The plan: `tasks/intel-redesign-part2-plan-2026-10-05.md` in the worktree. It is 9,076 lines, so
  read it by line range and never whole.
- Paths in the plan's phase 5 are under `frontend/src` unless a step says otherwise.

The plan's line numbers for itself, measured on 2026-10-06:

| lines of the plan | what it is |
|---|---|
| 2674 to 2728 | Phase 5's rules and the fixtures table. Binding for every step |
| 3080 to 3131 | What steps 5.19 to 5.32 share: the test double, the test support, the clock, how a read is counted, how an event is sent. **Read this first, whole** |
| 3133 to 3158 | Step 5.19 |
| 3160 to 3178 | Step 5.20 and its mutation |
| 3180 to 3226 | Step 5.21 |
| 3228 to 3244 | Step 5.22 |
| 3246 to 3266 | Step 5.23 |
| 3268 to 3279 | Step 5.24 |
| 481, 510, 520, 526, 586 | Decisions K14, K17, K18, K19, K24. Each is a bullet that starts `- **K14.` |
| 635, 1238, 1295 | Decisions K29, K48, K51 |
| 902, 986 | Departure M1, and W13 of table W |
| 7769 to 7827 | Note N54: the existing code these steps stand on |
| 7887 to 7904 | Note N55: why a read is never counted by its requests, and the worked pages of the paging test |

If a line doesn't hold what this table says, find the identifier with your Grep tool. **`rg` is
not installed on this host**, so don't call it from the shell.

**Where a step and a note disagree, the step is current.** The notes are a dated record and some
are superseded. The known case here: the first bullet of N56 (line 7949) says that a hook keys its
effect on the calendar's *content*. That is wrong, and K51 (line 1295) says so. A hook's effect
depends on the calendar **object** it is given, like any other dependency. A test passes the
constant `NY_CAL`, and the page (a later leg) keeps the object stable.

The plan's line numbers for the source (`useSpecialistCycles.ts:136-238`) are hints from before
this task's commits. Find a symbol by its name.

## Existing code these steps stand on

Read each file before you write beside it, and match its imports, its naming, and its test style.
The caller read every file in this table at `7a8aefc8`.

| symbol | file under `frontend/src` | what to know |
|---|---|---|
| `createFakeDataSource()`, `FakeDataSource`, `ReplyFn`, `renderShell` | `test/shellHarness.tsx` | The test double. `request` records `{product, action, params}` in `requests`, picks the reply by `params.domain` for `get_history` and by the action otherwise, and returns `Promise.resolve(reply)`; a reply that is a function is called with `params`. So a reply function may return a rejected promise, or a promise that the test settles later. Its `connectionState()` always answers `connected` |
| `onEachConnect(ds, product, fn)` | `services/datasource/connectionGate.ts` | It reads `ds.connectionState(product)` **once**, when it is called, and runs `fn` then if that says `connected`. After that it follows `useConnectionStore`, and runs `fn` on each change from not connected to connected. It returns the function that stops it |
| `useConnectionStore` | `store/connection.ts` | `getState().setSnapshot(product, snapshot)` and `getState().reset()` |
| `useDataSource()`, `DataSourceContext` | `app/dataSourceContext.ts` | How a hook gets the data source, and what `wrapper(ds)` provides |
| `useSpecialistCache` | `features/intel/specialists/specialistCache.ts` | A zustand store: `entries`, `put(key, value)`, `clear()`. The shared test setup doesn't clear it |
| `pageRange(ds, product, domain, sinceS, beforeS, isAborted)` | `features/intel/specialists/pageRange.ts` | Returns `{rows, truncated}`. The rows have already been through `normalizeHistoryRows(rows, 'generated_at')`. It never stops on a short page (N55) |
| `useSpecialistCycles` | `features/intel/specialists/useSpecialistCycles.ts` | **The model for `useCycleWindow`, and you don't edit it.** Read it whole (183 lines): the `aborted` flag, `inFlight` with `rerun`, `setResult` through the cache, `isWarm()`, the `blank` rule, and the shape of the error log |
| its test | `features/intel/specialists/useSpecialistCycles.test.tsx` | The model for a hook test: `renderHook` with a wrapper, `waitFor`, a `console.error` spy with an empty implementation. You don't edit it |
| `Seg`, `SegOption` | `components/Seg.tsx` | `{options, value, onChange, ariaLabel, className?}`. It draws a `div` with `role="group"` and the label, and one button for each option with `aria-pressed`. **`disabled` is a field of an option**, not of `Seg`. **`onChange` fires for the pressed option too** |
| `useToast()` | `components/toastContext.ts` | Returns `(message: string) => void`. `renderShell` provides the toast, which draws the message in an element with `role="status"` |
| the test setup | `test/setup.ts` | After each test it runs `cleanup()` and `resetAllViewCaches()`. `waitFor` times out at 4,000 ms |

Two more facts:

- **`@testing-library/user-event` isn't installed.** A click is `fireEvent.click`.
- `@testing-library/jest-dom` is loaded: `toBeDisabled`, `toHaveAttribute`, and `toBeInTheDocument`
  work.

## The lint refuses some natural React patterns

`frontend/eslint.config.js` loads `eslint-plugin-react-hooks` 7 with its `recommended-latest`
rules. Besides the two classic rules, that set refuses:

- a `setState` call that runs synchronously in an effect's body;
- a read or a write of `ref.current` while the component renders (inside an effect or an event
  handler it is fine);
- an impure call such as `Date.now()` while the component renders.

Write for these from the start:

- **State that must follow a prop is derived while rendering, not reset in an effect.** For
  `useOutlookRun`, keep the fetched runs in state keyed by id, and return the entry of the id
  asked for. Then a new id shows its own kept run, or null with `loading`, from its first render,
  with no effect that clears anything. This is also what the test 'a new id never shows the run of
  the id before' pins.
- **A guard that two calls in a row must see lives in a ref that the handler itself writes.** The
  test 'a second generate while one waits sends nothing' calls `generate('4h')` and then
  `generate('30m')` with no render between them, so the second call can't learn from state that
  the first one ran.
- **`nowMs` is called inside an effect or a handler, never while rendering.**

Fix a lint finding by changing the code's shape. Never use `eslint-disable`. If you can't make a
file lint clean without changing a behaviour that a test pins, stop and report.

`features/intel/useBriefs.ts` is a hook in the tree that keeps a list in its own state behind
`onEachConnect` and is lint clean. Read it before you write `useOutlook`.

## Notes on the steps

These add to the plan's text. They don't replace it.

### 5.19 and 5.20: the hook of the cycle window

- Step 5.19 creates three things: the test file, `features/intel/testSupport.tsx`, and `serve` in
  `testFixtures.ts`. The plan's lines 3087 to 3097 define the last two.
- `startDisconnected(ds)` replaces the method on that one object: `ds.connectionState = () => ({
  state: 'connecting', since: 0, topics: [], lastError: null })`. Because `onEachConnect` reads it
  once, call `startDisconnected` **before** the hook renders.
- `connect(product)` and `dropAndReconnect(product)` write `useConnectionStore` through
  `setSnapshot`. A test calls them inside `act`.
- `serve` compares in epoch seconds. A fixture row carries `generated_at` as ISO text
  (`findingRow` and `fusionRow` write it with `iso(atS)`), so `serve` converts it with
  `Date.parse(...) / 1000` before it compares with `params.before` and `params.since`, which are
  numbers.
- The window of every read under the fixed clock: `before` is 1790954520 (`NOW_S + 300`) and
  `since` is 1790613900 (`windowStart(NY_CAL, NOW_S)`, the value that the committed test of
  `intelTime.ts` pins).
- The red of step 5.19 proves only that the module is missing. The test support and `serve` run
  for the first time in step 5.20. If one of them has a slip, correct it in a commit of its own
  before the commit of step 5.20 (see "One commit per step").
- `useCycleWindow` differs from its model in six ways, and only these: the key is
  `{product}|WINDOW`; it takes the calendar and the clock; it always pages with `pageRange`, over
  two domains (`specialist_findings`, then `fusion_panels`); `buildCycles` gets an empty list for
  the briefs; its soft read comes from the `SPECIALIST_CYCLE` event; and its error log has no
  `mode` field.
- With a null calendar the effect starts nothing: no gate, no subscription, no request.
- **The mutation of step 5.20** runs after the commit of step 5.20, when `status --porcelain`
  prints nothing. In `specialists/pageRange.ts`, make the loop run one page only (its bound
  becomes 1). Run the verify of step 5.19. Write in the report **the name of every test that
  fails** and, for 'an older page is read until the window is covered', the assertion's message.
  Then undo it with `git -C D:\bs-worktrees\bs-intel-part2 checkout --
  frontend/src/features/intel/specialists/pageRange.ts`, check that `status --porcelain` prints
  nothing, and run the verify again for 14 passed. The mutation is never committed.

### 5.21 and 5.22: `useOutlook` and `useOutlookRun`

- The rows come from `leanRun` and `fullRun` of `testFixtures.ts`. Read them before you write the
  test: `over` replaces fields of the wire row.
- `normalizeLeanRun` returns null for a row that the page can't place. The hook drops it. That is
  the whole of the test 'a row the page cannot place is left out'.
- The list lives in the hook's own state (K48). It isn't put in `useSpecialistCache`.
- An `OUTLOOK` event whose `trigger` is `on_demand` ends the wait whatever its `frame` is. A
  scheduled run's event never ends it.
- `generate` sets `generatingSinceMs` to `nowMs()` at the call, which under the test clock is
  1790954220000.
- A reply to `generate_outlook` is read with the guards of `lib/guard.ts`. Only `accepted: true`
  keeps the wait. Only `accepted: false` with a `running_frame` of `30m` or `4h` sets
  `busyFrame`. Every other reply, `{}` among them, sets `requestFailed`.
- `useOutlookRun` sends its request through `onEachConnect`, and only when it holds no run for the
  id. After a reconnect it asks again only for an id whose run it doesn't hold.
- The error logs are two different lines: `'[outlook] query failed'` for the list and `'[outlook]
  run fetch failed'` for one run. Their objects are in the step's table.

### 5.23 and 5.24: `CadenceSeg` and `useCadence`

- `CadenceSeg` is rendered through `renderShell(<CadenceSeg product="gc" />, { ds })`, because it
  shows a toast.
- Both options carry `disabled` while `cadence` is null or a save is in flight.
- A click on the pressed option must send nothing, and `Seg` calls `onChange` for it all the same,
  so the component compares with `cadence` before it saves.
- The failed-save sentence is W13. Import it from `wording.ts`; don't type it again.
- `useCadence` has no test file of its own. Don't write one.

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
   `tsc_exit=0`. An R step isn't type checked: its import doesn't resolve yet.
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

**If a G step shows that its R test, or the test support, has a slip of its own** (a fixture
typo, a wrong import, a lint finding, a type error), correct it in a commit of its own before the
G commit, and say so in the report. That commit never changes what a row of the plan's table asserts. If the
value in the plan's own table looks wrong, stop and report. Don't choose a new value.

**If a test that existed before your change fails, stop and report.** Don't fix it and don't
delete it.

**If three attempts at one step don't give the predicted result, stop and report.** A report of
where you stopped is worth more than a commit that doesn't do what the plan says.

## Commit messages

The `commit-msg` hook refuses a message that breaks these:

- Subject: `type(scope): summary`, no full stop at the end, 72 characters at most, and the summary
  after the prefix 50 at most. The commits before you used `test(intel):` and `feat(intel):`.
- Each `-m` after the subject is a body paragraph. Keep each one line, under 72 characters. The
  first says what the step does, and one of them carries `Plan step 5.N.`, or for C1 to C3
  `Correction to plan step 5.18.`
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

Baselines, measured by the caller at `249dde69`. Don't measure them again; start from them.

| command | at `249dde69` |
|---|---|
| the type check | `tsc_exit=2`, with the three errors of C1 and no other |
| `npx vitest run src/features/intel/intelView.test.ts` | `Tests  67 passed (67)` |
| `npx vitest run src/features/intel src/services` | `Test Files  28 passed (28)` and `Tests  465 passed (465)` |
| `npx vitest run src/features/intel src/app` | `Test Files  16 passed (16)` and `Tests  243 passed (243)` |
| `npx eslint` over `intelView.ts`, `intelView.test.ts`, `testFixtures.ts` | prints nothing |

What each step's verify prints, from the plan:

| step | test file under `src/features/intel` | the verify prints |
|---|---|---|
| C1 | `intelView.test.ts` | 67 passed, and the type check clean |
| C2 R | the same | `1 failed` and `67 passed` |
| C3 G | the same | 68 passed, and the type check clean |
| 5.19 R | `specialists/useCycleWindow.test.tsx` | `Test Files  1 failed (1)`, unresolved import `./useCycleWindow`, no test run |
| 5.20 G | the same | 14 passed |
| 5.21 R | `outlook/useOutlook.test.tsx` | `Test Files  1 failed (1)`, unresolved import `./useOutlook`, no test run |
| 5.22 G | the same | 28 passed |
| 5.23 R | `specialists/CadenceSeg.test.tsx` | `Test Files  1 failed (1)`, unresolved import `./CadenceSeg`, no test run |
| 5.24 G | the same | 8 passed |

A number in a table's `rows` column is that many tests: 'a refusal that names no frame reads as a
request that did not go through' has two rows and counts as two.

After step 5.24, run `npx vitest run src/features/intel/specialists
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
  `@ts-ignore`, no `eslint-disable`. A reply from the data source is `unknown` until a guard of
  `lib/guard.ts` has read it. A value that a guard narrowed isn't narrowed inside a callback
  written after it: keep it in a `const` first.
- A hook calls the clock it is given, and never `Date.now()` by name outside its default argument.
- Default to no comment. Where one is needed it is one or two lines that say why, never more than
  three comment lines together. No plan step, no history, no emoji.
- The strings a trader reads are given in the plan in quotes. Copy them by character.
- Tests: nothing is mocked except `console.error` in a test of a failed read. No fake timers, no
  `setTimeout` waits, no sleeps. A test waits with `waitFor`, and a test that asserts that nothing
  happened first runs `await act(async () => {})` and names its control, as the plan's line 3113
  says.
- A test never asserts a total number of requests, except the two five-page tests (N55).
- Add no export, file, option, or abstraction that the plan doesn't name.
- You may create or edit files only under `frontend/src`. Nothing else: not `tasks/`, `docs/`,
  `config/`, `skills/`, `src/`, `tests/`, `scripts/`, `frontend/contract/`, `package.json`, a lock
  file, or any dot file.
- End every file you write with one newline.

## The report

The report is `D:\bs-worktrees\intel-part2-leg2-report.md`, outside the worktree so that the
worktree stays clean. **Create it before C1 and add to it after every commit**, so that a stop at
any point leaves a record. When you finish, or when you stop early, also print it as your last
message. It holds:

1. A table with one row for each step, C1 to C3 among them: the step, the commit (`git -C
   D:\bs-worktrees\bs-intel-part2 log --oneline -1` after the commit), the verify command's
   `Test Files` and `Tests` lines as printed, and for a G step the type check's `tsc_exit` line.
2. The mutation of step 5.20: every test that failed under it, the message of the paging test,
   and the two lines that show it was undone.
3. Every place where the output differed from the plan's prediction, with the output.
4. Anything you claim but didn't run a command for, marked as not run.
5. Anything in the plan that you found ambiguous, and the reading you took.
6. At the end: the output of `git -C D:\bs-worktrees\bs-intel-part2 status --porcelain` and of
   `git -C D:\bs-worktrees\bs-intel-part2 log --oneline 249dde69..HEAD`.

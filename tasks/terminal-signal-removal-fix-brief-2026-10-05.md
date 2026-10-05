# Brief: three fixes from the code review of the signal removal

The branch `terminal-signal-removal` takes signals out of the terminal, the React frontend under
`frontend/`. Its code review found no blocker and seven minor items. Three of them are yours: one
test to add, and two pieces of code that the removal left with no reader. Each is its own commit.
Nothing here changes what a trader sees.

## Where you work

| | |
| --- | --- |
| Worktree | `D:\bs-worktrees\bs-signal-removal` |
| Branch | `terminal-signal-removal` |
| Base, which your first command must print | `82e4dbb71945fce24eec7959120c6e536849462c` |
| Directory for every `npx` command | `D:\bs-worktrees\bs-signal-removal\frontend` |
| Commit message files | `e3-msg-fix1.txt`, `e3-msg-fix2.txt`, `e3-msg-fix3.txt` at the worktree root, untracked, never committed |
| Your report | `D:\bs-worktrees\bs-signal-removal\tasks\terminal-signal-removal-fix-report-2026-10-05.md`, untracked, never committed by you |

Your first command is `git -C D:\bs-worktrees\bs-signal-removal rev-parse HEAD`. If it doesn't
print the base, stop and say what it printed.

This brief lives in the main tree. Read it there, and write nothing in the main tree.

## The files that are yours

| Fix | Files, all under `frontend/src/` |
| --- | --- |
| 1 | `store/overlaySettings.test.ts` |
| 2 | `features/chart/overlays/draw.test.ts` |
| 3 | `services/datasource/MockDataSource.ts`, `services/datasource/MockDataSource.test.ts`, `services/mock/history.ts` |

No other file is yours. If a fix seems to need an edit anywhere else, stop.

## How to read a step

- A line number is a hint, and the quoted text is the anchor. A quoted text that isn't in the file
  is a stop: don't adapt the edit.
- Use `Edit` only, never `sed`. Copy characters exactly, the long dash in an existing line too.
- Within one file, work from the bottom upward, so that the line hints above your edit stay true.

## Fix 1: pin the load of a current stored profile

**Why.** The plan says that a browser profile written by the build in production loads clean,
with its old `signals` and `bias` keys still in it and nothing reading them. The two tests that
were meant to pin this call `withOverlayDefaults` directly. A profile at the current store version
never reaches that function, because the store runs its migration only when the stored version
differs. So the claim has no test on the path such a profile takes.

**The edit.** In `store/overlaySettings.test.ts`, in the block
`describe('overlaySettings persistence reachability (D461)', ...)`, add one test after the last
one in the block. The last one is
`it('delivers the news master to the version-4 blob a browser holds today', ...)`, and it ends
near line 348. Put a blank line before the new test. The new test:

```ts
  it('installs a current-version blob that still carries the signal and bias keys', async () => {
    // Same version, so the migration does not run and the stored gear is installed as
    // it is. `absorption` and `sizeMode` are seeded away from their defaults on purpose.
    seed(OVERLAY_STORE_VERSION, {
      ...OVERLAY_DEFAULTS,
      pinsGear: { absorption: false, sweeps: true, reactions: true, signals: true, bias: true, sizeMode: 'static' },
    });
    const gc = await rehydrate();
    expect(gc.pinsGear.absorption).toBe(false);
    expect(gc.pinsGear.sizeMode).toBe('static');
  });
```

`seed`, `rehydrate`, `OVERLAY_STORE_VERSION`, and `OVERLAY_DEFAULTS` are already in the file.

**Show that the test can fail.** The behaviour already exists, so the test passes on arrival.
Before you commit, show once that it reads the stored blob:

1. Comment out the whole `seed(...)` statement of the new test, all four lines of it.
2. Run `npx vitest run src/store/overlaySettings.test.ts`. The new test must fail on
   `expect(gc.pinsGear.absorption).toBe(false)`, and the other 42 must pass. Paste the failing
   assertion into the report.
3. Restore the four lines exactly, and run the command again: 43 passed.

If step 2 passes, or fails on another line, or another test fails, stop.

**Commit.** Subject: `test(store): pin a current blob with stale gear keys`.

```powershell
git -C D:\bs-worktrees\bs-signal-removal commit --only -F e3-msg-fix1.txt -- frontend/src/store/overlaySettings.test.ts
```

## Fix 2: remove the canvas spy's clip model, which no test reads

**Why.** `spyCtx()` in `features/chart/overlays/draw.test.ts` records which clip each fill and
each stroke was drawn under, and how deep the save stack is. Only the tests of the bias capsule
read those records, and those tests left with the capsule. The type check can't see it, because
the fields are properties of a returned object.

Check first that nothing reads them. From `D:\bs-worktrees\bs-signal-removal\frontend`:

```powershell
git grep -n -E "\.(fillClips|strokeClips|rectArgs|depth)\b" -- src/features/chart/overlays/draw.test.ts
```

It must print nothing. If it prints a line, stop.

**The edits**, all inside `spyCtx()`, from the bottom upward.

2a. In the returned object, delete this getter (near line 194):

```ts
    get depth() {
      return depth;
    },
```

2b. In the same object, delete these three lines (near lines 187 to 190). The line `strokes,`
that sits between them stays:

```ts
    rectArgs,
```

```ts
    fillClips,
    strokeClips,
```

2c. In `stroke()`, delete the line `strokeClips.push(clipRect);`.

2d. Replace the `clip` method:

```ts
    clip() {
      clipRect = rectArgs[rectArgs.length - 1] ?? null;
    },
```

with:

```ts
    clip() {},
```

2e. In `fill()`, delete the line `fillClips.push(clipRect);`.

2f. Replace the `rect` method:

```ts
    rect(x: number, y: number, w: number, h: number) {
      rectArgs.push({ x, y, w, h });
      rects += 1;
    },
```

with:

```ts
    rect() {
      rects += 1;
    },
```

2g. In `restore()`, delete these two lines:

```ts
      clipRect = clipStack.pop() ?? null;
      depth -= 1;
```

2h. In `save()`, delete these two lines:

```ts
      clipStack.push(clipRect);
      depth += 1;
```

2i. Near lines 62 to 79, the declarations. Today the file reads, from
`const alphaStack: number[] = [];` to the comment that starts `// L4.`:

```ts
  const alphaStack: number[] = [];
  // The clip rect's own numbers. `rects` stays a count for the arms that only ask whether
  // one was drawn.
  type Rect = { x: number; y: number; w: number; h: number };
  const rectArgs: Rect[] = [];
  let rects = 0;
```

then thirteen more lines, from the comment that starts `// F3. The clip a fill was subject to`
down to `let depth = 0;`. After your edit, the same stretch reads:

```ts
  const alphaStack: number[] = [];
  let rects = 0;
```

and the next line is the comment that starts `// L4. A stroked path with its own segment`.
Everything between `let rects = 0;` and that comment is deleted, and so are the four lines
between `const alphaStack` and `let rects = 0;`.

2j. Near line 57, replace this comment line:

```ts
  // alpha captured at each fill() — the only way to see the D75 invalidated dim.
```

with:

```ts
  // alpha captured at each fill(): the only way to see the no-print dim.
```

**Check.** These two commands, from `frontend`:

```powershell
git grep -n -E "fillClips|strokeClips|rectArgs|clipStack|clipRect|depth|\bRect\b" -- src/features/chart/overlays/draw.test.ts
npx vitest run src/features/chart/overlays/draw.test.ts
```

The first must print nothing. If it prints a line that one of the edits above doesn't cover,
stop and put the line in the report. The second: 99 passed, the same count as before your edit.

**Commit.** Subject: `test(chart): drop the canvas spy's unread clip model`.

```powershell
git -C D:\bs-worktrees\bs-signal-removal commit --only -F e3-msg-fix2.txt -- frontend/src/features/chart/overlays/draw.test.ts
```

## Fix 3: remove the mock's filter forwarding, which nothing reads

**Why.** The mock data source copies a request's nested `params` into the bag it hands
`getMockHistory`. The only key `getMockHistory` ever read from that copy was the `outcome` filter
of the blocked attempts table, which left with the table. It now reads three paging values and
nothing else.

Check first. From `frontend`:

```powershell
git grep -n -E "params\.[a-zA-Z_]+" -- src/services/mock/history.ts
```

It must print three lines, for `params.before`, `params.since`, and `params.limit`. A fourth
line is a stop.

**The edits.**

3a. `services/datasource/MockDataSource.ts`, in the `case 'get_history'` block (near line 176).
Delete these eight lines:

```ts
        // Forward the nested per-domain filters (real backend: `msg.params`) into the flat
        // mock bag `getMockHistory` reads. Spread the filters FIRST so the top-level paging args (before/since/limit) always WIN — a
        // nested `params.{before,since,limit}` must never shadow the pager (FIX 7).
        const domainFilters =
          typeof params.params === 'object' && params.params !== null
            ? (params.params as Record<string, unknown>)
            : {};
```

and

```ts
          ...domainFilters,
```

The call then reads:

```ts
        return getMockHistory(domain, product, {
          before: numOrUndef(params.before),
          since: numOrNull(params.since),
          limit: numOrUndef(params.limit),
        });
```

3b. `services/mock/history.ts`, in `export interface HistoryParams` (near line 753). Delete the
line `  [k: string]: unknown;`. The interface keeps `before`, `since`, and `limit`.

3c. `services/datasource/MockDataSource.test.ts` (near line 37). The test
`'top-level paging args win over nested params.{before,since,limit} (FIX 7)'` stays, with its
title and its body. Only its comment changes. Replace:

```ts
    // A nested pager inside `params` must NOT shadow the real top-level paging: the mock
    // forwards the domain filters FIRST, then the paging args, so the top-level limit wins.
```

with:

```ts
    // A nested pager inside `params` must NOT shadow the real top-level paging: the mock
    // reads the three paging args from the top level only.
```

**Check.** From `frontend`, one command at a time:

```powershell
git grep -n "domainFilters" -- src
npx vitest run src/services/datasource/MockDataSource.test.ts src/services/mock/fixtures/contract.test.ts
```

The first must print nothing. The second: 14 and 70 passed.

**Commit.** Subject: `refactor(mock): drop the unread history filter bag`.

```powershell
git -C D:\bs-worktrees\bs-signal-removal commit --only -F e3-msg-fix3.txt -- frontend/src/services/datasource/MockDataSource.ts frontend/src/services/datasource/MockDataSource.test.ts frontend/src/services/mock/history.ts
```

## Commands and commits

Run every `npx` command from `D:\bs-worktrees\bs-signal-removal\frontend`, in PowerShell, one at
a time, with a timeout of 300000 ms. The host is short of memory.

Never run any of these. They belong to the session that dispatched you, or they damage the tree:

- `npx tsc -b`, a whole `npx vitest run` with no file, `npx eslint`, `npm run knip`, any
  `npm run headless:*` script.
- `npm install`, `npm ci`, `npm run build`, `git clean`. `frontend\node_modules` is a junction
  into another tree; never write or delete under it.
- `git stash`, `git reset`, `git checkout` or `git switch` to another branch,
  `git commit --amend`, `git push`, a commit with `--no-verify`, and any `docker` command.

Each commit message has a body of two to five lines that says what changed and why, wrapped at
72 columns. No em dash and no double hyphen, so don't quote a command flag in a message. No
attribution line of any kind.

Before each commit, run `git -C D:\bs-worktrees\bs-signal-removal status --short`. It must list
only the files of the fix you are committing, and as untracked only your report and your message
files. Anything else is a stop. After each commit, run
`git -C D:\bs-worktrees\bs-signal-removal show --stat --format=%H HEAD` and put the sha and the
file count in the report. If a hook refuses a commit, fix what it names in the message. If it
names something in the code, stop.

## When to stop

- The first command doesn't print the base.
- A quoted text is not in the file.
- A check prints something the step doesn't expect, or a test count differs from the one given.
- A fix would need an edit to a file that the table above doesn't name.

To stop: change nothing more, don't revert, and don't commit a part of a fix. Write in the report,
under `OPEN`, the file and line, the text you looked for, and the output of the command that
showed the problem. Under `DONE`, list what is already applied in the working tree. Then return.

## The report

Create it before you edit anything. Start it with:

```
STATUS: <running, done, or stopped>
LAST UPDATED: <a UTC time pasted from a command, not typed>
DONE: <each commit with its sha; or the applied edits of an unfinished fix>
NEXT: <the single next edit or command>
OPEN: <every stop, and every check you did not run>
```

Under it: the output of the first command; for fix 1, the failing assertion of the run with the
seed commented out, and the summary line of the run after it; for each fix, the result of each
check; and the three commit shas. A check you didn't run is written as not run.

## After you return

The dispatching session runs `npx tsc -b`, the whole suite, eslint, and knip on your last commit.
The whole suite should then count 2517 tests in 185 files. A type error that your file-scoped
tests can't see shows there, and it comes back to you as a fix on top, never as an amended commit.

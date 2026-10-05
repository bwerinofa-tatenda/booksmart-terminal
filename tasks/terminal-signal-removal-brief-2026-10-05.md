# Brief: take signals out of the terminal, one phase per dispatch

**Carry out now: Phase 3, the wire layer.** The other phases are not yours in this run. Phases 1
and 2 are done and on the branch.

The terminal (the React frontend under `frontend/`) stops showing trading signals: first on the
chart, then in Intel, then in the wire layer. The backend and Telegram are not touched. The plan
holds every edit as exact text. This brief tells you where to work, which lines of the plan to
read, how to commit, and when to stop.

## Where you work

| | |
| --- | --- |
| Worktree | `D:\bs-worktrees\bs-signal-removal` |
| Branch | `terminal-signal-removal` |
| Directory for every `npx` and `git grep` command | `D:\bs-worktrees\bs-signal-removal\frontend` |
| The plan, read only | `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\tasks\terminal-signal-removal-plan-2026-10-04.md` |
| Commit message files | `e3-msg-<phase><r or g>.txt` at the worktree root, untracked, never committed |

This brief and the plan live in the main tree. Read them there, write nothing in the main tree, and
don't copy them into the worktree. The worktree holds an older copy of the plan at the same relative
path: it is revision 0 and it is wrong for this base, so don't open it.

## The three phases

| Phase | Base, which your first command must print | Plan lines | Report, in the worktree |
| --- | --- | --- | --- |
| 1, the chart | `5f2533ac37e01143ec65156ecec54c1e06a73698` | 306 to 850 | `tasks/terminal-signal-removal-phase1-report-2026-10-05.md` |
| 2, Intel | `e41a9e7f5aeb1c726bbdac26752dcf4a6cdb33a0` | 852 to 1041 | `tasks/terminal-signal-removal-phase2-report-2026-10-05.md` |
| 3, the wire layer | `374430dbea4718950d9974adcd4f10f7164dd4dd` | 1043 to 1166 | `tasks/terminal-signal-removal-phase3-report-2026-10-05.md` |

Your first command is `git -C D:\bs-worktrees\bs-signal-removal rev-parse HEAD`. If it doesn't
print your phase's base, stop and say what it printed.

## What to read in the plan, by line

Read with `Read`, using `offset` and `limit`. Read the rules first, then your phase.

| Lines | What it is |
| --- | --- |
| 252 to 271 | The rules for every step. They bind you. |
| 1288 to 1291 | The hard stops. |
| 308 to 356 | 1R, the red step of Phase 1 |
| 358 to 403 | 1G items 1 to 6 |
| 404 to 604 | 1G item 7, `overlays/pins.ts` |
| 605 to 669 | 1G items 8 to 13 |
| 670 to 822 | 1G item 14, the test files |
| 823 to 850 | 1G item 15, and the checks you run before the green commit |
| 854 to 909 | 2R |
| 911 to 1031 | 2G items 1 to 10 |
| 1032 to 1041 | The checks of 2G |
| 1045 to 1076 | 3R |
| 1078 to 1159 | 3G items 1 to 10 |
| 1160 to 1166 | The checks of 3G |

Don't use anything below line 1303 of the plan. Those are working notes, and some of them describe
an older base.

The plan's section for your phase is part of this brief: a file it names is a file this brief
names. Every such file is under `frontend/`. A file that the section doesn't name is not yours.

## How to read a step

- **A line number is a hint.** The anchor is the quoted text or the named symbol. A line number
  that is off by a few lines is not a problem when the text or the symbol is there.
- **A find text that isn't in the file is a stop.** So is a named symbol that isn't there. Don't
  adapt the edit. This outranks the rule in your own instructions about taking the closest reading.
- **Code blocks in the plan sit inside list items**, so they carry three to five extra spaces of
  indent. Remove that indent and match the file's own.
- **Copy characters exactly**, the ones outside ASCII too: `×`, `√`, `→`, and the long dash in
  existing strings and test titles. Use `Edit` and `Write` only, never `sed`.
- **Within one file, work from the bottom upward**, so the line hints above your edit stay true.
- **After the deletes in a file, look for what they orphaned.** You can't run the type check, and
  it refuses an import or a helper with no reader left. Phase 1 missed one: `pickHit` in
  `overlays/draw.test.ts` lost its last reader with a deleted block, and the fix came as a third
  commit, `af7d0415`. For each name a file imports, `git grep -n -w <name> -- <file>` that prints
  only the import line means the name leaves the import. This is the plan's own rule ("remove an
  import only when your delete made it unused"), and each such removal goes in the report.
- **Phase 2 and Phase 3 read files that an earlier phase edited.** Where the plan gives a line
  number of `15ce7af2` for such a file, the line has moved up; the quoted text is the anchor.
- **A line range that cuts through something that stays.** Where the plan deletes by line range
  and the range would cut a comment in half, or take a rule or a line that a staying part still
  uses, keep what stays, remove what the item names, and write the spot under `OPEN`. Phase 2 did
  this twice in `intel.css`, and both were right. This is for a range only; a quoted find text
  that isn't there is still a stop.
- **An export that your deletes leave with no reader, in a file your phase doesn't name.** You
  can't run knip, and it reports such an export. Phase 2 left one: `rangeBounds` in
  `components/RangePicker.tsx` lost its three readers with the deleted hooks, and the fix came as
  another commit, `0cff9362`. Before you delete a file, note each name it imports from a file
  that stays. After the deletes, `git grep -n -w <name> -- src scripts` that prints only the
  line that declares the name means the export is orphaned. Don't edit that file: list the name
  and its file under `OPEN`, and the dispatching session removes it.

## The order of work

1. Run the first command and check the base.
2. Create your report file with its `STATUS` block before you edit anything.
3. The red step: add the tests, run the command the step gives, and check that the failures are
   the ones it names and no others. Paste the run's summary and the failing assertion messages
   into the report. Commit.
4. The green step: do the items in the plan's order. Run each check an item gives when you finish
   that item. Then run the checks at the end of the green step, one command at a time, and put
   each result in the report. Commit only when every count and every `git grep` result matches.
5. Update the report and return.

## Commands

Run from `D:\bs-worktrees\bs-signal-removal\frontend`, in PowerShell:

```powershell
Set-Location D:\bs-worktrees\bs-signal-removal\frontend; npx vitest run <the files the step names>
```

Give a vitest command a timeout of 300000 ms. Run one at a time, never two together: the host is
short of memory.

Yours to run: the file-scoped `npx vitest run <files>` commands and the `git grep` commands that
your steps give, and `git status`, `git add`, `git rm`, `git commit`, `git log`, and `git show` in
the worktree.

Never run any of these. They belong to the session that dispatched you, or they damage the tree:

- `npx tsc -b`, a whole `npx vitest run` with no file, `npx eslint`, `npm run knip`, any
  `npm run headless:*` script.
- `npm install`, `npm ci`, `npm run build`, `git clean`. `frontend\node_modules` is a junction into
  another tree; never write or delete under it.
- `git stash`, `git reset`, `git checkout` or `git switch` to another branch, `git commit --amend`,
  `git push`, a commit with `--no-verify`, and any `docker` command.

## Commits

Two per phase, red then green, with the subjects below. Each message has a body of two to five
lines that says what changed and why, wrapped at 72 columns. No em dash, no double hyphen, so don't
quote a command flag in a message. No attribution line of any kind.

| Phase | Red subject | Green subject |
| --- | --- | --- |
| 1 | `test(chart): pin the absence of signal and bias pins` | `feat(chart): remove signal and bias pins` |
| 2 | `test(intel): pin an intel page with no signals` | `feat(intel): remove the signal board and its feed` |
| 3 | `test(ws): pin a terminal with no signal topics` | `feat(ws): drop signal topics, types and mocks` |

Before each commit, run `git -C D:\bs-worktrees\bs-signal-removal status --short`. It must list
only files that your step names, and as untracked only your report and your message files. Anything
else is a stop.

The red commit names its test files:

```powershell
git -C D:\bs-worktrees\bs-signal-removal add -- <a test file that is new>
git -C D:\bs-worktrees\bs-signal-removal commit --only -F e3-msg-1r.txt -- <the test files of the red step>
```

Only 2R creates a file, so only 2R needs the `add`. The green commit takes everything under
`frontend`, which the status check has just shown to be yours:

```powershell
git -C D:\bs-worktrees\bs-signal-removal commit --only -F e3-msg-1g.txt -- frontend
```

Delete a file with `git rm`, as the plan says. After each commit, run
`git -C D:\bs-worktrees\bs-signal-removal show --stat --format=%H HEAD` and put the sha and the file
count in the report. If a hook refuses the commit, fix what it names in the message; if it names
something in the code, stop. The report and the message files are never committed: the dispatching
session commits the reports.

## When to stop

Stop on any of these, as well as on the plan's hard stops at lines 1288 to 1291:

- The first command doesn't print your phase's base.
- A find text or a named symbol is not in the file.
- A check `git grep` prints a line of code where the step expects nothing or a fixed count.
- A red step fails on an assertion the step doesn't name, or passes.
- A file-scoped test count differs from the one the step gives.
- A step would need an edit to a file that your phase's section doesn't name.

To stop: change nothing more. Don't revert and don't commit a part of a green step. Write in the
report, under `OPEN`, the file and line, the text you looked for, and the output of the command
that showed the problem. Under `DONE`, list the items of the step that are already applied in the
working tree. Then return.

A comment line that still names a signal, a bias mark, a capsule, or the board after your edits is
the one thing you settle yourself: reword it by removing the clause, as the plan's rules say, and
list each such line in the report with its file and line.

## The report

Start it with:

```
STATUS: <running, done, or stopped>
LAST UPDATED: <a UTC time pasted from a command, not typed>
DONE: <each commit with its sha; or the applied items of an unfinished step>
NEXT: <the single next edit or command>
OPEN: <every stop, every reworded comment, every check you did not run>
```

Under it, in this order: the output of the first command; the red run's summary and failing
assertions; each green item with the result of its check; the results of the closing checks; and
the two commit shas. A check you didn't run is written as not run.

## After you return

The dispatching session runs `npx tsc -b`, the whole suite, eslint, and knip on your green commit.
A type error that your file-scoped tests can't see shows there. It comes back to you as a fix on
top of your commit, never as an amended commit.

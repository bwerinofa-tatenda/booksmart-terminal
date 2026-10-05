# Brief: review the branch that takes signals out of the terminal

One review of the whole branch, before it merges into `main`. The terminal is the React frontend
under `frontend/`. The branch removes everything that shows a trading signal there: on the chart,
in Intel, and in the wire layer. The backend keeps publishing signals and Telegram keeps
delivering them; neither is touched.

## Where you read and where you write

| | |
| --- | --- |
| Worktree, read only | `D:\bs-worktrees\bs-signal-removal` |
| Branch | `terminal-signal-removal` |
| Range | `15ce7af2..59a93815` (head `59a9381540df1a73b4ef2e00b0ee1ad9c7574331`) |
| The plan, read only | `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\tasks\terminal-signal-removal-plan-2026-10-04.md` |
| Your report, the only file you write | `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\docs\terminal-signal-removal-code-review-2026-10-05.md` |

Your first command is `git -C D:\bs-worktrees\bs-signal-removal rev-parse HEAD`. It must print the
head of the range. If it prints anything else, stop and say what it printed.

The plan lives in the main tree, and the worktree holds an older copy of it at the same relative
path. That copy is revision 0 and is wrong for this base, so don't open it.

## The request, in the operator's words

Three sentences from two messages, as typed:

```text
I want to do 2 things: take signals out of the terminal completely, from the charts and then from intel. this is the first part: cleaning up.

everything signal related goes

I like the design of the signal cards keep that somewhere.
```

The redesign of Intel is a later task and is not in this range.

## What to read in the plan, by line

| Lines | What it is |
| --- | --- |
| 24 to 111 | The contract: four deliverables, checks C1 to C11, the anti-goals, and the notes of revision 1. This is what the branch is held to. |
| 158 to 250 | The decisions, D-1 to D-16. |
| 252 to 271 | The rules every step was carried out under. |
| 306 to 850 | Phase 1, the chart. |
| 852 to 1041 | Phase 2, Intel. |
| 1043 to 1166 | Phase 3, the wire layer. |
| 1174 to 1190 | The test count at each point. |
| 1192 to 1237 | The borderline items B1 to B14 and the wording W1 to W6, with what was taken. |
| 1268 to 1301 | The risks. The plan names the replacement of `drawNewsPins` as the step to read first. |
| 1463 onward | The stay-list that check C2 is read against. |

The other working notes below line 1303 describe an older base in places. Don't hold the branch to
them.

## The commits

Oldest first. Against `15ce7af2` the branch changes 83 files under `frontend/` (316 lines added,
8304 deleted) and adds 19 files under `tasks/`.

| Commit | What it is | Written by |
| --- | --- | --- |
| `5f2533ac` | Step 0: the signal card design reference under `tasks/signal-card-reference-2026-10-04/` | this session |
| `c1c138df` | 1R: three tests that pin a chart with no signal or bias pins, red | implementer |
| `a245908b` | 1G: the chart removal, 23 files | implementer |
| `af7d0415` | An import in `overlays/draw.test.ts` that 1G left with no reader | this session |
| `e41a9e7f` | The Phase 1 report | implementer, filed as written |
| `e6c3851e` | 2R: three tests that pin an Intel page with no signals, red | implementer |
| `fe325c19` | 2G: the Intel removal, 40 files, 29 of them deleted | implementer |
| `0cff9362` | `rangeBounds` in `components/RangePicker.tsx`, which 2G left with no reader | this session |
| `374430db` | The Phase 2 report | implementer, filed as written |
| `f1340d96` | 3R: three tests that pin a terminal with no signal topics, red | implementer |
| `b0f5134a` | 3G: the wire layer, 20 files, 6 of them deleted | implementer |
| `59a93815` | The Phase 3 report | implementer, filed as written |

Two commits are this session's own code, and the plan names neither file: `af7d0415` and
`0cff9362`. Review them like the rest.

The implementer wrote one report per phase, filed on the branch as written:
`tasks/terminal-signal-removal-phase1-report-2026-10-05.md`, and the same name with `phase2` and
`phase3`. Each holds the red run with its failing assertions, the result of every check, and the
comment lines the implementer reworded on its own reading.

## What this session already ran

These are measurements, not conclusions about the code. The captures are in the session's
scratchpad and aren't needed to review; the numbers are here so that you don't run the commands
again. The host is short of memory.

All of it was run in the worktree at `b0f5134a`. The head differs from that commit by the Phase 3
report alone.

| Check | Base `15ce7af2` | Head of the branch |
| --- | --- | --- |
| C1, the grep for signal names | 757 | 0 |
| C2, files that still say "signal" | not run | 43, exactly the plan's list |
| C3, `git diff` outside `frontend/` and `tasks/` | | empty; the contract file gained 4 lines and lost none |
| C4, `npx tsc -b --force` | exit 0 | exit 0 |
| C5, `npx vitest run` | 201 files, 2758 tests | 185 files, 2516 tests, all passed |
| C6, `npx eslint .` | 9 errors | 4 errors, all among the base's 9 |
| C7, `npm run -s knip` | 37 lines on stdout | 37 lines, no item the base lacks |
| C8, `pytest tests/websocket` | 340 passed | 340 passed |
| C9, `npm run headless:p9` | | exit 0, both pictures viewed |
| `npm run headless:p12`, not a contract check | 26 of 28 on record | 26 of 28, exit 1 |

Three things that this session already knows, so that you don't spend time finding them again:

- **C6 can't pass as it is worded.** Two of the four remaining eslint errors are in files the plan
  edits, on lines it doesn't change: `features/chart/MarkerInfoCard.tsx:49` and
  `features/chart/MarkerInfoCard.test.tsx:103`. The other two are `LadderBars.tsx:33` and
  `useChartHeatmap.ts:121`. The wording is amended at the merge. Say whether you agree that the
  four predate the branch.
- **The two `headless:p12` failures predate the branch.** The script asks for a `.spc-conf`
  element and for six `.spc-pip` elements on the specialists page. No file under `frontend/src`
  names `.spc-conf` at the base, and `PIP_COUNT` in `FusionStrip.tsx` is 5. The branch changes
  neither the script nor `features/intel/specialists`. The fix is handed to the operator and is not
  in this range.
- **One open item in the Phase 3 report is wrong.** It says the export `mulberry32` in
  `services/mock/prng.ts` lost its last reader. `services/mock/fixtures/regimeCoherence.test.ts:14`
  still imports it, and nothing was edited.

## What you may run

- `git` read commands in the worktree: `log`, `show`, `diff`, `grep`, `ls-files`.
- A file-scoped `npx vitest run <files>` from `D:\bs-worktrees\bs-signal-removal\frontend`, in
  PowerShell, one at a time, with a timeout of 300000 ms.

Don't run `npx tsc -b`, a whole `npx vitest run`, `npx eslint`, `npm run knip`, a headless script,
`npm install`, `npm run build`, or any `docker` command. Don't edit, check out, stash, or reset
anything in the worktree: a mutant you would apply is argued instead, and labelled as argued. This
change is outside the three paths where the project applies the mutation routine, and the red
commits are the evidence that each new test can fail (`git show <red sha>` and the phase reports).

## Where to look hardest

These are questions. None of them is a finding of mine.

1. **Did anything leave the chart that isn't a signal arrow or a bias capsule?** The anti-goal
   names what stays: large trades, news marks, the heatmap, key levels, the profile, and the
   absorption, sweep, and reaction pins. `overlays/pins.ts` lost the most, and `drawNewsPins` was
   replaced whole. Two changes to a news mark are intended (B5): a tablet that a capsule covered
   draws whole, and a Medium release that a capsule hid draws its lesser mark. Any other change to
   what a news mark draws or to what a hover picks is a defect.
2. **Is anything of a signal still reachable in the terminal?** A subscription, a store, a history
   domain, an event type, a mock, a route, a persisted key, a style rule with no element left, a
   headless script. C1 and C2 are greps over names, so say what they can't see.
3. **Can each new test fail?** Nine tests were added in three red commits, and each pins an
   absence. For each, name the production edit that would turn it red. A test that would stay
   green if the removed thing came back is decorative.
4. **Did a deleted test pin behaviour that stays?** 251 tests leave (the suite is 242 smaller with
   the nine added), most of them with the files they tested. Some were deleted out of files that
   stay (`overlays/draw.test.ts`,
   `engine/ChartEngine.test.ts`, `markerCardContent.test.ts`, `useOverlayData.test.ts`,
   `intelHistory.test.tsx`, `contract.test.ts`). Check that no deleted block was the only test of
   something a trader still sees.
5. **Stored browser settings.** A profile written by the build in production holds `signals` and
   `bias` keys in its overlay settings. The plan says such a blob loads clean with the stale keys
   inert, with no version bump (C10, and the anti-goal on `OVERLAY_DEFAULTS_REV`). Check that
   against the code, and look for any other stored key that named a signal.
6. **The contract file.** `frontend/contract/ws_contract.json` must keep its `events` and
   `history` blocks byte for byte and gain one key, `terminal_unused`. A Python test under
   `tests/websocket/` reads the same file, and the server still publishes every topic in it.
7. **What the removal orphaned.** The type check and knip see an unused import and an unused
   export. They don't see a style rule nobody matches, a fixture nobody loads, a prop always passed
   the same value, or a branch that can no longer be taken.
8. **What nobody asked for.** An edit outside the plan's named files, a rename, a tidy-up, new
   Intel content, a new empty state.

## The report

Create the report with its status block before you investigate anything, and write each section
when it is finished. Number the findings and rank each as blocker, major, or minor. For each, give
the file and line against the head of the range. Give the command with its output, or the label
"analytic" where you ran none. Give the fix in one line. Report a suspicion that you refuted, with
what you checked.
End with one line per contract check, C1 to C11: met, not met, or not checked by you.

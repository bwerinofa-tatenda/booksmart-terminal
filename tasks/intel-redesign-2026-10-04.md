# Intel redesign, in two parts: signals leave the terminal, then Intel is redesigned

## STATUS

- **STATUS:** part 1, the removal, is merged into `main` (`c3786f9a`, D627). The operator gave the
  go to deploy it at 2026-10-05T05:30:51Z. The deploy was held for host memory until 05:54:59Z,
  and it starts with the commit that carries this line (see NEXT). The stale things the operator's
  audit question turned up are fixed and pushed. All three phases, the chart, Intel, and the wire layer, passed their gates; the code
  review found no blocker and nothing major, and the three fixes taken from it are in the merge.
  Part 2, the redesign, is the operator's to plan in a different session (ruling of 2026-10-05),
  and this session doesn't open it.
- **LAST UPDATED:** 2026-10-05T05:54:09Z (pasted), session `booksmart-terminal-e3`, at the hold of
  the deploy. Before that, 2026-10-05T02:35:24Z, after the merge, the messages to the peer
  sessions, and the removal of the worktree.
- **DONE:**
  - The session's ownership of priority item 4 is recorded and pushed (`6afb3a93`), and both peer
    sessions were told by message.
  - The size of the removal was measured for the operator's question (section "Seed measurements").
  - The operator's scope ruling and go for planning are in the register. The same commit carries
    this file and logs the planner's dispatch (`c54a948f`).
  - The removal plan, `tasks/terminal-signal-removal-plan-2026-10-04.md`, written by `opus-planner`
    (Opus 5.5 at high) against `c54a948f` and filed in the commit that carries this line. Its
    STATUS is complete and its CONTRACT is unfrozen. It left nothing else in the tree: the only
    other change `git status` showed at 20:54Z was another session's `.gitignore` line. I changed
    five places in it for the prose linter (four serial commas and one ellipsis), and one heading
    lost its comma with them (`5af211e1`).
  - The operator's go is in the register, with this log's account of it and the planner's second
    brief (`d4b22d88`). That commit is the heatmap session's routing commit: both sessions staged in
    the shared index in the same seconds, and its commit took my three files with its own. Its
    subject doesn't name them. My register entry landed above the routing entry there, and the
    commit that carries this line puts the two in the order they were given.
  - The four baselines at `15ce7af2` are measured (section "Baselines at `15ce7af2`").
  - The worktree `D:\bs-worktrees\bs-signal-removal` exists on branch `terminal-signal-removal` at
    `15ce7af2`, with `frontend\node_modules` as a junction to the main tree's. No commit is on the
    branch yet.
  - The plan's step 1P was run at `15ce7af2` and printed 15 files, 317 insertions and 85 deletions:
    the news marks fix merged at `0ee80444`. By the plan's own rule, Phase 1 goes back to the
    planner.
  - The plan's step 0, the signal card design reference, is on the branch
    (`5f2533ac` on `terminal-signal-removal`, not on `main` until the merge):
    `tasks/signal-card-reference-2026-10-04/` with its `README.md`, 14 pictures, and the
    script that took eight of them. The three headless pictures didn't show the Decision section open, a
    blocked attempt open, or a bias row, so `extra-pictures.mjs` takes those. The mock feed has no
    bias row; the script puts two into the signal store, and the `README.md` says so. The prose
    gate needed the synced Google style, which a worktree doesn't have: it is copied into the
    worktree's `.vale/styles/Google/`, an ignored path.
  - The planner's revision 1 of the plan is filed, and its contract is frozen with the date
    2026-10-05 (`d7ecc8dc`). The planner left nothing else: the worktree was clean at `5f2533ac`. I
    dated the freeze, marked five of the plan's OPEN items settled, and added two serial commas for
    the prose linter. The plan's lines didn't move, and it isn't edited while a phase runs, because
    the brief cites it by line.
  - The implementer's brief, `tasks/terminal-signal-removal-brief-2026-10-05.md`, is filed
    (`2b87efa9`). One brief serves the three phases: its first line names the phase to carry out,
    and its table carries each phase's base.
  - Phase 1, the chart, is on the branch `terminal-signal-removal`: the red tests (`c1c138df`),
    the removal (`a245908b`, 23 files, 177 lines added and 2276 deleted), a one-line fix of mine
    (`af7d0415`), and the implementer's report filed as written (`e41a9e7f`). The leg stopped on
    nothing and reworded three comment lines on its own reading, which its report lists. Gates at
    `af7d0415`, run by this session in the worktree:

    | Gate | Base `15ce7af2` | After Phase 1 | Reading |
    |---|---|---|---|
    | `npx tsc -b` | exit 0 | exit 2 at `a245908b`, exit 0 at `af7d0415` | `overlays/draw.test.ts` still imported `pickHit`, whose last reader left with a deleted block. The plan's import edits didn't name it. |
    | `npx vitest run` | 201 files, 2758 tests | 201 files, 2662 tests, all passed | The plan's row for 1G, exactly. |
    | `npx eslint .` | 9 errors | 9 errors | The same files and rules. Four of them leave with Phase 2's deletes. |
    | `npm run -s knip` | 37 lines on stdout | 38 lines | One new: `getSignalsFor` in `store/signals.ts`, which lost its chart reader. Phase 2 deletes the file. A two-line configuration hint about `react-markdown` goes to stderr, which the base capture didn't include; neither `knip.json` nor the package's reader changed. |
  - Phase 2, Intel, is on the branch: the red tests (`e6c3851e`), the removal (`fe325c19`, 40
    files of which 29 are deleted, 21 lines added and 4932 deleted), a helper of mine removed
    (`0cff9362`), and the implementer's report filed as written (`374430db`). The leg stopped on
    nothing. In `intel.css` it departed from the plan's line ranges in two places, and I checked
    both against the base file and accept them: lines 3 to 8 would have cut the header comment in
    half, and lines 39 to 185 would have taken the narrow-screen rule of the briefs reader, which
    stays. The muted badge rule that left with the stylesheet has no user under `features/intel`
    and is defined in three other stylesheets. Gates, run by this session in the worktree:

    | Gate | After Phase 1 | After Phase 2 | Reading |
    |---|---|---|---|
    | `npx tsc -b` | exit 0 | exit 0 at `fe325c19` and at `0cff9362` | Clean. |
    | `npx vitest run` | 201 files, 2662 tests | 186 files, 2521 tests, all passed (at `fe325c19`) | The plan's row for 2G, exactly. Not re-run at `0cff9362`: the helper had no reader, which the type check covers for the tests too. |
    | `npx eslint .` | 9 errors | 5 at `fe325c19`, 4 at `0cff9362` | Four left with the deleted files. The fifth was the fast-refresh error on the helper's export. |
    | `npm run -s knip` | 38 lines on stdout | 38 at `fe325c19`, 37 at `0cff9362` | At `fe325c19` one new: `rangeBounds` in `components/RangePicker.tsx`, whose three readers were deleted signal hooks. The plan doesn't name the file. At `0cff9362` the items are the base's, with only line numbers moved. |

    The plan's step 1P at `374430db` prints 62 files, 258 lines added, and 7213 deleted. Every file
    is one a phase commit touched, except `components/RangePicker.tsx`, which is the helper's.
  - Phase 3, the wire layer, is on the branch: the red tests (`f1340d96`), the removal
    (`b0f5134a`, 20 files of which 6 are deleted, 39 lines added and 1091 deleted), and the
    implementer's report filed as written (`59a93815`). The leg stopped on nothing. Its report
    lists the comment lines it reworded and one helper and one import it removed in
    `MockDataSource.ts` when their last readers left. Its first open item is wrong, and nothing
    was edited for it: it says the export `mulberry32` in `services/mock/prng.ts` lost its last
    reader, and `services/mock/fixtures/regimeCoherence.test.ts:14` still imports it, which is
    why knip names nothing new. The whole branch against `15ce7af2`: 83 files under `frontend/`,
    316 lines added and 8304 deleted, and 19 files under `tasks/` (the card reference and the
    three reports). The checks, run by this session in the worktree at `b0f5134a`; the head,
    `59a93815`, differs from it by the report file alone:

    | Check | Base `15ce7af2` | Head of the branch | Reading |
    |---|---|---|---|
    | C1, the grep for signal names | 757 | 0 | Met. |
    | C2, files that still say "signal" | not run | 43 | Met: the plan's list exactly. No file is extra. No file is missing. |
    | C3, nothing outside `frontend/` and `tasks/` | | empty diff | Met. The contract file gained 4 lines and lost none. |
    | C4, `npx tsc -b --force` | exit 0 | exit 0 | Met. |
    | C5, `npx vitest run` | 201 files, 2758 tests | 185 files, 2516 tests, all passed | Met: the plan's row for 3G, exactly. Nine tests were added and 251 left. |
    | C6, `npx eslint .` | 9 errors | 4 errors | All four are among the base's nine. Two are in files the plan edits, so the check's wording needs its amendment (OPEN). |
    | C7, `npm run -s knip` | 37 lines on stdout | 37 lines | Met: no item the base lacks. |
    | C8, `pytest tests/websocket` | 340 passed (on `main`) | 340 passed, the contract test file alone 66 | Met. The tested tree was the worktree's `src\booksmart`. |
    | C9, `npm run headless:p9` | | exit 0 | Met. Both pictures viewed: the strip holds INTEL, SPECIALISTS, LATEST BRIEF, and KZ, and the briefs reader fills the page. |
    | C10, a stored settings blob with the old keys | | pinned | Met by the two `withOverlayDefaults` tests of 1R and 2R, which pass in the suite. |
    | C11, the card design reference | | present | Met: a picture for each card state, 14 files, and the commit that holds the source. |
    | `npm run headless:p12`, not a contract check | 26 of 28 on record, not re-run | 26 of 28, exit 1 | The two that fail are stale, and the branch touches neither the script nor the page they read, so the base fails them too (mechanism; OPEN). |
  - The reviewer's brief is filed with this line:
    `tasks/terminal-signal-removal-review-brief-2026-10-05.md`.
  - The code review is filed as the reviewer wrote it,
    `docs/terminal-signal-removal-code-review-2026-10-05.md`, with its `.gitignore` line
    (`4ba80b99`). `opus-code-reviewer` read `15ce7af2..59a93815` and left the worktree clean. No
    blocker, nothing major, and seven minor findings, F1 to F7. It answers the brief's eight
    questions: nothing but the arrow and the capsule left the chart, nothing of a signal is still
    subscribed, typed, mocked, or routed, each of the nine new tests can fail, and no deleted test
    was the only test of something that stays. What is taken from it is under DECIDED.
  - The card reference names the chart's marks (`82e4dbb7` on the branch, mine): the signal arrow,
    the bias capsule, and their hover cards, each with its source address at `15ce7af2`. It adds
    no picture. This is the review's F6 and the one item the trace lists as missing.
  - The trace of the diff against the request is done, by this session, and is the section "Trace
    to the request" below.
  - The fix brief is filed with this line:
    `tasks/terminal-signal-removal-fix-brief-2026-10-05.md`.
  - The three review fixes are on the branch, by `sonnet-implementer-high` from `82e4dbb7`, which
    stopped on nothing: the test for a current-version blob (`e68bf68d`), the canvas spy's clip
    model out (`a06026e0`), and the mock's filter forwarding out (`e5975cd9`). Five files, 16
    lines added and 45 deleted, and each diff is the brief's text. Its report is filed as written
    (`9003f535`), and the worktree is clean. The new test failed on its `absorption` assertion
    with its seed commented out. Gates at `e5975cd9`, run by this session in the worktree:

    | Check | Before the fixes | At `e5975cd9` | Reading |
    |---|---|---|---|
    | C1, the grep for signal names | 0 | 0 | Met. |
    | C2, files that still say "signal" | 43 | 43 | Met. |
    | C3, nothing outside `frontend/` and `tasks/` | empty diff | empty diff | Met. The contract file still loses no line. |
    | C4, `npx tsc -b --force` | exit 0 | exit 0 | Met. |
    | C5, `npx vitest run` | 185 files, 2516 tests | 185 files, 2517 tests, all passed | The one test added by fix 1. |
    | C6, `npx eslint .` | 4 errors | 4 errors | The same four, all among the base's nine. |
    | C7, `npm run -s knip` | 37 lines | 37 lines | The output is the same, line for line, as before the fixes. |
    | C9, `npm run headless:p9` | exit 0 | exit 0 | Re-run because fix 3 edits the mock data source the script runs on. |
  - The branch is merged into `main` (`c3786f9a`, parents `30b3e0de` and `9003f535`): 17 commits
    over 104 files, which add 849 lines and delete 8345. `main` had changed no file under `frontend/`
    since `15ce7af2`, and `git diff 9003f535 c3786f9a -- frontend` prints nothing, so the gates
    run at `e5975cd9` hold for `main`. C8 on `main` after the merge: `pytest tests/websocket`, 340
    passed.
  - The merge is recorded as D627 in `docs/work-inventory.md` (`15424ec2`).
  - The plan's C6 and C10 are reworded under one `AMENDED` line that names D627, and its test
    count table has the row for the review fixes. C6 now asks for no lint error that the base run
    did not report: two of the base's nine are in files the plan edits, on lines it doesn't change
    (`features/chart/MarkerInfoCard.tsx`, a fast-refresh export rule, and its test, an unused
    `_t`), and fixing them is outside a removal. C10 now names the third test, for a profile at
    the current store version. Both are met as amended. This is in the commit that carries this
    line.
  - The operator asked whether the removal renamed the overlay setting, and for other oversights
    like it (2026-10-05T05:12:07Z). The row reads `Event pins` on `main`, the plan's wording, and
    the removal missed nothing. Three stale things that the removal didn't cause were found, and
    the operator's next message asks for them to be fixed: the comments of `OverlayPopover.tsx`
    and `overlaySettings.ts`, which described the popover as it stood before 2026-08-22
    (`3e1d9561`), and the stale assertions of `headless-p4b.mjs` and `headless-p12.mjs`
    (`3ecfc210`). Run by this session on the main tree before the commits: `headless:p4b` exit 0
    with 9 rows, 9 toggles, and 8 gears; `headless:p12` exit 0 with all 29 checks; `eslint` on the
    four files exit 0; the two unit test files of the popover and its store, 69 tests passed.
  - The operator's go for the deploy is in the register (`75742eb1`). That commit holds my entry
    alone: another session's entry sits uncommitted above it in the working file, so I staged a
    blob of `HEAD` plus my entry, and committed with nothing else staged.
  - The three peer sessions were told by message at 05:53Z that the deploy is queued and waits for
    memory, what it does to `frontend/node_modules` and to the rollback, and that I send a
    "started" and a "finished" message.
- **NEXT:** the deploy, which starts with the commit that carries this line. It was held first: a
  deploy build on a starved host is what bounced the Docker engine on 2026-08-18, and the bar on
  record (`tasks/heatmap-0-11a-2026-08-20.md:230`) is 1,117 MB available as met, with 395 to 509 MB
  as the failure case. Three readings at 05:51Z gave 416, 132, and 528 MB, with the commit charge
  at 78 to 79%. The volume profile session's `vp_phase.py --phase r8 --product all` was running,
  and `timescaledb` read 268% CPU.
  - **The watch ended at 05:54:59Z**, 54 seconds after that run did: three samples 20 seconds
    apart read 1,154, 1,123, and 1,130 MB, with the commit charge at 75.0%. The volume profile
    session holds its next heavy job until my "finished" message. A resume that finds the deploy
    not started reads the counter again, three times, before it starts one:
    `(Get-Counter '\Memory\Available MBytes').CounterSamples[0].CookedValue`.
  - **The output** of the run goes to `%TEMP%\deploy-e3.log`.
  - **The command, from the repository root in PowerShell, when the bar is met.** `CADDY_DOMAIN`
    is not in `.env.prod`, so the same command reads it from the running caddy container, and
    never prints it:

    ```powershell
    $env:CADDY_DOMAIN = ((docker inspect booksmart-caddy-1 | ConvertFrom-Json).Config.Env |
        Where-Object { $_ -like 'CADDY_DOMAIN=*' }) -replace '^CADDY_DOMAIN=', ''
    .\scripts\deploy.ps1 -Force
    ```

  - **What it ships, measured at 05:50Z against the running build `e0a415aa-dirty`.** Under
    `frontend/`: 13 commits and 86 files, which are the removal and the two fix commits. On the
    paths the Dockerfile copies, the bridge, the compose files, and `deploy/`: 0 files, with a
    control on the same paths that returns 10 commits since 2026-10-02. Nothing is uncommitted
    under any of those paths or under `frontend/`. `-Force` is needed because six tracked files of
    other sessions are modified, all under `docs/` and `tasks/`. `.env.prod` was last written on
    2026-09-23, before every container that reads it was created, so nothing is staged. The four
    DNS names answered on three rounds.
  - **What it does to the rollback.** `:rollback` is `023585cf-dirty` on all five images now. The
    deploy moves it to `e0a415aa-dirty`, the build of the news marks fix, and replaces
    `frontend/dist.rollback`, the SPA of 2026-10-04T11:36:14Z. The `023585cf-dirty` tags stay, and
    that SPA is copied to `D:\archive-c-drive\booksmart-spa\dist-2026-10-04T113614Z` (52 files,
    1,604,566 bytes, the same `index.html` hash). The news fix's verification is still open, so its
    spec gets this as a delta after the deploy.
  - **How to tell whether it ran.** `docker image inspect booksmart-booksmart:latest` shows a tag
    other than `e0a415aa-dirty`, and `frontend/dist/index.html` is newer than 2026-10-05T00:46:46Z.
    If neither holds, it did not start.
  - **After it:** the served bundle holds `Event pins` and not `Event + signal pins`; `Created`,
    `StartedAt`, and the restart count of all eight containers; the D627 row; the delta on
    `tasks/news-marks-missing-2026-10-04.md`; the "finished" message; then one run of
    `headless:u2` (see DECIDED).
  - The worktree `D:\bs-worktrees\bs-signal-removal` and its junction are removed; the branch
    `terminal-signal-removal` stays as a name for `9003f535`.
- **DECIDED:**
  - Two parts, in this order: the removal, then the redesign (operator, 2026-10-04).
  - Everything signal-related leaves the terminal, on the chart and in Intel (operator,
    2026-10-04). That takes in the signal board, the gated attempts table, the decision and
    placement panels, the chart's signal pins, and its episode-emission markers.
  - Intel stays in the terminal and is redesigned in part 2. This is not Tower's U08, which removed
    Intel whole (operator, 2026-10-04).
  - The design of the signal cards is kept (operator, 2026-10-04). Where is mine (D298): a tracked
    reference outside `frontend/src`, whose floor is a picture of every card state and the last
    commit that carries the source. The planner picks the form.
  - "The terminal" is the frontend under `frontend/`. The backend keeps producing signals, and
    Telegram keeps delivering them. My reading (D298); I stated it to the operator before the scope
    ruling, and the ruling didn't change it.
  - The planner tier is `opus-planner` at high: I estimate two or three phases (chart, Intel, the
    shared residue). If it finds four or more, it stops for the xhigh tier. It found three: the
    chart, Intel, and the wire layer.
  - Review need check (rule of 2026-09-23). No plan review: a find text that doesn't match stops
    the implementer instead of doing damage, `tsc` and the test suite catch a broken import, and the
    change is frontend only and undone by `deploy.ps1 -Rollback`. One code review of the whole
    branch before the merge, as the plan's D-13 says, because the change reaches the running
    terminal and deletes 245 tests.
  - The technical borderline items are taken as the planner recommends, as coding decisions of
    mine: B4 and B6 to B11, B13, and B14 of the plan. B13 is the one with a shape to it: the
    contract file keeps every signal key, because the server still publishes them, and gains a
    `terminal_unused` list that names the four the terminal no longer reads.
  - The go for the implementation (operator, 2026-10-05). My reading (D298): it covers the plan
    through the code review and the merge into `main`, and not the deploy.
  - The five borderline items and the wording that I put to the operator are carried out as I
    recommended them: B1, B2, B3, B5, B12, and W1 to W6 of the plan. The operator gave the go with
    that table in the report and ruled on none of it, so these stay recommendations of mine that
    the operator went with (D298).
  - The order is the one I recommended: after the news merge, the chart first. The merge was on
    `main` before the go, so nothing waited.
  - The implementer is `sonnet-implementer-high`, Sonnet 5.5 at high (operator, 2026-10-05; the
    standing ruling is recorded in the register by the session that carries the heatmap). That
    session edited the agent's definition after this session started, and the Agent tool here
    listed the old description until this session's context was compacted. Since then it lists the
    new one, word for word the `description:` of `.claude/agents/sonnet-implementer-high.md`
    (compared at 2026-10-05T01:01:44Z), so a leg runs the current body. The brief still states the
    rules this task turns on: the worktree as the boundary, red before green, path-scoped commits,
    and the commit message rules.
  - The two contract fixes that the new base didn't force are accepted, as coding decisions of
    mine: C1 leaves out two untouched files whose own names match `BIAS_` (the plan's P24; my
    re-run found the four lines), and C2 names the seven edited files that keep the word "signal"
    for something else (P18). C1 at `5f2533ac` prints 757, so its zero at the end is not an empty
    instrument.
  - B9 is taken as the planner revised it, a coding decision of mine: only the `capsule` hit shape
    leaves. `triangle` stays, because the stack and pull marker uses it
    (`frontend/src/features/chart/engine/levelsOverlay.ts:247`, re-read at `5f2533ac`). W6 and the
    note on B5 are reported to the operator and change no step: the pins gear keeps its three
    labels, and with no capsule left nothing covers a Medium release, so its lesser mark draws.
  - The implementer reads the plan and the brief in the main tree and writes only in the worktree.
    The worktree's own copy of the plan is revision 0, and the brief says not to open it.
  - An orphan that a gate names, with deletion as its only fix, is removed by this session as a
    commit on top, and the brief then tells the next leg what was missed. Two so far: an import
    with no reader left (`af7d0415`) and an eight-line helper with no reader left (`0cff9362`).
    Anything that needs a choice, or touches behaviour, goes back to the implementer as a fix
    brief. A dispatch for a delete costs more than the delete.
  - Each phase's report is filed on the branch as soon as its gates pass, not all three before the
    review: the brief's status check stops a leg that finds an untracked file it doesn't own.
  - Part 2 is planned by the operator in a different session (operator, 2026-10-05). The question
    of what becomes of Tower goes with it: Tower is paused since 2026-09-28 at `fd70f529` on
    `tower/integration` (`tasks/tower-port-2026-09-27.md`), and the removal doesn't touch it.
  - What is taken from the code review, as coding decisions of mine. F1 is taken: C10 names two
    tests as its pin, and neither runs on the path a profile at the current store version takes,
    so the fix adds the arm that does, and C10's wording is amended with C6's at the merge. F2 and
    F3 are taken: the removal left the canvas spy's clip model and the mock's filter forwarding
    with no reader, and an orphan of this branch leaves with it. F3 keeps its test, because a
    nested pager still must not shadow the real one; only the test's comment changes. F4 is not
    taken: the topic test's list of sections is complete today, and what keeps a signal topic out
    of a list written later is the event type, which the type check enforces. F5 is not taken:
    the two tests overlap, and the one that names the absence is the one whose red run is in the
    history. F6 is done by this session (`82e4dbb7`). F7 needs no edit.
  - The review fixes go to the implementer as one brief, the two deletions included. The rule
    above, where this session removes an orphan itself, was for an orphan that a gate named in
    the middle of a phase. Fixes that come back from a review are the implementer's by the routing
    rule.
  - No second review round for the three fixes (need check, mine). They are 16 lines added and 45
    deleted, in two test files and the mock feed's history path, and I read each diff against the
    brief's text before the gates.
  - The overlay row keeps the label `Event pins`. My audit reply offered `Events` as a question,
    and the operator's next message doesn't take it up. A label is wording a trader reads, so it
    is the operator's to choose.
  - This session made the four stale-thing edits itself, with no implementer leg: they are
    comments and two browser scripts, 29 lines added and 31 deleted, and the scripts' runs are
    gates that stay with this session in any case. No review (need check, mine): nothing in them
    reaches the running system, and each script was run to exit 0 after its edit.
  - `frontend/scripts/headless-u2.mjs` is taken under the same request. It waits for the text
    size control inside the overlays popover, which the control left on 2026-08-22. Found while
    fixing the other two, and not run yet: it runs once after the deploy, and is fixed if the fix
    is as mechanical as theirs, or gets a row in `docs/work-inventory.md` if it isn't.
  - The deploy waits for memory by the bar on record, and that hold is mine (D298), not the
    operator's: "deploy now" isn't a word to build on a host inside the recorded failure band.
- **OPEN:**
  - Whether the card reference should also hold pictures of the chart's marks. "The signal cards"
    reads most plainly as the Intel board's cards, and those are pictured. The chart drew the same
    signals as an arrow and a bias capsule with hover cards; the reference now names their source
    and has no picture of them. The source stays at `15ce7af2`, so the pictures can be taken at
    any time from a worktree at that commit. The reading is the operator's.
  - For the redesign session: no test pins a live brief reaching the briefs reader
    (`features/intel/useBriefs.ts`, the `MARKET_BRIEF` subscription). The gap is older than this
    branch. The headless check the plan deleted, `dashboard updates live`, compared the page's text
    four seconds apart, and the one-second clock that redraws the brief ages changes that text with
    no live event at all, so it was not a pin either. The plan records the gap as its D-10 and its
    OPEN 5.
  - CLOSED 2026-10-05 by the operator's word, at `3ecfc210`: the fix below is applied as written,
    and the script exits 0. One number in this item was wrong: the script held 30 checks, not 28
    (`git show 3ecfc210^:frontend/scripts/headless-p12.mjs`, counted), and it holds 29 now. The
    item as it stood:
    `frontend/scripts/headless-p12.mjs` fails two of its 28 assertions on the branch (measured).
    It was failing before this work started (mechanism: `git diff --stat 15ce7af2 59a93815` over
    the script and `features/intel/specialists` is empty), which is a STOP condition, so the fix
    is written here and not applied. Both assertions are stale. Line 88 counts
    `#m-panel-now .spc-conf`, a class that left the source in `ae9bed1c` (2026-08-28); no file
    under `frontend/src` names it at `15ce7af2` or at the head. Line 93 wants six
    `#m-fusion .spc-pip`, and `PIP_COUNT` in `features/intel/specialists/FusionStrip.tsx` is 5
    since `313c98f3` (2026-09-28). The script last changed on 2026-07-16 (`23dcabb9`), and
    `tasks/tower-plan.md` W80 recorded 26 of 28 on 2026-09-25. The fix: on line 93, `=== 6`
    becomes `=== 5`; line 88 is deleted, unless the operator wants it pointed at whatever shows
    confidence on that panel now. The assertion the plan runs the script for, that the INTEL tab
    opens the page with `#m-briefs`, passes. The redesign session may want to own this script, as
    it rebuilds the page the script reads.

## The request

The operator, verbatim. The first two messages are of 2026-10-04 (`tasks/operator-rulings.md`, "the
intel redesign is two parts, and the removal is planned first"):

<!-- vale off -->
> I want to do 2 things: take signals out of the terminal completely, from the charts and then from intel. this is the first part: cleaning up. is this task so big that it needs its own planning or we can just implement directly? answer first

> everything signal related goes, proceed to planning. so the old intel removal was the complete removal here we are redesigning it. I like the design of the signal cards keep that somewhere. but lets start here the removal comes first then we will do the redesign

> the implementation model is now sonnet, you can proceed to implementation. i will plan for the redesign in a different session
<!-- vale on -->

The third message is the go, given on 2026-10-05 in answer to the report of the plan (same register,
"the signal removal has its go, and the redesign is planned in another session").

The second message answers two questions of mine. The first asked what counts as signals in Intel:
the signal board certainly, and whether the gated attempts table and the decision and placement
panels go too, which would leave Intel with briefs and specialists. The second asked whether only
the signal pins leave the chart, or the episode-emission markers as well.

## Seed measurements

Taken by `Grep` on the working tree at `6afb3a93`, 2026-10-04. They size the task and are not a
census: the planner measures its own.

| Pattern | Path | Result |
|---|---|---|
| `useSignalFeed\|store/signals\|signalCard\|useSignalEvents\|useSignalRange\|SignalBoard\|signalReducer\|GatedAttempts\|useGatedAttempts\|PlacementSection\|DecisionPanel` | `frontend/src` | 186 occurrences in 36 files, 26 of them under `features/intel` |
| `signal`, case-insensitive | `frontend/src`, excluding `features/intel` | 456 occurrences in 63 files |
| `signal`, case-insensitive | `frontend/**/*.mjs` | 42 occurrences in 4 files: `headless-p8`, `p9`, `p13`, `p15` |

The second row is an upper bound. The word has other uses in this tree, and a hit under
`features/options` or `features/flow` may have nothing to do with a trading signal.

The ten files outside `features/intel` in the first row: `app/App.tsx`, `store/signals.ts`,
`features/chart/useOverlayData.ts` and its test, `features/chart/MarkerInfoCard.tsx`,
`features/chart/markerCardContent.test.ts`, `services/ws/topics.ts`, `services/mock/history.ts`,
`services/mock/fixtures/events.ts`, and `products/format.test.ts`.

## Planner brief

**Deliverable.** One plan file, `tasks/terminal-signal-removal-plan-2026-10-04.md`, in the shape
your definition gives. It plans part 1 only. Write nothing else, and commit nothing.

**The requirement.** After the plan is carried out, the terminal shows nothing signal-related and
holds no signal code: not on the chart, not in Intel, and not in what the two share. Intel remains
a working page with what isn't signal-related, which I expect to be the briefs reader and the
specialists page. The operator's order is the chart first and Intel second.

**What you decide, and lock.**

1. **The census.** Every file and symbol under `frontend/` that is signal-related, sorted into
   goes, stays, and edited. Classify each hit of the word rather than counting it: a trading
   signal, a gated attempt, an emission decision, a placement path, an episode emission, and a signal
   outcome all go; an `AbortSignal` or an options field that happens to use the word stays.
2. **The shared residue.** `store/signals.ts`, the feed hook that `App.tsx` mounts, the overlay
   setting for the pins, the marker info card's signal branch, the mock data source with its
   fixtures, the topics, the typed events, and the headless scripts. Say which commit each leaves
   in, so that no commit leaves an importer without its import.
3. **The WebSocket contract.** `frontend/contract/ws_contract.json` is pinned on both sides, by
   `tests/websocket/test_frontend_contract.py` and by the frontend's contract test. The server
   keeps publishing signals, and nothing under `src/` changes. Measure what each side's test pins,
   then pick the shape that leaves the terminal with no signal code and keeps both tests honest. If
   no such shape exists without an edit under `src/` or to a Python test, say so first under OPEN
   and stop there; don't plan the edit.
4. **Stored settings.** The overlay settings persist in the browser. A stored value written by the
   current build, with the signal pins' key in it, must load cleanly in the new build.
5. **What Intel looks like in between.** The summary strip loses its signal chips, and the grid
   loses the board and the gated attempts. Plan the smallest layout that reads as a finished page
   with what is left. No new content: the redesign is part 2.
6. **The signal card design, kept.** A deliverable of its own, done before the delete. The floor
   is a picture of every card state (collapsed, expanded with the decision and placement sections,
   each outcome) and the last commit that carries the source, in a tracked reference outside
   `frontend/src`. Check whether `tower/integration` at `fd70f529` still carries a copy of the
   board, and cite it if it does. Pick the form and say what you rejected. A picture taken by a
   headless run is the orchestrating session's step, not the implementer's.
7. **The tests.** Red before green. A removal's red test asserts the absence through a seam the
   user observes: a route, a rendered page, an overlay menu, a subscription. The deleted tests are
   listed by file, and the test count is given before and after. Nothing here is on the signal and emission
   path of the backend, so the committed red-then-green pair is the bar, not the mutation routine.

**What you bring back for the operator, not decide.**

- **Borderline items.** Anything whose classification isn't forced by "everything signal related
  goes", each with your recommendation. The card-level bias on the board, the killzone chip, and
  the brief's own signal fields are three to look at.
- **Wording.** Every user-visible string the plan adds or changes (an empty state, a chip label, a
  section title), in a "Wording for the operator" section. Text a person reads is the operator's.

**Constraints.**

- The implementer is DeepSeek V4.1 Flash through Cline, which kills any command at 30,000 ms. Give
  it file-scoped commands and the baseline counts. `npx tsc -b`, the whole `npx vitest run`, eslint,
  knip and the headless scripts are the orchestrating session's gates; name them and their baseline
  output at the commit you read.
- Never a bare `npm run build`: `frontend/dist` is mounted into caddy and served live. The deploy
  is `scripts/deploy.ps1`, it is the orchestrating session's, and it waits for its own go.
- Implementation happens in a worktree of its own. Name it and the branch.
- Other sessions have chart work in flight in this tree. Read the file lists of
  `tasks/heatmap-look-plan-2026-10-04.md` and `tasks/news-marks-fix-plan-2026-10-04.md`, name every
  file both they and this plan touch, and say what order avoids a conflict. Read their CONTRACT and
  step headings with `Grep` and a `limit`; they are long.
- `tasks/tower-plan/U08-intel-removal.md` and the working notes of `tasks/tower-plan.md` measured
  how the chart pins hang off the signal feed. They are a different scope and a recorded
  hypothesis, not evidence: re-measure what you use. `tasks/tower-plan.md` is one very long line
  per STATUS field, so search it with `Grep` and never read it whole.
- `frontend/DESIGN.md` binds any UI change.

**Anti-goals.** No redesign and no new Intel content. No edit under `src/`, `config/`, `skills/`,
`alembic/`, `services/` or `deploy/`. No change to Telegram delivery. No edit to a Tower worktree
or branch. No removal of anything on the chart that isn't signal-related: the large trades, the
news marks, the heatmap, the key levels and the profile stay as they are.

## Planner brief, revision 1

**Why.** The operator gave the go on 2026-10-05. The plan's step 1P, run at `15ce7af2`, printed
output, so by the plan's own rule its Phase 1 comes back to you. The news marks fix merged into
`main` at `0ee80444`, and between `c54a948f` and `15ce7af2` it changed these 15 files under
`frontend/src`, 317 lines added and 85 removed:

- `features/chart/OverlayPopover.tsx` and `OverlayPopover.test.tsx`
- `features/chart/engine/types.ts` and `engine/ChartEngine.test.ts`
- `features/chart/markerCardContent.ts` and `markerCardContent.test.ts`
- `features/chart/overlays/pins.ts`, `overlays/data.ts`, and `overlays/draw.test.ts`
- `features/chart/useOverlayData.ts`, `useOverlayData.test.ts`, and
  `useOverlayData.hydrate.test.tsx`
- `store/overlaySettings.ts` and `store/overlaySettings.test.ts`
- `types/events.ts`

Nothing else under `frontend/` changed between the two commits
(`git diff --stat c54a948f 15ce7af2 -- frontend`).

**Deliverable.** The same plan file, `tasks/terminal-signal-removal-plan-2026-10-04.md` in the main
tree (`C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal`), edited in place so that every step
applies to the tree at `15ce7af2`. Read the code in the worktree
`D:\bs-worktrees\bs-signal-removal`, which is the implementation worktree, on branch
`terminal-signal-removal` at `15ce7af2`. Write only the plan file. Write nothing in the worktree,
and commit nothing anywhere. The orchestrating session may add one commit to the worktree's branch
while you work, holding only `tasks/signal-card-reference-2026-10-04/`; it doesn't concern you.

**What to revise.**

1. Steps 1R and 1G: every find text, replacement, line hint, and test list, against the new base.
2. Steps 2R, 2G, 3R, and 3G wherever they name one of the 15 files. Phase 2 edits
   `store/overlaySettings.ts` and its test, and Phase 3 edits `types/events.ts`.
3. The stored settings. D-5 said the news plan carried its own version bump. Measure what the
   merged code does: the store's version, its `migrate`, and whether `withOverlayDefaults` still
   rebuilds `pinsGear` field by field (P8, P21). Keep D-5 if it still holds, and change it with its
   reason if it doesn't.
4. The news tablet. The fix gave news marks their own master switch and a lesser mark for a medium
   release. Measure again where the tablet's draw code reads capsule state, and whether the five
   borrowed constants of D-8 still exist under those names (P12, D-8, B5).
5. The numbers that name the base: C1's count and file count, C2's stay-list, the import graph, the
   "Test blocks that go" ranges, and the test count table. The CONTRACT is not frozen yet. Change
   in it only what the new base forces, and list each change under a short heading "Revision 1"
   below the CONTRACT block. The orchestrating session dates the freeze when you return.
6. The Premises table: measure again each row whose evidence is a line in one of the 15 files or a
   count over the tree, and date it again. P19 has expired, because the branch merged.
7. The implementer. It is now `sonnet-implementer-high`, Sonnet 5.5 at high, dispatched with the
   Agent tool (operator ruling 2026-10-05, in `tasks/operator-rulings.md`). The 30,000 ms command
   limit went with the Cline route. The gates still belong to the orchestrating session. Change the
   Risks line that names the limit, and keep the steps as literal as they are.

**What comes back to the operator.** The operator went with my recommendations on B1 to B14 and W1
to W6. Compare W1 and W6 with the menu as it is now: `OverlayPopover.tsx` has a `news` master row
beside `pins`, and the `pins` row's label is still `Event + signal pins`. If a string a trader
reads would differ from the W table as the operator saw it, or a borderline item's recommendation
no longer fits the code, put it in its table marked NEW and don't settle it. Leave the rest of the
two tables as they are.

**Baselines.** Don't run `npx tsc -b`, a whole `npx vitest run`, `npx eslint .`, `npm run -s knip`,
or any headless script. The host is short of memory and another session's deploy is due. The
orchestrating session measures the four at `15ce7af2` and writes them into section "Baselines at
`15ce7af2`" of this file. When you reach the test count table, read the base from that section; if
it isn't there yet, give the table as deltas from the base. A file-scoped `npx vitest run <file>`
from `frontend\` in the worktree is yours to run where a count or a red assertion needs it.

**Unchanged.** Everything in the first brief that this one doesn't replace: the constraints, the
anti-goals, and the rule that a decision whose product is text the operator reads is listed and not
settled. Keep the plan's `STATUS` block current as you go, and end it with `STATUS: complete,
revision 1` or with what blocks you under OPEN.

## Baselines at `15ce7af2`

Measured by this session on 2026-10-05, from 00:24:48Z to 00:30:04Z, in `frontend\` of the worktree
`D:\bs-worktrees\bs-signal-removal` at `15ce7af2`, with nothing else of this session running.

| Gate | Result at `15ce7af2` | At `c54a948f`, from the plan |
|---|---|---|
| `npx tsc -b` | exit 0 | exit 0 |
| `npx vitest run` | exit 0; 201 files passed, 2758 tests passed; 191 s | 201 files, 2742 tests; 120 s |
| `npx eslint .` | exit 1; 9 problems, 9 errors, 0 warnings | 9 errors |
| `npm run -s knip` | exit 1; 37 lines of output | exit 1; 39 lines |

The news marks fix added 16 tests and no test file. The vitest run took 71 s longer than the
plan's; the host had about 600 MB of free memory when it started, so the duration is not a
baseline to hold a later run to.

## Trace to the request

Run by this session on 2026-10-05 with the `trace-to-request` procedure, over `15ce7af2..82e4dbb7`
on `terminal-signal-removal`: 102 files, 83 under `frontend/` and 19 under `tasks/`. It is kept
apart from the code review. The review asks whether the code is correct. This asks whether each
change was asked for, and whether everything asked for is there. The author ran it, so it is not a
blind read; the code review, by a fresh reviewer, is the blind one.

### The request

The operator's words, from the conversation and from `tasks/operator-rulings.md` (2026-10-04 and
2026-10-05):

| | Words |
|---|---|
| R1 | "take signals out of the terminal completely, from the charts and then from intel" |
| R2 | "everything signal related goes" |
| R3 | "I like the design of the signal cards keep that somewhere" |
| R4 | "the removal comes first then we will do the redesign" |

Under them sit the plan's CONTRACT (C1 to C11 and its anti-goals), its fourteen borderline items
B1 to B14, and its six wordings W1 to W6. The borderline items and the wordings were carried out as
I recommended them, so each is my recommendation that the operator went with (D298).

### What the diff holds

| Area | Files | Traces to |
|---|---|---|
| The chart (`features/chart/`) | 19 edited | R1: the signal arrow, the bias capsule, their hover cards, their gear toggles, and the tests of each |
| Intel (`features/intel/`) | 28 deleted, 5 edited, 1 added | R1 and R2: the board, the decision and placement panels, the blocked attempts table, and their hooks and tests. The added file, `IntelPage.test.tsx`, pins the page without them |
| The store (`store/`) | 1 deleted, 2 edited | R2: the signal store, and the two gear keys |
| The wire layer (`services/`, `types/`) | 4 deleted, 12 edited | R2: the topics, the history domains, the event and history types, and the mock feed's signal fixtures |
| The app shell (`app/`, `components/`, `products/`) | 5 edited | R1 and R2, with the judgement calls listed under Unasked |
| The headless scripts and `package.json` | 2 deleted, 2 edited | R2: the scripts that drove the board (B10) |
| `DESIGN.md` and the contract file | 2 edited | Unasked, below |
| The card reference (`tasks/`) | 16 added | R3 |
| The three phase reports (`tasks/`) | 3 added | The routing rule: a leg's report is filed |

### Missing

One, and it is completed.

| Request | What was absent | State |
|---|---|---|
| R3, "the design of the signal cards" | The reference pictured and addressed the Intel board's cards only. The chart drew the same signals as an arrow and a bias capsule, each with a hover card, and the reference had no row for them. | Completed at `82e4dbb7` with the source address of each part at `15ce7af2`. It holds no picture of them, and whether one is wanted is the operator's reading (OPEN). A judgement call, because "the signal cards" most plainly means the board's cards. |

R4 is met by order: nothing of the redesign is in the diff.

### Unasked

Eight. Each is a judgement call that traces to a decision recorded in the plan, and none is tidying
of code the removal didn't touch.

| What the diff does | The hunk | Why it is there |
|---|---|---|
| The briefs reader takes the full width | `BriefsReader.tsx`: `span={7}` becomes `span={12}` | W5: "briefs at full width; no empty state, no placeholder". The board held the other five columns. The redesign owns the layout from here. |
| The Intel section's description and chips are rewritten | `app/sections.ts`: the description becomes `'Briefs reader and the specialists cycle.'`, and four chips become two | W3 and B14. The old text promised a "signal lifecycle dashboard". The entry renders nowhere today. |
| The contract file names what the terminal no longer reads | `contract/ws_contract.json`: a new `terminal_unused` block of 4 lines | B13. The server still publishes the four topics, so the file can't drop them without a backend edit (C3), and both contract tests have to stay honest. It is a statement about the product. |
| Five constants in the pins overlay change name, with their values kept | `overlays/pins.ts`: `BIAS_ROW`, `BIAS_GROUND_ALPHA`, `BIAS_TETHER`, `BIAS_DASH`, and `INVALID_ALPHA` become `BAND_ROW`, `NEWS_GROUND_ALPHA`, `NEWS_STUB`, `NEWS_DASH`, and `NEWS_NOPRINT_ALPHA` | C1. The news marks still read them, and C1 is a grep that a constant named for the bias capsule fails. |
| Two news-mark behaviours change | `overlays/pins.ts`: `NEWS_LIP` and `NEWS_COVERED_PX` leave | B5. Both made room for a capsule on the same bar. A covered tablet now draws whole, and a Medium release that a capsule hid draws its smaller mark. |
| The overlay's label changes | `Event + signal pins` becomes `Event pins`, and `EVENT + SIGNAL PINS` becomes `EVENT PINS` | W1. |
| One clause leaves the design document | `DESIGN.md`: "and a signal pin takes its direction colour (plan P4b, Pins)" | W2. |
| A headless check leaves with the board's checks | `scripts/headless-p9.mjs`: `check('dashboard updates live', t0 !== t1)` | The plan's step 10 names the block. The check compared the page's text four seconds apart, and the clock that redraws the brief ages changes that text with no live event, so it pinned nothing. A live brief reaching the reader has no test at the base or at the head, and that gap goes to the redesign (OPEN). |

Counted as asked for, because the removal made each an orphan or because it is signal wording:
`rangeBounds` in `components/RangePicker.tsx`; `dayLabel` in `features/intel/format.ts`, which the
flow module doesn't read because it has its own; the imports whose last reader left; the hover
card's note line and conviction meter with their `.mk-meter` styles (B8); the `capsule` hit shape
(B9); `retention_days.signal_events` in the mock hello (B7); and the signal wording of the comment
on the timestamp rule in `protocol.ts`, whose behaviour is kept (B6).

### Misread

Three places where the request had more than one honest reading. None is shown to be the wrong one.

| Words | The readings | What shipped |
|---|---|---|
| "the signal cards" (R3) | The cards on the Intel board; or every card that showed a signal, the chart's hover cards included | The board's cards, pictured in every state. The chart's marks are addressed and not pictured. |
| "everything signal related" (R2) | The signal product, meaning emitted signals, their lifecycle, their blocked attempts, and their bias rows; or every use of the word and every input a signal is built from | The signal product. These stay, by B1 to B3 and B12: the specialists page with its directive row and bias words, the brief's own conviction line, the killzone chip, the "signal type" wording of the unusual options activity table, and the order flow episode tape. Whether part 2 keeps the specialists page is part 2's question. |
| "completely" (R1) | Nothing a user sees and nothing the app reads; or no trace of the word in the frontend tree | The first. The app subscribes to no signal topic and requests no signal history, and C1's grep for the signal names returns 0. The contract file still names the four topics, because the server still publishes them and the backend is outside this task (C3). |

### Result

Missing 1, completed. Unasked 8, all judgement calls on a recorded decision. Misread 0 shown, with
3 readings named for the operator. The diff delivers what was asked under the readings above: the
signal product is out of the chart, Intel, and the wire layer, and the card design is kept.

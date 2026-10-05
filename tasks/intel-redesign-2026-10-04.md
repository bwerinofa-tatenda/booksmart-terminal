# Intel redesign, in two parts: signals leave the terminal, then Intel is redesigned

## STATUS

- **STATUS:** part 1, the removal, is merged into `main` (`c3786f9a`, D627) and **deployed**. The
  operator gave the go at 2026-10-05T05:30:51Z, and `scripts/deploy.ps1 -Force` ran from 06:01:09Z
  to 06:09:41Z, exit 0, "Deployed dfc8d79a-dirty". The served terminal shows no signals. The stale
  things the operator's audit question turned up are fixed and pushed, and so is one more of the
  same kind, `headless-u2.mjs`. All three phases, the chart, Intel, and the wire layer, passed
  their gates; the code review found no blocker and nothing major, and the three fixes taken from
  it are in the merge. Part 2, the redesign, is the operator's to plan in a different session
  (ruling of 2026-10-05), and this session doesn't open it. **One change is on `main` and not
  deployed:** the operator ruled at 07:10:24Z that the overlay row reads `Events`, and that is
  `51a49d5a`. The live terminal reads `Event pins` until the next deploy. The same message asked
  to remove episodes from the chart, and the operator's answer to my question is that they are
  already gone. **This session is closed.** The operator ruled at 07:47:06Z that the label ships
  with the heatmap session's deploy, and said the session would be closed. A resume of this log
  has no step to run.
- **LAST UPDATED:** 2026-10-05T07:48:24Z (pasted), session `booksmart-terminal-e3`, at the
  operator's word that the session closes. The update before it was at 2026-10-05T07:26:20Z, after
  the commit of the label change.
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
  - **The deploy.** It was held first: a deploy build on a starved host is what bounced the Docker
    engine on 2026-08-18, and the bar on record (`tasks/heatmap-0-11a-2026-08-20.md:230`) is
    1,117 MB available as met, with 395 to 509 MB as the failure case. Three readings at 05:51Z
    gave 416, 132, and 528 MB while the volume profile session's `vp_phase.py --phase r8` ran. A
    first watch saw the bar met at 05:54:59Z (1,154, 1,123, and 1,130 MB), and within a minute the
    host read 1,044, 889, and 617 MB again. So a script sampled every 5 seconds and started the
    deploy in the same process once three samples in a row met the bar: 28 samples from 555 to
    1,126 MB, then a minimum of three of 1,118 MB at 06:01:09Z. Before it started the deploy, the
    script checked the ship set again: no file under an image path differed from `e0a415aa`, no
    file under `frontend/` differed from `0aba61f5`, and nothing was uncommitted under either. The
    head was `dfc8d79a`, my `0aba61f5` plus one commit of the volume profile session under
    `tasks/`. `CADDY_DOMAIN` came from the running caddy container and was never printed.
    `.env.prod` was last written on 2026-09-23, before every container that reads it was created.
    The run's output is `%TEMP%\deploy-e3.log` (712 lines).

    | Check | Before | After | Reading |
    |---|---|---|---|
    | `deploy.ps1 -Force` | | exit 0 at 06:09:41Z, "Deployed dfc8d79a-dirty (DB migrated to head, app healthy)" | The SPA build, the migration gate (`0049`, already head), the health gate on five containers, and the caddy check all passed. |
    | Served bundle | `index-NMmkIKYG.js`: `Event + signal pins` once | `index-6Dm1kSDC.js`: `Event pins` once, `Event + signal pins` 0 times | The removal is what the edge serves. `frontend/dist/index.html` is of 06:05:34Z; a tab opened before that needs a reload. |
    | Docker build | | every layer `CACHED` | The image holds the code it held. The build still minted new image ids. |
    | Containers | products created 00:47:13Z | all five recreated: products created 06:06:57Z and started 06:07:15Z, the watchdog and the bridge created 06:06:54Z and started 06:07:14Z; caddy created 06:07:18Z | **I expected a cache hit to leave the five running, and it didn't** (see below). Restart count 0 on all eight at 06:10:30Z; nats and timescaledb were not touched. |
    | Stored trades, largest gap | | ES 48.8 s, GC 48.4 s, NQ 40.4 s, from 06:06:53Z | The cost of the restart, with Globex open. The tape flowed again by 06:07:42Z; at 06:11Z the newest stored trade was 1 second old on all three. |
    | `:rollback` | `023585cf-dirty` | `e0a415aa-dirty` on all five images | A `-Rollback` now puts back the build of the news marks fix. The `023585cf-dirty` tags stay. |
    | `frontend/dist.rollback` | the SPA of 2026-10-04T11:36:14Z | the SPA of 2026-10-05T00:46:46Z | The older one is copied to `D:\archive-c-drive\booksmart-spa\dist-2026-10-04T113614Z` (52 files, 1,604,566 bytes, the same `index.html` hash). |
    | Logs of the six recreated containers, from their start to 06:11Z | | products: no error line. Bridge: two `rithmic.live_bar_connection_error` (`rp_code` 13) at 06:07:44Z and 06:07:49Z, then `live_bar_logged_in` at 06:07:59Z. Caddy: two refused `/ws` dials at 06:07:35Z | The bridge's two are the history plant's one-session limit at boot, while the products ask for their replays. Caddy's two are browser tabs that reconnected before the products listened. |
    | Watchdog | | one `watchdog.dead_man_triggered` at 06:08:22Z, `stale_seconds` 141 | **One false dead-man alert went to the Telegram monitoring topic.** GC's heartbeat rows read 06:05:59Z and then 06:08:34Z, 155 seconds apart, and the alert's bar is 120. The deploy of 00:46Z left a gap of 107 seconds and no alert. |

    **Why the five were recreated** (mechanism, not measured further): the build exports a new
    attestation manifest each time, so `:latest` gets a new id (`abab426651bd` against
    `df502fa19dc4` for the same layers), and compose recreates a container whose image id changed.
    `deploy.ps1` has no frontend-only path (measured 2026-08-31, D480). So
    a deploy that changes only the frontend still restarts the products, and costs about 48 seconds
    of tape with the market open.

    **Why the heartbeat gap was longer this time** (measured): the products' heartbeat rows came
    39 to 43 seconds apart from 01:00Z to 05:00Z, and in the hour of the deploy 81 to 114 seconds
    apart on average, with a longest gap of 191 seconds on NQ. The host was short of memory through
    the SPA build (357 to 545 MB available). A slow heartbeat on both sides of the restart is what
    took the gap past the alert's bar.

    **A job of this session's own ran through the whole deploy** (measured 06:22Z to 06:24Z, after
    the heatmap session reported the host starved). The Stop hook in `.claude/settings.local.json`
    runs `scripts/graphify_autoupdate.sh` when a turn ends. It fired from this session at
    06:00:00Z, 69 seconds before the memory check passed, and started `graphify update .`: the
    process chain runs from python 31572 up to this session's own `claude.exe` 18612. Its log,
    `graphify-out/.update.log`, shows the AST extraction on 498 uncached files with 8 workers, on
    a host of 8 cores, ending at 06:19:14Z. So that phase covered the deploy from its first second
    to its last, and both `headless:u2` runs. The memory check can't see it: three samples met the
    bar before the job had grown. In its last phase, one process, it read 551 to 982 MB between
    06:23Z and 06:26Z; what the 8 workers held during the build is not measured, and neither is
    how much of the long heartbeat gap the job explains. The host was short of memory from 05:51Z,
    before the job existed, and NQ's feed queue was already in the thousands from 05:30Z.

    | Feed queue depth, highest per ten minutes | GC | ES | NQ |
    |---|---|---|---|
    | 05:20Z | 121 | 0 | 2 |
    | 05:30Z | 11 | 77 | 5,160 |
    | 05:40Z | 0 | 48 | 3,098 |
    | 05:50Z | 57 | 1 | 873 |
    | 06:00Z, the deploy | 3,939 | 3,262 | 42,336 |
    | 06:10Z | 907 | 9 | 3,982 |
    | 06:20Z | 5,262 | 0 | 398 |

    `queue_overflow_drops` read 0 on all three in every bucket, so the queues backed up and
    drained and nothing was dropped. The restart's 40 to 49 seconds stay the largest hole in the
    stored tape: from 06:07:45Z to 06:25:44Z the longest gap between stored trades was 12.8 s on
    ES, 13.2 s on GC, and 18.0 s on NQ. By the minute, NQ's queue rose from 228 at 06:13Z to 3,982
    at 06:18Z and read 0 at 06:21Z, and GC's read 5,262 at 06:21Z and 0 at 06:22Z. On the host in
    those minutes: this job, both `headless:u2` runs, the volume profile session's `vp_phase`, and
    the heatmap session's single-file test runs. Which of them filled the queue is not separated.

    The heartbeat stayed slow after the restart. GC's rows were 125 seconds apart at 06:12:55Z and
    126 at 06:19:32Z, both past the alert's bar of 120, and the watchdog raised no second alert:
    its log holds the one line of 06:08:22Z, the first gap fell inside its 600-second cooldown, and
    the second was over the bar for 6 seconds, between two of its checks. From 06:19Z to 06:25Z the
    longest gap was 70 seconds on all three; the rows came 39 to 43 seconds apart overnight.
  - The three peer sessions got "started" at 06:01Z and "finished" at 06:10Z. The heatmap session
    started its implementer at 06:14Z: no deploy and no `npm ci` in `frontend/` until its
    "implementer done". That hold ended with its message "D628 merged" (`921971d4` on `main`,
    06:33:47Z by that message).
  - `headless:u2` is fixed (`bdc501eb`). Its run on `main` at 06:16:00Z exited 1 on the wait for
    `.seg[aria-label="Chart text size"]` inside the overlays popover, which the control left on
    2026-08-22; the checks before that wait all passed. The script now opens the settings popover
    over the chart page, where the control is. The run after the edit exits 0: the surface holds
    13 groups and 34 buttons, it is the one surface that moves between the control render and the
    shipped one, 44 labels have room to move and are centred, and with `justify-content` removed
    11 of them slide, by up to 48.59 px. `eslint` on the script exits 0. The script is not in the
    deployed build, and nothing in the build reads it.
  - **The overlay row reads `Events`** (`51a49d5a`, 3 files, 7 lines each way):
    `frontend/src/features/chart/OverlayPopover.tsx` (the row's label and its heading, `EVENTS`),
    `frontend/src/features/chart/OverlayPopover.test.tsx` (the five places that find the row or
    its gear by name), and `frontend/src/components/KitchenSink.tsx` (the gallery's copy of the
    row). Gates, run from the main tree by the scratchpad's `gate-label.ps1` once the graph
    rebuild's lock was gone and the host read 1,181 MB free or more three times in a row:
    `npx vitest run src/features/chart/OverlayPopover.test.tsx` 26 of 26 at 07:22:40Z,
    `npx tsc -b` exit 0 at 07:22:58Z, and `eslint` on the three files exit 0. A first run of the
    test file failed 1 of 26, on a selector that matched the gear's old name; that run went out at
    07:13Z on a host with 450 MB free and a graph rebuild in flight, which I read in the same
    command and should have read first. The D627 row carries the label and the answer on
    episodes. That edit is in the heatmap session's `6609ccdc`, whose subject names only D630: its
    path-scoped commit of `docs/work-inventory.md` took my line with its own row, and its message
    of 07:26Z says so.
- **NEXT:** nothing of this session is running, and the session is closed on the operator's word
  of 07:47:06Z. It holds no worktree, no background job, and no graph lock, and `origin/main`
  carries every commit of it.
  - **The label ships with the heatmap session's deploy** (operator, 07:47:06Z: "it ships with
    heatmap"). That deploy is in the daily break today, 21:00Z to 22:00Z, attended by session
    `booksmart-terminal-e0`; the register has the operator's word for it under "the delta profile
    is drawn at 12x". It carries D628, D630, and this label. This session starts no deploy.
  - **The check after that deploy is the heatmap session's**, by my message of 07:49Z: on the
    served terminal, the chart's overlays popover has a row that reads `Events`, and its gear
    panel is headed `EVENTS`. Until then the live row reads `Event pins`.
  - Part 2, the redesign, is the operator's to plan in another session. What is left for the
    operator is under OPEN.
  - **The rollback as it stands.** `.\scripts\deploy.ps1 -Rollback` puts back `e0a415aa-dirty` and
    the SPA of 00:46:46Z, which is the terminal with signals and with the news marks fix. The
    heatmap session plans its own deploy (D628) not before the daily break at 21:00Z, by its
    message of 06:34Z, and that one moves `:rollback` to `dfc8d79a-dirty`, this build. D628 is on
    `main` and not deployed, so the running terminal is still this build.
  - **How to tell this deploy is the running one.** `docker image inspect booksmart-booksmart:latest`
    carries the tag `dfc8d79a-dirty`, and `frontend/dist/assets` holds `index-6Dm1kSDC.js`.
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
    fixing the other two, and held until after the deploy: fixed if the fix is as mechanical as
    theirs, or a row in `docs/work-inventory.md` if it isn't. It was the first (`bdc501eb`).
  - The deploy waits for memory by the bar on record, and that hold is mine (D298), not the
    operator's: "deploy now" isn't a word to build on a host inside the recorded failure band.
  - The fix of `headless-u2.mjs` was as mechanical as the other two: the script follows the
    control to the popover it moved to, and keeps every check it had. So it is fixed and gets no
    row.
  - The two things the deploy measured, the restart on a frontend-only deploy and the false
    dead-man alert, are reported and not changed by this session. Neither is one of the stale
    things the operator asked to have fixed. A frontend-only path changes `scripts/deploy.ps1`,
    whose order is not to be taken apart, and a grace period changes when the dead-man alert
    fires; both are the operator's to ask for, and either would need its own deploy to take
    effect.
  - The graph rebuild is left to finish, not killed, though the heatmap session asked its owner to
    hold it. By 06:19:14Z it was past its 8-worker phase and down to one process. A kill frees the
    script's lock, the sources stay newer than `graph.json`, and the next turn that ends in any of
    the four sessions starts the 8-worker phase again. So finishing is the lower load. It wrote
    `graph.json` at 06:25:16Z and freed its lock.
  - The hook is not changed by this session. Until someone changes it, the guard is the script's
    own lock: a deploy checks for `graphify-out/.update.lock` before it starts, and holds that
    directory itself for the length of the deploy. The heatmap session has this by message.
  - The overlay row reads `Events` (operator, 2026-10-05T07:10:24Z). The heading of its gear panel
    and the name of its gear button follow the label, `EVENTS`, because every row's heading is its
    label in capitals; that part is my reading. This session makes the edit itself, as it made the
    stale-thing edits: it is two strings and the tests that find them.
  - No episode is removed from anything (operator's answer, by 07:18:20Z). The message of
    07:10:24Z also said "remove episodes from the chart". The chart draws nothing by that name
    today, so I asked which of four things was meant, and the answer was "Already gone, reload":
    the capsules of the episode emissions, which left with the signal removal. The order flow
    tape keeps its episode rows, and the chart keeps its absorption squares and reaction flags.
- **OPEN:**
  - CLOSED 2026-10-05 by the operator's word: the label `Events` (`51a49d5a`) ships with the
    heatmap session's deploy in the daily break, and that session checks it.
  - For the operator: a deploy that changes only the frontend restarts all five containers, at
    about 48 seconds of tape, and on a loaded host it raised a false dead-man alert. The heatmap
    session's D628 deploy is the next one of this shape. Three changes would end it, and none is
    started: a frontend-only path in `scripts/deploy.ps1` (swap the SPA and recreate caddy, with
    no image build), a start-up grace in the watchdog, and a deploy that holds the graph rebuild's
    lock, so a turn that ends in any session can't start an 8-worker job under it.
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

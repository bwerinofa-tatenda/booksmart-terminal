# News marks missing from the chart on Friday 2026-10-02

```
STATUS: MERGED ONTO `main` AND PUSHED (`0ee80444`), ON THE OPERATOR'S ORDER ("merge and deploy", before 2026-10-04T23:29Z); EVERY GATE PASSED ON THE MERGE COMMIT. NOT DEPLOYED YET: THE DEPLOY STARTS NO EARLIER THAN 00:46Z ON 2026-10-05, BY THE PLAN'S STEP 3.8, AND A WAKE IS SET FOR 00:47Z. The branch `news-marks-fix` (tip `00d7ab6e`) is implemented, gated and reviewed. Three reasons a mark was missing are established, and two separate defects were found on the way. The plan is `tasks/news-marks-fix-plan-2026-10-04.md`. The planner's own run of it was taken as the implementation, on the operator's go of 2026-10-04: a script wrote the plan's blocks, as written, into a worktree as the fifteen planned commits, the range was reviewed once, and the review's one finding inside the contract was fixed in three more commits.
LAST UPDATED: 2026-10-05T00:33:00Z (pasted), by the dispatching session, at the order to finish the plan
DONE:
- Phase 0, the record: D575 (`docs/work-inventory.md`, 2026-09-21) already holds the time fault. No other prior claim on the chart's news marks was found. (`39217950`)
- Phase 1, the probe: what `booksmart_data.news_items` holds for the week, below. (`39217950`)
- The look in the operator's tab, 15:25Z to 15:27Z: the overlay state on each product, and where the mark draws on ES with the overlay ticked. (`39217950`)
- The investigator's report, `tasks/news-marks-missing-2026-10-04-store.md`, filed in the commit that carries this line. Its citations are against `e64694ff`; `git diff --stat e64694ff 39217950 -- src frontend config skills` prints nothing, so they resolve at `39217950` too.
- The re-check of its load-bearing claims, 15:45Z, in "The re-check" below, in the same commit.
- The fix plan, `tasks/news-marks-fix-plan-2026-10-04.md`, written by `opus-planner-xhigh` (dispatched 15:48Z, reading `39217950`) and filed in the commit that carries this line. It returned at 19:47Z with five phases: P2 the time parse, P3 the stored rows (alembic revision `0049` and the posted-key file), P1 the late capture, and two gated phases, P4 (a News switch of its own) and P5 (Medium releases on the chart only). Commit order P2, P3, P1. It left that one file in the tree: `git status --short` counts 28 entries, the session's starting count.
- The plan check, 19:48Z to 19:55Z against `6733c62d`, in "The plan check" below, in the same commit.
- D624 (`654f38fb`): a release the feed re-times is stored twice, and its actual goes to Telegram twice. Found by the planner, measured by this session, deferred with a trigger.
- The go, given before 20:30:22Z: "if the work has already been done, lets just use that as the implementation and review it". Recorded in `tasks/operator-rulings.md` with my reading of it, and the plan's contract is dated, both in the commit that carries this line.
- The records of the go (`ab30b70a`), then the worktree `D:\bs-worktrees\bs-news-marks` on the branch `news-marks-fix`, cut from `ab30b70a`.
- D625 and the apply script `tasks/news-marks-fix-apply.py` (`69f450d6`). Its dry run matched all 167 blocks in plan order: 100 edits, 5 new files, and 62 mutants, with 15 commit messages found.
- P2, P3, and P1 applied on `news-marks-fix`, 20:44:34Z to 20:50:03Z, exit 0, worktree clean. Nine commits, each with the plan's counts: `dedb8000` (2.1 red, 13 failed and 66 passed), `962b6da7` (2.2), `b8251237` (3.1 red, 9 failed), `2839e62f` (3.2, revision `0049`), `b36bdd1c` (3.4 red, 5 failed and 1 passed), `cb6319f1` (3.5), `75241a3a` (3.7, the rehearsal's assert), `5af149e0` (1.1 red, 5 failed and 2 passed), `f168ccf5` (1.2). The 27 Python mutants of G, MM, S, and M were each killed in the worktree by the tests the plan's tables name, and each was reverted. The log is `nmapply-py-1004.log` in the session scratchpad.
- P4 applied, 20:50:12Z to 20:51:44Z, exit 0: `56cd22b5` (4.1 red: 5, 3, 3, and 1 failed across the four test files, as the plan states) and `67571c40` (4.2: 41, 24, 148, 55, 153, and 29 passed).
- P5 applied, 20:51:56Z to 20:57:51Z, exit 0: `e6485dc9` (5.1 red, 5 failed and 2 passed, and 1 failed in the reader tests), `5c7e8db8` (5.2), `87dcbc3b` (5.4 red: 1, 2, and 6 failed), `a0c75e79` (5.5: 24, 92, 156, 23, 153, and 55 passed). The nine B mutants were each killed by the tests the plan's table names. The branch tip is `a0c75e79`: 15 commits and 26 files over `ab30b70a`, worktree clean. The logs are `nmapply-p4-1004.log` and `nmapply-p5-1004.log` in the session scratchpad.
- `python -m ruff check --no-cache src scripts tests` in the worktree at `a0c75e79`, 20:58:18Z: "All checks passed!", exit 0.
- The full Python suite in the worktree at `a0c75e79`, 20:58:14Z to 21:07:10Z: `9092 passed, 1 skipped, 26 deselected`, exit 0 (`nm-fullsuite-1004.log` in the session scratchpad).
- The frontend type check at `a0c75e79`, 21:08:22Z: `npx tsc -p tsconfig.app.json --noEmit` and the same for `tsconfig.node.json`, both exit 0, 1,096 files in the app project. These are the two projects `npx tsc -b` builds. They were run one by one because the worktree's `node_modules` is a junction to the main tree's, and `tsc -b` would have written the build info both trees share.
- The whole frontend test run at `a0c75e79`, 21:09:20Z to 21:14:06Z: `npx vitest run`, 201 files and 2758 tests passed, exit 0 (`nm-vitest-1004.log`).
- The Timescale rehearsal of step 3.7, from the worktree at `a0c75e79`, 21:14:27Z to 21:15:50Z: `Migration rehearsal PASSED against timescale/timescaledb:2.26.1-pg16`, exit 0 (`nm-rehearsal-clean-1004.log`). This is the first run of revision `0049` on Postgres: up to head, down to `0021`, two seeded releases, and up again.
- Its positive control, 21:16:20Z to 21:17:42Z: with mutant MM1 in the revision the script stopped with `0049 did not move the winter release five hours (got: 2026-02-19|14:30|USD|unemployment claims|2026-02-19 14:30|2026-02-19|14:30) (0049)`, exit 1, which is the plan's text (`nm-rehearsal-mm1-1004.log`). The mutant was reverted with `git checkout --`; the worktree's status is empty and no rehearsal container is left.
- The code review, one `opus-code-reviewer` leg dispatched at 21:18:17Z over `ab30b70a..a0c75e79`, returned and is filed (`1f9423f4`): `docs/news-marks-fix-code-review-2026-10-04.md`. No blocker, one major finding, three minor. Its line citations resolve with `git -C D:\bs-worktrees\bs-news-marks show a0c75e79:<path>`. The worktree's status was empty after it.
- The major finding checked against the code, 21:37Z: `mark_actual_posted` at `a0c75e79` adds the true-time key alone, as the reviewer's probe shows. The baseline for the fix: `tests/test_calendar_posted_state.py` 6 passed, and `tests/test_economic_calendar.py`, `tests/test_calendar_actual_capture.py`, and `tests/test_wp10_fix_c_esnq.py` 103 passed together.
- The fix leg for the review's finding 1: one `sonnet-implementer-high` leg (Sonnet 5.5 at high, the implementer the operator named for this session), dispatched at 21:41:13Z on `tasks/news-marks-fix-rollback-key-brief-2026-10-04.md` (`ce6a3712`), starting from `a0c75e79`. It returned at 21:45Z with three commits on `news-marks-fix`, each the brief's text: `c8a75282` (the red test alone: 3 failed and 6 passed, each on the late-key assert), `485578e5` (the fix: `tests/test_calendar_posted_state.py` 9 passed, the three neighbour files 103 passed), and `00d7ab6e` (the docstring line). Its report is `tasks/news-marks-fix-rollback-key-report-2026-10-04.md`, filed in the commit that carries this line. The branch tip is `00d7ab6e`: 18 commits over `ab30b70a`, worktree clean.
- The seven mutants LK1 to LK7, run again by this session at `00d7ab6e`, 21:45Z (`nm-rk-mutants.py` in the session scratchpad): each was killed by the new test, on the arms and the assert the brief names; no other test failed; the status was empty after the reverts.
- The reviewer's probe, run again at `00d7ab6e`, 21:47Z (`nm-rk-old-image-probe.py` in the session scratchpad). The fixed code marks three releases posted: one in summer, one in winter, and one whose late time falls on the next day. `calendar.py` from `ab30b70a` then finds all three posted in the same file, beside the NFP key from before the deploy. For the first of them the review's run printed `False`.
- `python -m ruff check --no-cache src scripts tests` in the worktree at `00d7ab6e`, 21:46:05Z: "All checks passed!", exit 0.
- The full Python suite in the worktree at `00d7ab6e`, 21:46:04Z to 21:50:53Z: `9095 passed, 1 skipped, 26 deselected`, exit 0 (`nm-fullsuite-fix-1004.log` in the session scratchpad). That is the count at `a0c75e79` plus the three new arms. The frontend is untouched since `a0c75e79`, so its type check and its 2758 tests stand.
- D625 carries the landing, the review, the fix, the corrected request bound with its trigger, and the two deploy notes, in the commit that carries this line.
- Whether a gated phase can be left out, measured in memory with `git merge-tree` at 21:50Z. P5's four commits apply on `f168ccf5` without P4, and the three fix commits apply on `67571c40` without P5, each with exit 0. That shows no text conflict; the frontend gates were not run on either shape.
- The order, given before 23:29:20Z: "merge and deploy". Recorded in `tasks/operator-rulings.md` with my readings (both gated phases ship as built, and the deploy runs tonight at the next start the plan's step 3.8 allows), in the commit that carries this line. At 23:31Z: `main` had not changed a file under `src`, `tests`, `frontend`, `alembic`, `scripts`, `config` or `skills` since `ab30b70a`; the index was clean; the worktree was clean at `00d7ab6e`; and the store's only releases from here on were ids 3664 (2026-10-06) and 3665 (2026-10-07), so Monday holds none until the 00:05Z refresh.
- The merge, `0ee80444` ("merge(news): bring the news marks fix onto main"), parents `2599c59a` and `00d7ab6e`. It was made in the worktree on a detached HEAD so `main` moved only after the gates; the trees of `src`, `tests`, `frontend`, `alembic`, `scripts`, `pyproject.toml` and `Dockerfile` at the merge equal those at `00d7ab6e`. Gates on that commit in the worktree, all exit 0: `ruff check --no-cache src scripts tests` at 23:32:38Z ("All checks passed!"); the full Python suite, 23:32:37Z to 23:36:36Z, `9095 passed, 1 skipped, 26 deselected` (`nm-fullsuite-merge-1004.log` in the session scratchpad); the two frontend type checks at 23:36:43Z; `npx vitest run`, 23:37:03Z to 23:38:58Z, 201 files and 2758 tests passed (`nm-vitest-merge-1004.log`); the Timescale rehearsal of step 3.7, 23:39:10Z to 23:39:55Z, `Migration rehearsal PASSED against timescale/timescaledb:2.26.1-pg16`, no rehearsal container left (`nm-rehearsal-merge-1004.log`). `main` was still `2599c59a` on both sides at 23:40Z, so `git merge --ff-only 0ee80444` moved it; `npx tsc -b` in the main tree's `frontend` exit 0 at 23:40:30Z; pushed, `origin/main...HEAD` `0 0`. `graphify update .` rebuilt the code graph at `0ee80444` (23:49:50Z).
- Step 3.8's standing checks, read once before the wait, 23:35Z: `.env.prod` was last written 2026-09-23T08:11:50Z and the five containers that read it were created 2026-10-04T11:36Z, so nothing is staged on them; the image paths derived from the Dockerfile are `alembic`, `alembic.ini`, `config`, `Dockerfile`, `pyproject.toml`, `scripts`, `skills` and `src`, and `git status --porcelain` over them and over `frontend`, `services` and `deploy` is empty; the tracked dirty files are the four peer files under `docs/` and `tasks/`, so the deploy needs `-Force` and its image tag carries `-dirty`. The store held `3665|75` and one release in the three days ahead (id 3664, 2026-10-06). All of it is read again at the deploy.
- The order of 2026-10-05, given before 00:18:35Z: "finish off the implementation of the plan if anything is still undone, change the implementation model to sonnet 5.5 at high". Recorded in `tasks/operator-rulings.md` with my readings (`d4b22d88`; that commit also carries three files of the signal removal session, which were staged in the shared index in the same seconds). Read against the plan's contract at 00:20Z: the five phases are on `main` and checks 1 to 5 passed, so no code is undone and no implementer leg is dispatched. What is left is the deploy and checks 6, 7, and 8. The routing change itself is in `AGENTS.md` and the agent definitions, in the same commit.
- Before the deploy window, 00:32Z to 00:33Z: the store still read `3665|75`. GC's refresh ran at 00:05:00Z ("Calendar refreshed: 2 high-impact events") and the store's only releases from here on are ids 3664 (2026-10-06) and 3665 (2026-10-07), so 2026-10-05 holds no stored release and no sweep slot. No file under an image path changed on `main` since `0ee80444`.
NEXT: the deploy, by this session. No agent is running. A one-shot wake is set for 00:47Z on 2026-10-05 (job `39b33670`); it lives in this session only, so if the session is gone the steps below are what a cold reader runs. `git log --oneline -1 origin/main` shows the merge (`0ee80444` or a records commit on top of it), and `docker inspect booksmart-booksmart-1 --format '{{.Created}}'` shows whether the deploy has run: `2026-10-04T11:36:26Z` means it has not.
  1. Done: the merge and its gates, in DONE.
  2. The deploy, no earlier than 00:46Z on 2026-10-05 and before 05:15Z: the plan's step 3.8 (the id and count, the first store query, the timing against the store as the 00:05Z refresh leaves it, the staged `.env.prod` comparison, the image path list), then `.\scripts\deploy.ps1 -Force` from PowerShell with `$env:CADDY_DOMAIN` set in the same shell, then step 3.9 and the two deploy notes in OPEN. Step 3.10 only if the second store query is above 0. Afterwards read track C's C7 again on the new containers and record the recreate in `tasks/queue-overflow-fix-2026-10-04.md`.
  3. If the operator drops a gated phase after all, revert its commits on `main` (P4: `56cd22b5` and `67571c40`; P5: `e6485dc9`, `5c7e8db8`, `87dcbc3b`, and `a0c75e79`), run every gate again, and deploy. Before the worktree `D:\bs-worktrees\bs-news-marks` is ever removed, remove its `frontend\node_modules` junction with `cmd /c rmdir`.
DECIDED:
- The two measured causes came from this session's own probes, so no diagnosis leg is dispatched for them. What is left is fact-finding (which filters sit between the feed and the store, what the logs say), so it goes to `sonnet-investigator`. If it ends on a choice among causes, it stops with OPEN "needs `opus-diagnoser`".
- This session ticked "Event + signal pins" on ES once and unticked it again. It is a chart operation of the same kind as the session shading tick of the earlier look.
- D575's deferral was mine, with a trigger. The operator meeting the fault on the chart is reason enough to lift it, so the fix is planned now and no longer waits for a deploy batch that touches `news/`.
- The investigator ended on facts and raised no choice among causes, so no `opus-diagnoser` leg follows. The late capture on 2026-09-30 is read from the code against five log lines that fit it and nothing else; the plan's red test is what runs it.
- The planner tier is xhigh. Three phases are known and two more hang on the operator's rulings, so the count isn't known, and the rule sends that to `opus-planner-xhigh`.
- The two gated phases are planned now, so one ruling switches a phase on and no second planning run is needed. Both are how the chart looks, so the plan states the look and the alternatives and the operator rules.
- No `Dnnn` yet. The plan carries its own identifiers; the caller allocates a number in `docs/work-inventory.md` at the go.
- Review need check: needed, at the merge into `main` and before the deploy. The change re-keys stored rows, moves when a Telegram post and the CAUTION line fire, and would be expensive to undo. Scope is `src/booksmart/news/`, its direct readers, and the migration.
- The plan's contract stays undated. Its deliverables 4 and 5 name looks the operator hasn't ruled on, so the date goes on after the rulings and the go.
- A plan review runs at the go and not before: `opus-plan-reviewer`, once, over P2, P3, and P1. The plan rewrites stored rows and the posted-state file, and nobody but its author has read its steps. It is a leg after a plan, so it waits for the go like everything else.
- D624 is not folded into the plan by this session. Telling a re-time from a second event of the same name is a design question, and the plan lists the defect as an anti-goal. The operator is asked at the go.
- 2026-10-04, at the go. The two lines above on the undated contract and the plan review are superseded: the contract is dated 2026-10-04, and no plan review runs. The operator asked for a review of the implementation, so the one review is `opus-code-reviewer` over the commit range.
- No implementer leg. The plan's blocks are exact text and the planner already ran them, so a script applies them and stops at the first find text that matches a different number of times or the first count that differs from the plan's. A model retyping 167 blocks would be the second run the operator ruled out.
- All five phases land on the branch as the plan builds them: P4 as candidate A and P5 as Y1. Both were my recommendations and the operator went with them (D298). Each keeps its own commits, so either can be dropped before the merge.
- Mutants. The Python ones (G, MM, S, M, B) are run again by the same script in the worktree, after their phase's green commit; they guard the stored rows and the posted keys, and the run costs minutes. The frontend ones (F, L) are not run again: they guard how the chart looks, where the red and green pair is the bar, and the planner's run of them stands.
- The worktree is on D: (`D:\bs-worktrees\bs-news-marks`), because C: is short. Its `frontend\node_modules` is a junction to the main tree's. Remove the junction with `cmd /c rmdir` before the worktree is ever removed or cleaned, so nothing follows it into the main tree's packages.
- The review's finding 1 is fixed on the branch before any merge. It is a bug inside the contract (deliverable 2 says no actual is posted to Telegram a second time) and it sits on the path that posts. A release the fixed image posts was saved under its true-time key alone, so an image rollback would post it again. `mark_actual_posted` now also saves the late twin, built by a new `_late_time_key`, the inverse of `_true_time_key`. The twin is part of the NM-8 stopgap and leaves at the same trigger; that removal now also deletes `_late_time_key` and its one call. The plan's lines 5354, 5392, and 5729 say a rollback posts nothing twice: false at `a0c75e79`, true once the fix is on the branch.
- The review's findings 2 and 3 are outside the contract, and both end when a chart tab that was open before the deploy is reloaded. They become one deploy note and no code.
- The review's finding 4 is outside the contract and is not fixed here. A daily refresh clears the pending checks and schedules them again, so a chain that is already polling carries on beside a new one: a release in the 21 minutes before a refresh (about 23:44 to 00:21 UTC) costs about 11 page requests, not 6. No actual is posted twice. The clearing predates this branch (`git diff ab30b70a a0c75e79` shows it as an unchanged line), and before P1 every refresh started a full chain, so P1 narrowed the shape and did not make it. The plan's line 5413 describes it wrongly. It is recorded in D625 with a trigger. The docstring of `sweep_actuals_for_day`, which `f168ccf5` wrote, said "once each" and is corrected in the fix leg.
- One review round, by the rule. The fix leg's commits are checked by this session's gates and mutants, not by a second review.
OPEN:
- Which releases the operator expected on Friday and didn't see. Last week's feed can't be fetched again, so "others didn't show" can be tested only against names.
- P4 and P5 are on `main` as built (candidate A and Y1), on my reading of "merge and deploy". The look on a dev server did not happen, so the operator first sees the News switch and the lesser mark on the live chart; either phase comes out by NEXT item 3.
- The deploy. The operator ordered it; the start time is mine. P2, P3, and P1 move the CAUTION line and the Telegram times four hours earlier (five in winter), to the true time, and P1 makes the system more active: a request to a release's page from ten seconds after the release, six in 20 minutes in the plain case and about 11 for a release in the 21 minutes before a daily refresh (the review's finding 4).
- Two deploy notes from the review. After the deploy, reload every chart tab that was open before it: an old tab draws a Medium release as a High one, and can turn a News opt-out back on through settings sync. And one old-image writer is missing from the plan's list for the deploy window: the boot refresh of an old container that restarts inside it. The window is seconds wide, and the two store queries of step 3.9 would show a row it wrote.
- Whether D624 becomes a further phase. Asked at the report.
- Revision `0049` has now run on Postgres in the rehearsal, on two seeded rows. It has not run on the 75 stored rows; that is the deploy, and steps 3.8 to 3.10 are its checks.
- The ISM Manufacturing PMI of 2026-10-01 isn't stored, and the ones of 2026-08-03 and 2026-09-01 are. Whether the feed rated it below High that week can't be measured now.
- No calendar refresh logged on 2026-10-03 at 00:05, 00:13 or 00:21, and GC logged a wall-clock jump of about two hours at 00:55Z. Reported by the investigator and not pursued; it is outside this question.
```

## What was asked

> Also tell me why the news events on friday didnt show on the chart, nfp for example there were other that also didnt show? this may also need a fix

## Premises

| Claim | Label | Evidence | When |
|---|---|---|---|
| The store holds Friday's three NFP rows, with their actuals, at 16:30Z | measured | `select event_time, impact, country, title, forecast, actual, first_seen_by, fetched_at from booksmart_data.news_items where kind='econ_event' and event_time >= '2026-09-14'`: Non-Farm Employment Change 29K, Average Hourly Earnings m/m 0.1%, Unemployment Rate 4.2%, all at `2026-10-02 16:30:00+00` | 2026-10-04 |
| The true release was at 12:30Z | mechanism | 08:30 Eastern is 12:30Z in October; the same rows' `fetched_at` is 12:31:43Z to 12:31:59Z, the minute the numbers printed | 2026-10-04 |
| Every econ row stored since 2026-09-14 has impact 3 | measured | The same query: 23 rows, all `impact = 3` | 2026-10-04 |
| The week of 2026-09-28 holds five econ rows, and the week of 2026-09-21 holds one | measured | `select kind, source, date_trunc('week', event_time)::date, count(*) ... group by 1,2,3`: 5 and 1, against 10 and 15 in the two weeks before | 2026-10-04 |
| The chart's news window is 14 days back and 24 hours ahead, read from the store | mechanism | `src/booksmart/news/store.py:361-385` | 2026-10-04 |
| The news mark draws only when the "Event + signal pins" overlay is on, and that overlay is off by default | mechanism | `frontend/src/features/chart/overlays/pins.ts:143` (`if (!dc.ov.pins) return`); `frontend/src/store/overlaySettings.ts:174` (`pins: false`) | 2026-10-04 |
| The overlay was unticked on ES and ticked on NQ and GC | observed | The OVERLAYS menu on each product in the operator's tab, 15:25Z to 15:27Z. Who set each isn't known. | 2026-10-04 |
| With the overlay ticked on ES, the NFP mark draws at 18:30 on the axis, which is 16:30Z | observed | A `$` tablet with `x3` under the 18:30 bar; its card reads "AVERAGE HOURLY EARNINGS M/M, USD High, Actual 0.1%, Fc 0.3%, Prev 0.3%, +2 more this bar, 18:30:00 Non-Farm Employment Change, 18:30:00 Unemployment Rate". The move itself is the candle at 14:30 on the axis. | 2026-10-04 |

## What is established

| Why a mark was missing | Where | Kind |
|---|---|---|
| The release is stored four hours late (five in winter), so its mark sits four hours to the right of the move it caused. On Friday the NFP candle is at 14:30 on the axis and the mark at 18:30. | All three products | D575: `_ff_to_utc` in `src/booksmart/news/calendar.py` reads the feed's UTC wall times as Eastern. Deferred on 2026-09-21 with a trigger. |
| The overlay that draws news marks was off | ES | A setting, off by default, kept per product in the browser |
| The release was never stored. The calendar keeps a release only when the feed rates it High and its currency is USD, EUR, GBP, or JPY. | All three products | By design: the filter in `daily_refresh`, `src/booksmart/news/calendar.py`, and S41's ruling of 2026-08-27. No fetch failed. |

A fourth thing was found that isn't a missing mark. On 2026-09-30 the actuals for Core PCE and Final
GDP were recorded at 18:15Z. That is 5 hours 45 minutes after the release. It is a defect of its own
and holds whether or not D575 is fixed. A fifth is D624, a release stored twice when the feed
re-times it; "The plan check" below has it.

## The re-check

Run by the dispatching session at 15:45Z against `39217950`, after the investigator returned.

| Claim in the report | Label | What the re-check read | Holds? |
|---|---|---|---|
| The filter is High impact in four currencies, set in the code only | mechanism | `calendar.py:36` (`COUNTRIES = {"USD", "EUR", "GBP", "JPY"}`), `:40` (`_IMPACT_MAP`), `:327` (`ev.get("impact", 0) >= 3 and ev.get("country", "") in self.COUNTRIES`) | Yes |
| The thin weeks are the filter, not failed fetches | measured by the investigator, not re-run | The report's Q2: 96 `Calendar refreshed` lines, no `Calendar refresh failed` line, and the logged count equal to the stored rows in every logged week | Taken from the report |
| A refresh stamps `_pending_checks` and the 20-minute budget runs from that stamp | mechanism | `calendar.py:325` (the refresh clears the map), `:537` (`self._pending_checks[key] = now`), `:582-583`, `:647-657`, and `:713-714` (the sweep stamps only a key that is absent) | Yes |
| On 2026-09-30 the 12:15Z sweep gave up at once and the 18:15Z sweep recorded the actuals | measured | `D:\booksmart-data\logs\booksmart.log`: `Calendar refreshed` at 07:50:06Z (line 1280); `Actual check timed out` for both releases at 12:15:04Z (lines 3296 and 3297); `Calendar actual recorded` at 18:15:00Z and 18:15:02Z (lines 5724 and 5726). The 00:15Z and 06:15Z sweeps timed out after 21 minutes, at 00:26Z and 06:36Z, as the budget intends. | Yes |
| The 07:50Z refresh is why the 12:15Z sweep had no budget left | mechanism, not run | The two rows above together. Nothing else in the code ends a check on its first attempt. | Not run; the plan's red test runs it |
| `check_actuals` has no caller | measured | `grep check_actuals src`: the definition at `calendar.py:487` only | Yes |
| The NFP rows hold their actuals from 12:31Z | measured | `select event_time, title, actual, fetched_at ... where event_time >= '2026-09-28'`: `fetched_at` 12:31:42Z to 12:31:59Z on all three | Yes |
| No ISM Manufacturing PMI row for 2026-10-01 | measured | `select event_time, title, impact ... where title ilike '%ISM%'`: two rows, 2026-08-03 and 2026-09-01, both impact 3 | Yes |
| The wire carries no impact, so the chart can't tell High from Medium today | mechanism | `src/booksmart/news/store.py:305-316` (the `NEWS_STATE` row has no `impact` key); `frontend/src/features/chart/markerCardContent.ts:230` writes the word `High` itself | Found in the re-check; not in the report |

One thing follows from the two defects together. It is read from the code; it hasn't been run. Once the stored
time is correct, the check for each release wakes ten seconds after the true release. On a day with a
restart between two sweeps, that check finds one of two things. Either the next sweep already spent
the key before the release, as on 2026-09-30, and the check returns at once; or the key still carries
a stamp from hours earlier, and the check gets one attempt and no retry. So correcting the time alone
doesn't repair the late capture, and the two are planned together.

## The plan check

Run by the dispatching session, 19:48Z to 19:55Z against `6733c62d`, after the planner returned.
The premise numbers are the plan's.

| Claim in the plan | Label | What the check read | Holds? |
|---|---|---|---|
| The New York zone is read at six lines of `calendar.py` (premise 10) | measured | `Grep "_ET\b"`: `:362`, `:363`, `:597`, `:798`, `:804`, `:816`, and the definition at `:39` | Yes |
| The store holds 75 econ rows, all of impact 3 (premise 4) | measured | `select kind, impact, count(*) from booksmart_data.news_items group by 1,2`: `econ_event` with `3`, 75; `headline` with null, 8 | Yes |
| The NFP rows are ids 3481 to 3483, at 16:30Z (premise 2) | measured | `select id, event_time, natural_key ... where event_time >= '2026-10-02' and event_time < '2026-10-03'`: three rows, keys starting `2026-10-02\|16:30\|USD` | Yes |
| Every row's key is built from its own time (premise 18) | measured, in part | `natural_key like to_char(event_time, 'YYYY-MM-DD') \|\| '%'`: 75 of 75. That compares the date only; the plan's query compares the time and the payload too | Yes for the date |
| The alembic head is `0048` (premise 23) | measured | `Glob alembic/versions/004*.py`: the highest is `0048_uoa_events_session_volume.py` | Yes |
| The deploy runs the migration from the new image before `up -d`, and a failed migration stops it (premise 21) | mechanism | `scripts/deploy.ps1:572-579`, `:585` | Yes |
| The posted-state file is 3,695 bytes, written 2026-10-02T12:31:59Z (premise 28) | measured | `Get-Item D:\booksmart-data\calendar_state.json`. The key count wasn't re-read | Yes for size and date |
| The settings store version is 4, the sum of a defaults revision of 3 and a schema revision of 1 (premise 48, NM-18) | mechanism | `frontend/src/store/overlaySettings.ts:149`, `:158`, `:165` | Yes |
| GC runs `news: broadcast`, ES and NQ `news: fetch` (premise 53) | measured | `Grep "^\s*news:" config/profiles`: line 21 of each profile | Yes |
| The feed's XML times are UTC in winter as well (premise 6) | measured by the planner, not re-run | A capture of 2026-02-20. The summer half agrees with the store: the NFP rows sit exactly four hours late | Taken from the plan |
| Every phase was run from the plan's own text in a scratch copy: red, green, mutants (premises 15, 16, 26, 31, 40 to 42, 60 to 70) | measured by the planner, not re-run | The plan's notes N24 to N37 | Taken from the plan |
| The plan file holds no secret | measured | A grep for key, token, password, and secret assignments: no match | Yes |

One sentence of the plan is weaker than the record. Its section for the operator says the capture of
Friday's actuals by the 12:15Z sweep "was not checked against a log". The investigator's report
measured it from the log: polls at 12:16Z, 12:21Z, 12:26Z, and 12:31Z
(`tasks/news-marks-missing-2026-10-04-store.md`, Q4).

D624 came out of this check. The plan names one re-timed release stored twice, on 2026-09-18. The
store holds 8 such pairs on three days, and the log shows the actual of one of them posted to
Telegram twice, 39 minutes apart. No pair sits one New York offset apart, so revision `0049` moves
all 16 rows as they are.

## Questions for the investigator

- Q1. Every filter between the feed and the store, with `file:line`: impact, country, keyword
  lists, date window. Which releases are kept and which are dropped.
- Q2. Whether the thin weeks are the filter or failed fetches: the fetch cadence, which products
  fetch, and every failure or rate-limit line for the calendar fetch in the container logs.
- Q3. This week's feed beside this week's store, from at most one request to the feed's JSON
  serialisation: which listed releases the filter drops, which are stored, and which the filter
  keeps and the store lacks.
- Q4. How an actual arrives and on what clock, given that Friday's arrived at the true release
  minute while the stored time was four hours later.
- Q5. What a live chart showed between 12:30Z and 16:30Z on Friday, from the code path.
- Q6. D575's citations re-read against the current source, every other Eastern-zone date site
  under `news/`, and every reader of the stored time.

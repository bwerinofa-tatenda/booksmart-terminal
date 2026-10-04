# Code review: news marks fix, `ab30b70a..a0c75e79`

```
STATUS: complete
LAST UPDATED: 2026-10-04T21:30:25Z (pasted from PowerShell; the earlier 21:50 stamp in this block was typed and was wrong)
TOOLS: Bash is DEAD (first command returned empty, exit 0). PowerShell works and ran git, tests, selects and mutants.
       There is no Edit tool in this leg; mutants were applied with a single-match text replace and reverted with git checkout.
RANGE: ab30b70a..a0c75e79 (15 commits, 26 files), branch news-marks-fix, worktree D:\bs-worktrees\bs-news-marks
REVISION READ: a0c75e79932d1c4e22480352bcb1bcbcdda163b7 (all file:line citations resolve against it)
PLAN: tasks/news-marks-fix-plan-2026-10-04.md (CONTRACT frozen 2026-10-04)
DONE: shell check; CONTRACT, risks and steps 3.7 to 3.10 read; all production files of the range read;
      all new and changed tests read; read-only selects over the 75 stored rows; rollback probe run;
      three frontend mutants applied, killed and reverted; worktree status empty at the end (0 lines)
NEXT: nothing. The caller adjudicates finding 1 before the deploy.
```

## Verdict

No blocker. One major finding that bites only on a rollback, and three minor ones. Count: 0 blocker,
1 major, 3 minor.

| # | Severity | Phase | Where it bites | Inside the contract | Evidence |
|---|---|---|---|---|---|
| 1 | major | P3 | An image rollback after the new image posted an actual | yes | executed probe |
| 2 | minor | P5 | A browser tab opened before the deploy and never reloaded | no | analytic |
| 3 | minor | P4 | Settings sync while an old tab is still open | no | analytic |
| 4 | minor | P1 | The plan's description of a refresh mid-chain; no code defect | no (known shape) | analytic |

## Finding 1 (major, rollback path only): a rolled-back image posts again every actual the new image posted

**Where.** `src/booksmart/news/calendar.py:259` to `267` (`mark_actual_posted`), read with `_load_state`
at `292` to `324`.

**What.** `_load_state` gives every key the old image saved a true-time twin, and keeps the late key, so
a release posted before the deploy is silent on both images. `mark_actual_posted` does not do the reverse:
a release the new image posts is saved under its true-time key only. After a rollback, the old image's
boot refresh scrapes the week again, builds the key four hours later (five in winter), doesn't find it,
and posts the actual to Telegram a second time.

**Scenario.** Deploy on Monday. The new image posts Wednesday's and Thursday's actuals. On Friday
something unrelated forces `.\scripts\deploy.ps1 -Rollback`. GC's boot refresh runs
`publish_unposted_macro_actuals` (`src/booksmart/main.py:4493`), and every released High event of the
week that the new image posted goes to the news topic again. The same holds for the automatic crash-loop
rollback in `scripts/deploy.ps1:615` to `647` only if the new image managed to post an actual before it
was caught, which is unlikely inside 85 seconds.

**Evidence (executed).** The probe loads the old `calendar.py` from `git show ab30b70a:...` and the new
one from the worktree, against one state file in a temp directory:

```
new image marks FOMC posted: True
saved keys: ['2026-10-02|12:30|USD|non-farm employment change', '2026-10-02|16:30|USD|non-farm employment change', '2026-10-07|18:00|USD|fomc meeting minutes']
old image builds the key at: 2026-10-07 22:00
old image thinks FOMC already posted: False
old image thinks NFP already posted: True
```

The NFP line is the case the plan covers (posted before the deploy). The FOMC line is the case it does not.

**Against the plan.** The plan states the opposite three times: line 5354 ("The late keys are kept beside
the true ones, so a rolled-back image stays silent too"), line 5392 and line 5729 ("No Telegram re-post
follows"). I think the plan is wrong here and the code follows it faithfully: the claim is true for keys
that existed at the deploy and false for keys written after it. This is inside the contract, because
deliverable 2 owns the posted-key conversion and the rollback guidance rests on it.

**Why the tests don't see it.** `tests/test_calendar_posted_state.py`
`test_the_late_key_is_kept_for_an_image_that_still_reads_late_times` arranges a late key written by the
old image and asserts it survives a load and save. No test marks a release with the new code and then
asks what an old reader finds.

**Cost if it ships.** Nothing on the forward path. On a rollback, one duplicate Telegram post per actual
the new image posted in the current feed week, on a channel traders read. It is bounded (a High-impact
week holds roughly 10 to 20 releases) and it is not silent, but the rollback runbook currently tells the
operator it can't happen.

**Fix, one line.** While the late keys are still kept, `mark_actual_posted` also adds the late twin of
the key it saves (the inverse of `_true_time_key`); or, with no code change, correct plan lines 5354,
5392 and 5729 so the operator expects the re-posts.

**Test that pins it.** Mark a true-time release posted through `mark_actual_posted`, reload the file, and
assert `is_actual_posted` is true for the same release carrying the late date and time. It fails today.

## Finding 2 (minor): an old tab draws Medium releases as High against the new backend

**Where.** `src/booksmart/news/store.py:314` (the wire gains `impact`) and the old page's
`applyNewsState`, which has no `medium`. New code: `frontend/src/features/chart/useOverlayData.ts:295`
to `300`.

**What (analytic, not executed).** After the deploy the backend sends `impact='2'` rows to every client
of the chart endpoint. A tab loaded before the deploy runs the old script, which treats every row as
High: a full tablet, the label "USD · High", and after 30 minutes "no print recorded" on a release
nobody watches. I found no mechanism that reloads a stale tab (`Grep` for
`location.reload|BUILD_ID|buildId` under `frontend/src`: no matches).

**Against the plan.** The plan names this mismatch only for a rollback (old page, new rows). The same
mismatch exists on the forward path for as long as a tab stays open. Outside the contract's deliverables.

**Cost.** Misleading marks on the chart until the tab is reloaded. No signal, CAUTION, or Telegram path is
involved. A line in the deploy notes ("reload open tabs") is enough.

## Finding 3 (minor): an old tab can turn a News opt-out back on through settings sync

**Where.** `frontend/src/store/overlaySettings.ts:259` and `frontend/src/services/settingsSync.ts:129`
to `136`.

**What (analytic, not executed).** The new page writes a blob with a top-level `news` and no
`pinsGear.news`. An old tab reads the absence as news on, and its next write carries `pinsGear.news: true`
and no top-level `news`. The new page then runs `withOverlayDefaults`, which inherits `pinsGear.news`,
and a user who had switched News off sees it on again. It needs an old tab that is still open and that
changes some overlay setting.

**Cost.** One user setting flips once, visibly, and the user flips it back. Outside the contract. No test
needed; it ends when old tabs close.

## Finding 4 (minor, wording): the plan's account of a refresh mid-chain does not match the code

**Where.** Plan line 5413; code `src/booksmart/news/calendar.py:344` to `369`, `521` to `591`.

**What (analytic, not executed).** The plan says a refresh mid-chain makes "that chain's next attempt
return". In the code `daily_refresh` clears `_pending_checks` and `_schedule_upcoming_checks` puts the
key straight back, so the old chain's retry (attempt 2 or later, which the `attempt == 1` guard at `580`
doesn't cover) carries on beside the new first-attempt chain. A release inside the 21 minutes before a
refresh then costs about 11 page requests instead of 6. The double post is still prevented, because
`mark_actual_posted` is synchronous.

**Cost.** A few extra requests on at most one release per refresh. The shape is in the caller's known
list; only the sentence describing it is off. Related taste note: the docstring of
`sweep_actuals_for_day` says "once each", and a sweep starts a full chain.

## Mutants I applied (executed, all reverted)

The frontend mutant families F and L had run only in the planner's scratch copy, so I applied three of my
own in the worktree, at the seam a user sees. All three were killed.

| Mutant | Edit | Killed by |
|---|---|---|
| RM1 | `useOverlayData.ts`: `news: settings.news,` to `news: true,` | `carries the stored news master through to the engine flags` |
| RM2 | `overlaySettings.ts:259`: drop the `pinsGear.news` inheritance | `carries a stored pinsGear.news of false over as the opt-out` |
| RM3 | `pins.ts`: remove `if (p.medium === true) return 'unwatched';` | `never calls a Medium print due or missing...`, and `is hollow at full opacity whatever its age, and carries no glyph` |

Run over the four test files: `Tests 4 failed | 340 passed (344)` with the mutants in, and
`after revert, status lines: 0`.

## Tests, on both axes

- **Sensitive.** The Python tests assert through seams: the callback Telegram posts through, the count of
  page requests, the persisted row, the saved state file. I could name a killing edit for each of the 29
  new Python tests I read. I did not re-apply the 36 Python mutants; the caller did.
- **Resilient, one taste note.** `frontend/src/features/chart/overlays/draw.test.ts` pins exact pixel
  coordinates and a rendered colour string (`'rgba(#999999,0.25)'`). That is a change detector by the
  project's own rule, but it is the file's existing style and the frame is the user-visible seam here.
  Expect the caller to discount this.
- **Instrument.** `tests/test_migration_0049.py` runs on SQLite, which cannot see a Postgres unique-key
  collision mid-transaction or a JSONB shape. `scripts/test_migrations_timescale.ps1` covers that on two
  seeded rows. The selects below close the gap for the 75 real rows as far as a read can.

## Checked and found sound

Each line says whether it was executed or analytic.

- **0049 against the real rows (executed selects, production `booksmart`, read-only).** 75 `econ_event`
  rows, all `impact='3'`, none with a null `event_time`; strangers 0, so the self-check will not raise;
  all 75 payloads are objects with exactly `actual, country, event_date, event_name, event_time,
  forecast, impact, previous, url`; no row holds another row's target key (the collision select returned
  no rows), so the oldest-first order is safe; `alembic_version` is `0048`; all rows fall in New York
  daylight time.
- **The lookup date in `_check_single_actual` (analytic).** `ff_date = event_dt.date()` is not a behaviour
  change: under the old parse the New York date of the late instant equalled the feed's date.
- **Readers of an event time after P2 (executed greps, then read).** No reader compensates for the
  lateness or compares with New York wall time: `formatters.py:89` and `1314`, `context_engine.py:248`,
  the mech inputs, the sweeps and the week key all read UTC. Nothing in `frontend/src/features/chart`
  carries an offset either.
- **`impact='2'` and the emission path (read).** `_events` admits impact 3 only
  (`calendar.py:344` to `369`); both store readers filter `impact == "3"` (`store.py:428`, `456`); the one
  unfiltered reader is `fetch_econ_events_between`, which serves the chart. No script reads `news_items`
  except the migration rehearsal and a WebSocket stress script. The new filter drops no stored row.
- **P1 (read).** One chain per release across refreshes; a sweep skips unreleased and already polling
  events; a chain always pops its key unless the task is cancelled, so the sweep's skip can't strand a
  release; a restart reschedules from the boot refresh; the budget bounds requests at 6 per release in
  the plain case.
- **Posted-key conversion (read, plus the probe).** Winter and date-crossing keys convert through
  zoneinfo; a malformed key is returned unchanged; the marker stops a second shift.
- **Deploy window, steps 3.8 to 3.10 (read against `deploy.ps1` and `main.py`).** The plan's list of
  old-image writers matches the code. One writer is not listed: the boot refresh of an old container that
  restarts inside the window (analytic, seconds wide). The pair query's time arithmetic is right. The
  automatic rollback does not downgrade rows, which the plan already says.
- **P4 (read).** Only `pins.ts` gates news on a flag; `withOverlayDefaults` handles an undefined partial;
  the server blob goes through the same function as localStorage.
- **P5 drawing (read).** The lesser mark's `cy` comes from the full tablet height but feeds only the
  glyph, which the lesser mark doesn't draw; the hit box uses the band, not the tablet.
- **New page against the old backend (analytic).** `impact` is absent, every row is a High tablet, and an
  old backend stores High only, so that is correct.

## Not checked

- `0049` was not run on the 75 real rows. Only its preconditions were tested by select.
- The March daylight-saving gap hour in `_to_late_instant` (the plan names it).
- The 36 Python mutants were not re-applied by me, and only 3 frontend mutants were, not the plan's 26.
- No full pytest, no type check, no whole vitest run, no build (host memory, by instruction).
- No request to the feed or a release page, so the premise that the feed's times are UTC in winter rests
  on the plan's Wayback capture and not on anything I ran.
- `calendar_state.json` on the data volume was not opened; the probe used a synthetic file of the same
  shape as the code writes.
- Nothing was looked at in a real browser.
